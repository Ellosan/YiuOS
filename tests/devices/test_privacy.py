import pathlib
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/devices"))
from check_privacy import find_forbidden  # noqa: E402

FRAMEWORK = "frameworks/base/core/res/res/values/config.xml"
NETWORK = "packages/modules/NetworkStack/res/values/config.xml"
BROWSER = "packages/apps/Jelly/app/src/main/res/values/strings.xml"
HINOKI = ROOT / "legacy/hinoki/overlay"
COMMON = ROOT / "overlay/common"
CHECK = "captiveportal.kuketz.de/generate_204"


def values(path):
    found = {}
    for node in ET.parse(path).getroot():
        items = [item.text for item in node.findall("item")]
        found[node.get("name")] = items if node.tag.endswith("array") else node.text
    return found


class SettingsTest(unittest.TestCase):
    def test_time_and_dns(self):
        ten, sixteen = values(HINOKI / FRAMEWORK), values(COMMON / FRAMEWORK)
        self.assertEqual(ten["config_ntpServer"], "pool.ntp.org")
        self.assertEqual(sixteen["config_ntpServers"], ["ntp://pool.ntp.org"])
        for found in (ten, sixteen):
            self.assertEqual(found["config_default_dns_server"], "9.9.9.9")

    def test_connection_check(self):
        for path in (HINOKI / NETWORK,
                     ROOT / "overlay/rro_packages/NetworkStackOverlay/res/values/config.xml"):
            found = values(path)
            self.assertEqual(found["config_captive_portal_http_url"], f"http://{CHECK}")
            self.assertEqual(found["config_captive_portal_https_url"], f"https://{CHECK}")
            # Left empty, Android falls back to its built-in Google addresses.
            self.assertEqual(found["config_captive_portal_fallback_urls"], [f"http://{CHECK}"])

    def test_browser(self):
        for base in (HINOKI, COMMON):
            self.assertEqual(values(base / BROWSER), {
                "default_search_engine": "https://duckduckgo.com/?q={searchTerms}",
                "default_home_page": "https://duckduckgo.com",
                "default_suggestion_provider": "NONE"})


class BuildFilesTest(unittest.TestCase):
    def test_google_apps_are_an_error(self):
        for name in ("config/common.mk", "legacy/hinoki/product.mk"):
            self.assertRegex((ROOT / name).read_text(),
                             r"ifeq \(\$\(WITH_GMS\),true\)\n\s*\$\(error ", name)

    def test_common_has_no_google_id_or_lineage_updater(self):
        text = (ROOT / "config/common.mk").read_text()
        self.assertNotIn("clientidbase", text)
        self.assertNotIn("partner_gms", text)
        self.assertNotRegex(text, r"(?i)updater")


class HostsTest(unittest.TestCase):
    def test_background_hosts_only(self):
        lines = (ROOT / "tools/devices/hosts-block.txt").read_text().splitlines()
        blocked = {line.split()[1] for line in lines if not line.startswith("#")}
        for host in ("supl.google.com", "stats.lineageos.org", "reporting.qti.qualcomm.com",
                     "app-measurement.com", "connectivitycheck.gstatic.com"):
            self.assertIn(host, blocked)
        for host in ("www.google.com", "google.com", "duckduckgo.com",
                     "captiveportal.kuketz.de", "pool.ntp.org"):
            self.assertNotIn(host, blocked)
        self.assertEqual({line.split()[0] for line in lines if not line.startswith("#")},
                         {"0.0.0.0"})


class BuiltFilesTest(unittest.TestCase):
    def test_google_apps_are_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            out = pathlib.Path(temp)
            for name in ("system/product/priv-app/GmsCore/GmsCore.apk",
                         "product/priv-app/Phonesky/Phonesky.apk",
                         "system_ext/priv-app/GoogleServicesFramework/GoogleServicesFramework.apk",
                         "product/app/Jelly/Jelly.apk",
                         "system/etc/google.txt",
                         "obj/APPS/GmsCore.apk"):
                (out / name).parent.mkdir(parents=True, exist_ok=True)
                (out / name).touch()
            self.assertEqual(find_forbidden(out), [
                "product/priv-app/Phonesky/Phonesky.apk",
                "system/product/priv-app/GmsCore/GmsCore.apk",
                "system_ext/priv-app/GoogleServicesFramework/GoogleServicesFramework.apk"])

    def test_makers_usage_reporting_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            out = pathlib.Path(temp)
            bad = ["vendor/app/QCC-TR-UI/QCC-TR-UI.apk", "vendor/bin/idd-logreader",
                   "vendor/bin/iddd", "vendor/bin/qcc-trd",
                   "vendor/etc/init/init.qdmastats.rc"]
            for name in bad + ["vendor/lib64/libqcc_file_agent.so", "vendor/etc/iddd.conf"]:
                (out / name).parent.mkdir(parents=True, exist_ok=True)
                (out / name).touch()
            self.assertEqual(find_forbidden(out), bad)

    def test_empty_output_is_an_error(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(FileNotFoundError):
                find_forbidden(pathlib.Path(temp))


if __name__ == "__main__":
    unittest.main()
