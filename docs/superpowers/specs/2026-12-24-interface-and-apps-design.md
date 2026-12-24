# YiuOS interface and apps: design (stage 2)

**Status:** approved by the owner on 2026-12-24. Nothing is built yet.

## Intent

YiuOS should look and feel like the planned MiOS, at least as polished as MIUI, and
its own apps should save time in everyday use. The owner asked for better icons, better
wallpapers and more features in every app: "Not just looks, productivity, easy-to-use,
simplicity."

[The prototype](../../design/yiuos-prototype-3.html) is the reference for looks and
behaviour. Its people, messages, weather and files are samples.

## Rules for every app

- One main screen, at most five tabs at the bottom, and no setup before first use.
- The common action takes one tap. Rare actions sit in one menu.
- Deleting something offers **Undo**. Nothing asks "are you sure?" unless it cannot be
  undone.
- Plain words. Light, dark and Easy mode. Touch areas of at least 44 dp.
- Everything works without an account. Nothing is sent anywhere, except by the apps
  whose job needs the internet: Browser, Weather, Store and Messages (MMS).

## Would be a failure

An app that is slower to use than the one it replaces, a setting nobody can explain, or
any contact with a Google or tracking service.

## Features

| App | What it does beyond the basics |
| --- | --- |
| Phone | Find people by typing their name on the keypad, choose the SIM for each call, notes during a call saved to Notes, block unknown callers, remind me to call back |
| Messages | Pin, search, quick replies, copy a code with one tap, send later, remind me to reply |
| Camera | Photo, video, document to PDF, QR codes (shows the link first), timer, grid, zoom |
| Gallery | Search, simple editing that keeps the original, share without location, locked album, 30 days to restore |
| Browser | Blocks trackers and ads, reading view, private tabs, save a page for offline |
| Files | Search, categories, free up space, locked folder |
| Music | Search, shuffle, repeat, sleep timer, speed |
| Notes | Notes and checklists, pin, search, reminders; tick items on the home screen |
| Calculator | History, unit converter, split a bill |
| Clock | "Rings in 7 h 20 min", quick timers, laps, world clock that shows who is asleep, bedtime |
| Weather | "Take an umbrella. Rain likely at 17:00", hourly rain, five days, several places |
| Calendar (new) | Month view; type "Lunch with Maria Fri 13:00" to add an event |
| Recorder (new) | Marks for important moments, skip silence |
| Themes | Colour from the wallpaper, icon shape and size, lock screen clock, dark at sunset |
| Settings | Search, Focus (work, sleep, driving, family), privacy page, stop charging at 80%, Easy mode |
| Search | Opens apps, does sums, calls people, finds settings, saves a note |
| Store | [Its own design](2026-12-24-yiu-store-design.md) |

Weather uses a service that needs no account or key and gets only a rough location.
Which one is checked, with its privacy terms, before building.

## Icons and wallpapers

- One icon set, drawn for YiuOS as vectors, in soft, round and square shapes. Clock and
  Calendar show the real time and date.
- Six original wallpapers: Dunes, Aegean, Pines, Night, Glow and Paper. The prototype
  has 720x1560 versions. Final ones are made larger to fit both screens sharply.
- No Xiaomi artwork, names or fonts.

## Approaches

| | Good | Bad |
| --- | --- | --- |
| A. Write every app from zero | Full control | Very long; calls, camera and browser are hard to get right |
| B. Start from open-source apps where one is good, and give them the YiuOS look and features | Proven basics, much sooner | Each needs careful restyling and keeping up to date |
| C. Only restyle what LineageOS ships | Quickest | Misses most of the features asked for |

**Recommended: B.** Phone, Messages, Camera, Gallery, Clock, Calculator, Recorder and
Files start from LineageOS or other open-source apps. The home screen, Notes, Calendar,
Weather, Themes and Store are the likely new ones. Licences are checked for each. The
Browser uses Android's own web view.

## Order of work

1. Icons, wallpapers, colours and home screen.
2. Settings, Themes, lock screen, notifications and controls.
3. Phone, Messages, Clock, Calculator, Notes, Calendar.
4. Camera, Gallery, Files, Music, Browser, Weather, Recorder.

Each step gets its own plan and is tried on both phones before the next one starts.

## Risks

- **Two Android versions.** Android 10 (later 13) and 16 differ most in notifications, lock screen
  and recent apps. Apps are shared; those system parts are made twice.
- **Speed on the XA1.** It has 3 GB of memory. Blur and long animations are left out
  there if they stutter.
- **Charging limit.** It depends on whether each phone's charging hardware allows it.
  If not, YiuOS gives a reminder at 80% instead.
- **Camera quality** depends on each phone's own camera software.

## Testing

Automated tests for each feature above, screen checks in light, dark and Easy mode on
both screen sizes, `check_privacy.py` on the finished build, and a real-use check on
both phones.
