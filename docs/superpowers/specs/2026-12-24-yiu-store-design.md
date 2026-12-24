# Yiu Store: design

**Status:** waiting for the owner's approval. Nothing is built yet.

## Intent

The owner makes Android apps and wants YiuOS phones to offer them, without Google
and without tracking. YiuOS will include two apps that read the same signed list:

- **Yiu Store**, which shows only the owner's apps and looks like YiuOS.
- **F-Droid**, which shows the owner's apps beside its own open-source catalogue.

## Goals

- Install, update and remove the owner's apps in one tap on both phones.
- No account, ID, usage counting or list of installed apps sent anywhere.
- A changed or fake file never installs.
- The owner publishes an update with one command.

## Not included

Payments, reviews, ratings, other developers' apps in Yiu Store, recommendations,
and system updates.

## This would be a failure

- A phone sends anything that identifies its owner or lists their apps.
- Someone without the owner's keys can get an app onto a phone.
- Either app needs Google Play services.

## Approaches

| | Good | Bad |
| --- | --- | --- |
| A. Own app with a signed list in F-Droid's format | Matches YiuOS; the list works in F-Droid too | Most work |
| B. Include F-Droid, with the owner's list added | Little work; many more apps | Does not look like YiuOS |
| C. Own app reading GitHub releases | No list to publish | No signed list; GitHub limits checks |

The owner chose **A and B**. They share one list, so publishing happens once.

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
  says so on its "How it works" page.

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

The mockup shown on 2026-12-24 sets the look: light and dark, the YiuOS accent
colour, and three screens.

- **Store:** updates first, then every app with Get, Update or Open.
- **App page:** Get, Update or Open, Remove, pictures, what it does, "What it can
  use" in plain words, what is new, and a link to the source code.
- **How it works:** the automatic update switch and the privacy facts.

Behaviour:

- One app for Android 10 and 16, installed with YiuOS. Installs need no extra
  confirmation, because the owner's phone already trusts it.
- "What it can use" comes from the app file itself, so it cannot be wrong. An app
  without internet permission shows "No internet".
- Automatic updates are on: once a day, on Wi-Fi, and never while the app is open.
  An update that asks for a new permission waits for the person to tap Update.
  When the switch is off, the Store uses the internet only while it is open.
- The Store updates itself from the same list.
- It automatically updates only the apps it installed. F-Droid may offer the same
  update; the file is identical, so either one can install it.

Before installing, it checks that:

1. the list is signed with the list key built into the app;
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

## F-Droid

- The official F-Droid app, currently 2.0.3 (Android 7 or newer), exactly as F-Droid
  signs it. The build checks its SHA-256. It keeps itself up to date.
- The owner's list is added in `/product/etc/org.fdroid.fdroid/additional_repos.json`,
  the method [F-Droid documents](https://f-droid.org/en/2026/03/28/how-to-include-repos-in-rom.html)
  for 2.0. The older XML file is not needed, because YiuOS never ships an older F-Droid.
- F-Droid's own catalogue stays on. F-Droid 2.0 updates apps automatically by
  default. It gets no special rights from YiuOS, so Android may ask before installs.
- Its catalogue holds other people's apps. F-Droid marks known unwanted features,
  such as tracking, but YiuOS cannot vouch for them.

To test, because the guide does not say: that F-Droid's own catalogue still appears
beside an added list, and that both work on Android 10.

## Testing

- Automated: each check above with a wrong key, old list, changed file and wrong app
  name; all messages; no contact with any address except the list's.
- On both phones: install, update, remove, automatic update, restart during an
  update, and the same list in F-Droid.
- `check_privacy.py` must still pass on the finished build.

## Order of work

1. The list and publishing command, tested in F-Droid on any Android phone.
2. Yiu Store.
3. Both apps in the YiuOS builds.

Steps 1 and 2 do not need a finished YiuOS build.

## Calls made without asking the owner

- "A and B" means both apps are installed, and F-Droid keeps its own catalogue.
- Project name `YiuOS-Store`, on GitHub Pages under the owner's account.
- Keys on the owner's PC instead of GitHub: safer, but publishing needs that PC.
- Automatic updates on by default.

## Left to the builder

The code language and interface toolkit, how pictures are stored, exact spacing, and
how the publishing command is packaged.
