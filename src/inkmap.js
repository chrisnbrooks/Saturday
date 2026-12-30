// Reads ink source text and turns it into a flowchart (Mermaid syntax) for the story map page.
// It reads the shape of a scene (knots, stitches, lines, choices, gathers, diverts); it does not run the story.

const SPEAKER = /^([A-Z][\w .'-]{0,24}):\s*(.*)$/;

function clean(s) {
  return s.replace(/\/\/.*$/, '').replace(/\s+#.*$/, '').trim();
}

function preview(text, max = 46) {
  return text.length > max ? text.slice(0, max - 1).trimEnd() + '…' : text;
}

function esc(s) {
  return s.replace(/"/g, '#quot;').replace(/</g, '#lt;').replace(/>/g, '#gt;')
    .replace(/[{}[\]]/g, (c) => '#' + c.charCodeAt(0) + ';');
}

// Choice text in ink: "* [Only in the menu]", "* Shown in both [menu only] then output".
function choiceLabel(body) {
  let s = body.replace(/^\(\w+\)\s*/, '');                 // label
  const cond = [];
  s = s.replace(/^\s*\{([^}]*)\}\s*/g, (_, c) => { cond.push(c.trim()); return ''; });
  const divert = s.match(/->\s*([\w.]+)\s*$/);
  if (divert) s = s.slice(0, divert.index);
  s = s.replace(/\\\[/g, '\u0001').replace(/\\\]/g, '\u0002');   // \[ and \] are brackets the player sees
  const m = s.match(/^(.*?)\[(.*?)\](.*)$/);
  const label = (m ? (m[1] + m[2]).trim() : s.trim()).replace(/\u0001/g, '[').replace(/\u0002/g, ']');
  return { label: clean(label), cond, divert: divert ? divert[1] : null };
}

export function parseInk(source, file = '') {
  const scenes = [];           // { id, title, minutes, file, nodes: [], edges: [], stitches: [] }
  let scene = null;
  let uid = 0;
  const id = (p) => `${p}${++uid}`;

  // Weave state for the current knot/stitch
  let ends = [];               // node ids whose flow continues into the next content
  let lastText = null;         // text node we can keep appending lines to
  let choiceStack = [];        // per depth: { point: [ids], loose: [ids] }
  let container = null;        // current knot or stitch path, for local diverts

  function startScene(name, tags) {
    const m = tags.match(/minutes:\s*(\d+)/);
    scene = { id: name, title: name, minutes: m ? +m[1] : null, file, nodes: [], edges: [], stitches: [] };
    scenes.push(scene);
    startFlow(name, `▶ ${name}`, 'start');
  }

  function startFlow(path, label, kind) {
    container = path;
    const n = { id: id('n'), kind, label, path };
    scene.nodes.push(n);
    ends = [n.id]; lastText = null; choiceStack = [];
    return n;
  }

  function add(kind, label, from = ends) {
    const n = { id: id('n'), kind, label };
    scene.nodes.push(n);
    for (const f of from) scene.edges.push({ from: f, to: n.id });
    ends = [n.id];
    lastText = null;
    return n;
  }

  function divert(target, from = ends) {
    for (const f of from) scene.edges.push({ from: f, divert: target, base: container });
    ends = []; lastText = null;
  }

  function closeChoicesFrom(depth) {
    // Everything still dangling inside choice branches at this depth or deeper
    const out = [];
    while (choiceStack.length >= depth) {
      const top = choiceStack.pop();
      if (!top) break;
      out.push(...top.loose);
    }
    return out;
  }

  let inBlock = false;
  let cond = null;             // inside a multi-line { - condition: text } block
  for (const raw of source.split(/\r?\n/)) {
    let line = raw;
    if (inBlock) { if (line.includes('*/')) { inBlock = false; line = line.split('*/')[1]; } else continue; }
    if (line.includes('/*')) { inBlock = !line.includes('*/'); line = line.split('/*')[0]; }
    const t = line.trim();
    if (!t || t.startsWith('//') || t.startsWith('TODO') || t.startsWith('~') ||
        /^(VAR|CONST|INCLUDE|LIST|EXTERNAL)\b/.test(t)) continue;

    let m;
    if ((m = t.match(/^={2,}\s*(?:function\s+)?(\w+)[^=#]*=*\s*(#.*)?$/))) {
      startScene(m[1], m[2] || '');
      continue;
    }
    if (!scene) continue;      // text before the first knot is ignored
    if ((m = t.match(/^=\s*(\w+)/))) {
      const path = `${scene.id}.${m[1]}`;
      scene.stitches.push(m[1]);
      startFlow(path, `‣ ${m[1]}`, 'stitch');
      continue;
    }
    if (/^#\s*minutes:/.test(t) && scene.minutes === null && scene.nodes.length === 1 && !lastText) {
      scene.minutes = +t.match(/minutes:\s*(\d+)/)[1];
      continue;
    }

    if ((m = t.match(/^#\s*total:\s*(\d+)/))) { scene.minutes = +m[1]; scene.upTo = true; continue; }

    // Conditional blocks: each "- condition: text" is one version of the text; "}" rejoins them
    if (cond) {
      if (t === '}') {
        // With no "else", none of the versions may apply, so the flow can also skip straight past
        ends = [...new Set([...cond.outs, ...ends, ...(cond.hasElse ? [] : cond.from)])];
        cond = null; lastText = null;
        continue;
      }
      if ((m = t.match(/^-(?!>)\s*([^:]+):\s*(.*)$/))) {
        cond.outs.push(...ends);
        const isElse = m[1].trim() === 'else';
        cond.hasElse ||= isElse;
        add('cond', isElse ? 'otherwise' : preview(`if ${m[1].trim()}`, 40), cond.from);
        if (m[2]) handleText(m[2]);
        continue;
      }
    } else if (t === '{') {
      cond = { from: ends.slice(), outs: [], hasElse: false };
      ends = [];
      continue;
    }

    // Choices: * or + repeated for depth
    if ((m = t.match(/^((?:[*+]\s*)+)(.*)$/))) {
      const depth = (m[1].match(/[*+]/g) || []).length;
      // Close deeper branches into loose ends of this depth
      while (choiceStack.length > depth) {
        const top = choiceStack.pop();
        choiceStack[choiceStack.length - 1]?.loose.push(...top.loose, ...ends);
        ends = [];
      }
      let level = choiceStack[depth - 1];
      if (!level) {
        while (choiceStack.length < depth - 1) choiceStack.push({ point: [], loose: [] });
        level = { point: ends.slice(), loose: [] };
        choiceStack[depth - 1] = level;
      } else {
        level.loose.push(...ends);
      }
      const { label, cond, divert: d } = choiceLabel(m[2]);
      const shown = (cond.length ? `if ${cond.join(', ')}: ` : '') + (label || '(no text)');
      const c = add('choice', preview(shown, 40), level.point);
      if (d) divert(d, [c.id]);
      continue;
    }

    // Gathers: - or - - for depth (not a "->" divert)
    if ((m = t.match(/^((?:-(?!>)\s*)+)(.*)$/))) {
      const depth = (m[1].match(/-/g) || []).length;
      const loose = closeChoicesFrom(depth);
      const from = [...new Set([...loose, ...ends])];
      let rest = m[2].replace(/^\(\w+\)\s*/, '');
      const g = add('gather', '•', from);
      ends = [g.id];
      if (rest) handleText(rest);
      continue;
    }

    handleText(t);
  }

  function handleText(t) {
    const dv = t.match(/->\s*([\w.]+|->)\s*$/);
    let text = clean(dv ? t.slice(0, dv.index) : t).replace(/<>/g, '');
    if (text.startsWith('{') && text.endsWith('}')) text = '(varies) ' + text.slice(1, -1);
    if (text) {
      const sm = text.match(SPEAKER);
      const line = sm ? `${sm[1]}: ${preview(sm[2], 40)}` : preview(text);
      if (lastText && ends.length === 1 && ends[0] === lastText.id) {
        lastText.lines.push(line);
      } else {
        const n = add('text', '');
        n.lines = [line];
        lastText = n;
      }
    }
    if (dv) {
      if (dv[1] === '->') { add('end', 'back'); ends = []; }
      else divert(dv[1]);
    }
  }

  return scenes;
}

// Resolve a divert target to a node in the scene list
function resolve(target, base, scenes) {
  if (target === 'END' || target === 'DONE') return { end: true };
  const knot = base.split('.')[0];
  const tries = target.includes('.') ? [target] : [`${knot}.${target}`, target];
  for (const p of tries) {
    const [k, s] = p.split('.');
    const sc = scenes.find((x) => x.id === k);
    if (!sc) continue;
    if (!s) return { scene: sc, node: sc.nodes[0] };
    const n = sc.nodes.find((x) => x.path === p);
    if (n) return { scene: sc, node: n };
  }
  return { missing: target };
}

export function toMermaid(scenes, all, only = null) {
  const show = only ? scenes.filter((s) => s.id === only) : scenes;
  const out = ['flowchart TD'];
  const extern = new Map();
  let endCount = 0;
  for (const sc of show) {
    const mins = sc.minutes != null ? ` · ${sc.upTo ? 'up to ' : ''}${sc.minutes} min` : ' · no time set';
    out.push(`  subgraph ${sc.id}_box["${esc(sc.title + mins)}"]`, '    direction TB');
    for (const n of sc.nodes) {
      if (n.kind === 'text') {
        const lines = n.lines.slice(0, 3).map(esc);
        if (n.lines.length > 3) lines.push(`+${n.lines.length - 3} more lines`);
        out.push(`    ${n.id}["${lines.join('<br/>')}"]:::text`);
      } else if (n.kind === 'choice') out.push(`    ${n.id}(["${esc(n.label)}"]):::choice`);
      else if (n.kind === 'gather') out.push(`    ${n.id}((" ")):::gather`);
      else if (n.kind === 'end') out.push(`    ${n.id}(["${esc(n.label)}"]):::fin`);
      else out.push(`    ${n.id}["${esc(n.label)}"]:::${n.kind}`);
    }
    out.push('  end');
    for (const e of sc.edges) {
      if (e.to) { out.push(`  ${e.from} --> ${e.to}`); continue; }
      const r = resolve(e.divert, e.base, all);
      if (r.end) { const eid = `stop${++endCount}`; out.push(`  ${eid}(["end"]):::fin`, `  ${e.from} --> ${eid}`); }
      else if (r.missing) { const eid = `miss${++endCount}`; out.push(`  ${eid}["${esc('⚠ ' + r.missing + ' (not found)')}"]:::missing`, `  ${e.from} -.-> ${eid}`); }
      else if (!only || r.scene.id === only) out.push(`  ${e.from} --> ${r.node.id}`);
      else {
        const key = r.node.path;
        if (!extern.has(key)) { extern.set(key, `x${extern.size + 1}`); out.push(`  ${extern.get(key)}["${esc('→ ' + key)}"]:::extern`); }
        out.push(`  ${e.from} --> ${extern.get(key)}`);
      }
    }
  }
  out.push(
    '  classDef start fill:#5a3b2b,stroke:#e3a94c,color:#fff3d6',
    '  classDef stitch fill:#3a2b3f,stroke:#e3a94c,color:#fff3d6',
    '  classDef text fill:#2c2133,stroke:#5a3b4a,color:#eadcc4,text-align:left',
    '  classDef choice fill:#24384a,stroke:#7fb2d9,color:#e6f2ff',
    '  classDef cond fill:#2f3a2c,stroke:#9dbb7a,color:#e6f2d8,stroke-dasharray:4 3',
    '  classDef gather fill:#5a3b4a,stroke:#5a3b4a',
    '  classDef fin fill:#1b1424,stroke:#8a7a90,color:#bfb0c4',
    '  classDef extern fill:#1b1424,stroke:#e3a94c,color:#e3a94c,stroke-dasharray:4 3',
    '  classDef missing fill:#4a1f22,stroke:#ff8a7a,color:#ffd3cc',
  );
  return out.join('\n');
}
