// One brief per level background, in art px. node build.mjs [Scene ...] turns each into plans/ and out/.
import { W, P, begin, rnd, rr, add, poly, box, ell, ROUGH, CHIP, SCAL, fill, ridge, sky, cloud, stars, moon, pine, bare, lamp, win, house, done, line, lampList, N, frame, OFF } from './lib.mjs';
const lineRev = (y, amp) => line(y, amp).reverse();

const caps = (ys, tone) => ys.forEach((y, i) => {
  if (!i || i === ys.length - 1 || y > ys[i - 1] || y > ys[i + 1]) return;
  const x = W * i / (ys.length - 1), w = rr(9, 13);
  poly('cap', 'far', [[x - w, y + 8], [x - 3, y + 1], [x, y - 1], [x + 3, y + 1], [x + w, y + 9], [x + w * 0.45, y + 6], [x + 1, y + 11], [x - w * 0.5, y + 6]], tone, { group: 'cap', cast: 'none' });
});
const SNOW = { form: 'relief', edge: ROUGH(1.5, 12), cast: 'none' };
/** Puffs that rise, grow and thin out; after N frames each has taken the next one's place. */
const smoke = (x, y, tone, plane = 'mid', reach = 36, lean = 6) => { for (let k = 0; k < 4; k++) {
  const u = (k + frame / N) / 4, d = Math.round((4 + 9 * u) * Math.min(1, (1 - u) * 4)), px = Math.round(x + lean * u + 2 * Math.sin(u * 9)), py = Math.round(y - reach * u);
  ell('smoke', plane, d < 2 ? OFF : px - d / 2, py - d / 2, Math.max(2, d), Math.max(2, d * 0.8), tone, { form: { kind: 'round', of: 'sphere' }, cast: 'none', group: 'smoke' });
} };

// --- level 8: the honeymoon cabin, a bright snowy morning -------------------------------------------------------
function Cabin() {
  begin(8);
  sky([P.n4, '#94a0c4', P.n5, '#bfcbe0', P.n6, P.w6], [0, 22, 44, 68, 92, 112], 150);
  ell('sun', 'sky', 44, 26, 26, 26, P.w6, { role: 'light', emis: 120 });
  cloud(170, 34, 70, 12, P.n6, P.n7, true); cloud(318, 60, 56, 10, P.n6, P.n7, true); cloud(96, 78, 40, 7, P.n6, P.n7, true);
  ridge('peaks', 'far', [112, 96, 104, 78, 92, 70, 88, 100, 84, 106, 112], '#8e98bd', 150, { edge: CHIP(3, 12) });
  caps([112, 96, 104, 78, 92, 70, 88, 100, 84, 106, 112], P.n7);
  ridge('hills', 'far', [128, 120, 126, 114, 122, 130, 118, 124, 128], P.n4, 156, { edge: ROUGH(2, 10) });
  for (let i = 0; i < 17; i++) pine('mid', 12 + i * 22.5 + rr(-6, 6), 160 + rr(-2, 3), rr(20, 34), i % 3 ? P.g1 : P.g0);
  fill('snowfar', 'mid', 158, 180, P.n6, SNOW);
  smoke(307, 124, P.n7, 'play');
  fill('snow', 'play', 172, 230, P.n7, { ...SNOW, form: { kind: 'plane', pitch: 55 } }, 3);
  for (const x of [92, 196, 236]) pine('play', x, 176 + rr(0, 3), rr(40, 52), P.g0);
  house('play', 262, 174, 62, 27, 20, P.e2, P.n7, { chimney: 0.68, chimneyTone: P.e1, pattern: { kind: 'boards', cell: 0.02, along: 'u' }, roofPattern: 'none' });
  box('door', 'play', 288, 154, 9, 20, P.e0); win('play', 270, 155, 10, 9, P.gold, 0.1); win('play', 306, 155, 10, 9, P.gold, 0.1);
  box('pile', 'play', 328, 166, 12, 8, P.e1, { pattern: { kind: 'clumps', cell: 0.018 } });
  poly('drift', 'play', [[20, 196], [70, 186], [140, 190], [200, 199], [120, 204]], P.n6, SNOW);
  poly('drift', 'play', [[210, 206], [270, 196], [350, 199], [372, 208], [280, 212]], P.n6, SNOW);
  done('Cabin', { key: { azimuth: 150, elevation: 38, behind: false, color: '#ffffff', intensity: 1.35 }, fill: { near: 0.62, far: 0.66 }, haze: { color: '#a9b6e3', from: 0.1, to: 0.38 } });
}

