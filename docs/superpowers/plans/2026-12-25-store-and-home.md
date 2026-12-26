# Store and Home screen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Two Android apps that install on the owner's Xperia XA1 (Android 10): Yiu Store and the YiuOS home screen.

**Architecture:** One Gradle project in YiuOS-apps with `shared/` (colours, icons, parts), `store/` and `home/`. Everything that makes a decision is a plain class with tests; screens only show state. The Store keeps the big app lists in SQLite, one compressed record per app.

**Tech Stack:** Kotlin, Jetpack Compose (foundation only), Android's own JSON, network, database and job classes. Tests: JUnit, Robolectric, Compose test rule.

**Specs:** `../specs/2026-12-24-yiu-store-design.md`, `../specs/2026-12-24-interface-and-apps-design.md`. Screens: [shared](https://claude.ai/artifact/KXXiWJjxwrzXUN8Sj91thv), [Home](https://claude.ai/artifact/Qc4LET58bSVoysuMJUZR7u), [Store](https://claude.ai/artifact/2aizeruMdJChUaHH1FbKuJ).

## Global Constraints

- Android 10 (API 29) and newer; must also work as an ordinary app on other phones.
- No Google Play services, analytics or crash reporting. No library that contacts a server.
- The Store contacts only sources that are on, over HTTPS only.
- Words are exactly those in the designs. English only.
- Touch areas at least 44 dp. Light and dark.
- App names: `org.yiuos.store`, `org.yiuos.home`. No signing key in the project.

## Review Focus

- A list or app file changed on the way: refused, and nothing changes on the phone.
- A list of about 80 MB on a phone with 3 GB of memory: read piece by piece.
- An app that disappears, or is updated, while it is on the home screen or in a folder.
- No connection halfway through a download: it continues later.
- The GitHub sign-in sent to a server that is not `api.github.com`.

## Tasks

### Task 1: Project and shared look
**Produces:** `YiuTheme(dark){}`, `Yiu.colors`, `Symbol(name, size)`, `Card`, `PillButton`, `YiuSwitch`, `SearchField`, `BottomTabs`, `Notice`, `AppIcons.forPackage`.
- [x] Gradle project with the three folders, wrapper, Figtree and the 16 icons and 6 wallpapers
- [x] Test that every text colour pair is at least 4.5:1 in light and dark, and every symbol can be drawn
- [x] Build check on GitHub that runs all tests and keeps the APK files

### Task 2: Reading a signed list
**Produces:** `SignedJar.read(bytes, name, fingerprint): JSONObject`, `Catalog(db)`, `ListUpdater.update(source): Result`.
- [x] Tests: right key; wrong key; changed file; unsigned; hidden second archive; older list; wrong hash; full list; changes only; removed app; the previous list stays after every failure
- [x] Also run once against the real F-Droid and IzzyOnDroid lists

### Task 3: Choosing, downloading, checking, installing
**Produces:** `Chooser.best(app, phone)`, `Downloader.get(file)`, `ApkCheck.problem(file, expected)`, `Installer`.
- [x] Tests: newest version that fits the phone; same key as the installed app; beta skipped; continue after a cut; damaged file deleted; not enough space; wrong name, version or key; each message in the spec
- [x] Daily check: only on Wi-Fi, only apps the Store installed, a new permission waits for the person

### Task 4: GitHub
**Produces:** `GitHub.search`, `GitHub.release(repo)`, `GitHub.pick(assets)`, `SignIn`.
- [x] Tests: link and `owner/name` recognised; file choice; no app file; limit reached; code flow waits, slows down, expires, is refused; the sign-in never goes to another server

### Task 5: Store screens
- [x] Home, Browse, GitHub, App, Installed, Settings, Sign in; each compared with the design in light, dark and XA1 size

### Task 6: Home screen
**Produces:** `Layout` (pages, dock, folders; add, move, remove, make folder, clean up), `Search`, `Sums`.
- [x] Tests for each `Layout` action, a full page, an uninstalled app, saving and loading a damaged file; sums; search order
- [x] Screens: pages, folder, search, press and hold, widgets, drag to move; each compared with the design

### Not in this plan
Aurora tab (needs YiuOS on both phones); weather, notes and shopping widgets (they come with those apps); app lock (needs YiuOS to be safe).

## Result (2026-12-25)

Built in YiuOS-apps and tried on real Android 10 (720 x 1280, simulated phone). Not tried yet: installing from GitHub, signing in to GitHub, badges, app shortcuts, contacts, the daily update, Android 13 and 16, and a real XA1 or Mi A3.

Changes from the plan:
- Search opens the web in DuckDuckGo.
- "Tap one, or drag it" became "Tap one to add it": widgets are dragged only after they are on a page.
- Icons fill a page from the bottom in order. They cannot be left in the middle with gaps.
- Without the maker's list, the Store recommends Shizuku, Aurora Store, Termux and Hazel by itself.

## Added 2026-12-26

- Home has an app drawer with a colour bar (approved in Claude Design). Swiping up opens it; search has its own button.
- The Store tries again after a failed list download, continues one that was cut, and names the list that failed. It was tried on simulated Android 16.

## Motion

- Only move, scale and fade. No blur, and at most two full screens drawn at once.
- Screens take 280 ms, small changes 160 ms. Things that leave are faster than things that arrive.
- Nothing is animated while nothing changes, and Android's own switch for animations is followed.
- Anything on its way out takes no more taps.
- The drawer is built once, while Home is at rest. Opening it only moves it.
- `overlay/common/.../res/anim` and the same folder for `hinoki` slide whole screens in the system.
  They were checked with aapt2 only. They still have to be seen in a built ROM.

## Icons made on the phone

- Home makes a matching icon from the app's own icon, right on the phone. Nothing is sent.
- Each one is kept for its app version. After an app is removed its icon stays for 20 days, then it is deleted.
- Apps that have a drawn YiuOS icon keep that one.
