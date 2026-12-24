import pathlib
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/devices"))
from devices import DEVICES  # noqa: E402


def projects(codename):
    tree = ET.parse(ROOT / DEVICES[codename].manifest)
    return {p.get("path"): p for p in tree.getroot().findall("project")}


class DeviceTableTest(unittest.TestCase):
    def test_devices(self):
        hinoki, laurel = DEVICES["hinoki"], DEVICES["laurel_sprout"]
        self.assertEqual(hinoki.branch, "lineage-17.1")
        self.assertEqual(hinoki.lunch, "yiuos_hinoki-userdebug")
        self.assertEqual((hinoki.min_disk_gib, hinoki.min_ram_gib), (200, 16))
        self.assertEqual(laurel.branch, "lineage-23.2")
        self.assertEqual(laurel.lunch, "yiuos_laurel_sprout-bp4a-userdebug")
        self.assertEqual((laurel.min_disk_gib, laurel.min_ram_gib), (400, 24))

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, ROOT / "tools/devices/devices.py", *args],
            capture_output=True, text=True)

    def test_cli_prints_one_field(self):
        self.assertEqual(self.cli("hinoki", "branch").stdout, "lineage-17.1\n")

    def test_cli_rejects_unknown_names(self):
        self.assertEqual(self.cli("pixel", "branch").returncode, 2)
        self.assertEqual(self.cli("hinoki", "colour").returncode, 2)


class ManifestTest(unittest.TestCase):
    def test_hinoki_sources_are_pinned(self):
        found = projects("hinoki")
        for path in ("vendor/lineage", "device/sony/hinoki", "kernel/sony/mt6757"):
            self.assertIn(path, found)
        for path, project in found.items():
            self.assertRegex(project.get("revision"), r"^[0-9a-f]{40}$", path)

    def test_laurel_sources(self):
        found = projects("laurel_sprout")
        self.assertEqual(set(found), {
            "device/xiaomi/laurel_sprout", "device/xiaomi/sm6125-common",
            "kernel/xiaomi/sm6125", "hardware/xiaomi",
            "vendor/xiaomi/laurel_sprout", "vendor/xiaomi/sm6125-common"})
        self.assertEqual({p.get("revision") for p in found.values()}, {"lineage-23.2"})


if __name__ == "__main__":
    unittest.main()
