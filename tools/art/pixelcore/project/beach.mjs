// Writes brief.json for the beach at sunset. Run: node brief.mjs, then refkit plan --brief brief.json --out plan.json
import { writeFileSync } from 'node:fs';

import { N, frame } from './lib.mjs';

export function Beach() {
let seed = 7;
const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32;
const r3 = (n) => Math.round(n * 1000) / 1000;
const pts = (a) => a.map(([x, y]) => [r3(x), r3(y)]);

/** A band across the whole frame between two wavy lines (hand-drawn, never ruled). */
const band = (y0, y1, amp, n = 9) => {
  const line = (y, ph) => Array.from({ length: n }, (_, i) => [i ? i < n - 1 ? i / (n - 1) : 1.06 : -0.06, y + (i % (n - 1) ? amp * Math.sin(i * 1.7 + ph) * (0.5 + rnd()) : 0)]);
  return pts([...line(y0, rnd() * 6), ...line(y1, rnd() * 6).reverse()]);
};
/** A lens: a long thin streak (cloud, glitter, wave). */
const lens = (cx, cy, w, h, skew = 0) => pts([[cx - w / 2, cy + skew], [cx - w / 4, cy - h / 2], [cx + w / 5, cy - h / 2 - skew], [cx + w / 2, cy], [cx + w / 4, cy + h / 2], [cx - w / 5, cy + h / 2 + skew]]);
/** One drooping palm frond from (x, y), heading at angle a (radians, 0 = right, up is negative y). */
const frond = (x, y, a, len, wid) => {
  const up = [], dn = [], N = 6;
  for (let i = 0; i <= N; i++) {
    const t = i / N, px = x + Math.cos(a) * len * t, py = y + (Math.sin(a) * len * t + len * 0.75 * t * t) * (384 / 216);
    const w = wid * Math.sin(Math.PI * Math.min(1, t * 1.15)) * (384 / 216) + 0.004;
    up.push([px, py - w]); dn.push([px, py + w * 0.6]);
  }
  return pts([...up, ...dn.reverse()]);
};

const shapes = [];
const add = (s) => shapes.push(s);

// --- sky: six bands, cool dusk at the top to pale gold at the horizon, each edge drawn by hand -----------------
const SKY = ['#585e8f', '#6b4f7a', '#7a3f5c', '#b0586a', '#d98572', '#efb083', '#f8d9a0'];
const SY = [0, 0.07, 0.14, 0.24, 0.35, 0.46, 0.56, 0.64];
SKY.forEach((tone, i) => add({ id: `sky${i}`, plane: 'sky', outline: i ? band(SY[i], 0.64, 0.012) : [[-0.06, 0], [1.06, 0], [1.06, 0.64], [-0.06, 0.64]], tone, form: 'flat' }));
add({ id: 'sun', plane: 'sky', kind: 'ellipse', box: [0.6, 0.45, 0.12, 0.213], tone: '#fff1cf', form: 'flat', role: 'light', emis: 125 });
// long stratus lit from underneath by the low sun: a dark body and a bright belly
[[0.2, 0.19, 0.34, 0.05, '#4a2c4a', '#b0586a'], [0.5, 0.3, 0.26, 0.04, '#7a3f5c', '#efb083'], [0.86, 0.12, 0.26, 0.045, '#4a2c4a', '#b0586a'], [0.9, 0.39, 0.2, 0.03, '#b0586a', '#f8d9a0'], [0.3, 0.42, 0.16, 0.025, '#b0586a', '#f8d9a0']]
  .forEach(([cx, cy, w, h, body, belly], i) => {
    add({ id: `cloud${i}`, plane: 'sky', outline: lens(cx, cy, w, h, 0.006), tone: body, form: 'relief', edge: { kind: 'wobble', amp: 0.018, cell: 0.07 }, group: 'cloud' });
    add({ id: `belly${i}`, plane: 'sky', outline: lens(cx + 0.02, cy + h * 0.42, w * 0.7, h * 0.3, 0.003), tone: belly, form: 'flat', edge: { kind: 'wobble', amp: 0.01, cell: 0.05 }, group: 'belly' });
  });

// --- far: two ranges of headland, the farther one paler ---------------------------------------------------------
add({ id: 'range', plane: 'far', outline: pts([[-0.06, 0.5], [0, 0.52], [0.07, 0.44], [0.13, 0.46], [0.2, 0.38], [0.27, 0.42], [0.33, 0.4], [0.42, 0.48], [0.52, 0.55], [0.6, 0.6], [0.6, 0.64], [-0.06, 0.64]]), tone: '#b0586a', form: 'relief', edge: { kind: 'chip', amp: 0.012, cell: 0.05 } });
add({ id: 'isle', plane: 'far', outline: pts([[0.78, 0.64], [0.82, 0.58], [0.87, 0.53], [0.92, 0.55], [0.96, 0.5], [1, 0.52], [1.06, 0.5], [1.06, 0.64]]), tone: '#b0586a', form: 'relief', edge: { kind: 'chip', amp: 0.012, cell: 0.05 } });
add({ id: 'head', plane: 'mid', outline: pts([[0.02, 0.645], [0.07, 0.55], [0.15, 0.51], [0.22, 0.54], [0.3, 0.57], [0.38, 0.62], [0.4, 0.645], [0, 0.645]]), tone: '#7a3f5c', form: 'relief', edge: { kind: 'chip', amp: 0.012, cell: 0.045 } });

// --- mid: the sea in three depths, wave streaks, and the sun's path -------------------------------------------
['#a4566c', '#7a3f5c', '#4a2c4a'].forEach((tone, i) => add({ id: `sea${i}`, plane: 'mid', outline: i ? band(0.63 + i * 0.065, 0.86, 0.006) : [[-0.06, 0.63], [1.06, 0.63], [1.06, 0.86], [-0.06, 0.86]], tone,
  form: { kind: 'plane', pitch: 72, horizon: 0.63 }, pattern: { kind: 'streaks', cell: 0.022 }, reflect: 0.4, gloss: 0.5, cast: 'none' }));
for (let i = 0; i < 9; i++) {  // glitter: lenses that widen and spread toward the shore
  const y = 0.645 + i * 0.021, w = 0.03 + i * 0.012;
  add({ id: `glint${i}`, plane: 'mid', outline: lens(0.66 + (rnd() - 0.5) * (0.02 + i * 0.012) + [0, 1, 0, -1][(frame + i) % 4] / 576, y, w * (1 + 0.15 * Math.sin(2 * Math.PI * (frame / N) * 3 + i)), 0.011), tone: i < 5 ? '#fff1cf' : '#f8d9a0', form: 'flat', role: 'accent', emis: 40, cast: 'none', group: 'glint' });
  if (i > 2) add({ id: `glintb${i}`, plane: 'mid', outline: lens(0.66 + (rnd() - 0.5) * 0.16, y + 0.009, w * 0.5, 0.009), tone: '#efb083', form: 'flat', role: 'accent', cast: 'none', group: 'glint' });
}
add({ id: 'foam', plane: 'mid', outline: band(0.838, 0.862, 0.006, 12), tone: '#fff1cf', form: 'flat', cast: 'none', edge: { kind: 'scallop', amp: 0.008, cell: 0.04 } });

// --- play: wet sand, dry sand, a dune the palms root in, rocks --------------------------------------------------
add({ id: 'wet', plane: 'play', outline: band(0.85, 1, 0.006, 10), tone: '#b88a62', form: { kind: 'plane', pitch: 62 }, pattern: 'none', cast: 'none', gloss: 0.4 });
add({ id: 'sand', plane: 'play', outline: pts([[-0.06, 0.875], [0, 0.875], [0.2, 0.87], [0.42, 0.9], [0.62, 0.915], [0.8, 0.9], [1, 0.875], [1.06, 0.875], [1.06, 1.05], [-0.06, 1.05]]), tone: '#d9b98a', form: { kind: 'plane', pitch: 55 }, pattern: { kind: 'marks' }, cast: 'none' });
add({ id: 'dune', plane: 'play', outline: pts([[0.1, 0.9], [0.14, 0.8], [0.21, 0.76], [0.31, 0.765], [0.39, 0.8], [0.46, 0.86], [0.52, 0.91]]), tone: '#d9b98a', form: 'relief', pattern: { kind: 'marks' }, edge: { kind: 'wobble', amp: 0.008, cell: 0.06 } });
[[0.74, 0.9, 0.13, 0.11], [0.86, 0.91, 0.07, 0.06], [0.66, 0.915, 0.05, 0.04]].forEach(([x, y, w, h], i) =>
  add({ id: `rock${i}`, plane: 'play', outline: pts([[x - w / 2, y], [x - w * 0.42, y - h * 0.6], [x - w * 0.1, y - h], [x + w * 0.25, y - h * 0.85], [x + w / 2, y - h * 0.2], [x + w * 0.52, y]]), tone: '#585e8f', form: 'relief', pattern: { kind: 'cells', cell: 0.05 }, edge: { kind: 'chip', amp: 0.014, cell: 0.045 }, group: 'rock' }));

// --- play: two palms, each a curved trunk and seven fronds ------------------------------------------------------
const palm = (id, foot, top, wTrunk, fl) => {
  const [fx, fy] = foot, [tx, ty] = top, N = 6, L = [], R = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N, bend = Math.sin(t * Math.PI) * 0.03 * Math.sign(tx - fx), x = fx + (tx - fx) * t * t + bend, y = fy + (ty - fy) * t, w = wTrunk * (1.5 - 0.8 * t);
    L.push([x - w, y]); R.push([x + w, y]);
  }
  add({ id: `${id}trunk`, plane: 'play', outline: pts([...L, ...R.reverse()]), tone: '#5e4038', form: { kind: 'round', of: 'cylinder' }, pattern: { kind: 'courses', cell: 0.022 }, group: 'trunk' });
  [-2.95, -2.45, -1.95, -1.4, -0.85, -0.4, 0.1].forEach((a, k) =>
    add({ id: `${id}frond${k}`, plane: 'play', outline: frond(tx, ty, a + (rnd() - 0.5) * 0.25, fl * (0.8 + rnd() * 0.4), 0.011), tone: k % 2 ? '#2f5a4a' : '#1f3a3a', form: 'relief', edge: { kind: 'scallop', amp: 0.012, cell: 0.022 }, group: 'frond' }));
  add({ id: `${id}nuts`, plane: 'play', kind: 'ellipse', box: [tx - 0.012, ty - 0.005, 0.024, 0.035], tone: '#5e4038', form: { kind: 'round', of: 'sphere' } });
};
palm('a', [0.24, 0.8], [0.22, 0.3], 0.011, 0.12);
palm('b', [0.33, 0.8], [0.4, 0.43], 0.009, 0.1);