// --- level 3: the summer night fair -----------------------------------------------------------------------------
function Fair() {
  begin(3);
  sky([P.n0, '#222240', P.n1, '#33335a', P.n2, P.w0, P.w1], [0, 26, 52, 80, 106, 130, 148], 170);
  stars(34, 3, 110, P.n5);
  moon(330, 34, 18); ell('bite', 'sky', 316, 21, 17, 17, P.n0);
  cloud(90, 60, 80, 9, '#222240', P.n2, true); cloud(250, 30, 60, 8, P.n0, P.n1, true);
  ridge('town', 'far', [158, 150, 156, 146, 154, 160, 148, 152, 158], P.n2, 178, { edge: { kind: 'step', amp: 0.03, cell: 0.06 } });
  for (let x = 10; x < W; x += rr(18, 34)) box('twin', 'far', x, rr(160, 168), 2, 2, P.w4, { role: 'accent', emis: 50, group: 'twin' });
  // the big wheel: rim, spokes, legs, gondolas
  const cx = 252, cy = 104, R = 54, bar = (x1, y1, x2, y2, w, tone, id = 'iron') => {
    const a = Math.atan2(y2 - y1, x2 - x1), nx = -Math.sin(a) * w, ny = Math.cos(a) * w;
    poly(id, 'mid', [[x1 - nx, y1 - ny], [x2 - nx, y2 - ny], [x2 + nx, y2 + ny], [x1 + nx, y1 + ny]], tone, { group: id, cast: 'none' });
  };
  bar(cx, cy, cx - 24, 184, 1.6, P.n3); bar(cx, cy, cx + 24, 184, 1.6, P.n3);
  const turn = frame / N * Math.PI / 3;
  for (let i = 0; i < 24; i++) {
    const a = i * Math.PI / 12 + turn, b = (i + 1) * Math.PI / 12 + turn;
    bar(cx + Math.cos(a) * R, cy + Math.sin(a) * R, cx + Math.cos(b) * R, cy + Math.sin(b) * R, 1.3, P.n4);
    bar(cx + Math.cos(a) * (R - 8), cy + Math.sin(a) * (R - 8), cx + Math.cos(b) * (R - 8), cy + Math.sin(b) * (R - 8), 0.6, P.n3);
    if (i % 2 === 0) bar(cx, cy, cx + Math.cos(a) * R, cy + Math.sin(a) * R, 0.6, P.n3);
  }
  for (let i = 0; i < 12; i++) {
    const a = i * Math.PI / 6 + 0.26 + turn, x = cx + Math.cos(a) * R, y = cy + Math.sin(a) * R;
    box('gond', 'mid', x - 4, y + 1, 8, 6, i % 2 ? P.red : P.gold, { form: { kind: 'round', of: 'cylinderX' }, group: 'gond' });
    box('gbulb', 'mid', x - 1, y - 1, 2, 2, P.w6, { role: 'accent', emis: 90, group: 'gbulb' });
  }
  ell('hub', 'mid', cx - 5, cy - 5, 10, 10, P.gold, { role: 'light', emis: 110 });
  // the striped tent
  const tx = 96, tw = 64, ty = 150;
  for (let k = 0; k < 8; k++) {
    const a = tx + tw * k / 8, b = tx + tw * (k + 1) / 8, tone = k % 2 ? P.w6 : P.red;
    box('tentw', 'play', a, ty, b - a, 36, tone, { form: { kind: 'round', of: 'cylinder' }, group: 'tentw' });
    poly('tentr', 'play', [[a - (k === 0 ? 5 : 0), ty], [tx + tw / 2 - 1, ty - 30], [tx + tw / 2 + 1, ty - 30], [b + (k === 7 ? 5 : 0), ty]], tone, { form: { kind: 'plane', pitch: 35 }, group: 'tentr' });
  }
  box('valance', 'play', tx - 5, ty - 1, tw + 10, 4, P.w1, { edge: SCAL(1.5, 5) });
  box('tdoor', 'play', tx + 25, ty + 12, 14, 24, P.n1); win('play', tx + 28, ty + 16, 8, 20, P.w4, 0.14);
  box('mast', 'play', tx + tw / 2 - 1, ty - 42, 2, 13, P.n3); poly('flag', 'play', [[tx + tw / 2 + 1, ty - 42], [tx + tw / 2 + 12, ty - 39], [tx + tw / 2 + 1, ty - 35]], P.gold);
  // two stalls with lit counters
  for (const [x, tone] of [[38, P.teal], [328, P.red]]) {
    box('stall', 'play', x, 164, 34, 22, P.e1, { pattern: { kind: 'boards', cell: 0.02 } });
    poly('awn', 'play', [[x - 4, 164], [x + 2, 154], [x + 32, 154], [x + 38, 164]], tone, { form: { kind: 'plane', pitch: 40 }, edge: SCAL(1.5, 5) });
    win('play', x + 5, 167, 24, 9, P.w5, 0.12);
  }
  // strings of bulbs sagging between poles
  for (const [x0, x1] of [[4, 96], [160, 204], [300, 380]]) for (let x = x0 + 5, j = 0; x < x1; x += 9, j++) {  // the lights chase along the string
    const t = (x - x0) / (x1 - x0);
    box('bulb', 'play', (j + frame) % 6 ? x : OFF, 136 + 44 * t * (1 - t), 2, 2, P.gold, { role: 'accent', emis: 100, group: 'bulb' });
  }
  fill('ground', 'play', 184, 230, P.n2, { form: { kind: 'plane', pitch: 55 }, cast: 'none', pattern: { kind: 'marks' } }, 1.5);
  lamp(84, 186, 34); lamp(186, 186, 30); lamp(304, 186, 34);
  done('Fair', { key: { azimuth: 80, elevation: 50, behind: false, color: '#aab4dc', intensity: 0.55 }, fill: { near: 0.42, far: 0.5 }, haze: { color: '#3d3f6b', from: 0.15, to: 0.55 } });
}

// --- level 4: Halloween night at the Hollow house ----------------------------------------------------------------
function Hollow() {
  begin(4);
  sky([P.n0, '#222240', P.n1, '#33335a', P.n2, P.n3, P.w1], [0, 24, 50, 78, 104, 128, 146], 170);
  stars(26, 3, 100, P.n4);
  moon(292, 58, 52, P.w6);
  for (const [x, y, d] of [[278, 46, 9], [296, 66, 12], [300, 44, 5], [284, 70, 6]]) ell('crater', 'sky', x, y, d, d * 0.8, P.w5, { group: 'crater' });
  cloud(250, 76, 90, 8, P.n1, P.n3, true); cloud(80, 44, 70, 8, P.n0, P.n2, true);
  for (const [x, y] of [[200, 60], [226, 48], [90, 84], [340, 96]]) poly('bat', 'sky', [[x - 5, y - 2], [x - 2, y], [x, y - 1], [x + 2, y], [x + 5, y - 2], [x + 2, y + 2], [x, y + 1], [x - 2, y + 2]], P.n0, { group: 'bat' });
  ridge('woods', 'far', [150, 142, 148, 138, 146, 152, 140, 146, 150], P.n2, 180, { edge: SCAL(3, 7) });
  ridge('hill', 'mid', [176, 172, 160, 150, 152, 164, 172, 178, 176], P.n1, 200, { edge: ROUGH(1.5, 10) });
  // the manor on the hill: main block, wing, tower
  const m = 'mid', wall = P.n2, roof = P.n0;
  box('wing', m, 96, 132, 30, 26, wall, { pattern: { kind: 'boards', cell: 0.02 } });
  poly('wroof', m, [[92, 133], [100, 120], [122, 120], [130, 133]], roof, { form: { kind: 'plane', pitch: 45 } });
  box('block', m, 122, 116, 36, 40, wall, { pattern: { kind: 'boards', cell: 0.02 } });
  poly('broof', m, [[117, 117], [128, 96], [152, 96], [163, 117]], roof, { form: { kind: 'plane', pitch: 45 }, pattern: { kind: 'scales', cell: 0.02 } });
  box('tower', m, 150, 92, 14, 62, wall, { pattern: { kind: 'boards', cell: 0.02 } });
  poly('troof', m, [[146, 93], [157, 66], [168, 93]], roof, { form: { kind: 'plane', pitch: 30 } });
  box('chimney', m, 130, 88, 5, 12, wall);
  for (const [x, y, w, h, g] of [[102, 140, 5, 8, 0], [114, 140, 5, 8, 0.07], [128, 124, 5, 8, 0.07], [140, 124, 5, 8, 0], [154, 102, 5, 8, 0.08], [134, 142, 7, 14, 0.09]]) win(m, x, y, w, h, P.w4, g);
  fill('yard', 'play', 186, 230, P.n1, { form: { kind: 'plane', pitch: 55 }, cast: 'none', pattern: { kind: 'marks' } }, 2);
  bare('play', 48, 190, 70, P.n0); bare('play', 222, 188, 54, P.n0); bare('play', 350, 190, 64, P.n0);
  for (let x = 10; x < W - 6; x += rr(9, 13)) {  // a crooked graveyard fence
    const h = rr(9, 14), l = rr(-1.5, 1.5);
    poly('pale', 'play', [[x, 190], [x + l, 190 - h], [x + 1 + l, 190 - h - 2], [x + 2 + l, 190 - h], [x + 2, 190]], P.n0, { group: 'pale', cast: 'none' });
  }
  box('rail', 'play', 6, 182, W - 12, 1.5, P.n0, { cast: 'none', edge: ROUGH(1, 20) });
  for (const [x, h, l] of [[98, 15, -1], [126, 12, 1.5], [274, 16, 1], [302, 13, -2]])
    poly('grave', 'play', [[x, 198], [x + l, 198 - h + 3], [x + 2 + l, 198 - h], [x + 7 + l, 198 - h], [x + 9 + l, 198 - h + 3], [x + 9, 198]], P.n4, { form: 'relief', group: 'grave' });
  for (const [x, s] of [[30, 1], [176, 0.8], [250, 1.1], [326, 0.9]]) {  // pumpkins, each lit from inside
    const w = 18 * s, h = 13 * s, y = 204;
    box('stem', 'play', x - 1, y - h - 3, 2, 4, P.g1, { group: 'stem' });
    ell('pump', 'play', x - w / 2, y - h, w, h, P.w3, { form: { kind: 'round', of: 'sphere', ridged: { along: 'u', period: 0.02, profile: 'round' } }, group: 'pump' });
    for (const dx of [-0.24, 0.1]) poly('eye', 'play', [[x + dx * w, y - h * 0.5], [x + (dx + 0.07) * w, y - h * 0.72], [x + (dx + 0.14) * w, y - h * 0.5]], P.gold, { role: 'accent', emis: 110, group: 'eye' });
    box('grin', 'play', x - w * 0.22, y - h * 0.36, w * 0.44, 2, P.gold, { role: 'accent', emis: 110, group: 'eye' });
    lampList().push({ x: x / W, y: (y - 3) / 216, radius: 0.09, color: P.w4, plane: 'play' });
  }
  done('Hollow', { key: { azimuth: 50, elevation: 35, behind: true, color: '#b8c4ee', intensity: 0.7 }, fill: { near: 0.4, far: 0.5 }, haze: { color: '#3d3f6b', from: 0.15, to: 0.55 } });
}

