# Building YiuOS on a Windows 11 PC

Both phones can be built on a Windows 11 PC with 32 GB of RAM, using WSL2
(Windows' built-in Linux). No full build has been completed yet, so expect the
first one to need fixes.

| Phone | Free space on C: | Codename |
| --- | --- | --- |
| Mi A3 (Android 16) | 400 GB | `laurel_sprout` |
| Xperia XA1 (Android 10) | 200 GB | `hinoki` |

With about 500 GB free, build **one phone at a time**.

Building downloads Android's source code, and much of that comes from Google's
servers. The finished phone software does not use them.

## 1. Set up the PC (once)

1. In PowerShell as administrator, run `wsl --install -d Ubuntu-24.04`, restart,
   then open **Ubuntu** and choose a username and password.
2. In Windows, create the file `C:\Users\YOUR-NAME\.wslconfig`:

   ```ini
   [wsl2]
   memory=28GB
   swap=32GB
   ```

   This lets Linux use most of the PC's memory. Close other programs while
   building. To undo it later, delete the file.
3. In PowerShell, run `wsl --shutdown`, then open Ubuntu again.
4. In Ubuntu:

   ```bash
   sudo apt update && sudo apt install -y docker.io git python3
   sudo usermod -aG docker "$USER"
   ```

   Close Ubuntu, run `wsl --shutdown` once more, and open it again.
5. In Windows' power settings, turn off sleep while plugged in.

## 2. Get YiuOS

Stay in the Linux home folder. Folders under `/mnt/c` do not work.

```bash
cd ~
git clone -b claude/os-implementation-orxx3n https://github.com/YiuOS-org/YiuOS.git
```

## 3. Check, then build

```bash
bash ~/YiuOS/tools/devices/build-rom.sh --check laurel_sprout ~/yiuos-build
bash ~/YiuOS/tools/devices/build-rom.sh laurel_sprout ~/yiuos-build
```

The first command only checks the PC. The second downloads the source and builds,
and takes many hours. If it stops, run the same command again: it continues with
what it already has. Keep the Ubuntu window open while it runs; closing it or
pressing Ctrl+C stops the build. For the XA1, use `hinoki` instead of `laurel_sprout`.

The files appear in `~/yiuos-build/output/<codename>/`. To open that folder in
Windows, run `explorer.exe ~/yiuos-build/output` in Ubuntu.

If the build fails, send the `build.log` file from that folder.

## 4. Free the space again

Copy the finished files somewhere safe first. Then delete that phone's source:

```bash
rm -rf ~/yiuos-build/laurel_sprout
```

Windows does not get this space back by itself, though Ubuntu can reuse it for
the other phone. The check counts that space when it can find Ubuntu's disk file.
If it says there is too little disk and mentions `YIUOS_WSL_DISK`, search `C:` in
Windows for `ext4.vhdx`, then give its place in Linux form and run the command
again:

```bash
export YIUOS_WSL_DISK="/mnt/c/Users/YOUR-NAME/AppData/Local/wsl/LONG-ID/ext4.vhdx"
```

To return all of it to Windows, run
`wsl --unregister Ubuntu-24.04` in PowerShell. **That deletes everything inside
Ubuntu.**
