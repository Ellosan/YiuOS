"""LineageOS's build system must treat YiuOS products as its own."""

import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

# Lines from LineageOS/android_build at lineage-23.2.
UPSTREAM = {
    "envsetup.sh": ". $ANDROID_BUILD_TOP/vendor/lineage/build/envsetup.sh\n",
    "core/config.mk": "ifneq ($(LINEAGE_BUILD),)\n"
                      "include vendor/lineage/config/BoardConfigLineage.mk\nendif\n"
                      "else ifneq ($(filter vendor/lineage-priv/%,$(CERT)),)\n",
    "core/pathmap.mk": "-include vendor/lineage/build/core/pathmap.mk\n",
    "target/product/gsi/Android.bp": '"Calendar",\n"Gallery2",\n',
}


class BuildSystemTest(unittest.TestCase):
    def test_every_vendor_path_is_ours_and_exists(self):
        with tempfile.TemporaryDirectory() as temp:
            top = pathlib.Path(temp)
            for name, text in UPSTREAM.items():
                path = top / "build/make" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            (top / "vendor").mkdir()
            (top / "vendor/yiuos").symlink_to(ROOT)
            for _ in range(2):
                subprocess.run(["bash", ROOT / "tools/apply-yiuos-buildsystem.sh"],
                               cwd=top, check=True, capture_output=True)
            text = "".join((top / "build/make" / n).read_text() for n in UPSTREAM)
            self.assertNotIn("vendor/lineage", text)
            for path in ("config/BoardConfigYiuOS.mk", "build/core/pathmap.mk",
                         "build/envsetup.sh"):
                self.assertIn(f"vendor/yiuos/{path}", text)
                self.assertTrue((ROOT / path).is_file(), path)

    def test_yiuos_products_count_as_lineage_builds(self):
        script = (f"export ANDROID_BUILD_TOP=/nonexistent; source '{ROOT}/build/envsetup.sh' "
                  "2>/dev/null; gettop() { echo /x; }; _get_build_var_cached() { :; }; "
                  "check_product yiuos_laurel_sprout bp4a; echo \"[$LINEAGE_BUILD]\"; "
                  "check_product aosp_arm64 bp4a; echo \"[$LINEAGE_BUILD]\"")
        result = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        self.assertEqual(result.stdout.split(), ["[laurel_sprout]", "[]"], result.stderr)


if __name__ == "__main__":
    unittest.main()