/** Snow in columns: a flake every 48 px, falling 4 px a frame, so N frames later the column looks the same. */
const snowfall = (n) => { for (let c = 0; c < n / 4; c++) {
  const x = Math.floor(rr(3, W - 4)), ph = Math.floor(rr(0, 48)), s = c % 4 ? 1 : 2, sway = Math.round(Math.sin(2 * Math.PI * frame / N + c));
  for (let k = 0; k < 5; k++) box('flake', 'fore', x + sway, (ph + k * 48 + frame * 4) % 240 - 12, s, s, P.n7, { role: 'accent', emis: 40, cast: 'none', group: 'flake' });
} };
const quad = (id, plane, x1, y1, x2, y2, w, tone, o = {}) => {
  const a = Math.atan2(y2 - y1, x2 - x1), nx = -Math.sin(a) * w, ny = Math.cos(a) * w;
  poly(id, plane, [[x1 - nx, y1 - ny], [x2 - nx, y2 - ny], [x2 + nx, y2 + ny], [x1 + nx, y1 + ny]], tone, { group: id, cast: 'none', ...o });
};

// --- level 5: the railway station at dusk ------------------------------------------------------------------------
function Station() {
  begin(5);
  sky([P.w1, '#964c63', P.w2, '#c56f6e', P.w3, P.w4, P.w5], [0, 22, 42, 62, 82, 100, 116], 140);
  ell('sun', 'sky', 176, 100, 48, 48, P.w6, { role: 'light', emis: 120 });
  cloud(60, 60, 70, 9, P.w1, P.w4); cloud(300, 84, 60, 8, P.w2, P.w5); cloud(250, 40, 50, 7, P.w0, P.w2);
  // the iron and glass hall: four bays of 96 px, so it wraps
  const iron = P.n1, f = 'far';
  box('lintel', f, -24, 0, W + 48, 15, iron, { cast: 'none' });
  for (let b = -1; b < 5; b++) {
    const x = b * 96;
    box('pier', f, x - 6, 14, 12, 122, iron, { form: { kind: 'round', of: 'cylinder' }, group: 'pier' });
    box('cap', f, x - 8, 50, 16, 4, P.n2, { group: 'cap' });
    if (b < 0 || b > 3) continue;
    const arc = (s) => Array.from({ length: 9 }, (_, i) => { const t = i / 8 * Math.PI / 2; return [x + 48 + s * 42 * Math.sin(t), 52 - 38 * Math.cos(t)]; });
    for (const s of [-1, 1]) poly('span', f, [[x + 48 + s * 42, 14], [x + 48, 14], ...arc(s)], iron, { group: 'span', cast: 'none' });
    for (let k = 1; k < 4; k++) box('mull', f, x + 6 + k * 21, 16 + (k === 2 ? 0 : 8), 1, 120 - (k === 2 ? 0 : 8), iron, { group: 'mull', cast: 'none' });
    for (const y of [52, 78, 104]) box('tran', f, x + 6, y, 84, 1, iron, { group: 'mull', cast: 'none' });
  }
  box('dado', f, -24, 132, W + 48, 36, P.n2, { pattern: { kind: 'courses', cell: 0.03 }, cast: 'none' });
  box('rail', f, -24, 131, W + 48, 2, P.n3, { cast: 'none' });
  // the train
  const m = 'mid';
  for (let k = 0; k < 3; k++) {
    const x = 8 + k * 84;
    box('car', m, x, 138, 80, 24, P.w0, { form: { kind: 'round', of: 'cylinderX' }, group: 'car', cast: 'none' });
    box('carroof', m, x - 1, 135, 82, 4, P.n1, { group: 'carroof' });
    box('stripe', m, x, 154, 80, 2, P.red, { group: 'stripe', cast: 'none' });
    for (let i = 0; i < 6; i++) win(m, x + 5 + i * 12.5, 142, 8, 8, P.gold, i % 3 === 1 ? 0.08 : 0);
    for (const dx of [12, 28, 52, 68]) ell('wheel', m, x + dx - 4, 159, 8, 8, P.n0, { group: 'wheel', cast: 'none' });
  }
  box('boiler', m, 262, 144, 52, 16, P.w0, { form: { kind: 'round', of: 'cylinderX' }, cast: 'none' });
  box('cab', m, 260, 130, 22, 30, P.w0, { form: { kind: 'round', of: 'cylinder' }, cast: 'none' }); win(m, 264, 135, 9, 8, P.gold, 0.08);
  box('cabroof', m, 257, 128, 28, 3, P.n1);
  box('stack', m, 302, 132, 7, 13, P.w0, { form: { kind: 'round', of: 'cylinder' } }); box('lip', m, 300, 130, 11, 3, P.n1);
  ell('dome', m, 288, 138, 10, 10, P.w1, { form: { kind: 'round', of: 'dome' } });
  poly('pilot', m, [[314, 152], [326, 166], [312, 166]], P.n1);
  for (const [x, d] of [[270, 12], [288, 12], [306, 9]]) ell('wheel', m, x - d / 2, 167 - d, d, d, P.n0, { group: 'wheel', cast: 'none' });
  ell('lantern', m, 314, 146, 4, 4, P.w6, { role: 'light', emis: 120 });
  smoke(306, 126, P.w6, m, 52, 30);
  // the platform
  box('edge', 'play', -24, 166, W + 48, 3, P.e3, { cast: 'none' });
  box('floor', 'play', -24, 169, W + 48, 60, P.e1, { form: { kind: 'plane', pitch: 62 }, pattern: { kind: 'tiles', cell: 0.05 }, cast: 'none' });
  box('seat', 'play', 118, 178, 34, 3, P.e2, { cast: 'none' }); box('back', 'play', 118, 168, 34, 6, P.e2, { pattern: { kind: 'boards', cell: 0.012 }, cast: 'none' });
  for (const x of [120, 148]) box('leg', 'play', x, 174, 2, 14, P.n0, { group: 'leg', cast: 'none' });
  box('case', 'play', 160, 178, 14, 10, P.w1, { form: 'relief', cast: 'none' }); box('case', 'play', 163, 171, 9, 7, P.e3, { form: 'relief', cast: 'none' });
  lamp(60, 190, 46, P.gold, P.n0, 0.26); lamp(232, 190, 46, P.gold, P.n0, 0.26);
  done('Station', { key: { azimuth: 95, elevation: 30, behind: true, color: '#ffc890', intensity: 1.0 }, fill: { near: 0.42, far: 0.5 }, haze: { color: '#b0586a', from: 0.05, to: 0.2 } });
}

