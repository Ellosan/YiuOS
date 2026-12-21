#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
javac -d "$tmp" "$root/src/org/yiuos/nativeui/DevicePolicy.java" "$root/tools/DevicePolicyTest.java"
java -cp "$tmp" org.yiuos.nativeui.DevicePolicyTest
bash -n "$root/tools/build.sh"
python3 "$root/tools/test_inspect.py"
python3 - "$root" <<'PY'
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
root=Path(sys.argv[1])
ns = "{http://schemas.android.com/apk/res/android}"
manifest=ET.parse(root/"AndroidManifest.xml").getroot()
assert manifest.find("uses-sdk").get(ns+"minSdkVersion") == "29"
assert not manifest.findall("uses-permission"), "unexpected permission"
scope=ET.parse(root/"res/values/scope.xml").getroot()
assert [item.text for item in scope.findall(".//item")]==["com.android.systemui","com.android.settings","com.android.launcher3"]
assert (root/"assets/xposed_init").read_text().strip()=="org.yiuos.nativeui.NativeHooks"
print("Manifest, module entrypoint and scope checks passed")
PY
