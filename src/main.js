// Saturday — game entry point. Loads a room from data/rooms/, then runs the draw loop:
// sky -> room -> player -> occluders in front of the player -> lighting -> glowing objects.
import { Lighting } from './lighting.js';
import { Player } from './player.js';
import { createInput } from './input.js';
import { loadScript } from './story.js';
import { Dialogue } from './dialogue.js';
import { Clock } from './clock.js';
import { DAY_START, DAY_END, clockLabel } from './timeofday.js';

const PLAY_SECONDS = 60; // "▶ Day" plays the whole day in about a minute (the real day will be ~60 minutes)

const loadImage = (src) => new Promise((res, rej) => {
  const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('Could not load ' + src)); i.src = src;
});

async function loadRoom(id) {
  const room = await (await fetch(`data/rooms/${id}.json`)).json();
  const img = {};
  for (const [k, src] of Object.entries(room.images)) img[k] = await loadImage(src);
  for (const o of room.occluders) o.img = await loadImage(o.image);
  room.img = img;
  return room;
}

async function start() {
  const canvas = document.getElementById('screen');
  const ctx = canvas.getContext('2d');
  const [room, script] = await Promise.all([loadRoom('bedroom'), loadScript()]);
  const sheet = await loadImage('assets/characters/player.png');
  const [W, H] = room.size;
  canvas.width = W; canvas.height = H;

  const off = document.createElement('canvas'); off.width = W; off.height = H;
  const ox = off.getContext('2d', { willReadFrequently: true });

  // Glowing things are drawn after the lighting, minus the player's outline so they don't shine through you
  const glow = document.createElement('canvas'); glow.width = W; glow.height = H;
  const gx = glow.getContext('2d');

  const light = new Lighting(room);
  ox.drawImage(room.img.base, 0, 0);
  light.setGlassMask(ox.getImageData(0, 0, W, H).data);

  const player = new Player(room.spawn);
  const talk = new Dialogue(document.getElementById('talk'), script);
  const input = createInput(document.querySelectorAll('.pad button[data-k]'), {
    onPress: (dir) => talk.move(dir),
    onAction: () => act(),
  });
  const NO_INPUT = new Set();

  // time-of-day UI
  const slider = document.getElementById('time');
  const clock = document.getElementById('clock');
  const playBtn = document.getElementById('play');
  const chips = document.getElementById('chips');
  slider.min = DAY_START; slider.max = DAY_END; slider.step = 'any';
  const presets = [['Morning', 8.5], ['Noon', 12], ['Afternoon', 16], ['Dusk', 18.5], ['Night', 20.5]];
  chips.innerHTML = presets.map(([n, h]) => `<button data-h="${h}">${n}</button>`).join('');
  let playing = false, dragging = false, lit = null;
  const time = new Clock(+slider.value);
  const setTime = (h) => {
    light.build(h); lit = Math.floor(h * 60);
    clock.textContent = clockLabel(h);
    chips.querySelectorAll('button').forEach((b) => b.classList.toggle('on', Math.abs(+b.dataset.h - h) < 0.3));
  };
  chips.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
    slider.value = b.dataset.h; time.set(+b.dataset.h); playing = false; playBtn.classList.remove('on'); setTime(time.hour);
  }));
  playBtn.addEventListener('click', () => {
    playing = !playing; playBtn.classList.toggle('on', playing);
    if (playing && time.hour >= DAY_END - 0.1) time.set(DAY_START);
  });
  slider.addEventListener('input', () => { time.set(+slider.value); setTime(time.hour); });
  slider.addEventListener('pointerdown', () => { dragging = true; });
  for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => { dragging = false; });
  setTime(time.hour);

  // The clock stops while you're in another app or tab
  let away = false;
  addEventListener('blur', () => { away = true; });
  for (const t of ['focus', 'pointerdown', 'keydown']) addEventListener(t, () => { away = false; });

  // --- things you can look at (listed in the room file under "interactables") ---
  const prompt = document.getElementById('prompt');
  const actBtn = document.getElementById('act');
  let near = null, promptText = '';
  const say = (t) => { if (t !== promptText) { promptText = t; prompt.textContent = t; } };

  // The object within reach that is closest to where the player is facing
  function findNear() {
    const fx = player.x + 10, fy = player.y + 37;
    const [ax, ay] = { up: [0, -12], down: [0, 12], left: [-12, 0], right: [12, 0] }[player.dir];
    let best = null, bestD = Infinity;
    for (const o of room.interactables || []) {
      const [x, y, w, h] = o.reach;
      if (fx < x || fx > x + w || fy < y || fy > y + h) continue;
      const [rx, ry, rw, rh] = o.rect;
      const d = Math.hypot(rx + rw / 2 - fx - ax, ry + rh - fy - ay);
      if (d < bestD) { best = o; bestD = d; }
    }
    return best;
  }

  function play(scene) {
    playing = false; playBtn.classList.remove('on');
    document.activeElement?.blur();
    talk.start(scene, {
      vars: { hour: time.settled },
      atTop: player.feetY > H * 0.62,
      onMinutes: (n) => time.startPart(n),
      onEnd: () => time.endTalk(),
    });
  }

  // If you're standing in front of the thing you're looking at, step aside first so it stays visible
  let stepping = null; // { o, time } while walking to o.stand
  function look(o) {
    const [x, y, w, h] = o.rect;
    const covered = player.x < x + w && player.x + 20 > x && player.y < y + h && player.y + 40 > y;
    if (o.stand && covered) stepping = { o, time: 0 };
    else play(o.scene);
  }

  function stepAside(dt) {
    const { x, y, dir } = stepping.o.stand;
    const dx = x === undefined ? 0 : x - 10 - player.x, dy = y === undefined ? 0 : y - 37 - player.y;
    stepping.time += dt;
    // Close enough, or something is in the way: stop here, face the object and start
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 2 || stepping.time > 1.5) {
      const { scene } = stepping.o;
      stepping = null;
      player.update(dt, NO_INPUT, room.solids);
      player.dir = dir;
      return play(scene);
    }
    const go = Math.abs(dx) >= 2 ? (dx < 0 ? 'left' : 'right') : (dy < 0 ? 'up' : 'down');
    player.update(dt, new Set([go]), room.solids);
  }

  function act() {
    if (stepping) return;
    if (talk.open) talk.advance();
    else if (near) look(near);
  }
  actBtn.addEventListener('click', act);

  // Tap or click an object directly
  let far = 0;
  canvas.addEventListener('click', (e) => {
    if (stepping) return;
    if (talk.open) return talk.advance();
    const r = canvas.getBoundingClientRect();
    const x = ((e.clientX - r.left) / r.width) * W, y = ((e.clientY - r.top) / r.height) * H;
    const PAD = 5; // fingers are bigger than lava lamps
    const o = (room.interactables || []).find(({ rect: [a, b, w, h] }) => x >= a - PAD && x <= a + w + PAD && y >= b - PAD && y <= b + h + PAD);
    if (!o) return;
    const [a, b, w, h] = o.reach, fx = player.x + 10, fy = player.y + 37;
    if (fx >= a && fx <= a + w && fy >= b && fy <= b + h) look(o);
    else { far = 2; say(`${o.name}: walk closer`); }
  });

  // storymap.html links here with ?scene=name to try a scene in the game
  const preview = new URLSearchParams(location.search).get('scene');
  if (preview) {
    // Trying out a scene: "Talk again" replays it as if you walked away and came back; "Start over" is a new day
    if (script.has(preview)) {
      document.getElementById('preview').hidden = false;
      document.getElementById('again').addEventListener('click', () => { if (!talk.open && !stepping) play(preview); });
      document.getElementById('restart').addEventListener('click', () => location.reload());
      play(preview);
    }
    else document.getElementById('status').textContent = `No scene called "${preview}"`;
  }

  // a few stars for the night sky
  const stars = Array.from({ length: 14 }, (_, i) => [83 + ((i * 37) % 26), 18 + ((i * 53) % 13)]);
  let last = performance.now(), sinceRelight = 0;

  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (playing) {
      let h = time.hour + (dt * (DAY_END - DAY_START)) / PLAY_SECONDS;
      if (h >= DAY_END) { h = DAY_END; playing = false; playBtn.classList.remove('on'); }
      time.set(h); slider.value = h; sinceRelight += dt;
      if (sinceRelight > 0.25) { sinceRelight = 0; setTime(h); }
    } else if (!away && !dragging) {
      time.update(dt, talk.open);
      if (Math.floor(time.hour * 60) !== lit) { slider.value = time.hour; setTime(time.hour); } // once per game minute
    }
    if (stepping) stepAside(dt);
    else player.update(dt, talk.open ? NO_INPUT : input, room.solids);
    talk.update(dt);
    near = talk.open || stepping ? null : findNear();
    far = Math.max(0, far - dt);
    actBtn.classList.toggle('ready', talk.open || !!near);
    if (near) say(`${near.name}: tap it or press E`); else if (!far) say('');

    // sky behind the window glass
    const T = light.state, [fx, fy, fw, fh] = room.window.frame;
    const g = ox.createLinearGradient(0, fy + 3, 0, fy + fh - 3);
    g.addColorStop(0, `rgb(${T.sky[0].map(Math.round)})`);
    g.addColorStop(1, `rgb(${T.sky[1].map(Math.round)})`);
    ox.fillStyle = g; ox.fillRect(fx, fy, fw, fh);
    if (T.h > 19) {
      ox.fillStyle = `rgba(255,250,220,${Math.min(1, (T.h - 19) / 1.2)})`;
      for (const [sx, sy] of stars) if ((sx + sy) % 3) ox.fillRect(sx, sy, 1, 1);
    }

    ox.drawImage(room.img.base, 0, 0);
    player.draw(ox, sheet);
    const X = Math.round(player.x), Y = Math.round(player.y);
    for (const o of room.occluders) {
      const overlaps = X + 20 > o.x && X < o.x + o.img.width && Y < o.y + o.img.height;
      if (o.baseline > player.feetY && overlaps) ox.drawImage(o.img, o.x, o.y);
    }

    const id = ox.getImageData(0, 0, W, H);
    light.apply(id);
    ctx.putImageData(id, 0, 0);
    gx.clearRect(0, 0, W, H);
    gx.drawImage(room.img.emissive, 0, 0);
    if (light.lampOn > 0) { gx.globalAlpha = light.lampOn; gx.drawImage(room.img.emissiveLamp, 0, 0); gx.globalAlpha = 1; }
    gx.globalCompositeOperation = 'destination-out';
    player.draw(gx, sheet);
    gx.globalCompositeOperation = 'source-over';
    ctx.drawImage(glow, 0, 0);
    if (near) { // small bouncing arrow over the thing you can look at
      const [a, b, w] = near.rect, cx = Math.round(a + w / 2), y = b - 9 + Math.round(Math.sin(now / 180));
      ctx.fillStyle = '#2a1830'; ctx.fillRect(cx - 4, y - 1, 9, 4); ctx.fillRect(cx - 3, y + 3, 7, 1); ctx.fillRect(cx - 2, y + 4, 5, 1); ctx.fillRect(cx - 1, y + 5, 3, 1);
      ctx.fillStyle = '#ffe48a'; ctx.fillRect(cx - 3, y, 7, 2); ctx.fillRect(cx - 2, y + 2, 5, 1); ctx.fillRect(cx - 1, y + 3, 3, 1); ctx.fillRect(cx, y + 4, 1, 1);
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

start().catch((e) => {
  document.getElementById('status').textContent = e.message;
  console.error(e);
});