// --- level 6: windmill hill in late autumn -----------------------------------------------------------------------
function Windmill() {
  begin(6);
  sky([P.n4, '#94a0c4', P.n5, '#bfcbe0', P.n6, P.w6], [0, 20, 42, 64, 86, 108], 140);
  ell('sun', 'sky', 40, 30, 28, 28, P.w6, { role: 'light', emis: 120 });
  cloud(150, 30, 76, 13, P.n6, P.n7, true); cloud(304, 52, 62, 11, P.n6, P.n7, true); cloud(226, 78, 44, 7, P.n6, P.n7, true);
  ridge('downs', 'far', [124, 114, 120, 106, 116, 126, 110, 118, 124], P.n4, 150, { edge: ROUGH(2, 12) });
  ridge('hill', 'far', [138, 130, 134, 126, 136, 140, 130, 134, 138], P.g3, 156, { edge: ROUGH(1.5, 10) });
  const AUT = [P.w3, P.e3, P.red, P.w4, P.gold, P.e2];
  for (let i = 0; i < 15; i++) {  // a line of autumn trees
    const x = 14 + i * 25 + rr(-7, 7), d = rr(11, 17), y = 148 + rr(-2, 2);
    box('stem', 'mid', x - 1, y - 5, 2, 6, P.e1, { group: 'stem', cast: 'none' });
    ell('crown', 'mid', x - d / 2, y - 4 - d * 0.9, d, d * rr(0.8, 1), AUT[Math.floor(rr(0, 6))], { form: 'relief', edge: SCAL(1.5, 4), group: 'crown' });
  }
  fill('meadow', 'mid', 148, 170, P.g2, { form: 'relief', edge: ROUGH(1.5, 10), cast: 'none' });
  const mill = (x, y, h, turn) => {
    poly('tower', 'mid', [[x - h * 0.24, y], [x - h * 0.15, y - h], [x + h * 0.15, y - h], [x + h * 0.24, y]], P.w6, { form: { kind: 'round', of: 'cylinder' }, group: 'tower' });
    poly('cap', 'mid', [[x - h * 0.2, y - h + 1], [x - h * 0.08, y - h - h * 0.22], [x + h * 0.08, y - h - h * 0.22], [x + h * 0.2, y - h + 1]], P.e1, { form: { kind: 'round', of: 'dome' }, group: 'cap' });
    box('mdoor', 'mid', x - 2.5, y - h * 0.2, 5, h * 0.2, P.e1, { group: 'mdoor' }); box('mwin', 'mid', x - 1.5, y - h * 0.68, 3, 5, P.n3, { group: 'mwin' });
    const hx = x, hy = y - h - 3, L = h * 0.85;
    for (let k = 0; k < 4; k++) {
      const a = turn + k * Math.PI / 2, c = Math.cos(a), s = Math.sin(a), nx = -s, ny = c;
      quad('arm', 'mid', hx, hy, hx + c * L, hy + s * L, 0.7, P.e0);
      poly('sail', 'mid', [[hx + c * L * 0.28, hy + s * L * 0.28], [hx + c * L, hy + s * L], [hx + c * L + nx * h * 0.13, hy + s * L + ny * h * 0.13], [hx + c * L * 0.28 + nx * h * 0.13, hy + s * L * 0.28 + ny * h * 0.13]],
        P.e4, { pattern: { kind: 'panels', cell: 0.016 }, group: 'sail', cast: 'none' });
    }
    ell('hubm', 'mid', hx - 2, hy - 2, 4, 4, P.e0, { group: 'hubm' });
  };
  mill(290, 156, 50, 0.5 + frame / N * Math.PI / 2); mill(96, 152, 30, 1.1 + frame / N * Math.PI / 2);  // a quarter turn per loop: each sail takes the next one's place
  fill('wheat', 'play', 162, 230, P.gold, { form: { kind: 'plane', pitch: 62, horizon: 150 / 216, ridged: { along: 'u', period: 0.07, profile: 'round' } }, pattern: { kind: 'streaks', cell: 0.016 }, cast: 'none' }, 2);
  for (let i = 0; i < 16; i++) { const y = rr(166, 212), w = (y - 150) * rr(0.6, 1.2); poly('row', 'play', [[0, 0], [w * 0.3, -1], [w, 0], [w * 0.6, 1.5]].map(([a, b]) => [20 + (i * 53) % 330 + a, y + b]), i % 2 ? P.e3 : P.w5, { group: i % 2 ? 'rowd' : 'rowl', cast: 'none' }); }
  for (let x = 14; x < W; x += 36) box('fpost', 'play', x + rr(-2, 2), 178, 3, 16, P.e1, { group: 'fpost' });
  for (const y of [182, 188]) box('frail', 'play', -24, y, W + 48, 1.5, P.e1, { group: 'frail', cast: 'none' });
  for (const [x, d] of [[150, 16], [330, 20], [220, 13]]) {
    ell('bale', 'play', x - d / 2, 204 - d, d, d, P.e3, { form: { kind: 'round', of: 'sphere' }, pattern: { kind: 'streaks', cell: 0.012 }, group: 'bale' });
  }
  done('Windmill', { key: { azimuth: 145, elevation: 40, behind: false, color: '#fff0d0', intensity: 1.25 }, fill: { near: 0.5, far: 0.6 }, haze: { color: '#c4d0e4', from: 0.12, to: 0.45 } });
}

