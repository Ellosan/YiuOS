# YiuOS on the Sony Xperia XA1 (`hinoki`)

**Status: not built or tested yet.** Android 10, based on LineageOS 17.1 and
[Kejlo523's XA1 port](https://github.com/Kejlo523/android_hinoki_manifest) (V27).
Build the files with [build-pc.md](build-pc.md).

## Known limits of the base

- **Dual SIM is incomplete.** Only the first SIM is expected to work properly.
- Video uses the processor instead of the video chip, so it uses more battery.
- NFC only handles basic tags (NFC-A).

## Before you start

- The port was made for the **G3112** (XA1 Dual). Other XA1 models are untested.
- The port expects stock firmware **48.1.A.2.112** as its starting point.
- **Installing erases everything, including Resurrection Remix and its data.**
  Copy your files to a PC.
- Prepare the way back: keep the Resurrection Remix ZIP, its recovery, and the
  stock 48.1.A.2.112 firmware on the PC. If your current recovery can make a full
  backup, make one and copy it to the PC. **Do not continue without a way back.**
- Install `adb` and `fastboot` on the PC.
- Check the files. In the folder with the YiuOS files, run
  `sha256sum -c SHA256SUMS`. Every line must say `OK`, and the ZIP name must end
  in `hinoki.zip`.

## Install

The button steps are the usual ones for Sony phones and have not been confirmed
for YiuOS on this phone.

1. Start fastboot: phone off, hold **Volume Up** while plugging in the USB cable.
   The light turns blue. `fastboot devices` must list the phone.
2. `fastboot flash recovery recovery.img`
3. Unplug, then hold **Volume Down + Power** until the phone vibrates. The YiuOS
   recovery should appear. **If it does not, stop here.** Your current system has
   not been changed; put your old recovery back.
4. In recovery: **Factory reset > Format data / factory reset**.
5. **Apply update > Apply from ADB**, then on the PC:
   `adb -d sideload YiuOS-DATE-UNOFFICIAL-hinoki.zip`
6. **Reboot system now**. The first start can take 15 minutes.

## If it does not start

Wait 15 minutes, then start recovery and install your backup or the Resurrection
Remix ZIP. If recovery does not start either, flash the stock firmware you saved.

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
| NFC | untested |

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
and `mepodownload.mediatek.com` or `mgepodownload.mediatek.com` (GPS satellite
positions from MediaTek, the phone's chip maker).
