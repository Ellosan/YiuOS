import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools/devices"))
from adapt import AdaptError, adapt  # noqa: E402


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}


class AdaptTest(unittest.TestCase):
    def tree(self, codename):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = pathlib.Path(temp.name) / "android"
        shutil.copytree(HERE / "fixtures" / codename, root)
        return root

    def test_hinoki_removes_extras_and_su(self):
        root = self.tree("hinoki")
        adapt("hinoki", root)
        device = (root / "device/sony/hinoki/device.mk").read_text()
        for name in ("DeviceInfoHW", "DuckDuckGo", "KernelAdiutor"):
            self.assertNotIn(name, device)
        self.assertRegex(device, r"PRODUCT_PACKAGES \+= \\\n    HinokiBusyBox\n")
        board = (root / "device/sony/mt6757-common/BoardConfigCommon.mk").read_text()
        self.assertIn("\nWITH_SU := false\n", board)
        self.assertNotIn("WITH_SU := true", board)

    def test_laurel_product_is_renamed(self):
        root = self.tree("laurel_sprout")
        adapt("laurel_sprout", root)
        device = root / "device/xiaomi/laurel_sprout"
        self.assertFalse((device / "lineage_laurel_sprout.mk").exists())
        product = (device / "yiuos_laurel_sprout.mk").read_text()
        self.assertIn("PRODUCT_NAME := yiuos_laurel_sprout", product)
        self.assertIn("vendor/yiuos/config/common_full_phone.mk", product)
        self.assertNotIn("lineage_laurel_sprout", product)
        self.assertIn("$(LOCAL_DIR)/yiuos_laurel_sprout.mk",
                      (device / "AndroidProducts.mk").read_text())

    def test_laurel_rewrites_vendor_paths_in_common_and_hardware(self):
        root = self.tree("laurel_sprout")
        for name in ("device/xiaomi/sm6125-common/common.mk", "hardware/xiaomi/x/Android.bp"):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("include vendor/lineage/x\n")
            adapt("laurel_sprout", root)
            self.assertEqual(path.read_text(), "include vendor/yiuos/x\n")

    def test_google_background_hosts_are_blocked(self):
        for codename in ("hinoki", "laurel_sprout"):
            root = self.tree(codename)
            adapt(codename, root)
            hosts = (root / "system/core/rootdir/etc/hosts").read_text()
            self.assertTrue(hosts.startswith("127.0.0.1       localhost\n"))
            self.assertIn("\n0.0.0.0 supl.google.com\n", hosts)

    def test_statistics_box_starts_unticked(self):
        name = ("packages/apps/SetupWizard/src/org/lineageos/setupwizard/"
                "LineageSettingsActivity.java")
        for codename in ("hinoki", "laurel_sprout"):
            root = self.tree(codename)
            adapt(codename, root)
            text = (root / name).read_text()
            self.assertIn("=\n                myPageBundle.containsKey(KEY_SEND_METRICS) && ", text)
            self.assertNotIn("!myPageBundle.containsKey(KEY_SEND_METRICS)", text)

    def test_hinoki_product_gets_the_phone_build_settings(self):
        # LineageOS only adds its kernel and recovery settings for names it knows.
        root = self.tree("hinoki")
        adapt("hinoki", root)
        script = (f"source '{root}/build/make/envsetup.sh'; gettop() {{ echo /x; }}; "
                  "get_build_var() { :; }; check_product yiuos_hinoki; echo $LINEAGE_BUILD")
        result = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        self.assertEqual(result.stdout.strip(), "hinoki", result.stderr)

    def test_hinoki_has_no_lineage_updater(self):
        root = self.tree("hinoki")
        adapt("hinoki", root)
        text = (root / "vendor/lineage/config/common.mk").read_text()
        self.assertNotRegex(text, r"(?m)^    Updater\b")
        self.assertIn("    LineageSetupWizard\n\n", text)

    def test_laurel_has_no_qualcomm_usage_reporting(self):
        root = self.tree("laurel_sprout")
        adapt("laurel_sprout", root)
        product = (root / "vendor/xiaomi/sm6125-common/sm6125-common-vendor.mk").read_text()
        code = re.sub(r"(?m)^#.*", "", product)
        for name in ("QCC-TR-UI", "qcc-trd", "init.qdmastats.rc", "qccvndhal@1.0-service"):
            self.assertNotIn(name, code)
        # The GPS time program is linked to this library.
        self.assertIn("libqcc_file_agent", code)
        manifest = root / "device/xiaomi/sm6125-common/manifest.xml"
        names = [node.text for node in ET.parse(manifest).iter("name")]
        self.assertNotIn("vendor.qti.hardware.qccvndhal", names)
        self.assertIn("vendor.qti.hardware.qseecom", names)

    def test_hinoki_has_no_sony_diagnostics_collector(self):
        root = self.tree("hinoki")
        adapt("hinoki", root)
        text = (root / "vendor/sony/mt6757-common/mt6757-common-vendor.mk").read_text()
        code = re.sub(r"(?m)^#.*", "", text)
        for name in ("bin/iddd:", "idd-logreader", "idd_report.pem"):
            self.assertNotIn(name, code)
        self.assertIn("vendor.semc.system.idd@1.0-service", code)

    def test_hinoki_asks_before_trusting_a_computer(self):
        root = self.tree("hinoki")
        adapt("hinoki", root)
        text = (root / "device/sony/mt6757-common/mt6757.mk").read_text()
        self.assertIn("    ro.adb.secure=1\n", text)
        self.assertNotIn("ro.adb.secure=0", text)

    def test_unknown_tracker_layout_stops_the_build(self):
        root = self.tree("laurel_sprout")
        path = root / "vendor/xiaomi/sm6125-common/sm6125-common-vendor.mk"
        path.write_text(path.read_text().replace("    qcc-trd \\\n", ""))
        with self.assertRaisesRegex(AdaptError, "qcc-trd"):
            adapt("laurel_sprout", root)

    def test_second_run_changes_nothing(self):
        for codename in ("hinoki", "laurel_sprout"):
            root = self.tree(codename)
            self.assertTrue(adapt(codename, root))
            before = snapshot(root)
            self.assertEqual(adapt(codename, root), [])
            self.assertEqual(snapshot(root), before)

    def test_missing_line_is_named_and_nothing_is_written(self):
        root = self.tree("hinoki")
        board = root / "device/sony/mt6757-common/BoardConfigCommon.mk"
        board.write_text(board.read_text().replace("WITH_SU := true", ""))
        before = snapshot(root)
        with self.assertRaisesRegex(AdaptError, "BoardConfigCommon.mk"):
            adapt("hinoki", root)
        self.assertEqual(snapshot(root), before)

    def test_missing_file_is_named(self):
        root = self.tree("laurel_sprout")
        (root / "device/xiaomi/laurel_sprout/AndroidProducts.mk").unlink()
        with self.assertRaisesRegex(AdaptError, "AndroidProducts.mk"):
            adapt("laurel_sprout", root)

    def test_unknown_device(self):
        with self.assertRaisesRegex(AdaptError, "pixel"):
            adapt("pixel", self.tree("hinoki"))


if __name__ == "__main__":
    unittest.main()