// --- level 7: the chapel on Christmas Eve ------------------------------------------------------------------------
function Chapel() {
  begin(7);
  sky([P.n1, '#33335a', P.n2, '#4a4e7d', P.n3, '#6b739f'], [0, 28, 56, 84, 108, 128], 150);
  stars(30, 3, 104, P.n6);
  moon(60, 36, 20, P.n7);
  cloud(190, 44, 80, 9, P.n1, P.n3, true); cloud(330, 70, 60, 8, P.n2, P.n4, true);
  ridge('peaks', 'far', [122, 104, 112, 88, 100, 82, 98, 110, 94, 114, 122], P.n3, 156, { edge: CHIP(3, 12) });
  caps([122, 104, 112, 88, 100, 82, 98, 110, 94, 114, 122], P.n6);
  for (let i = 0; i < 16; i++) pine('mid', 12 + i * 24 + rr(-6, 6), 164 + rr(-2, 3), rr(20, 32), i % 3 ? P.g1 : P.g0);
  fill('snowfar', 'mid', 162, 184, P.n5, SNOW);
  fill('snow', 'play', 176, 230, P.n6, { ...SNOW, form: { kind: 'plane', pitch: 55 } }, 3);
  // the chapel: nave, tower, spire, cross
  const p = 'play', stone = P.n5;
  house(p, 262, 178, 56, 28, 18, stone, P.n7, { pattern: { kind: 'courses', cell: 0.022 }, roofPattern: 'none' });
  box('tower', p, 244, 104, 20, 74, stone, { pattern: { kind: 'courses', cell: 0.022 } });
  poly('spire', p, [[240, 105], [254, 70], [268, 105]], P.n7, { form: { kind: 'plane', pitch: 30 } });
  box('crossv', p, 253, 58, 2, 13, P.gold, { role: 'accent', emis: 90, group: 'cross' }); box('crossh', p, 250, 62, 8, 2, P.gold, { role: 'accent', emis: 90, group: 'cross' });
  win(p, 251, 114, 6, 10, P.gold, 0.08); box('pdoor', p, 249, 160, 10, 18, P.w1);
  for (const x of [272, 288, 304]) win(p, x, 158, 6, 13, P.gold, x === 288 ? 0.12 : 0);
  ell('wreath', p, 251, 152, 6, 6, P.g2, { form: { kind: 'round', of: 'sphere' } });
  // the village tree
  pine(p, 150, 184, 78, P.g1, { edge: SCAL(2.5, 6) });
  for (let i = 0; i < 14; i++) {
    const t = rr(0.2, 0.95), y = 184 - 78 + 76 * t, x = 150 + rr(-1, 1) * 26 * t * 0.8;
    box('bauble', p, x, y, 2, 2, i % 2 ? P.red : P.gold, { role: 'accent', emis: 100, group: i % 2 ? 'baur' : 'baug' });
  }
  poly('topstar', p, [[150, 100], [152, 104], [156, 105], [152, 107], [150, 111], [148, 107], [144, 105], [148, 104]], P.gold, { role: 'light', emis: 120 });
  for (const x of [100, 206]) pine(p, x, 182 + rr(0, 2), rr(36, 44), P.g0);
  lamp(206 + 22, 186, 28, P.gold, P.n1, 0.2); lamp(334, 186, 28, P.gold, P.n1, 0.2);
  poly('drift', p, [[16, 198], [70, 190], [130, 194], [180, 202], [100, 207]], P.n6, SNOW);
  poly('drift', p, [[200, 208], [262, 199], [340, 202], [366, 210], [280, 214]], P.n6, SNOW);
  snowfall(46);
  done('Chapel', { key: { azimuth: 135, elevation: 45, behind: false, color: '#b4c0f0', intensity: 0.75 }, fill: { near: 0.46, far: 0.52 }, haze: { color: '#585e8f', from: 0.12, to: 0.4 } });
}

const pickets = (plane, y, h, tone, skip = [0, 0]) => { for (let x = 4; x < W - 3; x += 6) if (x < skip[0] || x > skip[1]) { const d = rr(-1, 1); poly('picket', plane, [[x, y], [x, y - h + d + 1.5], [x + 1, y - h + d], [x + 2, y - h + d + 1.5], [x + 2, y]], tone, { group: 'picket', cast: 'none' }); } };
const grid = (plane, x, y, cols, rows, dx, dy, w, h, dark, lit, glow = 0.07) => { for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) lit(i, j) ? win(plane, x + i * dx, y + j * dy, w, h, P.gold, glow) : box('pane', plane, x + i * dx, y + j * dy, w, h, dark, { group: 'pane', cast: 'none' }); };
const cross = (plane, x, y, s) => { box('sign', plane, x, y, s, s, P.n7, { role: 'light', emis: 70 }); box('crv', plane, x + s * 0.38, y + s * 0.15, s * 0.24, s * 0.7, P.red, { group: 'cr', cast: 'none' }); box('crh', plane, x + s * 0.15, y + s * 0.38, s * 0.7, s * 0.24, P.red, { group: 'cr', cast: 'none' }); };

// --- level 9: their first house, a winter afternoon ---------------------------------------------------------------
function Home() {
  begin(9);
  sky([P.w2, '#c56f6e', P.w3, P.w4, P.w5, P.w6], [0, 24, 48, 74, 100, 124], 152);
  ell('sun', 'sky', 48, 100, 42, 42, P.n7, { role: 'light', emis: 125 });
  cloud(230, 34, 80, 11, P.w1, P.w4); cloud(120, 62, 60, 8, P.w2, P.w5); cloud(336, 76, 50, 7, P.w2, P.w5);
  ridge('rise', 'far', [142, 136, 140, 132, 138, 144, 134, 138, 142], P.w2, 160, { edge: SCAL(2.5, 7) });
  for (let i = 0; i < 7; i++) {  // the neighbours along the lane
    const x = 24 + i * 50 + rr(-4, 4), w = rr(22, 30), h = rr(10, 15);
    house('far', x, 152, w, h, rr(8, 11), i % 2 ? P.w1 : P.w0, P.n6, { roofPattern: 'none', pattern: 'none', chimney: i % 3 ? 0 : 0.6 });
    box('nwin', 'far', x + rr(4, w - 8), 152 - h + 3, 3, 4, P.w5, { role: 'accent', emis: 70, group: 'nwin' });
  }
  fill('snowfar', 'mid', 150, 182, P.n6, SNOW);
  bare('mid', 150, 172, 50, P.e0); bare('mid', 344, 174, 58, P.e0);
  fill('snow', 'play', 176, 230, P.n7, { ...SNOW, form: { kind: 'plane', pitch: 55 } }, 2.5);
  bare('play', 58, 186, 76, P.e0, 4);
  const p = 'play', top = house(p, 212, 178, 78, 38, 26, P.w6, P.red, { chimney: 0.72, chimneyTone: P.w2 });
  box('ridgesnow', p, 216, top - 2, 70, 4, P.n7, { form: 'relief', edge: ROUGH(1.5, 8), cast: 'none' });
  box('eavesnow', p, 208, 139, 86, 3, P.n7, { edge: SCAL(1.5, 5), cast: 'none' });
  box('chimsnow', p, 267, top - 8, 8, 3, P.n7, { cast: 'none' });
  smoke(271, top - 8, P.n6, 'play');
  for (const x of [220, 270]) { win(p, x, 150, 12, 11, P.gold, 0.1); box('sh', p, x - 4, 149, 3, 13, P.g1, { group: 'sh' }); box('sh', p, x + 13, 149, 3, 13, P.g1, { group: 'sh' }); box('sill', p, x - 1, 161, 14, 2, P.n7, { group: 'sill' }); }
  box('door', p, 246, 154, 11, 24, P.g1); box('knob', p, 254, 166, 1, 2, P.gold, { role: 'accent', emis: 60 }); box('step', p, 243, 177, 17, 3, P.n5);
  quad('ladder', p, 300, 180, 293, 124, 0.7, P.e2); quad('ladder', p, 308, 180, 301, 124, 0.7, P.e2);
  for (let k = 0; k < 6; k++) quad('rung', p, 300 - k * 1.2, 172 - k * 9, 308 - k * 1.2, 172 - k * 9, 0.6, P.e2);
  poly('path', p, [[245, 180], [258, 180], [276, 222], [228, 222]], P.n5, { form: { kind: 'plane', pitch: 55 }, cast: 'none', edge: ROUGH(1.5, 8) });
  pickets(p, 190, 11, P.n6, [224, 276]); box('prail', p, 4, 184, 220, 1.5, P.n5, { cast: 'none', group: 'prail' }); box('prail', p, 280, 184, 100, 1.5, P.n5, { cast: 'none', group: 'prail' });
  poly('drift', p, [[60, 204], [110, 196], [170, 199], [206, 208], [120, 212]], P.n6, SNOW);
  done('Home', { key: { azimuth: 160, elevation: 22, behind: true, color: '#ffe6cc', intensity: 1.0 }, fill: { near: 0.66, far: 0.66 }, haze: { color: '#c4a8cc', from: 0.12, to: 0.4 } });
}

