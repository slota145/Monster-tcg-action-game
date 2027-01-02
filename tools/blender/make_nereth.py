"""Nereth, the kingdom of water: assets/models/nereth.glb. Islands, sand that the tide uncovers, the bottom of the sea, shell
houses, piers and a wreck in tiles (each has its own lights), and single things that the game puts where it wants.
Usage: blender -b --factory-startup -P tools/blender/make_nereth.py
Where everything stands is written in src/land/nereth_sim.gd; src/land/nereth_view.gd puts it on the screen, with the sea."""
import math
import os
import re
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import F, mix, rgb, smooth, unit, vec
from town_kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "models", "nereth.glb")
text = open(os.path.join(HERE, "..", "..", "src", "land", "nereth_sim.gd"), encoding="utf-8").read()
RULES = {name: float(value) for name, value in re.findall(r"^const (SAND|BOTTOM|BEACH|LOW_SEA|HIGH_SEA) := (-?[\d.]+)", text, re.M)}
text = text[text.index("# --- PLAN"):text.index("# --- END OF PLAN")]
PLAN = {}
for name, value in re.findall(r"^const (\w+)[^=\n]*= (.*?)(?=^const|^##|\Z)", text, re.M | re.S):
    PLAN[name] = eval(re.sub(r"Vector[23]", "", value.strip()).replace("&", ""))
at = lambda p: (p[0], -p[1])  # from the plan to Blender
HALF = PLAN["NERETH"]
SANDS = [[np.array(at(p), F) for p in line] for line in PLAN["SANDS"]]
WAYS = [[np.array(at(p), F) for p in line] for line in PLAN["WAYS"]]
PIERS = [[np.array(at(p), F) for p in line] for line in PLAN["PIERS"]]
HOMES = {k: at(v) for k, v in PLAN["NERETH_HOMES"].items()}
DRY, DRY_L, PALE, WET = rgb("#9c8c7e"), rgb("#b9a68f"), rgb("#dccbab"), rgb("#6f6a72")
DEEP, DEEP_L = rgb("#1c3c50"), rgb("#2f6470")
SLATE, SLATE_L = rgb("#2c2f46"), rgb("#686c8c")
AQUA = (rgb("#1f5a72"), rgb("#36b6b0"), rgb("#8af0dc"))
PINK = (rgb("#6a2c48"), rgb("#d8586a"), rgb("#ffb09a"))
LILAC = (rgb("#3c2a72"), rgb("#8a5cd0"), rgb("#d0a8ff"))
SHELL, BAND = rgb("#e6d6bc"), rgb("#b4786a")
SAIL = rgb("#cdbf9a")
PEARL = [rgb("#d8dcea"), rgb("#e6d4e2"), rgb("#c6e2e0"), rgb("#ece6d8")]
RUST, RUST_L = rgb("#5a3424"), rgb("#a86438")
OLD, OLD_L = rgb("#3a2f2c"), rgb("#7a6450")
rng = np.random.default_rng(5)
things = {}


def thing(name, seed=1):
    things[name] = Kit(seed)
    return things[name]


def far(p, lines):
    p = np.asarray(p, F)[..., :2]
    best = np.full(p.shape[:-1], 99.0)
    for line in lines:
        for a, b in zip(line[:-1], line[1:]):
            d = b - a
            t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
            best = np.minimum(best, np.linalg.norm(p - a - t[..., None] * d, axis=-1))
    return best


def height(x, y):
    """The same as NerethSim.height()."""
    p = np.stack([np.asarray(x, F), np.asarray(y, F)], -1)
    off = np.full(p.shape[:-1], 99.0)
    for cx, cy, r in PLAN["ISLANDS"]:
        off = np.minimum(off, np.hypot(p[..., 0] - cx, p[..., 1] + cy) - r)
    high = np.clip(-off * RULES["BEACH"], RULES["BOTTOM"], 0)
    d = far(p, SANDS) - PLAN["WIDE_SAND"]
    sand = np.where(d < 3, RULES["SAND"] + (RULES["BOTTOM"] - RULES["SAND"]) * smooth(0, 3, d.astype(F)), RULES["BOTTOM"])
    lx, ly, lr = PLAN["LAKE"]
    lake = -0.35 * smooth(lr, lr - 2, np.hypot(p[..., 0] - lx, p[..., 1] + ly).astype(F))
    return np.where(high < RULES["SAND"], np.maximum(high, sand), np.where(high >= 0, lake, high))


NX, NY, EDGE = 7, 5, 16.0
W, H = HALF[0] + EDGE, HALF[1] + EDGE
tiles = [thing("tile_%d" % i, 50 + i) for i in range(NX * NY)]


def tile(x, y):
    i = int(np.clip((x + W) / (2 * W) * NX, 0, NX - 1)), int(np.clip((y + H) / (2 * H) * NY, 0, NY - 1))
    return tiles[i[1] * NX + i[0]]


# --- the ground
step = 1.15
xs, ys = np.arange(-W, W + step, step), np.arange(-H, H + step, step)
gx, gy = np.meshgrid(xs, ys, indexing="ij")
gx, gy = gx + rng.uniform(-0.25, 0.25, gx.shape), gy + rng.uniform(-0.25, 0.25, gy.shape)
raw = gz = height(gx, gy)
gz = gz + np.where(gz > -0.02, -0.05 - 0.05 * np.abs(np.sin(gx * 1.3 + gy) * np.cos(gy * 0.9 - gx * 0.5)), 0.05 * np.sin(gx * 0.9 + gy * 1.6))
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        v = np.array([(gx[k], gy[k], gz[k]) for k in q], F)
        if raw[i:i + 2, j:j + 2].max() < RULES["BOTTOM"] + 0.02:  # nobody sees the bottom of the deep
            continue
        tris = ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))
        mid = np.array([v[list(t)].mean(0) for t in tris])
        way = far(mid, WAYS)
        c = []
        for m, w in zip(mid, way):
            x, y, z = (float(q_) for q_ in m)
            base = mix(DRY, DRY_L, np.float32(0.5 + 0.5 * math.sin(x * 0.45 + 2 * math.sin(y * 0.4)) * rng.uniform(0.5, 1)))
            green = smooth(0.30, 0.75, np.float32(0.5 + 0.5 * math.sin(x * 0.33 + 1.7) * math.cos(y * 0.41 - x * 0.12)))
            base = mix(base, rgb("#4f7f78"), green * smooth(2.0, 4.0, np.float32(w)) * 0.75)
            base = mix(base, mix(DRY_L, PALE, np.float32(rng.uniform(0.45, 0.85))), smooth(2.6, 0.9, np.float32(w + rng.uniform(-0.25, 0.25))) * 0.9)
            wet = smooth(RULES["HIGH_SEA"] + 0.10, RULES["HIGH_SEA"] - 0.12, np.float32(z))
            under = mix(WET, rgb("#8c8480"), np.float32(rng.uniform(0, 0.5)))
            under = mix(under, rgb("#c2b196"), smooth(2.0, 0.7, np.float32(w)) * 0.65)
            base = mix(base, under, wet)
            base = mix(base, mix(DEEP, DEEP_L, np.float32(rng.uniform(0, 1))), smooth(-1.15, -1.9, np.float32(z)))
            lx, ly, lr = PLAN["LAKE"]
            base = mix(base, rgb("#3a6a80"), smooth(lr - 0.4, lr - 1.6, np.float32(math.hypot(x - lx, y + ly))))
            c.append(base)
        tile(*mid.mean(0)[:2]).put(v, tris, np.array(c), sure=True, soft=0.45)


