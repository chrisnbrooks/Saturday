// Time of day: keyframes for ambient light, sun, and sky. Hours are game hours (8 = 8 AM, 23 = 11 PM).
export const DAY_START = 8;
export const DAY_END = 23;

const KEYS = [
  { h: 8,    amb: [0.93, 0.94, 1.02], sun: [1, 0.93, 0.74], si: 0.55, s: 0.95,  k: 1.55, sky: ['#93c8ee', '#f7dcc0'] },
  { h: 12,   amb: [1.02, 1.01, 0.98], sun: [1, 0.98, 0.88], si: 0.38, s: 0,     k: 0.75, sky: ['#5fb0ee', '#c4e6f7'] },
  { h: 16,   amb: [1.03, 0.9, 0.74],  sun: [1, 0.72, 0.42], si: 0.62, s: -0.95, k: 1.6,  sky: ['#82b4df', '#f7c98a'] },
  { h: 18.5, amb: [0.66, 0.57, 0.78], sun: [1, 0.55, 0.5],  si: 0.2,  s: -1.4,  k: 2.4,  sky: ['#43417e', '#f08a6a'] },
  { h: 20,   amb: [0.44, 0.41, 0.64], sun: [0, 0, 0],       si: 0,    s: -1.4,  k: 2.4,  sky: ['#15193f', '#2e2b62'] },
  { h: 21,   amb: [0.4, 0.38, 0.6],   sun: [0, 0, 0],       si: 0,    s: -1.4,  k: 2.4,  sky: ['#0f1235', '#24234f'] },
  { h: 23,   amb: [0.36, 0.34, 0.56], sun: [0, 0, 0],       si: 0,    s: -1.4,  k: 2.4,  sky: ['#0b0d2a', '#1b1a40'] },
];

const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const lerp = (a, b, t) => a + (b - a) * t;

export function sampleTime(h) {
  let i = 0;
  while (i < KEYS.length - 2 && h > KEYS[i + 1].h) i++;
  const a = KEYS[i], b = KEYS[i + 1];
  const t = Math.max(0, Math.min(1, (h - a.h) / (b.h - a.h)));
  const L = (x, y) => (Array.isArray(x) ? x.map((v, j) => lerp(v, y[j], t)) : lerp(x, y, t));
  return {
    h,
    amb: L(a.amb, b.amb), sun: L(a.sun, b.sun), si: L(a.si, b.si),
    slant: L(a.s, b.s), length: L(a.k, b.k),
    sky: [L(hex(a.sky[0]), hex(b.sky[0])), L(hex(a.sky[1]), hex(b.sky[1]))],
  };
}

export function clockLabel(h) {
  const total = Math.floor((h * 60 + 0.01) / 5) * 5; // shown in 5-minute steps
  const hh = Math.floor(total / 60), mm = total % 60;
  const h12 = ((hh + 11) % 12) + 1;
  return `${h12}:${String(mm).padStart(2, '0')} ${hh < 12 ? 'AM' : 'PM'}`;
}
