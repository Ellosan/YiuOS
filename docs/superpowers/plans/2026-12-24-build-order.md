# YiuOS: build order

Both designs were approved on 2026-12-24. The owner's decisions of 2026-12-25 below
change where the work lives and what comes first.

## Decisions (2026-12-25)

- **Projects:** the GitHub organization `YiuOS-org` holds YiuOS (moved from the owner's account),
  YiuOS-apps (public, one folder per app) and YiuOS-Store (the signed app list). The
  owner's own apps stay on the owner's account.
- **Nothing starts until the organization and its projects exist.**
- **Every app is designed in Claude Design before it is built:** one design per app,
  plus a shared one for colours, icons and buttons. They start from prototype 3. Claude
  makes the first version, the owner edits it, and the owner approves it.
- **First designs:** Home screen and Store.
- **Language:** English only in the first version.
- **Other phones:** apps also install on other phones with Android 10 or newer where
  possible, but work best on YiuOS.
- **How apps are made:** hard ones start from open-source apps; simple ones are new.
- **Extras in the first version:** home screen widgets, app lock, and lock screen
  shortcuts. Backup and restore is not included.
- **Trying apps:** on the owner's Xperia XA1, which runs Android 10.
- **First YiuOS build on the PC:** no date yet. Work that does not need it goes on.

Still open: whether plan 1 is built by Claude alone with one review at the end, or with
a helper for each step.

## Plans

Each line gets its own plan, written when the one before it is finished. Its designs
are approved in Claude Design first.

| | Plan | Needs |
| --- | --- | --- |
| 1 | [App list and publishing command](2026-12-24-store-list.md) | Nothing |
| 2 | Yiu Store with the owner's apps | 1 |
| 3 | F-Droid, IzzyOnDroid and Recommended apps in the Store | 2 |
| 4 | Icons, wallpapers, colours and home screen | Nothing |
| 5 | Settings, Themes, lock screen, notifications and controls | 4, and both phones running YiuOS |
| 6 | Aurora trial on both phones, then its tab and switch | 3, and both phones running YiuOS |
| 7 | Phone, Messages, Clock, Calculator, Notes, Calendar | 4 |
| 8 | Camera, Gallery, Files, Music, Browser, Weather, Recorder | 4 |

"Both phones running YiuOS" means the stage 1 builds have been made on the friend's PC
([guide](../../devices/build-pc.md)) and started on the phones. That can happen while
plans 1 to 4 are in progress.
