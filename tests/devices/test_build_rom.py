import fcntl
import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
GIB = 1024 * 1024  # in KiB


class BuildRomTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = pathlib.Path(temp.name)
        self.bin = self.temp / "bin"
        self.bin.mkdir()
        self.docker_log = self.temp / "docker.log"
        self.fake("docker", f'echo "$@" >> "{self.docker_log}"')
        self.fake("uname", "echo x86_64")
        self.disk(600)
        self.memory(ram=28, swap=32)

    def fake(self, name, body):
        path = self.bin / name
        path.write_text(f"#!/bin/bash\n{body}\n")
        path.chmod(0o755)

    def disk(self, gib):
        self.fake("df", f"echo header; echo fake 0 0 {gib * GIB} 0% /")

    def memory(self, ram, swap):
        (self.temp / "meminfo").write_text(
            f"MemTotal: {ram * GIB} kB\nSwapTotal: {swap * GIB} kB\n")

    def run_tool(self, *args, **extra):
        env = {**os.environ, **extra, "PATH": f"{self.bin}:{os.environ['PATH']}",
               "YIUOS_MEMINFO": str(self.temp / "meminfo")}
        return subprocess.run(["bash", ROOT / "tools/devices/build-rom.sh", *args],
                              capture_output=True, text=True, env=env)

    def check(self, codename="laurel_sprout", workdir=None):
        return self.run_tool("--check", codename, str(workdir or self.temp / "work"))

    def assert_stops(self, result, *words):
        self.assertEqual(result.returncode, 1, result.stderr)
        for word in words:
            self.assertIn(word, result.stderr)

    def test_good_pc_passes_without_starting_a_build(self):
        for codename in ("hinoki", "laurel_sprout"):
            result = self.check(codename)
            self.assertEqual(result.returncode, 0, result.stderr)
        log = self.docker_log.read_text()
        self.assertNotIn("run", log)
        self.assertNotIn("build", log)
        self.assertFalse((self.temp / "work").exists())

    def test_low_disk_stops(self):
        self.disk(399)
        self.assert_stops(self.check(), "400", "disk")

    def test_full_windows_drive_stops(self):
        # Inside WSL2, df shows the virtual disk's largest size, not the space left.
        drive = self.temp / "c"
        drive.mkdir()
        self.fake("df", f'echo header; case "$2" in "{drive}") echo x 0 0 {200 * GIB};; '
                        f'*) echo x 0 0 {900 * GIB};; esac')
        result = self.run_tool("--check", "laurel_sprout", str(self.temp / "work"),
                               YIUOS_WINDOWS_DRIVE=str(drive))
        self.assert_stops(result, "400", "200", "disk")

    def test_space_ubuntu_already_holds_counts(self):
        # Windows keeps space that Ubuntu freed, but Ubuntu can use it again.
        drive = self.temp / "c"
        drive.mkdir()
        disk = self.temp / "ext4.vhdx"
        with open(disk, "wb") as file:
            file.truncate(450 * 1024**3)
        self.fake("stat", f"echo {450 * 1024**3} {450 * 1024**3 // 512}")
        self.fake("df", f'echo header; case "$2" in "{drive}") echo x 0 0 {120 * GIB};; '
                        f'*) echo x 0 {50 * GIB} {900 * GIB};; esac')
        extra = {"YIUOS_WINDOWS_DRIVE": str(drive)}
        args = ("--check", "laurel_sprout", str(self.temp / "work"))
        self.assert_stops(self.run_tool(*args, **extra), "YIUOS_WSL_DISK", "120")
        result = self.run_tool(*args, **extra, YIUOS_WSL_DISK=str(disk))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_second_build_in_the_same_folder_stops(self):
        work = self.temp / "work"
        work.mkdir()
        with open(work / ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assert_stops(self.run_tool("hinoki", str(work)), "already running")
        self.assertNotIn("run", self.docker_log.read_text())

    def test_stopping_ends_the_container(self):
        self.fake("docker", f'echo "$@" >> "{self.docker_log}"\n[ "$1" != run ] || exit 130')
        result = self.run_tool("hinoki", str(self.temp / "work"))
        self.assertNotEqual(result.returncode, 0)
        lines = self.docker_log.read_text().splitlines()
        self.assertEqual(lines[-1], "rm -f yiuos-build-hinoki")
        run = [l for l in lines if l.startswith("run")][0]
        self.assertIn("--name yiuos-build-hinoki", run)
        self.assertIn("TINI_KILL_PROCESS_GROUP=1", run)

    def test_existing_sources_need_less_disk(self):
        (self.temp / "work/laurel_sprout/.repo").mkdir(parents=True)
        self.disk(150)
        self.assertEqual(self.check().returncode, 0)
        self.disk(99)
        self.assert_stops(self.check(), "100", "disk")

    def test_low_ram_stops(self):
        self.memory(ram=15, swap=64)
        self.assert_stops(self.check(), "24", "RAM")

    def test_low_swap_stops(self):
        self.memory(ram=28, swap=8)
        self.assert_stops(self.check(), "48", "swap")

    def test_ram_reported_slightly_low_is_accepted(self):
        # The system reserves some memory, so 24 GB shows as a little less.
        (self.temp / "meminfo").write_text(
            f"MemTotal: {int(23.4 * GIB)} kB\nSwapTotal: {32 * GIB} kB\n")
        self.assertEqual(self.check().returncode, 0)

    def test_space_in_path_stops(self):
        self.assert_stops(self.check(workdir=self.temp / "my work"), "space")

    def test_windows_drive_stops(self):
        self.assert_stops(self.check(workdir="/mnt/c/yiuos"), "Linux disk")

    def test_wrong_processor_stops(self):
        self.fake("uname", "echo aarch64")
        self.assert_stops(self.check(), "x86_64")

    def test_docker_not_running_stops(self):
        self.fake("docker", "exit 1")
        self.assert_stops(self.check(), "Docker")

    def test_unknown_device_stops(self):
        self.assertEqual(self.check("pixel").returncode, 2)

    def test_missing_arguments_show_usage(self):
        result = self.run_tool("--check")
        self.assertEqual(result.returncode, 2)
        self.assertIn("build-rom.sh", result.stderr)

    def test_build_runs_in_the_container_as_this_user(self):
        result = self.run_tool("hinoki", str(self.temp / "work"))
        self.assertEqual(result.returncode, 0, result.stderr)
        run = [l for l in self.docker_log.read_text().splitlines() if l.startswith("run")][0]
        self.assertIn(f"--user {os.getuid()}:{os.getgid()}", run)
        self.assertIn(f"{ROOT}:/yiuos:ro", run)
        self.assertIn(f"{self.temp}/work:/work", run)
        self.assertTrue(run.endswith("build-inside.sh hinoki"), run)


if __name__ == "__main__":
    unittest.main()
