#!/usr/bin/env bash
# Build ONLY the native hook module APK. No platform, boot, recovery or ROM build.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-}}"
: "${sdk:?Set ANDROID_SDK_ROOT or ANDROID_HOME}"
bt="$sdk/build-tools/35.0.0"
android="$sdk/platforms/android-29/android.jar"
api="${XPOSED_API_JAR:?Provide the compile-only Xposed API 82 jar}"
for path in "$android" "$api" "$bt/aapt" "$bt/d8" "$bt/zipalign" "$bt/apksigner"; do
  test -f "$path" || { echo "Missing dependency: $path" >&2; exit 1; }
done
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
out="${1:-$root/dist}"
mkdir -p "$out" "$work/classes" "$work/dex"
# Ensure the API jar is compile-only and never loaded as an annotation processor.
mapfile -d '' sources < <(find "$root/src" -name '*.java' -print0)
javac -source 8 -target 8 -proc:none -Xlint:all,-options -cp "$android:$api" \
    -d "$work/classes" "${sources[@]}"
jar cf "$work/classes.jar" -C "$work/classes" .
"$bt/d8" --min-api 29 --lib "$android" --classpath "$api" \
    --output "$work/dex" "$work/classes.jar"
"$bt/aapt" package -f -M "$root/AndroidManifest.xml" \
    -S "$root/res" -A "$root/assets" -I "$android" -F "$work/unsigned.apk"
(cd "$work/dex" && zip -q "$work/unsigned.apk" classes.dex)
"$bt/zipalign" -f -p 4 "$work/unsigned.apk" "$work/aligned.apk"
# Per-build disposable preview certificate; no shared production signing key.
# A subsequent build with a new certificate requires uninstalling the old APK.
keytool -genkeypair -keystore "$work/preview.jks" -storepass android \
    -keypass android -alias preview -dname "CN=YiuOS Native Preview" \
    -keyalg RSA -keysize 2048 -validity 3650 -storetype JKS >/dev/null 2>&1
apk="$out/YiuSystem-Xperia-0.1-preview.apk"
"$bt/apksigner" sign --ks "$work/preview.jks" --ks-key-alias preview \
    --ks-pass pass:android --key-pass pass:android --out "$apk" "$work/aligned.apk"
"$bt/apksigner" verify --verbose --print-certs "$apk"
"$bt/zipalign" -c -p 4 "$apk"
"$bt/aapt" dump badging "$apk" | sed -n '1,8p'
python3 "$root/tools/validate_apk.py" "$apk"
(cd "$out" && sha256sum "$(basename "$apk")" > SHA256SUMS)
