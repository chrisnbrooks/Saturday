"""Saturday — bedroom art. Hue-shifted ramps, textures, clutter.
Run from the repo root:  python3 tools/art/bedroom.py
Writes assets/rooms/bedroom/: base.png (window glass transparent), emissive.png, emissive_lamp.png, occ_*.png, preview.png.
If object positions change, update data/rooms/bedroom.json (occluders, solids, lights) to match the printed occluders."""
from PIL import Image
import colorsys, random, json, math, os

W, H = 192, 176
OUTD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "rooms", "bedroom") + os.sep
os.makedirs(OUTD, exist_ok=True)


def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hshift(h, target, step):
    d = (target - h + 0.5) % 1.0 - 0.5
    return (h + max(-step, min(step, d))) % 1.0


def shade(c, k):
    """Hue-shifted ramp: k<0 darker toward blue-violet, k>0 lighter toward warm yellow."""
    if isinstance(c, str): c = hx(c)
    r, g, b = [v / 255 for v in c]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if k < 0:
        a = -k
        h = hshift(h, 0.72, 0.035 * a)
        s = min(1, s + 0.07 * a + (0.04 * a if s < 0.2 else 0))
        v = v * (1 - 0.15 * a)
    elif k > 0:
        h = hshift(h, 0.13, 0.03 * k)
        s = max(0, s - 0.07 * k)
        v = min(1, v + (1 - v) * 0.25 * k + 0.05 * k)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))


def mix(a, b, t):
    if isinstance(a, str): a = hx(a)
    if isinstance(b, str): b = hx(b)
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


INK = (42, 26, 36)


def ol(c):
    return mix(shade(c, -3), INK, 0.55)


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


class Cv:
    def __init__(self, bg=None):
        self.im = Image.new("RGBA", (W, H), bg + (255,) if bg else (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x, y, c, a=255):
        if 0 <= x < W and 0 <= y < H:
            if isinstance(c, str): c = hx(c)
            self.px[x, y] = tuple(c) + (a,)

    def get(self, x, y):
        return self.px[x, y]

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.p(x, y, c)

    def outline(self, x0, y0, x1, y1, c, round_=True):
        for x in range(x0, x1 + 1): self.p(x, y0, c); self.p(x, y1, c)
        for y in range(y0, y1 + 1): self.p(x0, y, c); self.p(x1, y, c)
        if round_:
            for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): self.clear(x, y)

    def clear(self, x, y):
        if 0 <= x < W and 0 <= y < H:
            if self is BASE:
                pass  # keep whatever is underneath in base (handled by caller order)
            else:
                self.px[x, y] = (0, 0, 0, 0)

    def box(self, x0, y0, x1, y1, c, hi=True, sh=True, line=True):
        self.rect(x0, y0, x1, y1, shade(c, 0))
        if hi:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 1, shade(c, 1))
            self.rect(x0 + 1, y0 + 1, x0 + 1, y1 - 1, shade(c, 1))
        if sh:
            self.rect(x0 + 1, y1 - 1, x1 - 1, y1 - 1, shade(c, -1))
            self.rect(x1 - 1, y0 + 2, x1 - 1, y1 - 1, shade(c, -1))
        if line:
            self.outline(x0, y0, x1, y1, ol(c), round_=False)

    def tint(self, x0, y0, x1, y1, k, dither=None):
        for y in range(max(0, y0), min(H, y1 + 1)):
            for x in range(max(0, x0), min(W, x1 + 1)):
                if dither is not None and BAYER[y % 4][x % 4] >= dither: continue
                r, g, b, a = self.px[x, y]
                if a == 0: continue
                self.px[x, y] = shade((r, g, b), k) + (a,)

    def ellipse(self, cx, cy, rx, ry, c, edge=None, k_edge=-1):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    self.p(x, y, c)
                    if edge and d > edge: self.p(x, y, shade(c, k_edge))


BASE = Cv((24, 16, 30))
EM = Cv()      # always-on emissive (screens, lava lamp, clock)
LAMP = Cv()    # desk lamp emissive (evening)
random.seed(11)

L, R, WT, WB, FB = 8, 183, 8, 55, 167

# ======================= SHELL =======================
c = BASE
wallcap = "#7a5440"
c.rect(L - 5, WT - 5, R + 5, FB + 5, INK)
c.rect(L - 4, WT - 4, R + 4, WT - 1, wallcap)
c.rect(L - 4, WT - 4, L - 1, FB + 4, wallcap)
c.rect(R + 1, WT - 4, R + 4, FB + 4, wallcap)
c.rect(L - 4, FB + 1, R + 4, FB + 4, wallcap)
c.rect(L - 4, WT - 4, R + 4, WT - 4, shade(wallcap, 1))
c.rect(L - 4, WT - 4, L - 4, FB + 4, shade(wallcap, 1))
c.rect(R + 4, WT - 4, R + 4, FB + 4, shade(wallcap, -1))
c.rect(L - 4, FB + 4, R + 4, FB + 4, shade(wallcap, -1))
c.rect(L - 1, WT - 1, R + 1, FB + 1, INK)

