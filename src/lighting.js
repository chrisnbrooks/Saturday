// Per-pixel lighting. A light map (one multiplier per channel per pixel) is rebuilt when the time changes;
// every frame the scene is multiplied by it. Window glass pixels are skipped so the sky stays true.
import { sampleTime } from './timeofday.js';

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

export class Lighting {
  constructor(room) {
    this.room = room;
    const [w, h] = room.size;
    this.w = w; this.h = h;
    this.mulR = new Float32Array(w * h);
    this.mulG = new Float32Array(w * h);
    this.mulB = new Float32Array(w * h);
    this.glass = new Uint8Array(w * h);
    this.lampOn = 0;
    this.state = null;
  }

  setGlassMask(alphaData) {
    for (let i = 0; i < this.w * this.h; i++) this.glass[i] = alphaData[i * 4 + 3] === 0 ? 1 : 0;
  }

  build(hour) {
    const T = sampleTime(hour);
    this.state = T;
    const { w, h, room } = this;
    const win = room.window;
    const dark = Math.max(0, Math.min(1, 1 - (T.amb[0] + T.amb[1] + T.amb[2]) / 3));
    const lightScale = 0.12 + 1.25 * dark;
    this.lampOn = hour >= 17.25 ? Math.min(1, (hour - 17.25) / 0.5) : 0;

    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const i = y * w + x;
        const b = BAYER[(y & 3) * 4 + (x & 3)] / 16;
        let r = T.amb[0], g = T.amb[1], bl = T.amb[2];

        // gentle vignette
        const vx = (x - w / 2) / 110, vy = (y - 90) / 105;
        const v = 1 - 0.18 * Math.max(0, vx * vx + vy * vy - 0.25);
        r *= v; g *= v; bl *= v;

        // point lights (screens, lamps), dithered into steps for a pixel look
        for (const L of room.lights) {
          const I = L.intensity * lightScale * (L.eveningOnly ? this.lampOn : 1);
          if (I <= 0) continue;
          const dx = x - L.x, dy = (y - L.y) * 1.2;
          const d = Math.sqrt(dx * dx + dy * dy) / L.r;
          if (d >= 1) continue;
          let f = (1 - d) * (1 - d) * I;
          f = Math.floor(f * 10 + b) / 10;
          r += L.color[0] * f; g += L.color[1] * f; bl += L.color[2] * f;
        }

        // soft fill from the window
        if (T.si > 0) {
          const dx = x - win.center[0], dy = (y - win.center[1]) * 1.1;
          const d = Math.sqrt(dx * dx + dy * dy) / 70;
          if (d < 1) {
            let f = (1 - d) * T.si * 0.45;
            f = Math.floor(f * 10 + b) / 10;
            r += T.sun[0] * f; g += T.sun[1] * f; bl += T.sun[2] * f;
          }
        }

        // crisp sun patches: project each floor pixel back through the window panes
        if (T.si > 0 && y >= win.floorY + 1) {
          const yw = win.sillY - (y - win.floorY) / T.length;
          const xw = x - (win.sillY - yw) * T.slant;
          for (const [a, bb, c2, d2] of win.panes) {
            if (xw >= a && xw <= c2 + 1 && yw >= bb && yw <= d2 + 1) {
              r += T.sun[0] * T.si; g += T.sun[1] * T.si; bl += T.sun[2] * T.si;
              break;
            }
          }
        }
        this.mulR[i] = r; this.mulG[i] = g; this.mulB[i] = bl;
      }
    }
    return T;
  }

  apply(imageData) {
    const d = imageData.data, n = this.w * this.h;
    for (let i = 0, p = 0; i < n; i++, p += 4) {
      if (this.glass[i]) continue;
      d[p] = d[p] * this.mulR[i];
      d[p + 1] = d[p + 1] * this.mulG[i];
      d[p + 2] = d[p + 2] * this.mulB[i];
    }
  }
}
