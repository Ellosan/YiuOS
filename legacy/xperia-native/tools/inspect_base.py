#!/usr/bin/env python3
"""Read-only RR ROM ZIP inventory. Never extracts or flashes partitions."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

TARGETS = {"hinoki", "g3112"}
MAX_METADATA = 128 * 1024

def inspect(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    with ZipFile(path) as archive:
        entries = archive.namelist()
        if len(entries) != len(set(entries)):
            raise ValueError("Duplicate ZIP entries; refusing ambiguous ROM")
        metadata = {}
        name = "META-INF/com/android/metadata"
        if name in entries:
            if archive.getinfo(name).file_size > MAX_METADATA:
                raise ValueError("OTA metadata exceeds size limit")
            raw = archive.read(name).decode("utf-8", errors="strict")
            for line in raw.splitlines():
                if "=" in line:
                    key, value = line.split("=", 1)
                    if key in metadata:
                        raise ValueError("Duplicate OTA metadata key")
                    metadata[key] = value
        devices = set(metadata.get("pre-device", "").lower().split("|")) - {""}
        sdk = metadata.get("post-sdk-level", "").strip()
        match = bool(devices) and devices <= TARGETS
        rom_format = (
            "payload" if "payload.bin" in entries else
            "block OTA" if any(n.endswith(".transfer.list") for n in entries) else
            "filesystem" if any(n.startswith("system/") for n in entries) else
            "unidentified"
        )
        return {
            "sha256": digest.hexdigest(), "size": path.stat().st_size,
            "metadata": metadata, "format": rom_format,
            "device_metadata_matches": match, "api29_metadata_matches": sdk == "29",
            "systemui_apks": [n for n in entries if n.endswith("/SystemUI.apk")],
            "settings_apks": [n for n in entries if n.endswith("/Settings.apk")],
            "flash_ready": False,
            "note": "Metadata is only a hint, not proof of authenticity, device support or a successful boot."
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.rom), indent=2))