# wallpaper: warm sage with small cream sprig pattern
WP = "#a7bd8e"
for y in range(WT, 41):
    for x in range(L, R + 1):
        col = shade(WP, 0)
        m, n = (x - L) % 12, (y - WT) % 10
        if m in (0,): col = shade(WP, -1)
        if (m, n) in ((6, 4),): col = "#f1e7c8"
        if (m, n) in ((5, 5), (7, 5), (6, 3)): col = shade(WP, 1)
        if (m, n) in ((6, 6),): col = shade(WP, -1)
        c.p(x, y, col)
# crown molding
c.rect(L, WT, R, WT + 1, "#f6ecd6"); c.rect(L, WT + 2, R, WT + 2, shade("#f6ecd6", -1)); c.rect(L, WT + 3, R, WT + 3, shade(WP, -2))
c.tint(L, WT + 4, R, WT + 6, -1, dither=8)
# chair rail + wainscot
WS = "#efe2c6"
c.rect(L, 41, R, 41, shade(WS, 1)); c.rect(L, 42, R, 42, shade(WS, -1))
for y in range(43, 52):
    for x in range(L, R + 1):
        col = shade(WS, 0)
        m = (x - L) % 16
        if m == 0: col = shade(WS, -2)
        elif m == 1: col = shade(WS, 1)
        if y == 44 and 2 <= m <= 14: col = shade(WS, -1)
        if y == 50 and 2 <= m <= 14: col = shade(WS, 1)
        if m in (2, 14) and 44 <= y <= 50: col = shade(WS, -1 if m == 14 else 1)
        c.p(x, y, col)
c.rect(L, 52, R, 52, shade(WS, 1)); c.rect(L, 53, R, 54, "#e8d9b8"); c.rect(L, 55, R, 55, shade("#e8d9b8", -2))

# floor: honey planks with grain, knots, variation
FL = "#c99a66"
PH = 6
for y in range(WB + 1, FB + 1):
    row = (y - WB - 1) // PH
    ry = (y - WB - 1) % PH
    off = (row * 23) % 44
    for x in range(L, R + 1):
        seg = (x - L + off) // 44
        rr = random.Random(row * 977 + seg * 31)
        k = rr.choice([0, 0, -1, 1, 0])
        base = mix(shade(FL, k), FL, 0.5) if k else hx(FL)
        col = base
        if ry == PH - 1: col = mix(shade(FL, -2), FL, 0.25)
        elif ry == 0: col = shade(base, 1)
        lx = (x - L + off) % 44
        if lx == 0: col = mix(shade(FL, -2), FL, 0.25)
        elif lx == 1 and ry not in (PH - 1,): col = mix(shade(base, 1), base, 0.4)
        c.p(x, y, col)
