# YiuOS on the Xiaomi Mi A3 (`laurel_sprout`)

**Status: not built or tested yet.** Android 16, based on LineageOS 23.2.

The steps below follow the
[LineageOS guide for this phone](https://wiki.lineageos.org/devices/laurel_sprout/install/),
read on 2026-12-24. Build the files with [build-pc.md](build-pc.md).

## Before you start

- **The model must be M1906F9SH or M1906F9SI.** Check in Settings > About phone.
- **Stock Android 11 must have been the last stock system installed.** Another
  custom ROM showing "Android 11" does not count. If unsure, go back to stock
  Android 11 first.
- On stock, check that calls, SMS and mobile data work.
- Remove every Google account from the phone.
- **Installing erases everything on the phone.** Copy photos and files to a PC.
- Prepare the way back: download the stock Android 11 fastboot firmware for your
  model and keep it on the PC. **Do not continue without it.**
- Install `adb` and `fastboot` on the PC.
- Check the files. In the folder with the YiuOS files, run
  `sha256sum -c SHA256SUMS`. Every line must say `OK`, and the ZIP name must end
  in `laurel_sprout.zip`.

## Unlock (once)

1. Turn on Developer options, then **OEM unlocking** and **USB debugging**.
2. `adb -d reboot bootloader`
3. `fastboot flashing unlock`, and confirm on the phone. This erases it.

## Install

1. Start fastboot: phone off, hold **Volume Down + Power** until "FASTBOOT"
   appears. `fastboot devices` must list the phone.
2. `fastboot flash boot boot.img`. On this phone, recovery is part of `boot.img`.
3. Do not start the old system. Turn the phone off, then hold
   **Volume Up + Power** until the "Android One" logo appears. If YiuOS recovery
   does not start, stop: start fastboot again and flash the stock Android 11
   firmware you saved.
4. In recovery: **Factory reset > Format data / factory reset**.
5. **Apply update > Apply from ADB**, then on the PC:
   `adb -d sideload YiuOS-DATE-UNOFFICIAL-laurel_sprout.zip`.
   Stopping at 47% with "Success" or "No error" is normal. If the phone then asks
   to restart recovery for add-ons, choose **No**.
6. **Reboot system now**. The first start can take 15 minutes.

Do not lock the bootloader again. YiuOS test builds use public test keys, and a
locked phone may refuse to start.

## If it does not start

Wait 15 minutes, then start fastboot as above. If recovery works, format data and
install again. Otherwise flash the stock Android 11 firmware you saved.

## Results

Nothing has been tested on a phone yet. Change each item to `works`,
`partly works` or `broken`, with a note.

| Test | Result |
| --- | --- |
| Starts twice in a row | untested |
| Touch and display | untested |
| Sound: speaker, earpiece, headphones, microphone | untested |
| Charging | untested |
| SIM 1: calls, SMS, mobile data | untested |
| SIM 2: calls, SMS, mobile data | untested |
| Wi-Fi | untested |
| Bluetooth | untested |
| GPS (first fix can take several minutes) | untested |
| Front and rear cameras | untested |
| Video playback | untested |
| Storage encryption | untested |
| Fingerprint reader | untested |

## Privacy check

This proves what the phone contacts, instead of trusting the settings.

1. On a freshly installed phone with no added apps, connect to Wi-Fi through a
   router or computer that can list DNS lookups (for example Pi-hole).
2. Restart the phone and leave it alone for 24 hours, then open the browser once.
3. Look for names ending in `google.com`, `gstatic.com`, `googleapis.com`,
   `android.com`, `lineageos.org`, `qualcomm.com`, `sonymobile.com` or
   `mediatek.com`. Record every one.

Names ending in `-dnsotls-ds.metric.gstatic.com` are Android testing encrypted
DNS. They stop when Private DNS is set to Off.

Expected names: `captiveportal.kuketz.de` (is the internet working?),
`pool.ntp.org` (time), `duckduckgo.com` (after opening the browser)
and `path1.xtracloud.net` or `time.xtracloud.net` (GPS satellite positions and
time from Qualcomm, the phone's chip maker).
