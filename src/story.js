// Runs the ink writing. Joins every .ink file into one story (so scenes can jump between files and
// remember what happened earlier in the day), then hands lines and choices to whoever is showing them.
// The ink is compiled right here in the browser, so there is no build step and nothing to go stale.
import { Compiler } from '../vendor/inkjs/ink-full.js';

export function compileInk(sources) {
  const problems = [];
  const text = sources.map((s) => s.text).join('\n');
  // Turn "line 41" of the joined text back into a file name and line
  const locate = (msg) => msg.replace(/line (\d+)/, (_, n) => {
    let line = +n;
    for (const s of sources) {
      const count = s.text.split('\n').length;
      if (line <= count) return `${s.file} line ${line}`;
      line -= count;
    }
    return `line ${n}`;
  });
  let story = null;
  try {
    story = new Compiler(text, { errorHandler: (msg, type) => { if (type === 2) problems.push(locate(msg)); } }).Compile();
  } catch (e) {
    if (!problems.length) problems.push(e.message);
  }
  if (problems.length) throw new Error('Ink problem: ' + problems.join(' · '));
  return story;
}

export class Script {
  constructor(sources, cast = []) {
    this.story = compileInk(sources);
    this.cast = new Set(cast.map((c) => c.toLowerCase()));
    this.minutes = 0;
    this.problem = null;   // set if a scene breaks while playing; the scene then ends instead of freezing the game
    this.story.onError = (msg, type) => { if (type === 2) { this.problem = msg; console.error(msg); } else console.warn(msg); };
  }

  has(scene) { return !!this.story.KnotContainerWithName(scene); }

  begin(scene, vars = {}) {
    if (!this.has(scene)) throw new Error(`No scene called "${scene}"`);
    for (const [k, v] of Object.entries(vars)) this.story.variablesState[k] = v;
    this.minutes = 0; this.problem = null;
    this.story.ChoosePathString(scene);
  }

  // Next thing to show: { speaker, text } for a line, { choices } when the player must pick, null at the end.
  next() {
    const s = this.story;
    while (s.canContinue) {
      const text = s.Continue().trim();
      for (const tag of s.currentTags || []) {
        const m = tag.match(/^minutes:\s*(\d+(?:\.\d+)?)/);
        if (m) this.minutes += +m[1];
      }
      if (text) return this.line(text);
    }
    return s.currentChoices.length ? { choices: s.currentChoices.map((c) => c.text) } : null;
  }

  choose(i) { this.story.ChooseChoiceIndex(i); }

  // "Mom: You up?" -> speaker + text, but only for names in content/cast.json,
  // so a description such as "One thing: it's hot" stays whole.
  line(text) {
    const m = text.match(/^([^:]{1,24}):\s+(.+)$/s);
    return m && this.cast.has(m[1].trim().toLowerCase())
      ? { speaker: m[1].trim(), text: m[2] } : { speaker: null, text };
  }
}

export async function loadScript() {
  const get = async (url) => {
    const r = await fetch(url, { cache: 'no-store' });
    if (!r.ok) throw new Error('Could not load ' + url);
    return r;
  };
  const [files, cast] = await Promise.all(['content/ink/files.json', 'content/cast.json'].map(async (u) => (await get(u)).json()));
  const sources = await Promise.all(files.map(async (file) => ({ file, text: await (await get('content/ink/' + file)).text() })));
  return new Script(sources, cast);
}