# grain streaks and knots
for row in range((FB - WB) // PH + 1):
    rr = random.Random(row * 13 + 5)
    for _ in range(9):
        gy = WB + 1 + row * PH + rr.choice([1, 2, 3, 4])
        gx = rr.randint(L, R); ln = rr.randint(5, 16)
        for x in range(gx, min(R, gx + ln)):
            if gy <= FB:
                cur = c.get(x, gy)[:3]
                c.p(x, gy, mix(shade(cur, -1), cur, 0.45))
    for _ in range(2):
        kx = rr.randint(L + 4, R - 4); ky = WB + 1 + row * PH + 2
        if ky + 1 <= FB:
            c.p(kx, ky, shade(FL, -2)); c.p(kx + 1, ky, shade(FL, -1)); c.p(kx - 1, ky, mix(shade(FL, -1), FL, .5))
# worn path (lighter) from door to rug
# ambient occlusion along walls
c.tint(L, WB + 1, R, WB + 2, -2)
c.tint(L, WB + 3, R, WB + 4, -1)
c.tint(L, WB + 5, R, WB + 6, -1, dither=6)
c.tint(L, WB + 1, L + 1, FB, -1)
c.tint(R - 1, WB + 1, R, FB, -1)
c.tint(L, FB - 1, R, FB, -1)

# doorway + mat
c.rect(88, FB + 1, 103, FB + 5, INK)
c.box(86, 158, 105, 166, "#9c5b3f")
for x in range(89, 103):
    for y in range(160, 165):
        if (x + y) % 3 == 0: c.p(x, y, shade("#9c5b3f", -1))
c.rect(87, 166, 104, 166, ol("#9c5b3f"))


def floor_shadow(x0, y0, x1, y1, strong=True):
    BASE.tint(x0, y0, x1, y1, -2)
    if strong: BASE.tint(x0 + 1, y0, x1 - 1, y0, -1)


# ======================= WALL DECOR =======================
# sunset poster above bed (tape corners)
c.rect(15, 13, 37, 37, ol("#36507a"))
for y in range(14, 27):
    t = (y - 14) / 13
    col = mix("#f6a35c", "#ffd889", t)
    c.rect(16, y, 36, y, col)
for dy in range(-6, 7):
    for dx in range(-6, 7):
        if dx * dx + dy * dy <= 30 and 22 + dy < 27: c.p(26 + dx, 22 + dy, "#fff0b0" if dx * dx + dy * dy < 12 else "#ffe08a")
c.rect(16, 27, 36, 36, "#3f5f92")
for y in (28, 30, 32, 34):
    for x in range(17 + (y % 4), 36, 5): c.rect(x, y, x + 1, y, "#6d90c4")
c.rect(16, 27, 36, 27, "#ffcf7a")
c.rect(16, 36, 36, 36, shade("#3f5f92", -1))
for (tx, ty) in ((15, 13), (37, 13), (15, 37), (37, 37)): c.p(tx, ty, "#efe6c9")
# polaroid strip under/next to poster
for i, col in enumerate(("#d9734f", "#5a8fc4", "#79a85f")):
    px0 = 39 + 0; py0 = 14 + i * 9
    c.rect(px0, py0, px0 + 6, py0 + 7, "#fbf6ea"); c.outline(px0, py0, px0 + 6, py0 + 7, ol("#fbf6ea"), False)
    c.rect(px0 + 1, py0 + 1, px0 + 5, py0 + 4, col); c.p(px0 + 3, py0 + 2, shade(col, 2))

# cork board above monitor with pinned stuff
c.box(142, 10, 163, 23, "#b98a5a")
for y in range(12, 22):
    for x in range(144, 162):
        c.p(x, y, shade("#c79a68", (-1 if (x * 7 + y * 3) % 5 == 0 else 0)))
notes = [(145, 12, 149, 17, "#fff3a8"), (151, 13, 156, 19, "#ffffff"), (157, 12, 161, 16, "#ffb3c7"), (146, 18, 152, 21, "#a8d8ff"), (155, 17, 160, 21, "#e9e2d0")]
for (a, b, cc, d, col) in notes:
    c.rect(a, b, cc, d, col); c.rect(a, d, cc, d, shade(col, -1))
    c.p((a + cc) // 2, b, "#e0453a")
c.rect(152, 15, 155, 15, "#9aa0ab"); c.rect(152, 17, 154, 17, "#9aa0ab")  # ticket text
# band poster
c.rect(166, 10, 181, 28, ol("#26222c")); c.rect(167, 11, 180, 27, "#26222c")
bolt = [(174, 13), (173, 14), (172, 15), (171, 16), (171, 17), (172, 17), (173, 17), (174, 17), (175, 16), (174, 16), (173, 18), (172, 19), (171, 20), (170, 21)]
for (x, y) in bolt: c.p(x, y, "#ff5fa2"); c.p(x + 1, y, "#ffc2dc")
c.rect(168, 23, 179, 24, "#b8e05a"); c.rect(168, 25, 175, 25, "#6e8a3a")
c.p(167, 11, "#efe6c9"); c.p(180, 11, "#efe6c9")

# window (glass transparent -> sky drawn live)
FR = "#f4ead6"
c.rect(79, 14, 112, 46, ol(FR))
c.rect(80, 15, 111, 45, FR); c.rect(80, 15, 111, 15, shade(FR, 1)); c.rect(111, 16, 111, 45, shade(FR, -1))
GLASS = [(83, 18, 94, 29), (97, 18, 108, 29), (83, 32, 94, 42), (97, 32, 108, 42)]
for (a, b, cc, d) in GLASS:
    for y in range(b, d + 1):
        for x in range(a, cc + 1): BASE.px[x, y] = (0, 0, 0, 0)
    c.rect(a - 1, b - 1, cc + 1, b - 1, shade(FR, -2)); c.rect(a - 1, b - 1, a - 1, d + 1, shade(FR, -2))
# tree tops visible through bottom panes
for x in range(83, 109):
    if 95 <= x <= 96: continue
    hgt = 3 + int(2.5 + 2.5 * math.sin(x * 0.9) + 1.5 * math.sin(x * 0.37))
    for y in range(43 - hgt, 43):
        if y >= 32:
            col = "#4f8a46" if (x + y) % 3 else "#3d7340"
            if y == 43 - hgt: col = "#78b05a"
            c.p(x, y, col)
# far rooftop sliver
for x in range(99, 108): c.p(x, 36 if x < 104 else 37, "#b0574a")
# sill + cactus
c.rect(77, 44, 114, 48, ol(FR)); c.rect(78, 45, 113, 47, FR); c.rect(78, 45, 113, 45, shade(FR, 1)); c.rect(78, 47, 113, 47, shade(FR, -2))
c.rect(102, 40, 106, 44, ol("#c86f4a")); c.rect(103, 41, 105, 43, "#c86f4a"); c.p(103, 41, shade("#c86f4a", 1))
c.rect(103, 36, 105, 40, "#5f9c55"); c.p(103, 36, shade("#5f9c55", 1)); c.p(105, 38, shade("#5f9c55", -1)); c.p(102, 37, "#5f9c55"); c.p(104, 35, "#ff9fb8")
# curtains: warm mustard with folds + rod
c.rect(71, 11, 120, 12, "#5a3b2b"); c.p(70, 11, INK); c.p(121, 11, INK); c.rect(71, 11, 120, 11, shade("#5a3b2b", 1))
CU = "#e3a94c"
for (a, b) in ((72, 81), (110, 119)):
    for y in range(13, 51):
        for x in range(a, b + 1):
            f = (x - a) % 4
            col = shade(CU, [1, 0, -1, 0][f])
            if y > 34 and y < 38: col = shade(col, -1)
            c.p(x, y, col)
    # flare at bottom
    for x in range(a, b + 1): c.p(x, 51, shade(CU, -1))
    c.outline(a - 1, 13, b + 1, 52, ol(CU), False)
    c.rect(a, 35, b, 36, "#a8432f"); c.rect(a, 35, b, 35, shade("#a8432f", 1))

# ======================= FURNITURE =======================
# --- bookshelf
floor_shadow(56, 60, 72, 63)
SH = "#8e5a3e"
c.box(56, 18, 71, 60, SH)
c.rect(56, 18, 71, 20, shade(SH, 1)); c.rect(56, 18, 71, 18, ol(SH))
cols = ["#d9534f", "#4a78b5", "#f0c05a", "#5aa36b", "#e8e2d0", "#8a63b0", "#e0814a", "#3f8f8f"]
rnd = random.Random(3)
for i, sy in enumerate((22, 31, 40, 49)):
    c.rect(58, sy, 69, sy + 7, shade(SH, -3))
    x = 58
    if i == 1:
        # little trophy + figure
        c.rect(59, sy + 3, 61, sy + 4, "#f2c94c"); c.p(60, sy + 5, "#c79a2a"); c.rect(59, sy + 6, 61, sy + 7, "#c79a2a"); c.p(59, sy + 3, "#fff0a0")
        x = 63
    if i == 3:
        # CDs stacked flat
        for j in range(4): c.rect(58, sy + 7 - j * 2, 64, sy + 7 - j * 2, ["#cfd6e2", "#8ea4c8", "#e9a0a0", "#cfd6e2"][j]); c.rect(58, sy + 6 - j * 2, 64, sy + 6 - j * 2, "#2e2a3a")
        x = 66
    while x < 70:
        w = rnd.choice([1, 2, 2]); hgt = rnd.choice([5, 6, 7, 7])
        col = rnd.choice(cols)
        for xx in range(x, min(69, x + w - 1) + 1):
            c.rect(xx, sy + 7 - hgt + 1, xx, sy + 7, col if xx == x else shade(col, -1))
            c.p(xx, sy + 7 - hgt + 1, shade(col, 1))
        if rnd.random() < 0.25 and x < 67:
            c.p(x + w, sy + 7, shade(rnd.choice(cols), -1)); c.p(x + w + 1, sy + 6, rnd.choice(cols)); x += 1
        x += w
    c.rect(57, sy + 8, 70, sy + 8, shade(SH, 1))

# --- TV stand + TV + console
floor_shadow(121, 66, 143, 70)
TS = "#a06a45"
c.box(119, 49, 142, 56, TS)
c.box(119, 56, 142, 67, shade(TS, -1), hi=False)
c.rect(122, 58, 139, 65, shade(TS, -4))
CON = "#5d6172"
c.box(123, 60, 134, 64, CON); p_ = EM.p
EM.p(125, 62, "#7cff6a")
c.rect(128, 61, 133, 61, shade(CON, -2))
# game cases
for j, col in enumerate(("#2e6bd1", "#2bb35a")):
    c.rect(136, 64 - j * 2, 139, 65 - j * 2, col); c.rect(136, 64 - j * 2, 139, 64 - j * 2, shade(col, 1))
# TV body
TV = "#5a5c68"
c.box(120, 30, 141, 51, TV)
c.rect(122, 31, 139, 33, shade(TV, 1)); c.rect(122, 31, 139, 31, shade(TV, 2))
c.rect(123, 34, 137, 48, ol(TV))
for i in range(6): c.p(127 - i, 29 - i, "#3a3a46"); c.p(134 + i, 29 - i, "#3a3a46")
c.p(121, 23, "#c9ccd8"); c.p(140, 23, "#c9ccd8")
c.rect(138, 36, 139, 37, shade(TV, -2)); c.rect(138, 39, 139, 40, shade(TV, -2)); EM.p(139, 45, "#ff5050")
# TV screen (emissive): a little platformer
for y in range(35, 48):
    for x in range(124, 137):
        EM.p(x, y, mix("#4a8be8", "#9cd0ff", (y - 35) / 12))
for x in range(124, 137): EM.p(x, 45, "#5cb84a"); EM.p(x, 46, "#8a5a3a"); EM.p(x, 47, "#6e4630")
EM.rect(127, 43, 128, 44, "#ff4a3a"); EM.p(127, 42, "#ffd2a0")
EM.rect(131, 39, 133, 39, "#c8803a"); EM.p(132, 37, "#ffe14a")
EM.rect(129, 36, 131, 36, "#ffffff"); EM.rect(128, 37, 132, 37, "#ffffff")
for y in range(35, 48, 2):
    for x in range(124, 137):
        r_, g_, b_, a_ = EM.px[x, y]
        EM.px[x, y] = (int(r_ * .86), int(g_ * .86), int(b_ * .9), 255)
# controller on floor + cable
c.box(118, 92, 125, 96, "#4a4d5c")
c.p(119, 94, "#e0453a"); c.p(123, 93, "#59c46b"); c.p(124, 94, "#4f8be0")
for i, (x, y) in enumerate([(122, 91), (123, 89), (124, 87), (125, 85), (126, 83)]): pass
cable = [(121, 91), (121, 90), (120, 89), (119, 88), (118, 87), (117, 86), (117, 85)]

# --- desk, PC, monitor
floor_shadow(144, 70, 183, 74)
DK = "#b07b4e"
c.box(143, 46, 182, 55, DK)
c.rect(144, 47, 181, 47, shade(DK, 2))
c.box(143, 55, 182, 61, shade(DK, -1), hi=False)
c.rect(157, 57, 168, 59, shade(DK, -3)); c.rect(161, 58, 164, 58, "#ead08a")
c.box(143, 61, 146, 72, shade(DK, -2), hi=False); c.box(179, 61, 182, 72, shade(DK, -2), hi=False)
PCc = "#ddd2b6"
c.box(167, 60, 177, 72, PCc)
c.rect(169, 62, 175, 62, shade(PCc, -2)); c.rect(169, 64, 175, 64, shade(PCc, -2)); c.rect(169, 66, 172, 66, shade(PCc, -2))
EM.p(171, 70, "#5eff5e"); EM.p(173, 70, "#ffb03a")
# monitor
MN = "#e2d8bc"
c.box(146, 24, 168, 46, MN)
c.rect(148, 25, 166, 26, shade(MN, 1))
c.rect(149, 27, 165, 42, ol(MN))
c.box(152, 45, 162, 48, shade(MN, -1))
for y in range(28, 42):
    for x in range(150, 165): EM.p(x, y, mix("#2c8a9a", "#3aa7a5", (y - 28) / 13))
EM.rect(151, 29, 157, 39, "#e8edf5"); EM.rect(151, 29, 157, 30, "#2b4f9e")
for (yy, on) in ((32, True), (34, True), (36, False), (38, True)):
    EM.p(152, yy, "#f5c400" if on else "#9aa0ab"); EM.rect(153, yy, 156 - (yy % 3 == 0), yy, "#6a7486")
EM.rect(159, 33, 164, 39, "#e8edf5"); EM.rect(159, 33, 164, 33, "#2b4f9e"); EM.rect(160, 35, 163, 35, "#6a7486"); EM.rect(160, 37, 162, 37, "#6a7486")
EM.rect(150, 41, 164, 41, "#d2cbb6"); EM.rect(150, 41, 152, 41, "#4caf50")
c.p(164, 44, shade(MN, -2)); EM.p(166, 44, "#5eff5e")
# keyboard, mouse, soda, lamp
c.box(149, 49, 166, 53, "#e9e0c8")
for y in (50, 52):
    for x in range(151, 165, 2): c.p(x, y, shade("#e9e0c8", -2))
c.box(168, 49, 171, 53, "#e9e0c8"); c.p(169, 50, shade("#e9e0c8", -2))
c.rect(172, 50, 174, 53, ol("#d23c3c")); c.rect(173, 50, 173, 52, "#d23c3c"); c.p(173, 50, "#f0c0c0")
LMP = "#e05a46"
for i in range(6): c.p(178, 48 - i, "#3d3d48")
for i in range(4): c.p(178 - i, 42 - i, "#3d3d48")
c.box(172, 34, 178, 39, LMP)
LAMP.rect(173, 40, 177, 40, "#fff1b0"); LAMP.rect(174, 41, 176, 41, "#ffe48a")
c.box(176, 48, 181, 50, "#3d3d48")
# trash bin w/ crumpled paper (by the window)
floor_shadow(106, 69, 115, 71)
c.box(106, 58, 114, 70, "#7d8494")
c.rect(107, 59, 113, 60, shade("#7d8494", -3))
c.p(108, 58, "#f4f1e8"); c.p(109, 57, "#f4f1e8"); c.p(110, 58, "#dcd8cc"); c.p(112, 57, "#f4f1e8")
for x in range(107, 114, 2): c.rect(x, 62, x, 68, shade("#7d8494", -1))
c.rect(100, 70, 102, 72, "#f4f1e8"); c.p(101, 71, "#c9c4b6")

# --- bed
floor_shadow(11, 100, 48, 104); BASE.tint(45, 58, 48, 100, -2)
BW = "#97603f"
c.box(9, 36, 46, 55, BW)
c.rect(13, 41, 42, 51, shade(BW, -2)); c.outline(13, 41, 42, 51, shade(BW, -3), False)
for x in range(15, 41, 5): c.rect(x, 42, x, 50, shade(BW, -1))
c.box(8, 32, 13, 57, shade(BW, 1)); c.box(42, 32, 47, 57, shade(BW, 1))
c.rect(8, 32, 13, 32, ol(BW)); c.rect(42, 32, 47, 32, ol(BW))
c.rect(9, 33, 12, 33, shade(BW, 3)); c.rect(43, 33, 46, 33, shade(BW, 3))
SHEET = "#f3ecdc"
c.box(10, 55, 45, 100, SHEET, hi=False, sh=False)
# pillow
PL = "#fbf7ee"
c.box(14, 57, 40, 66, PL)
c.rect(15, 58, 39, 58, "#ffffff"); c.rect(26, 59, 27, 64, shade(PL, -1)); c.p(20, 64, shade(PL, -1)); c.p(33, 60, shade(PL, -1))
# phone on bed by pillow
c.box(36, 67, 39, 72, "#b9c0cc"); EM.p(37, 68, "#8fd8ff"); EM.p(38, 68, "#8fd8ff")
# folded sheet
c.rect(11, 67, 44, 69, shade(SHEET, 1)); c.rect(11, 70, 44, 70, shade(SHEET, -2))
# patchwork quilt with stitches
QC = ["#cf5a4e", "#efd8a0", "#5679b0", "#efd8a0", "#6da35e", "#f1a85b"]
for y in range(71, 95):
    for x in range(11, 45):
        q = QC[((x - 11) // 6 + (y - 71) // 6 * 2) % len(QC)]
        col = shade(q, 0)
        lx, ly = (x - 11) % 6, (y - 71) % 6
        if lx == 0 or ly == 0: col = shade(q, -1)
        if (lx == 0 or ly == 0) and (x + y) % 2 == 0: col = shade(q, 1)  # stitching
        c.p(x, y, col)
# crumpled lump where someone got up
c.tint(24, 73, 36, 77, 1); c.tint(25, 78, 37, 80, -1); c.tint(23, 74, 23, 79, -1, dither=10)
# side shading + drape off right side and foot
c.tint(41, 71, 44, 94, -1)
for y in range(76, 98):
    x = 45 + (1 if y > 82 else 0) + (1 if y > 90 else 0)
    for xx in range(44, x + 1): c.p(xx, y, shade(QC[0], -1 if xx > 44 else 0))
    c.p(x + 1, y, ol(QC[0]))
c.rect(11, 95, 44, 97, shade("#cf5a4e", -1)); c.rect(11, 98, 44, 98, shade("#cf5a4e", -3))
c.box(10, 98, 45, 102, shade(BW, -1))
c.outline(10, 55, 45, 102, ol(BW), False)
# open book on bed
c.rect(17, 82, 28, 88, ol("#f7f1e2")); c.rect(18, 83, 22, 87, "#f7f1e2"); c.rect(23, 83, 27, 87, shade("#f7f1e2", -1))
for yy in (84, 86): c.rect(19, yy, 21, yy, "#a9a08c"); c.rect(24, yy, 26, yy, "#a9a08c")

# --- nightstand + lava lamp + clock
floor_shadow(48, 68, 63, 71)
NS = "#b07b4e"
c.box(47, 50, 61, 58, NS); c.rect(48, 51, 60, 51, shade(NS, 2))
c.box(47, 58, 61, 69, shade(NS, -1), hi=False)
c.rect(49, 61, 59, 61, shade(NS, -3)); c.p(54, 63, "#ead08a"); c.rect(49, 65, 59, 65, shade(NS, -3)); c.p(54, 67, "#ead08a")
# lava lamp
c.rect(48, 47, 52, 51, ol("#5b5f72")); c.rect(49, 48, 51, 50, "#8a90a8")
c.rect(48, 37, 52, 37, ol("#5b5f72")); c.rect(49, 36, 51, 36, "#8a90a8")
for y in range(38, 47):
    for x in range(48, 53):
        edge = x in (48, 52)
        EM.p(x, y, "#9b3f8f" if edge else "#d0559c")
EM.rect(49, 39, 50, 41, "#ffb36b"); EM.rect(50, 44, 51, 45, "#ff9a5a"); EM.p(51, 42, "#ffd08a")
# clock
c.box(54, 45, 60, 51, "#2e2c38"); EM.rect(55, 47, 59, 48, "#ff4a3a"); EM.p(57, 47, "#2e2c38")

# ======================= FLOOR ITEMS =======================
# rug: woven, fringe
RG = "#b24a43"
floor_shadow(66, 140, 131, 141, False)
c.rect(64, 100, 129, 139, ol(RG))
c.rect(65, 101, 128, 138, RG)
c.rect(67, 103, 126, 136, "#efc97e")
c.rect(69, 105, 124, 134, "#477a6f")
for y in range(105, 135):
    for x in range(69, 125):
        cx, cy = (x - 69) % 14, (y - 105) % 10
        d = abs(cx - 7) / 7 * 5 + abs(cy - 5)
        col = None
        if abs(abs(cx - 7) + abs(cy - 5) * 1.4 - 5) < 0.8: col = "#efc97e"
        elif abs(cx - 7) + abs(cy - 5) * 1.4 < 1.5: col = "#d36a4f"
        if col: c.p(x, y, col)
        elif (x + y) % 2 == 0: c.p(x, y, shade("#477a6f", -1) if (x * 3 + y) % 7 == 0 else c.get(x, y)[:3])
for y in range(101, 139):
    for x in range(65, 129):
        if (x + y) % 4 == 0 and c.get(x, y)[:3] == hx(RG): c.p(x, y, shade(RG, -1))
for x in range(65, 129, 2): c.p(x, 99, "#f3e6c8"); c.p(x + 1, 140, "#f3e6c8")
c.tint(65, 101, 128, 101, 1)
# magazines + CD case near bean bag
c.rect(100, 82, 109, 88, ol("#f4f1e8")); c.rect(101, 83, 108, 87, "#e8604c"); c.rect(102, 84, 107, 84, "#ffffff"); c.rect(102, 86, 105, 86, "#2b2a33")
c.rect(105, 86, 113, 92, ol("#f4f1e8")); c.rect(106, 87, 112, 91, "#5aa0d8"); c.rect(107, 88, 111, 88, "#fff0a0"); c.p(109, 90, "#ffffff")
c.rect(92, 92, 97, 97, ol("#cfd6e2")); c.rect(93, 93, 96, 96, "#cfd6e2"); c.p(94, 94, "#ffffff"); c.p(95, 95, "#9fb0c8")
# controller (drawn earlier as box) + cable to console
for (x, y) in [(121, 91), (121, 89), (120, 87), (120, 85), (121, 83), (122, 81), (123, 79), (124, 77), (125, 75), (126, 73), (127, 71), (128, 69), (129, 67)]:
    c.p(x, y, "#2b2a33"); c.p(x, y + 1, "#2b2a33")
c.box(116, 91, 126, 97, "#4a4d5c"); c.p(118, 93, "#e0453a"); c.p(123, 93, "#59c46b"); c.p(124, 94, "#4f8be0"); c.p(122, 94, "#f2c94c")
c.rect(117, 92, 125, 92, shade("#4a4d5c", 1))

# sneakers by bed
for sx, flip in ((51, False), (58, True)):
    c.rect(sx, 106, sx + 5, 112, ol("#f4f1e8"))
    c.rect(sx + 1, 107, sx + 4, 111, "#f4f1e8"); c.rect(sx + 1, 111, sx + 4, 111, "#d14a44")
    c.rect(sx + 2, 107, sx + 3, 108, "#3a4a6a"); c.p(sx + 1 if not flip else sx + 4, 109, "#d14a44")
    c.clear(sx, 106); c.clear(sx + 5, 106)
floor_shadow(51, 113, 64, 113, False)
# laundry basket in corner w/ clothes
floor_shadow(11, 164, 30, 166, False)
LB = "#d8c29a"
c.box(11, 148, 29, 164, LB)
for y in range(152, 163, 2):
    for x in range(12, 29): c.p(x, y, shade(LB, -1))
for x in range(13, 29, 3): c.rect(x, 151, x, 163, shade(LB, -2))
c.rect(12, 147, 28, 150, "#4a6aa0"); c.rect(14, 145, 20, 148, "#e8604c"); c.rect(22, 145, 26, 147, "#f4f1e8"); c.p(23, 146, shade("#f4f1e8", -1))
c.rect(12, 150, 28, 150, ol(LB))
# clothes pile
floor_shadow(30, 128, 52, 130, False)
blobs = [(37, 123, 8, 4, "#4a6aa0"), (45, 121, 6, 4, "#d9534f"), (33, 119, 4, 3, "#f2efe6"), (41, 126, 6, 2, "#5e5a6e")]
for (cx, cy, rx, ry, col) in blobs: c.ellipse(cx, cy, rx, ry, col, edge=0.65)
for (cx, cy, rx, ry, col) in blobs:
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            d = ((x - cx) / (rx + 1)) ** 2 + ((y - cy) / (ry + 1)) ** 2
            if 0.82 < d <= 1.05 and c.get(x, y)[:3] not in [shade(b[4], 0) for b in blobs] + [shade(b[4], -1) for b in blobs]:
                c.p(x, y, INK)
c.rect(44, 119, 46, 119, "#ff8a85"); c.rect(35, 122, 40, 122, shade("#4a6aa0", 1))
# skateboard
floor_shadow(21, 150, 49, 152, False)
c.rect(20, 142, 48, 148, INK)
c.rect(21, 143, 47, 147, "#2d2a35")
for x in range(22, 47):
    for y in range(144, 147):
        if (x * 5 + y * 3) % 7 == 0: c.p(x, y, "#3c3846")
c.rect(21, 143, 47, 143, "#4a4558")
c.clear(20, 142); c.clear(48, 142); c.clear(20, 148); c.clear(48, 148)
c.rect(21, 148, 47, 148, "#e0814a"); c.rect(21, 148, 47, 148, shade("#e0814a", -1))
for wx in (24, 43): c.rect(wx, 149, wx + 1, 150, "#f2d36a"); c.p(wx, 149, "#fff0a8")

# ======================= OCCLUDERS (drawn into base too) =======================
occ = []


def bean(cv):
    BB = "#8f6bb3"
    for y in range(70, 93):
        for x in range(113, 144):
            dx, dy = (x - 128.5) / 14.5, (y - 82) / 10.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                k = 0
                if dx < -0.15 and dy < -0.05: k = 1
                if dx < -0.45 and dy < -0.35 and d < 0.55: k = 2
                if d > 0.7 and (dx > 0.1 or dy > 0.35): k = -1
                if d > 0.86 and (dx > 0.2 or dy > 0.5): k = -2
                cv.p(x, y, shade(BB, k))
            elif d <= 1.13:
                cv.p(x, y, ol(BB))
    for i in range(9): cv.p(121 + i, 81 + i // 4, shade(BB, -2))
    for i in range(5): cv.p(132 + i, 76 - i // 3, shade(BB, -1))
    cv.p(123, 75, shade(BB, 3)); cv.p(124, 75, shade(BB, 3)); cv.p(122, 76, shade(BB, 2))


def chair(cv):
    CH = "#3d63a0"; HD = "#8e95a8"
    cv.box(152, 62, 168, 73, CH)
    # hoodie draped over back
    cv.rect(151, 61, 169, 66, ol(HD)); cv.rect(152, 62, 168, 65, HD); cv.rect(152, 62, 168, 62, shade(HD, 1))
    cv.rect(151, 66, 154, 72, ol(HD)); cv.rect(152, 66, 153, 71, shade(HD, -1))
    cv.rect(166, 66, 169, 70, ol(HD)); cv.rect(167, 66, 168, 69, shade(HD, -1))
    cv.p(159, 64, "#f4f1e8"); cv.p(160, 65, "#f4f1e8"); cv.p(161, 64, "#f4f1e8")
    cv.box(153, 73, 167, 79, shade(CH, -1))
    cv.rect(159, 80, 161, 83, "#3d3d48"); cv.p(159, 80, "#6a6a78")
    cv.rect(153, 84, 167, 84, "#26222c"); cv.p(153, 85, "#26222c"); cv.p(167, 85, "#26222c"); cv.p(160, 85, "#26222c")


def backpack(cv):
    BP = "#4f8a5a"
    cv.box(159, 136, 175, 156, BP)
    cv.rect(161, 135, 173, 136, ol(BP))
    cv.box(161, 145, 173, 154, shade(BP, -1))
    cv.rect(162, 147, 172, 147, "#e3dcc8"); cv.p(167, 148, "#c9c2ae")
    cv.rect(162, 138, 163, 144, shade(BP, -2)); cv.rect(171, 138, 172, 144, shade(BP, -2))
    cv.rect(165, 132, 169, 132, ol(BP)); cv.p(165, 133, ol(BP)); cv.p(169, 133, ol(BP)); cv.p(165, 134, ol(BP)); cv.p(169, 134, ol(BP))
    # keychains / pins
    cv.p(174, 149, "#f2c94c"); cv.p(175, 150, "#f2c94c"); cv.p(175, 151, "#ff6fa8")
    cv.p(163, 140, "#ff6fa8"); cv.p(170, 141, "#4fb0ff")


for name, fn, shadow_rect, baseline in (("bean", bean, (115, 88, 145, 93), 91),
                                         ("chair", chair, (152, 84, 170, 87), 85),
                                         ("pack", backpack, (158, 155, 177, 158), 156)):
    floor_shadow(*shadow_rect, strong=False)
    fn(BASE)
    layer = Cv(); fn(layer)
    bb = layer.im.getbbox()
    crop = layer.im.crop(bb); crop.save(OUTD + f"occ_{name}.png")
    occ.append({"name": name, "x": bb[0], "y": bb[1], "baseline": baseline})

BASE.im.save(OUTD + "base.png")
EM.im.save(OUTD + "emissive.png")
LAMP.im.save(OUTD + "emissive_lamp.png")

# quick unlit preview with a flat sky
prev = Image.new("RGBA", (W, H), (150, 205, 240, 255))
prev.alpha_composite(BASE.im); prev.alpha_composite(EM.im)
prev.resize((W * 4, H * 4), Image.NEAREST).save(OUTD + "preview.png")
print("ok", occ)