// --- level 10: the night their daughter was born -----------------------------------------------------------------
function Birth() {
  begin(10);
  sky([P.n0, '#222240', P.n1, '#33335a', P.n2, '#4a4e7d'], [0, 26, 54, 82, 110, 132], 160);
  stars(30, 3, 108, P.n5);
  moon(60, 40, 26, P.n7);
  cloud(170, 34, 80, 9, P.n0, P.n2, true); cloud(320, 62, 64, 8, P.n1, P.n3, true);
  for (let i = 0; i < 9; i++) {  // the sleeping town
    const x = 12 + i * 40 + rr(-3, 3), w = rr(22, 30), h = rr(14, 26);
    house('far', x, 172, w, h, rr(7, 11), i % 2 ? P.n2 : P.n1, P.n4, { roofPattern: 'none', pattern: 'none', chimney: i % 3 ? 0 : 0.3 });
    if (i % 2) box('nwin', 'far', x + rr(4, w - 8), 172 - h + 4, 3, 4, P.w4, { role: 'accent', emis: 70, group: 'nwin' });
  }
  const m = 'mid';  // the clock tower
  box('tower', m, 96, 92, 22, 86, P.n2, { pattern: { kind: 'courses', cell: 0.024 } });
  poly('spire', m, [[92, 93], [107, 62], [122, 93]], P.n4, { form: { kind: 'plane', pitch: 30 } });
  box('belt', m, 94, 122, 26, 2, P.n3); ell('clock', m, 100, 101, 14, 14, P.w6, { role: 'light', emis: 100 });
  box('hand', m, 106.5, 103, 1, 6, P.n0, { cast: 'none' }); box('hand', m, 107, 107.5, 4, 1, P.n0, { cast: 'none' });
  fill('snowfar', m, 170, 190, P.n4, SNOW);
  const p = 'play';  // the maternity ward
  box('ward', p, 182, 118, 104, 60, P.n4, { pattern: { kind: 'courses', cell: 0.026 } });
  box('parapet', p, 178, 113, 112, 6, P.n6, { edge: ROUGH(1, 8) });
  grid(p, 190, 126, 6, 3, 16, 16, 8, 9, P.n1, (i, j) => (i * 3 + j * 5) % 4 === 0 || (i === 4 && j === 1));
  box('canopy', p, 222, 158, 24, 3, P.n6); win(p, 227, 162, 14, 16, P.w5, 0.14);
  cross(p, 226, 96, 16);
  fill('snow', p, 178, 230, P.n5, { ...SNOW, form: { kind: 'plane', pitch: 55 } }, 2.5);
  lamp(56, 188, 32, P.gold, P.n0, 0.2); lamp(150, 188, 32, P.gold, P.n0, 0.2); lamp(318, 188, 32, P.gold, P.n0, 0.2);
  pine(p, 128, 186, 44, P.g0); pine(p, 300, 190, 30, P.g0);
  poly('drift', p, [[30, 204], [90, 197], [160, 200], [200, 208], [110, 212]], P.n5, SNOW);
  snowfall(52);
  done('Birth', { key: { azimuth: 150, elevation: 45, behind: false, color: '#b4c0f0', intensity: 0.7 }, fill: { near: 0.44, far: 0.5 }, haze: { color: '#3d3f6b', from: 0.12, to: 0.45 } });
}

// --- level 11: forty winters on, the park at sunset --------------------------------------------------------------
function Anniversary() {
  begin(11);
  sky([P.n3, '#6b4f7a', P.w1, P.w2, P.w3, P.w4, P.w5], [0, 18, 38, 62, 88, 110, 128], 156);
  ell('sun', 'sky', 100, 118, 44, 44, P.w6, { role: 'light', emis: 125 });
  cloud(60, 34, 70, 10, P.w0, P.w2); cloud(290, 56, 84, 11, P.w1, P.w4); cloud(190, 82, 54, 7, P.w2, P.w5);
  ridge('hills', 'far', [140, 128, 136, 122, 132, 142, 126, 134, 140], P.w1, 162, { edge: SCAL(3, 8) });
  ridge('wood', 'mid', [152, 146, 150, 142, 148, 154, 144, 150, 152], P.n3, 170, { edge: SCAL(3, 7) });
  fill('snowfar', 'mid', 162, 186, P.n6, SNOW);
  bare('mid', 176, 176, 48, P.w0); bare('mid', 96, 174, 54, P.w0);
  const p = 'play';
  fill('snow', p, 180, 230, P.n7, { ...SNOW, form: { kind: 'plane', pitch: 55 } }, 2.5);
  bare(p, 52, 188, 76, P.w0, 4); bare(p, 334, 188, 70, P.w0, 4);
  // the bandstand
  box('base', p, 234, 178, 58, 5, P.n6, { pattern: { kind: 'courses', cell: 0.014 } });
  for (const x of [238, 262, 286]) box('col', p, x, 138, 2.5, 40, P.n7, { form: { kind: 'round', of: 'cylinder' }, group: 'col' });
  for (let x = 240; x < 288; x += 4) box('bal', p, x, 168, 1, 10, P.n6, { group: 'bal', cast: 'none' });
  box('handrail', p, 238, 166, 50, 2, P.n7, { cast: 'none' });
  poly('broof', p, [[228, 140], [246, 122], [280, 122], [298, 140]], P.red, { form: { kind: 'plane', pitch: 40 }, pattern: { kind: 'scales', cell: 0.02 } });
  poly('bcap', p, [[246, 123], [263, 110], [280, 123]], P.red, { form: { kind: 'plane', pitch: 30 } });
  box('bsnow', p, 244, 120, 38, 3, P.n7, { edge: SCAL(1.5, 5), cast: 'none' }); box('valance', p, 230, 139, 66, 3, P.w6, { edge: SCAL(1.5, 4), cast: 'none' });
  box('finial', p, 262, 102, 2, 8, P.gold, { role: 'accent', emis: 80 });
  lamp(210, 188, 30, P.gold, P.w0, 0.2); lamp(318, 188, 30, P.gold, P.w0, 0.2);
  // a bench and the frozen pond
  box('bseat', p, 150, 184, 26, 2, P.e2, { cast: 'none' }); box('bback', p, 150, 177, 26, 4, P.e2, { pattern: { kind: 'boards', cell: 0.01 }, cast: 'none' });
  for (const x of [152, 172]) box('bleg', p, x, 181, 2, 8, P.e0, { group: 'bleg', cast: 'none' });
  ell('pond', p, 40, 196, 130, 14, P.n5, { form: { kind: 'plane', pitch: 70 }, gloss: 0.6, cast: 'none', edge: ROUGH(1.5, 8) });
  for (const [x, y, w] of [[70, 200, 30], [110, 204, 22], [92, 207, 16]]) poly('glint', p, [[x, y], [x + w * 0.3, y - 1], [x + w, y], [x + w * 0.6, y + 1]], P.w5, { group: 'glint', cast: 'none' });
  done('Anniversary', { key: { azimuth: 155, elevation: 20, behind: true, color: '#ffe0c4', intensity: 1.0 }, fill: { near: 0.66, far: 0.64 }, haze: { color: '#b9a0c8', from: 0.12, to: 0.4 } });
}

