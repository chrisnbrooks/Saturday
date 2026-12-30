// The game clock. It always moves:
// - Walking or standing still: a steady pace, so the whole day takes 60 real minutes.
// - Talking: each part of a conversation has a set cost. The clock spends it at the same steady pace while you
//   read. Slow readers don't lose extra time (it waits once the part is paid for), and fast readers don't save
//   any (whatever is left catches up quickly when the next part starts or the talk ends).
import { DAY_START, DAY_END } from './timeofday.js';

const REAL_MINUTES_PER_DAY = 60;
export const PACE = ((DAY_END - DAY_START) * 60) / (REAL_MINUTES_PER_DAY * 60); // game minutes per real second

export class Clock {
  constructor(hour) { this.set(hour); }

  // Jump to a time (the testing slider and buttons)
  set(hour) { this.hour = hour; this.owed = 0; this.rush = 0; }

  // The time once everything already spent has been counted
  get settled() { return Math.min(DAY_END, this.hour + (this.owed + this.rush) / 60); }

  startPart(minutes) { this.rush += this.owed; this.owed = minutes; }
  endTalk() { this.startPart(0); }

  update(dt, talking) {
    let step = talking ? Math.min(this.owed, PACE * dt) : PACE * dt;
    if (talking) this.owed -= step;
    const catchUp = Math.min(this.rush, Math.max(4, this.rush * 3) * dt);
    this.rush -= catchUp; step += catchUp;
    this.hour = Math.min(DAY_END, this.hour + step / 60);
  }
}