# --- what everything is built of
def disc(k, p, out, r, colour, glow=False, n=8, squash=1.0):
    """A flat round thing that looks towards `out`."""
    out = unit(vec(*out))
    s = unit(np.cross(UP, out)) if abs(out[2]) < 0.95 else vec(1, 0, 0)
    u = np.cross(out, s)
    k.put([vec(*p) + s * math.cos(a) * r + u * math.sin(a) * r * squash for a in (np.arange(n) + 0.5) / n * math.tau], [tuple(range(n))], colour, glow, sure=True)


def porthole(k, p, out, r=0.3, lit=True):
    """A round window with a wooden rim and a cross."""
    out = unit(vec(*out))
    s, p = unit(np.cross(UP, out)), vec(*p)
    u = np.cross(out, s)
    disc(k, p + out * 0.02, out, r * 1.32, WOOD_L * 0.9, False, 10)
    disc(k, p + out * 0.05, out, r, LIGHT if lit else rgb("#2a3046"), lit, 10)
    for d in (s, u):
        k.line([(*(p + out * 0.07 - d * r), 0.03), (*(p + out * 0.07 + d * r), 0.03)], WOOD, 4)


def whorl(k, p, size, tilt=0.0, lean=0.0, turn=0.0, turns=3.3, shrink=2.2, tall=1.55, pale=SHELL, band=BAND, sides=7, per_turn=11, knobs=0.0):
    """A wound shell; its tip looks up before it is tilted."""
    n = int(turns * per_turn)
    v, f, c = [], [], []
    for i in range(n + 1):
        t = i / n
        a, s = t * turns * math.tau, math.exp(-shrink * t)
        o = vec(math.cos(a), math.sin(a), 0)
        for j in range(sides):
            b = j / sides * math.tau + 0.4
            out = 1 + knobs * (i % 2) * max(0, math.cos(b - 0.6))
            v.append(o * s * (0.52 + 0.50 * out * math.cos(b)) + UP * ((1 - s) * tall + 0.52 * s * math.sin(b)))
    for i in range(n):
        for j in range(sides):
            f.append((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))
            tone = band if i % 4 == 0 or j == 1 else pale
            c.append(mix(tone, rgb("#a89ab0"), np.float32(0.25 * i / n)) * k.rng.uniform(0.92, 1.06))
    f += [tuple(range(sides)), tuple(range(n * sides, n * sides + sides))]
    c += [rgb("#8a5a56"), pale]
    k.put(Kit.tilted(np.array(v, F) * size, tilt, lean, turn) + vec(*p), f, np.array(c))


def coral(k, looks, p, d, r, long, left, bend=0.25, spread=0.72, up=0.35):
    """Branches with blunt ends; from a dark foot to pale tips."""
    low, mid, tip = looks
    d = unit(vec(*d))
    side = unit(np.cross(d, unit(k.rng.normal(size=3)))) * bend * long * k.rng.uniform(0.3, 1)
    m, e = p + d * long * 0.5 + side * 0.5, p + d * long + side
    t0, t1 = min(1, p[2] / 3.6), min(1, e[2] / 3.6)
    tone = lambda t: mix(mix(low, mid, smooth(0.0, 0.45, np.float32(t))), tip, smooth(0.5, 1.05, np.float32(t)) * 0.9)
    ends = [(*(e + unit(e - m) * r * 0.55), r * 0.42)] if left == 0 else []
    k.line([(*p, r), (*m, r * 0.88), (*e, r * 0.80), *ends], tone(t0), 6 if left > 2 else 5 if left == 2 else 4, 1, False, 1, tone(t1 + (0.25 if left == 0 else 0)))
    if left == 0:
        return
    turn = k.rng.uniform(0, math.tau)
    n = 3 if k.rng.random() < 0.45 else 2
    a = unit(np.cross(d, vec(0.3, 0.9, 0.2)))
    b = np.cross(d, a)
    for i in range(n):
        q = turn + i / n * math.tau
        way = unit(d * (1 - spread * 0.35) + (a * math.cos(q) + b * math.sin(q)) * spread + UP * up)
        coral(k, looks, e - d * r * 0.3, way, r * 0.74, long * k.rng.uniform(0.62, 0.85), left - 1, bend, spread, up)


def boulder(k, x, y, r, high, z=0.0):
    """A group of dark rocks with flat tops."""
    for i in range(max(3, int(r * 3))):
        a = i * 2.4 + x
        t = math.sqrt((i + 0.3) / max(3, int(r * 3)))
        s = r * (0.72 - 0.34 * t) * rng.uniform(0.85, 1.15)
        p = (x + math.cos(a) * t * r * 0.62, y + math.sin(a) * t * r * 0.62, z + high * (1 - t) * 0.35)
        k.lump(p, (s, s * rng.uniform(0.8, 1.1), s * rng.uniform(0.7, 1.0) * (1.25 - 0.5 * t) * high / r), mix(SLATE, SLATE_L, np.float32(rng.uniform(0.15, 0.9))), False, 0.2)


