#!/usr/bin/env bash
# Build a YiuOS ROM on a Linux PC, or in WSL2 on Windows 11.
#
#   build-rom.sh [--check] CODENAME WORKDIR
#
# --check only tests whether the PC is ready. Results are written to
# WORKDIR/output/CODENAME. See docs/devices/build-pc.md.
set -euo pipefail

YIUOS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GIB_KIB=$((1024 * 1024))
SYNCED_DISK_GIB=100

fail() {
  echo "Not ready: $*" >&2
  exit 1
}

field() {
  python3 "${YIUOS_ROOT}/tools/devices/devices.py" "${codename}" "$1"
}

check_only=0
if [[ "${1:-}" == "--check" ]]; then
  check_only=1
  shift
fi
if (( $# != 2 )); then
  echo "Usage: build-rom.sh [--check] CODENAME WORKDIR" >&2
  exit 2
fi
codename="$1"
command -v python3 >/dev/null || fail "Python 3 is not installed."
field codename >/dev/null || exit 2
workdir="$(realpath -m -- "$2")"

[[ "${workdir}${YIUOS_ROOT}" != *[[:space:]]* ]] ||
  fail "there is a space in '${workdir}' or '${YIUOS_ROOT}'. Android cannot build there."
[[ "${workdir}" != /mnt/[a-zA-Z] && "${workdir}" != /mnt/[a-zA-Z]/* ]] ||
  fail "${workdir} is on a Windows drive. Use a folder on the Linux disk, such as ~/yiuos."
[[ "$(uname -m)" == "x86_64" ]] || fail "building needs an x86_64 (Intel or AMD) PC."

existing="${workdir}"
while [[ ! -d "${existing}" ]]; do
  existing="$(dirname "${existing}")"
done
need_disk="$(field min_disk_gib)"
if [[ -d "${workdir}/${codename}/.repo" ]]; then
  need_disk="${SYNCED_DISK_GIB}"
fi
free_on() {
  df -Pk "$1" | awk 'NR == 2 { print $4 }'
}
free_kib="$(free_on "${existing}")"
# WSL2 reports the largest size its virtual disk may reach, so also ask the
# Windows drive that holds it. Set YIUOS_WINDOWS_DRIVE if that is not C:.
disk_hint=""
windows_drive="${YIUOS_WINDOWS_DRIVE:-}"
if [[ -z "${windows_drive}" && -d /mnt/c ]] && grep -qi microsoft /proc/version; then
  windows_drive=/mnt/c
fi
if [[ -n "${windows_drive}" ]]; then
  windows_free_kib="$(free_on "${windows_drive}")"
  # Windows keeps space that Ubuntu has freed, but Ubuntu can use it again: the
  # size of Ubuntu's disk file minus what is in use inside it.
  wsl_disk="${YIUOS_WSL_DISK:-}"
  if [[ -z "${wsl_disk}" ]]; then
    shopt -s nullglob
    wsl_disks=("${windows_drive}"/Users/*/AppData/Local/Packages/*Ubuntu*/LocalState/ext4.vhdx
      "${windows_drive}"/Users/*/AppData/Local/wsl/*/ext4.vhdx)
    shopt -u nullglob
    if (( ${#wsl_disks[@]} == 1 )); then
      wsl_disk="${wsl_disks[0]}"
    fi
  fi
  if [[ -n "${wsl_disk}" ]]; then
    [[ -f "${wsl_disk}" ]] || fail "YIUOS_WSL_DISK is not a file: ${wsl_disk}"
    read -r disk_bytes disk_blocks < <(stat -c '%s %b' "${wsl_disk}")
    disk_kib=$((disk_bytes / 1024))
    if (( disk_blocks / 2 < disk_kib )); then
      disk_kib=$((disk_blocks / 2))
    fi
    used_kib="$(df -Pk "${existing}" | awk 'NR == 2 { print $3 }')"
    if (( disk_kib > used_kib )); then
      windows_free_kib=$((windows_free_kib + disk_kib - used_kib))
    fi
  else
    disk_hint=" If Ubuntu has free space from an earlier build, see YIUOS_WSL_DISK in docs/devices/build-pc.md."
  fi
  if (( windows_free_kib < free_kib )); then
    free_kib="${windows_free_kib}"
  fi
fi
(( free_kib >= need_disk * GIB_KIB )) ||
  fail "${codename} needs ${need_disk} GiB of free disk; found $((free_kib / GIB_KIB)).${disk_hint}"

meminfo="${YIUOS_MEMINFO:-/proc/meminfo}"
ram_kib="$(awk '/^MemTotal:/ { print $2 }' "${meminfo}")"
swap_kib="$(awk '/^SwapTotal:/ { print $2 }' "${meminfo}")"
need_ram="$(field min_ram_gib)"
need_memory="$(field min_memory_gib)"
# The system keeps some memory for itself, so accept 5% less than asked for.
(( ram_kib >= need_ram * GIB_KIB * 95 / 100 )) ||
  fail "${codename} needs ${need_ram} GiB of RAM; found $((ram_kib / GIB_KIB)). On Windows, raise 'memory' in .wslconfig."
(( ram_kib + swap_kib >= need_memory * GIB_KIB * 95 / 100 )) ||
  fail "${codename} needs ${need_memory} GiB of RAM and swap together; found $(((ram_kib + swap_kib) / GIB_KIB)). On Windows, raise 'swap' in .wslconfig."

docker info >/dev/null 2>&1 || fail "Docker is not installed, not running, or needs sudo."

echo "Ready to build ${codename}."
if (( check_only )); then
  exit 0
fi

# Android's largest build steps use about 3 GiB each.
jobs="$(nproc)"
by_ram=$((ram_kib / GIB_KIB / 3))
if (( jobs > by_ram )); then
  jobs="${by_ram}"
fi

mkdir -p "${workdir}/.home"
exec 9> "${workdir}/.lock"
flock -n 9 || fail "a build is already running in ${workdir}."
container="yiuos-build-${codename}"
# If this window closes, the container must not keep building on its own.
remove_container() {
  docker rm -f "${container}" >/dev/null 2>&1 || true
}
trap remove_container EXIT
trap 'exit 130' INT TERM HUP
remove_container
terminal=()
if [[ -t 0 && -t 1 ]]; then
  terminal=(-it)
fi
docker build -t yiuos-builder "${YIUOS_ROOT}/ci/builder"
# TINI_KILL_PROCESS_GROUP passes Ctrl+C on to every program in the container.
docker run --rm --init "${terminal[@]}" --name "${container}" \
  -e TINI_KILL_PROCESS_GROUP=1 \
  --user "$(id -u):$(id -g)" \
  -e HOME=/work/.home -e USER=yiuos \
  -e WORK_ROOT=/work -e YIUOS_ROOT=/yiuos -e "BUILD_JOBS=${jobs}" \
  -v "${workdir}:/work" -v "${YIUOS_ROOT}:/yiuos:ro" \
  yiuos-builder bash /yiuos/tools/devices/build-inside.sh "${codename}" 9>&-
echo "Finished. The files are in ${workdir}/output/${codename}"
