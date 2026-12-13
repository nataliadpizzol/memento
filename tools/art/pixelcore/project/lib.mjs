// Helpers for writing a scene brief in design units (384x216), rendered at OUT so the game shows it at 2x like the sprites. Every full-width shape runs 24 px past both frame edges
// and starts and ends at the same height, so the finished picture wraps in x.
import { writeFileSync } from 'node:fs';

export const W = 384, H = 216, X0 = -24, X1 = W + 24, OUT = [576, 324];
// the game's one palette (same names as tools/art/make_backgrounds.py)
export const P = { n0: '#1b1b2f', n1: '#2a2a4a', n2: '#3d3f6b', n3: '#585e8f', n4: '#7f89b3', n5: '#a9b6d3', n6: '#d3deea', n7: '#f4f6f5',
  w0: '#4a2c4a', w1: '#7a3f5c', w2: '#b0586a', w3: '#d98572', w4: '#efb083', w5: '#f8d9a0', w6: '#fff1cf',
  g0: '#1f3a3a', g1: '#2f5a4a', g2: '#4d7f58', g3: '#7fa66a', g4: '#b4c98a',
  e0: '#3a2a2e', e1: '#5e4038', e2: '#8a5f48', e3: '#b88a62', e4: '#d9b98a', red: '#e0555a', gold: '#ffd27a', teal: '#6cc0c8' };

// Every background is a loop of N frames; `frame` is the one being drawn. What changes with it must come back to
// its start after N frames and must not change how many random numbers a scene draws.
export const N = 12;
export let frame = 0;
export const setFrameIndex = (f) => { frame = f; };
export const OFF = -40;  // x of a thing that is switched off this frame: it keeps its place in the list
let shapes = [], lamps = [], seed = 1, uid = 0;
export const begin = (s) => { shapes = []; lamps = []; seed = s * 7919 + 1; uid = 0; };
export const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32;
export const rr = (a, b) => a + (b - a) * rnd();
const r3 = (n) => Math.round(n * 1000) / 1000;
const F = ([x, y]) => [r3(x / W), r3(y / H)];

export const add = (id, plane, o) => { shapes.push({ id: `${id}${uid++}`, plane, ...o }); };
export const poly = (id, plane, p, tone, o = {}) => add(id, plane, { outline: p.map(F), tone, form: 'flat', ...o });
export const box = (id, plane, x, y, w, h, tone, o = {}) => add(id, plane, { box: [r3(x / W), r3(y / H), r3(w / W), r3(h / H)], tone, form: 'flat', ...o });
export const ell = (id, plane, x, y, w, h, tone, o = {}) => box(id, plane, x, y, w, h, tone, { kind: 'ellipse', ...o });
export const ROUGH = (amp = 2, cell = 9) => ({ kind: 'wobble', amp: amp / H, cell: cell / H });
export const CHIP = (amp = 2.5, cell = 10) => ({ kind: 'chip', amp: amp / H, cell: cell / H });
export const SCAL = (amp = 2.5, cell = 6) => ({ kind: 'scallop', amp: amp / H, cell: cell / H });

/** A hand-drawn line across the frame at height y (ends exact, so it wraps). */
export const line = (y, amp = 2, n = 9) => Array.from({ length: n }, (_, i) =>
  [X0 + (X1 - X0) * i / (n - 1), y + (i % (n - 1) ? amp * Math.sin(i * 1.7 + rnd() * 6) * rr(0.5, 1.5) : 0)]);
/** Everything between a wavy line at y and the level yb. */
export const fill = (id, plane, y, yb, tone, o = {}, amp = 2) => poly(id, plane, [...line(y, amp), [X1, yb], [X0, yb]], tone, o);
/** A silhouette from heights sampled evenly across the frame (first = last). */
export const ridge = (id, plane, ys, tone, yb, o = {}) => {
  const n = ys.length - 1, p = [[X0, ys[0]], ...ys.map((y, i) => [W * i / n, i === n ? ys[0] : y]), [X1, ys[0]], [X1, yb], [X0, yb]];
  poly(id, plane, p, tone, { form: 'relief', edge: CHIP(), ...o });
};
/** Sky in bands from the top: tones[i] starts at ys[i]; hor is where the sky ends. */
export const sky = (tones, ys, hor) => tones.forEach((t, i) =>
  i ? fill('sky', 'sky', ys[i], hor, t, {}, 2.5) : poly('sky', 'sky', [[X0, 0], [X1, 0], [X1, hor], [X0, hor]], t));
