"""Cyndra, the kingdom of fire: assets/models/cyndra.glb. Ground, banks of the lava, basalt columns, the forge, huts, bridges in
tiles (each has its own lights and can be hidden when it is not seen), and single things that the game puts where it wants.
Usage: blender -b --factory-startup -P tools/blender/make_cyndra.py
Where everything stands is written in src/land/cyndra_sim.gd; src/land/cyndra_view.gd puts it on the screen, with the lava."""
import math
import os
import re
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planes_kit import Rock, rope
from sculpt import F, mix, rgb, smooth, unit, vec
from town_kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "models", "cyndra.glb")
text = open(os.path.join(HERE, "..", "..", "src", "land", "cyndra_sim.gd"), encoding="utf-8").read()
text = text[text.index("# --- PLAN"):text.index("# --- END OF PLAN")]
PLAN = {}
for name, value in re.findall(r"^const (\w+)[^=\n]*= (.*?)(?=^const|^##|\Z)", text, re.M | re.S):
    PLAN[name] = eval(re.sub(r"Vector[23]", "", value.strip()).replace("&", ""))
at = lambda p: (p[0], -p[1])  # from the plan to Blender
HALF = PLAN["CYNDRA"]
WIDE = PLAN["WIDE_LAVA"]
RIVERS = [[np.array(at(p), F) for p in line] for line in PLAN["RIVERS"]]
WAYS = [[np.array(at(p), F) for p in line] for line in PLAN["WAYS"]]
FORDS, BRIDGES = [at(p) for p in PLAN["FORDS"]], [at(p) for p in PLAN["BRIDGES"]]
HOMES = {k: at(v) for k, v in PLAN["CYNDRA_HOMES"].items()}
BASALT, BASALT_L = rgb("#38323c"), rgb("#7d7480")
ASH, ASH_L, SOOT = rgb("#948674"), rgb("#b8a894"), rgb("#544a46")
EMBER, LAVA, LAVA_L = rgb("#ff7a24"), rgb("#ff5a14"), rgb("#ffc04a")
IRON, IRON_L = rgb("#4a4c5a"), rgb("#9a9cae")
WINE = rgb("#7a2c34")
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


NX, NY, EDGE = 7, 5, 15.0
W, H = HALF[0] + EDGE, HALF[1] + EDGE
tiles = [thing("tile_%d" % i, 50 + i) for i in range(NX * NY)]


def tile(x, y):
    i = int(np.clip((x + W) / (2 * W) * NX, 0, NX - 1)), int(np.clip((y + H) / (2 * H) * NY, 0, NY - 1))
    return tiles[i[1] * NX + i[0]]


def height(x, y):
    """Flat where one walks, a bed for the lava, higher at the sides and behind, a cliff towards the camera."""
    out = np.hypot(np.maximum(0, np.abs(x) - HALF[0]), np.maximum(0, y - HALF[1]))
    low = np.maximum(0, -y - HALF[1] - 1.0)
    bed = smooth(WIDE + 0.5, WIDE - 0.9, far(np.stack([x, y], -1), RIVERS))
    return (0.35 * out + 0.10 * np.sin(x * 1.3 + y) * np.cos(y * 0.9 - x * 0.5) - 0.08) * (1 - bed) - low * 1.5 - bed * 1.25


# --- the ground
step = 1.3
xs, ys = np.arange(-W, W + step, step), np.arange(-H, H + step, step)
gx, gy = np.meshgrid(xs, ys, indexing="ij")
gx, gy = gx + rng.uniform(-0.3, 0.3, gx.shape), gy + rng.uniform(-0.3, 0.3, gy.shape)
gz = height(gx, gy)
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        v = np.array([(gx[k], gy[k], gz[k]) for k in q], F)
        tris = ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))
        mid = np.array([v[list(t)].mean(0) for t in tris])
        lava, way = far(mid, RIVERS), far(mid, WAYS)
        c = []
        for m, d, w in zip(mid, lava, way):
            x, y = m[0], m[1]
            west, east, north = smooth(-26, -38, np.float32(x)), smooth(28, 38, np.float32(x)), smooth(18, 26, np.float32(y))
            base = mix(SOOT, rgb("#665a52"), np.float32(0.5 + 0.5 * math.sin(x * 0.5 + 2 * math.sin(y * 0.37)) * rng.uniform(0.6, 1)))
            base = mix(base, rgb("#66484a"), west * 0.55)
            base = mix(base, rgb("#6c5b46"), east * 0.5)
            base = mix(base, rgb("#3a343f"), north * 0.7)
            base = mix(base, mix(ASH, ASH_L, np.float32(rng.uniform(0, 0.55))), smooth(3.4, 1.3, np.float32(w + rng.uniform(-0.25, 0.25))))
            if math.hypot(x - PLAN["FORGE"][0], y + PLAN["FORGE"][1]) < 6.0:
                base = mix(ASH, ASH_L, np.float32(rng.uniform(0.15, 0.7)))
            base = mix(base, rgb("#b0502a"), smooth(WIDE + 3.4, WIDE + 0.2, np.float32(d)) * 0.62)  # the glow of the lava lies on its banks
            c.append(mix(base, rgb("#5a1c12"), smooth(WIDE - 0.2, WIDE - 0.8, np.float32(d))))
        tile(*mid.mean(0)[:2]).put(v, tris, np.array(c))


def hexa(k, x, y, r, low, high, tone=1.0, lit=0.0, worn=True, turn=None, top=None):
    """One column of basalt; `lit` = how much of the light of the lava lies on it."""
    a = (rng.uniform(0, 1.05) if turn is None else turn) + np.arange(6) * math.tau / 6
    ring = np.stack([np.cos(a), np.sin(a)], 1)
    tip = mix(BASALT, BASALT_L, np.float32(rng.uniform(0.35, 1.0))) * tone if top is None else top
    warm = lambda c: mix(c, rgb("#d0602c"), np.float32(lit))
    lean = rng.uniform(-0.04, 0.04, 2) if worn else (0, 0)
    z = lambda p: high + p @ np.array(lean)
    v = [(x + p[0] * r, y + p[1] * r, low) for p in ring] + [(x + p[0] * r, y + p[1] * r, z(p * r) - 0.07 * worn) for p in ring]
    f = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
    c = [warm(BASALT * tone * (0.82 + 0.36 * max(0, math.cos(a[i] + 0.52 + 1.9)))) for i in range(6)]
    if worn:
        v += [(x + p[0] * r * 0.86, y + p[1] * r * 0.86, z(p * r)) for p in ring]
        f += [(6 + i, 6 + (i + 1) % 6, 12 + (i + 1) % 6, 12 + i) for i in range(6)] + [tuple(range(12, 18))]
        c += [warm(np.minimum(1, tip * 1.25))] * 6 + [mix(tip, rgb("#d0602c"), np.float32(lit * 0.5))]
    else:
        f.append(tuple(range(6, 12)))
        c.append(mix(tip, rgb("#d0602c"), np.float32(lit * 0.6)))
    k.put(v, f, np.array(c))


