#!/usr/bin/env bash
# The part of build-rom.sh that runs inside the container: build-inside.sh CODENAME
set -euo pipefail

codename="$1"
: "${WORK_ROOT:?}" "${YIUOS_ROOT:?}" "${BUILD_JOBS:?}"
TOOLS="${YIUOS_ROOT}/tools/devices"
source_dir="${WORK_ROOT}/${codename}"
output="${WORK_ROOT}/output/${codename}"

field() {
  python3 "${TOOLS}/devices.py" "${codename}" "$1"
}

# Files from the last build must not be mistaken for this one's.
mkdir -p "${source_dir}/.repo/local_manifests" "${output}"
rm -f -- "${output}"/YiuOS-*.zip "${output}"/{boot.img,recovery.img,sources.xml,SHA256SUMS}
exec > >(tee "${output}/build.log") 2>&1

# This folder is a copy. Never replace someone's own checkout.
vendor="${source_dir}/vendor/yiuos"
if [[ -e "${vendor}/.git" ]]; then
  echo "${vendor} is a git checkout. Move it away first." >&2
  exit 1
fi

git config --global user.name yiuos-builder
git config --global user.email yiuos-builder@localhost
git config --global color.ui false
git config --global --replace-all safe.directory '*'

cd "${source_dir}"
branch="$(field branch)"
cp "${YIUOS_ROOT}/$(field manifest)" .repo/local_manifests/device.xml
if [[ "${codename}" != "hinoki" ]]; then
  # YiuOS replaces this one. The XA1 needs its Android 10 version.
  cat > .repo/local_manifests/yiuos.xml <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <remove-project name="LineageOS/android_vendor_lineage" />
</manifest>
XML
fi
repo init -u https://github.com/LineageOS/android.git -b "${branch}" \
  --depth=1 --git-lfs --no-clone-bundle

# A stopped run leaves lock files behind. build-rom.sh allows only one build in
# this folder, so none of them is in use.
find .repo -path '*.git/*.lock' -type f -delete

# Undo adapt.py's edits, so that the download can update those files.
for project in build/make system/core packages/apps/SetupWizard vendor/lineage \
    device/sony/* device/xiaomi/* hardware/xiaomi vendor/xiaomi/*; do
  if [[ -e "${project}/.git" ]]; then
    if ! { git -C "${project}" reset -q --hard && git -C "${project}" clean -fdq; }; then
      echo "${project} is damaged. Downloading it again."
      rm -rf -- "${project:?}"
    fi
  fi
done
synced=0
for attempt in 1 2 3; do
  if repo sync -c -j8 --force-sync --no-clone-bundle --no-tags --optimized-fetch --prune; then
    synced=1
    break
  fi
  echo "Download attempt ${attempt} failed."
done
if (( ! synced )); then
  echo "The source download failed three times. Run the same command to continue it." >&2
  exit 1
fi

stage="$(mktemp -d)"
trap 'rm -rf -- "${stage}"' EXIT
tar -C "${YIUOS_ROOT}" --exclude=./.git --exclude=./.superpowers -cf - . | tar -C "${stage}" -xf -
rm -rf -- "${vendor}"
mkdir -p "${vendor}"
if [[ "${codename}" == "hinoki" ]]; then
  # Android 10 cannot read this repository's Android 16 build files, so give it
  # only the XA1 product.
  bash "${stage}/tools/hinoki/prepare-assets.sh"
  mkdir "${vendor}/legacy"
  cp -a "${stage}/legacy/hinoki" "${vendor}/legacy/"
else
  cp -a "${stage}/." "${vendor}/"
  bash "${vendor}/tools/apply-yiuos-buildsystem.sh"
fi
python3 "${TOOLS}/adapt.py" "${codename}" "${source_dir}"
if [[ ! -d vendor/lineage ]]; then
  # A leftover reference can switch a feature off without an error.
  echo "References to the replaced vendor/lineage folder (should be none):"
  grep -rnI --include='*.mk' --include='*.bp' 'vendor/lineage/' build device hardware || true
fi

product_out="${source_dir}/out/target/product/${codename}"
rm -f -- "${product_out}"/*-"${codename}".zip
# Android's own scripts use unset variables and commands that may fail.
set +eu
# shellcheck disable=SC1091
source build/envsetup.sh
lunch "$(field lunch)" && m "-j${BUILD_JOBS}" bacon
status=$?
set -eu
if (( status != 0 )); then
  echo "The build failed. Please send ${output}/build.log" >&2
  exit 1
fi

python3 "${TOOLS}/check_privacy.py" "${product_out}"

shopt -s nullglob
# The -ota- file is an intermediate copy of the same package.
zips=()
for zip in "${product_out}"/*-"${codename}".zip; do
  if [[ "${zip}" != *-ota-* ]]; then
    zips+=("${zip}")
  fi
done
if (( ${#zips[@]} != 1 )); then
  echo "Expected one ${codename} install ZIP, found ${#zips[@]}." >&2
  exit 1
fi
repo manifest -r -o "${output}/sources.xml"
cp "${zips[0]}" "${output}/YiuOS-$(date -u +%Y%m%d)-UNOFFICIAL-${codename}.zip"
cp "${product_out}/boot.img" "${output}/"
# On the Mi A3, recovery is part of boot.img.
if [[ "${codename}" == "hinoki" ]]; then
  cp "${product_out}/recovery.img" "${output}/"
fi
cd "${output}"
sha256sum -- *.zip *.img sources.xml > SHA256SUMS
