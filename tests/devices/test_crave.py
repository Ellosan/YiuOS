import pathlib
import subprocess
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[2] / "tools/crave-build.sh"


class CraveTest(unittest.TestCase):
    def test_shares_the_source_list_and_adapter(self):
        text = SCRIPT.read_text()
        self.assertNotIn("<project", text)
        self.assertIn("manifests/laurel_sprout-23.2.xml", text)
        self.assertIn("vendor/yiuos/tools/devices/adapt.py", text)

    def test_unsupported_device_stops_before_downloading(self):
        # The XA1 needs Android 10 sources, which this script does not use.
        result = subprocess.run(["bash", SCRIPT], capture_output=True, text=True,
                                env={"PATH": "/usr/bin:/bin", "YIUOS_DEVICE": "hinoki"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("hinoki", result.stderr)


if __name__ == "__main__":
    unittest.main()