def along(q):
    """Which way the lava goes there."""
    i = min(((float(far(q, [[a, b]])), k, a, b) for line in RIVERS for k, (a, b) in enumerate(zip(line[:-1], line[1:]))), key=lambda one: one[:2])
    return (i[3] - i[2]) / np.linalg.norm(i[3] - i[2])


DECKS = [(np.array(q, F), along(q)) for q in BRIDGES]


def crossing(p, more=0.0):
    if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 3.7 + more for q in FORDS):
        return True
    return any(abs((p - q) @ d) < 2.9 and abs((p - q) @ np.array([-d[1], d[0]])) < 5.6 for q, d in DECKS)


# --- banks: two rows of low columns on each side
for n, line in enumerate(RIVERS):
    for a, b in zip(line[:-1], line[1:]):
        d = b - a
        long = float(np.linalg.norm(d))
        d, s = d / long, np.array([-d[1], d[0]]) / long
        for side in (1, -1):
            for row, (out, big, low, high) in enumerate(((0.12, 0.56, -0.30, 0.16), (0.98, 0.52, 0.02, 0.50))):
                for i in range(int(long / (0.98 if row == 0 else 1.25))):
                    if row and rng.random() < 0.42:
                        continue
                    p = a + d * ((i + rng.uniform(0.3, 0.7)) * (0.98 if row == 0 else 1.25)) + s * side * (WIDE + out + rng.uniform(-0.12, 0.12))
                    if far(p, RIVERS) < WIDE - 0.15 or abs(p[0]) > W or abs(p[1]) > H or crossing(p, -0.4 if row == 0 else 0):
                        continue
                    hexa(tile(*p), p[0], p[1], big * rng.uniform(0.85, 1.2), -1.3, rng.uniform(low, high) + max(0.0, float(height(p[0], p[1])) * 0.9), 1.0, 0.55 if row == 0 else 0.22, row == 1)


# --- groups of columns
def cluster(k, x, y, r, tall=1.0):
    n = max(7, int(6.5 * r * r))
    for i in range(n):
        t = math.sqrt((i + 0.5) / n)
        a = i * 2.39996 + x
        px, py = x + math.cos(a) * t * (r - 0.25), y + math.sin(a) * t * (r - 0.25)
        high = (0.5 + (2.9 * (1 - t) + 0.7) * rng.uniform(0.65, 1.15) * min(1.25, r / 1.6)) * tall
        hexa(k, px, py, 0.56 * rng.uniform(0.9, 1.25), -0.2, high, rng.uniform(0.85, 1.12), 0.25 * float(smooth(WIDE + 4, WIDE + 1, far((px, py), RIVERS))), True, (x * 7 + y) % 1)
    for i in range(3):  # what fell off
        a = rng.uniform(0, math.tau)
        k.lump((x + math.cos(a) * (r + 0.3), y + math.sin(a) * (r + 0.3), 0.05), rng.uniform(0.16, 0.34), k.near(BASALT_L * 0.8))


for x, y, r in PLAN["COLUMNS"]:
    x, y = at((x, y))
    cluster(tile(x, y), x, y, r)

# --- the walls of the kingdom: columns that grow to the sides and behind
for i, gx_ in enumerate(np.arange(-W + 1, W, 1.95)):
    for gy_ in np.arange(-H + 1, H, 2.25):
        x, y = float(gx_ + rng.uniform(-0.25, 0.25)), float(gy_ + 1.12 * (i % 2) + rng.uniform(-0.25, 0.25))
        out = math.hypot(max(0, abs(x) - HALF[0]), max(0, y - HALF[1]))
        south = -y - HALF[1]
        d = float(far((x, y), RIVERS))
        if d < WIDE + 0.9 or (out < 1.2 and south < 1.2):
            continue
        if south > 0:
            high = -1.2 * south + rng.uniform(-0.6, 0.5)
            if south > 9:
                continue
        else:
            high = 0.35 + 0.62 * out * rng.uniform(0.55, 1.35) + 1.4 * max(0.0, math.sin(x * 0.21 + y * 0.17)) * min(1, out / 4)
        hexa(tile(x, y), x, y, 1.22 * rng.uniform(0.9, 1.12), high - 3.2 - out * 0.3, high, rng.uniform(0.78, 1.08), 0.30 * float(smooth(WIDE + 5, WIDE + 1, np.float32(d))), True)

# --- bridges
for (x, y), d in DECKS:
    k = tile(x, y)
    k.move((x, y, 0), math.degrees(math.atan2(d[1], d[0])) + 90)  # local x = across the river, y = along it
    bow = lambda t: 0.16 * (1 - (t / 4.4) ** 2)
    for a in range(-4, 5):
        for b in range(4):
            t = a * 1.0
            k.box((t, (b - 1.5) * 0.98 + 0.12 * (a % 2), bow(t) - 0.36), (0.96, 0.94, 0.36), k.near(ASH * 0.95, 0.1), 0.06)
    for s in (1, -1):
        for a in range(-4, 5):
            k.box((a * 1.02, s * 2.10, bow(a) - 0.3), (0.96, 0.42, 0.95 if a % 4 == 0 else 0.62), k.near(BASALT_L * 0.85, 0.1), 0.06)
        k.turned((0, s * 1.5, -1.6), [(0, 1.0), (1.3, 0.75)], 6, BASALT)
        for a in (-4, 4):
            k.turned((a * 1.02, s * 2.10, 0.62), [(0, 0.20), (0.10, 0.28), (0.30, 0.30)], 6, IRON * 1.1)
            k.turned((a * 1.02, s * 2.10, 0.90), [(0, 0.22), (0.10, 0.19), (0.34, 0.02)], 6, EMBER, True)
    k.move()

