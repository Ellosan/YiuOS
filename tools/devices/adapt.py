#!/usr/bin/env python3
"""Edit synced device sources so they build YiuOS: adapt.py CODENAME ANDROID_ROOT.

Safe to run again. If a source file no longer looks as expected, nothing is
written and the file is named, so a half-changed ROM is never built.
"""

import pathlib
import sys

HOSTS = "system/core/rootdir/etc/hosts"
HOSTS_MARK = "# YiuOS privacy block list"
HOSTS_BLOCK = pathlib.Path(__file__).with_name("hosts-block.txt")

HINOKI_APPS = """PRODUCT_PACKAGES += \\
    DeviceInfoHW \\
    DuckDuckGo \\
    HinokiBusyBox \\
    KernelAdiutor
"""
LAUREL = "device/xiaomi/laurel_sprout"
LAUREL_TREES = ("device/xiaomi/laurel_sprout", "device/xiaomi/sm6125-common",
                "hardware/xiaomi", "vendor/xiaomi/laurel_sprout",
                "vendor/xiaomi/sm6125-common")


SETUP = ("packages/apps/SetupWizard/src/org/lineageos/setupwizard/"
         "LineageSettingsActivity.java")


class AdaptError(Exception):
    """A source file is missing or does not look as expected."""


class Edits:
    """Collects changes in memory, so that a failure writes nothing."""

    def __init__(self, root):
        self.root = root
        self.texts = {}
        self.removed = []

    def read(self, name):
        if name not in self.texts:
            path = self.root / name
            if not path.is_file():
                raise AdaptError(f"missing source file: {name}")
            self.texts[name] = path.read_text(encoding="utf-8")
        return self.texts[name]

    def replace(self, name, old, new):
        text = self.read(name)
        if old in text:
            self.texts[name] = text.replace(old, new)
        elif new not in text:
            raise AdaptError(f"{name} changed upstream: cannot find {old.splitlines()[0]!r}")

    def move(self, old, new):
        if (self.root / new).is_file() and not (self.root / old).exists():
            return
        self.texts[new] = self.read(old)
        del self.texts[old]
        self.removed.append(old)

    def write(self):
        changed = []
        for name, text in self.texts.items():
            path = self.root / name
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                path.write_text(text, encoding="utf-8")
                changed.append(path)
        for name in self.removed:
            (self.root / name).unlink()
        return changed


def block_hosts(edits):
    text = edits.read(HOSTS)
    if HOSTS_MARK not in text:
        block = HOSTS_BLOCK.read_text(encoding="utf-8")
        edits.texts[HOSTS] = f"{text.rstrip()}\n\n{HOSTS_MARK}\n{block}"


def untick_statistics(edits):
    # The first-boot screen ticks "send usage data to LineageOS" by default.
    edits.replace(SETUP, "!myPageBundle.containsKey(KEY_SEND_METRICS) ||",
                  "myPageBundle.containsKey(KEY_SEND_METRICS) &&")


def adapt_hinoki(edits):
    # Without this, a yiuos_ product silently loses the kernel and recovery settings.
    edits.replace("build/make/envsetup.sh", '"^lineage_"', '"^yiuos_"')
    edits.replace("build/make/envsetup.sh", "s/^lineage_//g", "s/^yiuos_//g")
    edits.replace("device/sony/hinoki/device.mk", HINOKI_APPS,
                  "PRODUCT_PACKAGES += \\\n    HinokiBusyBox\n")
    edits.replace("device/sony/mt6757-common/BoardConfigCommon.mk",
                  "WITH_SU := true", "WITH_SU := false")
    # It asks LineageOS's server for updates, which YiuOS builds never get.
    edits.replace("vendor/lineage/config/common.mk",
                  "    LineageSetupWizard \\\n    Updater\n", "    LineageSetupWizard\n")


def adapt_laurel_sprout(edits):
    product = f"{LAUREL}/yiuos_laurel_sprout.mk"
    edits.move(f"{LAUREL}/lineage_laurel_sprout.mk", product)
    for name in (product, f"{LAUREL}/AndroidProducts.mk"):
        edits.replace(name, "lineage_laurel_sprout", "yiuos_laurel_sprout")
    edits.replace(product, "vendor/lineage/", "vendor/yiuos/")
    for tree in LAUREL_TREES:
        for path in sorted((edits.root / tree).rglob("*")):
            name = path.relative_to(edits.root).as_posix()
            if path.suffix not in (".mk", ".bp") or not path.is_file() or name in edits.removed:
                continue
            if "vendor/lineage/" in edits.read(name):
                edits.replace(name, "vendor/lineage/", "vendor/yiuos/")


ADAPTERS = {"hinoki": adapt_hinoki, "laurel_sprout": adapt_laurel_sprout}


def adapt(codename, root):
    """Apply every edit and return the files that changed."""
    if codename not in ADAPTERS:
        raise AdaptError(f"unknown device: {codename}")
    edits = Edits(pathlib.Path(root))
    ADAPTERS[codename](edits)
    untick_statistics(edits)
    block_hosts(edits)
    return edits.write()


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        changed = adapt(argv[0], argv[1])
    except AdaptError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for path in changed:
        print(f"changed {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
