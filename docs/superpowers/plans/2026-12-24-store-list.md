# App list and publishing command: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One command that checks the owner's finished apps, signs the app list and publishes it.

**Architecture:** A small Python tool in `tools/store/`. It reads facts from each app
file, applies the design's refusal rules, lets `fdroidserver` build and sign a normal
F-Droid list, checks the result, shows the changes, asks, and pushes to a separate
GitHub Pages project. Keys live outside every git project.

**Tech Stack:** Python 3.12+, `fdroidserver` 2.4.6, `androguard` 4.1.4 (installed with it), `apksigner`, `keytool`, git, `unittest`. It runs on Linux, or Ubuntu inside Windows (WSL).

**Spec:** [Yiu Store design](../specs/2026-12-24-yiu-store-design.md), sections "First apps", "The list", "Keys" and "Publishing".

**Where:** the YiuOS-Store project, not this one. `tools/store/` below became `yiustore/`,
`tests/store/` became `tests/`, and `docs/store/publishing.md` became `docs/publishing.md`.

## Global Constraints

- Keys and passwords are never in git, in a command line, or in printed output.
- Listed apps, exactly: `com.scansfer.app`, `com.pylo.yoinker`, `com.premiumenglish.keyboard`, `com.whatabrowser.wat.webview`. Never Xperia Flashtool, AgentKey or `com.premiumenglish.keyboard.pro`.
- Recommended apps, exactly: Shizuku `moe.shizuku.privileged.api` (IzzyOnDroid), Aurora Store `com.aurora.store`, Termux `com.termux`, Hazel `com.hazel.android` (F-Droid).
- App files contain `arm64-v8a` native code, or none. No other processor types.
- The newest two versions of each app are kept. The published project keeps one commit.
- Whole published folder under 1 GB; one file under 100 MB (GitHub's limit for a file).
- Tests never use the internet except to fetch the pinned test files, and never push anywhere but a temporary local folder.

## Found while planning

- With an unexpected signing key, `fdroid update` leaves the app out of the list and
  still reports success. Task 4 therefore checks that every app is really in the list.
- `fdroid update` needs `apksigner`, but no Android SDK.
- Scansfer's own F-Droid file names its signing key:
  `1807c730fd1b0a84c26f73c8e2d26317c0b3bc87e78539a76dd518d1cb19d952`.
  The other three keys are not known yet, so those apps are refused until the owner
  confirms them (Task 6).
- The Recommended apps cannot be part of F-Droid's format. They go in a second small
  signed file, `yiu.jar`, which F-Droid ignores.

## Review Focus

- A new version signed with a different key: refused, and the message names both keys.
- An app file whose name does not match what is inside: the inside is what counts.
- Publishing stops halfway (no internet, Ctrl+C): the public list is unchanged and running it again works.
- The key folder is missing or has the wrong password: a clear message, and never a new key made by itself.
- Someone else's files or an unknown app in the incoming folder: refused by name, not skipped silently.

## Files

| File | Job |
| --- | --- |
| `tools/store/apk.py` | Read facts from an app file |
| `tools/store/rules.py` | Decide whether it may be listed |
| `tools/store/catalog.json` | The four apps, their keys and texts, and the recommended apps |
| `tools/store/catalog.py` | Load it and write F-Droid's description files |
| `tools/store/build_list.py` | Build, sign and check the list |
| `tools/store/publish.py` | The command: `setup`, `check`, `publish` |
| `tools/store/requirements.txt` | `fdroidserver==2.4.6` |
| `tests/store/` | Tests, and `samples.py` |
| `docs/store/publishing.md` | The owner's guide |

---

### Task 1: Read an app file

**Files:** Create `tools/store/{__init__,apk}.py`, `tools/store/requirements.txt`, `tests/store/{__init__,samples,test_apk}.py`

**Interfaces:**
- Produces: frozen dataclass `ApkFacts(path: Path, app_id: str, version_code: int, version_name: str, signer: str | None, signer_name: str, debuggable: bool, permissions: frozenset[str], abis: frozenset[str], trackers: frozenset[str], size: int, sha256: str)`; `inspect(path: Path) -> ApkFacts`; `class ApkError(Exception)`.
- Produces for tests: `samples.sample(name: str) -> Path`, `samples.signed(name: str, dname: str, out: Path) -> Path`.

- [x] **Step 1: Write `samples.py`.** `sample()` fetches `fdroidserver-2.4.6.tar.gz` from PyPI once into `~/.cache/yiuos-tests/`, refuses it unless its SHA-256 is
  `7670265ee239665eb8cbaa98839e6e863aca9f2f13a41fd1c26a2cc379e22984`,
  and extracts only the requested file from its `tests/` folder. `signed()` copies a sample and signs it with `apksigner` and a new throwaway key with that certificate name.
- [x] **Step 2: Write the failing tests**

```python
KEY = "32a23624c201b949f085996ba5ed53d40f703aca4989476949cae891022e0ed6"

def test_reads_a_real_app(self):
    f = inspect(sample("repo/com.politedroid_6.apk"))
    self.assertEqual((f.app_id, f.version_code, f.version_name), ("com.politedroid", 6, "1.5"))
    self.assertEqual(f.signer, KEY)
    self.assertEqual(f.permissions, {"android.permission.READ_CALENDAR",
                                     "android.permission.RECEIVE_BOOT_COMPLETED"})
    self.assertEqual((f.abis, f.trackers, f.debuggable), (frozenset(), frozenset(), False))

def test_unsigned_has_no_signer(self):
    self.assertIsNone(inspect(sample("urzip-release-unsigned.apk")).signer)

def test_changed_after_signing_has_no_signer(self):
    self.assertIsNone(inspect(sample("urzip-badsig.apk")).signer)

def test_reads_the_certificate_name(self):
    f = inspect(signed("minimal_targetsdk_30_unsigned.apk", "CN=Android Debug,O=Android,C=US", self.tmp / "a.apk"))
    self.assertIn("CN=Android Debug", f.signer_name)

def test_not_an_app(self):
    (self.tmp / "x.apk").write_text("hello")
    with self.assertRaises(ApkError): inspect(self.tmp / "x.apk")

def test_finds_trackers_by_class_name(self):
    self.assertEqual(find_trackers(["Lcom/google/firebase/analytics/A;", "Lcom/example/B;"]), {"Google Firebase"})
    self.assertEqual(find_trackers(["Lcom/google/zxing/A;", "Lcom/google/android/material/B;"]), set())
```

- [x] **Step 3: Run** `python3 -m unittest tests.store.test_apk -v`. Expected: errors, `No module named 'tools.store.apk'`.
- [x] **Step 4: Implement** `inspect` and `find_trackers(classes: Iterable[str]) -> set[str]`. Use androguard for the contents, and `apksigner verify --print-certs --min-sdk-version 29` for the key: any failure means `signer=None`. `abis` comes from `lib/<abi>/`. Tracker prefixes: `com/google/firebase`, `com/google/android/gms`, `com/google/android/play`, `com/google/mlkit`, `com/facebook`, `com/appsflyer`, `com/adjust/sdk`, `com/crashlytics`, `io/sentry`, `com/mixpanel`, `com/amplitude`, `com/flurry`, `com/unity3d/ads`, `com/applovin`, `com/onesignal`.
- [x] **Step 5: Run it again.** Expected: 6 tests, `OK`.
- [x] **Step 6: Commit** `Read app files for the Store list`

### Task 2: The refusal rules

**Files:** Create `tools/store/rules.py`, `tests/store/test_rules.py`

**Interfaces:**
- Consumes: `ApkFacts`.
- Produces: `check(facts: ApkFacts, app: App | None, previous: ApkFacts | None, project_files: list[str]) -> list[str]`: plain sentences, empty when the app may be listed. `previous` is the newest version already published. `App` is a dataclass `(id, name, summary, description, source, license, categories, signer: str | None, permissions: dict[str, str])`, defined here.

- [x] **Step 1: Write the failing tests.** One accepted app returns `[]`. Then one test per row, each changing only that fact and expecting exactly one sentence containing the text:

| Changed fact | The sentence contains |
| --- | --- |
| `app=None` | `is not one of the Store's apps` |
| `signer=None` | `is not signed, or was changed after signing` |
| certificate name has `CN=Android Debug` | `uses a debug key` |
| `debuggable=True` | `is a debug build` |
| `app.signer=None` | `has no confirmed key` and the file's key |
| signer differs from `app.signer` | both keys |
| `version_code` equal to, or lower than, `previous` | `must be higher than` |
| `abis={"arm64-v8a", "x86_64"}` | `x86_64` |
| `abis={"armeabi-v7a"}` | `arm64-v8a` |
| `trackers={"Google Firebase"}` | `Google Firebase` |
| permission missing from `app.permissions` | that permission |
| `size=100_000_001` | `100 MB` |
| `project_files=["signing/release.jks"]` | `signing/release.jks` |

  Also: `"signing/README.md"` is accepted; two faults give two sentences; permissions named `<app id>.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`, which Android's own library adds, are ignored.
- [x] **Step 2: Run** `python3 -m unittest tests.store.test_rules -v`. Expected: errors, no module.
- [x] **Step 3: Implement** `check`. Key files end in `.jks`, `.keystore`, `.p12`, `.pfx` or `.bks`.
- [x] **Step 4: Run it again.** Expected: `OK`.
- [x] **Step 5: Commit** `Refuse unsafe apps before listing`

### Task 3: The four apps and the recommended apps

**Files:** Create `tools/store/catalog.json`, `tools/store/catalog.py`, `tests/store/test_catalog.py`

**Interfaces:**
- Produces: `load(path: Path) -> Catalog` with `apps: dict[str, App]` and `recommended: list[dict]`; `write_metadata(app: App, versions: list[ApkFacts], out: Path) -> None` writes `out/<app id>.yml`; `yiu_json(catalog, timestamp_ms: int) -> bytes`.

- [x] **Step 1: Write the failing tests**
  - `set(load().apps)` equals the four IDs in Global Constraints.
  - `[(r["id"], r["source"]) for r in recommended]` equals the four recommended pairs, in that order, with sources `izzy`, `fdroid`, `fdroid`, `fdroid`.
  - Aurora's `warning` is exactly `F-Droid warns that Aurora sends your app list and phone details to Google. This can be enough to recognise your phone.`
  - Scansfer's signer is the key above. The other three are `null`.
  - Yoinker's description contains `updates its download engine from the internet once a day`.
  - Every permission has an explanation that is not empty.
  - The written file, read back as YAML, has `AllowedAPKSigningKeys` equal to the app's key, and `CurrentVersionCode` equal to the highest version.
  - `json.loads(yiu_json(c, 5))` equals `{"version": 1, "timestamp": 5, "recommended": [...], "permissions": {app id: {permission: explanation}}}`.
- [x] **Step 2: Run** `python3 -m unittest tests.store.test_catalog -v`. Expected: errors, no module.
- [x] **Step 3: Implement**, taking names and descriptions from each app's own README, and permissions from its manifest: Scansfer `CAMERA`; What-A-Browser `INTERNET`; Premium English none; Yoinker's nine. Task 1's real app files later show any that libraries add.
- [x] **Step 4: Run it again.** Expected: `OK`.
- [x] **Step 5: Commit** `Describe the Store's apps`

### Task 4: Build and sign the list

**Files:** Create `tools/store/build_list.py`, `tests/store/test_build_list.py`

**Interfaces:**
- Consumes: Tasks 1 to 3.
- Produces: `create_key(folder: Path) -> str` (the key's SHA-256); `build(catalog, apks: list[ApkFacts], key_folder: Path, out: Path, address: str) -> None`; `verify(out: Path, apks: list[ApkFacts], fingerprint: str) -> None`; `class ListError(Exception)`.

- [x] **Step 1: Write the failing tests** (sample app `com.politedroid`, versions 4, 5 and 6, with a test catalogue)
  - `create_key` makes `list.p12`, `password` and `fingerprint`, all with mode `0600`, in a `0700` folder. A second call raises `ListError` and leaves the files unchanged.
  - `build` gives `repo/entry.jar`, `repo/index-v2.json` and `repo/yiu.jar`, and `verify` accepts them.
  - Given versions 4, 5 and 6, only 5 and 6 are in the list and the folder.
  - A catalogue with the wrong key raises `ListError` naming `com.politedroid`. This is the silent case described above.
  - Changing one byte of an app file, of `index-v2.json` or of `yiu.jar` makes `verify` raise. So does a different fingerprint.
  - The password appears in no file under `out` and in no output.
  - A wrong password raises `ListError` with `The list key could not be opened`.
- [x] **Step 2: Run** `python3 -m unittest tests.store.test_build_list -v`. Expected: errors, no module.
- [x] **Step 3: Implement.** Key: RSA 4096, PKCS12, alias `yiu`, valid 10,000 days, random 32-byte password, given to `keytool` with `-storepass:env`. Work in a temporary folder and move it to `out` only after `verify` passes. `config.yml` uses `keystorepass: {env: YIU_STORE_PASS}`, the same for `keypass`, and `archive_older: 0`. Sign `yiu.jar` with the same key and method as `entry.jar`.
- [x] **Step 4: Run it again.** Expected: `OK`.
- [x] **Step 5: Commit** `Build and check the signed Store list`

### Task 5: The command

**Files:** Create `tools/store/publish.py`, `tests/store/test_publish.py`

**Interfaces:**
- Consumes: Tasks 1 to 4.
- Produces: `main(argv: list[str], ask=input) -> int` with
  `setup`, `check FILE...`, and `publish FILE... --remote URL [--projects DIR]`. Keys are in `~/.yiuos-store` unless `YIU_STORE_KEYS` is set. `--projects` holds the apps' source folders, for the key-file rule. If an app's folder is missing, the command says that this check was skipped.

- [x] **Step 1: Write the failing tests**, publishing to a bare git folder in a temporary folder
  - `check` returns 1 and prints every reason for a refused file, and 0 for a good one.
  - `publish` prints `NAME: new, version X` or `NAME: X to Y`, and any added permission, before asking `Publish this? [y/N]`.
  - Any answer except `y` leaves the remote commit unchanged and returns 1.
  - After `y`, the remote branch `gh-pages` has exactly one commit, containing `fdroid/repo/entry.jar` and `.nojekyll`.
  - Publishing one app keeps the others that were already published.
  - One bad file among two publishes nothing.
  - If the push fails, it returns 1, prints `Nothing was published`, and running it again succeeds.
  - If someone published in the meantime, the push is refused (use `--force-with-lease` with the commit it read).
  - With no key folder: `Run setup first`, returns 1, and no key is created.
- [x] **Step 2: Run** `python3 -m unittest tests.store.test_publish -v`. Expected: errors, no module.
- [x] **Step 3: Implement.** Before trusting published files, run `verify` on them. The new commit has no parent.
- [x] **Step 4: Run it again, then** `python3 -m unittest discover -s tests -t .`. Expected: both `OK`.
- [x] **Step 5: Commit** `Add the Store publishing command`

### Task 6: Guide, automatic tests and first real try

**Files:** Create `docs/store/publishing.md`; modify `.github/workflows/devices.yml`, `README.md`

- [x] **Step 1: Add a second job**, `Test Store list`, that installs `apksigner` and `tools/store/requirements.txt` and runs `python3 -m unittest discover -s tests/store -t .`. Push, and wait for it to pass.
- [x] **Step 2: Write the guide** in plain words: install on Windows with WSL; `setup`; copying the key folder to a second place, and what is lost without it; making release files of each app; `check`; `publish`; turning on GitHub Pages; adding the list to F-Droid on a phone with its address and fingerprint.
- [x] **Step 3: Commit and push** `Explain how to publish Store apps`
- [ ] **Step 4: With the owner.** These need the owner's PC, keys or decision:
  1. Make the `YiuOS-Store` project on GitHub.
  2. Run `setup` and make the backup.
  3. Run `check` on the real release file of each app, and confirm the key it prints. Record the confirmed keys in `catalog.json`.
  4. Run `publish`, then add the list to F-Droid on any Android phone, install an app, publish a higher version, and update it.

**Finished when** the tests pass, and an app from the list installs and updates in F-Droid.
