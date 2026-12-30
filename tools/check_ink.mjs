// Checks the writing: compiles every .ink file and plays each scene many times with random choices.
// Run from the repo folder: node tools/check_ink.mjs
import fs from 'node:fs';
import { Script } from '../src/story.js';
import { parseInk } from '../src/inkmap.js';

const files = JSON.parse(fs.readFileSync('content/ink/files.json', 'utf8'));
const cast = JSON.parse(fs.readFileSync('content/cast.json', 'utf8'));
const sources = files.map((file) => ({ file, text: fs.readFileSync(`content/ink/${file}`, 'utf8') }));
const unlisted = fs.readdirSync('content/ink').filter((f) => f.endsWith('.ink') && !files.includes(f));
if (unlisted.length) { console.error('Not in files.json:', unlisted.join(', ')); process.exitCode = 1; }

for (const scene of sources.flatMap((s) => parseInk(s.text, s.file))) {
  const costs = new Set();
  let once = false;
  for (let run = 0; run < 100; run++) {
    const script = new Script(sources, cast);
    for (const [visit, hour] of [[1, run % 2 ? 21 : 9], [2, 9], [3, 21]]) {
      script.begin(scene.id, { hour });
      for (let step = 0, item; (item = script.next()); step++) {
        if (step > 2000) throw new Error(`${scene.id} never ends`);
        if (item.choices) script.choose(Math.floor(Math.random() * item.choices.length));
      }
      if (script.problem && visit === 1) throw new Error(`${scene.id}: ${script.problem}`);
      if (script.problem) { once = true; break; } // its one-time choices are used up
      costs.add(script.minutes);
    }
  }
  const list = [...costs].sort((a, b) => a - b);
  const cost = list.length > 4 ? `${list[0]} to ${list.at(-1)}` : list.join(' or ');
  if (scene.upTo && list.at(-1) > scene.minutes) { console.error(`${scene.id} can cost ${list.at(-1)} min, but says total ${scene.minutes}`); process.exitCode = 1; }
  console.log(`ok  ${scene.id} (${scene.file}) costs ${cost} min${once ? ' · can only be played once a day' : ''}`);
}