def tuft(k, x, y, z, size, looks, n=5, glow=True):
    """An anemone: fingers with bright tips."""
    for i in range(n):
        a = i * 2.4
        t = math.sqrt((i + 0.4) / n)
        d = vec(math.cos(a) * t * 0.6, math.sin(a) * t * 0.6, 1)
        p = vec(x, y, z) + vec(math.cos(a), math.sin(a), 0) * t * 0.18 * size
        q = p + d * size * rng.uniform(0.4, 0.62)
        k.line([(*p, 0.055 * size), (*q, 0.05 * size)], looks[1], 3, 1, False, 1, looks[2])
        if glow:
            k.line([(*q, 0.05 * size), (*(q + d * 0.09 * size), 0.02 * size)], looks[2], 3, 1, True)


def kelp(k, x, y, z, high, looks, n=3):
    for i in range(n):
        a, s = i * 2.1 + x, rng.uniform(0.7, 1.1)
        p = vec(x + math.cos(a) * 0.16, y + math.sin(a) * 0.16, z)
        pts = [(*(p + vec(math.sin(t * 5 + a) * 0.16 * t, math.cos(t * 4 + a) * 0.10 * t, t * high * s)), w * 0.10) for t, w in ((0, 0.5), (0.25, 0.9), (0.5, 1.0), (0.75, 0.7), (1, 0.08))]
        k.line(pts, looks[0] * 1.2, 4, 1, False, 0.35, looks[2])


def sponge(k, x, y, z, size, looks):
    for i in range(5):
        a = i * 2.4 + x
        t = 0.22 * math.sqrt(i) * size
        high = size * rng.uniform(0.35, 0.75)
        k.turned((x + math.cos(a) * t, y + math.sin(a) * t, z), [(0, 0.10 * size), (high * 0.8, 0.14 * size), (high, 0.19 * size), (high * 0.97, 0.12 * size), (high * 0.7, 0.06 * size, looks[0])], 6, looks[1] * rng.uniform(0.85, 1.1))


def star(k, x, y, z, r, tone):
    v = [vec(x, y, z + r * 0.28)]
    turn = rng.uniform(0, 6)
    for i in range(10):
        a = i / 10 * math.tau + turn
        v.append(vec(x + math.cos(a) * r * (1 if i % 2 == 0 else 0.40), y + math.sin(a) * r * (1 if i % 2 == 0 else 0.40), z + 0.02))
    k.put(v, [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)], tone, sure=True)


def clam_shell(k, x, y, z, r, tone, turn):
    """A flat ribbed shell on the sand."""
    v = [vec(x, y, z + 0.03)] + [vec(x + math.cos(turn + a) * r * (1 if i % 2 else 0.88), y + math.sin(turn + a) * r * (1 if i % 2 else 0.88), z + (0.10 * r if i % 2 else 0.02)) for i, a in enumerate(np.linspace(-1.25, 1.25, 9))]
    k.put(v, [(0, i + 1, i + 2) for i in range(8)], np.array([tone * (1.05 if i % 2 else 0.86) for i in range(8)]), sure=True)


free = lambda x, y, more=0.0: all(math.hypot(x - q[0], y + q[1]) > q[2] + more for q in TAKEN)
TAKEN = [PLAN["FOOT"], PLAN["TOWER"]] + [(*h[:2], 3.2) for h in PLAN["HOUSES"]] + [(*q, 1.4) for q in PLAN["CONCHES"] + PLAN["PEARLS"]] + list(PLAN["WRECK"])

for x, y, r in PLAN["ROCKS"]:
    x, y = at((x, y))
    k = tile(x, y)
    boulder(k, x, y, r, r * rng.uniform(1.0, 1.7), min(0, float(height(x, y))))
    for i in range(3):
        a = rng.uniform(0, math.tau)
        px, py = x + math.cos(a) * (r + 0.35), y + math.sin(a) * (r + 0.35)
        tuft(k, px, py, float(height(px, py)) - 0.03, rng.uniform(0.6, 1.0), (AQUA, PINK, LILAC)[i])

# rocks that stand in the deep, around the kingdom and between the islands
for i in range(900):
    x, y = float(rng.uniform(-W + 2, W - 2)), float(rng.uniform(-H + 2, H - 2))
    z = float(height(x, y))
    edge = max(abs(x) - HALF[0], abs(y) - HALF[1])
    if z > -2.2 or rng.random() > (0.55 if edge > 0 else 0.05) or float(far((x, y), PIERS)) < 5:
        continue
    if min(float(far((x, y), [[np.array(at(a), F), np.array(at(b), F)]])) for line in PLAN["BOATS"] for a, b in zip(line, line[1:])) < 4:
        continue
    r = rng.uniform(0.9, 1.5) if edge <= 0 else rng.uniform(1.2, 2.8)
    if -y - HALF[1] > 0:  # towards the camera they stay low
        r *= 0.6
    boulder(tile(x, y), x, y, r, r * (1.2 if edge <= 0 else rng.uniform(1.2, 2.4)), -1.9)
    if edge > 0 and y > -HALF[1] and i % 2:
        k = tile(x, y)
        coral(k, (AQUA, PINK, LILAC)[i % 3], vec(x, y, -1.0), (0, 0, 1), 0.34 * r / 1.6, 1.7, 2)

# --- life on the slopes and on the sand
for i in range(2600):
    x, y = float(rng.uniform(-HALF[0] - 3, HALF[0] + 3)), float(rng.uniform(-HALF[1] - 2, HALF[1] + 2))
    z, w = float(height(x, y)), float(far((x, y), WAYS))
    if z < -2.45 or not free(x, y, 0.3) or float(far((x, y), PIERS)) < 1.4:
        continue
    k, pick = tile(x, y), rng.random()
    looks = (AQUA, PINK, LILAC)[i % 3]
    if z < -0.55:
        sand = float(far((x, y), SANDS)) < PLAN["WIDE_SAND"] + 0.4
        if sand:  # where one walks at low tide: only flat things, and the rest at its edges
            if pick < 0.16:
                star(k, x, y, z, rng.uniform(0.16, 0.30), (rgb("#e87848"), rgb("#d8587a"), rgb("#8a5cd0"))[i % 3])
            elif pick < 0.34:
                clam_shell(k, x, y, z, rng.uniform(0.18, 0.36), mix(SHELL, rgb("#d0b8d8"), np.float32(rng.uniform(0, 1))), rng.uniform(0, 6))
            elif pick < 0.5 and w > 1.6:
                k.lump((x, y, z), (rng.uniform(0.15, 0.3), rng.uniform(0.15, 0.3), 0.14), mix(SLATE, SLATE_L, np.float32(rng.uniform(0.3, 1))))
        elif pick < 0.40:
            tuft(k, x, y, z, rng.uniform(0.8, 1.5), looks)
        elif pick < 0.66:
            kelp(k, x, y, z, rng.uniform(0.6, 1.3), AQUA if i % 4 else LILAC)
        elif pick < 0.80:
            sponge(k, x, y, z, rng.uniform(0.8, 1.4), looks)
        elif pick < 0.86:
            coral(k, looks, vec(x, y, z - 0.1), (0, 0, 1), 0.13, 0.55, 2)
    elif w > 1.5 and pick < 0.34:
        if pick < 0.10:
            tuft(k, x, y, z - 0.05, rng.uniform(0.5, 0.9), looks)
        elif pick < 0.17:
            star(k, x, y, z, rng.uniform(0.14, 0.24), (rgb("#e87848"), rgb("#d8587a"), rgb("#8a5cd0"))[i % 3])
        elif pick < 0.24:
            clam_shell(k, x, y, z, rng.uniform(0.16, 0.34), mix(SHELL, rgb("#d0b8d8"), np.float32(rng.uniform(0, 1))), rng.uniform(0, 6))
        else:
            k.lump((x, y, z), (rng.uniform(0.12, 0.34), rng.uniform(0.12, 0.3), rng.uniform(0.08, 0.2)), mix(SLATE, SLATE_L, np.float32(rng.uniform(0.2, 1))))


