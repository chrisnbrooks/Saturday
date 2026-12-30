// The text box: types out lines, shows choices, and reports how many game minutes the scene cost.
const CHARS_PER_SECOND = 45;

export class Dialogue {
  constructor(box, script) {
    this.box = box; this.script = script;
    this.open = false; this.choices = null; this.selected = 0; this.typing = null;
    this.instant = matchMedia('(prefers-reduced-motion: reduce)').matches;
    box.addEventListener('click', (e) => {
      const b = e.target.closest('button');
      if (b) this.pick(+b.dataset.i); else if (!this.choices) this.advance();
    });
  }

  start(scene, { vars = {}, atTop = false, onMinutes = () => {}, onEnd = () => {} } = {}) {
    this.script.begin(scene, vars);
    this.onMinutes = onMinutes; this.onEnd = onEnd; this.counted = 0;
    this.open = true; this.choices = null;
    this.box.classList.toggle('top', atTop);
    this.box.hidden = false;
    this.show();
  }

  show() {
    const item = this.script.next();
    // A new part of the scene with its own cost just started
    if (this.script.minutes > this.counted) { this.onMinutes(this.script.minutes - this.counted); this.counted = this.script.minutes; }
    if (!item) return this.close();
    if (item.choices) return this.showChoices(item.choices);
    this.choices = null;
    this.box.replaceChildren();
    if (item.speaker) this.box.append(el('p', 'speaker', item.speaker));
    // The untyped part is laid out but invisible, so words never jump to a new line mid-typing
    const p = el('p', 'line'), done = el('span', '', ''), rest = el('span', 'rest', item.text);
    p.append(done, rest);
    this.box.append(p, el('span', 'more', '▼'));
    this.box.scrollTop = 0;
    this.typing = { text: item.text, done, rest, n: 0 };
    if (this.instant) this.finishTyping();
    else this.box.classList.add('typing');
  }

  showChoices(list) {
    this.choices = list; this.selected = 0;
    // Keep the last line on screen above the choices, so you can see what you're answering
    this.box.querySelector('.more')?.remove();
    this.box.querySelector('.choices')?.remove();
    const wrap = el('div', 'choices');
    list.forEach((t, i) => { const b = el('button', '', t); b.type = 'button'; b.dataset.i = i; wrap.append(b); });
    this.box.append(wrap);
    this.highlight();
  }

  highlight() {
    this.box.querySelectorAll('.choices button').forEach((b, i) => {
      b.classList.toggle('on', i === this.selected);
      if (i === this.selected && i > 0) b.scrollIntoView({ block: 'nearest' });
    });
  }

  finishTyping() {
    const t = this.typing; if (!t) return;
    t.done.textContent = t.text; t.rest.textContent = '';
    this.typing = null; this.box.classList.remove('typing');
    // If a choice comes straight after this line, show it right away
    const s = this.script.story;
    if (!s.canContinue && s.currentChoices.length) this.show();
  }

  update(dt) {
    const t = this.typing; if (!t) return;
    t.n += dt * CHARS_PER_SECOND;
    if (t.n >= t.text.length) return this.finishTyping();
    const n = Math.floor(t.n);
    t.done.textContent = t.text.slice(0, n); t.rest.textContent = t.text.slice(n);
  }

  // The action button / E / Space / Enter
  advance() {
    if (!this.open) return;
    if (this.typing) this.finishTyping();
    else if (this.choices) this.pick(this.selected);
    else this.show();
  }

  move(dir) {
    if (!this.choices) return;
    const n = this.choices.length;
    if (dir === 'up') this.selected = (this.selected + n - 1) % n;
    if (dir === 'down') this.selected = (this.selected + 1) % n;
    this.highlight();
  }

  pick(i) {
    if (!this.choices || !(i in this.choices)) return;
    this.choices = null;
    this.script.choose(i);
    this.show();
  }

  close() {
    this.open = false; this.choices = null; this.typing = null;
    this.box.hidden = true; this.box.replaceChildren();
    this.onEnd(this.script.minutes);
  }
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
