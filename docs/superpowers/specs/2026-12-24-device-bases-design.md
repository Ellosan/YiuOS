# YiuOS on the Xperia XA1 and Mi A3: stage 1, bootable bases

Status: draft, awaiting owner approval.

## Intent

YiuOS should be one MiOS-style system (not a MIUI lookalike) on two phones:

- Sony Xperia XA1 Dual, `hinoki`, G3112, unlocked
- Xiaomi Mi A3, `laurel_sprout`, M1906F9SH (global)

No confirmed MiOS screenshots were found, so the interface will be original
work. The interface gets its own design (stage 2). This document covers only
the systems it will run on.

## Order of work

1. **Bases (this document):** YiuOS boots on the Mi A3 (Android 16) and the
   XA1 (Android 10).
2. **Interface:** the YiuOS look on both phones.
3. **XA1 on Android 13:** a kernel trial can start once the Android 10 build
   boots. It does not wait for stage 2 to finish.

## Approaches considered for the XA1

| Approach | Trade-off |
| --- | --- |
| **A. Android 10, then 13 (chosen by the owner)** | Usable sooner, with a fallback; some interface work is repeated |
| B. Straight to Android 13 | No Android 10 work; may be unusable for a long time |
| C. Stay on Android 10 | Lowest risk; app support ages |

## Goals

- A flashable, YiuOS-branded build for each phone, made by a repeatable script.
- Backup, install and recovery instructions for each phone.
- A hardware checklist filled in from the real phones.

## Not in this stage

- New home screen, control centre, lock screen or settings design.
- Any Android 13 code.
- Google apps, over-the-air updates, or a public release.

## This would be a failure

- Calling a ROM working because it compiled.
- Install steps without a tested way back.
- Private signing keys, IMEIs or serial numbers in the repository.

## Xperia XA1 (Android 10)

- Base: LineageOS 17.1 plus the Kejlo523 hinoki sources, using the revisions
  in that project's `local_manifest-pinned.xml` (V27, 2026-09-21).
- That manifest does not pin the ordinary LineageOS projects. Save the output of
  `repo manifest -r` with every build so it can be repeated.
- Keep Kejlo523's `vendor/lineage` fork. `yiuos_hinoki` inherits
  `lineage_hinoki` and adds the YiuOS name, wallpaper and boot animation.
- Replace the Android 8.1 product. It stays available in git history.
- Keep the current isolation of this repository's Android 16 build files, since
  Android 10 cannot be assumed to parse them.
- Stock firmware baseline: 48.1.A.2.112.
- Keep Yiu Home if it runs on Android 10; otherwise ship the LineageOS launcher
  until stage 2.
- Known upstream gaps: dual SIM is incomplete, hardware video decoding is off,
  and NFC is limited to basic polling. Record them; fixing them is not in this
  stage.
- Leave the separate `yiuos/xperia-native` branch untouched.

## Mi A3 (Android 16)

- Base: LineageOS 23.2 and the device sources already listed in
  `tools/crave-build.sh`. All of those branches existed on 2026-12-24.
- That script edits the LineageOS device files to use the YiuOS product. No
  record of a completed Mi A3 build was found, so treat it as unproven.
- Move the device list out of the script into its own manifest.
- Confirm the required stock firmware before writing install steps.

## Building and testing

- The current cloud session (15 GB RAM, 60 GB free disk) cannot build a full
  ROM. It can run script, manifest and app checks.
- Full builds need Crave or a Linux PC. The repository's current guidance is
  32 GB RAM, with about 180 GB disk for the old XA1 build and 400 GB for
  Android 16.
- Development builds use test keys. Release keys stay outside git.
- Order on each phone: back up, confirm the way back to the current system,
  start the new recovery, then install. Installing YiuOS over Resurrection
  Remix will erase the phone's data.

A base is done when it boots twice in a row and these have been checked on the
phone, with each result recorded as working, partly working or broken:

- touch, display, sound, charging
- calls, SMS and mobile data on each SIM
- Wi-Fi, Bluetooth, GPS
- front and rear cameras, video playback
- fingerprint (Mi A3), NFC (XA1), storage encryption

Boot, touch, display, charging, Wi-Fi, and calls on at least one SIM must work.

## Left to the builder

Script layout, container image, CI wiring, and how the two device manifests are
validated.

## Calls made without asking the owner

- The Mi A3 is first in line for builds because LineageOS hosts sources
  for it on the Android version YiuOS uses; XA1 preparation can run alongside it.
- The upstream extras (Device Info HW, Kernel Adiutor, DuckDuckGo) and the
  built-in `su` are left out of the YiuOS XA1 build.