# --- shell houses
def dome(k, r, high, n=12, rows=5, floor=-0.2):
    """The last turn of a shell: ribs of two colours."""
    ring = lambda t: (r * (1.0 + 0.10 * math.sin(t * math.pi)) * math.cos(t * 1.25) ** 0.72, high * math.sin(t * 1.45))
    v, f, c = [], [], []
    for i in range(rows + 1):
        q, z = ring(i / rows)
        v += [(math.cos(j / n * math.tau + 0.1 * i) * q, math.sin(j / n * math.tau + 0.1 * i) * q, z if i else floor) for j in range(n)]
    for i in range(rows):
        for j in range(n):
            f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
            c.append((BAND if (j + i // 2) % 3 == 0 else SHELL) * k.rng.uniform(0.93, 1.06))
    f.append(tuple(range(rows * n, rows * n + n)))
    c.append(SHELL)
    k.put(v, f, np.array(c), sure=True)


def house(x, y, turn, seed, k=None, size=1.0):
    k = k or tile(x, y)
    k.move((x, y, -0.05), turn, size)
    s = 1 if seed % 2 else -1
    dome(k, 1.95, 2.25)
    whorl(k, (s * 0.35, 0.55, 2.15), 1.45, s * 38, -24, 0, 3.2, 2.1, 1.75)
    whorl(k, (-s * 1.75, 0.9, 0.35), 0.72, -s * 60, 20, 40, 3.0)
    for i in range(9):  # a round door in a rim of stone
        a = math.pi * (i / 8)
        k.box((math.cos(a) * 0.66, -1.88, 0.62 + math.sin(a) * 0.80 - 0.16), (0.30, 0.34, 0.32), k.near(rgb("#a8a0b4"), 0.1), 0.05, 0, 90 - math.degrees(a))
    for q in (-1, 1):
        for z in (0.0, 0.3):
            k.box((q * 0.66, -1.88, z), (0.30, 0.36, 0.31), k.near(rgb("#a8a0b4"), 0.1), 0.05)
    k.put([(px, -1.93, pz) for px, pz in ((-0.52, 0), (0.52, 0), (0.52, 0.66), (0.40, 1.04), (0, 1.26), (-0.40, 1.04), (-0.52, 0.66))], [tuple(range(7))], rgb("#8a5c34"))
    for px in (-0.26, 0.0, 0.26):
        k.line([(px, -1.95, 0.02, 0.02), (px, -1.95, 1.1, 0.02)], WOOD, 4)
    k.lump((0.34, -1.99, 0.6), 0.06, GOLD)
    k.box((0, -2.30, 0), (1.25, 0.55, 0.14), rgb("#a8a0b4"), 0.05)
    k.box((0, -2.72, -0.04), (1.0, 0.4, 0.12), rgb("#928aa2"), 0.05)
    for a, z in ((-128, 1.15), (-52, 1.15), (-10, 1.0), (190, 1.0)):
        b = math.radians(a)
        porthole(k, (math.cos(b) * 2.0, math.sin(b) * 2.0, z), (math.cos(b), math.sin(b), 0.12), 0.27)
    porthole(k, (0, -1.66, 1.98), (0, -0.8, 0.6), 0.20)
    for q in (-1, 1):  # an awning of old sailcloth
        k.line([(q * 1.35, -2.95, 0, 0.06), (q * 1.28, -2.90, 2.0, 0.045)], WOOD_L, 5)
    sail = [(-1.3, -2.92, 1.95), (0, -3.05, 1.62), (1.3, -2.92, 1.95), (1.15, -1.55, 2.35), (0, -1.75, 2.2), (-1.15, -1.55, 2.35)]
    k.put(sail, [(0, 1, 4, 5), (1, 2, 3, 4)], np.array([SAIL, SAIL * 0.88]), sure=True)
    k.lamp((s * 1.28, -3.02, 1.75), 0.9, 0.14)
    k.move()


for i, (x, y, turn) in enumerate(PLAN["HOUSES"]):
    house(*at((x, y)), -turn, i)
    x, y = at((x, y))
    k = tile(x, y)
    if i % 2:
        k.barrel((x + 2.5, y + 1.0, 0), 0.8)
    else:
        k.crate((x - 2.6, y + 0.8, 0), 0.7, 30)

# --- piers
for n, (a, b) in enumerate(PIERS):
    d = b - a
    long = float(np.linalg.norm(d))
    d /= long
    k = tile(*((a + b) / 2))
    k.move((a[0], a[1], 0), math.degrees(math.atan2(d[1], d[0])))
    for i in range(int((long + 0.8) / 0.42)):
        k.box((-0.7 + i * 0.42, rng.uniform(-0.05, 0.05), -0.10), (0.38, 1.95, 0.10), k.near(OLD_L * 1.1, 0.16), 0.025, rng.uniform(-2, 2))
    for s in (-1, 1):
        k.line([(-0.8, s * 0.7, -0.16, 0.07), (long + 0.1, s * 0.7, -0.16, 0.07)], OLD, 4)
        for i in range(3):
            x = long * i / 2
            high = 0.95 if i == 2 else 0.5
            k.line([(x, s * 1.02, -2.8, 0.12), (x, s * 1.02, high, 0.10)], OLD * 1.15, 6)
            k.turned((x, s * 1.02, high - 0.3), [(0, 0.13), (0.14, 0.13)], 6, SAIL * 0.8)
    k.line([(long, 1.02, 0.9, 0.05), (long, 1.02, 1.9, 0.045), (long + 0.35, 1.02, 2.0, 0.04)], OLD * 1.2, 5)
    k.lamp((long + 0.4, 1.02, 1.85), 1.0, 0.12)
    k.move()

# --- the wreck: a ship broken over the rocks, its mast leans on a coral
wx, wy = at(PLAN["WRECK"][1][:2])
k = tile(wx, wy)
k.move((wx, wy, 0.1), 21)
ribs = []
for i in range(11):
    t = i / 10
    x = -4.6 + 9.2 * t
    wide = 1.65 * math.sin(min(1, t * 1.25 + 0.12) * math.pi * 0.55) * (1 - 0.15 * t)
    lift = 1.5 * (t - 0.5) ** 2 * 2 + 0.25
    ribs.append([vec(x, s * wide * q, lift + z) for s, q, z in ((-1, 1.0, 1.9), (-1, 0.96, 1.1), (-1, 0.62, 0.3), (-1, 0.0, -0.25), (1, 0.62, 0.3), (1, 0.96, 1.1), (1, 1.0, 1.9))])
for i in range(10):
    if i == 5:  # broken here
        continue
    for j in range(6):
        if (i * 5 + j * 3) % 11 == 0:
            continue
        q = [ribs[i][j], ribs[i + 1][j], ribs[i + 1][j + 1], ribs[i][j + 1]]
        k.put([p + vec(0, 0.05, 0) for p in q], [(0, 1, 2, 3)], k.near(mix(OLD, OLD_L, np.float32(0.35 + 0.1 * j)), 0.18))
for i in range(11):
    k.line([(*p, 0.09) for p in ribs[i]], OLD * 1.3, 4)
for i in (1, 2, 3, 7, 8):  # what is left of the deck
    k.box((-4.6 + 0.92 * i + 0.4, 0, ribs[i][1][2] + 0.25), (0.8, 2.3, 0.1), k.near(OLD_L, 0.15), 0.02)
k.line([(-1.4, 0, 0.6, 0.22), (-1.9, 0.4, 3.4, 0.17), (-2.5, 0.8, 6.0, 0.10)], OLD_L, 6)
k.line([(-3.6, -0.9, 4.0, 0.07), (-0.5, 1.9, 4.5, 0.06)], OLD_L * 0.9, 5)
k.put([(-3.5, -0.85, 3.95), (-2.0, 0.5, 4.2), (-0.6, 1.85, 4.45), (-0.9, 1.5, 2.7), (-1.9, 0.5, 3.2), (-3.0, -0.7, 2.3)], [(0, 1, 4, 5), (1, 2, 3, 4)], np.array([SAIL * 0.9, SAIL * 0.8]))
k.line([(4.4, 0, 2.9, 0.14), (6.4, 0, 4.0, 0.06)], OLD_L, 5)
k.move()
for i in range(6):
    a = i * 1.05 + 0.3
    px, py = wx + math.cos(a) * 3.6, wy + math.sin(a) * 2.4
    if i % 2:
        coral(k, (PINK, LILAC, AQUA)[i % 3], vec(px, py, -0.1), (0.1, 0, 1), 0.15, 0.7, 2)
    else:
        k.barrel((px, py, 0), 0.75)

# an anchor, a broken boat and nets where Perlok lives; roots and mud for Rootusk
hx, hy = HOMES["perlosz"]
k = tile(hx, hy)
p = vec(hx - 4.6, hy - 1.4, 0)
k.line([(*(p + vec(-0.3, 0, 0.05)), 0.13), (*(p + vec(0.5, 0.2, 2.5)), 0.11)], RUST, 6, 1, False, 1, RUST_L)
k.line([(*(p + vec(0.05, -0.55, 2.15)), 0.09), (*(p + vec(0.75, 0.9, 2.05)), 0.09)], RUST_L, 5)
k.line([(*(p + vec(-0.3 + 0.1 * abs(q), q * 1.05, 0.1 + 0.75 * q * q)), 0.13 - 0.05 * abs(q)) for q in np.linspace(-1, 1, 7)], RUST, 5, 1, False, 1, RUST_L)
for i in range(7):
    a = i / 7 * math.tau
    k.line([(*(p + vec(0.55, 0.2, 2.72) + vec(0, math.cos(a), math.sin(a)) * 0.24), 0.05), (*(p + vec(0.55, 0.2, 2.72) + vec(0, math.cos(a + 0.9), math.sin(a + 0.9)) * 0.24), 0.05)], RUST_L, 4)
for i in range(6):  # his collection of pearls
    k.lump((hx + 3.6 + 0.42 * (i % 3), hy + 2.6 + 0.38 * (i // 3), 0.14 + 0.1 * (i % 2)), 0.20, PEARL[i % 4] * 1.02, i % 3 == 0, 0.02)
clam_shell(k, hx + 4.0, hy + 2.2, 0.02, 1.1, rgb("#d8b8c8"), 1.6)
hx, hy = HOMES["rootusk"]
k = tile(hx, hy)
for i in range(8):
    a = i * 0.8
    q = vec(hx + math.cos(a) * 5.4, hy + math.sin(a) * 4.2, -0.1)
    if float(far(q, WAYS)) > 1.5 and free(q[0], q[1], 0.4):
        d = vec(math.cos(a + 1.2), math.sin(a + 1.2), 0)
        k.line([(*(q - d * 0.9), 0.08), (*(q - d * 0.3 + UP * 0.45), 0.14), (*(q + d * 0.5 + UP * 0.3), 0.12), (*(q + d * 1.1), 0.05)], rgb("#5a4438"), 5, 1, False, 1, rgb("#7fae7a"))
hx, hy = HOMES["tidara"]
k = tile(hx, hy)
for i, tone in enumerate((rgb("#e8a03a"), rgb("#38b0b8"), rgb("#e0607a"))):  # boards that dry on a stand
    x, y = hx + 5.0 + i * 0.55, hy + 5.4 - i * 0.2
    k.line([(x, y, 0.0, 0.05), (x, y + 0.1, 0.5, 0.30), (x, y + 0.24, 1.4, 0.34), (x, y + 0.36, 2.1, 0.03)], tone, 6, 1, False, 0.25, np.minimum(1, tone * 1.3))
k.line([(hx + 4.6, hy + 5.8, 1.1, 0.05), (hx + 6.6, hy + 5.1, 1.1, 0.05)], WOOD_L, 5)
hx, hy = HOMES["benthra"]
k = tile(hx, hy)
for i in range(9):  # a stage of pale stones: everybody listens
    a = math.pi * (0.06 + 0.11 * i)
    k.box((hx + math.cos(a) * 3.7, hy + math.sin(a) * 2.9, -0.1), (0.7, 0.9, 0.5 + 0.25 * (i % 2)), k.near(rgb("#9a94b4"), 0.1), 0.08, math.degrees(a))

# --- single things
for n in range(6):
    k = thing("coral_%d" % n, 130 + n)
    looks = (AQUA, PINK, LILAC)[n % 3]
    k.line([(0, 0, -0.3, 0.50), (0, 0, 0.15, 0.40), (0.05, 0, 0.6, 0.33)], looks[0], 7, 1, False, 1, mix(looks[0], looks[1], np.float32(0.5)))
    for i in range(5):
        a = i * 1.26 + n
        k.line([(0, 0, 0.15, 0.20), (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.0, 0.14), (math.cos(a) * 0.85, math.sin(a) * 0.85, -0.12, 0.05)], looks[0], 5)
    for i in range(3):
        a = i / 3 * math.tau + n * 0.7
        coral(k, looks, vec(0.03, 0, 0.5), (math.cos(a) * 0.62, math.sin(a) * 0.62, 1), 0.27, 1.05 + 0.1 * (n % 2), 3 if n < 3 else 2, 0.22, 0.62, 0.38)
k = thing("grass", 140)
rng = np.random.default_rng(9)
kelp(k, 0, 0, 0, 1.0, AQUA, 5)
k = thing("conch", 141)  # a great conch on a stone
k.turned((0, 0, -0.1), [(0, 0.95), (0.25, 0.85), (0.38, 0.55)], 7, SLATE_L * 0.9)
whorl(k, (0.0, 0.05, 1.12), 1.02, 0, 62, 24, 3.4, 2.0, 1.75, rgb("#f0d2b4"), rgb("#d88a68"), 7, 10, 0.28)
lip = [(-0.50, -0.62, 0.45), (-0.78, -0.95, 1.05), (-0.45, -1.10, 1.65), (0.12, -0.98, 1.95), (0.25, -0.72, 1.3), (0.02, -0.55, 0.70)]
k.put([*lip, (-0.22, -0.52, 1.15)], [((i + 1) % 6, i, 6) for i in range(6)], np.array([mix(rgb("#ffb0a4"), rgb("#d8708a"), np.float32(i / 6)) for i in range(6)]), sure=True)
k.put([(px * 0.55 - 0.1, py - 0.03, (pz - 1.15) * 0.5 + 1.15) for px, py, pz in lip], [tuple(range(5, -1, -1))], rgb("#7a2c50"), sure=True)
k = thing("conch_glow", 142)
k.put([(px * 0.42 - 0.12, py - 0.07, (pz - 1.15) * 0.36 + 1.15) for px, py, pz in lip], [tuple(range(5, -1, -1))], rgb("#ffd0a8"), True, sure=True)


def valve(k, r, high, pale, dark, inside):
    """Half of a great clam, hinged at its back (y = r * 0.9): seven folds."""
    n = 15
    v = [vec(0, r * 0.92, 0)]
    for row, (q, z) in enumerate(((0.55, 0.95), (0.9, 0.72), (1.0, 0.0))):
        for i in range(n):
            a = -math.pi / 2 + (i / (n - 1) - 0.5) * 3.9
            fold = 1 + (0.09 if i % 2 else -0.05) * q
            v.append(vec(math.cos(a) * r * q * fold * 1.12, math.sin(a) * r * q * fold * 0.95 + 0.12 * r, high * z + (0.16 * r * (1 if i % 2 else -1) if row == 2 else 0)))
    f = [(0, i + 1, i + 2) for i in range(n - 1)]
    c = [mix(dark, pale, np.float32(0.3 + 0.4 * (i % 2))) for i in range(n - 1)]
    for row in range(2):
        for i in range(n - 1):
            a, b = 1 + row * n + i, 1 + (row + 1) * n + i
            f.append((a, a + 1, b + 1, b))
            c.append(mix(dark, pale, np.float32(0.45 + 0.25 * row + 0.3 * (i % 2))))
    k.put(v, f, np.array(c))
    k.put([v[0] * vec(1, 0.85, 1)] + [p * vec(0.9, 0.9, 0.2) + UP * 0.02 for p in v[1 + 2 * n:]], [(0, i + 1, i + 2) for i in range(n - 1)], inside)


k = thing("clam_top", 143)  # its origin is the hinge
valve(k, 1.25, 0.62, rgb("#c8b0d8"), rgb("#5a3c80"), rgb("#e8b8d0"))
for p in k.pieces:
    p.v[:, 1] -= 1.25 * 0.92
k = thing("clam", 144)
valve(k, 1.25, 0.62, rgb("#b09cc8"), rgb("#4a3470"), rgb("#f0c8d8"))
for p in k.pieces:
    p.v[:, 2] = 0.52 - p.v[:, 2]
for i in range(6):
    a = i * 1.05
    k.lump((math.cos(a) * 1.35, math.sin(a) * 1.2, -0.05), (0.34, 0.3, 0.24), mix(SLATE, SLATE_L, np.float32(0.15 * i)))
k = thing("pearl", 145)
k.turned((0, 0, 0), [(0, 0.14), (0.10, 0.30), (0.28, 0.40), (0.46, 0.38), (0.62, 0.26), (0.70, 0.08)], 10, rgb("#fff0fa"), True)
k = thing("pearl_dull", 146)
k.turned((0, 0, 0), [(0, 0.14), (0.10, 0.30), (0.28, 0.40), (0.46, 0.38), (0.62, 0.26), (0.70, 0.08)], 10, rgb("#8a86a8"))
k = thing("boat", 147)  # sails along +x; its deck is at the height of the water
rows = []
for i in range(8):
    t = i / 7
    x = -1.75 + 3.6 * t
    wide = 0.82 * (1 - max(0, t - 0.45) ** 2 * 2.9) * (0.86 if i == 0 else 1)
    lift = 0.10 * (1 - t) + 0.55 * max(0, t - 0.55) ** 1.4 * 2
    rows.append([(x, -wide, 0.52 + lift), (x - 0.05, -wide * 0.86, 0.12), (x - 0.1, -wide * 0.45, -0.22), (x - 0.1, wide * 0.45, -0.22), (x - 0.05, wide * 0.86, 0.12), (x, wide, 0.52 + lift)])
for i in range(7):
    for j in range(5):
        q = [rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]]
        k.put(q, [(0, 1, 2, 3)], k.near(mix(rgb("#5a4030"), rgb("#9a7248"), np.float32([0.9, 0.5, 0.3, 0.5, 0.9][j])), 0.1))
k.put(rows[0], [tuple(range(6))], rgb("#7a5a3c"))
for s in (0, 5):
    k.line([(*row[s], 0.075) for row in rows], rgb("#c8a070"), 5)
k.line([(*rows[0][0], 0.07), (*rows[0][5], 0.07)], rgb("#c8a070"), 5)
k.line([(*(vec(*rows[7][0]) * vec(1, 0, 1)), 0.11), (2.15, 0, 1.45, 0.08), (1.95, 0, 1.85, 0.03)], rgb("#c8a070"), 6)
k.put([(-1.6, -0.6, 0.06), (1.35, -0.42, 0.06), (1.35, 0.42, 0.06), (-1.6, 0.6, 0.06)], [(0, 1, 2, 3)], rgb("#8a6844"))
for x in (-1.0, 0.75):
    k.box((x, 0, 0.30), (0.30, 1.35, 0.07), rgb("#b08a58"), 0.02)
k.line([(-1.55, 0, 0.3, 0.05), (-1.65, 0, 1.75, 0.04), (-1.4, 0, 1.95, 0.035)], OLD_L, 5)
k.lamp((-1.35, 0, 1.82), 0.95, 0.10)
for i in range(3):
    star(k, 1.0 - 0.9 * i, -0.84 + 0.04 * i, 0.30, 0.12, rgb("#e8a06a"))
k = thing("buoy", 148)  # a small lantern that floats
k.turned((0, 0, -0.18), [(0, 0.20), (0.16, 0.34), (0.26, 0.32), (0.32, 0.18)], 8, rgb("#b8483c"))
k.turned((0, 0, -0.01), [(0, 0.345), (0.08, 0.34)], 8, SHELL)
k.line([(0, 0, 0.1, 0.05), (0, 0, 0.42, 0.04)], WOOD_L, 5)
k.turned((0, 0, 0.40), [(0, 0.10), (0.05, 0.15), (0.28, 0.13), (0.30, 0.04)], 6, WARM, True)
k.turned((0, 0, 0.68), [(0, 0.19), (0.10, 0.10), (0.18, 0.02)], 6, GOLD)
k = thing("jelly", 149)  # glows under the surface
k.turned((0, 0, 0), [(0, 0.34), (0.05, 0.42), (0.20, 0.36), (0.32, 0.20), (0.36, 0.05)], 8, rgb("#4f9fb4"), True)
for i in range(6):
    a = i / 6 * math.tau
    k.line([(math.cos(a) * 0.26, math.sin(a) * 0.26, 0.02, 0.035), (math.cos(a) * 0.34, math.sin(a) * 0.30, -0.3, 0.03), (math.cos(a + 0.5) * 0.24, math.sin(a + 0.5) * 0.24, -0.62, 0.008)], rgb("#7a6ab8"), 4, 1, True)
k = thing("leg", 92)
colossus_leg(k)

# --- the lighthouse of mother-of-pearl
k = thing("tower", 150)
n, rows, top = 12, 13, 13.0
wide = lambda t: 2.25 - 0.95 * t ** 0.8
v, f, c = [], [], []
for i in range(rows + 1):
    t = i / rows
    v += [(math.cos((j + 0.5 * (i % 2)) / n * math.tau) * wide(t), math.sin((j + 0.5 * (i % 2)) / n * math.tau) * wide(t), t * top - 0.2) for j in range(n)]
for i in range(rows):
    for j in range(n):
        a, b, a2, b2 = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
        for m, tri in enumerate(((a, b, b2), (a, b2, a2)) if i % 2 else ((a, b, a2), (b, b2, a2))):
            f.append(tri)
            c.append(mix(PEARL[(i * 3 + j * 5 + m) % 4], rgb("#8ca0c4"), np.float32(0.30 * (1 - i / rows) + 0.10)) * k.rng.uniform(0.94, 1.05))
k.put(v, f, np.array(c))
for s in range(2):  # two bands that wind up
    for i in range(44):
        t0, t1 = i / 44, (i + 1) / 44
        pts = [(math.cos(a) * (wide(t) + 0.10), math.sin(a) * (wide(t) + 0.10), t * top * 0.97 + dz) for t, a in ((t0, t0 * 11 + s * math.pi), (t1, t1 * 11 + s * math.pi)) for dz in (0.0, 0.42)]
        k.put([pts[0], pts[2], pts[3], pts[1]], [(0, 1, 2, 3)], mix(rgb("#3a8a98"), rgb("#8ad8d0"), np.float32(t0)) * k.rng.uniform(0.93, 1.07))
for i in range(9):
    a = i / 9 * math.tau + 0.3
    if abs(math.sin(a) + 1) > 0.25:
        k.lump((math.cos(a) * 2.35, math.sin(a) * 2.35, 0.0), (0.75, 0.7, 0.55 + 0.3 * (i % 3)), mix(SLATE, SLATE_L, np.float32(0.2 + 0.08 * i)))
for z, a, r in ((3.6, -100, 0.30), (6.4, -62, 0.27), (8.8, -112, 0.25), (10.8, -74, 0.22)):
    b, t = math.radians(a), z / top
    porthole(k, (math.cos(b) * (wide(t) + 0.08), math.sin(b) * (wide(t) + 0.08), z), (math.cos(b), math.sin(b), 0.1), r)
for i in range(9):
    a = math.pi * (i / 8)
    k.box((math.cos(a) * 0.72, -2.28, 0.75 + math.sin(a) * 0.85 - 0.16), (0.32, 0.36, 0.34), k.near(rgb("#a8a0b4"), 0.1), 0.05, 0, 90 - math.degrees(a))
k.put([(px, -2.34, pz) for px, pz in ((-0.58, -0.1), (0.58, -0.1), (0.58, 0.8), (0.42, 1.25), (0, 1.5), (-0.42, 1.25), (-0.58, 0.8))], [tuple(range(7))], rgb("#3a7a88"))
k.lump((0.38, -2.40, 0.7), 0.07, GOLD)
k.box((0, -2.75, -0.1), (1.5, 0.7, 0.2), rgb("#a8a0b4"), 0.05)
k.turned((0, 0, top - 0.5), [(0, 1.35), (0.35, 1.95), (0.55, 2.0, GOLD * 0.9), (0.62, 1.85)], 12, rgb("#a8a8c8"))  # the gallery
for i in range(12):
    a = i / 12 * math.tau
    b = (i + 1) / 12 * math.tau
    k.line([(math.cos(a) * 1.85, math.sin(a) * 1.85, top + 0.05, 0.05), (math.cos(a) * 1.85, math.sin(a) * 1.85, top + 0.75, 0.04)], GOLD, 4)
    k.line([(math.cos(a) * 1.85, math.sin(a) * 1.85, top + 0.75, 0.05), (math.cos(b) * 1.85, math.sin(b) * 1.85, top + 0.75, 0.05)], GOLD, 4)
    if i % 2:
        k.line([(math.cos(a) * 1.08, math.sin(a) * 1.08, top, 0.07), (math.cos(a) * 1.08, math.sin(a) * 1.08, top + 2.0, 0.07)], GOLD * 0.9, 4)
k.turned((0, 0, top + 1.95), [(0, 1.45), (0.18, 1.40), (0.7, 1.05), (1.25, 0.55), (1.5, 0.30)], 10, rgb("#3a8a98"))
whorl(k, (0, 0, top + 3.55), 0.50, 0, 0, 0, 3.0, 2.0, 1.9)
k = thing("tower_light", 151)
k.turned((0, 0, top + 0.1), [(0, 0.6), (0.3, 0.95), (1.5, 0.95), (1.8, 0.6)], 10, rgb("#ffe9b0"), True)

# --- far away: islands nobody walks on; only seen on arrival
k = thing("horizon", 152)
rng = np.random.default_rng(21)
for i, (x, y, r, high) in enumerate(((-62, 78, 12, 15), (-34, 104, 9, 10), (40, 92, 13, 17), (74, 70, 11, 12), (8, 135, 14, 12), (-92, 110, 16, 20), (100, 120, 18, 22))):
    boulder(k, x, y, r, high, -2)
    for j in range(3):
        looks = (AQUA, PINK, LILAC)[(i + j) % 3]
        a = j * 2.1 + i
        big = tuple(mix(tone, rgb("#2a2458"), np.float32(0.25)) for tone in looks)
        base = vec(x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, high * 0.55)
        coral(k, big, base, (0.1 * math.cos(a), 0, 1), r * 0.10, r * 0.42, 3)
    if i in (0, 2):
        for s in range(2):
            for q in range(4):
                disc(k, (x + (q - 1.5) * 2.6, y - r * 0.95, 1.5 + 2.4 * s + (q % 2)), (0, -1, 0), 0.55, LIGHT, True)

save(things, OUT, {}, {}, 1.2, 12)

# --- the district of the Nerai on the colossus: a shell house and a fountain; the middle stays free
things.clear()
k = thing("district", 160)
house(-1.15, 1.55, 24, 1, k, 0.62)
for i in range(9):
    a = math.radians(72 + i * 24)
    boulder(k, math.cos(a) * 2.95, math.sin(a) * 2.95, 0.34, 0.4 + 0.25 * (i % 2), -0.05)
    if i % 2:
        coral(k, (AQUA, PINK, LILAC)[i % 3], vec(math.cos(a) * 2.75, math.sin(a) * 2.75, 0), (0, 0, 1), 0.10, 0.48, 2)
    else:
        tuft(k, math.cos(a) * 2.55, math.sin(a) * 2.55, 0, 0.8, (AQUA, PINK, LILAC)[i % 3])
fx, fy = 0.55, -1.55  # the fountain: a great shell on a foot of stone
k.turned((fx, fy, -0.05), [(0, 1.02), (0.22, 1.05), (0.34, 0.98), (0.30, 0.84)], 12, rgb("#a8a0c0"))
k.turned((fx, fy, 0.16), [(0, 0.84), (0.02, 0.84)], 12, rgb("#5ad8e0"), True)
k.turned((fx, fy, 0.1), [(0, 0.24), (0.5, 0.16), (0.72, 0.24)], 8, rgb("#c8c0d8"))
for i in range(10):
    a, b = i / 10 * math.tau, (i + 1) / 10 * math.tau
    w = lambda q, r, z: vec(fx + math.cos(q) * r, fy + math.sin(q) * r, z)
    k.put([w(a, 0.16, 0.80), w((a + b) / 2, 0.60, 0.90), w(b, 0.16, 0.80)], [(0, 1, 2)], PEARL[i % 4])
    k.put([w(a, 0.16, 0.80), w((a + b) / 2, 0.60, 0.90), w(a - 0.01, 0.52, 1.00)], [(0, 1, 2)], PEARL[(i + 1) % 4] * 0.9)
k.turned((fx, fy, 0.86), [(0, 0.40), (0.02, 0.40)], 10, rgb("#8af0ec"), True)
k.turned((fx, fy, 0.86), [(0, 0.09), (0.12, 0.17), (0.28, 0.17), (0.38, 0.06)], 8, rgb("#fff0fa"), True)
for x, y in ((-2.3, -1.2), (2.25, 1.5)):  # banners of the kingdom
    k.line([(x, y, 0, 0.06), (x, y, 2.7, 0.045)], WOOD_L, 5)
    k.turned((x, y, 2.66), [(0, 0.05), (0.09, 0.11), (0.24, 0.02)], 6, GOLD)
    k.put([(x, y - 0.05, 2.5), (x + 0.62, y - 0.08, 2.42), (x + 0.60, y - 0.10, 1.25), (x + 0.33, y - 0.09, 1.5), (x + 0.04, y - 0.05, 1.15)], [(0, 1, 2, 3, 4)], rgb("#2a7a92"))
    disc(k, (x + 0.32, y - 0.12, 1.98), (0, -1, 0), 0.20, rgb("#ffe4f4"), True, 9)
k.barrel((2.3, 0.3, 0), 0.65)
save(things, OUT.replace("nereth.glb", "nereth_district.glb"), {}, {}, 1.2, 24)
