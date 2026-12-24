"""Runs the real container script against a tiny pretend Android tree."""

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

ENVSETUP = """
lunch() { echo "lunch $1" >> "$TEST_LOG"; [ "$1" = "$EXPECT_LUNCH" ]; }
m() {
    echo "m $*" >> "$TEST_LOG"
    [ -z "${FAIL_BUILD:-}" ] || return 1
    out="out/target/product/$TEST_DEVICE"; mkdir -p "$out/system/app/Jelly"
    touch "$out/system/app/Jelly/Jelly.apk"
    [ -z "${ADD_GOOGLE:-}" ] || touch "$out/system/app/Jelly/GmsCore.apk"
    echo rom > "$out/$TEST_ZIP"; echo boot > "$out/boot.img"; echo rec > "$out/recovery.img"
}
"""


class BuildInsideTest(unittest.TestCase):
    def run_build(self, codename, lunch, zip_name, prepare=None, **extra):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = pathlib.Path(temp.name) / "work"
        self.source = self.work / codename
        shutil.copytree(HERE / "fixtures" / codename, self.source)
        make = self.source / "build/make"
        (make / "core").mkdir(parents=True)
        (make / "target/product/gsi").mkdir(parents=True)
        (make / "envsetup.sh").touch()
        (make / "core/pathmap.mk").write_text("")
        (make / "core/config.mk").write_text("")
        (make / "target/product/gsi/Android.bp").write_text("")
        (self.source / "build/envsetup.sh").write_text(ENVSETUP)
        if prepare:
            prepare(self.source)
        fake_bin = pathlib.Path(temp.name) / "bin"
        fake_bin.mkdir()
        self.log = pathlib.Path(temp.name) / "log"
        self.log.write_text("")
        repo = fake_bin / "repo"
        repo.write_text('#!/bin/bash\necho "repo $*" >> "$TEST_LOG"\n'
                        'if [ "$1" = manifest ]; then echo "<manifest/>" > "${@: -1}"; fi\n')
        repo.chmod(0o755)
        env = {**os.environ, "PATH": f"{fake_bin}:{os.environ['PATH']}", "HOME": temp.name,
               "YIUOS_ROOT": str(ROOT), "WORK_ROOT": str(self.work), "BUILD_JOBS": "2",
               "TEST_LOG": str(self.log), "TEST_DEVICE": codename, "TEST_ZIP": zip_name,
               "EXPECT_LUNCH": lunch, **extra}
        result = subprocess.run(["bash", ROOT / "tools/devices/build-inside.sh", codename],
                                capture_output=True, text=True, env=env)
        self.output = self.work / "output" / codename
        return result

    def hinoki(self, **extra):
        return self.run_build("hinoki", "yiuos_hinoki-userdebug",
                              "lineage-17.1-20261224-UNOFFICIAL-hinoki.zip", **extra)

    def laurel(self, **extra):
        return self.run_build("laurel_sprout", "yiuos_laurel_sprout-bp4a-userdebug",
                              "YiuOS-23.2-20261224-UNOFFICIAL-laurel_sprout.zip", **extra)

    def names(self):
        return sorted(p.name.replace(p.name.split("-")[1], "DATE")
                      if p.suffix == ".zip" else p.name for p in self.output.iterdir())

    def test_hinoki(self):
        result = self.hinoki()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.names(), [
            "SHA256SUMS", "YiuOS-DATE-UNOFFICIAL-hinoki.zip", "boot.img", "build.log",
            "recovery.img", "sources.xml"])
        subprocess.run(["sha256sum", "--check", "--strict", "SHA256SUMS"],
                       cwd=self.output, check=True, capture_output=True)
        self.assertIn("-b lineage-17.1", self.log.read_text())
        # Android 10 cannot read this repository's Android 16 build files.
        vendor = self.source / "vendor/yiuos"
        self.assertEqual([p.name for p in vendor.iterdir()], ["legacy"])
        self.assertTrue((vendor / "legacy/hinoki/generated/bootanimation.zip").is_file())
        self.assertTrue((self.source / ".repo/local_manifests/device.xml").is_file())

    def test_laurel(self):
        result = self.laurel()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("recovery.img", self.names())
        self.assertIn("m -j2 bacon", self.log.read_text())
        self.assertTrue((self.source / "vendor/yiuos/config/common.mk").is_file())
        self.assertFalse((self.source / "vendor/yiuos/.git").exists())
        self.assertIn('remove-project name="LineageOS/android_vendor_lineage"',
                      (self.source / ".repo/local_manifests/yiuos.xml").read_text())

    def test_continues_after_an_interrupted_run(self):
        def interrupted(source):
            project = source / "system/core"
            gitdir = source / ".repo/projects/system/core.git"
            gitdir.parent.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", f"--separate-git-dir={gitdir}", project], check=True)
            git = ["git", "-C", project, "-c", "user.name=t", "-c", "user.email=t@t"]
            subprocess.run([*git, "add", "."], check=True)
            subprocess.run([*git, "commit", "-qm", "x"], check=True)
            (gitdir / "index.lock").touch()
            # A project too damaged to reset is downloaded again instead.
            broken = source / "device/xiaomi/broken"
            (broken / ".git").mkdir(parents=True)
        result = self.laurel(prepare=interrupted)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.source / "device/xiaomi/broken").exists())

    def test_failed_build_publishes_nothing_flashable(self):
        result = self.laurel(FAIL_BUILD="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual([p.name for p in self.output.iterdir()], ["build.log"])

    def test_google_app_blocks_the_result(self):
        result = self.laurel(ADD_GOOGLE="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("GmsCore.apk", result.stdout + result.stderr)
        self.assertEqual([p.name for p in self.output.iterdir()], ["build.log"])


if __name__ == "__main__":
    unittest.main()
