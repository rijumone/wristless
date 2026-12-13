# Wristless

Watch faces for your Android home screen: home-screen widgets (not Wear OS faces) of unbranded watch
faces inspired by real watches, analog, digital and both, for Android 12+. The app lists the faces;
each has a screen with a live preview, its editable printed text, and a button to add it to the home
screen.

## Community

- **Show your home screen**: post a screenshot of your setup in
  [Discussions](https://github.com/rijumone/wristless/discussions).
- **Request a face**: [open a face request](https://github.com/rijumone/wristless/issues/new?template=face_request.yml)
  with photos of a watch you own, want, or spotted in the wild. Upvote the requests you'd like to see.
- **Report a bug**: [open a bug report](https://github.com/rijumone/wristless/issues/new?template=bug_report.yml).

Faces are inspired by real watches, never copies of them: no brand names or logos, and every piece
of printed text is editable, with the logo empty by default.

## Faces

The first face is **Diver**: black 60-minute bezel with numerals, a trapezium marker with a lume pip,
framed lume dots and batons, date at 3, arrow hour hand, sword minute hand and a red seconds hand
with a lume triangle. Its geometry is measured from a reference photo.

The dial text is editable in the app (top line, bottom line and the two words beside the 6).
The top line is empty by default; the others default to `WR 200M`, `JAPAN` and `MOV'T`.

The second face is **World Time**: a digital world-time watch with a steel case, a large LCD time
with live seconds, day and date, a small LCD analog dial with a 60-second ring, and a world map.
The window above the map shows the city of the phone's time zone and its UTC offset; the map darkens
that zone's band and marks the city. This comes from the time-zone name and the time-zone database's
coordinates for it (`assets/zones.tsv`), so it needs no location permission: anyone on India time
sees Kolkata. Its printed text is editable too; the logo is empty by default. Like the watch, it
shows the date month first and the day in English, and shows `PM` but nothing for AM.

The third face is **Octagon**: a steel octagonal case with a polished outer bevel and a brushed
top, a vertically brushed dial with a darker minute track, faceted batons, applied square-cut 12
and 6, a date window at 3, and skeleton hands with lume plots and broad faceted tails. Its printed
text is editable: the logo (empty by default), `WATER RESIST`, `50M`, and `JAPAN` / `MOV'T` beside
the 6.

The fourth face is **5Sports**: an automatic GMT sports watch with a coin-edge bezel and a two-tone
24-hour insert, a 24-hour inner ring, a sunburst dial with framed lume dots, a triangle at 12 and
batons at 6 and 9, a cushion date window at 3, lume hour and arrow minute hands, a black-tailed
seconds hand and a gold GMT hand. Its printed text is editable: the logo (empty by default),
`Automatic` in script and `GMT`. The GMT hand shows UTC by default; the face screen lets you pick
the phone's own zone or any other.

The fifth face is **Data Bank**: a steel databank digital watch seen square on, with an engraved top
band, side pushers and two large pushers below a big LCD. The LCD shows the day in dot-matrix
letters (with `DST` while daylight saving time is on), the time with `P` for afternoon, the seconds,
and the year and date. Its printed text is editable: the top band (`ILLUMINATOR`), the logo (empty by
default), `WATER RESIST`, `MULTI LINGUAL`, `DATA BANK` and `10 YEAR BATTERY`.

The sixth face is **Roman**: a gold rectangular dress watch with a stepped bevel and a crown at 3, a
champagne sunburst dial, black Roman numerals that lean towards the centre, a railway minute track
with a box at 6, gold lance hours and minutes, and a thin seconds hand. Its printed text is editable:
the logo (empty by default), `WR 50M`, and `JAPAN` and `MOV'T` in the box at 6.

### Colours

The analog faces (Diver, Octagon, 5Sports and Roman) have a colour for each part of the watch: case, dial,
markings and text, indices, hands, lume and seconds hand, the bezel and its markings (5Sports: each
half of the insert), the 5Sports GMT hand and text, and Roman's case, dial, markings, hands and
seconds hand. Choose
from a palette or enter a hex colour; *Default* restores one, *Reset* all of them.

## How it works

Each analog widget stacks three layers (`res/layout/widget_diver.xml`, `widget_octagon.xml`):

1. An `ImageView` with the dial, in the chosen colours.
2. Image views for each line of dial text and the date. The launcher can't load fonts bundled with
   an app, so `FaceText` renders these into bitmaps with the right fonts, sized and placed for
   the widget's size.
3. The hands: one `AnalogClock` per hand part, with a transparent dial, then the seconds cap.

On Android 12+ the system animates `AnalogClock` widgets, seconds hand included, so no service
runs. `AnalogWidgetProvider` redraws the date from an inexact alarm just after midnight (the system
may run it up to about 10 minutes late) and when the time, time zone or app changes. The in-app
preview uses the same views as the widget (`DiverFace`, `OctagonFace`, `SportsFace`, `RomanFace`).

**The GMT hand** turns once a day, which an `AnalogClock` can't do, so `SportsFace` draws it into a
bitmap at its angle, under the other hands. `SportsWidgetProvider` redraws just that image (a
partial update) every 4 minutes, which is 1 degree, from a non-wakeup alarm: exact if the app has the
*Alarms & reminders* permission, otherwise inexact with Android's shortest window (10 minutes). A
non-wakeup alarm never wakes a sleeping phone; it runs when the phone next wakes.

**Sweeping seconds.** The launcher moves every widget seconds hand once a second; apps can't change
that. On Android 14's Pixel launcher a device setting raises it to 6 steps a second, the beat of a
typical automatic, for all clock widgets and only while the home screen shows (the 5Sports screen
shows the command and copies it):

```sh
adb shell device_config put widget AnalogClockFeature__analog_clock_seconds_hand_fps 6
```

`device_config delete widget AnalogClockFeature__analog_clock_seconds_hand_fps` undoes it. Because
World Time and Data Bank turn their seconds digits on an `AnalogClock` wheel, the setting makes those
digits roll from one number to the next rather than change at once. Faking
a sweep inside the widget doesn't work: an animated drawable restarts from zero whenever the home
screen reappears, so it would show the wrong second until the app woke to correct it.

**Colours.** The generators split each dial into layers, one colour section each, drawn in grey
relative to the section's default colour. `AnalogFace` multiplies each layer by the chosen colour
and flattens them into one bitmap, so shading survives any colour. Highlights brighter than a
section's colour are translucent white in an untinted layer. A section ending in `+` is its base
colour lifted a little (the Diver's chapter ring), one ending in `-` a deeper shade (the Octagon's
minute track). Each hand is split the same way, and its `AnalogClock`s tint the hands with
`setHourHandTintList` and friends in multiply mode, which the launcher applies itself. The colours
live in `FaceColors` (one preferences file per face); the generated `DiverArt` and `OctagonArt`
list the sections, layers and hand parts (and `SportsArt`, `RomanArt`).

### World Time

`res/layout/widget_world.xml`, built by `WorldFace`:

- **Seconds** run in the launcher with no app work. A second `AnalogClock`, much larger than the
  face, has a second hand that is a wheel carrying all 60 two-digit numbers
  (`world_sec_wheel.xml`). Each is pre-turned so the one the hand brings into the seconds window is
  upright, and the window is a small frame that clips everything else.
- **The small dial** is an ordinary `AnalogClock` with LCD-segment hands.
- **The time** (HH:MM and PM) is a bitmap in the app's own LCD fonts, which the app redraws each minute
  from an exact, non-wakeup alarm set to fire 0.3 s before the minute turns. While the screen is
  off the alarm waits, and it runs as soon as the phone wakes. The day and date are redrawn with it,
  and the city, offset and map every 15 minutes, which catches daylight-saving changes.
- Exact alarms need the *Alarms & reminders* permission, which Android 14 doesn't give new installs.
  The face screen asks for it. Without it, the time is a `TextClock` in the phone's condensed font;
  seconds, dial and date still work, and the date is redrawn after midnight.

### Data Bank

`res/layout/widget_databank.xml`, built by `DataBankFace`, works the same way: seconds on a wheel
(`databank_sec_wheel.xml`), and the day, time and date as bitmaps redrawn each minute. The minute
alarm and its fallback are shared with World Time in `LcdWidgetProvider`.

## Artwork

The face is drawn in code: `tools/gen_diver.py` writes the vector drawables
`res/drawable/diver_*.xml`. Edit the script and rerun it rather than editing the XML. It needs
fontTools (`pip install fonttools`), because it converts the bezel numerals from
`tools/fonts/Rajdhani-Bold.ttf` into paths:

```sh
python3 tools/gen_diver.py
```

`tools/gen_octagon.py` does the same for Octagon (`res/drawable/octagon_*.xml`, the hand layout
`layout/octagon_hands.xml` and `OctagonArt.java`); `--svg FILE` writes a preview at 10:08:36.
`tools/gen_sports.py` does the same for 5Sports (`res/drawable/sports_*.xml`, `layout/sports_hands.xml`,
`SportsArt.java`, and the widget picker's preview overlays); `--svg FILE` writes a preview. Its bezel
and inner-ring digits are drawn as strokes (`StrokeDigits`) to match the photo's lettering.
`tools/gen_roman.py` does the same for Roman (`res/drawable/roman_*.xml`, `layout/roman_hands.xml`,
`RomanArt.java` and the picker preview); `--svg FILE` writes a preview. Its Roman numerals are the
project's own polygon glyphs, sheared so each one leans along its radius as on the photo.
The analog generators share `tools/dialkit.py` (colour layers, hand parts, glyph outlines as paths,
Java metadata).

`tools/gen_lcd_font.py` builds the LCD fonts from segment shapes matched to the reference photos:
for World Time, the italic `res/font/dial_lcd_bold.ttf` (digits) and `dial_lcd.ttf` (digits and
letters); for Data Bank, the upright `dial_lcd_upright_bold.ttf` and `dial_lcd_upright.ttf`, whose
digits have cut corners.

`tools/gen_world.py` does the same for World Time (`res/drawable/world_*.xml`). It also writes
`assets/zones.tsv` from the tzdata in `/usr/share/zoneinfo`, the shared positions in
`WorldGeometry.java`, and the map from `tools/ne_110m_land.geojson` (Natural Earth 1:110m land,
public domain). The side labels and dial numerals are baked in from Archivo. Pass `--svg FILE` to also
write a preview of the face.

```sh
python3 tools/gen_world.py
```

`tools/gen_databank.py` does the same for Data Bank (`res/drawable/databank_*.xml` and
`DataBankGeometry.java`, which also carries the 5x5 dot-matrix letters for the day). It reuses
`gen_world.py`'s drawing helpers and accepts `--svg FILE`.

## Fonts

All fonts are under the SIL Open Font License 1.1; the licenses ship in `assets/licenses/`.

| Use | Font | Where |
| --- | --- | --- |
| Bezel numerals | Rajdhani Bold (its `I` stands in for `1`) | Baked into `diver_dial_*.xml` |
| Date | Michroma | `res/font/michroma.ttf` |
| Top line | Archivo, width 125, weight 700 | `res/font/archivo_expanded_bold.ttf` |
| Bottom line | Tinos Bold | `res/font/tinos_bold.ttf` |
| Beside the 6 | Archivo, width 125, weight 600 | `res/font/archivo_expanded_semibold.ttf` |
| Octagon: printed text, date | Archivo, width 100, weight 600 | `res/font/archivo_semibold.ttf` |
| World Time: time, seconds | Dial LCD Bold (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_bold.ttf` |
| World Time: day, date | Dial LCD (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd.ttf` |
| World Time: printed text | Archivo, width 125, weights 700 and 600 | as above |
| World Time: city and offset | Michroma | as above |
| 5Sports: `Automatic` | Pinyon Script | `res/font/pinyon_script.ttf` |
| 5Sports: `GMT` | Tinos Regular | `res/font/tinos_regular.ttf` |
| 5Sports: logo | Tinos Bold | as above |
| 5Sports: date | Archivo, width 100, weight 600 | as above |
| Data Bank: time, seconds, `P` | Dial LCD Upright Bold (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_upright_bold.ttf` |
| Data Bank: year and date | Dial LCD Upright (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_upright.ttf` |
| Data Bank: printed and engraved text, `DST` | Archivo, width 125, weights 700 and 600 | as above |
| Roman: logo | Archivo, width 125, weight 700 | as above |
| Roman: `WR 50M` | Tinos Bold | as above |
| Roman: `JAPAN`, `MOV'T` | Archivo, width 100, weight 600 | as above |
| Roman: numerals | this project's own outlines (`tools/gen_roman.py`) | Baked into `roman_dial_*.xml` |

The Archivo, Tinos and Michroma files are static instances of the variable fonts, cut down to Latin
characters; Pinyon Script is cut down the same way. The Dial LCD fonts are this project's own.

## Build

Requirements: JDK 17, Android SDK with platform 35.

```sh
echo "sdk.dir=/path/to/Android/sdk" > local.properties
./gradlew :app:assembleDebug
```
