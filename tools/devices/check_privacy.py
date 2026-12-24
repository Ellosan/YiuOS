#!/usr/bin/env python3
"""Fail if a finished build contains Google apps or usage reporting: check_privacy.py PRODUCT_OUT."""

import pathlib
import re
import sys

PARTITIONS = ("system", "system_ext", "product", "vendor", "odm")
# GoogleSans is an open-source font that Android 16 itself uses. It is not an app
# and contacts nothing.
GOOGLE = re.compile(r"(?i)google(?!sans)|phonesky|gmscore|^(prebuilt)?gms|^vending$|^velvet")
# Usage reporting from the phones' makers, which adapt.py removes.
REPORTING = {"QCC-TR-UI.apk", "qcc-trd", "init.qdmastats.rc",
             "vendor.qti.hardware.qccvndhal@1.0-service", "iddd", "idd-logreader"}


def is_forbidden(path):
    is_app = path.suffix in (".apk", ".apex", ".capex")
    return path.name in REPORTING or bool(is_app and GOOGLE.search(path.stem))


def find_forbidden(product_out):
    """Return the Google apps and usage reporting inside the built system partitions."""
    folders = [product_out / name for name in PARTITIONS if (product_out / name).is_dir()]
    if not folders:
        raise FileNotFoundError(f"no built system in {product_out}")
    return sorted(
        path.relative_to(product_out).as_posix()
        for folder in folders for path in folder.rglob("*")
        if is_forbidden(path))


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        found = find_forbidden(pathlib.Path(argv[0]))
    except FileNotFoundError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for name in found:
        print(f"Google app or usage reporting in the build: {name}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
