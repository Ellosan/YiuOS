# Device Bases Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce YiuOS-branded, flashable builds for the Mi A3 (Android 16) and Xperia XA1 (Android 10) with one command on a borrowed Windows 11 PC (WSL2).

**Architecture:** Each phone has a manifest and an entry in a small device table. `adapt.py` edits the synced device sources to use YiuOS; `build-rom.sh` checks the PC, syncs, adapts, builds in a container and collects the results. Everything except the full build is tested here and in CI.

**Tech Stack:** Python 3 standard library (`unittest`), Bash, Docker, `repo`, LineageOS 17.1 and 23.2.

**Spec:** `docs/superpowers/specs/2026-12-24-device-bases-design.md`

## Global Constraints

- Devices: `hinoki` (G3112, LineageOS 17.1) and `laurel_sprout` (M1906F9SH, LineageOS 23.2).
- XA1 stock firmware baseline: `48.1.A.2.112`. XA1 device revisions come from Kejlo523's `local_manifest-pinned.xml` (V27).
- No private keys, IMEIs or serial numbers in git. Development builds use test keys.
- Do not touch the `yiuos/xperia-native` branch.
- XA1 builds exclude DeviceInfoHW, KernelAdiutor, DuckDuckGo and the built-in `su`.
- XA1 stage 1 ships the LineageOS launcher: Android 10 recents depend on it. Yiu Home is removed.
- No Google apps, services or background servers; no tracking. Values are in the spec's privacy table.
- A ROM is "working" only after the phone checklist is filled in.

## Review Focus

- PC has too little disk or RAM: stop before downloading and state what is needed (Task 4).
- Build is interrupted and run again: adapting twice changes nothing more (Task 2).
- Upstream renames a file or line that adapt expects: fail and name it, never build a half-branded ROM (Task 2).
- Build path contains a space: refuse with a clear message (Task 4).
- Build for one phone is flashed to the other: collected files carry the device name, and the guide checks it before flashing (Tasks 4 and 6).

## File map

| File | Responsibility |
| --- | --- |
| `manifests/hinoki-17.1.xml` | XA1 sources, pinned; replaces `hinoki-15.1.xml` |
| `manifests/laurel_sprout-23.2.xml` | Mi A3 sources, moved out of `crave-build.sh` |
| `tools/devices/devices.py` | Device table |
| `tools/devices/adapt.py` | Edits to synced sources |
| `tools/devices/build-rom.sh` | Runs on the PC: checks, container, collection |
| `tools/devices/build-inside.sh` | Runs in the container: sync, adapt, build |
| `ci/builder/Dockerfile` | Build container; replaces `ci/hinoki/` |
| `legacy/hinoki/{AndroidProducts,yiuos_hinoki,product}.mk` | XA1 Android 10 product |
| `tests/devices/` | Tests |
| `docs/devices/{hinoki,laurel_sprout}.md` | Backup, install, recovery, checklist |

---

### Task 1: Manifests and device table

**Files:** Create both manifests, `tools/devices/devices.py`, `tests/devices/test_manifests.py`. Delete `manifests/hinoki-15.1.xml`.

**Interfaces:** Produces `DEVICES: dict[str, Device]`, where `Device` is a frozen dataclass with `codename`, `branch`, `manifest`, `lunch`, `min_disk_gib`, `min_ram_gib`. Running `python3 tools/devices/devices.py CODENAME FIELD` prints one field, and exits 2 for an unknown device or field.

- [ ] **Step 1: Write failing tests**

```python
self.assertEqual(DEVICES["hinoki"].branch, "lineage-17.1")
self.assertEqual(DEVICES["hinoki"].lunch, "yiuos_hinoki-userdebug")
self.assertEqual(DEVICES["laurel_sprout"].branch, "lineage-23.2")
self.assertEqual(DEVICES["laurel_sprout"].lunch, "yiuos_laurel_sprout-bp4a-userdebug")
self.assertEqual((hinoki.min_disk_gib, hinoki.min_ram_gib), (200, 16))
self.assertEqual((laurel.min_disk_gib, laurel.min_ram_gib), (400, 24))
# every kejlo523 project in the hinoki manifest:
self.assertRegex(project.get("revision"), r"^[0-9a-f]{40}$")
self.assertIn("vendor/lineage", hinoki_paths)
# laurel_sprout manifest paths:
self.assertEqual(laurel_paths, {"device/xiaomi/laurel_sprout", "device/xiaomi/sm6125-common",
    "kernel/xiaomi/sm6125", "hardware/xiaomi", "vendor/xiaomi/laurel_sprout"})
```

- [ ] **Step 2:** Run `python3 -m unittest discover -s tests/devices -v`. Expected: import error.
- [ ] **Step 3:** Add the manifests and table. `hinoki-17.1.xml` is the upstream pinned manifest plus a comment naming its source commit `d3eda66`.
- [ ] **Step 4:** Re-run. Expected: OK.
- [ ] **Step 5:** Commit: `Add pinned manifests for the XA1 and Mi A3`.

