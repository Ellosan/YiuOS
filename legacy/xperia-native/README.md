# Yiu System — Xperia Android 10 native preview

This is an experimental **native UI customization module**, not a launcher, fake
SystemUI overlay, complete operating system, or flashable recovery ZIP.
It targets the Android 10 Resurrection Remix 8.7.3 base reported by the owner
of a rooted Xperia XA1 G3112. It leaves the existing ROM, kernel, recovery, vendor
drivers, radio and original signed APKs intact. The Android 8.1 hinoki build
under `legacy/hinoki` and the main YiuOS distribution are unchanged.

The native approach uses the legacy Xposed API on a compatible LSPosed framework
to customize Android's actual SystemUI and Settings in memory. No full Android
build or Android platform signing key is needed. It has no network permission,
no root commands, no telemetry, no overlay permission and no launcher HOME
activity. It does not change screen credentials, lock/unlock logic, emergency
calls, permissions, accessibility services, sensors, status values or security
settings. UI styling is deliberately distinguishable from proprietary interfaces.

## Scope of this preview

| Surface | Native implementation | Notes |
| --- | --- | --- |
| Quick settings | rounded-square active backing, copper palette, rounded native QS panel | maintains real state, click/long-click, native brightness |
| Notification shade | native rounded notification backgrounds | preserves grouped zero-radius edges, real notifications, actions |
| Status bar | medium-weight native clock | battery/network icon logic untouched |
| Lock screen | type styling on built-in clock views | authentication untouched; custom clock plugins may not use these views |
| Volume | rounded native rows, sliders tinted using existing state | does not change audio streams or safety policy |
| Power menu | rounds native panels with stock theme colors | does not change actions |
| Settings | native preference row cards, native search rounding | ROM-specific layouts can differ |
| Recents | native thumbnail corner radii on compatible Quickstep | optional launcher scope, no replacement launcher |

The look is warm copper, neutral surfaces, softly rounded geometry, native
dark/light theme-aware colors, and lightweight typography. The module does not
implement an entirely new shade architecture, custom lock-screen engine,
replacement SystemUI binary, framework-wide dialogs, a firmware installer or a
complete MIUI port. All callbacks are guarded, and unsupported classes are skipped.
Changing the real native UI does not mean every hook works on an arbitrary fork.

## Build and verification

The GitHub workflow **YiuOS Xperia native UI preview** uses a standard hosted
runner to build the small APK, not Android itself. It installs SDK 29 and build
tools 35.0.0, fetches Xposed API 82 for compile-only use, compiles Java, creates
DEX, packages resources, aligns and signs the APK with a disposable preview key,
verifies the APK signature and alignment, and verifies module package contents.
The output artifact contains an APK and its SHA-256 checksum. **It is not a
recovery ZIP.** Each new disposable signing key requires uninstalling the old
preview before installing a newer one. A stable release would need a securely
maintained long-term signing key.

Build locally if an Android SDK and JDK are available:

```bash
export XPOSED_API_JAR=/path/to/api-82.jar
bash legacy/xperia-native/tools/test.sh
bash legacy/xperia-native/tools/build.sh
```

Unit checks validate device/API gates and package scope; APK checks validate
package structure, not an actual Android boot. Hooks are based on the published
Resurrection Remix `ten` SystemUI sources, and the LineageOS 17.1 Settings and
Quickstep source shape. They are **not verified against the actual installed
XDA ROM**, and no on-device test has been conducted.

## Installation eligibility and rollback

1. Confirm Settings → About phone reports Android 10/API 29 and G3112 or hinoki.
   Open the preview APK (after a successful CI build) to copy a local
   compatibility report. It does not enable any hooks by itself.
2. Keep the exact working RR installer, a recovery route, and backups of your
   important data. The module is not a full ROM and does not replace recovery.
3. Before enabling hooks, verify your specific root solution and a compatible
   LSPosed version. Upstream LSPosed documents Android 8.1–14 and Magisk 24+
   for its framework variants; root alone does not establish compatibility.
   Do not flash a framework ZIP intended for a different Android version or
   root solution. Do not disable verified boot or SELinux for this module.
4. Only after compatibility is confirmed, enable the module in LSPosed.
   Begin with Settings only; reboot and verify Settings. Then enable SystemUI
   separately and reboot, testing both locked and unlocked status/shade,
   notification actions, brightness, media volume, power menu and rotation.
   Optionally add the existing Quickstep launcher if it is com.android.launcher3.
5. Rollback: disable the module in LSPosed and reboot; uninstall it if desired.
   Prepare a root-framework-specific recovery plan before activation in case the
   device fails to reach the launcher. No generic recovery flash is provided.
   Do not activate if you cannot reliably recover the existing RR build.

Module logs use the prefix `YiuSystem:` and report registered/missing hook
targets without notification text. The diagnostic activity can copy model, SDK,
ABI and build fingerprint; it makes no network requests.

## Preparing a real RR-based custom ROM

For a future integrated recovery package, the exact base ROM ZIP, SHA-256,
firmware/device metadata, signature strategy, partition/update format and
hardware validation are required. The provided XDA thread URL alone does not
supply the base image. A read-only local inventory tool is included:

```bash
python3 legacy/xperia-native/tools/inspect_base.py /path/to/actual-RR-ROM.zip
```

It detects file/block/payload format, records SHA-256 and reads metadata if
present. Its output always reports `flash_ready: false`; an OTA metadata match
does not establish authenticity or boot safety. It never writes to the archive.
We deliberately do not create a repacked OTA, fabricate signature compatibility,
or silently bundle a root framework. The existing RR base remains the safest
starting point rather than guessing partition addresses or replacing binaries
from a different Android release.

### References

- RR Android 10: https://github.com/ResurrectionRemix/android_frameworks_base/tree/ten/packages/SystemUI
- LineageOS 17.1 reference: https://github.com/LineageOS/android_frameworks_base/tree/lineage-17.1
- LSPosed framework and prerequisites: https://github.com/LSPosed/LSPosed
- Xposed API: https://api.xposed.info/reference/packages.html

Apache-2.0 for new project code.