# --- the forge
fx, fy = at(PLAN["FORGE"])
k = tile(fx, fy)
R_ = PLAN["FORGE_WALL"]
for i in range(29):
    a = math.pi * i / 28
    for r, high in ((R_ + 0.45, 2.5), (R_ - 0.40, 1.5)):
        hexa(k, fx + math.cos(a) * r, fy + math.sin(a) * r, 0.58, -0.2, high + 0.5 * math.sin(i * 1.9) + (0.7 if i in (0, 28) else 0), 1.05, 0.10)
for i in (4, 10, 18, 24):  # lanterns on the wall
    a = math.pi * i / 28
    x, y = fx + math.cos(a) * (R_ - 0.9), fy + math.sin(a) * (R_ - 0.9)
    k.line([(x, y, 2.4, 0.05), (x - math.cos(a) * 0.5, y - math.sin(a) * 0.5, 2.5, 0.04)], IRON, 4)
    k.lamp((x - math.cos(a) * 0.5, y - math.sin(a) * 0.5, 2.35), 1.1, 0.1)
# the furnace: a bell of hewn stone, its mouth looks at the camera
ox, oy = fx, fy + 1.2
for i, (r, z, high) in enumerate(((2.25, 0, 0.75), (2.05, 0.75, 0.7), (1.72, 1.45, 0.65), (1.30, 2.1, 0.6))):
    n = 13 - 2 * i
    for j in range(n):
        a = -math.pi / 2 + (j + 0.5 * (i % 2)) / n * math.tau
        if abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < (0.62 if i < 2 else 0.0):
            continue
        k.box((ox + math.cos(a) * r, oy + math.sin(a) * r, z), (0.72, math.tau * r / n * 0.96, high), k.near(BASALT_L * 0.9, 0.14), 0.08, math.degrees(a), 0, 0)
k.turned((ox, oy, 0), [(0, 1.95), (1.2, 1.75), (2.2, 1.25), (2.7, 0.9)], 10, rgb("#241a20"))
k.turned((ox, oy, 2.55), [(0, 1.20), (0.25, 1.05), (0.3, 0.78), (2.3, 0.62), (2.35, 0.80), (2.7, 0.78)], 8, BASALT_L * 0.8)
k.turned((ox, oy, 5.2), [(0, 0.60), (0.06, 0.55)], 8, EMBER, True)
k.turned((ox, oy, 3.5), [(0, 0.76), (0.22, 0.76)], 8, GOLD * 0.75)
k.turned((ox, oy, 4.5), [(0, 0.72), (0.20, 0.72)], 8, GOLD * 0.75)
k.put([(ox + x, oy - 1.80 + 0.06 * abs(x), z) for x, z in ((-0.95, 0.12), (0.95, 0.12), (1.02, 0.9), (0.62, 1.38), (0, 1.55), (-0.62, 1.38), (-1.02, 0.9))], [(0, 1, 2, 3, 4, 5, 6)], rgb("#ff8a28"), True)
k.put([(ox + x, oy - 1.84 + 0.06 * abs(x), z) for x, z in ((-0.6, 0.14), (0.6, 0.14), (0.62, 0.7), (0, 1.15), (-0.62, 0.7))], [(0, 1, 2, 3, 4)], LAVA_L, True)
for i in range(9):  # an arch of dressed stone
    a = math.pi * i / 8
    k.box((ox + math.cos(a) * 1.16, oy - 2.02, 0.42 + math.sin(a) * 1.18), (0.42, 0.36, 0.42), k.near(ASH, 0.1), 0.06, 0, -math.degrees(a) + 90)
k.box((ox, oy - 2.3, 0), (2.3, 0.7, 0.22), BASALT_L, 0.06)
# a brass wheel at its side
for s in (1,):
    c = vec(ox + 2.5, oy + 0.3, 1.5)
    for i in range(12):
        a = i / 12 * math.tau
        k.box(c + vec(0.0, math.cos(a) * 0.95, math.sin(a) * 0.95 - 0.16), (0.24, 0.42, 0.32), GOLD * (0.8 + 0.1 * (i % 2)), 0.03, 0, 0, math.degrees(a) + 90)
    for i in range(3):
        a = i / 3 * math.pi
        k.line([(*(c - vec(0, math.cos(a), math.sin(a)) * 0.9), 0.07), (*(c + vec(0, math.cos(a), math.sin(a)) * 0.9), 0.07)], GOLD * 0.7, 4)
    k.turned(c - UP * 0.18 + vec(0.0, 0, 0), [(0, 0.2), (0.36, 0.2)], 8, IRON_L)
# the anvil
ax, ay = fx + 1.6, fy - 3.2
k.turned((ax, ay, 0), [(0, 0.44), (0.52, 0.38)], 8, WOOD_L)
k.turned((ax, ay, 0.08), [(0, 0.46), (0.10, 0.46)], 8, IRON)
k.box((ax, ay, 0.52), (0.42, 0.34, 0.12), IRON, 0.03)
k.box((ax, ay, 0.62), (0.28, 0.24, 0.20), IRON, 0.02)
k.box((ax, ay, 0.80), (0.86, 0.36, 0.22), IRON_L * 0.9, 0.04)
k.line([(ax - 0.40, ay, 0.92, 0.16), (ax - 0.72, ay, 0.96, 0.09), (ax - 0.98, ay, 1.0, 0.015)], IRON_L * 0.9, 6)
k.box((ax + 0.12, ay, 1.02), (0.52, 0.10, 0.06), rgb("#ff9a3a"), 0, 20, 0, 0, True)
# workbenches, tools, barrels, wood
for s in (1, -1):
    bx, by = fx + s * 4.6, fy - 0.2
    for y in (-0.75, 0.75):
        for x in (-0.3, 0.3):
            k.box((bx + x, by + y, 0), (0.14, 0.14, 0.78), WOOD, 0.02)
    k.box((bx, by, 0.76), (0.95, 2.0, 0.12), WOOD_L, 0.03)
    for i in range(4):
        y = by - 0.7 + i * 0.45
        k.line([(bx - 0.2, y, 0.93, 0.03), (bx + 0.22, y + 0.06, 0.93, 0.03)], WOOD_L * 1.2, 4)
        k.box((bx + 0.24 * (1 if i % 2 else -1), y + 0.03, 0.89), (0.16, 0.24, 0.12), IRON_L if i % 2 else GOLD * 0.9, 0.02, 10 * i)
