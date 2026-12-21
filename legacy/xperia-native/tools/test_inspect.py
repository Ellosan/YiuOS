import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from inspect_base import inspect

class InspectorTest(unittest.TestCase):
    def make(self, path, metadata, entries=()):
        with ZipFile(path, "w") as archive:
            archive.writestr("META-INF/com/android/metadata", metadata)
            for name in entries:
                archive.writestr(name, b"fixture")
        return inspect(path)

    def test_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            info=self.make(Path(tmp)/"rr.zip", "pre-device=hinoki\npost-sdk-level=29\n",
                           ("system.transfer.list",))
            self.assertTrue(info["device_metadata_matches"])
            self.assertTrue(info["api29_metadata_matches"])
            self.assertEqual(info["format"], "block OTA")
            self.assertFalse(info["flash_ready"])

    def test_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            info=self.make(Path(tmp)/"rr.zip","pre-device=hinoki|j5y17lte\npost-sdk-level=28\n",("payload.bin",))
            self.assertFalse(info["device_metadata_matches"])
            self.assertFalse(info["api29_metadata_matches"])
            self.assertFalse(info["flash_ready"])

    def test_duplicate_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                self.make(Path(tmp)/"rr.zip","pre-device=hinoki\npre-device=other\n")

if __name__=="__main__":
    unittest.main()