// --- level 12: the goodbye, a grey snowy afternoon ---------------------------------------------------------------
function Hospital() {
  begin(12);
  sky([P.n3, '#6b739f', P.n4, '#94a0c4', P.n5], [0, 30, 62, 96, 126], 156);
  ell('sun', 'sky', 304, 30, 22, 22, P.n6, {});
  cloud(120, 40, 110, 14, P.n3, P.n4, true); cloud(300, 74, 90, 12, P.n4, P.n5, true); cloud(40, 86, 70, 9, P.n4, P.n5, true);
  ridge('hills', 'far', [150, 142, 148, 138, 146, 152, 140, 146, 150], P.n4, 168, { edge: SCAL(3, 8) });
  fill('snowfar', 'mid', 162, 186, P.n6, SNOW);
  bare('mid', 120, 176, 44, P.n2); bare('mid', 322, 176, 40, P.n2);
  const p = 'play';
  box('main', p, 176, 92, 124, 86, P.n6, { pattern: { kind: 'panels', cell: 0.06 } });
  box('wing', p, 148, 136, 30, 42, P.n5, { pattern: { kind: 'panels', cell: 0.06 } });
  box('mroof', p, 172, 87, 132, 6, P.n7, { edge: ROUGH(1, 8) }); box('wroof', p, 145, 131, 33, 6, P.n7, { edge: ROUGH(1, 8) });
  grid(p, 184, 100, 8, 4, 14.5, 13, 8, 8, P.n3, (i, j) => i === 5 && j === 1, 0.1);
  grid(p, 154, 144, 2, 2, 11, 14, 6, 7, P.n3, () => false);
  box('canopy', p, 224, 152, 28, 4, P.n7); box('doors', p, 229, 156, 18, 22, P.n4); box('split', p, 237.5, 156, 1, 22, P.n3, { cast: 'none' });
  cross(p, 232, 134, 12);
  fill('snow', p, 178, 230, P.n7, { ...SNOW, form: { kind: 'plane', pitch: 55 } }, 2.5);
  poly('path', p, [[230, 180], [246, 180], [262, 222], [216, 222]], P.n5, { form: { kind: 'plane', pitch: 55 }, cast: 'none', edge: ROUGH(1.5, 8) });
  bare(p, 44, 188, 70, P.n2, 4); bare(p, 348, 188, 72, P.n2, 4);
  lamp(124, 188, 30, P.n7, P.n2, 0.16); lamp(322, 188, 30, P.n7, P.n2, 0.16);
  box('bseat', p, 76, 186, 26, 2, P.n3, { cast: 'none' }); box('bback', p, 76, 179, 26, 4, P.n3, { cast: 'none' });
  for (const x of [78, 98]) box('bleg', p, x, 183, 2, 8, P.n2, { group: 'bleg', cast: 'none' });
  poly('drift', p, [[20, 206], [80, 198], [150, 201], [190, 210], [100, 214]], P.n6, SNOW);
  snowfall(60);
  done('Hospital', { key: { azimuth: 110, elevation: 55, behind: false, color: '#e4eaf6', intensity: 0.95 }, fill: { near: 0.58, far: 0.62 }, haze: { color: '#a9b6d3', from: 0.1, to: 0.45 } });
}

// --- tutorial: the forest ----------------------------------------------------------------------------------------
function Forest() {
  begin(1);
  sky([P.g3, P.g4, '#dcdfa8', P.w6, '#dcdfa8', P.g4, P.g3], [0, 30, 58, 84, 126, 150, 172], 230);
  const trunk = (plane, x, w, lean, tone, bough) => {
    const top = x + lean;
    poly('trunk', plane, [[x - w * 1.7, 216], [x - w * 0.75, 176], [x - w * 0.5 + lean * 0.4, 110], [top - w * 0.45, -4], [top + w * 0.45, -4], [x + w * 0.5 + lean * 0.4, 110], [x + w * 0.75, 176], [x + w * 1.7, 216]],
      tone, { form: { kind: 'round', of: 'cylinder' }, pattern: plane === 'play' ? { kind: 'streaks', cell: 0.02, along: 'v' } : 'none', group: `trunk${plane}` });
    if (bough) for (const sd of [-1, 1]) {
      const y = rr(70, 124), len = rr(28, 46), bw = Math.max(1, w / 4), bx = x + lean * 0.4 + sd * w * 0.3, U = [], D = [];
      for (let i = 0; i <= 5; i++) { const t = i / 5, px = bx + sd * len * 0.75 * t, py = y - len * (0.2 * t + 0.8 * t * t), ww = bw * (1 - 0.8 * t) + 0.5; U.push([px - sd * ww * 0.4, py - ww]); D.push([px + sd * ww * 0.4, py + ww]); }
      poly('bough', plane, [...U, ...D.reverse()], tone, { group: `bough${plane}`, cast: 'none' });
    }
  };
  for (let i = 0; i < 9; i++) trunk('far', 22 + i * 41 + rr(-8, 8), rr(4, 6), rr(-6, 6), P.g3, false);
  for (let i = 0; i < 6; i++) trunk('mid', 36 + i * 60 + rr(-12, 12), rr(7, 10), rr(-9, 9), P.g2, true);
  for (let i = 0; i < 9; i++) { const x = 20 + i * 42 + rr(-8, 8), d = rr(18, 30); ell('bush', 'mid', x - d / 2, 196 - d * 0.6, d, d * 0.7, P.g2, { form: 'relief', edge: SCAL(2, 5), group: 'bush' }); }
  for (const [x, w, l] of [[70, 15, -8], [178, 13, 6], [262, 17, 10], [340, 12, -6]]) trunk('play', x, w, l, P.g1, true);
  const hang = (id, plane, y, amp, tone) => poly(id, plane, [[-24, -4], [408, -4], ...lineRev(y, amp)], tone, { form: 'relief', edge: SCAL(4, 9), cast: 'none' });
  hang('leavesfar', 'mid', 40, 6, P.g2); hang('leaves', 'play', 24, 6, P.g1);
  for (const [x, h] of [[44, 34], [152, 50], [232, 28], [326, 42], [104, 22]]) quad('vine', 'play', x, 22, x + rr(-2, 2), 22 + h, 0.6, P.g1);
  fill('floor', 'play', 198, 230, P.g1, { form: 'relief', edge: SCAL(2.5, 6), pattern: { kind: 'clumps', cell: 0.03 }, cast: 'none' }, 3);
  for (let x = 16; x < W - 10; x += rr(26, 44)) for (const k of [-2, -1, 0, 1, 2]) quad('fern', 'play', x, 202, x + k * 4.5, 191 + Math.abs(k) * 2.5, 0.8, P.g2);
  done('Forest', { key: { azimuth: 100, elevation: 45, behind: true, color: '#fff4c0', intensity: 1.2 }, fill: { near: 0.42, far: 0.6 }, haze: { color: '#c8d8a0', from: 0.2, to: 0.7 } });
}

