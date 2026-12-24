#!/bin/bash -e
#
# YiuOS build script for Crave (foss.crave.io).
#
# GSI build (default):
#   crave run --no-patch -- "curl -s https://raw.githubusercontent.com/Ellosan/YiuOS/main/tools/crave-build.sh | bash"
#
# Device build (official LineageOS device trees, adapted to YiuOS on the fly):
#   crave run --no-patch -- "export YIUOS_DEVICE=laurel_sprout; curl -s https://raw.githubusercontent.com/Ellosan/YiuOS/main/tools/crave-build.sh | bash"
#
# Artifacts: GSI -> out/target/product/gsi_arm64/system.img
#            device -> out/target/product/<device>/YiuOS-*.zip (+ boot.img etc.)

BRANCH="${YIUOS_BRANCH:-main}"
RELEASE="${YIUOS_RELEASE:-bp4a}"
VARIANT="${YIUOS_VARIANT:-userdebug}"
DEVICE="${YIUOS_DEVICE:-}"
RAW="https://raw.githubusercontent.com/Ellosan/YiuOS/${BRANCH}"

if [ -n "$DEVICE" ] && [ "$DEVICE" != "laurel_sprout" ]; then
    echo "This script cannot build '$DEVICE'. For the Xperia XA1 (hinoki) use tools/devices/build-rom.sh" >&2
    exit 1
fi

# 1. LineageOS 23.2 sources
repo init -u https://github.com/LineageOS/android.git -b lineage-23.2 --git-lfs

# 2. YiuOS vendor tree via local manifest
mkdir -p .repo/local_manifests
curl -fsSo .repo/local_manifests/yiuos.xml "${RAW}/manifests/yiuos.xml"
if [ -n "$DEVICE" ]; then
    curl -fsSo .repo/local_manifests/device.xml "${RAW}/manifests/laurel_sprout-23.2.xml"
fi

# 3. Sync (use Crave's accelerated resync when available)
if [ -x /opt/crave/resync.sh ]; then
    /opt/crave/resync.sh
else
    repo sync -c -j"$(nproc)" --force-sync --no-clone-bundle --no-tags
fi

# 3b. The manifest pins vendor/yiuos to main; when building from another
# branch of this repo, move the vendor checkout to that branch
if [ "$BRANCH" != "main" ]; then
    git -C vendor/yiuos fetch origin "$BRANCH"
    git -C vendor/yiuos checkout FETCH_HEAD
fi

# 4. Point the LineageOS build system at vendor/yiuos
bash vendor/yiuos/tools/apply-yiuos-buildsystem.sh

# 4b. Adapt the LineageOS sources to YiuOS
if [ -n "$DEVICE" ]; then
    python3 vendor/yiuos/tools/devices/adapt.py "$DEVICE" .
fi

# 5. Build
# shellcheck disable=SC1091
source build/envsetup.sh
if [ -n "$DEVICE" ]; then
    lunch "yiuos_${DEVICE}-${RELEASE}-${VARIANT}"
    m bacon
else
    lunch "yiuos_gsi_arm64-${RELEASE}-${VARIANT}"
    m
fi
