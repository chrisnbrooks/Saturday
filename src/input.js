// Keyboard (arrows / WASD) and the on-screen d-pad, merged into one set of held directions.
const KEYS = {
  ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right',
  w: 'up', s: 'down', a: 'left', d: 'right', W: 'up', S: 'down', A: 'left', D: 'right',
};

export function createInput(padButtons) {
  const held = new Set();
  addEventListener('keydown', (e) => { if (KEYS[e.key]) { held.add(KEYS[e.key]); e.preventDefault(); } });
  addEventListener('keyup', (e) => { if (KEYS[e.key]) held.delete(KEYS[e.key]); });
  addEventListener('blur', () => held.clear());
  for (const b of padButtons) {
    const k = b.dataset.k;
    const on = (e) => { e.preventDefault(); held.add(k); b.classList.add('on'); };
    const off = (e) => { e.preventDefault(); held.delete(k); b.classList.remove('on'); };
    b.addEventListener('pointerdown', on);
    ['pointerup', 'pointerleave', 'pointercancel'].forEach((t) => b.addEventListener(t, off));
  }
  return held;
}