k.barrel((fx - 3.4, fy + 3.4, 0), 1.05)
k.barrel((fx - 2.6, fy + 4.1, 0), 0.9)
k.crate((fx + 3.5, fy + 3.5, 0), 0.8, 20)
for i in range(6):
    k.line([(fx + 3.9 + 0.3 * (i % 3) + 0.15 * (i // 3), fy + 1.5, 0.16 + 0.27 * (i // 3), 0.15), (fx + 3.9 + 0.3 * (i % 3) + 0.15 * (i // 3), fy + 2.8, 0.16 + 0.27 * (i // 3), 0.15)], WOOD_L, 6, 1, False, 1, rgb("#b88a5c"))
for i in range(5):  # swords and shields that lean on the wall
    a = math.pi * (0.60 + 0.055 * i)
    x, y = fx + math.cos(a) * (R_ - 1.0), fy + math.sin(a) * (R_ - 1.0)
    k.line([(x * 0.985, y - 0.12, 0.05, 0.02), (x, y, 1.0, 0.07), (x, y + 0.05, 1.25, 0.04)], IRON_L * 1.1, 4, 1, False, 0.3)
    k.line([(x - 0.18, y + 0.02, 1.22, 0.035), (x + 0.18, y + 0.02, 1.22, 0.035)], GOLD, 4)
    k.line([(x, y + 0.02, 1.2, 0.035), (x, y + 0.06, 1.5, 0.035)], WINE, 4)


# --- huts of the Embari: low round towers of basalt with a roof of slates and a chimney
def hut(x, y, turn, seed):
    k = tile(x, y)
    k.move((x, y, 0), turn)
    for i in range(14):
        a = (i + 0.5) / 14 * math.tau
        if abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < 0.28:
            continue
        hexa_at = lambda r, high: hexa(k, math.cos(a) * r, math.sin(a) * r, 0.50, -0.2, high, 1.15, 0.05, True, a)
        hexa_at(1.72, 1.75 + 0.18 * math.sin(i * 2.3 + seed))
    k.turned((0, 0, 0), [(0, 1.5), (1.9, 1.5)], 12, BASALT)
    red = [WINE, rgb("#4e4458"), rgb("#8a4a2c"), WINE * 0.8, rgb("#5a4a50")][seed % 5]
    for r in range(5):  # slates
        t0, t1 = r / 5, (r + 1) / 5
        r0, r1, z0, z1 = 2.35 * (1 - t0) + 0.35 * t0, 2.35 * (1 - t1) + 0.35 * t1 + 0.10, 1.62 + 1.55 * t0 ** 0.9, 1.62 + 1.55 * t1 ** 0.9
        n = 14 - r
        for i in range(n):
            a0, a1 = (i + 0.5 * (r % 2)) / n * math.tau, (i + 0.96 + 0.5 * (r % 2)) / n * math.tau
            lift = 0.07 + k.rng.uniform(-0.02, 0.04)
            tone = red * k.rng.uniform(0.8, 1.2)
            k.put([(math.cos(a0) * r0, math.sin(a0) * r0, z0 + lift), (math.cos(a1) * r0, math.sin(a1) * r0, z0 + lift), (math.cos(a1) * r1, math.sin(a1) * r1, z1), (math.cos(a0) * r1, math.sin(a0) * r1, z1),
                (math.cos(a0) * r0, math.sin(a0) * r0, z0 - 0.06), (math.cos(a1) * r0, math.sin(a1) * r0, z0 - 0.06)], [(0, 1, 2, 3), (4, 5, 1, 0)], np.array([tone, np.minimum(1, tone * 1.4)]))
    k.turned((0, 0, 2.95), [(0, 0.45), (0.3, 0.38), (1.0, 0.32), (1.02, 0.44), (1.2, 0.42)], 7, BASALT_L * 0.8)
    k.turned((0, 0, 4.13), [(0, 0.30), (0.05, 0.27)], 7, EMBER, True)
    k.box((0, -1.62, 0), (0.95, 0.24, 1.60), BEAM * 1.4, 0.04)
    k.box((0, -1.72, 0.05), (0.72, 0.16, 1.42), rgb("#8a3a24"), 0.03)
    k.box((0.2, -1.83, 0.72), (0.09, 0.09, 0.09), GOLD)
    k.box((0, -2.05, -0.05), (1.1, 0.6, 0.18), ASH, 0.05)
    for a in (-142, -38, 60, 150):
        b = math.radians(a)
        k.window((math.cos(b) * 2.16, math.sin(b) * 2.16, 0.72), a, 0.42, 0.52)
    k.lamp((0.72, -2.15, 1.62), 0.9, 0.12)
    k.move()


for i, (x, y, turn) in enumerate(PLAN["HUTS"]):
    hut(*at((x, y)), -turn, i)
    x, y = at((x, y))
    k = tile(x, y)
    if i % 2:
        k.barrel((x + 2.5, y + 1.3, 0), 0.8)
    else:
        k.crate((x - 2.6, y + 1.0, 0), 0.7, 30)


# --- what lies around those who live here
def rocket(k, x, y, z, turn, tilt, tone, size=1.0):
    """A rocket of the firework makers: a tube, a tip, a stick."""
    a, b = math.radians(turn), math.radians(tilt)
    d = vec(math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)) * size
    p = vec(x, y, z)
    k.line([(*(p - d * 0.7), 0.03 * size), (*(p + d * 0.2), 0.03 * size)], WOOD_L * 1.1, 4)
    k.line([(*p, 0.15 * size), (*(p + d * 0.55), 0.15 * size)], tone, 7)
    k.line([(*(p + d * 0.18), 0.165 * size), (*(p + d * 0.28), 0.165 * size)], GOLD, 7)
    k.line([(*(p + d * 0.55), 0.20 * size), (*(p + d * 0.86), 0.01)], np.minimum(1, tone * 1.3), 7)


hx, hy = HOMES["iskrak"]
k = tile(hx, hy)
TONES = [rgb("#c83a34"), rgb("#2e9a94"), rgb("#8a4ac0"), rgb("#e0902c"), rgb("#3a6ac8")]
for i, (dx, dy) in enumerate(((-4.6, 2.6), (-3.6, 4.2), (4.9, 2.9), (3.9, -4.2), (-5.2, -2.6))):
    k.crate((hx + dx, hy + dy, 0), 0.85, 25 * i)
    for j in range(3):
        rocket(k, hx + dx - 0.2 + 0.2 * j, hy + dy + 0.1 * (j % 2), 1.0, 40 * j + 60 * i, 14, TONES[(i + j) % 5], 0.95)
for i in range(4):  # big ones on their stands, ready to go
    a = 0.5 + i * 0.75
    x, y = hx + math.cos(a) * 6.3, hy + math.sin(a) * 6.3
    for s in (-0.3, 0.3):
        k.line([(x + s, y, 0, 0.06), (x, y, 1.2, 0.05)], WOOD_L, 4)
    rocket(k, x, y, 1.25, 90, 16, TONES[i], 1.9)
hx, hy = HOMES["basalda"]
k = tile(hx, hy)
for i in range(9):  # a kitchen for colossi: a ring of stones, sacks, a ladle as long as a man
    a = 0.3 + i * 0.36
    k.box((hx + math.cos(a) * 5.2, hy + math.sin(a) * 5.2, -0.05), (0.9, 1.0, 0.45 + 0.3 * (i % 3)), k.near(ASH * 0.8, 0.12), 0.09, math.degrees(a) + 9 * (i % 2))
for i in range(4):
    k.lump((hx + 4.4 - 0.7 * i, hy - 3.9 - 0.2 * (i % 2), 0.35), (0.42, 0.36, 0.48), k.near(rgb("#a08058"), 0.12))
k.line([(hx - 4.6, hy + 3.2, 0.1, 0.07), (hx - 4.2, hy + 4.4, 1.7, 0.07)], WOOD_L, 5)
k.turned((hx - 4.65, hy + 3.05, 0.0), [(0, 0.2), (0.2, 0.42), (0.32, 0.44), (0.22, 0.34)], 8, IRON_L)
hx, hy = HOMES["tarkana"]
k = tile(hx, hy)
for i in range(22):  # her ring: everybody may come in
    a = i / 22 * math.tau
    x, y = hx + math.cos(a) * 5.2, hy + math.sin(a) * 5.2
    if far((x, y), WAYS) < 1.6:
        continue
    k.box((x, y, -0.08), (0.62, 1.2, 0.34), k.near(rgb("#b08a50"), 0.12), 0.07, math.degrees(a))
for i in range(5):
    a = 0.55 + i * 0.52
    x, y = hx + math.cos(a) * 5.9, hy + math.sin(a) * 5.9
    k.line([(x, y, 0, 0.07), (x, y, 2.9, 0.05)], WOOD_L, 5)
    k.turned((x, y, 2.85), [(0, 0.06), (0.10, 0.12), (0.25, 0.02)], 6, GOLD)
    k.put([(x, y - 0.06, 2.7), (x + 0.95, y - 0.1, 2.55), (x + 0.8, y - 0.14, 1.9), (x + 0.95, y - 0.1, 1.35), (x, y - 0.06, 1.3)], [(0, 1, 2, 3, 4)], TONES[3] if i % 2 else TONES[0])
hx, hy = HOMES["zgliszcz"]
k = tile(hx, hy)
for s in (1, -1):  # two poles with antlers: here begins his forest
    x, y = hx + s * 4.2, hy - 3.6
    k.line([(x, y, 0, 0.16), (x + 0.05, y, 1.6, 0.13)], rgb("#2a2428"), 6)
    for q in (1, -1):
        k.line([(x, y, 1.55, 0.10), (x + q * 0.45, y, 1.85, 0.09), (x + q * 0.62, y, 2.5, 0.02)], BONE, 5)
        k.line([(x + q * 0.42, y, 1.83, 0.07), (x + q * 0.85, y, 2.1, 0.015)], BONE, 5)
    k.turned((x, y - 0.02, 1.35), [(0, 0.05), (0.12, 0.13), (0.3, 0.02)], 5, EMBER, True)

# small stones, cracks with light in them
for i in range(420):
    x, y = rng.uniform(-HALF[0], HALF[0]), rng.uniform(-HALF[1], HALF[1])
    d, w = float(far((x, y), RIVERS)), float(far((x, y), WAYS))
    if d < WIDE + 1.0 or w < 1.5 or math.hypot(x - fx, y - fy) < 7.5:
        continue
    k = tile(x, y)
    if i % 3:
        k.lump((x, y, 0.0), (rng.uniform(0.12, 0.34), rng.uniform(0.12, 0.3), rng.uniform(0.08, 0.2)), k.near(mix(BASALT, BASALT_L, np.float32(rng.uniform(0.2, 0.9))), 0.1))
    elif d < 9:
        a, px, py = rng.uniform(0, math.tau), x, y
        for j in range(3):
            b = a + rng.uniform(-0.7, 0.7)
            qx, qy = px + math.cos(b) * 0.7, py + math.sin(b) * 0.7
            s = vec(-math.sin(b), math.cos(b), 0) * 0.055 * (1.2 - 0.3 * j)
            k.put([vec(px, py, 0.05) + s, vec(px, py, 0.05) - s, vec(qx, qy, 0.05) - s * 0.5, vec(qx, qy, 0.05) + s * 0.5], [(0, 1, 2, 3)], mix(LAVA, LAVA_L, np.float32(rng.uniform(0, 0.6))), True)
            px, py = qx, qy

# --- single things
COAL, COAL_L = rgb("#221c22"), rgb("#5a4e54")
for n in range(3):  # trees of charcoal with embers for leaves
    k = thing("coal_%d" % n, 70 + n)
    high = (3.3, 2.7, 3.0)[n]
    bend = (0.25, -0.35, 0.1)[n]
    trunk = [(0, 0, -0.2, 0.36), (bend * 0.3, 0.05, high * 0.3, 0.24), (bend, -0.05, high * 0.62, 0.17), (bend * 0.8, 0.1, high * 0.85, 0.09)]
    k.line(trunk, COAL, 6, 2, False, 1, COAL_L)
    for i in range(4):
        a = i * 1.6 + n
        k.line([(0, 0, 0.12, 0.16), (math.cos(a) * 0.35, math.sin(a) * 0.35, 0.05, 0.10), (math.cos(a) * 0.7, math.sin(a) * 0.7, -0.06, 0.03)], COAL, 4)
    for i in range(7):
        a, t = i * 2.4 + n * 1.3, 0.45 + 0.08 * i
        root = vec(bend * min(1, t * 1.5), 0, high * (0.42 + 0.06 * i))
        d = vec(math.cos(a), math.sin(a), 0.55)
        long = (1.25, 1.1, 1.3, 1.0, 1.05, 0.9, 0.8)[i]
        tip = root + d * long
        k.line([(*root, 0.09), (*(root + d * long * 0.5 + UP * 0.1), 0.06), (*tip, 0.02)], COAL, 4, 1, False, 1, COAL_L)
        for j in range(4):
            q = root + d * long * (0.55 + 0.17 * j) + vec(k.rng.uniform(-0.28, 0.28), k.rng.uniform(-0.28, 0.28), k.rng.uniform(-0.05, 0.3))
            s = k.rng.uniform(0.09, 0.17)
            v, f, _ = rope([(*(q - UP * s), 0.01), (*q, s * 0.75), (*(q + UP * s * 1.3), 0.01)], 4)
            k.put(v, f, mix(rgb("#e03a10"), rgb("#ffb040"), np.float32(k.rng.uniform(0, 1))), True)
k = thing("fern", 80)  # stiff leaves of ash, still warm at the tips
for i in range(6):
    a = i / 6 * math.tau
    d = vec(math.cos(a), math.sin(a), 0)
    k.line([(*(d * 0.03), 0.03), (*(d * 0.16 + UP * 0.34), 0.06), (*(d * 0.36 + UP * 0.55), 0.008)], rgb("#4a3e46"), 4, 1, False, 0.4, rgb("#b04a2a"))
k = thing("plate", 81)  # a plate of cooled lava, 1 m wide
a = np.arange(6) * math.tau / 6
ring = np.stack([np.cos(a), np.sin(a)], 1)
v = [(p[0] * 0.98, p[1] * 0.98, -0.5) for p in ring] + [(p[0], p[1], -0.07) for p in ring] + [(p[0] * 0.84, p[1] * 0.84, 0.0) for p in ring]
f = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12 + (i + 1) % 6, 12 + i) for i in range(6)] + [tuple(range(12, 18))]
k.put(v, f, np.array([rgb("#7a2c18")] * 6 + [rgb("#8a5a50")] * 6 + [rgb("#5a4d54")]))
k = thing("bell_stand", 82)  # a dark bell on a frame of old wood
k.turned((0, 0, -0.05), [(0, 0.95), (0.22, 0.86)], 6, BASALT_L * 0.9)
for s in (1, -1):
    k.box((s * 0.72, 0, 0.1), (0.20, 0.26, 2.35), WOOD_L * 0.9, 0.03, 0, -4 * s)
    k.line([(s * 0.72, -0.5, 0.15, 0.08), (s * 0.70, 0, 1.1, 0.06)], WOOD_L * 0.8, 4)
    k.turned((s * 0.64, 0, 2.55), [(0, 0.09), (0.12, 0.14), (0.3, 0.02)], 5, GOLD)
k.box((0, 0, 2.32), (1.95, 0.28, 0.22), WOOD_L, 0.04)
k = thing("bell", 83)  # hangs at the origin and swings
k.turned((0, 0, -1.22), [(0, 0.56), (0.10, 0.55), (0.28, 0.43), (0.62, 0.35), (0.92, 0.27), (1.08, 0.12)], 10, rgb("#3a3444"))
k.turned((0, 0, -1.20), [(0, 0.575), (0.09, 0.565)], 10, GOLD * 0.85)
k.turned((0, 0, -0.72), [(0, 0.395), (0.07, 0.385)], 10, GOLD * 0.7)
for i in range(5):
    a = i / 5 * math.tau
    p = vec(math.cos(a) * 0.475, math.sin(a) * 0.475, -0.92)
    o, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
    k.put([p + o * 0.03 - UP * 0.10, p + o * 0.0 + s * 0.06, p - o * 0.02 + UP * 0.12, p + o * 0.0 - s * 0.06], [(0, 1, 2, 3)], EMBER, True)
k.line([(0, 0, -0.9, 0.04), (0, 0, -1.25, 0.05)], IRON, 5)
k.lump((0, 0, -1.30), 0.11, IRON_L)
k.line([(0, 0, -0.16, 0.06), (0, 0, 0.12, 0.06)], IRON, 5)
k = thing("hearth", 84)  # an old hearth: three horned pillars around a bowl
k.turned((0, 0, -0.05), [(0, 1.35), (0.16, 1.28), (0.18, 1.0)], 8, ASH * 0.8)
k.turned((0, 0, 0.1), [(0, 0.55), (0.35, 0.62), (0.62, 0.92), (0.78, 0.96, GOLD * 0.8), (0.74, 0.78), (0.60, 0.5)], 8, BASALT_L * 0.8)
for i in range(3):
    a = i / 3 * math.tau + math.pi / 2
    d = vec(math.cos(a), math.sin(a), 0)
    k.line([(*(d * 1.15), 0.24), (*(d * 1.25 + UP * 0.8), 0.19), (*(d * 1.0 + UP * 1.55), 0.13), (*(d * 0.62 + UP * 2.0), 0.02)], BASALT, 5, 2, False, 1, BASALT_L)
    k.turned(d * 1.27 + UP * 0.62, [(0, 0.225), (0.12, 0.225)], 6, GOLD * 0.75)
for i in range(6):
    a = i * 1.1
    k.line([(math.cos(a) * 0.55, math.sin(a) * 0.55, 0.72, 0.07), (-math.cos(a) * 0.3, -math.sin(a) * 0.3, 0.92, 0.06)], COAL, 5)
for i in range(3):
    k = thing("hearth_fire_%d" % i, 85 + i)
    high, fat = (1.9, 1.4, 1.2)[i], (0.42, 0.32, 0.28)[i]
    x, y = (0, 0.3, -0.28)[i], (0, 0.15, -0.1)[i]
    line = [(x + math.sin(t * 5 + i) * 0.12 * t, y + math.cos(t * 4 + i * 2) * 0.12 * t, 0.75 + t * high, fat * w) for t, w in ((0, 0.6), (0.14, 0.95), (0.34, 1.0), (0.58, 0.62), (0.80, 0.28), (1.0, 0.01))]
    v, f, t = rope(line, 6)
    k.put(v, f, np.where(t[:, None] < 0.45, mix(rgb("#ffe07a"), rgb("#ffa032"), (t / 0.45)[:, None]), mix(rgb("#ff8a1e"), rgb("#e8400e"), ((t - 0.45) / 0.55)[:, None])), True)
k = thing("vent", 88)  # where the steam comes out
for i in range(7):
    a = i / 7 * math.tau
    k.box((math.cos(a) * 1.12, math.sin(a) * 1.12, -0.12), (0.46, 0.86, 0.30), k.near(ASH_L * 0.9, 0.1), 0.07, math.degrees(a), 12)
k.turned((0, 0, -0.02), [(0, 0.92), (0.04, 0.90)], 9, rgb("#3a2a2c"))
for i in range(5):
    a = i / 5 * math.tau
    s = vec(-math.sin(a), math.cos(a), 0) * 0.07
    d = vec(math.cos(a), math.sin(a), 0)
    k.put([d * 0.12 + s + UP * 0.05, d * 0.12 - s + UP * 0.05, d * 0.78 + UP * 0.05], [(0, 1, 2)], LAVA_L, True)
k = thing("target", 89)  # where it throws: flat stones in a ring
for i in range(9):
    a = i / 9 * math.tau
    k.box((math.cos(a) * 1.15, math.sin(a) * 1.15, -0.12), (0.34, 0.60, 0.20), k.near(ASH_L, 0.08), 0.05, math.degrees(a))

k = thing("leg", 92)  # a leg of the colossus that waits here, with the ladder up to the town
stone_limb(k, [(0, 0, -0.8, 2.15), (0, 0.1, 2.0, 1.75), (0, 0.4, 7.0, 1.75), (0.2, 1.0, 13.0, 2.3), (0.3, 1.6, 20.0, 3.0)], 7, 8, 41, 1.0, 0.3)
for i in range(5):  # toes
    a = math.radians(-90 + (i - 2) * 38)
    k.blocks([Rock("x", vec(math.cos(a) * 2.05, math.sin(a) * 2.05, 0.35), (0.85, 0.62, 0.72), 300 + i, 1.5, [vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0), UP])], ROCK, ROCK_L, 0.07)
