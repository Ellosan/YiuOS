#!/usr/bin/env python3
"""Check package structure; this is NOT a hardware or runtime test."""
from pathlib import Path
import struct
import sys
import zipfile

apk = Path(sys.argv[1])
with zipfile.ZipFile(apk) as z:
    names = z.namelist()
    assert len(names) == len(set(names)), "duplicate entries"
    for name in ("AndroidManifest.xml", "resources.arsc", "classes.dex", "assets/xposed_init"):
        assert name in names, f"missing {name}"
    assert z.read("assets/xposed_init").strip() == b"org.yiuos.nativeui.NativeHooks"
    assert not any(n.startswith(("lib/", "de/robv/")) for n in names)
    assert z.testzip() is None
    data = z.read("classes.dex")
    assert data.startswith(b"dex\n"), "not DEX"
    # Read actual class definitions (not string references): framework API must
    # not be included in this module.
    def u32(off):
        return struct.unpack_from("<I", data, off)[0]
    string_ids_off = u32(60)
    type_ids_off = u32(68)
    class_count = u32(96)
    class_off = u32(100)

    def descriptor(type_idx):
        string_idx = u32(type_ids_off + 4 * type_idx)
        start = u32(string_ids_off + 4 * string_idx)
        while data[start] & 0x80:
            start += 1
        start += 1
        return data[start:data.index(0, start)].decode("ascii")

    classes = [descriptor(u32(class_off + i * 32)) for i in range(class_count)]
    assert "Lorg/yiuos/nativeui/NativeHooks;" in classes
    assert "Lorg/yiuos/nativeui/DeviceActivity;" in classes
    assert not any(c.startswith("Lde/robv/android/xposed/") for c in classes)
print(f"Verified APK structure and {class_count} module class definitions.")