const lens = (cx, cy, w, h, k = 1) => [[cx - w / 2, cy + k], [cx - w / 4, cy - h / 2], [cx + w / 5, cy - h / 2 - k], [cx + w / 2, cy], [cx + w / 4, cy + h / 2], [cx - w / 5, cy + h / 2 + k]];
/** A long stratus cloud: a body and a lit belly (or a lit top when `top`). */
export const cloud = (cx, cy, w, h, body, lit, top = false) => {
  poly('cloud', 'sky', lens(cx, cy, w, h), body, { form: 'relief', edge: ROUGH(3.5, 14), group: 'cloud' });
  poly('clit', 'sky', lens(cx + 6, cy + (top ? -1 : 1) * h * 0.4, w * 0.7, h * 0.32, 0.5), lit, { edge: ROUGH(2, 10), group: 'clit' });
};
export const stars = (n, y0, y1, tone) => { for (let i = 0; i < n; i++) { const x = Math.floor(rr(2, W - 2)), y = Math.floor(rr(y0, y1)), out = i % 3 === 0 && (i * 5 + frame) % N < 2; box('star', 'sky', out ? OFF : x, y, 1, 1, tone, { role: 'accent', emis: 60, group: 'star' }); } };
export const moon = (x, y, d, tone = P.w6, o = {}) => ell('moon', 'sky', x - d / 2, y - d / 2, d, d, tone, { role: 'light', emis: 120, ...o });

/** A pine: stacked tiers that widen downward, never two alike. */
export const pine = (plane, x, y, h, tone, o = {}) => {
  const T = h > 26 ? 4 : 3, w = h * rr(0.3, 0.4), R = [[x + rr(-1, 1), y - h]], L = [];
  for (let k = 1; k <= T; k++) {
    const yy = y - h + (h - 3) * k / T, ww = w * (k + 0.4) / (T + 0.4) * rr(0.85, 1.1);
    R.push([x + ww, yy]); L.push([x - ww * rr(0.9, 1.1), yy]);
    if (k < T) { R.push([x + ww * 0.45, yy - 1]); L.push([x - ww * 0.45, yy - 1]); }
  }
  box('ptrunk', plane, x - 1, y - 4, 2, 4, P.e0, { group: 'ptrunk', cast: 'none' });
  poly('pine', plane, [...R, ...L.reverse()], tone, { form: 'relief', edge: SCAL(1.5, 4), group: 'pine', ...o });
};
/** A bare tree: a tapering trunk that forks. */
export const bare = (plane, x, y, h, tone, depth = 3) => {
  const limb = (x, y, a, len, w, d) => {
    const x2 = x + Math.cos(a) * len, y2 = y + Math.sin(a) * len, nx = -Math.sin(a), ny = Math.cos(a), w2 = Math.max(0.55, w * 0.6);
    poly('limb', plane, [[x - nx * w, y - ny * w], [x2 - nx * w2, y2 - ny * w2], [x2 + nx * w2, y2 + ny * w2], [x + nx * w, y + ny * w]], tone, { group: 'limb', cast: 'none' });
    if (d > 0) for (const da of [-rr(0.45, 0.8), rr(0.35, 0.7)]) limb(x2, y2, a + da, len * rr(0.6, 0.72), w2, d - 1);
  };
  limb(x, y + 1, -Math.PI / 2 + rr(-0.12, 0.12), h * 0.42, Math.max(1.2, h / 26), depth);
};
/** A street lamp that is a real light. */
export const lamp = (x, y, h, tone = P.gold, post = P.n0, radius = 0.24, plane = 'play') => {
  box('post', plane, x - 1, y - h, 2, h, post, { group: 'post', cast: 'none' });
  box('foot', plane, x - 2, y - 2, 4, 2, post, { group: 'post', cast: 'none' });
  ell('lampb', plane, x - 3, y - h - 5, 6, 6, tone, { role: 'light', emis: 115, group: 'lampb' });
  lamps.push({ x: r3(x / W), y: r3((y - h - 2) / H), radius, color: tone, plane });
};
/** A lit window; `glow` makes it a light on its wall. */
export const win = (plane, x, y, w, h, tone = P.gold, glow = 0) => {
  box('win', plane, x, y, w, h, tone, { role: 'light', emis: 105, group: 'win' });
  if (glow) lamps.push({ x: r3((x + w / 2) / W), y: r3((y + h / 2) / H), radius: glow, color: tone, plane });
};
/** A house seen from the side: wall, a roof slope facing us, optional chimney. Returns the roof's top y. */
export const house = (plane, x, y, w, h, rh, wall, roof, o = {}) => {
  if (o.chimney) box('chim', plane, x + w * o.chimney, y - h - rh - 6, 6, rh, o.chimneyTone ?? wall, { pattern: { kind: 'courses', cell: 0.014 } });
  box('wall', plane, x, y - h, w, h, wall, { pattern: o.pattern ?? { kind: 'boards', cell: 0.022 }, group: 'wall' });
  poly('roof', plane, [[x - 4, y - h + 1], [x + 5, y - h - rh], [x + w - 5, y - h - rh], [x + w + 4, y - h + 1]], roof,
    { form: { kind: 'plane', pitch: 40 }, pattern: o.roofPattern ?? { kind: 'scales', cell: 0.02 }, group: 'roof' });
  return y - h - rh;
};

export const lampList = () => lamps;
export const done = (name, light) => {
  writeFileSync(`briefs/${name}.json`, JSON.stringify({ size: OUT, scene: [1, 1], planes: ['mid', 'far'], backdrop: true, shapes,
    light: { lamps, mirrors: [], ...light }, motion: [], regions: [] }, null, 1));
  console.log(name, shapes.length, 'shapes,', lamps.length, 'lamps');
};