for s in (-0.42, 0.42):
    k.line([(s, -3.0, 0, 0.07), (s, -1.95, 5.5, 0.065), (s, -1.75, 16.0, 0.06)], WOOD_L, 5)
for i in range(22):
    z = 0.5 + 0.5 * i
    y = -3.0 + 1.05 * min(1, z / 5.5) + 0.2 * max(0, (z - 5.5) / 10.5)
    k.line([(-0.46, y, z, 0.05), (0.46, y, z, 0.05)], WOOD_L * 1.15, 4)

# --- the volcano with the city of forges; only seen on arrival
k = thing("volcano", 90)
peak = vec(6, 118, 0)
n, rows = 30, 9
ring = lambda t: (58 * (1 - t) ** 1.5 + 14, -8 + 62 * t)
v, f, c = [], [], []
for i in range(rows):
    t = i / (rows - 1)
    r, z = ring(t)
    for j in range(n):
        a = j / n * math.tau
        rough = 1 + 0.10 * math.sin(j * 2.3 + i) + 0.05 * math.sin(j * 5.1 + i * 2)
        broken = (9 * max(0, math.sin(a * 2 + 0.6)) + 7 * abs(math.sin(j * 1.7))) * smooth(0.72, 1.0, np.float32(t)) + (22 * smooth(0.55, 0.0, np.float32(abs(a - 1.5 * math.pi)))) * smooth(0.7, 1.0, np.float32(t))
        v.append((peak[0] + math.cos(a) * r * rough, peak[1] + math.sin(a) * r * rough, z - float(broken)))
