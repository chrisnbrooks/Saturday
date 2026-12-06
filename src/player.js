// The player: movement, collision against the room's solids, and walk animation.
export const FRAME_W = 20, FRAME_H = 40;
const ROW = { down: 0, left: 1, right: 2, up: 3 };
const SPEED = 62; // pixels per second at 1x

// Feet box relative to the sprite's top-left corner.
const FEET = { x: 5, y: 35, w: 10, h: 4 };

export class Player {
  constructor(spawn) {
    this.x = spawn.x; this.y = spawn.y; this.dir = spawn.dir || 'down';
    this.walkTime = 0; this.moving = false;
  }

  get feetY() { return Math.round(this.y) + 38; }

  hits(solids, x, y) {
    const fx = x + FEET.x, fy = y + FEET.y;
    return solids.some(({ rect: [a, b, w, h] }) => fx < a + w && fx + FEET.w > a && fy < b + h && fy + FEET.h > b);
  }

  update(dt, input, solids) {
    let dx = 0, dy = 0;
    if (input.has('left')) dx--;
    if (input.has('right')) dx++;
    if (input.has('up')) dy--;
    if (input.has('down')) dy++;
    this.moving = !!(dx || dy);
    if (!this.moving) { this.walkTime = 0; return; }
    if (dx && !dy) this.dir = dx < 0 ? 'left' : 'right';
    else if (dy && !dx) this.dir = dy < 0 ? 'up' : 'down';
    const sp = SPEED * (dx && dy ? Math.SQRT1_2 : 1) * dt;
    this.walkTime += dt;
    const nx = this.x + dx * sp; if (!this.hits(solids, nx, this.y)) this.x = nx;
    const ny = this.y + dy * sp; if (!this.hits(solids, this.x, ny)) this.y = ny;
  }

  draw(ctx, sheet) {
    const X = Math.round(this.x), Y = Math.round(this.y);
    const frame = this.moving ? 1 + (Math.floor(this.walkTime * 8) % 4) : 0;
    ctx.fillStyle = 'rgba(30,14,40,.32)';
    ctx.fillRect(X + 5, Y + 37, 11, 2);
    ctx.fillRect(X + 6, Y + 39, 9, 1);
    ctx.drawImage(sheet, frame * FRAME_W, ROW[this.dir] * FRAME_H, FRAME_W, FRAME_H, X, Y, FRAME_W, FRAME_H);
  }
}
