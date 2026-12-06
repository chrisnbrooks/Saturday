"""Saturday — player sprite: blond messy hair, glasses, ringer tee over striped thermal, skinny jeans, chain, skate shoes.
Frame 20x40. Sheet rows: down, left, right, up. Cols: stand, step-L, pass, step-R, pass.
Run from the repo root:  python3 tools/art/player.py  -> assets/characters/player.png (+ player_preview.png)"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "characters")
from PIL import Image

FW, FH = 20, 40
PAL = {
    "L": "#fff1a8", "Y": "#f0c860", "y": "#c98f45", "z": "#8f5b3c",
    "S": "#f5c9a2", "s": "#dc9a83", "q": "#b06a6a", "P": "#ef9c8c", "n": "#8a80a8",
    "G": "#3b3350", "g": "#d8f0ff", "E": "#2a1f33", "m": "#b9575a",
    "H": "#69b5a5", "T": "#3f8f86", "t": "#2e6b6f", "u": "#244f5c",
    "R": "#f0e2c2", "V": "#c9b996", "X": "#ffd35a", "W": "#fff7e0",
    "A": "#a8abbf", "a": "#6f7290", "w": "#2d2a3a", "v": "#e8e6ee",
    "K": "#6d80b4", "J": "#46578d", "j": "#2f3a68", "C": "#d8dbe6",
    "O": "#f4f0e6", "o": "#b9b2c6", "r": "#d4463f", "b": "#d9a86a",
}
INK = (42, 26, 36, 255)

FRONT = [
    ".......YY...Y.......",
    ".....yYLYY.YYY.Y....",
    "....yYLLYYYYLYYYY...",
    "...yYLLYYYYYLLYYYy..",
    "..yYYLYYYYyYYLYYYYy.",
    ".yYYYYYyyYYYYYYyYYyy",
    "..yYYyyYYYYYyyYYYYy.",
    "..yYyYSSyYYYYYyyYYy.",
    "..yySSSSSyyYYYYYyyy.",
    "...ySSSSSSSSyYYYSy..",
    "...ySGGGGSSGGGGSsy..",
    "...ySGgEGGGGgEGSsy..",
    "...ySGSEGSSGSEGSsy..",
    "...ySGnnGSSGnnGSsy..",
    "....sSPSSmmSSPSs....",
    ".....sSSSSSSSSs.....",
    "......ssSSSSss......",
    "........ssss........",
    "......TTRRRRTT......",
    "....HHTTTRRTTTTt....",
    "....HTTTTTTTTTTt....",
    "....RRtTTXXTTtRR....",
    "....AA.TXWWXT.AA....",
    "....aa.TXWWXt.aa....",
    "....AA.TTXXTt.AA....",
    "....aa.TTTTTt.aa....",
    "....AA.uuuuuu.AA....",
    "....aa.JCJJJj.aa....",
    "....wv.JCJJJj.vw....",
    "....SS.JJCJJj.SS....",
    "....ss.KJjjJj.ss....",
    ".......KJ..Jj.......",
    ".......KJ..Jj.......",
    ".......KJ..Jj.......",
    ".......KJ..Jj.......",
    "......OrOoOrOo......",
    "......OOOoOOOo......",
    "......bbbbbbbb......",
]

BACK = [
    ".......YY...Y.......",
    ".....yYLYY.YYY.Y....",
    "....yYLLYYYYLYYYY...",
    "...yYLLYYYYYLLYYYy..",
    "..yYYLYYYYyYYLYYYYy.",
    ".yYYYYYyyYYYYYYyYYyy",
    "..yYYyyYYYYYyyYYYYy.",
    "..yYYYLLYYYYYyYYYy..",
    "..yYYYYLYYYYYYyYYyy.",
    "..yYYyYYYYYYYYyYYyy.",
    "..yYYYyYYYYYyYYYYzy.",
    "..syYYYYYyYYYYYYyzs.",
    "...syzYYYyYYYyYzys..",
    "...szyYyzYYzyYyzs...",
    "....szyzyzyzyzys....",
    ".....sSSSSSSSSs.....",
    "......ssSSSSss......",
    "........ssss........",
    "......TTRRRRTT......",
    "....HHTTTTTTTTTt....",
    "....HTTTTTTTTTTt....",
    "....RRtTTTTTTtRR....",
    "....AA.TTTTTT.AA....",
    "....aa.TTTTTt.aa....",
    "....AA.TTTTTt.AA....",
    "....aa.TTTTTt.aa....",
    "....AA.uuuuuu.AA....",
    "....aa.JJJJCj.aa....",
    "....vw.JJJJCj.wv....",
    "....SS.JJJCJj.SS....",
    "....ss.KJjjJj.ss....",
    ".......KJ..Jj.......",
    ".......KJ..Jj.......",
    ".......KJ..Jj.......",
    ".......KJ..Jj.......",
    "......OOOoOOOo......",
    "......OrOoOrOo......",
    "......bbbbbbbb......",
]

SIDE = [  # facing right
    "........YY..Y.......",
    "......yYLYYYYY.Y....",
    ".....yYLLYYYLYYYY...",
    "....yYYLYYYYYLLYYY..",
    "...yyYYYYYyYYYYYYYY.",
    "..yyYYYyyYYYYYYyYYy.",
    "..yYYYyYYYYyyYYYYyY.",
    "...yYYYYyYYYYYyySSY.",
    "...yzYYYyYYYySSSSSy.",
    "...yzyYYYzySSSSSSSS.",
    "...yzyYyzSSSGGGGGS..",
    "...yzyzysGGGGgESGSS.",
    "....zyzysSSSGSESGSs.",
    "....zyzyssSSGnnnGS..",
    ".....zysSSSSSSSPSS..",
    "......ssSSSSSSSSm...",
    ".......sSSSSSSSs....",
    "........ssSSSss.....",
    ".........sss........",
    ".......TTTTRRR......",
    "......HTTTTTTRt.....",
    "......HTTTTTTTt.....",
    "......RTTRRTTtt.....",
    ".......TTAAATTt.....",
    ".......TTaaaTTt.....",
    ".......TTAAATTt.....",
    ".......uuaaauuu.....",
    ".......JJAAAJJj.....",
    ".......JJwvwJJj.....",
    ".......JJSSSCJj.....",
    "........KsssJj......",
    "........KJJJJj......",
    "........KJJJj.......",
    "........KJJJj.......",
    "........KJJJj.......",
    "........OOOOrOO.....",
    "........OOOOOOOo....",
    "........bbbbbbbb....",
]


def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


for name, g in (("front", FRONT), ("back", BACK), ("side", SIDE)):
    for i, row in enumerate(g):
        assert len(row) == 20, (name, i, len(row), row)
    assert len(g) == 38, (name, len(g))


def grid(rows):
    return [[None if ch == "." else ch for ch in row] for row in rows]


def blank():
    return [[None] * 20 for _ in range(38)]


def front_walk(src, phase, back=False):
    """phase 0 stand, 1 step-left, 2 pass, 3 step-right, 4 pass."""
    if phase in (0, 2, 4):
        return [r[:] for r in src]
    g = blank()
    bob = 1
    # upper body (rows 0..30) shifted down by bob
    for y in range(0, 30):
        for x in range(20):
            if src[y][x] is not None and y + bob < 38: g[y + bob][x] = src[y][x]
    # legs: lifted leg raised by 2 rows (foot higher, shorter leg)
    lift_left = (phase == 1) != back
    for y in range(30, 38):
        for x in range(20):
            ch = src[y][x]
            if ch is None or x in (4, 5, 14, 15): continue
            left = x <= 9
            if left == lift_left:
                ny = y - 2
                if ny >= 30 + bob or y >= 35: g[ny][x] = ch
            elif g[y][x] is None:
                g[y][x] = ch
    for y in range(30, 30 + bob + 1):
        for x in range(7, 13):
            if g[y][x] is None and src[30][x] is not None: g[y][x] = src[30][x]
    for x in (4, 5, 14, 15):
        if src[30][x] is not None: g[30 + bob][x] = src[30][x]
    # arm swing: hand rows of one arm up 1, the other down 1 (front view = foreshortening)
    up_cols, dn_cols = ((14, 15), (4, 5)) if (phase == 1) else ((4, 5), (14, 15))
    for x in up_cols:
        col = [g[y][x] for y in range(38)]
        for y in range(22, 31 + bob): g[y][x] = col[y + 1] if y + 1 <= 30 + bob else None
    for x in dn_cols:
        col = [g[y][x] for y in range(38)]
        for y in range(31 + bob, 22, -1): g[y][x] = col[y - 1]
    return g


SIDE_LEGS = {  # rows 31..37, cols 4..17 ; near leg K/J, far leg j-ish
    "stand": [
        "....KJJJJj....",
        "....KJJJj.....",
        "....KJJJj.....",
        "....KJJJj.....",
        "....OOOOrOO...",
        "....OOOOOOOo..",
        "....bbbbbbbb..",
    ],
    "stride": [
        "...jjKJJJj....",
        "..jjj.KJJj....",
        ".jjj...KJJj...",
        "jjj.....KJJ...",
        "ooor.....OOOrO",
        "oooo.....OOOOo",
        "bbb......bbbbb",
    ],
    "pass": [
        "....KJJJjj....",
        "....KJJjjj....",
        "....KJJJjj....",
        ".....KJJ.jj...",
        ".....OOOrOooo.",
        ".....OOOOOoo..",
        ".....bbbbb....",
    ],
}


def side_walk(src, phase):
    g = [r[:] for r in src]
    if phase == 0:
        return g
    legs = SIDE_LEGS["stride" if phase in (1, 3) else "pass"]
    if phase == 3:  # other leg forward: mirror-free swap by recolouring near/far
        legs = [row.replace("K", "#").replace("J", "%").replace("j", "K").replace("#", "j").replace("%", "j") for row in legs]
        legs = [row.replace("o", "@").replace("O", "o").replace("@", "O") for row in legs]
    for y in range(31, 38):
        for x in range(20): g[y][x] = None
        for i, ch in enumerate(legs[y - 31]):
            if ch != ".": g[y][4 + i] = ch
    bob = 1 if phase in (1, 3) else 0
    if bob:
        g2 = blank()
        for y in range(31):
            for x in range(20):
                if g[y][x] is not None: g2[y + 1][x] = g[y][x]
        for y in range(31, 38):
            for x in range(20):
                if g[y][x] is not None and g2[y][x] is None: g2[y][x] = g[y][x]
        g = g2
    # arm swing: hand/arm block cols 9..11 rows 23..29 shift x
    sw = {1: -1, 2: 0, 3: 1, 4: 0}[phase]
    if sw:
        y0, y1 = 23 + bob, 30 + bob
        block = {(x, y): g[y][x] for y in range(y0, y1 + 1) for x in range(9, 12) if g[y][x] in ("a", "A", "w", "v", "S", "s")}
        for (x, y) in block: g[y][x] = "T" if y < 26 + bob else ("u" if y == 26 + bob else ("J" if y < 30 + bob else None))
        for (x, y), ch in block.items():
            nx = x + sw * (1 if y >= y0 + 3 else 0)
            g[y][nx] = ch
    return g


def render(g, flip=False):
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    px = im.load()
    for y in range(38):
        for x in range(20):
            ch = g[y][x]
            if ch: px[x, y + 1] = hx(PAL[ch])
    # auto outline (4-neighbour)
    src = im.copy(); sp = src.load()
    for y in range(FH):
        for x in range(FW):
            if sp[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < FW and 0 <= ny < FH and sp[nx, ny][3] and sp[nx, ny] != INK:
                        px[x, y] = INK; break
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


F, B, Sd = grid(FRONT), grid(BACK), grid(SIDE)
rows = [
    [render(front_walk(F, p)) for p in range(5)],
    [render(side_walk(Sd, p), flip=True) for p in range(5)],
    [render(side_walk(Sd, p)) for p in range(5)],
    [render(front_walk(B, p, back=True)) for p in range(5)],
]
sheet = Image.new("RGBA", (FW * 5, FH * 4), (0, 0, 0, 0))
for j, r in enumerate(rows):
    for i, im in enumerate(r): sheet.paste(im, (i * FW, j * FH), im)
sheet.save(os.path.join(OUT, "player.png"))
prev = Image.new("RGBA", sheet.size, (214, 196, 170, 255)); prev.alpha_composite(sheet)
prev.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST).save(os.path.join(OUT, "player_preview.png"))
print("ok")