for i in range(rows - 1):
    for j in range(n):
        q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
        for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            f.append(tri)
            c.append(mix(rgb("#2c2034"), rgb("#6a4658"), np.float32(rng.uniform(0, 0.6) + 0.4 * i / rows)))
k.put(v, f, np.array(c))
k.turned((peak[0], peak[1], 33), [(0, 15.0), (9, 13.5), (9.5, 12)], 18, rgb("#ff8a30"), True)
for s, lean in ((-0.06, 0.35), (0.14, -0.5), (0.5, 0.5)):  # rivers down its side
    last = None
    for i in range(12):
        t = 1 - i / 11
        r, z = ring(t * 0.70)
        a = 1.5 * math.pi + s + lean * (1 - t) * 0.5 + 0.05 * math.sin(i * 1.7)
        w = (0.040 + 0.030 * (1 - t)) * rng.uniform(0.75, 1.2)
        pts = [vec(peak[0] + math.cos(a + q) * (r * 1.14 + 1.5), peak[1] + math.sin(a + q) * (r * 1.14 + 1.5), z + 2.0) for q in (-w, w)]
        if last is not None:
            k.put([last[0], last[1], pts[1], pts[0]], [(0, 1, 2, 3)], mix(rgb("#e8400e"), LAVA_L, np.float32(t * rng.uniform(0.45, 1))), True)
        last = pts
