import pathlib
import shutil
import struct
import subprocess
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
HINOKI = ROOT / "legacy/hinoki"


class ProductTest(unittest.TestCase):
    def test_product_uses_the_android_10_base(self):
        product = (HINOKI / "yiuos_hinoki.mk").read_text()
        self.assertIn("device/sony/hinoki/lineage_hinoki.mk", product)
        self.assertIn("PRODUCT_NAME := yiuos_hinoki", product)
        self.assertIn("PRODUCT_MODEL := Xperia XA1", product)
        self.assertNotIn("BUILD_FINGERPRINT", product)

    def test_assets_and_properties(self):
        text = (HINOKI / "product.mk").read_text()
        self.assertIn("$(TARGET_COPY_OUT_PRODUCT)/media/bootanimation.zip", text)
        self.assertIn("ro.yiuos.build.version=17.1", text)
        self.assertNotIn("YiuHome", text)

    def test_lunch_choice(self):
        self.assertIn("yiuos_hinoki-userdebug", (HINOKI / "AndroidProducts.mk").read_text())


class AssetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        root = pathlib.Path(temp.name)
        for name in ("bootanimation", "legacy", "tools/hinoki",
                     "overlay/common/frameworks/base/core/res/res"):
            shutil.copytree(ROOT / name, root / name)
        subprocess.run(["bash", root / "tools/hinoki/prepare-assets.sh"],
                       check=True, capture_output=True)
        cls.generated = root / "legacy/hinoki/generated"

    def test_boot_animation(self):
        with zipfile.ZipFile(self.generated / "bootanimation.zip") as archive:
            infos = archive.infolist()
            self.assertEqual({i.compress_type for i in infos}, {zipfile.ZIP_STORED})
            self.assertTrue(archive.read("desc.txt").decode().startswith("720 240 60\n"))
            frame = next(i for i in infos if i.filename.endswith(".png"))
            self.assertEqual(struct.unpack(">II", archive.read(frame)[16:24]), (720, 240))

    def test_wallpaper_replaces_every_upstream_size(self):
        # The base ships one per screen density, and a density match beats nodpi.
        res = self.generated / "overlay/frameworks/base/core/res/res"
        self.assertEqual(
            {p.parent.name for p in res.rglob("default_wallpaper.png")},
            {"drawable-nodpi", "drawable-hdpi", "drawable-xhdpi", "drawable-xxhdpi",
             "drawable-xxxhdpi", "drawable-sw600dp-nodpi", "drawable-sw720dp-nodpi",
             "drawable-large-notouch"})


if __name__ == "__main__":
    unittest.main()
