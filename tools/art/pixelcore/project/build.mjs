// Builds backgrounds as loops of N frames: node build.mjs [Scene ...] [--install]. Needs the page served
// (serve.mjs --port $PX_PORT) and CHROME set. Writes out/<Scene>.png, the frames stacked top to bottom (BG/BG.gd
// plays them); --install copies each into the game.
import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdirSync } from 'node:fs';
import { SCENES } from './scenes.mjs';
import { Beach } from './beach.mjs';
import { N, setFrameIndex } from './lib.mjs';

const S = new URL('../../../../.claude/skills/pixelcore/scripts/', import.meta.url).pathname;
const DEST = { Forest: 'assets/third_party/jungle/BACKGROUND.png', Room: 'themes/hospital/room.png' };
const ALL = { Beach, ...SCENES };
const args = process.argv.slice(2), install = args.includes('--install');
const names = args.filter((a) => !a.startsWith('--'));
const run = (script, a) => execFileSync('node', [S + script, ...a], { encoding: 'utf8' });
mkdirSync('out/frames', { recursive: true });

for (const name of names.length ? names : Object.keys(ALL)) {
  for (let f = 0; f < N; f++) {
    setFrameIndex(f);
    ALL[name]();
    const plan = run('refkit.mjs', ['plan', '--brief', `briefs/${name}.json`, '--out', `plans/${name}.json`]);
    for (const l of plan.split('\n')) if (/invalid|missing|contradiction/.test(l)) console.log(' ', l);
    const shot = run('shot.mjs', [`index.html?forms=1&scene=${name}&f=${f}`, '--out', `out/frames/${name}_${f}.png`, '--t', '0', '--strict']);
    if (!/strict: OK/.test(shot)) console.log(' ', shot.trim());
  }
  console.log(execFileSync('python3', ['stitch.py', name, String(N)], { encoding: 'utf8' }).trim());
  if (install) copyFileSync(`out/${name}.png`, `../../../../${DEST[name] ?? `themes/${name.toLowerCase()}/BACKGROUND.png`}`);
}
