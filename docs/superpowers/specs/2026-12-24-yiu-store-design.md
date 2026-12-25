# Yiu Store: design

**Status:** approved by the owner on 2026-12-24, changed by the owner on 2026-12-25.
The [Store design](https://claude.ai/artifact/2aizeruMdJChUaHH1FbKuJ) sets the screens and
words. Where it differs from the text below, the design wins.

## Intent

The owner makes Android apps and wants YiuOS phones to offer them, without a Google
account, Google apps on the phone, or tracking. **Yiu Store** is one app that shows:

- the owner's apps, from the owner's own signed list;
- the F-Droid and IzzyOnDroid catalogues, inside the same screens;
- a short **Recommended apps** section;
- Aurora Store as a tab, only if the person installs it.

## Goals

- Install, update and remove any listed app in one tap on both phones.
- No account, ID, usage counting or list of installed apps sent anywhere.
- A changed or fake file never installs.
- The owner publishes an update with one command.

## Not included

Payments, reviews, ratings, personalised recommendations and system updates. Aurora
Store is recommended but never installed with YiuOS.

## This would be a failure

- A phone sends anything that identifies its owner or lists their apps.
- A file that its source did not sign gets onto a phone, or someone without the owner's
  keys can change the owner's list.
- The Store needs Google Play services, or contacts Google itself.

## Approaches

| | Good | Bad |
| --- | --- | --- |
| A. Own app with a signed list in F-Droid's format | Matches YiuOS; the list works in F-Droid too | Most work |
| B. Include F-Droid, with the owner's list added | Little work; many more apps | Does not look like YiuOS |
| C. Own app reading GitHub releases | No list to publish | No signed list; GitHub limits checks |

The owner first chose **A and B**, then asked for F-Droid to be embedded in the Store
and for IzzyOnDroid. So Yiu Store reads all three lists itself. A separate F-Droid
app would show the same apps twice, so YiuOS does not include one. The owner's list
stays in F-Droid's format, so people on other phones can add it to F-Droid.

## First apps

| App | Version seen | Before it can be listed |
| --- | --- | --- |
| Scansfer | 2.2.2 | Nothing known |
| Yoinker | 1.0.0 | Its page must say it updates its download engine from the internet once a day |
| Premium English (free) | 1.0 | Release build signed with a private key |
| What-A-Browser (`com.whatabrowser.wat.webview`) | 0.2.0 | Must be signed with a private key. Its instructions also allow a key stored in the public project, and anyone could sign with that |

Not listed: Xperia Flashtool and AgentKey (owner's decision), and the paid Premium
English Pro, which stays on itch.io.

## The list

- F-Droid's own format, made with its `fdroidserver` tools.
- Hosted on GitHub Pages in a separate public project, proposed name `YiuOS-Store`.
- Only `arm64-v8a` files, which suit both phones. Yoinker is about 80 MB.
- GitHub Pages allows 1 GB. The project keeps the newest two versions of each app
  and replaces its history when publishing, so old files do not pile up.
- GitHub sees the phone's internet address and which files it downloads. The Store
  says so in its settings.

### Keys

- The **list key** signs the list. The **Yiu Store key** signs the Store app. Each
  app also keeps its own key.
- They stay on the owner's PC, never in git or on GitHub, with a backup in a second
  place. If the list key is lost, every phone needs a new YiuOS version.

### Publishing

One command on the owner's PC takes finished APKs, checks them, signs the list and
uploads it. It refuses an app that:

- is unsigned, uses a debug key, or has a different key from the last version;
- has a key file in its public project;
- has a version number that is not higher;
- contains a known tracker or Google Play services;
- asks for a new permission that its description does not explain.

It shows what will change and asks before uploading.

## Yiu Store app

[The prototype](../../design/yiuos-prototype-3.html) sets the look: light and dark, the
YiuOS accent colour, and these screens.

- **Home:** updates first, then your apps, then Recommended apps.
- **Browse:** F-Droid and IzzyOnDroid together, with search and categories. Each app
  shows which one it comes from.
- **Aurora:** only when Aurora Store is installed and shown inside the Store.
- **Installed:** everything the Store installed, and updates.
- **App page:** Get, Update or Open, Remove, pictures, what it does, "What it can
  use" in plain words, warnings, what is new, and a link to the source code.
- **Store settings:** automatic updates, a switch each for F-Droid and IzzyOnDroid,
  the Aurora switch, and the privacy facts.

Behaviour:

- One app for Android 10 and 16, installed with YiuOS. Installs need no extra
  confirmation, because the owner's phone already trusts it.
- "What it can use" comes from the app file itself, so it cannot be wrong. An app
  without internet permission shows "No internet".
- Automatic updates are on: once a day, on Wi-Fi, and never while the app is open.
  An update that asks for a new permission waits for the person to tap Update.
  When the switch is off, the Store uses the internet only while it is open.
- The Store updates itself from the owner's list.
- It automatically updates only the apps it installed.

Before installing, it checks that:

1. the list is signed with that source's key, built into the app;
2. the list is not older than the last one seen;
3. the file matches the size and SHA-256 in the list;
4. the app name, version and signing key inside the file match the list.

When something goes wrong:

| Problem | What the person sees |
| --- | --- |
| No internet | The last list, with "No connection. Showing the list from DATE." |
| List fails its checks | "The app list could not be checked. Nothing was changed." The old list stays |
| File fails its checks | "This file was damaged or changed, so it was not installed." The file is deleted |
| Not enough space | "NAME needs X MB more space." |
| Signed with a different key | "Remove the installed NAME first. Its data will be lost." |
| Download interrupted | It continues from where it stopped |

It asks Android for: internet, installing and removing apps, seeing installed apps
(compared only on the phone), starting its daily check after a restart, and
notifications.

## F-Droid and IzzyOnDroid

| | F-Droid | IzzyOnDroid |
| --- | --- | --- |
| Address | `https://f-droid.org/repo` | `https://apt.izzysoft.de/fdroid/repo` |
| Signing key | From F-Droid's own site, checked by the builder in two places | SHA-256 `3BF0D6ABFEAE2F401707B6D966BE743BF0EEE49C2561B9BA39073711F628937A` |
| Made by | F-Droid, mostly built from source | The app makers, collected by IzzyOnDroid |

- Both are on by default and can be turned off.
- Their lists are large. The Store downloads the full list once, then only changes,
  and searches on the phone, so searches are never sent.
- An app in both lists appears once, from F-Droid. After installation it updates only
  from the source it came from, and only with the same signing key.
- Every warning these lists carry, such as tracking, is shown in plain words above
  the Get button. YiuOS cannot vouch for other people's apps.
- An app that needs a newer Android version than the phone has does not show Get.
- Each source sees the phone's internet address and what it downloads.

## GitHub

Added at the owner's request on 2026-12-25.

- Browse has a second part, **GitHub**: search projects, or paste a project's link.
- Get takes the newest full release and picks the `arm64-v8a` file, or one for every phone.
- Nobody checks these apps, and every app page says so. The file must match the size and
  the SHA-256 that GitHub gives. The first file's key is remembered, and an update with a
  different key is refused.
- GitHub is contacted only when that part is open, and for updates of apps from there.
- **Sign-in is optional.** It adds starred apps and more searches. It uses GitHub's code
  screen, so the Store never sees a password, and asks for no permissions, so it can read
  only public information. The sign-in is encrypted on the phone and goes only to
  `api.github.com`, never to download servers. It needs an "OAuth App" that the owner
  registers on GitHub. Until then the sign-in is hidden.
- A switch turns GitHub off, like the other sources.

The owner's own list has a switch too. When it is off, its apps are hidden.

## Recommended apps

Checked against both catalogues on 2026-12-24.

| App | Source | Shown on its page |
| --- | --- | --- |
| Shizuku 13.6.0 | **IzzyOnDroid only**; it is not in F-Droid | Apps allowed here can change system settings. On the XA1's Android 10 it needs a computer to start after each restart |
| Aurora Store 4.8.4 | F-Droid | F-Droid's warning that it sends the app list and phone details to Google |
| Termux 0.118.3 | F-Droid | 109 MB |
| Hazel 2.4.20 | F-Droid | It gets updates for its download engine from GitHub |

The four names are part of the owner's list, so they can change without a new Store.
Nobody can pay for a place, and the section is the same on every phone.

## Aurora Store inside the Store

Aurora conflicts with the "no Google tracking" rule, because it talks to Google Play.
It is therefore never preinstalled, and its warning appears before Get.

- Installed from Yiu Store, it appears as an **Aurora** tab with no icon of its own.
- **Show it inside the Store** can be turned off. The Store explains that Aurora must
  be reinstalled and that the person will be signed out of it, then asks. It removes
  Aurora, installs the same checked file again, and Aurora gets its own icon.
  Turning it back on works the same way.
- If the new installation fails, the Store says so and keeps a Get button. The file is
  downloaded and checked before the old copy is removed.
- Apps already installed with Aurora stay.
- YiuOS shows the unchanged Aurora app in the tab. It does not modify Aurora.

**Risk:** showing another app inside a tab uses parts of Android meant only for the
system, and they differ between Android 10 and 16. This is tried on both phones before
anything else is built on it. If it does not work well on one, the tab opens Aurora
full screen there, and the rest stays the same.

## Testing

- Automated: each check above with a wrong key, old list, changed file and wrong app
  name, for each source; all messages; no contact with any address except the
  sources that are turned on; no contact at all with Google; Aurora's switch in both
  directions, including a failed installation.
- On both phones: install, update, remove, automatic update, restart during an
  update, and Aurora in its tab. The owner's list is also tried in F-Droid.
- `check_privacy.py` must still pass on the finished build.

## Order of work

1. The list and publishing command, tested in F-Droid on any Android phone.
2. Yiu Store with the owner's apps.
3. F-Droid, IzzyOnDroid and Recommended apps.
4. The Aurora trial on both phones, then the tab and its switch.
5. The Store in the YiuOS builds.

Steps 1 to 3 do not need a finished YiuOS build.

## Calls made without asking the owner

- "Embed F-Droid" means its catalogue is inside Yiu Store, with no separate F-Droid app.
- Aurora is recommended with a warning, not installed with YiuOS.
- F-Droid wins when an app is in both catalogues.
- Project name `YiuOS-Store`, on GitHub Pages under the owner's account.
- Keys on the owner's PC instead of GitHub: safer, but publishing needs that PC.
- Automatic updates on by default.

## Left to the builder

The code language and interface toolkit, how pictures are stored, exact spacing, and
how the publishing command is packaged.
