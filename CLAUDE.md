# CLAUDE.md

Wristless is an Android app (Java, Views, no library dependencies) of home-screen watch-face widgets.
`README.md` explains each face, the widget architecture, the artwork generators and the fonts. Read
the relevant section before changing a face. This file holds the rules and traps.

This repository is public: keep secrets, credentials and personal or machine-specific details out of
it, including this file.

## Build

Needs JDK 17 (set `JAVA_HOME` if `java` isn't on the path) and Android SDK platform 36, with
`sdk.dir` in `local.properties`. minSdk is 31.

```sh
./gradlew :app:assembleDebug      # app/build/outputs/apk/debug/app-debug.apk
./gradlew :app:assembleRelease    # R8 + resource shrinking; signed only if keystore.properties exists
```

`keystore.properties` and the keystore are git-ignored; never read, print or commit them. R8 renames
resources in the release APK (fonts become e.g. `res/hN.ttf`), so a missing file name there isn't a
missing resource.

## Testing

Run `python3 tools/regress.py all` before a release, with the test devices connected over adb. It
builds, lints, reruns the generators, checks the website in headless Firefox, then installs the
release APK on every device and checks the app's pages and the widgets on the home screen; results
and screenshots go to `build/regress/`. `--pin` adds a widget for each face a device lacks (one at a
time, as below). Machine paths and the private/banned word lists live in the untracked
`tools/regress.local.json` (format in the script's docstring). The generators and the device checks
use `.venv` (`python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt`).

The script can't judge how a face looks. Check a change by adding the widget to a real launcher's
home screen; the in-app preview doesn't go through the launcher, so it misses launcher-only failures.

- Test the LCD faces both with and without the exact-alarm permission. Revoke it with
  `adb shell appops set --uid io.github.rijumone.wristless SCHEDULE_EXACT_ALARM deny` (the Settings
  toggle sets the uid mode, which overrides the package mode); restore with `allow`. Android 13 grants
  it at install; Android 14+ denies it, so a fresh install there is the real first-run case.
  Turning it off with widgets in place: their backup alarm switches them to the fallback within
  about 15 minutes (`Alarms.java`).
- minSdk is 31: guard every newer API with a `Build.VERSION.SDK_INT` check (lint's NewApi errors must
  stay at zero). An Android 12 emulator is the way to catch what slips through.
- The launcher's pin dialog shows the static `previewLayout`, so it shows LCD digits whatever the
  permission state. Judge from the widget on the home screen.
- Stock Launcher3 crashes ("Can't find space to add the item") and drops the widgets if several pin
  requests queue up while the app is in front. Pin one widget, go home, then pin the next.
- Don't `am force-stop` the app after adding widgets: it cancels their alarms until the next update.

## Product rules

- The app and website never talk about brands, branding or the lack of it ("unbranded", "no logos"), in
  copy, labels or images. The text slot at the top of a dial is called "Upper text".
- Faces are unbranded: no brand names or logos in the app, face names or artwork. Every piece of
  printed text is editable, and the logo is empty by default.
- Match the reference photo closely: measure proportions, positions and lettering from it.
- Draw the watch dead centre: level and the same on both sides (bar crowns and pushers), even if the photo was
  taken from off centre. Don't draw the bracelet or strap.
- No `INTERNET` permission, analytics or ads. The website and `PRIVACY.md` promise this.
- The application id `io.github.rijumone.wristless` is final.

## Code map

In `app/src/main/java/io/github/rijumone/wristless/`:

- `Face`: the enum of all faces; the app's list and `FaceActivity` (preview, text, colours) use it.
- `*Face`: builds a face's `RemoteViews`, used by both the widget and the in-app preview.
- `AnalogFace` / `AnalogWidgetProvider`: shared by Diver, Octagon, Roman, Solar, Duo, Moon, Reef, Chrono, Sunset, Circuit and 5 Sports
  (`SportsWidgetProvider` adds the GMT hand, `ChronoWidgetProvider` the 24-hour hand at 3).
- `LcdFace`: shared by World Time, Data Bank and Retro Black, whose watches are painted bitmaps: places the views and
  draws print and LCD segments. `tools/world_art.py`, `databank_art.py` and `retroblack_art.py` paint the watches,
  with `tools/paint.py`.
- `LcdWidgetProvider`: shared by World Time, Data Bank, Retro and Retro Black, with the minute alarm. It sizes
  the face for the current orientation and redraws it when the size changes.
- `Zones`: each face's time zone (the phone's by default, or a city's), city names and coordinates. Anything that reads the
  time or date must use `Zones.of(context, face)`, never the system default, and every `AnalogClock` hand and LCD
  `TextClock` gets `setTimeZone(Zones.forViews(...))`, null included, since a launcher may reapply new views to old
  ones. While a face's upper text (slot key `brand`) is empty, `DialTexts.get` returns the chosen city (not on World
  Time, whose LCD window shows it); the editor
  uses `DialTexts.stored`.
- `ExactAlarmActivity`: the widget configure activity of the LCD faces. It asks for the exact-alarm
  permission when such a widget is added, unless it's granted or was declined in the last 2 minutes.
  It always returns `RESULT_OK`, so the widget is added either way. `FaceActivity`'s "Add to home
  screen" asks the same question before pinning, and its own card links to the setting.
- `Backlight`: the backlight setting (Auto, On, Off) of World Time, Data Bank, Retro and Retro Black, and the helpers that
  set a view lit, unlit or both (day and night variants); `LcdFace.showLcd` and friends, and `RetroFace`, use them.
- `DialTexts`, `FaceColors`: the user's text and colours. `Presets`: the analog faces' palettes, kept the
  same as the website's in `docs/app.js`. Palette names are unbranded too, except
  5 Sports' Pepsi, Batman, Cola and Midnight, which the owner chose to keep.
- `*Art`, `*Geometry`: generated.

**Generated files:** don't edit `*Art.java`, `*Geometry.java`, `layout/*_hands.xml`, the face
drawables and `.webp` pictures, `assets/zones.tsv` or the Dial LCD fonts by hand. Change the script in `tools/` and rerun it.

The website's artwork is `docs/watches-data.js`; a generator writes its own face's line with
`dialkit.write_web_face`. Run the generators with a Python that has fontTools; World Time,
Data Bank and Retro Black also need numpy, scipy, Pillow and cairocffi. Copy changed fonts to `docs/assets/fonts/`.

**A new face** needs a generator, a `*Face` and provider, a `Face` entry, `DialTexts` slots, widget
and preview layouts, a `*_widget_info.xml`, a manifest receiver, strings and a README section, and
belongs on the website (`docs/`).

## Widget constraints

- The launcher can't load the app's fonts. Render styled text to bitmaps (`FaceText`).
- Only an `AnalogClock` seconds hand moves in discrete steps; minute and hour hands creep. Live seconds
  digits are a wheel-shaped seconds hand in a clipping frame. Any other live digits need an app redraw.
- Exact alarms need the user's permission, which Android 14+ denies to new installs. Every face must
  still work without it: the LCD faces fall back to a `TextClock` in the phone's font for HH:MM.
  Phones' condensed fonts differ in width, so leave room for `12:34` (`textScaleX` in the layout).
- Solar and Duo have a date-only LCD, redrawn at midnight like a date window, so they need no exact alarms
  and no `ExactAlarmActivity`. Moon's weekday, date and moon phase, Reef's and Sunset's day and date, and Chrono's date, work the same way.
  Circuit's day and date in dots do too, and its LCD seconds are a wheel like World Time's, so it needs neither.
- A new LCD face that shows the time needs `android:configure` pointing at `ExactAlarmActivity` in its `*_widget_info.xml`.
- aapt rejects `pathData` strings over 32K characters. Split them.
- Use a static `previewLayout`, not live clocks.

## Sweeping seconds

5 Sports, Reef and Sunset always sweep on Android 16+; the owner saw no battery cost on their phone and had
the "Smooth seconds" switch removed. `SweepHand` writes a
RemoteCompose document by hand, as Google's writer library is in alpha, and `AnalogFace.showSweep` nests
it over the clock as `RemoteViews(DrawInstructions)`. The README explains the idea. Traps:

- Use only operations of document API level 6 (Android 16), with the tagged header (major `0x048C0001`,
  minor 0). Only that header carries the frame rate; without it the clock redraws at the display's rate.
- Ids and operators are NaN bit patterns. Keep them as ints; a float conversion can change them.
- Draw the hand's picture at twice its shown size, or turning it blurs the needle.
- A limit of 20 frames a second gave about 12 redraws on the test VM, also from the neighbouring home
  page, and none behind another app.
- Below Android 16 the hand ticks. Don't bring back the adb command (`device_config put widget
  AnalogClockFeature__analog_clock_seconds_hand_fps`): it makes every clock on the phone sweep, the quartz
  faces too, and from Android 16 adb can't set it without root.
- Tested on an Android 17 virtual machine with Launcher3; an earlier standalone version also worked on
  a real Android 17 phone. Android 16 is checked only against its parser's source. Android 15 has the
  same API but is untested, so the hand ticks there.

Only faces inspired by an automatic may sweep, so this is for 5 Sports, Reef and Sunset alone. Diver, Octagon, Roman,
Solar, Moon, Chrono and Circuit are inspired by quartz watches and must tick (Duo has no seconds hand; Circuit's seconds are LCD digits), on the website too (`SWEEP_FACES` in `docs/app.js`).
