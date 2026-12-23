# Wristless

Watch faces for your Android home screen: home-screen widgets (not Wear OS faces) of watch
faces inspired by real watches, analog, digital and both, for Android 12+. The app lists the faces;
each has a screen with a live preview, its editable printed text, and a button to add it to the home
screen.

## Community

- **Show your home screen**: post a screenshot of your setup in
  [Discussions](https://github.com/rijumone/wristless/discussions).
- **Request a face**: [open a face request](https://github.com/rijumone/wristless/issues/new?template=face_request.yml)
  with photos of a watch you own, want, or spotted in the wild. Upvote the requests you'd like to see.
- **Report a bug**: [open a bug report](https://github.com/rijumone/wristless/issues/new?template=bug_report.yml).

Faces are inspired by real watches, never copies of them, and every piece of printed text is editable.
The upper text starts empty.

## Faces

The first face is **Diver**: black 60-minute bezel with numerals, a trapezium marker with a lume pip,
framed lume dots and batons, date at 3, arrow hour hand, sword minute hand and a red seconds hand
with a lume triangle, and a fluted crown between its guards. Its geometry is measured from a reference photo.

The dial text is editable in the app (top line, bottom line and the two words beside the 6).
The top line is empty by default; the others default to `WR 200M`, `JAPAN` and `MOV'T`.

The second face is **World Time**: a digital world-time watch with a steel case, a large LCD time
with live seconds, day and date, a small LCD analog dial with a 60-second ring, and a world map.
The window above the map shows the city of the watch's time zone (see [Time zones](#time-zones)) and its UTC offset; the map darkens
that zone's band and marks the city. This comes from the time-zone name and the time-zone database's
coordinates for it (`assets/zones.tsv`), so it needs no location permission: anyone on India time
sees Kolkata. Its printed text is editable too; the upper text is empty by default. Like the watch, it
shows the date month first and the day in English, and shows `PM` but nothing for AM.

The third face is **Octagon**: a steel octagonal case with a polished outer bevel and a brushed
top, a vertically brushed dial with a darker minute track, faceted batons, applied square-cut 12
and 6, a date window at 3, and skeleton hands with lume plots and broad faceted tails. Its printed
text is editable: the upper text (empty by default), `WATER RESIST`, `50M`, and `JAPAN` / `MOV'T` beside
the 6.

The fourth face is **5 Sports**: an automatic GMT sports watch with a coin-edge bezel and a two-tone
24-hour insert, a 24-hour inner ring, a sunburst dial with framed lume dots, a triangle at 12 and
batons at 6 and 9, a big fluted crown at 4, a cushion date window at 3, lume hour and arrow minute hands, a black-tailed
seconds hand and a gold GMT hand. Its printed text is editable: the upper text (empty by default),
`Automatic` in script and `GMT`. The GMT hand shows UTC by default; the face screen lets you pick
the watch's own zone or any city's.

The fifth face is **Data Bank**: a polished steel databank digital watch with raised lettering on a curved top
band, side pushers and two large pushers below a big LCD. The LCD shows the day in dot-matrix
letters (with `DST` while daylight saving time is on), the time with `P` for afternoon, the seconds,
and the year and date. Its printed text is editable: the top band (`ILLUMINATOR`), the upper text (empty by
default), `WATER RESIST`, `MULTI LINGUAL`, `DATA BANK` and `10 YEAR BATTERY`.

The sixth face is **Roman**: a gold rectangular dress watch with a brushed frame on a polished case whose sides
curve in towards the middle, four lugs, a dark bevel and a fluted crown at 3, a
champagne sunburst dial, black Roman numerals that lean towards the centre, a railway minute track
with a box at 6, gold lance hours and minutes, and a thin seconds hand. Its printed text is editable:
the upper text (empty by default), `WR 50M`, and `JAPAN` and `MOV'T` in the box at 6.

The seventh face is **Retro**: a classic steel digital watch with a chamfered octagonal case,
three pushers, a dark grey bevel, and a black dial with a
blue border line. The LCD shows the day in two segment letters, the date, `PM` in the afternoon (in
12-hour mode; nothing in the morning), the time and smaller seconds; the time-signal and alarm marks
are fixed print. Its printed text is editable: the upper text (empty by default), `ALARM CHRONO`, the blue
band (`ELECTRO LUMINESCENCE`, the first letter of each word large), `ILLUMINATOR` between red
arrowheads, `WATER RESIST`, and the pusher labels `LIGHT`, `MODE` and `START/STOP`.

The eighth face is **Retro Black**: a gunmetal digital watch with two pushers on the left and
one on the right, and black glass with two pale border lines. Its LCD is a negative one, light segments on
near-black: the day in two segment letters, the date, `PM` in the afternoon (in 12-hour mode), the time and smaller
seconds; the time-signal and alarm marks are fixed. Its printed text is editable: the upper text (empty by default),
`WR` in its frame, the grey band (`ALARM CHRONOGRAPH`), `ILLUMINATOR` between arrowheads, `WATER RESIST`, and the
pusher labels `LIGHT`, `MODE` and `START/STOP`.

The ninth face is **Solar**: a steel analog-digital watch with a tonneau case, side guards and three
pushers, a black minute ring, a charcoal sunray dial with applied batons and a double 12, lumed hands,
and a thin seconds hand with a broad counterweight. The small LCD shows the day in two letters and the
day of the month, in dots; the reception mark on it is fixed. Its printed text is editable: the upper text and
the line below it (both empty by default), `RADIO SYNC`, `SOLAR POWERED`, `WT` and `RCVD` above the LCD,
and the letters on the minute ring (`RIMW`), each in place of a minute mark.

The tenth face is **Duo**: a slim rectangular watch with hands over a small LCD: a gunmetal case with cut corners and
short lugs, two pushers on the left and one on the right, a teal sunray dial with gold hour lines and a
minute track that follow the dial's shape, a double index at 12 and plain tapered hands, with no
seconds hand. The amber LCD shows the month, the day and the weekday in two English letters; the
time-signal and alarm marks are fixed print. Its printed text is editable: the upper text (empty by default),
`QUARTZ` and `WATER RESIST`. Its colours include the display's background and digits.

Because the LCD shows only the date, Duo is redrawn at midnight like the analog faces and needs no
exact-alarm permission. It is taller than wide, so its widget carries one layout for each size the
launcher reports (portrait and landscape) and the launcher shows the one that fits.

The eleventh face is **Moon**: a polished steel watch with large rounded corners, a crown and short
lugs, a white brushed dial with round-ended blue indices and hands, a big 12 and a
ticking seconds hand. Small hands show the weekday on the left and the day of the month on the right,
and a moon on a starry disc shows tonight's phase in the window below. Its printed text is editable:
the upper text (empty by default), `WATER RESIST`, `50M`, `JAPAN` and `MOV'T`. The weekday letters, in
English, are part of the dial.

The phase is worked out on the phone from the date, by counting mean lunar months from a known new
moon, so it can be about half a day from the true one. The disc turns half a turn a month: the moon
rises from behind the left hump, is full in the middle and sets behind the right one. The weekday,
date and moon are redrawn at midnight, without the exact-alarm permission.

The twelfth face is **Reef**: an automatic diver with a twelve-sided steel bezel, whose black 60-minute
insert is red for the first 20 minutes, a guarded crown, a ridged black dial with two faint circles, framed
pointed lume indices (a double one at 12), the day and date in one white window at 3, broad lume hands
and a red seconds hand that sweeps ([see below](#how-it-works)). Its printed text is editable: the upper
text (empty by default), `AUTOMATIC`, `WATER RESIST` and `20 BAR`. The day is in English, and both are
redrawn at midnight.

The thirteenth face is **Chrono**: a quartz chronograph in rose gold, with a crown and two pushers, a
dark 60-minute bezel, a cream sunray dial with a minute track of small boxes, striped baton indices,
rose hands with white inlays and a slim seconds hand that ticks. Three subdials with concentric rings
sit on the dial: a minute counter at 10, cut off on its right, a 24-hour subdial at 3 and a seconds
subdial at 6. The 24-hour hand shows the time of day (see [the GMT hand](#how-it-works)); the counter's
and the seconds subdial's hands rest at zero, as on a stopped chronograph. The date at 4:30 is turned
with its disc, as on the watch, and redrawn at midnight. Its printed text is editable: the upper text
(empty by default), `WR 100M`, `MINUTE` along the counter, `JAPAN` and `MOV'T`.

The fourteenth face is **Sunset**: an automatic diver with an angular steel case, a crown between guards and a
scalloped bezel whose black 60-minute insert is orange for the first 20 minutes. Its sunburst dial fades from orange
in the middle to black at the edge, round a dark minute track numbered every five minutes; framed lume dots, a
trapezoid at 12 and batons at 6 and 9 mark the hours, and the day and date sit in two white boxes at 3. A lume arrow
hour hand and a sword minute hand have broad steel tails, and the steel seconds hand, with a lume drop, an orange tip
and a counterweight, sweeps ([see below](#how-it-works)). Its printed text is editable: the upper text (empty by
default), `AUTOMATIC`, `WATER RESIST` and `20 BAR`. The day is in English, and both are redrawn at midnight.

The fifteenth face is **Circuit**: a racing chronograph, analog and digital, with a black faceted case, grey inserts
on its left flank and two pushers on the right, a black bezel numbered every five minutes in slanted numerals, and a
cream minute ring with black hour boxes. On its dark honeycomb dial, steel panels with red edges frame two displays:
the day and date in leaning dots at 3, and the seconds in LCD digits above 6. A gauge-like subdial sits at 9, and
framed lume hands and indices (a double one at 12) tell the time. Its printed text is editable: a badge above the
middle and the upper text with a smaller line below it (all three empty by default: the badge is drawn only when it
has a letter or two), `RESET`, `LIGHT`, `MODE`, `START`, `WR 10BAR`, `SAPPHIRE`, `SPL`, `LAP`, `DST`, `RCVD`, `JAPAN`
and `MOV'T`. The badge's letters are drawn upside down unless the "Upside-down badge letter" switch on its page is
turned off. The seconds run on their own ([see below](#circuit)), and the day and date are redrawn at midnight.

### Colours

The faces with hands (Diver, Octagon, 5 Sports, Roman, Solar, Duo, Moon, Reef, Chrono, Sunset and Circuit) have a colour for each part of the watch: case, dial,
markings and text, indices, hands, lume and seconds hand, the bezel and its markings (5 Sports: each
half of the insert), the 5 Sports GMT hand and text, Roman's case, dial, markings, hands and
seconds hand, Solar's small print, Duo's display, Moon's subdials, moon and night sky,
the first 20 minutes of Reef's and Sunset's bezels, Chrono's subdials and their rings, the tip of Sunset's seconds
hand, and Circuit's side inserts, dial panels, red accents, subdial hand and display digits. Choose
from a palette or enter a hex colour; *Default* restores one, *Reset* all of them.

Each of these faces also has four ready-made palettes (5 Sports six, Roman seven), its defaults among them; the website's customiser
offers the same ones (`Presets.java` and `docs/app.js`). *Reset defaults*, on every face, restores both
the colours and the printed text.

### Time zones

Each face shows the phone's time zone by default. Its screen lets you choose another, by city, for all
its widgets: the time, day and date, the moon, and the 24-hour hands follow that city's time. The list
has a city for every time zone in the time-zone database, with its current UTC offset, and a search
field. While a face's upper text (the line a real watch prints its brand on) is empty, the face prints
the chosen city there, in capitals; text you write there takes its place. World Time doesn't, as the
window above its map already shows the city.

The website's customiser offers the same choice on every face, starting from the visitor's own time zone;
its cities and their places on World Time's map are in `docs/zones.js`, which `tools/gen_world.py` writes
with `assets/zones.tsv`.

## How it works

Each analog widget stacks three layers (`res/layout/widget_diver.xml`, `widget_octagon.xml`):

1. An `ImageView` with the dial, in the chosen colours.
2. Image views for each line of dial text and the date. The launcher can't load fonts bundled with
   an app, so `FaceText` renders these into bitmaps with the right fonts, sized and placed for
   the widget's size.
3. The hands: one `AnalogClock` per hand part, with a transparent dial, then the seconds cap.

On Android 12+ the system animates `AnalogClock` widgets, seconds hand included, so no service
runs. `AnalogWidgetProvider` redraws the date from an inexact alarm just after midnight (the system
may run it up to about 10 minutes late) and when the time, time zone or app changes. A face set to
another city's time zone gives its `AnalogClock`s and `TextClock` that zone (`setTimeZone`), and the date,
midnight and the other hands follow it (`Zones`). The in-app
preview uses the same views as the widget (`DiverFace`, `OctagonFace`, `SportsFace`, `RomanFace`, `SolarFace`, `DuoFace`, `MoonFace`, `ReefFace`, `ChronoFace`, `SunsetFace`, `CircuitFace`).

**The GMT hand** turns once a day, which an `AnalogClock` can't do, so `SportsFace` draws it into a
bitmap at its angle, under the other hands. `SportsWidgetProvider` redraws just that image (a
partial update) every 4 minutes, which is 1 degree, from a non-wakeup alarm: exact if the app has the
*Alarms & reminders* permission, otherwise inexact with Android's shortest window (10 minutes). A
non-wakeup alarm never wakes a sleeping phone; it runs when the phone next wakes. Chrono's 24-hour
hand at 3 works the same way (`ChronoFace`, `ChronoWidgetProvider`).

**Sweeping seconds.** The launcher moves an `AnalogClock`'s seconds hand once a second, and apps can't
change that. On Android 16 and later, the seconds hands of 5 Sports, Reef and Sunset sweep instead, in 6 steps
a second, the beat of a typical automatic. `SweepHand` replaces the
ticking hand with draw instructions (`RemoteViews.DrawInstructions`): a tiny RemoteCompose document
that the launcher runs itself, turning a picture of the hand in the chosen colours by the real time.
Only these three have it, as the other analog faces are inspired by quartz watches, which tick.
No service or permission is needed. The launcher redraws it at most 20 times a second, and not
at all behind another app.

On Android 12 to 15 the hand ticks. If you turned on sweeping clocks there with the adb command that earlier
versions showed, this undoes it:

```sh
adb shell device_config delete widget AnalogClockFeature__analog_clock_seconds_hand_fps
```

**Colours.** The generators split each dial into layers, one colour section each, drawn in grey
relative to the section's default colour. `AnalogFace` multiplies each layer by the chosen colour
and flattens them into one bitmap, so shading survives any colour. Highlights brighter than a
section's colour are translucent white in an untinted layer. A section ending in `+` is its base
colour lifted a little (the Diver's chapter ring), one ending in `-` a deeper shade (the Octagon's
minute track). Each hand is split the same way, and its `AnalogClock`s tint the hands with
`setHourHandTintList` and friends in multiply mode, which the launcher applies itself. The colours
live in `FaceColors` (one preferences file per face); the generated `DiverArt` and `OctagonArt`
list the sections, layers and hand parts (and `SportsArt`, `RomanArt`).

### Solar

`res/layout/widget_solar.xml`, built by `SolarFace`, is an analog face (`AnalogWidgetProvider`) whose date
window is an LCD: `SolarFace` draws the day and date as dots into a bitmap. They change only at midnight,
so the face needs no exact alarm and never asks for the permission. The letters on the minute ring are
drawn into the dial's bitmap. The widget picker shows one static picture, `solar_preview.xml`.

### Circuit

`res/layout/widget_circuit.xml`, built by `CircuitFace`, is an analog face (`AnalogWidgetProvider`) with two
displays. The day and date are dots drawn into a bitmap at midnight, as on Solar. The seconds use World Time's
wheel ([below](#world-time)): a second `AnalogClock`, whose seconds hand carries all 60 numbers in segment digits
(`circuit_sec_wheel.xml`), turns in a small window that clips the rest. So the seconds need no alarm, no service and
no permission. The badge, upper text and the line below it are bitmaps too, and drawn only when they have text. The
badge's letters are thinned: each is filled on a layer of its own, then a stroke along its outline in `DST_OUT`
cuts 3% of the cap height from inside every edge (the website does the same with an SVG mask). They are mirrored top
to bottom round the badge's middle by default (`CircuitFace.badgeFlipSetting`); changing the switch redraws the widgets.

### World Time

`res/layout/widget_world.xml`, built by `WorldFace`. The watch itself is a painted picture,
`world_face.webp`, with the print and everything live laid over it. `LcdFace` has what this face shares with
Data Bank and Retro Black: placing the views, and drawing print and LCD segments, which cast a soft shadow on the
LCD's back plate as on a real one.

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
- Android cancels exact alarms without telling the app when the permission is turned off later, so
  each one comes with an inexact backup a few minutes after it, which the next tick pushes back
  (`Alarms.java`). It never fires while the ticks run; if they stop, the face switches to the
  `TextClock` within about a quarter of an hour. 5 Sports' GMT hand and Chrono's 24-hour hand use the same.
- **Backlight.** World Time, Data Bank, Retro and Retro Black have a *Backlight* setting on their page, for all
  the face's widgets: *Auto* (the default) lights the LCD as the watch's light does while the phone is in dark mode;
  *On* and *Off* keep it so. Lit, World Time glows amber and Data Bank green, both with dark segments; Retro glows
  light blue with navy segments; Retro Black's negative LCD turns blue-grey and its segments glow cyan. For Auto the face hands the launcher both looks as the day and night variants of RemoteViews (`setIcon`,
  `setColorInt` and `setColorStateList` with two values), and the launcher picks the one for its own mode whenever
  it applies them, so switching between light and dark needs no work from the app. `gen_world.py` paints the lit
  watch too (`world_face_lit.webp`), with the faint ghosts of the seconds, day and date segments; `WorldFace` draws
  the time (with its ghosts), day, date, city and map both ways, and tints the hands, the seconds wheel and the
  fallback `TextClock`. Data Bank and Retro Black do the same with their own lit pictures (`databank_face_lit.webp`,
  with ghosts like World Time's, and `retroblack_face_lit.webp`); Retro has a lit vector face (`retro_face_lit.xml`).
  Retro Black's lit seconds are a wheel of their own (`retroblack_lit_sec_wheel.xml`), swapped in with
  `AnalogClock.setSecondHand`, because a tint can't recolour its two-colour segments. On the website, the four faces
  have the same setting in their customisers, with Auto following the device's dark mode as it changes (each face's
  `lit` look in `watches-data.js`).

### Data Bank

`res/layout/widget_databank.xml`, built by `DataBankFace`, works the same way: seconds on a wheel
(`databank_sec_wheel.xml`), and the day, time and date as bitmaps redrawn each minute. The minute
alarm and its fallback are shared with World Time in `LcdWidgetProvider`.

### Retro

`res/layout/widget_retro.xml`, built by `RetroFace`, works the same way again: seconds on a wheel
(`retro_sec_wheel.xml`), and the day, date and time as bitmaps redrawn each minute. `PM` is a bitmap
of its own, so it still shows without the exact-alarm permission; the fallback then redraws at noon as
well as after midnight. The fallback `TextClock` is sized from the phone's condensed font so that
`00:00` fits between the left of the LCD and the seconds.

### Retro Black

`res/layout/widget_retroblack.xml`, built by `RetroBlackFace`, works like Data Bank (`retroblack_sec_wheel.xml`), with
`PM` and the noon redraw as on Retro. Each lit segment is drawn three times: a dark rim, a greyish middle and a pale
line around it, as the negative display looks on the photo. The pusher labels are turned by a quarter.

`LcdWidgetProvider` lays each digital widget out for the size the launcher reports for the current
orientation (the widest in landscape, the tallest in portrait), and redraws the whole face rather than
just the minute when that size has changed.

## Artwork

Every watch is drawn from dead centre, level and the same on both sides, even where its reference
photo was taken from slightly off centre. The watches are shown without
bracelet or strap.

The faces are drawn in code: for Diver, `tools/gen_diver.py` writes the vector drawables
`res/drawable/diver_*.xml`. Edit the script and rerun it rather than editing the XML. It needs
fontTools (`pip install fonttools`), because it converts the bezel numerals from
`tools/fonts/Rajdhani-Bold.ttf` into paths:

```sh
python3 tools/gen_diver.py
```

`tools/gen_octagon.py` does the same for Octagon (`res/drawable/octagon_*.xml`, the hand layout
`layout/octagon_hands.xml` and `OctagonArt.java`); `--svg FILE` writes a preview at 10:08:36.
`tools/gen_sports.py` does the same for 5 Sports (`res/drawable/sports_*.xml`, `layout/sports_hands.xml`,
`SportsArt.java`, and the widget picker's preview overlays); `--svg FILE` writes a preview. Its bezel
and inner-ring digits are drawn as strokes (`StrokeDigits`) to match the photo's lettering.
`tools/gen_roman.py` does the same for Roman (`res/drawable/roman_*.xml`, `layout/roman_hands.xml`,
`RomanArt.java` and the picker preview); `--svg FILE` writes a preview. Its Roman numerals are the
project's own polygon glyphs, sheared so each one leans along its radius as on the photo.
`tools/gen_solar.py` does the same for Solar (`res/drawable/solar_*.xml`, `layout/solar_hands.xml`,
`SolarArt.java`, and `SolarGeometry.java` with the LCD's 5x7 characters), and also writes the face's line in
the website's `docs/watches-data.js`; `--svg FILE` writes a preview at 10:08:36.
`tools/gen_duo.py` does the same for Duo (`res/drawable/duo_*.xml`, `layout/duo_hands.xml`, `DuoArt.java`
and the still picture for the widget picker); `--svg FILE` writes a preview and `--web docs/watches-data.js`
updates the website's copy of the face. It is measured in the pixels of a 1932 px reference photo, with
the hands' pivot as the centre.
`tools/gen_moon.py` does the same for Moon (`res/drawable/moon_*.xml`, `layout/moon_hands.xml`, `MoonArt.java`,
and `MoonGeometry.java` with the subdials, the moon window and the lunar month), and also writes the
face's line in `docs/watches-data.js`; `--svg FILE` writes a preview. The moon disc is a separate set of
layers (`moon_disc_l*.xml`), which `MoonFace` turns and draws through the window.
The Diver, 5 Sports and Roman generators write their face's line in `docs/watches-data.js` too. Diver's and 5 Sports' drawables
cover more than the case (`HALF`), so that the crown fits while the dial stays in the middle; `VIEWPORT` in
`DiverFace` and `SportsFace` must match.
`tools/gen_reef.py` does the same for Reef (`res/drawable/reef_*.xml`, `layout/reef_hands.xml`, `ReefArt.java`
and the still picture for the widget picker), and also writes the face's line in `docs/watches-data.js`,
with the places of its text; `--svg FILE` writes a preview.
`tools/gen_chrono.py` does the same for Chrono (`res/drawable/chrono_*.xml`, `layout/chrono_hands.xml`,
`ChronoArt.java`, the 24-hour hand `chrono_sub24.xml`, the still picture for the widget picker, and
`ChronoGeometry.java` with the places of its text, the date and the 24-hour hand), and also writes the
face's line in `docs/watches-data.js`; `--svg FILE` writes a preview at 10:08:36. It is measured in the
pixels of a reference photo, with the hands' pivot as the centre and the dial turned level.
`tools/gen_sunset.py` does the same for Sunset (`res/drawable/sunset_*.xml`, `layout/sunset_hands.xml`,
`SunsetArt.java`, the still picture for the widget picker, and `SunsetGeometry.java` with the places of its text, day
and date), and also writes the face's line in `docs/watches-data.js`; `--svg FILE` writes a preview at 10:08:36. It is
measured in the pixels of a reference photo, with the hands' pivot as the centre; the dial's fade to black is a stack
of dark rings, each a little more opaque than the last.
`tools/gen_circuit.py` does the same for Circuit (`res/drawable/circuit_*.xml`, `layout/circuit_hands.xml`,
`CircuitArt.java`, the seconds digits and their wheel, the still picture for the widget picker, and
`CircuitGeometry.java` with the places of its text, badge, dots and seconds window), and also writes the face's line
in `docs/watches-data.js`; `--svg FILE` writes a preview at 10:08:36, and `--text` fills the badge and the upper
text with sample words (the badge's letter upside down, or upright with `--upright`). It is measured in the pixels
of a reference photo, with the hands' pivot as the centre.
The analog generators share `tools/dialkit.py` (colour layers, hand parts, glyph outlines as paths,
Java metadata).

`tools/gen_lcd_font.py` builds the LCD fonts from segment shapes matched to the reference photos:
for World Time, the italic `res/font/dial_lcd_bold.ttf` (digits) and `dial_lcd.ttf` (the day's
letters), and for Data Bank, the upright `dial_lcd_upright_bold.ttf` (time, seconds and `P`) and
`dial_lcd_upright.ttf` (date), all traced segment by segment from enlarged photos; and for Retro, the upright `dial_lcd_classic.ttf` (time and seconds) and
`dial_lcd_classic_small.ttf` (day and date, squeezed less, so their verticals are a little thinner), with
plain mitred corners, tapered segment ends, and an M and W drawn as a split n and a split U. Name fonts
to build only those: `python3 tools/gen_lcd_font.py classic classic_small`. Retro Black has
`dial_lcd_negative.ttf` (time and seconds) and `dial_lcd_negative_small.ttf` (day and date), also traced segment by
segment, and inset by the width of the line drawn around each one.

World Time, Data Bank and Retro Black are painted rather than built from vector drawables, which can't blur, so they can't show soft
shadows, blasted steel or the depth of an LCD. `tools/paint.py` is a small painter (gradients, blur, shadows, metal
grain) that works in the pixels of the reference photo; `tools/world_art.py`, `tools/databank_art.py` and
`tools/retroblack_art.py` paint the watches with it, each the same on both sides. They are redrawn from measurements and contain no
pixels of the photos. This needs numpy,
scipy, Pillow and cairocffi as well as fontTools.

`tools/gen_world.py` writes World Time: the watch (`res/drawable-nodpi/world_face.webp`, lit `world_face_lit.webp`, the picker's
`world_preview.webp` and the website's copies of both), and the small dial's hands, the seconds wheel and the map as vector
drawables (`res/drawable/world_*.xml`). It also writes
`assets/zones.tsv` (each zone's coordinates, marking the cities the time zone chooser offers) from the tzdata in
`/usr/share/zoneinfo`, the shared positions in
`WorldGeometry.java`, and the map from `tools/ne_110m_land.geojson` (Natural Earth 1:110m land,
public domain), bent to the watch's own stylised one. Pass `--png FILE` to also write a preview of the face. It and
`gen_databank.py` and `gen_retroblack.py` also write the face's line in `docs/watches-data.js`.

```sh
python3 tools/gen_world.py
```

`tools/gen_databank.py` does the same for Data Bank (`databank_face.webp`, lit `databank_face_lit.webp`, `res/drawable/databank_sec_*.xml`,
`DataBankGeometry.java`, which also carries the 5x5 dot-matrix letters for the day, and
`res/font/dial_print.ttf`). It accepts `--png FILE`. The website keeps its own copies of the fonts in
`docs/assets/fonts/`: copy any that change.

`tools/gen_retroblack.py` does the same for Retro Black (`retroblack_face.webp`, lit `retroblack_face_lit.webp`,
`res/drawable/retroblack_sec_*.xml` and `retroblack_lit_sec_*.xml`, and
`RetroBlackGeometry.java`), measured in the pixels of a 605 px wide reference photo. The outlines are halves mirrored
about the middle, so the watch is seen square-on although the photo isn't. It accepts `--png FILE`.

`tools/gen_retro.py` does the same for Retro (`res/drawable/retro_*.xml`, with the lit `retro_face_lit.xml`, and `RetroGeometry.java`), and also
writes the face's line in `docs/watches-data.js` (the static face as SVG, with the places of its print and LCD),
measured in the pixels of a 679 px reference photo. The case, bevel, dial and border lines are
concentric outlines whose corners are fitted to the photo, from a straight chamfer to a rounded
one. The squeeze of each line of print is worked out so the default text is as wide as on the photo.
It reuses `gen_world.py`'s drawing helpers and accepts `--svg FILE`.

The app's launcher icon (`res/drawable/ic_launcher_foreground.xml`) is Diver at 10:10, built from
Diver's drawables. `tools/gen_favicon.py` writes the website's matching icon, `docs/assets/favicon.svg`,
from the same drawables; `favicon.png` and `apple-touch-icon.png` are 180 px pictures of it.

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
| World Time: time, seconds, date | Dial LCD Bold (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_bold.ttf` |
| World Time: day | Dial LCD (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd.ttf` |
| World Time: case and side lettering, upper text, seconds ring, `PM`, city and offset | Michroma, thickened | as above |
| World Time: `5ALARMS`, `WR100M`, `10YEAR BATTERY` | Archivo, width 125, weight 700 | as above |
| 5 Sports: `Automatic` | Pinyon Script | `res/font/pinyon_script.ttf` |
| 5 Sports: `GMT` | Tinos Regular | `res/font/tinos_regular.ttf` |
| 5 Sports: upper text | Tinos Bold | as above |
| 5 Sports: date | Archivo, width 100, weight 600 | as above |
| Data Bank: time, seconds, `P` | Dial LCD Upright Bold (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_upright_bold.ttf` |
| Data Bank: year and date | Dial LCD Upright (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_upright.ttf` |
| Data Bank: raised lettering, `MULTI LINGUAL` | Archivo, width 125, weight 700 | as above |
| Data Bank: `DATA BANK` | the same, with an A without its crossbar (made by `tools/gen_databank.py`) | `res/font/dial_print.ttf` |
| Data Bank: upper text, `10 YEAR BATTERY`, `DST` | Archivo, width 125, weight 600 | as above |
| Data Bank: `WATER RESIST`, pusher names on the glass | Archivo, width 100, weight 600 | as above |
| Data Bank: alarm numbers, `SNZ`, `SIG` | Michroma | Painted into `databank_face.webp` |
| Roman: upper text | Archivo, width 125, weight 700 | as above |
| Roman: `WR 50M` | Tinos Bold | as above |
| Roman: `JAPAN`, `MOV'T` | Archivo, width 100, weight 600 | as above |
| Roman: numerals | this project's own outlines (`tools/gen_roman.py`) | Baked into `roman_dial_*.xml` |
| Retro: time, seconds | Dial LCD Classic (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_classic.ttf` |
| Retro: day, date | Dial LCD Classic Small (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_classic_small.ttf` |
| Retro: upper text, `ALARM CHRONO`, blue band, `ILLUMINATOR`, `WATER RESIST` | Archivo, width 125, weight 700 | as above |
| Retro: `LIGHT`, `MODE`, `START/STOP`, `PM` | Archivo, width 100, weight 600 | as above |
| Retro Black: time, seconds | Dial LCD Negative (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_negative.ttf` |
| Retro Black: day, date | Dial LCD Negative Small (made by `tools/gen_lcd_font.py`) | `res/font/dial_lcd_negative_small.ttf` |
| Retro Black: upper text, `WR`, grey band, `ILLUMINATOR`, `WATER RESIST` | Archivo, width 125, weight 700 | as above |
| Retro Black: `LIGHT`, `MODE`, `START/STOP`, `PM` | Archivo, width 100, weight 600 | as above |
| Solar: upper text, `RADIO SYNC` | Archivo, width 125, weight 700 | as above |
| Solar: `SOLAR POWERED` | Archivo, width 125, weight 600 | as above |
| Solar: `WT`, `RCVD`, minute ring letters | Archivo, width 100, weight 600 | as above |
| Solar: line below the upper text | Tinos Bold | as above |
| Solar: LCD | this project's own dots (`tools/gen_solar.py`) | `SolarGeometry.java` |
| Duo: month, day, weekday | Dial LCD Classic Small (made by `tools/gen_lcd_font.py`) | as above |
| Duo: upper text | Archivo, width 125, weight 700 | as above |
| Duo: `QUARTZ`, `WATER RESIST` | Archivo, width 100, weight 600 | as above |
| Moon: upper text | Archivo, width 125, weight 700 | as above |
| Moon: `WATER RESIST`, `50M`, weekday letters | Archivo, width 100, weight 600 | as above |
| Moon: `JAPAN`, `MOV'T` | Archivo, width 125, weight 600 | as above |
| Moon: 12 and date numerals | this project's own outlines (`tools/gen_moon.py`) | drawn in the dial |
| Reef: upper text | Archivo, width 125, weight 600 | as above |
| Reef: `AUTOMATIC` | Tinos Bold | as above |
| Reef: `WATER RESIST`, day | Archivo, width 100, weight 600 | as above |
| Reef: `20 BAR` | Archivo, width 125, weight 700 | as above |
| Reef: date | Michroma | as above |
| Reef: bezel numerals | this project's own outlines (`tools/gen_reef.py`) | drawn in the dial |
| Sunset: upper text | Archivo, width 125, weight 600 | as above |
| Sunset: `AUTOMATIC` | Tinos Bold | as above |
| Sunset: `WATER RESIST`, day, date, minute-track numbers | Archivo, width 100, weight 600 | as above |
| Sunset: `20 BAR` | Archivo, width 125, weight 700 | as above |
| Sunset: bezel numerals | this project's own outlines (`tools/gen_sunset.py`) | drawn in the dial |
| Chrono: upper text | Archivo, width 125, weight 700 | as above |
| Chrono: `WR 100M`, `MINUTE`, `JAPAN`, `MOV'T` | Archivo, width 125, weight 600 | as above |
| Chrono: date | Michroma | as above |
| Chrono: bezel and subdial numerals | this project's own outlines (`tools/gen_chrono.py`) | drawn in the dial |
| Circuit: badge letter | Krona One, thinned, upside down by default | `res/font/krona_one.ttf` |
| Circuit: upper text (slanted), line below it, `RESET`, `LIGHT`, `MODE`, `START`, `JAPAN`, `MOV'T` | Archivo, width 125, weight 700 | `res/font/archivo_expanded_bold.ttf` |
| Circuit: `WR 10BAR`, `SAPPHIRE`, `SPL`, `LAP`, `DST`, `RCVD` | Archivo, width 125, weight 600 | as above |
| Circuit: bezel numerals | Archivo, width 125, weight 700, slanted | drawn in the dial |
| Circuit: subdial numerals | Archivo, width 100, weight 600 | drawn in the dial |
| Circuit: day and date, seconds | this project's own dots and segments (`tools/gen_circuit.py`) | `CircuitGeometry.java`, `circuit_sec_*.xml` |

The Archivo, Tinos and Michroma files are static instances of the variable fonts, cut down to Latin
characters; Pinyon Script is cut down the same way. Krona One is the unchanged upstream file. The Dial LCD fonts are
this project's own.

## Build

Requirements: JDK 17, Android SDK with platform 36.

```sh
echo "sdk.dir=/path/to/Android/sdk" > local.properties
./gradlew :app:assembleDebug
```

`tools/regress.py` runs the regression checks: the build and lint, the generators, the website, and
the app and its widgets on connected devices (`python3 tools/regress.py --help`).
