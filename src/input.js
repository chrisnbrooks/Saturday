// Keyboard (arrows / WASD) and the on-screen d-pad, merged into one set of held directions.
// onPress(dir) and onAction() fire once per press; the text box uses them for choices and "next".
const KEYS = {
  ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right',
  w: 'up', s: 'down', a: 'left', d: 'right', W: 'up', S: 'down', A: 'left', D: 'right',
};

const ACTION = new Set(['e', 'E', ' ', 'Enter']);

export function createInput(padButtons, { onPress = () => {}, onAction = null } = {}) {
  const held = new Set();
  addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (KEYS[e.key]) {
      if (!e.repeat) onPress(KEYS[e.key]);
      held.add(KEYS[e.key]); e.preventDefault();
    } else if (onAction && ACTION.has(e.key) && !e.target.closest?.('a')) {
      e.preventDefault();
      if (!e.repeat) onAction();
    }
  });
  addEventListener('keyup', (e) => { if (KEYS[e.key]) held.delete(KEYS[e.key]); });
  addEventListener('blur', () => held.clear());
  for (const b of padButtons) {
    const k = b.dataset.k;
    const on = (e) => { e.preventDefault(); onPress(k); held.add(k); b.classList.add('on'); };
    const off = (e) => { e.preventDefault(); held.delete(k); b.classList.remove('on'); };
    b.addEventListener('pointerdown', on);
    ['pointerup', 'pointerleave', 'pointercancel'].forEach((t) => b.addEventListener(t, off));
  }
  return held;
}