for i in range(16):  # the city: chimneys, towers with lit windows, wheels
    a = 1.5 * math.pi + (i - 7.5) * 0.115
    t = 0.50 + 0.10 * math.sin(i * 2.1)
    r, z = ring(t)
    x, y = peak[0] + math.cos(a) * r * 1.08, peak[1] + math.sin(a) * r * 1.08
    if abs(i - 7.5) < 2:  # room for the mountain in the middle
        t *= 0.55
        r, z = ring(t)
        x, y = peak[0] + math.cos(a) * r * 1.1, peak[1] + math.sin(a) * r * 1.1
    high, wide = 4 + 6.5 * ((i * 7) % 5) / 4 + 2 * math.sin(i * 1.3), 1.3 + 0.9 * ((i * 3) % 4) / 3
    k.turned((x, y, z - 6), [(0, wide * 1.3), (6, wide * 1.2), (6.5, wide * 1.35), (7.2, wide * 1.35), (7.4, wide), (6 + high, wide * 0.75), (6.3 + high, wide), (7.4 + high, wide)], 8, mix(rgb("#3a2c40"), rgb("#6a5262"), np.float32((i * 0.37) % 1)))
    k.turned((x, y, z + 1.42 + high), [(0, wide * 0.8), (0.2, wide * 0.7)], 8, EMBER, True)
    for j in range(4):
        if (i * 5 + j * 3) % 7 < 2:
            continue
        q = vec(x + (((i + j * 2) % 3) * 0.5 - 0.7) * wide * 0.9, y - wide * 1.02, z + 1.8 + (j + 0.3 * (i % 3)) * high / 5)
        k.put([q, q + vec(0.5, 0, 0), q + vec(0.5, 0.05, 0.9), q + vec(0, 0.05, 0.9)], [(0, 1, 2, 3)], LIGHT, True)
