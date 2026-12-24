#!/usr/bin/env python3
"""The phones YiuOS supports. Prints one field: devices.py CODENAME FIELD."""

import dataclasses
import sys


@dataclasses.dataclass(frozen=True)
class Device:
    codename: str
    branch: str
    manifest: str
    lunch: str
    min_disk_gib: int
    min_ram_gib: int
    # RAM plus swap: Android 16's build analysis peaks above a 32 GB PC's RAM.
    min_memory_gib: int


DEVICES = {
    device.codename: device
    for device in (
        Device("hinoki", "lineage-17.1", "manifests/hinoki-17.1.xml",
               "yiuos_hinoki-userdebug", 200, 16, 16),
        Device("laurel_sprout", "lineage-23.2", "manifests/laurel_sprout-23.2.xml",
               "yiuos_laurel_sprout-bp4a-userdebug", 400, 24, 48),
    )
}


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    codename, field = argv
    if codename not in DEVICES:
        print(f"Unknown device '{codename}'. Known: {', '.join(DEVICES)}", file=sys.stderr)
        return 2
    values = dataclasses.asdict(DEVICES[codename])
    if field not in values:
        print(f"Unknown field '{field}'. Known: {', '.join(values)}", file=sys.stderr)
        return 2
    print(values[field])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