// --- intro: the hospital room at night (not tiled) ---------------------------------------------------------------
function Room() {
  begin(13);
  const f = 'far', m = 'mid', p = 'play';
  box('wall', f, -24, 0, W + 48, 152, P.n2, { cast: 'none' });
  box('skirt', f, -24, 150, W + 48, 18, P.n1, { cast: 'none' }); box('skirtlip', f, -24, 150, W + 48, 1.5, P.n3, { cast: 'none' });
  // the window: night sky, hills, a crescent moon
  box('frame', m, 48, 10, 102, 88, P.n6); box('night', m, 52, 14, 94, 80, P.n0, { cast: 'none' });
  for (const [x, y] of [[60, 22], [74, 40], [88, 26], [66, 58], [108, 20], [114, 62], [136, 50], [140, 24], [104, 44]]) box('star', m, x, y, 1, 1, P.n5, { role: 'accent', emis: 60, group: 'star' });
  poly('hills', m, [[52, 80], [66, 74], [82, 78], [100, 70], [120, 76], [146, 72], [146, 94], [52, 94]], P.n1, { cast: 'none' });
  ell('moon', m, 116, 26, 16, 16, P.w6, { role: 'light', emis: 120 }); ell('bite', m, 112, 23, 14, 14, P.n0, { cast: 'none' });
  box('mullv', m, 98, 14, 2, 80, P.n6); box('mullh', m, 52, 53, 94, 2, P.n6); box('sill', m, 44, 98, 110, 4, P.n7);
  for (const x of [28, 148]) box('curtain', m, x, 8, 24, 98, P.n3, { form: { kind: 'flat', ridged: { along: 'v', period: 0.028, profile: 'round' } }, group: 'curtain' });
  box('pole', m, 24, 4, 152, 3, P.n4);
  box('floor', p, -24, 168, W + 48, 60, P.n1, { form: { kind: 'plane', pitch: 62 }, pattern: { kind: 'boards', cell: 0.05, along: 'u' }, cast: 'none' });
  poly('moonlight', p, [[64, 170], [132, 170], [246, 216], [112, 216]], P.n3, { form: { kind: 'plane', pitch: 62 }, cast: 'none', edge: ROUGH(1.5, 8) });
  // nightstand, flower, photograph
  box('stand', p, 86, 140, 32, 34, P.e1, { pattern: { kind: 'boards', cell: 0.03 } }); box('top', p, 84, 138, 36, 3, P.e2);
  box('drawer', p, 90, 150, 24, 10, P.e0); box('knob', p, 101, 154, 2, 2, P.gold, { role: 'accent', emis: 60 });
  box('vase', p, 92, 128, 5, 10, P.n6, { form: { kind: 'round', of: 'cylinder' } }); quad('stem', p, 94.5, 128, 95, 117, 0.6, P.g2);
  ell('flower', p, 92, 112, 6, 6, P.red, { form: { kind: 'round', of: 'sphere' } });
  box('book', p, 102, 135, 13, 3, P.w1);
  box('photo', m, 380 / 1.5, 52 / 1.5, 40 / 1.5, 40 / 1.5, P.gold, { form: 'relief' }); box('pic', m, 384 / 1.5, 56 / 1.5, 32 / 1.5, 32 / 1.5, P.n1, { cast: 'none' });  // build.mjs lays the wedding photo in here
  // the bed, Mary asleep
  box('head', p, 194, 116, 6, 62, P.n4, { form: { kind: 'round', of: 'cylinder' } }); box('footb', p, 346, 134, 5, 44, P.n4, { form: { kind: 'round', of: 'cylinder' } });
  box('mattress', p, 200, 150, 146, 14, P.n6, { form: { kind: 'round', of: 'cylinderX' } });
  for (const x of [204, 340]) box('bedleg', p, x, 164, 3, 12, P.n3, { group: 'bedleg' });
  poly('pillow', p, [[203, 150], [205, 140], [212, 137], [230, 137], [236, 141], [236, 150]], P.n7, { form: 'relief' });
  ell('face', p, 220, 134, 14, 14, P.e4, { form: { kind: 'round', of: 'sphere' } });
  poly('hair', p, [[219, 141], [218, 135], [222, 131], [229, 131], [226, 135], [224, 142], [221, 146]], P.n7, { form: 'relief', cast: 'none' });
  box('eye', p, 229, 141, 3, 1, P.e1, { cast: 'none' });
  poly('blanket', p, [[236, 152], [240, 138], [272, 133], [320, 131], [344, 138], [347, 153]], P.n4, { form: 'relief', edge: ROUGH(1, 10) });
  box('sheet', p, 236, 146, 24, 5, P.n7, { form: 'relief', cast: 'none' });
  // drip stand and heart monitor
  box('drip', p, 185, 60, 1.5, 118, P.n5, { cast: 'none' }); box('dripfoot', p, 179, 176, 14, 2, P.n5, { cast: 'none' }); box('hook', p, 181, 60, 12, 1.5, P.n5, { cast: 'none' });
  box('bag', p, 189, 63, 8, 16, P.n6, { form: 'relief' });
  box('mpole', p, 365, 100, 2, 78, P.n4, { cast: 'none' }); box('mfoot', p, 357, 176, 18, 2, P.n4, { cast: 'none' });
  box('monitor', p, 334, 60, 46, 40, P.n5, { form: 'relief' }); box('screen', p, 337, 63, 40, 34, P.n0, { cast: 'none' });
  const tr = [[339, 82], [348, 82], [351, 76], [354, 90], [357, 70], [360, 84], [363, 82], [375, 82]];
  for (let i = 1; i < tr.length; i++) quad('trace', p, ...tr[i - 1], ...tr[i], 0.6, P.teal, { role: 'accent', emis: 110 });
  const at = frame / N * (tr.length - 1), k = Math.min(tr.length - 2, Math.floor(at)), q = at - k;
  box('blip', p, tr[k][0] + (tr[k + 1][0] - tr[k][0]) * q - 1, tr[k][1] + (tr[k + 1][1] - tr[k][1]) * q - 1, 3, 3, P.n7, { role: 'accent', emis: 130 });
  box('led', p, frame < N / 2 ? 340 : OFF, 90, 5, 3, P.gold, { role: 'accent', emis: 100 });
  lampList().push({ x: 0.93, y: 0.37, radius: 0.16, color: P.teal, plane: 'play' }, { x: 0.26, y: 0.25, radius: 0.3, color: '#a9b6d3', plane: 'mid' });
  done('Room', { key: { azimuth: 150, elevation: 40, behind: false, color: '#aab8ee', intensity: 0.75 }, fill: { near: 0.44, far: 0.48 }, haze: { color: '#3d3f6b', from: 0, to: 0.06 } });
}

export const SCENES = { Cabin, Fair, Hollow, Station, Windmill, Chapel, Home, Birth, Anniversary, Hospital, Forest, Room };