for x, z, r in ((-22, 16, 6.5), (27, 13, 8.0)):  # brass wheels
    c_ = vec(peak[0] + x, peak[1] - 57 + 0.45 * z, z)
    for i in range(16):
        a = i / 16 * math.tau
        k.box(c_ + vec(math.cos(a) * r, 0, math.sin(a) * r - 1.0), (r * 0.36, 1.6, 2.0), GOLD * (0.75 + 0.15 * (i % 2)), 0, 0, -math.degrees(a) + 90)
    for i in range(4):
        a = i / 4 * math.pi
        d = vec(math.cos(a), 0, math.sin(a)) * r
        k.line([(*(c_ - d), 0.45), (*(c_ + d), 0.45)], GOLD * 0.6, 4)
for s in (1, -1):  # cliffs on both sides of the view
    for i in range(16):
        x, y = s * (34 + 7.5 * (i % 6) + rng.uniform(-2, 2)), 62 + 16 * (i // 6) + rng.uniform(-3, 3)
        hexa(k, x, y, rng.uniform(5, 8), -14, rng.uniform(2, 15), 1.25, 0.12)

BELL = (0, 0, 2.32)
save(things, OUT, {}, {}, 1.2, 9)

# --- the district of the Embari on the colossus: a small forge on its terrace; the middle stays free for the crystal of the town
things.clear()
k = thing("district", 95)
for i in range(13):  # columns along the far edge
    a = math.radians(-38 + i * 12.5)
    for r, high in ((2.95, 0.75 + 0.55 * abs(math.sin(i * 1.7))), (2.45, 0.35 + 0.35 * abs(math.sin(i * 2.3)))):
        if r < 2.9 and i not in (0, 1, 12):
            continue
        hexa(k, math.cos(a) * r, math.sin(a) * r, 0.34, -0.1, high, 1.1, 0.06)
ox, oy = 1.15, 1.75
for i, (r, z, high) in enumerate(((0.98, 0, 0.5), (0.86, 0.5, 0.45), (0.66, 0.95, 0.4))):
    n = 9 - i
    for j in range(n):
        a = -math.pi / 2 + (j + 0.5 * (i % 2)) / n * math.tau
        if abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < (0.5 if i < 2 else 0):
            continue
        k.box((ox + math.cos(a) * r, oy + math.sin(a) * r, z), (0.36, math.tau * r / n * 0.96, high), k.near(BASALT_L * 0.95, 0.14), 0.05, math.degrees(a))
k.turned((ox, oy, 0), [(0, 0.86), (0.8, 0.74), (1.3, 0.5)], 9, rgb("#241a20"))
k.turned((ox, oy, 1.28), [(0, 0.62), (0.14, 0.52), (0.18, 0.38), (1.35, 0.30), (1.38, 0.42), (1.6, 0.40)], 8, BASALT_L * 0.85)
k.turned((ox, oy, 2.86), [(0, 0.30), (0.04, 0.27)], 8, EMBER, True)
k.turned((ox, oy, 1.9), [(0, 0.37), (0.12, 0.37)], 8, GOLD * 0.8)
k.put([(ox + x, oy - 0.80, z) for x, z in ((-0.40, 0.08), (0.40, 0.08), (0.43, 0.45), (0.24, 0.72), (-0.24, 0.72), (-0.43, 0.45))], [(0, 1, 2, 3, 4, 5)], rgb("#ff8a28"), True)
k.put([(ox + x, oy - 0.82, z) for x, z in ((-0.24, 0.10), (0.24, 0.10), (0.20, 0.38), (0, 0.54), (-0.20, 0.38))], [(0, 1, 2, 3, 4)], LAVA_L, True)
k.turned((2.05, 0.05, 0), [(0, 0.34), (0.45, 0.28)], 8, WOOD_L)
k.box((2.05, 0.05, 0.45), (0.24, 0.22, 0.20), IRON, 0.02)
k.box((2.05, 0.05, 0.63), (0.66, 0.28, 0.17), IRON_L * 0.9, 0.03)
k.line([(1.74, 0.05, 0.72, 0.12), (1.34, 0.05, 0.78, 0.01)], IRON_L * 0.9, 6)
k.box((2.12, 0.05, 0.80), (0.40, 0.08, 0.05), rgb("#ff9a3a"), 0, 20, 0, 0, True)
k.barrel((2.35, 1.0, 0), 0.7)
k.crate((-0.75, 2.25, 0), 0.72, 15)
for j in range(3):
    rocket(k, -0.95 + 0.2 * j, 2.3, 0.85, 50 * j, 12, TONES[j], 0.8)
for j, x in enumerate((-1.55, 0.05)):
    for s in (-0.22, 0.22):
        k.line([(x + s, 2.35 - 0.25 * (x < -1), 0, 0.045), (x, 2.35 - 0.25 * (x < -1), 0.9, 0.04)], WOOD_L, 4)
    rocket(k, x, 2.35 - 0.25 * (x < -1), 1.0, 90, 14, TONES[3 - 3 * j], 1.45)
for s, (x, y) in enumerate(((-1.95, 1.75), (1.9, -1.75))):  # banners of the kingdom
    k.line([(x, y, 0, 0.06), (x, y, 2.7, 0.045)], WOOD_L, 5)
    k.turned((x, y, 2.66), [(0, 0.05), (0.09, 0.11), (0.24, 0.02)], 6, GOLD)
    k.put([(x, y - 0.05, 2.5), (x + 0.62, y - 0.08, 2.42), (x + 0.60, y - 0.10, 1.25), (x + 0.33, y - 0.09, 1.5), (x + 0.04, y - 0.05, 1.15)], [(0, 1, 2, 3, 4)], WINE * 1.25)
    k.put([(x + 0.32, y - 0.12, 1.75), (x + 0.48, y - 0.12, 2.02), (x + 0.33, y - 0.12, 2.38), (x + 0.16, y - 0.12, 2.0)], [(0, 1, 2, 3)], EMBER, True)
save(things, OUT.replace("cyndra.glb", "cyndra_district.glb"), {}, {}, 1.2, 9)
