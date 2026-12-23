(() => {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const DATA = window.WRISTLESS_SVG_DATA || { analog: {}, digital: {} };

  const FACE_ORDER = ['diver', 'world', 'octagon', 'sports', 'databank', 'retro', 'retroblack', 'roman', 'solar', 'duo', 'moon', 'reef', 'chrono', 'sunset', 'circuit'];

  // The faces with an automatic's sweep, as in the app
  const SWEEP_FACES = ['sports', 'reef', 'sunset'];

  // Exact text placements & defaults matching DiverFace, OctagonFace, SportsFace, RomanFace, WorldFace, DataBankFace
  const ANALOG_META = {
    diver: {
      name: 'Diver',
      date: { cx: 290, cy: 200, size: 12.2, font: 'MichromaDial', color: '#1a1a1a' },
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '', x: 200, y: 138, size: 13.5, font: 'ArchivoExpandedBold', anchor: 'middle', maxW: 130 },
        { key: 'lower', label: 'Bottom', defaultVal: 'WR 200M', x: 200, y: 263, size: 11.5, font: 'TinosBold', anchor: 'middle', maxW: 120 },
        { key: 'left6', label: 'Beside 6, left', defaultVal: 'JAPAN', x: 187.8, y: 325.5, size: 5.5, font: 'ArchivoExpandedSemibold', anchor: 'end', maxW: 26 },
        { key: 'right6', label: 'Beside 6, right', defaultVal: "MOV'T", x: 212.2, y: 325.5, size: 5.5, font: 'ArchivoExpandedSemibold', anchor: 'start', maxW: 26 },
      ],
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Baukasten Blue', colors: { bezel: '#0581fe', dial: '#08172e', accent: '#efc11b', lume: '#effcfc' } },
        { name: 'Vermilion', colors: { bezel: '#141517', dial: '#161618', accent: '#f54d25', bezel_print: '#f54d25' } },
        { name: 'Gilt Vintage', colors: { bezel: '#1e1b18', bezel_print: '#e6c373', dial: '#141312', dial_print: '#e6c373', indices: '#d9b563', hands: '#e2bd6b', lume: '#ece4cb', accent: '#d9283a' } },
      ],
    },
    octagon: {
      name: 'Octagon',
      date: { cx: 294.5, cy: 200, size: 12.5, font: 'ArchivoSemibold', color: '#1c1c1e' },
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '', x: 200, y: 140, size: 11.8, font: 'ArchivoExpandedBold', anchor: 'middle', maxW: 90 },
        { key: 'upper', label: 'Above 6, upper', defaultVal: 'WATER RESIST', x: 200, y: 254.2, size: 9, font: 'ArchivoSemibold', anchor: 'middle', maxW: 84 },
        { key: 'lower', label: 'Above 6, lower', defaultVal: '50M', x: 200, y: 266.4, size: 9.8, font: 'ArchivoSemibold', anchor: 'middle', maxW: 60 },
        { key: 'left6', label: 'Beside 6, left', defaultVal: 'JAPAN', x: 182, y: 310.6, size: 4.5, font: 'ArchivoSemibold', anchor: 'end', maxW: 24 },
        { key: 'right6', label: 'Beside 6, right', defaultVal: "MOV'T", x: 220.8, y: 310.6, size: 4.5, font: 'ArchivoSemibold', anchor: 'start', maxW: 24 },
      ],
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Baukasten Yellow', colors: { dial: '#efc11b', dial_print: '#000000', indices: '#222222', hands: '#181818', seconds: '#f54d25' } },
        { name: 'Ice Slate', colors: { case: '#effcfc', dial: '#1c2430', seconds: '#0581fe' } },
        { name: 'Midnight Rose', colors: { case: '#d7a58d', dial: '#181a22', indices: '#e3b39a', hands: '#e3b39a', seconds: '#e3b39a' } },
      ],
    },
    sports: {
      name: '5 Sports',
      hasGmt: true,
      date: { cx: 292, cy: 200, size: 14.5, font: 'ArchivoSemibold', color: '#1a1a1c' },
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '', x: 200, y: 153, size: 11.2, font: 'TinosBold', anchor: 'middle', maxW: 90 },
        { key: 'upper', label: 'Above 6, script', defaultVal: 'Automatic', x: 200, y: 238, size: 16.5, font: 'PinyonDial', anchor: 'middle', maxW: 80 },
        { key: 'lower', label: 'Above 6, lower', defaultVal: 'GMT', x: 200, y: 251.3, size: 10, font: 'TinosRegular', anchor: 'middle', maxW: 60, section: 'gmt' },
      ],
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Pepsi', colors: { bezel: '#14387d', bezel_lower: '#b8252a', dial: '#101c33', gmt: '#f54d25', seconds: '#f54d25' } },
        { name: 'Baukasten Pop', colors: { bezel: '#0581fe', bezel_lower: '#f54d25', dial: '#121316', gmt: '#efc11b' } },
        { name: 'Batman', colors: { bezel: '#141517', bezel_lower: '#0581fe', dial: '#111317', gmt: '#0581fe' } },
        { name: 'Cola', colors: { bezel: '#141517', bezel_lower: '#a8232b', dial: '#121214', gmt: '#d93a36' } },
        { name: 'Midnight', colors: { bezel: '#0d1220', bezel_lower: '#22365f', dial: '#0e1526', gmt: '#9fb4d8' } },
      ],
    },
    roman: {
      name: 'Roman',
      date: null,
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '', x: 200, y: 146.25, size: 12.6, font: 'ArchivoExpandedBold', anchor: 'middle', maxW: 90 },
        { key: 'upper', label: 'Above 6', defaultVal: 'WR 50M', x: 200, y: 245.9, size: 10.2, font: 'TinosBold', anchor: 'middle', maxW: 72 },
        { key: 'left6', label: 'At 6, left box', defaultVal: 'JAPAN', x: 187.85, y: 311.7, size: 4.5, font: 'ArchivoSemibold', anchor: 'middle', maxW: 23 },
        { key: 'right6', label: 'At 6, right box', defaultVal: "MOV'T", x: 212.15, y: 311.7, size: 4.5, font: 'ArchivoSemibold', anchor: 'middle', maxW: 23 },
      ],
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Silver', colors: { case: '#cfd0d2', dial: '#dededf', dial_print: '#16171a', hands: '#2a2b2e', seconds: '#3c3d41' } },
        { name: 'Rose Gold', colors: { case: '#efb398', hands: '#d08a6c', seconds: '#d08a6c' } },
        { name: 'Steel & Gold', colors: { case: '#cfd0d2' } },
        { name: 'Steel & Ice', colors: { case: '#cdd0d3', dial: '#effcfc', dial_print: '#101418', hands: '#0581fe', seconds: '#f54d25' } },
        { name: 'Noir Gold', colors: { case: '#efc11b', dial: '#151517', dial_print: '#f4e0ac', hands: '#efc11b', seconds: '#f54d25' } },
        { name: 'Salmon Dial', colors: { case: '#c8c8c9', dial: '#e8a88e', dial_print: '#1c1816', hands: '#2a2c32', seconds: '#0581fe' } },
      ],
    },
    solar: {
      name: 'Solar',
      date: null,
      // The positions come from tools/gen_solar.py, with the artwork
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'sub', label: 'Below the upper text', defaultVal: '' },
        { key: 'upper', label: 'Above display, upper', defaultVal: 'RADIO SYNC' },
        { key: 'lower', label: 'Above display, lower', defaultVal: 'SOLAR POWERED' },
        { key: 'wt', label: 'Display label, left', defaultVal: 'WT' },
        { key: 'rcvd', label: 'Display label, right', defaultVal: 'RCVD' },
        { key: 'ring', label: 'Letters on the minute ring', defaultVal: 'RIMW' },
      ].map((t) => ({ ...t, anchor: 'middle', ...DATA.analog.solar?.texts.find((p) => p.key === t.key) })),
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Deep Navy', colors: { ring: '#0e1526', dial: '#2a4c8f', small_print: '#9cc3e6' } },
        { name: 'Oxblood', colors: { ring: '#1c1013', dial: '#96293a', small_print: '#e3bbae' } },
        { name: 'Black & Gold', colors: { case: '#d9b768', dial: '#34322e', dial_print: '#ead6a0', small_print: '#c4a75e', indices: '#e2bd6b', hands: '#e2bd6b', seconds: '#d9b563' } },
      ],
    },
    duo: {
      name: 'Duo',
      date: null,
      // Right edges, baseline and sizes as in DuoFace.java; x includes the font's blank side
      lcd: {
        font: 'DialLCDClassicSmall', squeeze: 0.85, y: 322.04,
        fields: [
          { role: 'lcd-month', x: 175.29, size: 23.04 },
          { role: 'lcd-day', x: 220.65, size: 23.04 },
          { role: 'lcd-weekday', x: 259.04, size: 20.52 },
        ],
      },
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '', x: 200, y: 144.2, size: 13.2, font: 'ArchivoExpandedBold', anchor: 'middle', maxW: 100 },
        { key: 'movement', label: 'Below the upper text', defaultVal: 'QUARTZ', x: 200, y: 155.7, size: 9.3, font: 'ArchivoSemibold', anchor: 'middle', maxW: 100 },
        { key: 'wr', label: 'Above 6', defaultVal: 'WATER RESIST', x: 200, y: 249, size: 8.6, font: 'ArchivoSemibold', anchor: 'middle', maxW: 120 },
      ],
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Steel & Navy', colors: { case: '#d3d5d9', dial: '#1f3f86', indices: '#dce0e6', dial_print: '#dce0e6', hands: '#e4e7eb', lcd: '#b9c0b0' } },
        { name: 'All Gold', colors: { case: '#e0b65a', dial: '#e3c27a', indices: '#3a2a10', dial_print: '#3a2a10', hands: '#4a3614', lcd: '#c9bc94' } },
        { name: 'Night Display', colors: { case: '#55575c', dial: '#24262b', indices: '#f54d25', dial_print: '#c9cdd3', hands: '#e4e7eb', lcd: '#1b1d1a', lcd_ink: '#f2a23a' } },
      ],
    },
    moon: {
      name: 'Moon',
      date: null,
      // The positions come from tools/gen_moon.py, with the artwork
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'upper', label: 'Above 6, upper', defaultVal: 'WATER RESIST' },
        { key: 'lower', label: 'Above 6, lower', defaultVal: '50M' },
        { key: 'left6', label: 'Beside 6, left', defaultVal: 'JAPAN' },
        { key: 'right6', label: 'Beside 6, right', defaultVal: "MOV'T" },
      ].map((t) => ({ ...t, ...DATA.analog.moon?.texts.find((p) => p.key === t.key) })),
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Midnight', colors: { dial: '#1b2547', subdial: '#141c38', indices: '#e4e7eb', dial_print: '#dce0e6', hands: '#e4e7eb', seconds: '#e4e7eb', moon: '#e9d9a8', sky: '#0b1230' } },
        { name: 'Rose Gold', colors: { case: '#e9bba4', dial: '#f6ece2', subdial: '#f6ece2', indices: '#a9624a', dial_print: '#4a352c', hands: '#a9624a', seconds: '#a9624a', moon: '#e3b07a', sky: '#3a2a44' } },
        { name: 'Black & Gold', colors: { case: '#ddba68', dial: '#23221f', subdial: '#2b2a26', indices: '#e2bd6b', dial_print: '#ead6a0', hands: '#e2bd6b', seconds: '#e2bd6b', moon: '#e2bd6b', sky: '#22346b' } },
      ],
    },
    reef: {
      name: 'Reef',
      date: null,
      // The positions come from tools/gen_reef.py, with the artwork
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'auto', label: 'Above 6, upper', defaultVal: 'AUTOMATIC' },
        { key: 'wr', label: 'Above 6, middle', defaultVal: 'WATER RESIST' },
        { key: 'depth', label: 'Above 6, lower', defaultVal: '20 BAR' },
      ].map((t) => ({ ...t, ...DATA.analog.reef?.texts.find((p) => p.key === t.key) })),
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Lagoon', colors: { bezel: '#0c1830', bezel_quarter: '#2f8fd0', dial: '#3a6496', seconds: '#f2a21e' } },
        { name: 'Ember', colors: { bezel: '#141416', bezel_quarter: '#f2811d', dial: '#565a60', seconds: '#f2811d' } },
        { name: 'Kelp', colors: { bezel: '#0e2219', bezel_quarter: '#d9b45b', bezel_print: '#f0e6cc', dial: '#3e7355', dial_print: '#f3ecd8', lume: '#f1ead2', seconds: '#e3b549' } },
      ],
    },
    chrono: {
      name: 'Chrono',
      date: null,
      // The positions come from tools/gen_chrono.py, with the artwork; 'minute' runs along the left subdial
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'wr', label: 'Lower left', defaultVal: 'WR 100M' },
        { key: 'minute', label: 'On the left subdial', defaultVal: 'MINUTE' },
        { key: 'left6', label: 'Beside 6, left', defaultVal: 'JAPAN' },
        { key: 'right6', label: 'Beside 6, right', defaultVal: "MOV'T" },
      ].map((t) => ({ ...t, ...DATA.analog.chrono?.texts.find((p) => p.key === t.key) })),
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Steel & Black', colors: { case: '#d9dcdf', bezel: '#1c1c1e', bezel_print: '#e9ecef', dial: '#2b2d31', dial_print: '#e6e8ea', subdial: '#35383d', rings: '#c9cdd2', indices: '#dce0e4', hands: '#dce0e4', seconds: '#e4e7eb' } },
        { name: 'Steel & Navy', colors: { case: '#d3d6d9', bezel: '#14213d', bezel_print: '#e4e8ee', dial: '#233b6e', dial_print: '#e8ecf2', subdial: '#2c467d', rings: '#c5cad1', indices: '#e2e5e9', hands: '#e2e5e9', seconds: '#e2e5e9' } },
        { name: 'Black & Gold', colors: { case: '#3a3936', bezel: '#161616', bezel_print: '#e2bd6b', dial: '#22211f', dial_print: '#e2c27a', subdial: '#2a2926', rings: '#d9b468', indices: '#e2bd6b', lume: '#f0e7cf', hands: '#e2bd6b', seconds: '#e2bd6b' } },
      ],
    },
    sunset: {
      name: 'Sunset',
      date: null,
      // The positions come from tools/gen_sunset.py, with the artwork
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'auto', label: 'Above 6, upper', defaultVal: 'AUTOMATIC' },
        { key: 'wr', label: 'Above 6, middle', defaultVal: 'WATER RESIST' },
        { key: 'depth', label: 'Above 6, lower', defaultVal: '20 BAR' },
      ].map((t) => ({ ...t, ...DATA.analog.sunset?.texts.find((p) => p.key === t.key) })),
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Deep Navy', colors: { bezel: '#0e1a33', bezel_quarter: '#7fb2e5', dial: '#4c86c8', seconds: '#8cc0f0' } },
        { name: 'Oxblood', colors: { bezel: '#1a1314', bezel_quarter: '#c2483e', dial: '#c2413a', seconds: '#e0574a' } },
        { name: 'Kelp', colors: { bezel: '#0e2219', bezel_quarter: '#d9b45b', bezel_print: '#f0e6cc', dial: '#4e9468', dial_print: '#f3ecd8', lume: '#f1ead2', seconds: '#e3b549' } },
      ],
    },
    circuit: {
      name: 'Circuit',
      date: null,
      // Switches, as on the face's page in the app (CircuitFace.badgeFlipSetting)
      toggles: [{ key: 'badgeFlip', label: 'Upside-down badge letter', defaultVal: true }],
      // The positions come from tools/gen_circuit.py, with the artwork; the badge is drawn only when it has text
      texts: [
        { key: 'badge', label: 'Badge', defaultVal: '' },
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'sub', label: 'Below the upper text', defaultVal: '' },
        { key: 'reset', label: 'Upper left', defaultVal: 'RESET' },
        { key: 'light', label: 'Upper right', defaultVal: 'LIGHT' },
        { key: 'mode', label: 'Lower left', defaultVal: 'MODE' },
        { key: 'start', label: 'Lower right', defaultVal: 'START' },
        { key: 'wr', label: 'Middle, upper left', defaultVal: 'WR 10BAR' },
        { key: 'sapphire', label: 'Middle, lower left', defaultVal: 'SAPPHIRE' },
        { key: 'spl', label: 'Middle, top right', defaultVal: 'SPL' },
        { key: 'lap', label: 'Middle, upper right', defaultVal: 'LAP' },
        { key: 'dst', label: 'Middle, lower right', defaultVal: 'DST' },
        { key: 'rcvd', label: 'Below the day and date', defaultVal: 'RCVD' },
        { key: 'left6', label: 'Beside 6, left', defaultVal: 'JAPAN' },
        { key: 'right6', label: 'Beside 6, right', defaultVal: "MOV'T" },
      ].map((t) => ({ ...t, ...DATA.analog.circuit?.texts.find((p) => p.key === t.key) })),
      presets: [
        { name: 'Default', colors: {} },
        { name: 'Blue Line', colors: { accent: '#2f80e4', subdial_hand: '#4fa3ff', lcd_ink: '#bfd9f2' } },
        { name: 'Black & Gold', colors: { bezel_print: '#e6cb86', ring: '#ede0bf', accent: '#d2a13a', dial_print: '#ebd9a8', indices: '#e2c37a', hands: '#e2c37a', subdial_hand: '#e2b84e', lcd_ink: '#e8d3a0' } },
        { name: 'Lime', colors: { inserts: '#6e7378', accent: '#a6d93a', subdial_hand: '#b8e84a', lcd_ink: '#cfefa0', ring: '#f2f4ee' } },
      ],
    },
  };

  // The digital faces' texts; where and how they're drawn is in watches-data.js.
  const DIGITAL_META = {
    world: {
      name: 'World Time',
      texts: [
        { key: 'top', label: 'Top of case', defaultVal: 'WORLD TIME' },
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'alarms', label: 'Above the dial', defaultVal: '5ALARMS' },
        { key: 'wr', label: 'Below the dial', defaultVal: 'WR100M' },
        { key: 'battery', label: 'Below the display', defaultVal: '10YEAR BATTERY' },
        { key: 'bottom', label: 'Bottom of case', defaultVal: 'ILLUMINATOR' },
      ],
    },
    databank: {
      name: 'Data Bank',
      texts: [
        { key: 'top', label: 'Top of case', defaultVal: 'ILLUMINATOR' },
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'wr', label: 'Above display, right', defaultVal: 'WATER RESIST' },
        { key: 'left', label: 'Above display, left', defaultVal: 'MULTI LINGUAL' },
        { key: 'right', label: 'Above display, large', defaultVal: 'DATA BANK' },
        { key: 'battery', label: 'Below the display', defaultVal: '10 YEAR BATTERY' },
      ],
    },
    retro: {
      name: 'Retro',
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'alarm', label: 'Beside the upper text', defaultVal: 'ALARM CHRONO' },
        { key: 'band', label: 'Blue band', defaultVal: 'ELECTRO LUMINESCENCE' },
        { key: 'illum', label: 'Below the display, red', defaultVal: 'ILLUMINATOR' },
        { key: 'wr', label: 'Bottom of the dial', defaultVal: 'WATER RESIST' },
        { key: 'light', label: 'Left side, upper', defaultVal: 'LIGHT' },
        { key: 'mode', label: 'Left side, lower', defaultVal: 'MODE' },
        { key: 'start', label: 'Right side', defaultVal: 'START/STOP' },
      ],
    },
    retroblack: {
      name: 'Retro Black',
      texts: [
        { key: 'brand', label: 'Upper text', defaultVal: '' },
        { key: 'badge', label: 'In the frame', defaultVal: 'WR' },
        { key: 'band', label: 'Grey band', defaultVal: 'ALARM CHRONOGRAPH' },
        { key: 'illum', label: 'Below the display', defaultVal: 'ILLUMINATOR' },
        { key: 'wr', label: 'Bottom of the dial', defaultVal: 'WATER RESIST' },
        { key: 'light', label: 'Left side, upper', defaultVal: 'LIGHT' },
        { key: 'mode', label: 'Left side, lower', defaultVal: 'MODE' },
        { key: 'start', label: 'Right side', defaultVal: 'START/STOP' },
      ],
    },
  };

  // =========================================================================
  // Time zones: each face shows the visitor's own zone ('') or a city's, as the app does (Zones.java)
  // =========================================================================

  // Zone id -> [latitude, longitude, 1 for a listed city or 0 for another name of one] (zones.js)
  const ZONE_TABLE = window.WRISTLESS_ZONES || {};
  let ownZoneId = 'UTC';
  try {
    ownZoneId = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';
  } catch (_) {}

  // One formatter per zone, made when first needed; null for a zone this browser doesn't know
  const zoneFormatters = new Map();
  function zoneFormatter(id) {
    if (!zoneFormatters.has(id)) {
      let fmt = null;
      try {
        fmt = new Intl.DateTimeFormat('en-US', {
          timeZone: id, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric',
        });
      } catch (_) {}
      zoneFormatters.set(id, fmt);
    }
    return zoneFormatters.get(id);
  }

  // A zone's offset from UTC in minutes at a moment ('' is the visitor's own zone)
  function offsetAt(zone, ms) {
    if (!zone) return -new Date(ms).getTimezoneOffset();
    const fmt = zoneFormatter(zone);
    if (!fmt) return 0;
    const f = {};
    for (const part of fmt.formatToParts(ms)) f[part.type] = Number(part.value);
    const minute = Math.floor(ms / 60000);
    return Date.UTC(f.year, f.month - 1, f.day, f.hour % 24, f.minute) / 60000 - minute;
  }

  // The same, for every animation frame: offsets change only on whole minutes, so each zone keeps the current minute's
  const zoneOffsets = new Map();
  function zoneOffset(zone, ms) {
    if (!zone) return -new Date(ms).getTimezoneOffset();
    const minute = Math.floor(ms / 60000);
    const cached = zoneOffsets.get(zone);
    if (cached && cached[0] === minute) return cached[1];
    const offset = offsetAt(zone, ms);
    zoneOffsets.set(zone, [minute, offset]);
    return offset;
  }

  // Everything a face shows of the time, as the wall clock of its zone reads it. The seconds don't depend on the zone.
  function faceTime(faceKey, ms = Date.now()) {
    const zone = state.zones[faceKey] || '';
    const offset = zoneOffset(zone, ms);
    const wall = new Date(ms + offset * 60000);
    return {
      ms, offset,
      year: wall.getUTCFullYear(), month: wall.getUTCMonth(), date: wall.getUTCDate(), day: wall.getUTCDay(),
      hours: wall.getUTCHours(), minutes: wall.getUTCMinutes(), seconds: wall.getUTCSeconds(), millis: wall.getUTCMilliseconds(),
    };
  }

  // The city a zone is named after, e.g. "Buenos Aires"; "UTC" for UTC, GMT and fixed offsets (Zones.city)
  function zoneCity(id) {
    const slash = id.lastIndexOf('/');
    if (id.startsWith('Etc/') || slash < 0) return 'UTC';
    return id.slice(slash + 1).replace(/_/g, ' ');
  }

  // "UTC", "UTC+5:30", "UTC-4" (Zones.offsetLabel)
  function offsetLabel(minutes) {
    if (!minutes) return 'UTC';
    const abs = Math.abs(minutes);
    return `UTC${minutes < 0 ? '-' : '+'}${Math.floor(abs / 60)}${abs % 60 ? `:${String(abs % 60).padStart(2, '0')}` : ''}`;
  }

  // "Kolkata  (UTC+5:30)", with the zone's offset now (Zones.label)
  function zoneLabel(id) {
    const offset = offsetLabel(zoneOffset(id, Date.now()));
    return id === 'UTC' || zoneCity(id) === 'UTC' ? offset : `${zoneCity(id)}  (${offset})`;
  }

  // The zones to choose from: UTC, then one per city, by city name (Zones.choices). The cities are those the time zone
  // database lists (zones.js, as in the app), plus any newer zone the browser knows and the table doesn't; without
  // the table, the browser's own list. Only zones this browser can show are offered.
  let zoneChoices = null;
  function zoneChoiceList() {
    if (zoneChoices) return zoneChoices;
    let supported = [];
    try {
      supported = Intl.supportedValuesOf('timeZone');
    } catch (_) {}
    const ids = new Set(Object.keys(ZONE_TABLE).filter((id) => ZONE_TABLE[id][2]));
    for (const id of supported) {
      if (!(id in ZONE_TABLE) && id.includes('/') && !id.startsWith('Etc/')) ids.add(id);
    }
    const collator = new Intl.Collator();
    const cities = [...ids].filter((id) => zoneFormatter(id)).sort((a, b) => collator.compare(zoneCity(a), zoneCity(b)));
    zoneChoices = ['UTC', ...cities];
    return zoneChoices;
  }

  // World Time's city window and map, and Data Bank's DST, for the face's zone
  function zoneInfo(faceKey) {
    const zone = state.zones[faceKey] || '';
    const id = zone || ownZoneId;
    const now = Date.now();
    const offset = zoneOffset(zone, now);
    const city = zoneCity(id).toUpperCase();
    const at = city === 'UTC' ? null : ZONE_TABLE[id];
    const year = new Date(now + offset * 60000).getUTCFullYear();
    const [jan, jul] = [Date.UTC(year, 0, 1), Date.UTC(year, 6, 1)].map((ms) => offsetAt(zone, ms));
    return { city, coords: at ? [at[1], at[0]] : null, offsetHours: offset / 60, utcLabel: offsetLabel(offset), isDst: offset > Math.min(jan, jul) };
  }

  // A line of dial text as the face prints it: while the upper text is empty, a face set to a city prints the city
  // there, except World Time, whose window above the map shows it (DialTexts.get)
  function zoneBrand(faceKey) {
    const zone = state.zones[faceKey];
    return zone && faceKey !== 'world' ? zoneCity(zone).toUpperCase() : '';
  }

  function dialText(faceKey, key) {
    const text = state.texts[faceKey]?.[key] || '';
    return key === 'brand' && text === '' ? zoneBrand(faceKey) : text;
  }

  // App state per face
  const state = {
    heroFace: 'diver',
    activeDeckIndex: 0,
    customizerFace: null,
    colors: {}, // faceKey -> { sectionKey: '#rrggbb' }
    texts: {},  // faceKey -> { textKey: 'value' }
    toggles: {}, // faceKey -> { toggleKey: true/false }
    zones: {},   // faceKey -> a zone id, or '' for the visitor's own
  };

  function initDefaultState() {
    for (const key of FACE_ORDER) state.zones[key] = '';
    for (const key of Object.keys(ANALOG_META)) {
      state.colors[key] = {};
      for (const sec of (DATA.analog[key]?.sections || [])) {
        state.colors[key][sec.key] = sec.defaultColor;
      }
      state.texts[key] = {};
      for (const t of ANALOG_META[key].texts) {
        state.texts[key][t.key] = t.defaultVal;
      }
      state.toggles[key] = {};
      for (const t of ANALOG_META[key].toggles || []) {
        state.toggles[key][t.key] = t.defaultVal;
      }
    }
    for (const key of Object.keys(DIGITAL_META)) {
      state.texts[key] = {};
      for (const t of DIGITAL_META[key].texts) {
        state.texts[key][t.key] = t.defaultVal;
      }
      state.toggles[key] = {};
      for (const t of faceToggles(key)) {
        state.toggles[key][t.key] = t.defaultVal;
      }
    }
  }

  // An LCD face with a lit look in watches-data.js has a backlight, as on the face's page in the app (Backlight.java):
  // Auto lights it while the device is in dark mode.
  const BACKLIGHT = { key: 'backlight', label: 'Backlight', defaultVal: 'auto', options: [['auto', 'Auto'], ['on', 'On'], ['off', 'Off']] };
  const darkScheme = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  function faceToggles(faceKey) {
    const meta = ANALOG_META[faceKey] || DIGITAL_META[faceKey];
    return [...(meta.toggles || []), ...(DATA.digital[faceKey]?.lit ? [BACKLIGHT] : [])];
  }

  function backlightLit(faceKey) {
    const mode = state.toggles[faceKey]?.backlight;
    return Boolean(DATA.digital[faceKey]?.lit) && (mode === 'on' || (mode === 'auto' && Boolean(darkScheme?.matches)));
  }

  // Color helpers matching AnalogFace.java
  function hexToRgb(hex) {
    const h = hex.replace('#', '');
    return [
      parseInt(h.slice(0, 2), 16),
      parseInt(h.slice(2, 4), 16),
      parseInt(h.slice(4, 6), 16),
    ];
  }

  function rgbToHex(r, g, b) {
    const clamp = (v) => Math.max(0, Math.min(255, Math.round(v)));
    return (
      '#' +
      [clamp(r), clamp(g), clamp(b)]
        .map((x) => x.toString(16).padStart(2, '0'))
        .join('')
    );
  }

  function resolveSectionColor(faceKey, secName) {
    const palette = state.colors[faceKey] || {};
    if (secName.endsWith('+')) {
      const base = palette[secName.slice(0, -1)] || '#888888';
      const [r, g, b] = hexToRgb(base);
      return rgbToHex(r + (255 - r) * 0.07, g + (255 - g) * 0.07, b + (255 - b) * 0.07);
    }
    if (secName.endsWith('-')) {
      const base = palette[secName.slice(0, -1)] || '#888888';
      const [r, g, b] = hexToRgb(base);
      return rgbToHex(r * 0.54, g * 0.58, b * 0.69);
    }
    return palette[secName] || '#ffffff';
  }

  function multiplyHex(origHex, tintHex) {
    const [r1, g1, b1] = hexToRgb(origHex);
    const [r2, g2, b2] = hexToRgb(tintHex);
    return rgbToHex((r1 * r2) / 255, (g1 * g2) / 255, (b1 * b2) / 255);
  }

  function applyAnalogTint(svgEl, faceKey) {
    const paths = svgEl.querySelectorAll('[data-sec]');
    for (const p of paths) {
      const sec = p.getAttribute('data-sec');
      const tint = resolveSectionColor(faceKey, sec);
      const origFill = p.getAttribute('data-orig-fill');
      const origStroke = p.getAttribute('data-orig-stroke');
      if (origFill) p.setAttribute('fill', multiplyHex(origFill, tint));
      if (origStroke) p.setAttribute('stroke', multiplyHex(origStroke, tint));
    }
    // Text elements bound to dial_print or gmt
    const textEls = svgEl.querySelectorAll('[data-text-sec]');
    for (const tel of textEls) {
      const sec = tel.getAttribute('data-text-sec');
      tel.setAttribute('fill', resolveSectionColor(faceKey, sec));
    }
  }

  function createSvgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      el.setAttribute(k, v);
    }
    return el;
  }

  // Degrees the moon disc is turned from full moon: half a turn per lunar month, at noon of the face's day in its zone
  // (MoonFace.moonAngle)
  function moonAngle(moon, t) {
    const noon = (Date.UTC(t.year, t.month, t.date, 12) - t.offset * 60000) / 86400000;
    const months = (noon - moon.newMoon) / moon.month;
    return (months - Math.floor(months) - 0.5) * 180;
  }

  // Each copy of the Moon face needs its own clip path id, and each copy of Chrono its own arc for the text
  let moonWindows = 0;
  // and each copy of Circuit its own mask for the badge letter
  let badgeMasks = 0;
  let arcPaths = 0;

  // Render an analog watch into a container
  function renderAnalogWatch(container, faceKey) {
    const faceData = DATA.analog[faceKey];
    const meta = ANALOG_META[faceKey];
    if (!faceData || !meta) return;

    const svg = createSvgEl('svg', {
      viewBox: faceData.viewBox || '0 0 400 400',
      'data-watch-face': faceKey,
      role: 'img',
      'aria-label': `${meta.name} live watch face`,
    });

    // Dial base
    const dialG = createSvgEl('g');
    dialG.innerHTML = faceData.dial;
    svg.appendChild(dialG);

    // Date window digit
    if (meta.date) {
      const dateText = createSvgEl('text', {
        x: meta.date.cx,
        y: meta.date.cy,
        'text-anchor': 'middle',
        'dominant-baseline': 'central',
        'font-family': meta.date.font,
        'font-size': meta.date.size,
        fill: meta.date.color,
        'data-role': 'date-day',
      });
      dateText.textContent = String(faceTime(faceKey).date);
      svg.appendChild(dateText);
    }

    // Day and date in one window (Reef), or the date in a turned window (Chrono)
    for (const w of faceData.window || []) {
      svg.appendChild(createSvgEl('text', {
        y: w.dy || 0,
        'text-anchor': 'middle',
        'dominant-baseline': 'central',
        'font-family': w.font,
        'font-size': w.size,
        fill: w.fill,
        'data-role': w.role,
      }));
    }

    // Dot-matrix day and date, and the letters on the minute ring (Solar)
    if (faceData.lcd) {
      svg.appendChild(createSvgEl('path', {
        fill: faceData.lcd.ink, 'data-role': 'dot-lcd', ...(faceData.lcd.section ? { 'data-text-sec': faceData.lcd.section } : {}),
      }));
    }

    // Seconds in segment digits, redrawn every second (Circuit)
    if (faceData.seg) {
      const g = createSvgEl('g', { 'data-role': 'seg-sec' });
      for (const x of faceData.seg.x) {
        g.appendChild(createSvgEl('path', { transform: `translate(${x} ${faceData.seg.y})`, 'data-text-sec': faceData.seg.section }));
      }
      svg.appendChild(g);
    }

    // A badge with a letter, shown only when it has text (CircuitFace.drawBadge)
    if (faceData.badge) {
      const b = faceData.badge;
      const g = createSvgEl('g', { 'data-role': 'badge' });
      const box = (dx, dy, dw, dh, dr, attrs) => g.appendChild(createSvgEl('rect', {
        x: b.x + dx - dw / 2, y: b.y + dy - dh / 2, width: dw, height: dh, rx: Math.max(0, dr), ...attrs,
      }));
      const inner = [b.w - 2 * b.rim, b.h - 2 * b.rim, b.r - b.rim];
      box(0.7, 1.4, b.w, b.h, b.r, { fill: '#000000', 'fill-opacity': 0.4 });
      box(0, 0, b.w, b.h, b.r, { fill: '#7d8288' });
      box(0, -0.35, b.w - 1, b.h - 1, b.r - 0.5, { fill: '#e8ebee' });
      box(0, 0, inner[0], inner[1], inner[2], { 'data-text-sec': 'accent-' });
      box(0, -0.5, inner[0] - 1, inner[1] - 1.7, inner[2] - 0.35, { 'data-text-sec': 'accent' });
      // The letter is drawn through a mask: white text with black text stroked over it, so a band of b.thin is cut
      // from inside its edges (the app strokes it out on a layer). Mirrored top to bottom when the switch is on.
      const maskId = `badge-letter-${++badgeMasks}`;
      const area = { x: b.x - b.w, y: b.y - b.h, width: 2 * b.w, height: 2 * b.h };
      const mask = createSvgEl('mask', { id: maskId, maskUnits: 'userSpaceOnUse', ...area });
      const flip = createSvgEl('g', { 'data-role': 'badge-flip' });
      const letterAttrs = {
        x: b.x, y: b.y + b.cap / 2, 'text-anchor': 'middle', 'font-family': b.font, 'font-size': b.size, 'data-text-key': 'badge',
      };
      const fill = createSvgEl('text', { ...letterAttrs, fill: '#ffffff' });
      const cut = createSvgEl('text', { ...letterAttrs, fill: 'none', stroke: '#000000', 'stroke-width': 2 * b.thin });
      // Measured to narrow the letters to fit (syncBadge); never shown
      const measure = createSvgEl('text', { ...letterAttrs, visibility: 'hidden', 'data-role': 'badge-measure' });
      for (const el of [fill, cut, measure]) el.textContent = state.texts[faceKey].badge || '';
      flip.append(fill, cut);
      mask.appendChild(flip);
      g.append(mask, measure);
      // The shadow, then the letter, each a box painted through the mask; the shadow's shifts the mask with it
      const letter = (dx, dy, attrs) => {
        const shift = createSvgEl('g', { transform: `translate(${dx} ${dy})` });
        shift.appendChild(createSvgEl('rect', { ...area, mask: `url(#${maskId})`, 'data-role': 'badge-paint', ...attrs }));
        g.appendChild(shift);
      };
      letter(0.5, 0.7, { fill: '#000000', 'fill-opacity': 0.53 });
      letter(0, 0, { fill: '#f4f6f8' });
      document.fonts?.load(`1em ${b.font}`);   // text only in a mask may not fetch it
      svg.appendChild(g);
      syncBadge(svg, faceKey);
    }
    if (faceData.ring) {
      svg.appendChild(createSvgEl('g', { 'data-role': 'ring-text', 'data-text-sec': 'dial_print' }));
      drawRingText(svg, faceKey);
    }

    // Date LCD (Duo): right-aligned fields
    for (const field of meta.lcd?.fields || []) {
      svg.appendChild(createSvgEl('text', {
        'text-anchor': 'end',
        'font-family': meta.lcd.font,
        'font-size': field.size,
        transform: `translate(${field.x},${meta.lcd.y}) scale(${meta.lcd.squeeze},1)`,
        'data-text-sec': 'lcd_ink',
        'data-role': field.role,
      }));
    }

    // Moon disc in its window, and the weekday and date hands (Moon)
    if (faceData.moon) {
      const clipId = `moon-window-${++moonWindows}`;
      const clip = createSvgEl('clipPath', { id: clipId });
      clip.appendChild(createSvgEl('path', { d: faceData.moon.window }));
      const windowG = createSvgEl('g', { 'clip-path': `url(#${clipId})` });
      const disc = createSvgEl('g', { 'data-role': 'moon-disc' });
      disc.innerHTML = faceData.moon.disc;
      windowG.appendChild(disc);
      svg.append(clip, windowG);
      for (const role of ['day', 'date']) {
        const g = createSvgEl('g', { transform: `translate(${faceData.subdials[role]} 0)` });
        const hand = createSvgEl('g', { 'data-role': `sub-${role}` });
        hand.innerHTML = faceData.subdials.hand;
        g.appendChild(hand);
        svg.appendChild(g);
      }
    }

    // Editable dial printed text lines
    for (const t of meta.texts) {
      if (t.arc) {
        // Along an arc, centred on it and narrowed to fit (ChronoFace.drawRingText)
        const id = `dial-arc-${++arcPaths}`;
        svg.appendChild(createSvgEl('path', { id, d: t.arc, fill: 'none' }));
        const el = createSvgEl('text', {
          'font-family': t.font,
          'font-size': t.size,
          fill: resolveSectionColor(faceKey, 'dial_print'),
          'data-text-sec': 'dial_print',
          'data-arc-fit': t.maxW,
        });
        const path = createSvgEl('textPath', { href: `#${id}`, startOffset: '50%', 'text-anchor': 'middle', 'data-text-key': t.key });
        path.textContent = dialText(faceKey, t.key);
        el.appendChild(path);
        svg.appendChild(el);
        continue;
      }
      if (t.x === undefined) continue; // drawn on the ring
      const sec = t.section || 'dial_print';
      const el = createSvgEl('text', {
        x: t.x,
        y: t.y,
        'text-anchor': t.anchor,
        'dominant-baseline': 'central',
        'font-family': t.font,
        'font-size': t.size,
        'letter-spacing': faceKey === 'diver' && t.key === 'brand' ? '0.6' : '0.2',
        fill: resolveSectionColor(faceKey, sec),
        'data-text-sec': sec,
        'data-text-key': t.key,
        // Turned or slanted lines, narrowed to their room (Circuit)
        ...(t.transform ? { transform: t.transform } : {}),
        ...(t.section ? { 'data-arc-fit': t.maxW } : {}),
      });
      el.textContent = dialText(faceKey, t.key);
      svg.appendChild(el);
    }

    // Hands: GMT (if 5 Sports), Hour, Minute, Second, Cap
    if (meta.hasGmt && faceData.hands.gmt) {
      const gmtG = createSvgEl('g', { 'data-hand': 'gmt' });
      gmtG.innerHTML = faceData.hands.gmt;
      svg.appendChild(gmtG);
    }

    for (const hName of ['hour', 'minute', 'second']) {
      if (faceData.hands[hName]) {
        const g = createSvgEl('g', { 'data-hand': hName });
        g.innerHTML = faceData.hands[hName];
        svg.appendChild(g);
      }
    }

    // The 24-hour hand in the subdial at 3 (Chrono)
    if (faceData.sub24) {
      const g = createSvgEl('g', { transform: `translate(${faceData.sub24.x} ${faceData.sub24.y})` });
      const hand = createSvgEl('g', { 'data-role': 'sub24' });
      hand.innerHTML = faceData.sub24.hand;
      g.appendChild(hand);
      svg.appendChild(g);
    }

    if (faceData.hands.cap) {
      const capG = createSvgEl('g');
      capG.innerHTML = faceData.hands.cap;
      svg.appendChild(capG);
    }

    applyAnalogTint(svg, faceKey);
    container.innerHTML = '';
    container.appendChild(svg);
  }

  // The ring's letters, one per minute mark; a mark without a letter stays a mark (SolarFace.drawRing)
  function drawRingText(svg, faceKey) {
    const ring = DATA.analog[faceKey]?.ring;
    const g = svg.querySelector('[data-role="ring-text"]');
    if (!ring || !g) return;
    const text = (state.texts[faceKey].ring || '').trim();
    const marks = ring.last - ring.first + 1;
    const count = Math.max(marks, text.length);
    const squeeze = marks / count;
    const [tickIn, tickOut, tickW] = ring.tick;
    g.innerHTML = '';
    for (let i = 0; i < count; i++) {
      const deg = (ring.first + ((ring.last - ring.first) * i) / (count - 1)) * 6;
      const attrs = { transform: `rotate(${deg.toFixed(2)} 200 200)` };
      if (text[i] && text[i] !== ' ') {
        const el = createSvgEl('text', {
          ...attrs,
          x: 200,
          y: 200 - ring.r + (ring.cap * squeeze) / 2,
          'text-anchor': 'middle',
          'font-family': 'ArchivoSemibold',
          'font-size': (ring.cap / ring.capRatio) * squeeze,
        });
        el.textContent = text[i];
        g.appendChild(el);
      } else if (count === marks) {
        g.appendChild(createSvgEl('rect', { ...attrs, x: 200 - tickW / 2, y: 200 - tickOut, width: tickW, height: tickOut - tickIn }));
      }
    }
  }

  // The badge shows only when it has a letter or two, upside down unless that is switched off, and narrowed to fit
  // (CircuitFace.drawBadge). The mask's letters are narrowed by a transform, not textLength, which Firefox doesn't
  // redraw in a mask when it changes. Measured again once the font is in.
  function syncBadge(svg, faceKey) {
    const g = svg.querySelector('[data-role="badge"]');
    if (!g) return;
    const text = state.texts[faceKey].badge || '';
    g.style.display = text.trim() ? '' : 'none';
    const flipOn = Boolean(state.toggles[faceKey]?.badgeFlip);
    const b = DATA.analog[faceKey].badge;
    const key = `${text} ${flipOn} ${document.fonts?.check(`1em ${b.font}`)}`;
    if (g.dataset.synced === key) return;
    const width = text.trim() ? g.querySelector('[data-role="badge-measure"]').getComputedTextLength() : 0;
    const measured = width > 0 || !text.trim();   // a hidden copy measures nothing: try again once it shows
    if (g.dataset.tried === `${key} ${measured}`) return;
    g.dataset.tried = `${key} ${measured}`;
    // Firefox doesn't always redraw a mask whose text changes or whose font arrives late: use a fresh copy
    const old = g.querySelector('mask');
    const mask = old.cloneNode(true);
    mask.id = `badge-letter-${++badgeMasks}`;
    old.replaceWith(mask);
    for (const paint of g.querySelectorAll('[data-role="badge-paint"]')) paint.setAttribute('mask', `url(#${mask.id})`);
    const room = b.w - 4 * b.rim;
    const parts = [];
    if (flipOn) parts.push(`translate(0 ${2 * b.y}) scale(1 -1)`);
    if (width > room) parts.push(`translate(${b.x} 0) scale(${(room / width).toFixed(4)} 1) translate(${-b.x} 0)`);
    const flip = g.querySelector('[data-role="badge-flip"]');
    if (parts.length) flip.setAttribute('transform', parts.join(' '));
    else flip.removeAttribute('transform');
    if (measured) g.dataset.synced = key;
  }

  // The seconds in segment digits (CircuitFace.showSeconds)
  function drawSegSeconds(g, seg, sec) {
    const text = String(sec).padStart(2, '0');
    if (g.dataset.text === text) return;
    g.dataset.text = text;
    [...g.children].forEach((p, i) => p.setAttribute('d', seg.digits[text[i]]));
  }

  // The day in two letters and the day of the month, in dots, each row leaning left by lcd.lean (SolarFace.showDate)
  function drawDotLcd(path, lcd, text) {
    if (path.dataset.text === text) return;
    path.dataset.text = text;
    let d = '';
    [...text].forEach((ch, i) => {
      (lcd.chars[ch] || []).forEach((row, r) => {
        for (let c = 0; c < 5; c++) {
          if (row & (1 << (4 - c))) {
            const x = (200 + lcd.x[i] + c * lcd.pitch[0] - r * (lcd.lean || 0)).toFixed(2);
            const y = (200 + lcd.y + r * lcd.pitch[1]).toFixed(2);
            d += `M${x},${y}h${lcd.dot[0]}v${lcd.dot[1]}h${-lcd.dot[0]}z`;
          }
        }
      });
    });
    path.setAttribute('d', d);
  }

  // Several copies of a watch can be on the page, and a gradient or clip found by id comes from the first
  // one, which fails if that copy is hidden. So each copy gets its own ids.
  let idCopies = 0;
  function ownIds(svg) {
    const suffix = `-c${++idCopies}`;
    for (const el of svg.querySelectorAll('[id]')) el.id += suffix;
    for (const el of svg.querySelectorAll('*')) {
      for (const attr of el.attributes) {
        if (attr.value.includes('url(#')) attr.value = attr.value.replace(/url\(#([^)]+)\)/g, `url(#$1${suffix})`);
      }
    }
  }

  // World Time, Data Bank and Retro Black: a painted watch with the print and the live LCD drawn over it, from the
  // same measurements as the app (tools/gen_world.py, tools/gen_databank.py, tools/gen_retroblack.py). Retro is
  // drawn the same way over its vector face (tools/gen_retro.py).
  const textMeter = document.createElement('canvas').getContext('2d');

  // A line of print centred on (p.x, p.y), drawn as in LcdFace.drawPrint. over: another offset, line width
  // and colour, for the light and shadow of raised letters.
  function printText(p, text, y = p.y, over = null) {
    const spacing = (p.tracking || 0) / p.squeeze;
    textMeter.font = `${p.size * 10}px ${p.font}`;
    const width = (textMeter.measureText(text).width / 10 + spacing * (text.length - 1)) * p.squeeze;
    const squeeze = p.maxW && width > p.maxW ? (p.squeeze * p.maxW) / width : p.squeeze;
    const [dx, dy, line, colour, opacity] = over || [0, 0, p.bold, p.fill, 1];
    const slant = p.slant || 0;
    const el = createSvgEl('text', {
      x: spacing / 2,
      'text-anchor': 'middle',
      'font-family': p.font,
      'font-size': p.size,
      'font-kerning': 'none',
      fill: colour,
      transform: `${p.deg ? `rotate(${p.deg} ${p.x} ${p.y}) ` : ''}translate(${p.x + dx - (slant * p.cap) / 2} ${y + dy + p.cap / 2}) matrix(${squeeze} 0 ${-slant} 1 0 0)`,
    });
    if (spacing) el.setAttribute('letter-spacing', spacing);
    if (opacity < 1) el.setAttribute('opacity', opacity);
    if (line) {
      el.setAttribute('stroke', colour);
      el.setAttribute('stroke-width', line);
      el.setAttribute('vector-effect', 'none');
    }
    el.textContent = text;
    return el;
  }

  // Width of each letter at a font size, in the font's own spacing
  function advance(font, size, ch) {
    textMeter.font = `${size * 10}px ${font}`;
    return textMeter.measureText(ch).width / 10;
  }

  const ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;' };

  // Retro's band: the first letter of each word large, the rest small, words run together with a hair of space,
  // squeezed to fit and slanted (RetroFace.drawBandText)
  function bandText(p, band, text) {
    const words = text.toUpperCase().trim().split(/\s+/).filter(Boolean);
    const g = createSvgEl('g', { fill: p.fill });
    if (!words.length) return g;
    const track = p.tracking / p.squeeze;
    const letters = [];
    let raw = 0;
    let gaps = 0;
    words.forEach((word, w) => {
      if (w) gaps += band.gap;
      [...word].forEach((ch, i) => {
        const size = i ? band.smallSize : p.size;
        letters.push([ch, size, raw + (letters.length ? track : 0), w]);
        raw += (letters.length > 1 ? track : 0) + advance(p.font, size, ch);
      });
    });
    let scale = p.squeeze;
    let width = raw * scale + gaps;
    if (width > p.maxW) {
      scale *= p.maxW / width;
      width = p.maxW;
    }
    g.setAttribute('transform', `translate(${(p.x - width / 2).toFixed(2)} ${band.baseline}) matrix(1 0 ${-p.slant} 1 0 0)`);
    let html = '';
    letters.forEach(([ch, size, at, w]) => {
      const x = at * scale + w * band.gap;
      html += `<text font-family="${p.font}" font-size="${size}" transform="translate(${x.toFixed(2)} 0) scale(${scale.toFixed(4)} 1)">${ESCAPES[ch] || ch}</text>`;
    });
    g.innerHTML = html;
    return g;
  }

  // Retro's red line between arrowheads, centred by its ink at half the cap height (RetroFace.drawWithArrows)
  function arrowText(p, arrows, text) {
    const g = createSvgEl('g', { fill: p.fill });
    if (!text.trim()) return g;
    // Letter by letter, as the face's text isn't kerned (renderRetroWatch): the ink runs from the first letter's left to the last one's right
    const letters = [...text];
    const n = letters.length;
    const track = p.tracking / p.squeeze;
    const before = letters.slice(0, -1).reduce((sum, ch) => sum + advance(p.font, p.size, ch), 0) + track * (n - 1);
    textMeter.font = `${p.size * 100}px ${p.font}`;
    const [first, last] = [textMeter.measureText(letters[0]), textMeter.measureText(letters[n - 1])];
    const raw = before + last.width / 100;
    const squeeze = raw * p.squeeze > p.maxW ? p.maxW / raw : p.squeeze;
    const lean = (p.slant * p.cap) / 2;
    const left = (-first.actualBoundingBoxLeft / 100) * squeeze + lean;
    const right = (before + last.actualBoundingBoxRight / 100) * squeeze + lean;
    const x = p.x - (left + right) / 2;
    const el = createSvgEl('text', {
      'font-family': p.font,
      'font-size': p.size,
      transform: `translate(${x.toFixed(2)} ${p.y + p.cap / 2}) matrix(${squeeze.toFixed(4)} 0 ${-p.slant} 1 0 0)`,
    });
    if (track) el.setAttribute('letter-spacing', track);
    el.textContent = text;
    const half = (right - left) / 2;
    const gap = arrows.gapCap * p.cap;
    const [lb, rb, h, y] = [p.x - half - gap, p.x + half + gap, arrows.h / 2, p.y];
    const tri = (base, tip) => `M${tip.toFixed(2)},${y}L${base.toFixed(2)},${y - h}L${base.toFixed(2)},${y + h}Z`;
    g.appendChild(el);
    g.appendChild(createSvgEl('path', { d: tri(lb, lb - arrows.w) + tri(rb, rb + arrows.w) }));
    return g;
  }

  function addLabels(svg, d, faceKey) {
    for (const p of d.labels) {
      const text = dialText(faceKey, p.key);
      if (!text) continue;
      if (p.style === 'band') {
        svg.appendChild(bandText(p, d.band, text));
        continue;
      }
      if (p.style === 'arrows') {
        svg.appendChild(arrowText(p, d.arrows, text));
        continue;
      }
      for (const over of p.raised ? d.emboss : []) svg.appendChild(printText(p, text, p.y, over));
      svg.appendChild(printText(p, text));
    }
  }

  // LCD characters, each placed by where a full "8" would be inked: from box.x[i], box.top to box.bottom.
  function lcdText(font, text, box) {
    const size = box.bottom - box.top;
    const squeeze = box.squeeze || 1;
    let html = '';
    [...text].forEach((ch, i) => {
      if (ch === ' ') return;
      html += `<text font-family="${font}" font-size="${size}" transform="translate(${(box.x[i] - 0.062 * size * squeeze).toFixed(2)} ${box.bottom}) scale(${squeeze} 1)">${ch}</text>`;
    });
    return html;
  }

  function lcdRects(boxes, radius = 0) {
    return boxes.map(([l, t, r, b]) =>
      `<rect x="${l}" y="${t}" width="${(r - l).toFixed(2)}" height="${(b - t).toFixed(2)}" rx="${radius}"/>`).join('');
  }

  // Replaces a live part when its value changes. lit: with the segments' soft shadow on the LCD's back plate.
  function setLcd(svg, role, value, d, draw, lit = true) {
    const g = svg.querySelector(`[data-role="${role}"]`);
    if (!g || g.dataset.value === value) return;
    g.dataset.value = value;
    const html = draw();
    g.innerHTML = (lit ? d.shadow.map(([x, y, op]) => `<g transform="translate(${x} ${y})" opacity="${op}">${html}</g>`).join('') : '') + html;
  }

  // What each face changes with its backlight on, from its lit look in watches-data.js
  const LIT_LOOKS = {
    // WorldFace: the lit picture, dark segments and the map in the light's colours
    world: (d, lit) => ({
      image: lit.image, ink: lit.ink,
      map: { ...d.map, landFill: lit.landFill, gridFill: lit.gridFill, gridOpacity: lit.gridOpacity, lcd: lit.lcd },
    }),
    databank: (d, lit) => ({ image: lit.image, ink: lit.ink, dst: { ...d.dst, fill: lit.print } }),
    retro: (d, lit) => ({ art: lit.art, ink: lit.ink }),
    // The negative display's segments glow: their fill, pale edge and rim, and the PM
    retroblack: (d, lit) => ({ image: lit.image, ink: lit.ink, edge: lit.edge, rim: lit.rim, pm: { ...d.pm, fill: lit.pm } }),
  };

  // The face's data, or with its backlight on, its lit look
  function digitalLook(faceKey) {
    const d = DATA.digital[faceKey];
    if (!backlightLit(faceKey)) return d;
    return { ...d, ...LIT_LOOKS[faceKey](d, d.lit), isLit: true };
  }

  // With the backlight on, the faint ghosts of the time's segments: every digit each place can show, and the PM
  // (WorldFace.TIME_GHOSTS, DataBankFace). The lit pictures have the other ghosts.
  const ALL_DIGITS = '0123456789';
  const TIME_GHOSTS = ['12', ALL_DIGITS, '012345', ALL_DIGITS];

  function timeGhosts(font, box) {
    return TIME_GHOSTS.map((digits, i) => [...digits].map((ch) => lcdText(font, ch, { ...box, x: [box.x[i]] })).join('')).join('');
  }

  const GHOSTS = {
    world: (d) => timeGhosts('DialLCDBold', d.time) + printText({ ...d.pm, fill: d.ink }, 'PM').outerHTML,
    databank: (d) => timeGhosts('DialLCDUprightBold', d.time) + lcdText('DialLCDUprightBold', 'P', { ...d.pm, x: [d.pm.x] }),
  };

  // Painted watches whose print and live LCD parts are drawn over them; looks remembers what each one was drawn with
  const looks = new WeakMap();

  function startDigitalWatch(faceKey, label, roles, d = digitalLook(faceKey)) {
    const svg = createSvgEl('svg', { viewBox: d.viewBox, 'data-watch-face': faceKey, role: 'img', 'aria-label': label });
    looks.set(svg, d);
    const [x, y, width, height] = d.viewBox.split(' ');
    if (d.art) {
      const art = createSvgEl('g', {});
      art.innerHTML = d.art;
      svg.appendChild(art);
    } else {
      svg.appendChild(createSvgEl('image', { href: d.image, x, y, width, height, preserveAspectRatio: 'none' }));
    }
    for (const role of roles) svg.appendChild(createSvgEl('g', { 'data-role': role, fill: d.ink }));
    addLabels(svg, d, faceKey);
    if (d.isLit) {
      svg.dataset.lit = 'true';
      if (GHOSTS[faceKey]) {
        // Every segment once, faint as a whole, under the live ones
        const ghosts = createSvgEl('g', { fill: d.ink, opacity: d.lit.ghost });
        ghosts.innerHTML = GHOSTS[faceKey](d);
        svg.insertBefore(ghosts, svg.querySelector('[data-role]'));
      }
    }
    return svg;
  }

  // The stylised map: interpolates between pairs of degrees and position.
  function along(anchors, degrees) {
    const last = anchors.length - 1;
    const v = Math.max(anchors[0][0], Math.min(anchors[last][0], degrees));
    let i = 1;
    while (i < last && v > anchors[i][0]) i++;
    const [a, b] = [anchors[i - 1], anchors[i]];
    return a[1] + ((b[1] - a[1]) * (v - a[0])) / (b[0] - a[0]);
  }

  function renderWorldWatch(container) {
    if (!DATA.digital.world) return;
    const d = digitalLook('world');
    const zone = zoneInfo('world');
    const svg = startDigitalWatch('world', 'World Time live digital watch face', ['time', 'sec', 'pm', 'day', 'date'], d);

    // Map: land in grey, the time zone's band of it dark, a dotted grid, and the city marked
    const { map } = d;
    const [l, t, r, b] = map.win;
    const lon = zone.offsetHours * 15;
    const [bandL, bandR] = [along(map.lon, lon - 7.5), along(map.lon, lon + 7.5)];
    const size = `y="${t}" height="${b - t}"`;
    const mapG = createSvgEl('g', { 'clip-path': 'url(#worldMap)' });
    let html = `<clipPath id="worldMap"><rect x="${l}" width="${r - l}" ${size} rx="9"/></clipPath>` +
      `<clipPath id="worldBand"><rect x="${bandL}" width="${bandR - bandL}" ${size}/></clipPath>` +
      `<path d="${map.land}" fill="${map.landFill}"/><path d="${map.land}" fill="${d.ink}" clip-path="url(#worldBand)"/>` +
      `<path d="${map.grid}" fill="${map.gridFill}" opacity="${map.gridOpacity ?? 0.8}"/>`;
    if (zone.coords) {
      const [x, y] = [along(map.lon, zone.coords[0]), along(map.lat, zone.coords[1])];
      html += `<rect x="${x - 2}" y="${y - 2}" width="4" height="4" fill="${d.ink}"/><rect x="${x - 1}" y="${y - 1}" width="2" height="2" fill="${map.lcd}"/>`;
    }
    mapG.innerHTML = html;
    svg.appendChild(mapG);

    const city = { ...d.city, fill: d.ink };
    svg.appendChild(printText(city, zone.city, city.y[0]));
    svg.appendChild(printText(city, zone.utcLabel, city.y[1]));
    for (const name of ['hour', 'minute', 'second']) {
      svg.appendChild(createSvgEl('path', { d: d.dial.hands[name], fill: d.ink, 'data-world-hand': name }));
    }
    ownIds(svg);
    container.innerHTML = '';
    container.appendChild(svg);
  }

  function renderDataBankWatch(container) {
    if (!DATA.digital.databank) return;
    const d = digitalLook('databank');
    const svg = startDigitalWatch('databank', 'Data Bank live digital watch face', ['day', 'time', 'sec', 'date'], d);
    if (zoneInfo('databank').isDst) svg.appendChild(printText(d.dst, 'DST'));
    container.innerHTML = '';
    container.appendChild(svg);
  }

  function renderRetroWatch(container) {
    if (!DATA.digital.retro) return;
    const svg = startDigitalWatch('retro', 'Retro live digital watch face', ['day', 'date', 'pm', 'time', 'sec']);
    svg.style.fontKerning = 'none'; // as tools/gen_retro.py measured the print
    ownIds(svg);
    container.innerHTML = '';
    container.appendChild(svg);
  }

  function renderRetroBlackWatch(container) {
    if (!DATA.digital.retroblack) return;
    const svg = startDigitalWatch('retroblack', 'Retro Black live digital watch face', ['day', 'date', 'pm', 'time', 'sec']);
    container.innerHTML = '';
    container.appendChild(svg);
  }

  // Segments of a negative display: a greyish middle with a pale line of the given width round it, on a dark rim
  function negativeLcd(d, edge, html) {
    const line = (colour, width, opacity) =>
      `<g fill="none" stroke="${colour}" stroke-width="${width}" stroke-linejoin="round" opacity="${opacity}">${html}</g>`;
    return line(d.rim.colour, edge + d.rim.width, d.rim.opacity) + html + line(d.edge, edge, 1);
  }

  function negativePm(d) {
    const p = { ...d.pm, fill: d.pm.fill || d.edge };
    return printText(p, 'PM', p.y, [0, 0, p.bold + d.rim.width, d.rim.colour, d.rim.opacity]).outerHTML + printText(p, 'PM').outerHTML;
  }

  function renderWatchInto(container, faceKey) {
    if (!container) return;
    if (faceKey === 'world') renderWorldWatch(container);
    else if (faceKey === 'databank') renderDataBankWatch(container);
    else if (faceKey === 'retro') renderRetroWatch(container);
    else if (faceKey === 'retroblack') renderRetroBlackWatch(container);
    else renderAnalogWatch(container, faceKey);
    updateSingleWatchTime(container.querySelector('svg'));
  }

  // Data Bank's day: letters of five rows of five dots, each split into two small bars
  function dotDay(dots, day) {
    const [w, h] = dots.size;
    const half = (w - dots.split) / 2;
    const bars = [];
    [...day].forEach((ch, i) => dots.letters[ch].forEach((line, row) => [...line].forEach((on, col) => {
      if (on !== '#') return;
      const x = dots.x[i] + col * dots.pitch[0] + row * dots.lean;
      const y = dots.y + row * dots.pitch[1];
      bars.push([x, y, x + half, y + h], [x + half + dots.split, y, x + w, y + h]);
    })));
    return lcdRects(bars.map((bar) => bar.map((v) => +v.toFixed(2))));
  }

  const DAYS_3 = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];
  const DAYS_2 = ['SU', 'MO', 'TU', 'WE', 'TH', 'FR', 'SA'];

  // Text in a day or date window, narrowed to fit (FaceText.drawWindow); measured again once the fonts are in
  function setWindowText(el, w, text) {
    const key = `${text} ${document.fonts?.status}`;
    if (el.dataset.fitted === key) return;
    el.textContent = text;
    const width = el.getComputedTextLength();
    const squeeze = width ? Math.min(w.squeeze, w.maxW / width) : w.squeeze;
    el.setAttribute('transform', `translate(${w.x},${w.y})${w.rotate ? ` rotate(${w.rotate})` : ''} scale(${squeeze.toFixed(3)},1)`);
    if (width) el.dataset.fitted = key;
  }

  // Text along an arc, squeezed when it is longer than the arc's room; measured again once the fonts are in
  function fitArcText(el) {
    const key = `${el.textContent} ${document.fonts?.status}`;
    if (el.dataset.fitted === key) return;
    el.removeAttribute('textLength');
    el.removeAttribute('lengthAdjust');
    const width = el.getComputedTextLength();
    const room = Number(el.dataset.arcFit);
    if (width > room) {
      el.setAttribute('textLength', room);
      el.setAttribute('lengthAdjust', 'spacingAndGlyphs');
    }
    if (width) el.dataset.fitted = key;
  }

  function updateSingleWatchTime(svg) {
    if (!svg) return;
    const faceKey = svg.getAttribute('data-watch-face');
    const now = faceTime(faceKey);   // the wall clock of the face's zone
    const ms = now.millis;
    const rawSec = now.seconds;
    // The automatics can sweep at 6Hz; the quartz-inspired faces tick at 1Hz
    const sec = SWEEP_FACES.includes(faceKey)
      ? rawSec + Math.floor((ms / 1000) * 6) / 6
      : rawSec;
    const min = now.minutes + rawSec / 60;
    const hr = (now.hours % 12) + min / 60;

    const secDeg = sec * 6;
    const minDeg = min * 6;
    const hrDeg = hr * 30;

    if (DIGITAL_META[faceKey]) {
      const d = looks.get(svg) || DATA.digital[faceKey];
      const pad = (v) => String(v).padStart(2, ' ');
      const h24 = now.hours;
      const pm = h24 >= 12;
      const hm = pad(h24 % 12 || 12) + String(now.minutes).padStart(2, '0');
      const secStr = String(rawSec).padStart(2, '0');
      const date = pad(now.month + 1) + pad(now.date);
      const day = DAYS_3[now.day];
      if (faceKey === 'world') {
        const turns = { hour: hrDeg, minute: minDeg, second: secDeg };
        for (const el of svg.querySelectorAll('[data-world-hand]')) {
          el.setAttribute('transform', `rotate(${turns[el.dataset.worldHand].toFixed(2)} ${d.dial.c.join(' ')})`);
        }
        setLcd(svg, 'time', hm, d, () => lcdText('DialLCDBold', hm, d.time) + lcdRects(d.colon, 2.2));
        setLcd(svg, 'sec', secStr, d, () => lcdText('DialLCDBold', secStr, d.sec));
        setLcd(svg, 'pm', String(pm), d, () => (pm ? printText({ ...d.pm, fill: d.ink }, 'PM').outerHTML : ''), false);
        setLcd(svg, 'day', day, d, () => lcdText('DialLCD', day, d.day), false);
        setLcd(svg, 'date', date, d, () => lcdText('DialLCDBold', date, d.date) + lcdRects([d.date.dash]), false);
      } else if (faceKey === 'retro') {
        const [day2, dom] = [DAYS_2[now.day], pad(now.date)];
        const colon = d.colon.y.map((y) => `<circle cx="${d.colon.x}" cy="${y}" r="${d.colon.r}"/>`).join('');
        setLcd(svg, 'day', day2, d, () => lcdText('DialLCDClassicSmall', day2, d.day), false);
        setLcd(svg, 'date', dom, d, () => lcdText('DialLCDClassicSmall', dom, d.date), false);
        setLcd(svg, 'pm', String(pm), d, () => (pm ? printText({ ...d.pm, fill: d.ink }, 'PM').outerHTML : ''), false);
        setLcd(svg, 'time', hm, d, () => lcdText('DialLCDClassic', hm, d.time) + colon, false);
        setLcd(svg, 'sec', secStr, d, () => lcdText('DialLCDClassic', secStr, d.sec), false);
      } else if (faceKey === 'retroblack') {
        const [day2, dom] = [DAYS_2[now.day], pad(now.date)];
        setLcd(svg, 'day', day2, d, () => negativeLcd(d, d.day.edge, lcdText('DialLCDNegativeSmall', day2, d.day)));
        setLcd(svg, 'date', dom, d, () => negativeLcd(d, d.date.edge, lcdText('DialLCDNegativeSmall', dom, d.date)));
        setLcd(svg, 'pm', String(pm), d, () => (pm ? negativePm(d) : ''));
        setLcd(svg, 'time', hm, d, () => negativeLcd(d, d.time.edge, lcdText('DialLCDNegative', hm, d.time) + lcdRects(d.colon, 4.5)));
        setLcd(svg, 'sec', secStr, d, () => negativeLcd(d, d.sec.edge, lcdText('DialLCDNegative', secStr, d.sec)));
      } else {
        const year = String(now.year);
        setLcd(svg, 'day', day, d, () => dotDay(d.dots, day));
        setLcd(svg, 'time', hm + pm, d, () => lcdText('DialLCDUprightBold', hm, d.time) + lcdRects(d.colon) +
          (pm ? lcdText('DialLCDUprightBold', 'P', { ...d.pm, x: [d.pm.x] }) : ''));
        setLcd(svg, 'sec', secStr, d, () => lcdText('DialLCDUprightBold', secStr, d.sec));
        setLcd(svg, 'date', year + date, d, () => lcdText('DialLCDUpright', year, d.year) + lcdText('DialLCDUpright', date, d.date) +
          lcdRects([d.date.dash]));
      }
      return;
    }

    // Analog faces
    const hEl = svg.querySelector('[data-hand="hour"]');
    const mEl = svg.querySelector('[data-hand="minute"]');
    const sEl = svg.querySelector('[data-hand="second"]');
    const gEl = svg.querySelector('[data-hand="gmt"]');
    if (hEl) hEl.setAttribute('transform', `rotate(${hrDeg.toFixed(2)} 200 200)`);
    if (mEl) mEl.setAttribute('transform', `rotate(${minDeg.toFixed(2)} 200 200)`);
    if (sEl) sEl.setAttribute('transform', `rotate(${secDeg.toFixed(2)} 200 200)`);
    if (gEl) {
      // UTC, whatever the face's zone
      const utc = new Date(now.ms);
      const utcMin = utc.getUTCHours() * 60 + utc.getUTCMinutes() + utc.getUTCSeconds() / 60;
      const gmtDeg = (utcMin / 1440) * 360;
      gEl.setAttribute('transform', `rotate(${gmtDeg.toFixed(2)} 200 200)`);
    }
    const dayNumEl = svg.querySelector('[data-role="date-day"]');
    const dStr = String(now.date);
    if (dayNumEl && dayNumEl.textContent !== dStr) dayNumEl.textContent = dStr;
    for (const w of DATA.analog[faceKey].window || []) {
      setWindowText(svg.querySelector(`[data-role="${w.role}"]`), w, w.role === 'window-day' ? DAYS_3[now.day] : dStr);
    }
    const sub24El = svg.querySelector('[data-role="sub24"]');
    if (sub24El) {
      // One turn a day, from 24 at the top (ChronoFace.sub24Angle)
      const dayMin = now.hours * 60 + now.minutes + rawSec / 60;
      sub24El.setAttribute('transform', `rotate(${((dayMin / 1440) * 360).toFixed(2)} 200 200)`);
    }
    for (const el of svg.querySelectorAll('[data-arc-fit]')) fitArcText(el);
    syncBadge(svg, faceKey);
    const discEl = svg.querySelector('[data-role="moon-disc"]');
    const today = `${now.year}-${now.month + 1}-${now.date}`;
    if (discEl && discEl.dataset.date !== today) {
      discEl.dataset.date = today;
      const { moon } = DATA.analog[faceKey];
      discEl.setAttribute('transform', `rotate(${moonAngle(moon, now).toFixed(2)} ${moon.pivot.join(' ')})`);
      svg.querySelector('[data-role="sub-day"]').setAttribute('transform', `rotate(${((now.day * 360) / 7).toFixed(2)} 200 200)`);
      svg.querySelector('[data-role="sub-date"]').setAttribute('transform', `rotate(${((now.date * 360) / 31).toFixed(2)} 200 200)`);
    }
    const dotEl = svg.querySelector('[data-role="dot-lcd"]');
    if (dotEl) drawDotLcd(dotEl, DATA.analog[faceKey].lcd, DAYS_2[now.day] + dStr.padStart(2, ' '));
    const segEl = svg.querySelector('[data-role="seg-sec"]');
    if (segEl) drawSegSeconds(segEl, DATA.analog[faceKey].seg, rawSec);
    const lcdEl = svg.querySelector('[data-role="lcd-day"]');
    const lcdDate = `${now.month + 1}/${dStr}`;
    if (lcdEl && lcdEl.dataset.date !== lcdDate) {
      lcdEl.dataset.date = lcdDate;
      lcdEl.textContent = dStr;
      svg.querySelector('[data-role="lcd-month"]').textContent = String(now.month + 1);
      svg.querySelector('[data-role="lcd-weekday"]').textContent = DAYS_2[now.day];
    }
  }

  function updateAllMountedWatches() {
    const svgs = document.querySelectorAll('svg[data-watch-face]');
    for (const svg of svgs) {
      updateSingleWatchTime(svg);
    }
  }

  function refreshFaceInstances(faceKey) {
    if (state.heroFace === faceKey) {
      renderWatchInto(document.getElementById('heroWatchFrame'), faceKey);
    }
    if (FACE_ORDER[state.activeDeckIndex] === faceKey) {
      renderWatchInto(document.getElementById('stageWatchFrame'), faceKey);
    }
    const mobileFrame = document.querySelector(`.js-mobile-watch[data-face="${faceKey}"]`);
    if (mobileFrame) renderWatchInto(mobileFrame, faceKey);
    if (state.customizerFace === faceKey) {
      const custSvg = document.querySelector('#custWatchFrame svg[data-watch-face]');
      if (custSvg && DIGITAL_META[faceKey]) {
        renderWatchInto(document.getElementById('custWatchFrame'), faceKey);
      } else if (custSvg) {
        applyAnalogTint(custSvg, faceKey);
        for (const el of custSvg.querySelectorAll('[data-text-key]')) {
          const k = el.getAttribute('data-text-key');
          el.textContent = dialText(faceKey, k);
        }
        drawRingText(custSvg, faceKey);
        syncBadge(custSvg, faceKey);
        for (const el of custSvg.querySelectorAll('[data-arc-fit]')) fitArcText(el);
      }
    }
  }

  // =========================================================================
  // Layered Sliding Card Deck & Header Sync
  // =========================================================================

  function layoutDesktopCards(activeIdx, hoveredPeekIdx = -1) {
    if (window.innerWidth <= 1024) {
      for (const card of document.querySelectorAll('.cards-item')) {
        card.style.transform = '';
        card.style.zIndex = '';
        card.classList.remove('is-peeking');
      }
      return;
    }

    const cards = Array.from(document.querySelectorAll('.cards-item'));
    const total = cards.length;
    const peekWidth = window.innerWidth >= 1360 ? 40 : 30;

    cards.forEach((card, i) => {
      card.style.zIndex = String(10 + i);
      if (i <= activeIdx) {
        card.style.transform = 'translateX(0px)';
        card.classList.remove('is-peeking');
      } else {
        const remainingFromRight = total - i;
        let offsetPx = remainingFromRight * peekWidth;
        if (hoveredPeekIdx === i) offsetPx += 16;
        card.style.transform = `translateX(calc(100% - ${offsetPx}px))`;
        card.classList.add('is-peeking');
      }
      const inner = card.querySelector('.cards-item-inner');
      if (inner) {
        const upcomingCount = Math.max(0, total - 1 - activeIdx);
        inner.style.maxWidth = `calc(100% - ${upcomingCount * peekWidth + 24}px)`;
      }
    });
  }

  function setActiveDeckFace(index) {
    const clamped = Math.max(0, Math.min(FACE_ORDER.length - 1, index));
    if (clamped === state.activeDeckIndex && document.querySelector('#stageWatchFrame svg')) {
      layoutDesktopCards(clamped);
      return;
    }
    state.activeDeckIndex = clamped;
    const faceKey = FACE_ORDER[clamped];
    const displayName = (ANALOG_META[faceKey] || DIGITAL_META[faceKey]).name.toUpperCase();

    const counter = document.getElementById('stageCounter');
    if (counter) {
      const pad = (n) => String(n).padStart(2, '0');
      counter.textContent = `${pad(clamped + 1)} / ${pad(FACE_ORDER.length)} — ${displayName}`;
    }

    for (const dot of document.querySelectorAll('.stage-dot')) {
      dot.classList.toggle('is-active', Number(dot.dataset.index) === clamped);
    }

    renderWatchInto(document.getElementById('stageWatchFrame'), faceKey);
    layoutDesktopCards(clamped);
    syncHeaderState();
  }

  function scrollToDeckIndex(index) {
    const clamped = Math.max(0, Math.min(FACE_ORDER.length - 1, index));
    if (window.innerWidth <= 1024) {
      const target = document.getElementById(`card-${FACE_ORDER[clamped]}`);
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    const runway = document.getElementById('deckRunway');
    if (!runway) return;
    const runwayTop = runway.getBoundingClientRect().top + window.scrollY;
    const scrollable = runway.offsetHeight - window.innerHeight;
    const targetY = runwayTop + (scrollable * clamped) / (FACE_ORDER.length - 1);
    window.scrollTo({ top: targetY, behavior: 'smooth' });
  }

  function syncHeaderState() {
    const header = document.getElementById('siteHeader');
    if (!header) return;
    const scrollY = window.scrollY;
    header.classList.toggle('is-collapsed', scrollY > 120);

    if (window.innerWidth > 1024) {
      const runway = document.getElementById('deckRunway');
      const rect = runway ? runway.getBoundingClientRect() : null;
      const inDeck = rect && rect.top <= 48 && rect.bottom >= 100;
      const activeCard = document.querySelector(`.cards-item[data-index="${state.activeDeckIndex}"]`);
      const isDarkCard = activeCard && activeCard.classList.contains('theme-dark');
      header.classList.toggle('is-dark-right', Boolean(inDeck && isDarkCard));
    } else {
      header.classList.remove('is-dark-right');
      const facesSec = document.getElementById('faces');
      const mobNav = document.getElementById('mobileDeckNav');
      if (facesSec && mobNav) {
        const fRect = facesSec.getBoundingClientRect();
        const visible = fRect.top < window.innerHeight * 0.75 && fRect.bottom > window.innerHeight * 0.25;
        mobNav.classList.toggle('is-visible', visible);
      }
    }
  }

  function onScrollDeck() {
    syncHeaderState();
    if (window.innerWidth <= 1024) return;
    const runway = document.getElementById('deckRunway');
    if (!runway) return;
    const rect = runway.getBoundingClientRect();
    const scrollable = runway.offsetHeight - window.innerHeight;
    if (scrollable <= 0) return;
    const progress = Math.max(0, Math.min(1, -rect.top / scrollable));
    const idx = Math.min(FACE_ORDER.length - 1, Math.round(progress * (FACE_ORDER.length - 1)));
    if (idx !== state.activeDeckIndex) {
      setActiveDeckFace(idx);
    }
  }

  // =========================================================================
  // 3D Parallax Tilt (Der Baukasten tactile spatial feel)
  // =========================================================================

  function bindTilt(el) {
    if (!el) return;
    const parent = el.parentElement;
    if (!parent) return;
    parent.addEventListener('mousemove', (e) => {
      if (window.innerWidth <= 1024) return;
      const rect = parent.getBoundingClientRect();
      const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
      const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
      el.style.transform = `rotateY(${(nx * 10).toFixed(2)}deg) rotateX(${(-ny * 10).toFixed(2)}deg) translateZ(8px)`;
    });
    parent.addEventListener('mouseleave', () => {
      el.style.transform = 'rotateY(0deg) rotateX(0deg) translateZ(0px)';
    });
  }

  // =========================================================================
  // Interactive Dial & Colour Customizer Drawer
  // =========================================================================

  function openCustomizer(faceKey) {
    state.customizerFace = faceKey;
    const drawer = document.getElementById('customizerDrawer');
    const titleEl = document.getElementById('custDialogTitle');
    const presetsWrap = document.getElementById('custPresetsWrap');
    const presetsEl = document.getElementById('custPresets');
    const textFieldsEl = document.getElementById('custTextFields');
    const colorWrap = document.getElementById('custColorsWrap');
    const colorFieldsEl = document.getElementById('custColorFields');

    const isAnalog = Boolean(ANALOG_META[faceKey]);
    const meta = isAnalog ? ANALOG_META[faceKey] : DIGITAL_META[faceKey];
    titleEl.textContent = meta.name;

    renderWatchInto(document.getElementById('custWatchFrame'), faceKey);

    // Presets
    presetsEl.innerHTML = '';
    if (isAnalog && meta.presets) {
      presetsWrap.style.display = '';
      for (const preset of meta.presets) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'cust-preset-btn';
        btn.textContent = preset.name;
        btn.addEventListener('click', () => {
          for (const sec of DATA.analog[faceKey].sections) {
            state.colors[faceKey][sec.key] = preset.colors[sec.key] || sec.defaultColor;
          }
          // Update picker inputs
          for (const inp of colorFieldsEl.querySelectorAll('input[type="color"]')) {
            inp.value = state.colors[faceKey][inp.dataset.sec];
          }
          refreshFaceInstances(faceKey);
        });
        presetsEl.appendChild(btn);
      }
    } else {
      presetsWrap.style.display = 'none';
    }

    // Dial Text Fields
    textFieldsEl.innerHTML = '';
    for (const t of meta.texts) {
      const wrap = document.createElement('div');
      wrap.className = 'cust-field';
      const lbl = document.createElement('label');
      const id = `cust-txt-${faceKey}-${t.key}`;
      lbl.setAttribute('for', id);
      lbl.textContent = t.label;
      const inp = document.createElement('input');
      inp.id = id;
      inp.type = 'text';
      inp.className = 'cust-input';
      // While the upper text is empty, the face prints its city there: shown as the field's hint
      inp.placeholder = (t.key === 'brand' && zoneBrand(faceKey)) || t.defaultVal || 'Empty by default';
      inp.value = state.texts[faceKey][t.key] || '';
      inp.maxLength = 22;
      inp.addEventListener('input', () => {
        state.texts[faceKey][t.key] = inp.value;
        refreshFaceInstances(faceKey);
      });
      wrap.appendChild(lbl);
      wrap.appendChild(inp);
      textFieldsEl.appendChild(wrap);
    }

    // The time zone, by city
    const zoneEl = document.getElementById('custZone');
    zoneEl.innerHTML = '';
    zoneEl.appendChild(zoneControl(faceKey));

    // Switches, such as Circuit's upside-down badge letter
    const togglesEl = document.getElementById('custToggles');
    togglesEl.innerHTML = '';
    for (const t of faceToggles(faceKey)) {
      if (t.options) {
        togglesEl.appendChild(choiceControl(faceKey, t));
        continue;
      }
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'stage-sweep-toggle';
      const show = () => {
        const on = Boolean(state.toggles[faceKey][t.key]);
        btn.classList.toggle('is-sweep', on);
        btn.setAttribute('aria-pressed', String(on));
        btn.textContent = `${t.label}: ${on ? 'on' : 'off'}`;
      };
      btn.addEventListener('click', () => {
        state.toggles[faceKey][t.key] = !state.toggles[faceKey][t.key];
        show();
        refreshFaceInstances(faceKey);
      });
      show();
      togglesEl.appendChild(btn);
    }

    // Color Pickers (Analog only)
    colorFieldsEl.innerHTML = '';
    if (isAnalog) {
      colorWrap.style.display = '';
      for (const sec of DATA.analog[faceKey].sections) {
        const row = document.createElement('div');
        row.className = 'cust-color-row';
        const lbl = document.createElement('label');
        const id = `cust-col-${faceKey}-${sec.key}`;
        lbl.setAttribute('for', id);
        lbl.className = 'cust-color-label';
        lbl.textContent = sec.label;

        const inp = document.createElement('input');
        inp.id = id;
        inp.type = 'color';
        inp.className = 'cust-color-input';
        inp.dataset.sec = sec.key;
        inp.value = state.colors[faceKey][sec.key] || sec.defaultColor;
        inp.addEventListener('input', () => {
          state.colors[faceKey][sec.key] = inp.value;
          refreshFaceInstances(faceKey);
        });
        row.appendChild(lbl);
        row.appendChild(inp);
        colorFieldsEl.appendChild(row);
      }
    } else {
      colorWrap.style.display = 'none';
    }

    drawer.classList.add('is-open');
    drawer.setAttribute('aria-hidden', 'false');
    document.getElementById('customizerCloseBtn').focus();
  }

  // A setting with a few values, such as World Time's backlight: its name and a button for each value
  function choiceControl(faceKey, t) {
    const group = document.createElement('div');
    group.className = 'cust-choice';
    group.setAttribute('role', 'group');
    const name = document.createElement('span');
    name.className = 'cust-choice-label';
    name.id = `cust-choice-${faceKey}-${t.key}`;
    name.textContent = t.label;
    group.setAttribute('aria-labelledby', name.id);
    group.appendChild(name);
    const buttons = t.options.map(([value, label]) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'stage-sweep-toggle';
      btn.dataset.value = value;
      btn.textContent = label;
      btn.addEventListener('click', () => {
        state.toggles[faceKey][t.key] = value;
        show();
        refreshFaceInstances(faceKey);
      });
      group.appendChild(btn);
      return btn;
    });
    const show = () => {
      for (const btn of buttons) {
        const on = state.toggles[faceKey][t.key] === btn.dataset.value;
        btn.classList.toggle('is-sweep', on);
        btn.setAttribute('aria-pressed', String(on));
      }
    };
    show();
    return group;
  }

  // The face's time zone: the visitor's own, UTC or a city, picked from a list that the field above it searches
  // (FaceActivity's time zone chooser). The upper text's hint follows it.
  let zonePickers = 0;
  function zoneControl(faceKey) {
    const wrap = document.createElement('div');
    wrap.className = 'cust-field cust-zone';
    const n = ++zonePickers;
    const inp = document.createElement('input');
    Object.assign(inp, { id: `cust-zone-input-${n}`, type: 'text', className: 'cust-input cust-zone-input', autocomplete: 'off', spellcheck: false });
    inp.placeholder = 'Search for a city';
    inp.setAttribute('aria-labelledby', 'custZoneTitle');   // the group's title, "Time Zone"
    inp.setAttribute('role', 'combobox');
    inp.setAttribute('aria-autocomplete', 'list');
    inp.setAttribute('aria-expanded', 'false');
    inp.setAttribute('aria-controls', `cust-zone-list-${n}`);
    const list = document.createElement('ul');
    list.id = `cust-zone-list-${n}`;
    list.className = 'cust-zone-list';
    list.setAttribute('role', 'listbox');
    list.setAttribute('aria-label', 'Time zones');
    list.hidden = true;
    const none = document.createElement('li');
    none.className = 'cust-zone-none';
    none.textContent = 'No city found';
    const box = document.createElement('div');
    box.className = 'cust-zone-box';
    box.append(inp, list);
    wrap.appendChild(box);

    const current = () => state.zones[faceKey] || '';
    const labelOf = (id) => (id ? zoneLabel(id) : 'Your time zone');
    const fold = (text) => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    let options = null;   // [li, words to search], made when the list first opens
    let shown = [];
    let active = -1;

    const build = () => {
      const own = `(${zoneCity(ownZoneId)}, ${offsetLabel(zoneOffset('', Date.now()))})`;
      options = ['', ...zoneChoiceList()].map((id, i) => {
        const li = document.createElement('li');
        li.id = `cust-zone-${n}-${i}`;
        li.className = 'cust-zone-option';
        li.setAttribute('role', 'option');
        li.dataset.zone = id;
        const name = document.createElement('span');
        const detail = document.createElement('span');
        detail.className = 'cust-zone-offset';
        if (!id) {
          name.textContent = 'Your time zone';
          detail.textContent = own;
        } else {
          const city = zoneCity(id);
          const offset = offsetLabel(zoneOffset(id, Date.now()));
          name.textContent = city === 'UTC' ? offset : city;
          if (city !== 'UTC') detail.textContent = `(${offset})`;
        }
        li.append(name, ...(detail.textContent ? ['  ', detail] : []));
        li.addEventListener('mousedown', (e) => {
          e.preventDefault();   // keep the field's focus until the choice is made
          choose(id);
        });
        list.appendChild(li);
        return [li, fold(`${li.textContent} ${id.replace(/[_/]/g, ' ')}`)];
      });
      list.appendChild(none);
    };

    const setActive = (i) => {
      if (active >= 0 && shown[active]) shown[active].classList.remove('is-active');
      active = shown.length ? Math.max(0, Math.min(shown.length - 1, i)) : -1;
      if (active < 0) {
        inp.removeAttribute('aria-activedescendant');
        return;
      }
      shown[active].classList.add('is-active');
      inp.setAttribute('aria-activedescendant', shown[active].id);
      shown[active].scrollIntoView({ block: 'nearest' });
    };

    // Shows the zones whose city, offset or id has every word typed; all of them for an empty search
    const open = (query) => {
      if (!options) build();
      const words = fold(query).split(/\s+/).filter(Boolean);
      shown = [];
      for (const [li, text] of options) {
        const match = words.every((w) => text.includes(w));
        li.hidden = !match;
        const selected = li.dataset.zone === current();
        li.classList.toggle('is-selected', selected);
        li.setAttribute('aria-selected', String(selected));
        li.classList.remove('is-active');
        if (match) shown.push(li);
      }
      none.hidden = shown.length > 0;
      list.hidden = false;
      inp.setAttribute('aria-expanded', 'true');
      active = -1;
      const at = words.length ? 0 : shown.findIndex((li) => li.dataset.zone === current());
      if (words.length) list.scrollTop = 0;
      setActive(at);
      if (!words.length && shown[at]) list.scrollTop = shown[at].offsetTop - list.clientHeight / 2 + shown[at].offsetHeight / 2;
    };

    const close = () => {
      list.hidden = true;
      inp.setAttribute('aria-expanded', 'false');
      inp.removeAttribute('aria-activedescendant');
      inp.value = labelOf(current());
    };

    const choose = (id) => {
      state.zones[faceKey] = id;
      close();
      const brand = document.getElementById(`cust-txt-${faceKey}-brand`);
      const slot = (ANALOG_META[faceKey] || DIGITAL_META[faceKey]).texts.find((t) => t.key === 'brand');
      if (brand && slot) brand.placeholder = zoneBrand(faceKey) || slot.defaultVal || 'Empty by default';
      refreshFaceInstances(faceKey);
    };

    inp.value = labelOf(current());
    inp.addEventListener('focus', () => {
      inp.select();
      open('');
    });
    inp.addEventListener('click', () => {
      if (list.hidden) open('');
    });
    inp.addEventListener('input', () => open(inp.value));
    inp.addEventListener('blur', close);
    inp.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (list.hidden) open('');
        else setActive(active + (e.key === 'ArrowDown' ? 1 : -1));
      } else if (e.key === 'Enter' && !list.hidden) {
        e.preventDefault();
        if (shown[active]) choose(shown[active].dataset.zone);
      } else if (e.key === 'Escape' && !list.hidden) {
        e.stopPropagation();   // closes the list, not the customiser
        close();
        inp.select();
      }
    });
    return wrap;
  }

  function closeCustomizer() {
    const drawer = document.getElementById('customizerDrawer');
    drawer.classList.remove('is-open');
    drawer.setAttribute('aria-hidden', 'true');
    state.customizerFace = null;
  }

  function resetCurrentCustomFace() {
    const faceKey = state.customizerFace;
    if (!faceKey) return;
    if (ANALOG_META[faceKey]) {
      for (const sec of DATA.analog[faceKey].sections) {
        state.colors[faceKey][sec.key] = sec.defaultColor;
      }
      for (const t of ANALOG_META[faceKey].texts) {
        state.texts[faceKey][t.key] = t.defaultVal;
      }
    } else if (DIGITAL_META[faceKey]) {
      for (const t of DIGITAL_META[faceKey].texts) {
        state.texts[faceKey][t.key] = t.defaultVal;
      }
    }
    refreshFaceInstances(faceKey);
    openCustomizer(faceKey);
  }

  // =========================================================================
  // Initialization
  // =========================================================================

  function init() {
    initDefaultState();

    // Render Hero Watch
    renderWatchInto(document.getElementById('heroWatchFrame'), state.heroFace);

    // Render Stage Watch (Diver by default)
    renderWatchInto(document.getElementById('stageWatchFrame'), FACE_ORDER[0]);
    layoutDesktopCards(0);

    // Render Mobile Card Watches
    for (const mf of document.querySelectorAll('.js-mobile-watch')) {
      renderWatchInto(mf, mf.dataset.face);
    }

    // A backlight on Auto follows the device's dark mode as it changes; the lit picture is fetched ahead
    darkScheme?.addEventListener?.('change', () => {
      for (const key of Object.keys(DIGITAL_META)) {
        if (state.toggles[key]?.backlight === 'auto') refreshFaceInstances(key);
      }
    });
    for (const d of Object.values(DATA.digital)) {
      if (d.lit?.image) new Image().src = d.lit.image;
    }

    // Lettering is fitted by its width, which needs the fonts: draw the digital faces again once they're in
    document.fonts?.ready.then(() => Object.keys(DIGITAL_META).forEach(refreshFaceInstances));

    // Hero face selector pills
    for (const pill of document.querySelectorAll('#heroWatchPills .hero-pill')) {
      pill.addEventListener('click', () => {
        state.heroFace = pill.dataset.face;
        for (const p of document.querySelectorAll('#heroWatchPills .hero-pill')) {
          const active = p === pill;
          p.classList.toggle('is-active', active);
          p.setAttribute('aria-selected', String(active));
        }
        renderWatchInto(document.getElementById('heroWatchFrame'), state.heroFace);
      });
    }

    document.getElementById('heroCustomizeBtn')?.addEventListener('click', () => {
      openCustomizer(state.heroFace);
    });

    // Stage dots & arrows
    for (const dot of document.querySelectorAll('.stage-dot')) {
      dot.addEventListener('click', () => scrollToDeckIndex(Number(dot.dataset.index)));
    }
    document.getElementById('prevFaceBtn')?.addEventListener('click', () => {
      scrollToDeckIndex(state.activeDeckIndex - 1);
    });
    document.getElementById('nextFaceBtn')?.addEventListener('click', () => {
      scrollToDeckIndex(state.activeDeckIndex + 1);
    });

    // Peeking card tabs (click & hover nudge)
    for (const card of document.querySelectorAll('.cards-item')) {
      const idx = Number(card.dataset.index);
      const tabBtn = card.querySelector('.card-tab-trigger');
      tabBtn?.addEventListener('click', (e) => {
        e.stopPropagation();
        scrollToDeckIndex(idx);
      });
      card.addEventListener('click', () => {
        if (card.classList.contains('is-peeking')) scrollToDeckIndex(idx);
      });
      card.addEventListener('mouseenter', () => {
        if (card.classList.contains('is-peeking')) layoutDesktopCards(state.activeDeckIndex, idx);
      });
      card.addEventListener('mouseleave', () => {
        if (card.classList.contains('is-peeking')) layoutDesktopCards(state.activeDeckIndex, -1);
      });
    }

    // Customizer triggers
    for (const btn of document.querySelectorAll('.js-open-customizer')) {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        openCustomizer(btn.dataset.face);
      });
    }
    document.getElementById('customizerCloseBtn')?.addEventListener('click', closeCustomizer);
    document.getElementById('customizerBackdrop')?.addEventListener('click', closeCustomizer);
    document.getElementById('custResetBtn')?.addEventListener('click', resetCurrentCustomFace);

    // Mobile bottom bar
    const mobileNavBtns = document.querySelectorAll('#mobileDeckNav .cards-mobile-nav__item');
    for (const btn of mobileNavBtns) {
      btn.addEventListener('click', () => {
        const target = document.getElementById(btn.dataset.target);
        target?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    }
    if ('IntersectionObserver' in window) {
      const obs = new IntersectionObserver((entries) => {
        if (window.innerWidth > 1024) return;
        for (const entry of entries) {
          if (entry.isIntersecting) {
            const id = entry.target.id;
            for (const b of mobileNavBtns) {
              b.classList.toggle('is-active', b.dataset.target === id);
            }
          }
        }
      }, { threshold: 0.45 });
      for (const c of document.querySelectorAll('.cards-item')) obs.observe(c);
    }

    // Keyboard shortcuts
    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && state.customizerFace) {
        closeCustomizer();
      } else if (!state.customizerFace && window.innerWidth > 1024) {
        const runway = document.getElementById('deckRunway');
        const rect = runway?.getBoundingClientRect();
        if (rect && rect.top < window.innerHeight * 0.5 && rect.bottom > window.innerHeight * 0.5) {
          if (e.key === 'ArrowRight') scrollToDeckIndex(state.activeDeckIndex + 1);
          if (e.key === 'ArrowLeft') scrollToDeckIndex(state.activeDeckIndex - 1);
        }
      }
    });

    // 3D Tilt
    bindTilt(document.getElementById('heroWatchTilt'));
    bindTilt(document.getElementById('stageWatchTilt'));

    // Scroll & resize listeners
    window.addEventListener('scroll', onScrollDeck, { passive: true });
    window.addEventListener('resize', () => {
      layoutDesktopCards(state.activeDeckIndex);
      syncHeaderState();
    });
    syncHeaderState();

    // Live animation loop
    const tickLoop = () => {
      updateAllMountedWatches();
      requestAnimationFrame(tickLoop);
    };
    requestAnimationFrame(tickLoop);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
