(() => {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const DATA = window.WRISTLESS_SVG_DATA || { analog: {}, digital: {} };

  const FACE_ORDER = ['diver', 'world', 'octagon', 'sports', 'databank', 'roman', 'solar', 'duo', 'moon'];

  // The only face with an automatic's sweep, as in the app
  const SWEEP_FACE = 'sports';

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
      name: '5Sports',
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
  };

  const DIGITAL_META = {
    world: {
      name: 'World Time',
      texts: [
        { key: 'top', label: 'Top of case', defaultVal: 'WORLD TIME', x: 289, y: 173.5, size: 17.5, font: 'ArchivoExpandedBold', fill: '#17181a', sx: 1, spacing: 1.4 },
        { key: 'brand', label: 'Upper text', defaultVal: '', x: 368.5, y: 265, size: 22, font: 'ArchivoExpandedBold', fill: '#e8e9ea', sx: 0.84, spacing: 0 },
        { key: 'alarms', label: 'Above the dial', defaultVal: '5ALARMS', x: 217.5, y: 261, size: 15, font: 'ArchivoExpandedSemibold', fill: '#e8e9ea', sx: 0.96, spacing: 0 },
        { key: 'wr', label: 'Below the dial', defaultVal: 'WR100M', x: 198, y: 459, size: 14.5, font: 'ArchivoExpandedSemibold', fill: '#e8e9ea', sx: 1, spacing: 0 },
        { key: 'battery', label: 'Below the display', defaultVal: '10YEAR BATTERY', x: 285, y: 592, size: 17.5, font: 'ArchivoExpandedSemibold', fill: '#e8e9ea', sx: 0.76, spacing: 0 },
        { key: 'bottom', label: 'Bottom of case', defaultVal: 'ILLUMINATOR', x: 290, y: 677.5, size: 19, font: 'ArchivoExpandedBold', fill: '#17181a', sx: 0.97, spacing: 0 },
      ],
    },
    databank: {
      name: 'Data Bank',
      texts: [
        { key: 'top', label: 'Top of case', defaultVal: 'ILLUMINATOR', x: 485, y: 210, size: 30, font: 'ArchivoExpandedBold', fill: '#f3f5f6', stroke: '#353b41', strokeW: 1.4, sx: 1, spacing: 4, skew: -12 },
        { key: 'brand', label: 'Upper text', defaultVal: '', x: 315, y: 298.5, size: 30, font: 'ArchivoExpandedBold', fill: '#e2e6e6', sx: 1, spacing: 0, skew: 0 },
        { key: 'wr', label: 'Above display, right', defaultVal: 'WATER RESIST', x: 606, y: 297.5, size: 19, font: 'ArchivoExpandedSemibold', fill: '#e2e6e6', sx: 0.97, spacing: 0.6, skew: 0 },
        { key: 'left', label: 'Above display, left', defaultVal: 'MULTI LINGUAL', x: 357, y: 340, size: 16.5, font: 'ArchivoExpandedSemibold', fill: '#111315', sx: 1, spacing: 0.5, skew: -11 },
        { key: 'right', label: 'Above display, large', defaultVal: 'DATA BANK', x: 590, y: 338, size: 24, font: 'ArchivoExpandedBold', fill: '#111315', sx: 0.92, spacing: 0, skew: -11 },
        { key: 'battery', label: 'Bottom of case', defaultVal: '10 YEAR BATTERY', x: 470, y: 842, size: 24, font: 'ArchivoExpandedSemibold', fill: '#f3f5f6', stroke: '#353b41', strokeW: 1.1, sx: 1, spacing: 2, skew: 0 },
      ],
    },
  };

  // 5x5 dot-matrix letters matching DataBankGeometry.java
  const DOT_ROWS = {
    A: [0b01110, 0b10001, 0b11111, 0b10001, 0b10001],
    D: [0b11110, 0b10001, 0b10001, 0b10001, 0b11110],
    E: [0b11111, 0b10000, 0b11110, 0b10000, 0b11111],
    F: [0b11111, 0b10000, 0b11110, 0b10000, 0b10000],
    H: [0b10001, 0b10001, 0b11111, 0b10001, 0b10001],
    I: [0b01110, 0b00100, 0b00100, 0b00100, 0b01110],
    M: [0b10001, 0b11011, 0b10101, 0b10001, 0b10001],
    N: [0b10001, 0b11001, 0b10101, 0b10011, 0b10001],
    O: [0b01110, 0b10001, 0b10001, 0b10001, 0b01110],
    R: [0b11110, 0b10001, 0b11110, 0b10010, 0b10001],
    S: [0b01111, 0b10000, 0b01110, 0b00001, 0b11110],
    T: [0b11111, 0b00100, 0b00100, 0b00100, 0b00100],
    U: [0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    W: [0b10001, 0b10001, 0b10101, 0b11011, 0b10001],
  };

  // Approximate lon/lat lookup for major tz prefixes/cities so World Time marks the user's zone cleanly
  const ZONE_COORDS = {
    Kolkata: [88.36, 22.57], Mumbai: [72.88, 19.07], Delhi: [77.21, 28.61],
    Tokyo: [139.69, 35.69], Seoul: [126.98, 37.57], Singapore: [103.82, 1.35],
    Hong_Kong: [114.17, 22.32], Shanghai: [121.47, 31.23], Taipei: [121.56, 25.03],
    Bangkok: [100.50, 13.75], Dubai: [55.27, 25.20], Riyadh: [46.68, 24.71],
    London: [-0.13, 51.51], Paris: [2.35, 48.86], Berlin: [13.40, 52.52],
    Zurich: [8.54, 47.37], Rome: [12.50, 41.90], Madrid: [-3.70, 40.42],
    New_York: [-74.01, 40.71], Chicago: [-87.63, 41.88], Denver: [-104.99, 39.74],
    Los_Angeles: [-118.24, 34.05], Toronto: [-79.38, 43.65], Vancouver: [-123.12, 49.28],
    Sao_Paulo: [-46.63, -23.55], Buenos_Aires: [-58.38, -34.60], Mexico_City: [-99.13, 19.43],
    Sydney: [151.21, -33.87], Melbourne: [144.96, -37.81], Auckland: [174.76, -36.85],
    Cairo: [31.24, 30.04], Johannesburg: [28.05, -26.20], Nairobi: [36.82, -1.29],
    UTC: [0, 51.48],
  };

  // App state per face
  const state = {
    heroFace: 'diver',
    activeDeckIndex: 0,
    sweepMode: true, // 5Sports' Smooth seconds: 6Hz vs 1Hz
    customizerFace: null,
    colors: {}, // faceKey -> { sectionKey: '#rrggbb' }
    texts: {},  // faceKey -> { textKey: 'value' }
  };

  function initDefaultState() {
    for (const key of Object.keys(ANALOG_META)) {
      state.colors[key] = {};
      for (const sec of (DATA.analog[key]?.sections || [])) {
        state.colors[key][sec.key] = sec.defaultColor;
      }
      state.texts[key] = {};
      for (const t of ANALOG_META[key].texts) {
        state.texts[key][t.key] = t.defaultVal;
      }
    }
    for (const key of Object.keys(DIGITAL_META)) {
      state.texts[key] = {};
      for (const t of DIGITAL_META[key].texts) {
        state.texts[key][t.key] = t.defaultVal;
      }
    }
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

  // Degrees the moon disc is turned from full moon: half a turn per lunar month (MoonFace.moonAngle)
  function moonAngle(moon, date) {
    const noon = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 12).getTime() / 86400000;
    const months = (noon - moon.newMoon) / moon.month;
    return (months - Math.floor(months) - 0.5) * 180;
  }

  // Each copy of the Moon face needs its own clip path id
  let moonWindows = 0;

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
      dateText.textContent = String(new Date().getDate());
      svg.appendChild(dateText);
    }

    // Dot-matrix day and date, and the letters on the minute ring (Solar)
    if (faceData.lcd) svg.appendChild(createSvgEl('path', { fill: faceData.lcd.ink, 'data-role': 'dot-lcd' }));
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
      });
      el.textContent = state.texts[faceKey][t.key] || '';
      svg.appendChild(el);
    }

    // Hands: GMT (if 5Sports), Hour, Minute, Second, Cap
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

  // The day in two letters and the day of the month, in dots (SolarFace.showDate)
  function drawDotLcd(path, lcd, text) {
    if (path.dataset.text === text) return;
    path.dataset.text = text;
    let d = '';
    [...text].forEach((ch, i) => {
      (lcd.chars[ch] || []).forEach((row, r) => {
        for (let c = 0; c < 5; c++) {
          if (row & (1 << (4 - c))) {
            const x = (200 + lcd.x[i] + c * lcd.pitch[0]).toFixed(2);
            const y = (200 + lcd.y + r * lcd.pitch[1]).toFixed(2);
            d += `M${x},${y}h${lcd.dot[0]}v${lcd.dot[1]}h${-lcd.dot[0]}z`;
          }
        }
      });
    });
    path.setAttribute('d', d);
  }

  function getZoneInfo() {
    let tz = 'UTC';
    try {
      tz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';
    } catch (_) {}
    const parts = tz.split('/');
    const rawCity = parts[parts.length - 1] || 'UTC';
    const cityDisplay = rawCity.replace(/_/g, ' ').toUpperCase();
    const coords = ZONE_COORDS[rawCity] || null;
    const now = new Date();
    const offsetMin = -now.getTimezoneOffset();
    const sign = offsetMin >= 0 ? '+' : '-';
    const absM = Math.abs(offsetMin);
    const oh = Math.floor(absM / 60);
    const om = absM % 60;
    const utcLabel = om === 0 ? `UTC${sign}${oh}` : `UTC${sign}${oh}:${String(om).padStart(2, '0')}`;
    const jan = new Date(now.getFullYear(), 0, 1).getTimezoneOffset();
    const jul = new Date(now.getFullYear(), 6, 1).getTimezoneOffset();
    const isDst = now.getTimezoneOffset() < Math.max(jan, jul);
    return { tz, cityDisplay, coords, offsetHours: offsetMin / 60, utcLabel, isDst };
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

  function renderWorldWatch(container) {
    const d = DATA.digital.world;
    if (!d) return;
    const zone = getZoneInfo();

    const svg = createSvgEl('svg', {
      viewBox: d.viewBox,
      'data-watch-face': 'world',
      role: 'img',
      'aria-label': 'World Time live digital watch face',
    });

    const defs = createSvgEl('defs');
    const centerLon = Math.max(-165, Math.min(165, zone.offsetHours * 15));
    const bandX = (372 + (centerLon - 7.5) * 0.4).toFixed(2);
    const bandW = (15 * 0.4).toFixed(2);
    defs.innerHTML =
      d.defs +
      '<clipPath id="worldMapClip"><rect x="304" y="339" width="139" height="77" rx="6"/></clipPath>' +
      `<clipPath id="worldBandClip"><rect x="${bandX}" y="339" width="${bandW}" height="77"/></clipPath>`;
    svg.appendChild(defs);

    // Base face
    const baseG = createSvgEl('g');
    baseG.innerHTML = d.face;
    svg.appendChild(baseG);

    // Untranslated overlay group (world_face has translate(-5, -125))
    const overlayG = createSvgEl('g', { transform: 'translate(-5,-125)' });

    // World map with land + active zone darkened land + city marker
    const mapG = createSvgEl('g', { 'clip-path': 'url(#worldMapClip)' });
    const landG = createSvgEl('g', {
      transform: 'translate(300,330.4) scale(0.4,0.64)',
    });
    landG.innerHTML = d.land;
    for (const lp of landG.querySelectorAll('path')) {
      lp.setAttribute('fill', '#80867f');
    }
    mapG.appendChild(landG);

    const bandG = createSvgEl('g', { 'clip-path': 'url(#worldBandClip)' });
    const bandLandG = createSvgEl('g', {
      transform: 'translate(300,330.4) scale(0.4,0.64)',
    });
    bandLandG.innerHTML = d.land;
    for (const lp of bandLandG.querySelectorAll('path')) {
      lp.setAttribute('fill', '#1f2124');
    }
    bandG.appendChild(bandLandG);
    mapG.appendChild(bandG);

    // City dot
    const [lon, lat] = zone.coords || [centerLon, 22];
    const dotX = Math.max(307, Math.min(440, 372 + lon * 0.4));
    const dotY = Math.max(342, Math.min(413, 388 - lat * 0.64));
    mapG.appendChild(createSvgEl('rect', {
      x: (dotX - 2.4).toFixed(1),
      y: (dotY - 2.4).toFixed(1),
      width: 4.8,
      height: 4.8,
      fill: '#1f2124',
    }));
    mapG.appendChild(createSvgEl('rect', {
      x: (dotX - 1.1).toFixed(1),
      y: (dotY - 1.1).toFixed(1),
      width: 2.2,
      height: 2.2,
      fill: '#b9bcb0',
    }));
    overlayG.appendChild(mapG);

    // City (top half) & offset (bottom half) above/below the divider line at y=303
    const cityNameEl = createSvgEl('text', {
      x: 372,
      y: 295.5,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'MichromaDial',
      'font-size': '8.2',
      fill: '#1f2124',
      'data-role': 'world-city',
    });
    cityNameEl.textContent = zone.cityDisplay.length > 13 ? zone.cityDisplay.slice(0, 13) : zone.cityDisplay;
    overlayG.appendChild(cityNameEl);

    const cityOffsetEl = createSvgEl('text', {
      x: 372,
      y: 310.5,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'MichromaDial',
      'font-size': '8.0',
      fill: '#1f2124',
      'data-role': 'world-offset',
    });
    cityOffsetEl.textContent = zone.utcLabel;
    overlayG.appendChild(cityOffsetEl);

    // Small LCD Analog dial at (200, 357.5), viewport 120x120 -> translate(140, 297.5)
    const smallDial = createSvgEl('g', { transform: 'translate(140,297.5)' });
    for (const hName of ['hour', 'minute', 'second']) {
      const hg = createSvgEl('g', { 'data-world-hand': hName });
      hg.innerHTML = d.dialHands[hName];
      smallDial.appendChild(hg);
    }
    overlayG.appendChild(smallDial);

    // Day & Date row (squeezed to match WorldGeometry.DAY_SQUEEZE & DATE_SQUEEZE)
    const dayText = createSvgEl('text', {
      x: 325,
      y: 455.5,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCD',
      'font-size': '28',
      fill: '#1f2124',
      'data-role': 'world-day',
      transform: 'translate(325,0) scale(0.84,1) translate(-325,0)',
    });
    overlayG.appendChild(dayText);

    const dateText = createSvgEl('text', {
      x: 404,
      y: 455.5,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCD',
      'font-size': '26',
      fill: '#1f2124',
      'data-role': 'world-date',
      transform: 'translate(404,0) scale(0.68,1) translate(-404,0)',
    });
    overlayG.appendChild(dateText);

    // PM badge
    const pmText = createSvgEl('text', {
      x: 158,
      y: 505,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'ArchivoExpandedBold',
      'font-size': '11.5',
      fill: '#1f2124',
      'data-role': 'world-pm',
    });
    overlayG.appendChild(pmText);

    // Main LCD HH:MM
    const timeText = createSvgEl('text', {
      x: 254,
      y: 526,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCDBold',
      'font-size': '70',
      'letter-spacing': '2',
      fill: '#1f2124',
      'data-role': 'world-time',
    });
    overlayG.appendChild(timeText);

    // Seconds box (370..436, 504..563)
    const secText = createSvgEl('text', {
      x: 403,
      y: 534,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCDBold',
      'font-size': '44',
      fill: '#1f2124',
      'data-role': 'world-sec',
    });
    overlayG.appendChild(secText);

    // Editable case & dial labels
    for (const t of DIGITAL_META.world.texts) {
      const tel = createSvgEl('text', {
        x: t.x,
        y: t.y,
        'text-anchor': 'middle',
        'dominant-baseline': 'central',
        'font-family': t.font,
        'font-size': t.size,
        fill: t.fill,
        'data-text-key': t.key,
        transform: t.sx !== 1 ? `translate(${t.x},0) scale(${t.sx},1) translate(${-t.x},0)` : '',
      });
      if (t.spacing) tel.setAttribute('letter-spacing', t.spacing);
      tel.textContent = state.texts.world[t.key] || '';
      overlayG.appendChild(tel);
    }

    svg.appendChild(overlayG);
    ownIds(svg);
    container.innerHTML = '';
    container.appendChild(svg);
  }

  function renderDataBankWatch(container) {
    const d = DATA.digital.databank;
    if (!d) return;

    const svg = createSvgEl('svg', {
      viewBox: d.viewBox,
      'data-watch-face': 'databank',
      role: 'img',
      'aria-label': 'Data Bank live digital watch face',
    });

    const defs = createSvgEl('defs');
    defs.innerHTML = d.defs;
    svg.appendChild(defs);

    const baseG = createSvgEl('g');
    baseG.innerHTML = d.face;
    svg.appendChild(baseG);

    // Untranslated overlay (databank_face has translate(0, -140))
    const overlayG = createSvgEl('g', { transform: 'translate(0,-140)' });

    // 5x5 dot-matrix day container
    const dotG = createSvgEl('g', { 'data-role': 'db-dots' });
    overlayG.appendChild(dotG);

    // DST badge
    const dstText = createSvgEl('text', {
      x: 648,
      y: 447,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'ArchivoExpandedBold',
      'font-size': '14',
      fill: '#161a1c',
      'data-role': 'db-dst',
    });
    overlayG.appendChild(dstText);

    // P (PM) indicator (DataBankGeometry.PM_SQUEEZE = 0.49)
    const pmText = createSvgEl('text', {
      x: 272,
      y: 572,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCDUprightBold',
      'font-size': '104',
      fill: '#161a1c',
      'data-role': 'db-pm',
      transform: 'translate(272,0) scale(0.49,1) translate(-272,0)',
    });
    overlayG.appendChild(pmText);

    // Main HH:MM (DataBankGeometry.TIME_SQUEEZE = 0.58)
    const timeText = createSvgEl('text', {
      x: 442,
      y: 562,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCDUprightBold',
      'font-size': '146',
      'letter-spacing': '6',
      fill: '#161a1c',
      'data-role': 'db-time',
      transform: 'translate(442,0) scale(0.58,1) translate(-442,0)',
    });
    overlayG.appendChild(timeText);

    // Seconds box (596..702, 516..639)
    const secText = createSvgEl('text', {
      x: 649,
      y: 578,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCDUprightBold',
      'font-size': '114',
      fill: '#161a1c',
      'data-role': 'db-sec',
      transform: 'translate(649,0) scale(0.60,1) translate(-649,0)',
    });
    overlayG.appendChild(secText);

    // Date (YYYY MM-DD)
    const dateText = createSvgEl('text', {
      x: 486,
      y: 688,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      'font-family': 'DialLCDUpright',
      'font-size': '50',
      'letter-spacing': '2',
      fill: '#161a1c',
      'data-role': 'db-date',
      transform: 'translate(486,0) scale(0.88,1) translate(-486,0)',
    });
    overlayG.appendChild(dateText);

    // Editable case & plate texts
    for (const t of DIGITAL_META.databank.texts) {
      const attrs = {
        x: t.x,
        y: t.y,
        'text-anchor': 'middle',
        'dominant-baseline': 'central',
        'font-family': t.font,
        'font-size': t.size,
        fill: t.fill,
        'data-text-key': t.key,
      };
      const transforms = [];
      if (t.skew) transforms.push(`translate(${t.x},${t.y}) skewX(${t.skew}) translate(${-t.x},${-t.y})`);
      if (t.sx && t.sx !== 1) transforms.push(`translate(${t.x},0) scale(${t.sx},1) translate(${-t.x},0)`);
      if (transforms.length) attrs.transform = transforms.join(' ');
      if (t.stroke) {
        attrs.stroke = t.stroke;
        attrs['stroke-width'] = t.strokeW;
        attrs['paint-order'] = 'stroke';
      }
      if (t.spacing) attrs['letter-spacing'] = t.spacing;
      const tel = createSvgEl('text', attrs);
      tel.textContent = state.texts.databank[t.key] || '';
      overlayG.appendChild(tel);
    }

    svg.appendChild(overlayG);
    ownIds(svg);
    container.innerHTML = '';
    container.appendChild(svg);
  }

  function renderWatchInto(container, faceKey) {
    if (!container) return;
    if (faceKey === 'world') renderWorldWatch(container);
    else if (faceKey === 'databank') renderDataBankWatch(container);
    else renderAnalogWatch(container, faceKey);
    updateSingleWatchTime(container.querySelector('svg'));
  }

  // Update dot-matrix 3-letter day for Data Bank
  let lastDotDay = '';
  function updateDataBankDots(dotG, dayStr) {
    if (dotG.dataset.day === dayStr) return;
    dotG.dataset.day = dayStr;
    const x0 = 325;
    const y0 = 390;
    const pitchX = 18.8;
    const pitchY = 13.1;
    const dotW = 16.2;
    const dotH = 10.6;
    const charStep = 5 * pitchX + 20;
    let html = '';
    for (let ci = 0; ci < 3; ci++) {
      const ch = dayStr[ci] || ' ';
      const rows = DOT_ROWS[ch];
      if (!rows) continue;
      for (let r = 0; r < 5; r++) {
        for (let c = 0; c < 5; c++) {
          if (rows[r] & (1 << (4 - c))) {
            const dx = (x0 + ci * charStep + c * pitchX).toFixed(1);
            const dy = (y0 + r * pitchY).toFixed(1);
            html += `<rect x="${dx}" y="${dy}" width="${dotW}" height="${dotH}" rx="1.4" fill="#161a1c"/>`;
          }
        }
      }
    }
    dotG.innerHTML = html;
  }

  const DAYS_3 = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];
  const DAYS_2 = ['SU', 'MO', 'TU', 'WE', 'TH', 'FR', 'SA'];

  function updateSingleWatchTime(svg) {
    if (!svg) return;
    const now = new Date();
    const ms = now.getMilliseconds();
    const rawSec = now.getSeconds();
    const faceKey = svg.getAttribute('data-watch-face');
    // 5Sports, the automatic, can sweep at 6Hz; the quartz-inspired faces tick at 1Hz
    const sec = state.sweepMode && faceKey === SWEEP_FACE
      ? rawSec + Math.floor((ms / 1000) * 6) / 6
      : rawSec;
    const min = now.getMinutes() + rawSec / 60;
    const hr = (now.getHours() % 12) + min / 60;

    const secDeg = sec * 6;
    const minDeg = min * 6;
    const hrDeg = hr * 30;

    if (faceKey === 'world') {
      const hEl = svg.querySelector('[data-world-hand="hour"]');
      const mEl = svg.querySelector('[data-world-hand="minute"]');
      const sEl = svg.querySelector('[data-world-hand="second"]');
      if (hEl) hEl.setAttribute('transform', `rotate(${hrDeg.toFixed(2)} 60 60)`);
      if (mEl) mEl.setAttribute('transform', `rotate(${minDeg.toFixed(2)} 60 60)`);
      if (sEl) sEl.setAttribute('transform', `rotate(${secDeg.toFixed(2)} 60 60)`);

      const h24 = now.getHours();
      const h12 = h24 % 12 || 12;
      const hmStr = `${String(h12).padStart(2, ' ')}:${String(now.getMinutes()).padStart(2, '0')}`;
      const secStr = String(rawSec).padStart(2, '0');
      const dateStr = `${now.getMonth() + 1}-${String(now.getDate()).padStart(2, ' ')}`;
      const dayStr = DAYS_2[now.getDay()];

      const tEl = svg.querySelector('[data-role="world-time"]');
      const scEl = svg.querySelector('[data-role="world-sec"]');
      const pmEl = svg.querySelector('[data-role="world-pm"]');
      const dyEl = svg.querySelector('[data-role="world-day"]');
      const dtEl = svg.querySelector('[data-role="world-date"]');
      if (tEl && tEl.textContent !== hmStr) tEl.textContent = hmStr;
      if (scEl && scEl.textContent !== secStr) scEl.textContent = secStr;
      if (pmEl) pmEl.textContent = h24 >= 12 ? 'PM' : '';
      if (dyEl && dyEl.textContent !== dayStr) dyEl.textContent = dayStr;
      if (dtEl && dtEl.textContent !== dateStr) dtEl.textContent = dateStr;
      return;
    }

    if (faceKey === 'databank') {
      const h24 = now.getHours();
      const h12 = h24 % 12 || 12;
      const hmStr = `${String(h12).padStart(2, ' ')}:${String(now.getMinutes()).padStart(2, '0')}`;
      const secStr = String(rawSec).padStart(2, '0');
      const mm = String(now.getMonth() + 1).padStart(2, ' ');
      const dd = String(now.getDate()).padStart(2, ' ');
      const dateStr = `${now.getFullYear()} ${mm}-${dd}`;
      const dayStr = DAYS_3[now.getDay()];

      const dotG = svg.querySelector('[data-role="db-dots"]');
      if (dotG) updateDataBankDots(dotG, dayStr);
      const dstEl = svg.querySelector('[data-role="db-dst"]');
      if (dstEl) dstEl.textContent = getZoneInfo().isDst ? 'DST' : '';

      const tEl = svg.querySelector('[data-role="db-time"]');
      const scEl = svg.querySelector('[data-role="db-sec"]');
      const pmEl = svg.querySelector('[data-role="db-pm"]');
      const dtEl = svg.querySelector('[data-role="db-date"]');
      if (tEl && tEl.textContent !== hmStr) tEl.textContent = hmStr;
      if (scEl && scEl.textContent !== secStr) scEl.textContent = secStr;
      if (pmEl) pmEl.textContent = h24 >= 12 ? 'P' : '';
      if (dtEl && dtEl.textContent !== dateStr) dtEl.textContent = dateStr;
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
      const utcMin = now.getUTCHours() * 60 + now.getUTCMinutes() + now.getUTCSeconds() / 60;
      const gmtDeg = (utcMin / 1440) * 360;
      gEl.setAttribute('transform', `rotate(${gmtDeg.toFixed(2)} 200 200)`);
    }
    const dayNumEl = svg.querySelector('[data-role="date-day"]');
    const dStr = String(now.getDate());
    if (dayNumEl && dayNumEl.textContent !== dStr) dayNumEl.textContent = dStr;
    const discEl = svg.querySelector('[data-role="moon-disc"]');
    const today = now.toDateString();
    if (discEl && discEl.dataset.date !== today) {
      discEl.dataset.date = today;
      const { moon } = DATA.analog[faceKey];
      discEl.setAttribute('transform', `rotate(${moonAngle(moon, now).toFixed(2)} ${moon.pivot.join(' ')})`);
      svg.querySelector('[data-role="sub-day"]').setAttribute('transform', `rotate(${((now.getDay() * 360) / 7).toFixed(2)} 200 200)`);
      svg.querySelector('[data-role="sub-date"]').setAttribute('transform', `rotate(${((now.getDate() * 360) / 31).toFixed(2)} 200 200)`);
    }
    const dotEl = svg.querySelector('[data-role="dot-lcd"]');
    if (dotEl) drawDotLcd(dotEl, DATA.analog[faceKey].lcd, DAYS_2[now.getDay()] + dStr.padStart(2, ' '));
    const lcdEl = svg.querySelector('[data-role="lcd-day"]');
    const lcdDate = `${now.getMonth() + 1}/${dStr}`;
    if (lcdEl && lcdEl.dataset.date !== lcdDate) {
      lcdEl.dataset.date = lcdDate;
      lcdEl.textContent = dStr;
      svg.querySelector('[data-role="lcd-month"]').textContent = String(now.getMonth() + 1);
      svg.querySelector('[data-role="lcd-weekday"]').textContent = DAYS_2[now.getDay()];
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
      if (custSvg) {
        if (ANALOG_META[faceKey]) {
          applyAnalogTint(custSvg, faceKey);
        }
        for (const el of custSvg.querySelectorAll('[data-text-key]')) {
          const k = el.getAttribute('data-text-key');
          el.textContent = state.texts[faceKey][k] || '';
        }
        drawRingText(custSvg, faceKey);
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

    const sweepBtn = document.getElementById('sweepToggleBtn');
    if (sweepBtn) sweepBtn.hidden = faceKey !== SWEEP_FACE;

    const counter = document.getElementById('stageCounter');
    if (counter) {
      counter.textContent = `0${clamped + 1} / 0${FACE_ORDER.length} — ${displayName}`;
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
      inp.placeholder = t.defaultVal || 'Empty by default';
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

    // Sweep toggle (1Hz vs 6Hz), shown with 5Sports
    const sweepBtn = document.getElementById('sweepToggleBtn');
    const sweepLbl = document.getElementById('sweepToggleLabel');
    sweepBtn?.addEventListener('click', () => {
      state.sweepMode = !state.sweepMode;
      sweepBtn.classList.toggle('is-sweep', state.sweepMode);
      sweepBtn.setAttribute('aria-pressed', String(state.sweepMode));
      sweepLbl.textContent = `Smooth seconds: ${state.sweepMode ? 'on' : 'off'}`;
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
