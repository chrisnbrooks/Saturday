// Saturday — game entry point. Loads a room from data/rooms/, then runs the draw loop:
// sky -> room -> player -> occluders in front of the player -> lighting -> glowing objects.
import { Lighting } from './lighting.js';
import { Player } from './player.js';
import { createInput } from './input.js';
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
  const room = await loadRoom('bedroom');
  const sheet = await loadImage('assets/characters/player.png');
  const [W, H] = room.size;
  canvas.width = W; canvas.height = H;

  const off = document.createElement('canvas'); off.width = W; off.height = H;
  const ox = off.getContext('2d', { willReadFrequently: true });

  const light = new Lighting(room);
  ox.drawImage(room.img.base, 0, 0);
  light.setGlassMask(ox.getImageData(0, 0, W, H).data);

  const player = new Player(room.spawn);
  const input = createInput(document.querySelectorAll('.pad button'));

  // time-of-day UI
  const slider = document.getElementById('time');
  const clock = document.getElementById('clock');
  const playBtn = document.getElementById('play');
  const chips = document.getElementById('chips');
  slider.min = DAY_START; slider.max = DAY_END;
  const presets = [['Morning', 8.5], ['Noon', 12], ['Afternoon', 16], ['Dusk', 18.5], ['Night', 20.5]];
  chips.innerHTML = presets.map(([n, h]) => `<button data-h="${h}">${n}</button>`).join('');
  let playing = false;
  const setTime = (h) => {
    light.build(h);
    clock.textContent = clockLabel(h);
    chips.querySelectorAll('button').forEach((b) => b.classList.toggle('on', Math.abs(+b.dataset.h - h) < 0.3));
  };
  chips.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
    slider.value = b.dataset.h; playing = false; playBtn.classList.remove('on'); setTime(+slider.value);
  }));
  playBtn.addEventListener('click', () => {
    playing = !playing; playBtn.classList.toggle('on', playing);
    if (playing && +slider.value >= DAY_END - 0.1) slider.value = DAY_START;
  });
  slider.addEventListener('input', () => setTime(+slider.value));
  setTime(+slider.value);

  // a few stars for the night sky
  const stars = Array.from({ length: 14 }, (_, i) => [83 + ((i * 37) % 26), 18 + ((i * 53) % 13)]);
  let last = performance.now(), sinceRelight = 0;

  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (playing) {
      let h = +slider.value + (dt * (DAY_END - DAY_START)) / PLAY_SECONDS;
      if (h >= DAY_END) { h = DAY_END; playing = false; playBtn.classList.remove('on'); }
      slider.value = h; sinceRelight += dt;
      if (sinceRelight > 0.25) { sinceRelight = 0; setTime(h); }
    }
    player.update(dt, input, room.solids);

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
    ctx.drawImage(room.img.emissive, 0, 0);
    if (light.lampOn > 0) { ctx.globalAlpha = light.lampOn; ctx.drawImage(room.img.emissiveLamp, 0, 0); ctx.globalAlpha = 1; }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

start().catch((e) => {
  document.getElementById('status').textContent = e.message;
  console.error(e);
});