### Task 2: Source adapter

**Files:** Create `tools/devices/adapt.py`, `tests/devices/test_adapt.py`, and fixtures copied from the upstream files being edited.

**Interfaces:** Produces `adapt(codename: str, root: pathlib.Path) -> list[pathlib.Path]` (files changed) and `AdaptError`. CLI: `adapt.py CODENAME ANDROID_ROOT`, exit 1 on `AdaptError`.

Edits:

- `hinoki`: remove `DeviceInfoHW`, `DuckDuckGo` and `KernelAdiutor` from `device/sony/hinoki/device.mk`, keeping `HinokiBusyBox`; set `WITH_SU := false` in `device/sony/mt6757-common/BoardConfigCommon.mk`.
- `laurel_sprout`: rename `lineage_laurel_sprout.mk` to `yiuos_laurel_sprout.mk`, update names in it and in `AndroidProducts.mk`, and replace `vendor/lineage/` with `vendor/yiuos/` in `.mk` and `.bp` files under the manifest's device and hardware paths. The shared `apply-yiuos-buildsystem.sh` still handles `build/make`.

- [ ] **Step 1: Write failing tests**

```python
def test_hinoki_removes_extras_and_su(self): ...   # three names absent, HinokiBusyBox present, WITH_SU := false
def test_laurel_product_is_renamed(self): ...      # yiuos_ file exists, lineage_ file gone, no "vendor/lineage/" left
def test_second_run_changes_nothing(self):
    adapt(codename, root); self.assertEqual(adapt(codename, root), [])
def test_missing_line_is_an_error(self):           # delete WITH_SU from the fixture
    with self.assertRaisesRegex(AdaptError, "BoardConfigCommon.mk"): adapt("hinoki", root)
def test_failure_writes_nothing(self): ...         # file bytes are unchanged after AdaptError
```

- [ ] **Step 2:** Run the tests. Expected: import error.
- [ ] **Step 3:** Implement. Compute every edit first, then write.
- [ ] **Step 4:** Re-run. Expected: OK. Also run it on fresh clones of the real device repositories.
- [ ] **Step 5:** Commit: `Add source adapter for YiuOS devices`.

### Task 3: XA1 Android 10 product

**Files:** Modify the three `legacy/hinoki/*.mk` files, `vendorsetup.sh` and `tools/hinoki/prepare-assets.sh`. Delete `legacy/hinoki/apps/`, `tools/hinoki/{build,ci-build,compile-launcher}.sh`, `tools/hinoki/validate.py` and `tools/hinoki/test-stubs/`. Create `tests/devices/test_hinoki_product.py`.

- [ ] **Step 1: Write failing tests**

