import { parseInk, toMermaid } from './inkmap.js';

const MERMAID = 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
const $ = (id) => document.getElementById(id);

async function load() {
  const files = await (await fetch('content/ink/files.json', { cache: 'no-store' })).json();
  const scenes = [];
  for (const f of files) {
    const res = await fetch(`content/ink/${f}`, { cache: 'no-store' });
    if (!res.ok) { $('status').textContent = `Couldn't load ${f}`; continue; }
    scenes.push(...parseInk(await res.text(), f));
  }
  return scenes;
}

async function main() {
  let scenes, mermaid;
  try {
    [scenes, { default: mermaid }] = await Promise.all([load(), import(MERMAID)]);
  } catch (e) {
    $('status').textContent = `Story map failed to load: ${e.message}`;
    return;
  }
  mermaid.initialize({
    startOnLoad: false, theme: 'base', securityLevel: 'strict',
    flowchart: { htmlLabels: true, curve: 'basis', nodeSpacing: 24, rankSpacing: 34 },
    themeVariables: {
      fontFamily: 'ui-monospace, Menlo, monospace', fontSize: '13px',
      lineColor: '#8a7a90', clusterBkg: '#1f1729', clusterBorder: '#5a3b4a', titleColor: '#e3a94c',
    },
  });

  const sel = $('scene');
  const total = scenes.reduce((m, s) => m + (s.minutes || 0), 0);
  sel.innerHTML = `<option value="">All scenes (${scenes.length})</option>` + scenes.map((s) =>
    `<option value="${s.id}">${s.title}${s.minutes != null ? ` · ${s.minutes} min` : ''} — ${s.file}</option>`).join('');
  const fromHash = decodeURIComponent(location.hash.slice(1));
  if (scenes.some((s) => s.id === fromHash)) sel.value = fromHash;

  let n = 0;
  async function draw() {
    const only = sel.value || null;
    history.replaceState(null, '', only ? `#${only}` : location.pathname);
    $('play').hidden = !only;
    if (only) $('play').href = `index.html?scene=${encodeURIComponent(only)}`;
    const shown = only ? scenes.filter((s) => s.id === only) : scenes;
    const choices = shown.reduce((c, s) => c + s.nodes.filter((x) => x.kind === 'choice').length, 0);
    const mins = shown.reduce((m, s) => m + (s.minutes || 0), 0);
    $('summary').textContent = only
      ? `${choices} choices · ${mins} min of the day`
      : `${scenes.length} scenes · ${choices} choices · ${total} min of the day in all`;
    if (!shown.length) { $('map').innerHTML = '<p>No scenes yet.</p>'; return; }
    try {
      const { svg } = await mermaid.render(`m${++n}`, toMermaid(scenes, scenes, only));
      $('map').innerHTML = svg;
      // Keep labels readable on a phone: draw at natural size and let the box scroll
      const el = $('map').querySelector('svg');
      const w = el.viewBox.baseVal.width;
      el.style.maxWidth = 'none';
      el.setAttribute('width', w);
      el.removeAttribute('height');
      const box = $('map'); box.scrollLeft = (box.scrollWidth - box.clientWidth) / 2;
      $('status').textContent = '';
    } catch (e) {
      $('status').textContent = `Couldn't draw this scene: ${e.message}`;
    }
  }
  sel.addEventListener('change', draw);
  draw();
}

main();