// --- fore: dune grass framing both corners, in dark ink ---------------------------------------------------------
const scrub = (id, x0, x1, hgt) => {
  const o = [[x0, 1]], n = Math.round((x1 - x0) / 0.03);
  for (let k = 1; k < n; k++) o.push([x0 + (x1 - x0) * k / n, 1 - hgt * Math.sin(Math.PI * k / n) * (0.6 + rnd() * 0.4)]);
  o.push([x1, 1]);
  add({ id, plane: 'fore', outline: pts(o), tone: '#3d3f6b', form: 'relief', pattern: { kind: 'clumps', cell: 0.035 }, edge: { kind: 'scallop', amp: 0.012, cell: 0.035 } });
};

writeFileSync('briefs/Beach.json', JSON.stringify({
  size: [576, 324], scene: [1, 1], planes: ['mid', 'far'], backdrop: true, shapes,
  light: { key: { azimuth: 20, elevation: 25, behind: true, color: '#ffd9a0', intensity: 1.25 }, fill: { near: 0.45, far: 0.55 },
    haze: { color: '#e09a7c', from: 0.15, to: 0.55 }, lamps: [], mirrors: [{ axis: 'y', line: 0.63, plane: 'mid' }] },
  motion: [],
  regions: [{ name: 'sea', box: [0, 0.63, 1, 0.2], shape: 'sea1' }, { name: 'sand', box: [0.3, 0.9, 0.3, 0.1], shape: 'sand' },
    { name: 'palms', box: [0, 0.2, 0.4, 0.62], shape: 'atrunk' }, { name: 'range', box: [0, 0.38, 0.6, 0.26], shape: 'range' }],
}, null, 1));
console.log('Beach:', shapes.length, 'shapes');
}