```python
self.assertIn("device/sony/hinoki/lineage_hinoki.mk", product)
self.assertIn("PRODUCT_NAME := yiuos_hinoki", product)
self.assertIn("PRODUCT_MODEL := Xperia XA1", product)
self.assertIn("$(TARGET_COPY_OUT_PRODUCT)/media/bootanimation.zip", assets_mk)
self.assertIn("ro.yiuos.build.version=17.1", assets_mk)
self.assertNotIn("YiuHome", assets_mk)
self.assertIn("yiuos_hinoki-userdebug", android_products)   # COMMON_LUNCH_CHOICES
# after prepare-assets.sh:
self.assertEqual(zip_infos["desc.txt"].compress_type, zipfile.ZIP_STORED)
self.assertTrue(desc.startswith("720 240 60\n"))
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Edit the product files. Keep upstream's `BUILD_FINGERPRINT`. Drop the 8.1 lunch entry from `vendorsetup.sh`.
- [ ] **Step 4:** Re-run. Expected: OK.
- [ ] **Step 5:** Commit: `Move the XA1 product to Android 10`.

### Task 3b: Privacy

**Files:** Create `overlay/privacy/{common,android10,android16}/`, `config/privacy.mk`, `tools/devices/hosts-block.txt`, `tools/devices/check_privacy.py` and `tests/devices/test_privacy.py`. Modify `config/common.mk`, `config/common_mobile_full.mk`, `overlay/common/frameworks/base/core/res/res/values/config.xml`, `legacy/hinoki/yiuos_hinoki.mk` and `adapt.py`.

**Interfaces:** Produces `check_privacy.find_forbidden(product_out: pathlib.Path) -> list[str]`; CLI `check_privacy.py PRODUCT_OUT` exits 1 and lists offending paths. `adapt()` also appends `hosts-block.txt` to `system/core/rootdir/etc/hosts` for both devices.

- [ ] **Step 1: Write failing tests** that parse the overlays and assert every value in the spec's privacy table for each Android version, that no overlay value contains `google`, `gstatic` or `8.8.8.8`, that `WITH_GMS=true` is an error, that `common.mk` sets no `clientidbase`, that `supl.google.com` is blocked but `www.google.com` is not, and that `find_forbidden` reports `GmsCore`, `Phonesky` and `GoogleServicesFramework` but not an ordinary app.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement with resource names taken from the real sources: `config_ntpServer` on Android 10, `config_ntpServers` on Android 16, and `config_captive_portal_*` in NetworkStack on both.
- [ ] **Step 4:** Re-run. Expected: OK.
- [ ] **Step 5:** Commit: `Remove Google services and trackers`.

### Task 4: One-command builder

**Files:** Create `tools/devices/build-rom.sh`, `tools/devices/build-inside.sh`, `ci/builder/Dockerfile`, `tests/devices/test_build_rom.py`. Delete `ci/hinoki/`.

**Interfaces:** `build-rom.sh [--check] CODENAME WORKDIR`. `--check` runs the PC checks only. Results go to `WORKDIR/output/CODENAME/`: the install ZIP, `boot.img`, `recovery.img` (hinoki only), `sources.xml` from `repo manifest -r`, `build.log` and `SHA256SUMS`. ZIP name: `YiuOS-<YYYYMMDD>-UNOFFICIAL-<codename>.zip`.

- [ ] **Step 1: Write failing tests** using fake `df`, `docker` and `uname` on `PATH`, plus `YIUOS_MEMINFO` pointing to a sample memory file:

```python
def test_low_disk_stops(self): ...        # exit 1; stderr contains "400" and "disk"
def test_low_ram_stops(self): ...         # exit 1; stderr contains "24" and "RAM"
def test_space_in_path_stops(self): ...   # exit 1; stderr contains "space"
def test_windows_drive_stops(self): ...   # /mnt/c/x: exit 1; stderr contains "Linux disk"
def test_low_swap_stops(self): ...        # laurel_sprout needs RAM + swap >= 48 GiB; stderr contains "swap"
def test_unknown_device_stops(self): ...  # exit 2
def test_missing_docker_stops(self): ...  # exit 1; stderr contains "Docker"
def test_check_does_not_start_docker_run(self): ...
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. An existing `.repo` in `WORKDIR/CODENAME` lowers the disk requirement to 100 GiB. The container runs as the calling user. Each device has its own source folder. `build-inside.sh` hides this repository's Android 16 `Android.bp`, `build/core/*.mk` and `build/tasks/*.mk` files for `hinoki` only, by building from a copy of `vendor/yiuos` without them.
- [ ] **Step 4:** Re-run the tests, then `bash -n` and `shellcheck` on both scripts. Expected: OK, no errors.
- [ ] **Step 5:** Commit: `Add one-command ROM builder`.

### Task 5: CI and Crave use the same pieces

**Files:** Modify `tools/crave-build.sh`. Rename `.github/workflows/hinoki.yml` to `.github/workflows/devices.yml`.

- [ ] **Step 1:** Add a test that `crave-build.sh` contains no `<project` text and calls `adapt.py`. Run it. Expected: FAIL.
- [ ] **Step 2:** Make Crave use the manifest file and `adapt.py`. Replace the workflow with one hosted job that runs the tests and `shellcheck`. Remove the self-hosted build job, since the PC runs `build-rom.sh` directly.
- [ ] **Step 3:** Run all tests. Expected: OK. Push and confirm the workflow passes.
- [ ] **Step 4:** Commit: `Share device setup between CI, Crave and local builds`.

### Task 6: Phone guides

**Files:** Create `docs/devices/hinoki.md` and `docs/devices/laurel_sprout.md`. Replace `legacy/hinoki/README.md` with a link. Update the README.

- [ ] **Step 1:** Confirm from the LineageOS wiki the Mi A3's required stock firmware and its install steps. Record the source link and date.
- [ ] **Step 2:** Write each guide in this order: confirm the model, back up, prepare the way back, check `SHA256SUMS` and the codename in the filename, start the new recovery, install, first boot, recover from a failed boot. The Mi A3 guide covers its A/B layout, where recovery is part of `boot`. The XA1 guide states that Resurrection Remix data is erased and that dual SIM is incomplete.
- [ ] **Step 3:** Add the spec's hardware checklist to each guide, every item marked `untested`, plus the network traffic check. Write `docs/devices/build-pc.md` for Windows 11.
- [ ] **Step 4:** Commit: `Add install guides and hardware checklists`.

### Task 7: Real builds and phone tests (needs people)

- [ ] **Step 1:** On the friend's PC, run `build-rom.sh --check` for both phones.
- [ ] **Step 2:** Build `laurel_sprout`, then `hinoki`. On failure, send `build.log`; fix the cause with a regression test where one is possible.
- [ ] **Step 3:** The phone owner follows the guide, boots each phone twice and reports the checklist.
- [ ] **Step 4:** Record results as working, partly working or broken. Stage 1 is done when boot, touch, display, charging, Wi-Fi and calls on at least one SIM work on both phones.
