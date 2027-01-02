"""The town on the back of the colossus, where the player walks: assets/models/hub.glb (about half a minute).
Usage: blender -b --factory-startup -P tools/blender/make_hub.py
Where everything stands is written in src/hub/hub_sim.gd (PLACES, TERRACES, HOUSES, PATHS, LAMPS) and read from there.
Buildings are separate objects, so the game can hide what is not seen; src/hub/hub_view.gd puts them on the screen."""
import math
import os
import re
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planes_kit import Rock, fit
from sculpt import F, mix, rgb, smooth, unit, vec
from town_kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "models", "hub.glb")
text = open(os.path.join(HERE, "..", "..", "src", "hub", "hub_sim.gd"), encoding="utf-8").read()
text = text[text.index("# --- PLAN"):text.index("# --- END OF PLAN")]
PLAN = {}
for name, value in re.findall(r"^const (\w+)[^=\n]*:= (.*?)(?=^const|^##|\Z)", text, re.M | re.S) + re.findall(r"^const (\w+): [^=\n]*= (.*?)(?=^const|^##|\Z)", text, re.M | re.S):
    PLAN[name] = eval(re.sub(r"Vector[23]", "", value.strip()).replace("&", ""))
at = lambda p: (p[0], -p[1])  # from the plan to Blender
HALF = PLAN["HALF"]
PLACES = {k: at(v) for k, v in PLAN["PLACES"].items()}
TERRACES = [at(p) for p in PLAN["TERRACES"]]
PATHS = [[at(p) for p in line] for line in PLAN["PATHS"]]
LAMPS = [at(p) for p in PLAN["LAMPS"]]
SQUARE, TERRACE, DECK = PLAN["SQUARE"], PLAN["TERRACE"], PLAN["DECK"]
things = {}
rng = np.random.default_rng(11)


def thing(name, seed=1):
    things[name] = Kit(seed)
    return things[name]


def inside(x, y, more=0.0):
    return (x / (HALF[0] + more)) ** 2 + (y / (HALF[1] + more)) ** 2 < 1


def to_path(p):
    best = 99.0
    for line in PATHS:
        for a, b in zip(line[:-1], line[1:]):
            a, b, q = np.array(a), np.array(b), np.array(p)
            t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            best = min(best, float(np.linalg.norm(q - a - (b - a) * t)))
    return best


# --- the ground: turf, and the stones of the square, the ways and the terraces. In tiles, so that each one has its own lights.
NX, NY = 4, 3
grounds = [thing("ground_%d" % i, 30 + i) for i in range(NX * NY)]


def ground(x, y):
    i = int(np.clip((x + 29) / 58 * NX, 0, NX - 1)), int(np.clip((y + 21) / 42 * NY, 0, NY - 1))
    return grounds[i[1] * NX + i[0]]


rings, around = 13, 84
def turf(r, k):
    a = k / around * math.tau
    t = r / rings
    w = 0.25 * (0 < r < rings)
    x, y = math.cos(a) * HALF[0] * t, math.sin(a) * HALF[1] * t
    return x + w * math.sin(r * 9.1 + k % around * 5.3), y + w * math.cos(r * 4.7 + k % around * 3.1), 0.0
for r in range(rings):
    for k in range(around if r else around // 4):
        m = 1 if r else 4
        a, b, c, d = turf(r, k * m), turf(r, (k + 1) * m), turf(r + 1, (k + 1) * m), turf(r + 1, k * m)
        for tri in ((a, c, b), (a, d, c)) if r else ((a, d, c),):
            mid = np.mean(tri, 0)
            tone = mix(TURF, TURF_L, rng.uniform(0.05, 0.55))
            tone = mix(tone, SAND * 0.75, 0.65 * smooth(1.9, 1.0, np.array([to_path(mid[:2])], F))[0])
            if math.hypot(*mid[:2]) < SQUARE:
                tone = PAVE * 0.62
            ground(*mid[:2]).put(tri, [(0, 1, 2)], tone)
# seeds of stones: rings in the square, scattered on the ways
seeds, kinds = [], []
def seed(p, kind):
    seeds.append(p)
    kinds.append(kind)
for i, r in enumerate((1.5, 2.3, 3.1, 3.9, 4.7, 5.5, 6.3)):
    n = int(round(math.tau * r / 1.2))
    for k in range(n):
        a = k / n * math.tau + i * 0.4 + rng.uniform(-0.015, 0.015)
        seed((math.cos(a) * r, math.sin(a) * r), 1)
for t in TERRACES:
    for i, r in enumerate((0.0, 0.95, 1.85, 2.7)):
        n = max(1, int(round(math.tau * r / 1.05)))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) / n * math.tau
            seed((t[0] + math.cos(a) * r, t[1] + math.sin(a) * r), 3)
def taken(p, by):
    return any(abs(p[0] - q[0]) < by and abs(p[1] - q[1]) < by and math.hypot(p[0] - q[0], p[1] - q[1]) < by for q in seeds)
for gx in np.arange(-27, 27, 0.92):
    for gy in np.arange(-20, 20, 0.84):
        p = (float(gx + rng.uniform(-0.28, 0.28)), float(gy + rng.uniform(-0.24, 0.24)))
        if math.hypot(*p) < SQUARE + 0.35 or not inside(*p, 1.0) or taken(p, 0.66):
            continue
        far = to_path(p)
        arena = math.hypot(p[0] - PLACES["arena"][0], p[1] - PLACES["arena"][1])
        tree = math.hypot(p[0] - PLACES["tree"][0], p[1] - PLACES["tree"][1])
        if arena < 4.2:
            continue
        if far < 1.35 or (far < 1.8 and rng.random() < 0.4) or 2.1 < tree < 3.5:
            seed(p, 2)
solid = len(seeds)
for gx in np.arange(-29, 29, 0.95):  # nobody's stones: only the border of the others
    for gy in np.arange(-21, 21, 0.95):
        p = (float(gx), float(gy))
        if math.hypot(*p) > 1.0 and not taken(p, 0.72):
            seed(p, 0)
for a in range(6):
    seed((math.cos(a) * 0.65, math.sin(a) * 0.65), 0)
for p, kind, poly in zip(seeds, kinds, cells(seeds, solid, 1.1, 0.10)):
    if poly is None:
        continue
    far = to_path(p)
    low, high = {1: (PAVE, PAVE_L), 2: (SAND * 0.95, SAND_L), 3: (STONE * 1.1, STONE_L)}[kind]
    tone = mix(low, high, rng.uniform(0.1, 0.9))
    if kind == 1:
        tone = mix(tone, SAND_L, 0.10 + 0.25 * (abs(math.hypot(*p) - 3.2) < 0.3))
    ground(*p).poly(poly, -0.02, 0.05 + rng.uniform(0, 0.035), tone, 0.07)
# living stone: thin cracks full of light
def crack(x, y, turn, long):
    k, p, a = ground(x, y), np.array([x, y]), turn
    line = []
    for i in range(6):
        line.append((p[0], p[1], 0.055, 0.045 * (1 - i / 6) + 0.006))
        a += rng.uniform(-0.8, 0.8)
        p = p + np.array([math.cos(a), math.sin(a)]) * long / 5
        if i in (1, 3):
            b = a + rng.choice([-1, 1]) * 1.1
            k.line([(p[0], p[1], 0.055, 0.03), (p[0] + math.cos(b) * 0.45, p[1] + math.sin(b) * 0.45, 0.05, 0.006)], CRACK, 3, 1, True)
    k.line(line, CRACK, 3, 1, True)
for x, y, turn in ((-3.9, 2.6, 2.2), (4.0, -3.6, 5.2), (3.2, 3.9, 0.8), (-3.0, -4.6, 3.9), (17.5, 5.2, 0.5), (19.5, 3.0, 1.2), (11.5, 5.6, 2.5), (-9.8, -4.6, 4.0), (-18.5, -5.0, 2.0), (-20.0, -1.0, 1.0), (8.2, -4.6, 5.6), (-16.5, -11.0, 0.3), (12.4, -12.0, 1.9), (17.0, -7.4, 5.8), (-6.0, 12.6, 3.3), (-20.6, 4.0, 2.6)):
    crack(x, y, turn, 2.6)
# grass and small flowers, away from the stones
for i in range(420):
    x, y = rng.uniform(-23, 23), rng.uniform(-15.5, 15.5)
    if not inside(x, y, -1.0) or to_path((x, y)) < 1.7 or math.hypot(x, y) < SQUARE + 0.8 or math.hypot(x - PLACES["arena"][0], y - PLACES["arena"][1]) < 4.9:
        continue
    k = ground(x, y)
    if i % 7 == 0:
        tone = (rgb("#ffd98a"), rgb("#d6b0ff"), rgb("#f0f4ff"))[i % 3]
        for j in range(4):
            p = (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3))
            k.line([(*p, 0, 0.015), (*p, 0.2, 0.012)], TURF_L, 3)
            k.lump((*p, 0.22), (0.07, 0.07, 0.045), tone)
    else:
        for j in range(5):
            a = j * 1.26 + i
            k.line([(x + math.cos(a) * 0.06, y + math.sin(a) * 0.06, -0.02, 0.05), (x + math.cos(a) * 0.20, y + math.sin(a) * 0.20, rng.uniform(0.2, 0.42), 0.004)], TURF, 3, 1, False, 0.5, rgb("#58c4a4"))

# --- walls: round the plateau, round the terraces, round the square
def block(x, y, turn, wide, high=0.72, deep=0.55, tone=1.0):
    ground(x, y).box((x, y, -0.1), (wide, deep, high + 0.1), ground(x, y).near(mix(STONE, STONE_L, 0.5), 0.12) * tone, 0.06, turn, 0, 0, False, mix(STONE, STONE_L, 0.85) * tone)
def pillar(x, y, turn, high=1.15):
    k = ground(x, y)
    k.box((x, y, -0.1), (0.72, 0.72, high), mix(STONE, STONE_L, 0.45), 0.06, turn)
    k.box((x, y, high - 0.12), (0.90, 0.90, 0.24), mix(STONE, STONE_L, 0.85), 0.07, turn)
dock = PLACES["dock"]
def gap(x, y):
    """Where the wall is open."""
    return any(math.hypot(x - t[0], y - t[1]) < TERRACE - 0.1 for t in TERRACES) or (abs(x - dock[0]) < DECK[0] + 0.1 and y < -8) or (x > 20 and -4.5 < -y - 0 < 12.5 and y > 5.2 and y < 12)
a, before = 0.0, True
while a < math.tau:
    x, y = math.cos(a) * HALF[0], math.sin(a) * HALF[1]
    speed = math.hypot(math.sin(a) * HALF[0], math.cos(a) * HALF[1])
    turn = math.degrees(math.atan2(math.cos(a) * HALF[1], -math.sin(a) * HALF[0]))
    closed = not gap(x, y)
    if closed != before:
        pillar(x, y, turn)
    elif closed:
        wide = rng.uniform(1.15, 1.5)
        block(x, y, turn, wide - 0.05)
        a += (wide - 1.35) / speed
    before = closed
    a += 1.36 / speed
for t in TERRACES:
    n = 17
    for k in range(n):
        b = k / n * math.tau
        x, y = t[0] + math.cos(b) * TERRACE, t[1] + math.sin(b) * TERRACE
        if not inside(x, y, 0.35):
            block(x, y, math.degrees(b) + 90, 1.08, 0.62)
    k = ground(*t)
    k.turned((t[0], t[1], -2.6), [(0.0, 1.9), (1.3, 2.9), (2.1, 3.35), (2.5, 3.35)], 17, mix(STONE, STONE_L, 0.35))
n = 88
for k in range(n):
    b = (k + 0.5) / n * math.tau
    gate = min(abs((b - g * math.tau / 8 + math.pi) % math.tau - math.pi) for g in range(8)) * (SQUARE + 0.25)
    x, y = math.cos(b) * (SQUARE + 0.25), math.sin(b) * (SQUARE + 0.25)
    if gate > 1.5:
        if gate < 1.95:
            pillar(x, y, math.degrees(b), 0.85)
        else:
            block(x, y, math.degrees(b) + 90, 0.47, 0.5, 0.42, 1.05)

# --- the side of the colossus under the town
for part, (a0, a1) in {"cliff_r": (-95, 40), "cliff_l": (-265, -95), "cliff_b": (40, 95)}.items():
    k = thing(part, 70)
    rocks = []
    for level, (z, out, high, count) in enumerate(((-3.05, -0.5, 2.6, 46), (-6.9, -1.8, 3.1, 36), (-12.0, -4.4, 3.8, 28))):
        for i in range(count):
            b = (i + 0.5 * (level % 2)) / count * 360 - 265 + rng.uniform(-1.5, 1.5)
            if not a0 <= b < a1 or (level == 2 and part == "cliff_b"):
                continue
            q = math.radians(b)
            x, y = math.cos(q) * (HALF[0] + out), math.sin(q) * (HALF[1] + out)
            turn = math.atan2(math.sin(q) * HALF[0], math.cos(q) * HALF[1])
            wide = math.tau * 20.5 / count * 0.62
            rocks.append(Rock("x", (x, y, z + rng.uniform(-0.4, 0.3)), (1.9 + 0.3 * level, wide, high), 100 * level + i, 1.45, [(math.cos(turn), math.sin(turn), 0), (-math.sin(turn), math.cos(turn), 0), (0, 0, 1)], rng.uniform(0.85, 1.1)))
    fit(rocks, 0.16)
    k.blocks(rocks, ROCK * 0.85, ROCK_L, 0.10)
    # what is between the blocks: dark, and here and there full of light
    b0, b1 = int(a0 / 5), int(a1 / 5)
    for i in range(b0, b1):
        for z0, z1, o0, o1 in ((-0.4, -4.0, -0.9, -0.9), (-4.0, -8.5, -0.9, -2.6), (-8.5, -15.0, -2.6, -5.6)):
            p = lambda j, z, o: (math.cos(math.radians(j * 5)) * (HALF[0] + o + 0.55), math.sin(math.radians(j * 5)) * (HALF[1] + o + 0.55), z)
            lit = math.sin(i * 1.3 + z0) + math.sin(i * 0.53 + 2 + z0 * 0.6) > 0.5
            k.put([p(i, z0, o0), p(i + 1, z0, o0), p(i + 1, z1, o1), p(i, z1, o1)], [(0, 1, 2, 3)], CRACK * 0.95 if lit else rgb("#17142c"), lit)

# --- the stall of Fela: one sells to the south
k = thing("stall", 5).move((*PLACES["stall"], 0))
for x in (-2.4, 2.4):
    for y, h in ((-0.9, 2.5), (1.2, 3.35)):
        k.box((x, y, 0), (0.20, 0.20, h), WOOD_L, 0.03)
        k.box((x, y, 0), (0.34, 0.34, 0.3), WOOD, 0.04)
k.box((0, -0.9, 2.42), (5.1, 0.16, 0.18), WOOD_L, 0.03)
k.box((0, 1.2, 3.25), (5.1, 0.16, 0.18), WOOD_L, 0.03)
n = 11
for i in range(n):
    w = 5.7 / n
    x0, x1 = -2.85 + i * w, -2.85 + (i + 1) * w
    tone = RED if i % 2 == 0 else CREAM
    line = [(1.75, 3.42), (0.9, 3.34), (0.0, 2.98), (-0.9, 2.66), (-1.65, 2.52)]
    v, f = [], []
    for y, z in line:
        v += [(x0, y, z), (x1, y, z)]
    for j in range(len(line) - 1):
        f.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
    k.put(v, f, np.array([tone * q for q in (0.9, 1.0, 1.08, 1.14)]))
    k.put([(a_, b_, c_ - 0.05) for a_, b_, c_ in v], [one[::-1] for one in f], tone * 0.55)
    mid = (x0 + x1) / 2
    for y, z in ((-1.65, 2.52), (1.75, 3.42)):
        k.put([(x0, y, z), (x1, y, z), (x1, y, z - 0.26), (mid, y - 0.02, z - 0.42), (x0, y, z - 0.26)], [(0, 1, 2, 3, 4)], tone * 1.05)
for x, w in ((-1.45, 2.0), (1.0, 2.5)):  # counters
    k.box((x, -0.95, 0), (w, 0.85, 0.86), WOOD_L * 0.9, 0.04)
    for i in range(int(w / 0.34)):
        k.box((x - w / 2 + 0.2 + i * 0.34, -1.39, 0.08), (0.28, 0.05, 0.70), k.near(WOOD_L, 0.15), 0.012)
    k.box((x, -0.98, 0.84), (w + 0.16, 1.02, 0.10), WOOD_L * 1.25, 0.03)
cards = [rgb(q) for q in ("#e0662e", "#3f8fd8", "#4f9a52", "#9ad0e6", "#f0cc5a", "#8a5ac8")]
for i in range(8):  # cards for sale, in two rows
    x = -2.15 + i * 0.56 + (0.35 if i > 3 else 0)
    k.box((x, -1.12, 0.95), (0.40, 0.58, 0.05), CREAM, 0, 0, 0, 18)
    k.box((x, -1.13, 0.975), (0.31, 0.47, 0.05), cards[i % 6], 0, 0, 0, 18)
    k.box((x, -0.70, 1.00), (0.34, 0.20, 0.09), cards[(i + 2) % 6] * 0.8, 0.02)
for i in range(9):  # cards on a string
    x = -2.1 + i * 0.52
    z = 2.05 - 0.14 * math.sin(i / 8 * math.pi)
    k.box((x, -0.86, z - 0.50), (0.36, 0.03, 0.52), CREAM, 0, 0, 7 * math.sin(i * 2.0))
    k.box((x, -0.89, z - 0.44), (0.27, 0.03, 0.40), cards[(i * 2 + i // 3) % 6], 0, 0, 7 * math.sin(i * 2.0))
k.line([(-2.4, -0.86, 2.28, 0.015), (0, -0.86, 1.95, 0.015), (2.4, -0.86, 2.28, 0.015)], WOOD, 3)
k.box((0, 1.15, 0.0), (4.4, 0.5, 2.0), WOOD * 1.1, 0.03)  # shelves at the back
for z in (0.55, 1.15, 1.75):
    k.box((0, 0.98, z), (4.3, 0.62, 0.08), WOOD_L * 1.1, 0.02)
    for i in range(8):
        x = -1.9 + i * 0.54
        if (i + int(z * 2)) % 3:
            tone = [rgb("#6fd8ff"), rgb("#ff9ae0"), rgb("#b08cff"), rgb("#8affc0")][(i + int(z * 3)) % 4]
            k.crystal((x, 0.82, z + 0.07), k.rng.uniform(0.24, 0.42), 0.085, tone * 0.6, tone, True, k.rng.uniform(-12, 12))
        else:
            k.turned((x, 0.82, z + 0.07), [(0, 0.08), (0.10, 0.11), (0.20, 0.05), (0.27, 0.055)], 6, [TEAL, RED, GOLD][i % 3])
for s, x, turn in ((1, 3.15, -14), (-1, 3.65, 12)):  # two big cards as a sign
    k.box((x, -1.5 - 0.2 * s, 0.25), (0.95, 0.07, 1.42), CREAM, 0.02, 0, turn * 0.6, 9)
    k.box((x, -1.56 - 0.2 * s, 0.37), (0.74, 0.07, 1.17), [VIOLET, rgb("#3a6ab0")][s > 0], 0.015, 0, turn * 0.6, 9)
    c = vec(x, -1.66 - 0.2 * s, 0.95)
    k.put([c + vec(0, 0, 0.36), c + vec(0.22, 0, 0), c - vec(0, 0, 0.36), c - vec(0.22, 0, 0)], [(0, 1, 2, 3)], LIGHT, True)
k.lamp((-2.4, -1.15, 2.2), 0.9, 0.2)
k.lamp((2.4, -1.15, 2.2), 0.9, 0.2)
k.crate((-3.3, 0.2, 0), 0.8, 12)
k.crate((-3.2, 0.25, 0.8), 0.55, 40)
k.barrel((-3.35, -0.85, 0))

# --- the tent of Master Needle
k = thing("tent", 6).move((*PLACES["tent"], 0))
n, r = 10, 2.55
door = (6, 7, 8)  # open to the south: these sides have only curtains
cloth_a, cloth_b = VIOLET, rgb("#9a5fd0")
ring = lambda rad, z, i, half=0.0: (math.cos((i + half) / n * math.tau + 0.0) * rad, math.sin((i + half) / n * math.tau) * rad, z)
for i in range(n):
    if i in door:
        continue
    for j in range(3):  # folds
        u0, u1 = j / 3, (j + 1) / 3
        p0, p1 = [np.array(ring(r + (0.10 if (j + q) % 2 else -0.04), 0, i, u)) for q, u in ((0, u0), (1, u1))]
        q0, q1 = np.array(ring(r * 0.93, 2.25, i, u0)), np.array(ring(r * 0.93, 2.25, i, u1))
        k.put([p0, p1, q1, q0], [(0, 1, 2, 3)], (cloth_a if j % 2 else cloth_b * 0.85) * 0.9)
k.turned((0, 0, -0.02), [(0, r * 0.98), (0.06, r * 0.98)], n, rgb("#7a3a3a"), False, None, 0.0)
for i in range(n):
    b = i / n * math.tau
    k.box((math.cos(b) * r * 0.98, math.sin(b) * r * 0.98, 0), (0.13, 0.13, 2.35), GOLD * 0.75, 0.02, math.degrees(b))
    k.turned((math.cos(b) * r * 1.12, math.sin(b) * r * 1.12, 2.1), [(0, 0.03), (0.10, 0.09), (0.22, 0.02)], 5, GOLD)
# the roof: a tall bell with a golden hem
for i in range(n):
    tone = cloth_a if i % 2 else cloth_b
    rows = [(r * 1.20, 2.12), (r * 1.18, 2.42), (r * 0.80, 3.05), (r * 0.42, 3.95), (r * 0.16, 5.1), (0.05, 6.0)]
    for (r0, z0), (r1, z1), q in zip(rows[:-1], rows[1:], (0.95, 1.0, 1.08, 1.12, 1.15)):
        k.put([ring(r0, z0, i), ring(r0, z0, i + 1), ring(r1, z1, i + 1), ring(r1, z1, i)], [(0, 1, 2, 3)], GOLD if z0 == 2.12 and False else tone * q)
    k.line([(*ring(r * 1.21, 2.42, i), 0.045), (*ring(r * 0.82, 3.07, i), 0.04), (*ring(r * 0.44, 3.97, i), 0.035), (*ring(r * 0.17, 5.12, i), 0.03)], GOLD, 4)
    k.line([(*ring(r * 1.19, 2.42, i), 0.04), (*ring(r * 1.19, 2.42, i + 1), 0.04)], GOLD, 4)
    for j in range(3):  # a scalloped edge
        a_, b_, m_ = ring(r * 1.21, 2.14, i, j / 3), ring(r * 1.21, 2.14, i, (j + 1) / 3), ring(r * 1.21, 1.88, i, (j + 0.5) / 3)
        k.put([a_, b_, m_], [(0, 1, 2)], (GOLD if j % 2 else tone) * 1.1)
k.turned((0, 0, 5.85), [(0, 0.10), (0.12, 0.20), (0.24, 0.08), (0.7, 0.03)], 6, GOLD)
k.put([(0, 0, 6.55), (0.5, 0.05, 6.45), (1.05, -0.05, 6.62), (0.72, 0, 6.26), (0, 0, 6.15)], [(0, 1, 2, 3, 4)], cloth_b * 1.1)
k.put([(0, 0.03, 6.55), (0.5, 0.08, 6.45), (1.05, -0.02, 6.62), (0.72, 0.03, 6.26), (0, 0.03, 6.15)], [(4, 3, 2, 1, 0)], cloth_b * 0.9)
for s in (-1, 1):  # curtains held aside
    for j in range(5):
        b = math.radians(270 + s * (52 - j * 7))
        top = vec(math.cos(b) * r, math.sin(b) * r, 2.25)
        b2 = math.radians(270 + s * 54)
        tie = vec(math.cos(b2) * r * (1.02 + 0.02 * j), math.sin(b2) * r * (1.02 + 0.02 * j), 1.05)
        k.line([(*top, 0.16), (*(top * 0.45 + tie * 0.55 + vec(0, -0.05, 0)), 0.15), (*tie, 0.07), (*(tie + vec(-s * 0.05 * j, -0.04, -0.98)), 0.15)], cloth_b * (0.85 + 0.12 * (j % 2)), 4, 1, False, 0.6)
    b2 = math.radians(270 + s * 54)
    k.box((math.cos(b2) * r * 1.05, math.sin(b2) * r * 1.05, 0.98), (0.34, 0.34, 0.14), GOLD, 0.03)
k.box((0, 0.9, 0.05), (2.6, 0.7, 0.85), WOOD_L, 0.04)  # inside: a table with flames in jars, clothes on a bar
for i, tone in enumerate(("#ffb04a", "#6fd0ff", "#8affb0", "#c79aff", "#ff8ac0")):
    k.turned((-1.0 + i * 0.5, 0.75, 0.9), [(0, 0.11), (0.05, 0.14), (0.26, 0.14), (0.32, 0.09)], 6, rgb(tone), True)
    k.turned((-1.0 + i * 0.5, 0.75, 1.22), [(0, 0.10), (0.07, 0.10)], 6, WOOD_L)
k.line([(-1.6, 1.3, 2.0, 0.04), (1.6, 1.3, 2.0, 0.04)], GOLD, 4)
coats = [rgb(q) for q in ("#2596a0", "#b5502e", "#d8a02e", "#3a5ab0", "#8a2f4a", "#4f8a4a", "#d8d0e8")]
def coat(x, y, z, tone, turn=0.0, big=1.0):
    a = math.radians(turn)
    d = vec(math.cos(a), math.sin(a), 0)
    o = vec(x, y, z)
    e = vec(-d[1], d[0], 0)
    rows = [(0.0, 0.10), (-0.10, 0.27), (-0.5, 0.22), (-1.25, 0.34)]
    v = [o + d * s * w * big + e * q * 0.10 * big + UP * h * big for h, w in rows for s, q in ((-1, 0), (0, -1), (1, 0), (0, 1))]
    f = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(3) for j in range(4)] + [(0, 1, 2, 3)]
    k.put(v, f, np.array([tone * (0.85 + 0.12 * (i % 3)) for i in range(13)]))
    for s in (-1, 1):
        k.line([(*(o + d * s * 0.24 * big - UP * 0.12 * big), 0.09 * big), (*(o + d * s * 0.36 * big - UP * 0.72 * big), 0.07 * big)], tone * 0.9, 4)
for i in range(6):
    coat(-1.35 + i * 0.54, 1.3, 1.98, coats[i], 78)
for x0, y0, turn in ((-4.0, -0.3, 12), (4.15, 0.2, -16)):  # coats outside
    a = math.radians(turn)
    d = vec(math.cos(a), math.sin(a), 0)
    o = vec(x0, y0, 0)
    for s in (-0.85, 0.85):
        k.box(o + d * s, (0.09, 0.7, 0.1), WOOD_L, 0.02, turn)
        k.box(o + d * s, (0.09, 0.09, 1.75), WOOD_L, 0.02, turn)
    k.line([(*(o - d * 0.95 + UP * 1.72), 0.04), (*(o + d * 0.95 + UP * 1.72), 0.04)], GOLD, 4)
    for i in range(5):
        coat(*(o + d * (-0.66 + i * 0.33))[:2], 1.70, coats[(i * 2 + (x0 > 0)) % 7], turn + 80, 0.92)
for x, tone in ((2.95, coats[4]), (-2.75, coats[0])):  # tailor's dummies
    k.turned((x, -2.1, 0), [(0, 0.30), (0.07, 0.28), (0.10, 0.04), (0.75, 0.04)], 6, WOOD_L)
    coat(x, -2.1, 1.66, tone, 8)
    k.turned((x, -2.1, 1.6), [(0, 0.06), (0.12, 0.09), (0.24, 0.04)], 6, GOLD)
for i in range(5):  # rolls of cloth
    k.line([(2.15 + 0.17 * i, -2.25 + 0.20 * i, 0.0, 0.11), (2.02 + 0.16 * i, -1.9 + 0.20 * i, 1.35, 0.11)], coats[(i + 2) % 7], 6)

# --- the tower of letters
k = thing("tower", 7).move((*PLACES["tower"], 0))
n = 12
wall, wall_l = rgb("#a59880"), rgb("#d8c8a4")
for i in range(11):  # courses of stone
    z, r = i * 0.48, 1.72 - 0.045 * i
    for j in range(n):
        a0, a1 = (j + 0.5 * (i % 2)) / n * math.tau, (j + 1 + 0.5 * (i % 2)) / n * math.tau
        g = 0.018
        p = lambda a_, z_, o=0.0: (math.cos(a_) * (r + o), math.sin(a_) * (r + o), z_)
        v = [p(a0 + g, z + 0.02), p(a1 - g, z + 0.02), p(a1 - g, z + 0.46), p(a0 + g, z + 0.46), p(a0 + 0.05, z + 0.06, 0.05), p(a1 - 0.05, z + 0.06, 0.05), p(a1 - 0.05, z + 0.42, 0.05), p(a0 + 0.05, z + 0.42, 0.05)]
        tone = mix(wall, wall_l, k.rng.uniform(0.1, 1.0)) * (0.8 if k.rng.random() < 0.12 else 1)
        k.put(v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], np.array([tone, tone * 0.8, tone * 0.9, tone * 1.15, tone * 0.9]))
k.turned((0, 0, 0), [(0, 1.66), (5.3, 1.18)], n, wall * 0.5)
k.turned((0, 0, -0.1), [(0, 2.0), (0.35, 1.95), (0.5, 1.75)], n, STONE_L * 0.75)
# a balcony with brackets
k.turned((0, 0, 2.95), [(0, 1.7), (0.10, 2.15), (0.22, 2.15)], n, WOOD_L)
for j in range(n):
    a_ = j / n * math.tau
    c_, s_ = math.cos(a_), math.sin(a_)
    k.line([(c_ * 1.5, s_ * 1.5, 2.35, 0.07), (c_ * 2.02, s_ * 2.02, 2.95, 0.07)], WOOD_L * 0.9, 4)
    k.box((c_ * 2.06, s_ * 2.06, 3.12), (0.10, 0.10, 0.62), WOOD_L * 1.1, 0.02, math.degrees(a_))
    b_ = (j + 1) / n * math.tau
    for z in (3.42, 3.70):
        k.line([(c_ * 2.06, s_ * 2.06, z, 0.04), (math.cos(b_) * 2.06, math.sin(b_) * 2.06, z, 0.04)], WOOD_L, 4)
for out, z, r in ((-70, 3.55, 1.38), (-150, 3.55, 1.38), (10, 3.55, 1.38), (90, 3.55, 1.38), (-38, 1.5, 1.58), (-140, 1.5, 1.58), (-90, 4.35, 1.30)):
    a_ = math.radians(out)
    k.window((math.cos(a_) * (r + 0.07), math.sin(a_) * (r + 0.07), z), out, 0.46, 0.66 if z < 4 else 0.5)
k.box((0, -1.68, 0), (0.95, 0.3, 1.7), BEAM * 1.3, 0.04)
k.box((0, -1.78, 0.05), (0.72, 0.2, 1.5), rgb("#2e6a70"), 0.03)
k.box((0.24, -1.9, 0.75), (0.07, 0.07, 0.09), GOLD)
k.box((0, -2.05, -0.05), (1.2, 0.55, 0.2), STONE_L * 0.9, 0.05)
k.box((-1.25, -1.75, 0.9), (0.52, 0.34, 0.46), rgb("#b23a3a"), 0.04, -30)  # a letter box with a letter in it
k.box((-1.33, -1.90, 1.12), (0.30, 0.05, 0.05), rgb("#2a1a20"), 0, -30)
k.box((-1.25, -1.75, 0.0), (0.12, 0.12, 0.9), WOOD_L, 0.02, -30)
k.box((-1.36, -1.96, 1.05), (0.24, 0.16, 0.14), CREAM, 0, -30, 0, 30)
# a roof of teal shingles
n2 = 14
for i in range(8):
    z0, z1 = 5.15 + i * 0.40, 5.15 + (i + 1) * 0.40 + 0.06
    r0, r1 = 1.95 * (1 - i / 8) ** 0.92 + 0.05, 1.95 * max(0, 1 - (i + 1.1) / 8) ** 0.92 + 0.02
    m = max(5, n2 - i)
    for j in range(m):
        a0, a1 = (j + 0.5 * (i % 2)) / m * math.tau, (j + 1 + 0.5 * (i % 2)) / m * math.tau
        p = lambda a_, r_, z_: (math.cos(a_) * r_, math.sin(a_) * r_, z_)
        tone = TEAL * k.rng.uniform(0.62, 1.0)
        k.put([p(a0 + 0.02, r0, z0), p(a1 - 0.02, r0, z0), p(a1, r1, z1), p(a0, r1, z1), p(a0 + 0.02, r0, z0 - 0.10), p(a1 - 0.02, r0, z0 - 0.10)], [(0, 1, 2, 3), (4, 5, 1, 0)], np.array([tone, tone * 1.35]))
k.turned((0, 0, 5.02), [(0, 1.2), (0.06, 1.92), (0.12, 1.92)], n2, BEAM)
k.turned((0, 0, 8.3), [(0, 0.10), (0.12, 0.18), (0.24, 0.07), (0.85, 0.01)], 6, GOLD)
def bird(x, y, z, turn, tone=rgb("#e8ecf4")):
    a_ = math.radians(turn)
    d = vec(math.cos(a_), math.sin(a_), 0)
    o = vec(x, y, z)
    k.line([(*(o - d * 0.30 + UP * 0.10), 0.03), (*(o - d * 0.12 + UP * 0.12), 0.10), (*(o + d * 0.08 + UP * 0.17), 0.12), (*(o + d * 0.18 + UP * 0.30), 0.07)], tone, 6, 1, False, 1.0, WHITE_)
    k.lump(o + d * 0.20 + UP * 0.34, 0.085, WHITE_)
    k.line([(*(o + d * 0.26 + UP * 0.33), 0.03), (*(o + d * 0.37 + UP * 0.31), 0.004)], GOLD, 4)
WHITE_ = vec(1, 1, 1)
bird(1.15, -0.9, 6.05, -60)
bird(-1.5, -0.95, 5.55, -140)
bird(0.6, -2.0, 3.76, -90)
bird(-0.5, -2.0, 3.76, -70)
bird(2.0, -0.45, 3.76, -20)
k.barrel((2.15, -1.05, 0), 0.9)
k.crate((2.05, 0.1, 0), 0.7, 20)
for i in range(7):  # letters
    k.box((2.05 + k.rng.uniform(-0.2, 0.2), 0.1 + k.rng.uniform(-0.2, 0.2), 0.70 + 0.035 * i), (0.34, 0.22, 0.03), CREAM, 0, k.rng.uniform(0, 180))

# --- the old tree
k = thing("tree", 8).move((*PLACES["tree"], 0))
bark, bark_l = rgb("#3e2a2c"), rgb("#8a6450")
for i in range(7):  # a twisted trunk
    a_ = i / 7 * math.tau
    line = []
    for t, r, w in ((0, 1.45, 0.16), (0.10, 0.85, 0.30), (0.30, 0.46, 0.34), (0.60, 0.32, 0.30), (1.0, 0.36, 0.24)):
        q = a_ + t * 1.5
        line.append((math.cos(q) * r + 0.35 * t ** 2, math.sin(q) * r, t * 3.0 - 0.05, w))
    k.line(line, bark, 5, 3, False, 1.0, bark_l)
for i, (a_, far, z) in enumerate(((0.2, 2.0, 4.3), (1.3, 1.9, 4.8), (2.5, 2.3, 4.2), (3.4, 2.1, 3.7), (4.4, 1.7, 4.5), (5.4, 2.2, 3.8))):
    c_, s_ = math.cos(a_), math.sin(a_)
    k.line([(0.3, 0, 2.6, 0.32), (0.3 + c_ * far * 0.4, s_ * far * 0.4, 3.0 + 0.1 * i, 0.22), (0.3 + c_ * far * 0.75, s_ * far * 0.75, z - 0.4, 0.15), (0.3 + c_ * far, s_ * far, z, 0.06)], bark * 1.1, 5, 3, False, 1.0, bark_l)
    k.leaves((0.3 + c_ * far * 0.95, s_ * far * 0.95, z + 0.45), (1.35, 1.25, 0.95), LEAF * 0.85, LEAF_L, 22, 0.36)
k.leaves((0.3, 0, 5.5), (1.9, 1.7, 1.2), LEAF * 0.9, LEAF_L * 1.05, 32, 0.34)
for j in range(20):  # a bed of stone around it
    b = j / 20 * math.tau
    k.box((math.cos(b) * 2.15, math.sin(b) * 2.15, -0.05), (0.40, 0.64, 0.46), k.near(mix(STONE, STONE_L, 0.55)), 0.05, math.degrees(b))
k.turned((0, 0, 0), [(0, 2.0), (0.22, 2.0)], 14, TURF)
for a_, z, d_ in ((0.9, 3.9, 0.9), (2.9, 3.7, 1.2), (4.9, 3.6, 0.8), (5.8, 3.4, 0.7)):
    k.lamp((0.3 + math.cos(a_) * 1.9, math.sin(a_) * 1.9, z - d_), 0.95, d_)
k.bench((0.3, -2.95, 0), 180)
k.bench((-2.75, -1.35, 0), 116)

# --- the arena: steps down to a round floor, a gate to the west
k = thing("arena", 9).move((*PLACES["arena"], 0))
GATE = 190
n = 40
for j in range(n):
    b = (j + 0.5) / n * 360
    off = abs((b - GATE + 180) % 360 - 180)
    q = math.radians(b)
    for r, h, w in ((4.15, 1.55, 0.60), (3.55, 1.05, 0.66), (2.95, 0.58, 0.62)):
        if off > 15:
            stairs = abs((b - 300 + 180) % 360 - 180) < 9 or abs((b - 75 + 180) % 360 - 180) < 9
            h = h * (0.84 if stairs else 1)
            k.box((math.cos(q) * r, math.sin(q) * r, -0.05), (w, math.tau * r / n * 0.97, h), k.near(mix(STONE, STONE_L, 0.35 + 0.1 * (r < 4)), 0.10), 0.05, b, 0, 0, False, mix(STONE, STONE_L, 0.85) * (1.12 if stairs else 1))
floor = [(0, 0)] + [(math.cos(a_) * 1.05, math.sin(a_) * 1.05) for a_ in np.arange(6) * math.tau / 6] + [(math.cos(a_) * 2.05, math.sin(a_) * 2.05) for a_ in np.arange(12) * math.tau / 12 + 0.2]
edge_ = [(math.cos(a_) * 3.1, math.sin(a_) * 3.1) for a_ in np.arange(16) * math.tau / 16]
for i, poly in enumerate(cells(floor + edge_, len(floor), 1.3, 0.07)):
    k.poly(poly, -0.02, 0.07, k.near(SAND_L if i else GOLD * 0.9, 0.08), 0.06)
k.turned((0, 0, -0.03), [(0, 2.8), (0.05, 2.8)], 20, STONE)
for s in (-1, 1):  # the gate
    b = math.radians(GATE + s * 19)
    x, y = math.cos(b) * 4.2, math.sin(b) * 4.2
    k.box((x, y, 0), (0.75, 0.75, 2.3), mix(STONE, STONE_L, 0.55), 0.07, GATE)
    k.box((x, y, 2.25), (0.95, 0.95, 0.25), STONE_L, 0.06, GATE)
mid = vec(math.cos(math.radians(GATE)) * 4.2, math.sin(math.radians(GATE)) * 4.2, 0)
side = vec(-math.sin(math.radians(GATE)), math.cos(math.radians(GATE)), 0)
for j in range(9):
    b = (j + 0.5) / 9 * math.pi
    p = mid + side * math.cos(b) * 1.36 + UP * (2.45 + math.sin(b) * 0.85)
    v = Kit.tilted(np.array([(x_, y_, z_) for z_ in (-0.24, 0.24) for x_, y_ in ((-0.34, -0.22), (0.34, -0.22), (0.34, 0.22), (-0.34, 0.22))], F), 0, -(90 - math.degrees(b)) if True else 0, GATE)
    k.put(v + p, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], k.near(mix(STONE, STONE_L, 0.65)))
k.put([mid + UP * 3.62 + vec(-0.4, 0, 0) + side * x_ + UP * z_ for x_, z_ in ((0, 0.42), (0.26, 0), (0, -0.42), (-0.26, 0))], [(0, 1, 2, 3)], LIGHT, True)
for b, tone in ((8, RED), (150, rgb("#3a6ab0")), (118, GOLD), (328, VIOLET)):  # banners
    q = math.radians(b)
    x, y = math.cos(q) * 4.45, math.sin(q) * 4.45
    k.box((x, y, 0), (0.15, 0.15, 4.2), WOOD_L, 0.03)
    k.line([(x - 0.62, y - 0.02, 4.05, 0.05), (x + 0.62, y - 0.02, 4.05, 0.05)], GOLD, 4)
    for j in range(4):
        x0, x1 = x - 0.5 + j * 0.25, x - 0.25 + j * 0.25
        o = 0.06 * (-1) ** j
        long = 1.75 if j in (1, 2) else 1.45
        low_ = 1.45 if j in (1, 2) else 1.75
        z0, z1 = (1.45, 1.80) if j == 0 else (1.80, 1.80) if j in (1,) else (1.80, 1.45)
        k.put([(x0, y - 0.10 + o, 4.0), (x1, y - 0.10 - o, 4.0), (x1, y - 0.10 - o, 4.0 - z1), (x0, y - 0.10 + o, 4.0 - z0)], [(0, 1, 2, 3)], tone * (1.05 if j % 2 else 0.88))
        k.put([(x0, y - 0.07 + o, 4.0), (x1, y - 0.07 - o, 4.0), (x1, y - 0.07 - o, 4.0 - z1), (x0, y - 0.07 + o, 4.0 - z0)], [(3, 2, 1, 0)], tone * 0.7)
    k.put([(x + a_, y - 0.18, 3.2 + b_) for a_, b_ in ((0, 0.28), (0.18, 0), (0, -0.28), (-0.18, 0))], [(0, 1, 2, 3)], CREAM)
k.string((-3.9, 2.3, 4.1), (-1.5, 4.25, 4.1), 0.5)
k.string((-1.5, 4.25, 4.1), (2.1, 4.0, 4.1), 0.6)

# --- the dock: a wooden deck, a bell, a ramp into the mist
k = thing("dock", 10).move((*dock, 0))
for i in range(13):
    x = -DECK[0] + (i + 0.5) * 2 * DECK[0] / 13
    k.box((x, k.rng.uniform(-0.05, 0.05), -0.20), (2 * DECK[0] / 13 - 0.04, 2 * DECK[1], 0.24), k.near(WOOD_L, 0.16), 0.025)
for y in (-2.3, 0, 2.3):
    k.box((0, y, -0.48), (2 * DECK[0] + 0.3, 0.3, 0.30), WOOD, 0.04)
for x in (-2.7, 2.7):
    for y in (-2.4, 2.2):
        k.box((x, y, -9), (0.40, 0.40, 9), WOOD * 1.1, 0.05)
        k.line([(x, y, -4.2, 0.12), (x - np.sign(x) * 2.2, y, -0.6, 0.12)], WOOD * 1.1, 4)
rail = [(-DECK[0], 2.5), (-DECK[0], 0), (-DECK[0], -DECK[1]), (-0.9, -DECK[1]), (1.1, -DECK[1]), (DECK[0], -DECK[1]), (DECK[0], -0.2), (DECK[0], 2.5)]
for i, (x, y) in enumerate(rail):
    k.box((x * 0.97, y * 0.97, 0), (0.22, 0.22, 1.05), WOOD_L, 0.03, 5 * i)
    k.turned((x * 0.97, y * 0.97, 1.05), [(0, 0.13), (0.08, 0.16), (0.18, 0.05)], 6, GOLD * 0.8)
for a_, b_ in zip(rail[:-1], rail[1:]):
    if a_[0] == -0.9:
        continue  # here the ramp goes down
    p, q = vec(a_[0] * 0.97, a_[1] * 0.97, 0.88), vec(b_[0] * 0.97, b_[1] * 0.97, 0.88)
    k.line([(*(p + (q - p) * t - UP * 0.25 * math.sin(t * math.pi)), 0.045) for t in (0, 0.25, 0.5, 0.75, 1)], rgb("#b89a68"), 4)
for i in range(22):  # the ramp
    k.box((0.1, -DECK[1] - 0.25 - i * 0.50, -0.30 - i * 0.30), (1.9, 0.44, 0.14), k.near(WOOD_L, 0.18), 0.02, k.rng.uniform(-2, 2), 0, 30)
    if i % 4 == 0:
        for x in (-0.95, 1.15):
            k.box((x, -DECK[1] - 0.25 - i * 0.50, -0.35 - i * 0.30), (0.14, 0.14, 1.15), WOOD_L * 1.1, 0.02)
for x in (-0.95, 1.15):
    k.line([(x, -DECK[1], 0.85, 0.04), (x, -DECK[1] - 10.5, -5.5, 0.04)], rgb("#b89a68"), 4)
    k.line([(x, -DECK[1], -0.35, 0.10), (x, -DECK[1] - 11, -6.9, 0.10)], WOOD, 4)
k.move((15.3, -13.4, 0))  # the frame of the bell; the bell swings in the game
for s in (-0.72, 0.72):
    k.box((s, 0, 0), (0.26, 0.30, 2.9), WOOD_L * 1.1, 0.04, 0, -3 * np.sign(s))
    k.line([(s * 1.05, 0.75, 0, 0.09), (s, 0, 1.3, 0.08)], WOOD_L, 4)
k.box((0, 0, 2.8), (2.1, 0.34, 0.28), WOOD_L * 1.2, 0.05)
k.box((0, 0, 3.05), (1.3, 0.26, 0.2), RED * 0.9, 0.05)
k.move((11.2, -16.9, 0))  # a winch
for s in (-0.42, 0.42):
    k.box((s, 0, 0), (0.14, 0.55, 0.75), WOOD_L, 0.03)
k.line([(-0.42, 0, 0.55, 0.24), (0.42, 0, 0.55, 0.24)], rgb("#b89a68"), 9)
for j in range(5):
    k.take(__import__("planes_kit").hoop("", (-0.30 + j * 0.15, 0, 0.55), (1, 0, 0), 0.25, 0.035, 9, 4, rgb("#d0b480")))
k.line([(0.42, 0, 0.55, 0.05), (0.66, 0, 0.55, 0.05), (0.66, 0.0, 0.95, 0.05), (0.85, 0, 0.95, 0.05)], GOLD * 0.7, 5)
bell = thing("bell", 12)
bell.turned((0, 0, 0), [(-1.00, 0.50), (-0.94, 0.52), (-0.86, 0.44), (-0.60, 0.34), (-0.32, 0.29), (-0.18, 0.20), (-0.12, 0.06), (0, 0.05)], 12, rgb("#e0aa48"))
bell.turned((0, 0, 0), [(-1.12, 0.09), (-1.02, 0.12), (-0.92, 0.05), (-0.5, 0.03)], 6, GOLD * 0.6)

# --- homes
roofs = [rgb("#8a3440"), rgb("#b08a3c"), rgb("#9a3b3e"), rgb("#4a5688"), rgb("#6a4634"), rgb("#b0623a")]
walls = [PLASTER, rgb("#d8b868"), PLASTER * 1.05, rgb("#c8c4c8"), PLASTER * 0.95, rgb("#dcc48c")]
for i, (x, y, turn) in enumerate(PLAN["HOUSES"]):
    k = thing("house_%d" % i, 50 + i).move((x, -y, 0), -turn, 1.0)
    wide, deep, wall, high = [(3.0, 2.6, 2.0, 4.1), (2.9, 2.5, 1.9, 3.7), (2.8, 2.6, 2.4, 4.5), (2.7, 2.6, 2.3, 4.6), (3.3, 2.6, 1.9, 3.8), (2.8, 2.5, 2.3, 4.3)][i]
    k.house(wide, deep, wall, high, roofs[i], -1 if i % 2 else 1, 1 if i % 3 else -1, walls[i])
    if i != 4:  # a garden
        for s in (-1, 1):
            gx = s * wide * 0.30 * (-1 if i % 2 else 1)
            if s < 0:
                k.box((gx, -deep / 2 - 1.0, -0.05), (1.15, 0.85, 0.24), WOOD_L, 0.03, 0, 0, 0, False, rgb("#4a3038"))
                for j in range(8):
                    k.lump((gx - 0.42 + (j % 4) * 0.28, -deep / 2 - 1.2 + (j // 4) * 0.38, 0.28), (0.13, 0.13, 0.14), k.near([TURF_L, rgb("#58b070"), rgb("#f0a04a"), rgb("#c89aff")][(j + i) % 4], 0.15))

# --- lamps, strings of lights, small things
props = [thing("props_l", 13), thing("props_r", 14), thing("props_b", 15)]
def prop(x, y):
    return props[2 if y > 5.5 else 0 if x < 0 else 1]
LAMP_TURNS = [200, 340, 20, 160, 30, 200, 190, 0, 160, 20, 250, 60]
for (x, y), turn in zip(LAMPS, LAMP_TURNS):
    prop(x, y).post((x, y), turn)
k = props[2]
def mast(x, y, high=4.3):
    q = prop(x, y)
    q.box((x, y, 0), (0.42, 0.42, 0.3), STONE_L * 0.8, 0.05)
    q.box((x, y, 0.2), (0.17, 0.17, high), WOOD_L, 0.03)
    q.turned((x, y, high + 0.15), [(0, 0.12), (0.1, 0.15), (0.22, 0.04)], 5, GOLD)
masts = [(-10.9, 5.9), (-5.6, 12.9), (-3.0, 14.2), (2.7, 14.1), (6.6, 12.3), (11.6, 12.4), (-16.6, 9.0), (-4.6, 7.2), (4.2, 7.4)]
masts = [(-11.2, 7.0), (-4.9, 7.0), (4.6, 7.0), (12.2, 8.2)]
for m in masts:
    mast(*m)
for a_, b_ in zip(masts[:-1], masts[1:]):
    prop((a_[0] + b_[0]) / 2, 6).string((*a_, 4.4), (*b_, 4.4), 0.9, 0.9, 1.1, (LIGHT, LIGHT, rgb("#ff9a6a"), LIGHT, rgb("#8ae8e0")))
mast(-4.6, -6.9, 3.6)
mast(4.6, -6.9, 3.6)
prop(0, -6.9).string((-4.6, -6.9, 3.7), (4.6, -6.9, 3.7), 0.7)
for x, y in ((-9.4, -5.0), (-9.0, -5.9), (8.9, -4.9), (19.6, 6.4), (18.9, 6.9), (-11.2, 10.3), (10.0, 12.6), (16.8, -10.9), (-3.1, -8.2)):
    prop(x, y).barrel((x, y, 0), rng.uniform(0.85, 1.05))
for x, y, s, t in ((-8.4, -5.3, 0.65, 20), (-19.9, 1.2, 0.8, 10), (-19.6, 2.1, 0.6, 40), (19.9, -2.6, 0.75, 30), (11.1, 13.2, 0.7, 12), (11.3, 13.2, 0.55, 50), (-16.4, -5.2, 0.7, 25), (4.1, -12.9, 0.7, 15)):
    prop(x, y).crate((x, y, 0.0), s, t)
for x, y, s in ((-10.9, 3.8, 1.0), (-8.9, 1.6, 0.8), (-8.6, -2.3, 0.9), (8.7, 4.1, 0.9), (8.9, -2.6, 0.8), (-18.0, -4.6, 1.2), (-16.9, 6.6, 1.0), (-20.6, -2.8, 1.1), (18.9, -4.6, 1.1), (19.9, 1.2, 1.2), (20.6, -0.9, 0.9), (12.6, -5.3, 0.9), (16.4, 11.2, 1.1), (13.9, 12.0, 0.8), (-15.9, 10.2, 1.0), (2.2, -15.0, 0.8), (-5.4, 13.6, 1.0), (8.2, 12.9, 0.9), (-6.6, 13.9, 0.7), (-20.9, -5.9, 0.9), (16.2, -12.2, 1.0), (-7.6, -8.9, 0.7), (4.2, -14.6, 0.7), (-14.9, 7.9, 0.8)):
    violet = (int(x * 7) % 4 == 0)
    prop(x, y).leaves((x, y, 0.35 * s), (0.85 * s, 0.75 * s, 0.6 * s), PLUM * 0.8 if violet else LEAF * 0.8, PLUM_L if violet else LEAF_L * 0.9, 13, 0.42)
for x, y, h, violet in ((13.2, 11.6, 3.0, False), (-18.4, 9.3, 2.9, True), (19.6, -7.9 + 1.0, 2.7, True), (-21.0, -6.4, 2.6, False), (-17.4, -9.9, 2.4, True), (9.9, -13.3, 2.4, True)):
    q = prop(x, y)
    for i in range(3):
        b = i * 2.1
        q.line([(x + math.cos(b) * 0.3, y + math.sin(b) * 0.3, -0.05, 0.16), (x + math.cos(b + 0.8) * 0.13, y + math.sin(b + 0.8) * 0.13, h * 0.5, 0.15), (x + math.cos(b + 1.6) * 0.4, y + math.sin(b + 1.6) * 0.4, h, 0.07)], rgb("#3e2a2c"), 5, 2, False, 1, rgb("#8a6450"))
    q.leaves((x, y, h + 0.5), (1.5, 1.4, 1.1), (PLUM if violet else LEAF) * 0.85, PLUM_L if violet else LEAF_L, 24, 0.36)
for b in (22.5, 67.5, 112.5, 157.5):  # benches look at the fire
    q = math.radians(b)
    prop(math.cos(q) * 5.9, 6).bench((math.cos(q) * 6.05, math.sin(q) * 6.05, 0.05), b - 90)
for (x, y), tone in zip(TERRACES, ("#ff7a3a", "#4aa8ff", "#7ad06a", "#a8f0e4", "#ffe08a", "#b06aff")):  # a crystal marks whose district it will be
    q, tone = ground(x, y), rgb(tone)
    q.turned((x, y, 0.03), [(0, 0.78), (0.14, 0.74), (0.20, 0.60), (0.34, 0.52)], 8, STONE_L * 0.9)
    for i in range(4):
        b = i * 1.7
        q.crystal((x + math.cos(b) * 0.20 * (i > 0), y + math.sin(b) * 0.20 * (i > 0), 0.3), (1.15, 0.62, 0.5, 0.72)[i], 0.16 if i else 0.20, tone * 0.45, np.minimum(1, tone * 1.1), True, 16 * (i > 0), math.degrees(b))

# --- the fire; its flames move in the game
k = thing("fire", 16)
k.turned((0, 0, 0.03), [(0, 1.35), (0.16, 1.28)], 10, STONE_L * 0.8)
for i in range(4):
    b = math.radians(45 + i * 90)
    k.line([(math.cos(b) * 1.15, math.sin(b) * 1.15, 0.12, 0.16), (math.cos(b) * 1.05, math.sin(b) * 1.05, 0.45, 0.13), (math.cos(b) * 0.85, math.sin(b) * 0.85, 0.66, 0.14)], GOLD * 0.8, 5)
brass = rgb("#b5803a")
k.turned((0, 0, 0.35), [(0, 0.55), (0.18, 0.95), (0.42, 1.22), (0.58, 1.30, GOLD * 1.15), (0.68, 1.38, GOLD * 1.2), (0.74, 1.36, brass), (0.70, 1.20, brass * 0.6), (0.52, 1.05, rgb("#40202a"))], 14, brass)
for i in range(14):
    b = (i + 0.5) / 14 * math.tau
    k.lump((math.cos(b) * 1.26, math.sin(b) * 1.26, 0.80), 0.075, GOLD * 1.2)
for i in range(7):
    b = i * 0.9
    k.line([(math.cos(b) * 0.95, math.sin(b) * 0.95, 0.92, 0.12), (-math.cos(b) * 0.25, -math.sin(b) * 0.25, 1.32, 0.10)], WOOD, 5, 1, False, 1, rgb("#8a3a20"))
k.turned((0, 0, 0.9), [(0, 0.95), (0.10, 0.5)], 9, rgb("#ff8a2a"), True)
for i in range(7):
    k = thing("flame_%d" % i, 20 + i)
    b, r, high, fat = i * 2.4, 0.0 if i == 0 else 0.48, (3.3, 2.2, 1.8, 2.4, 1.7, 2.1, 1.6)[i], (0.50, 0.34, 0.30, 0.36, 0.28, 0.33, 0.27)[i]
    line = [(math.sin(t * 5 + i) * 0.16 * t, math.cos(t * 4 + i * 2) * 0.16 * t, t * high, fat * w) for t, w in ((0, 0.6), (0.14, 0.95), (0.34, 1.0), (0.58, 0.62), (0.80, 0.28), (1.0, 0.01))]
    v, f, t = __import__("planes_kit").rope(line, 6)
    k.put(v, f, np.where(t[:, None] < 0.45, mix(rgb("#ffd25a"), rgb("#ff9a22"), (t / 0.45)[:, None]), mix(rgb("#ff8a1e"), rgb("#e8400e"), ((t - 0.45) / 0.55)[:, None])), True)
FLAMES = {"flame_%d" % i: (math.cos(i * 2.4) * (0.48 if i else 0), math.sin(i * 2.4) * (0.48 if i else 0), 0.95) for i in range(7)}

# --- the neck and the head of the one who carries all this
S = 1.55
NECK, HEAD = vec(25.0, 7.2, -1.0), vec(36.0, 13.0, 3.2)
k = thing("neck", 17)
way = HEAD - NECK
s_ = unit(np.cross(UP, unit(way)))
stone_limb(k, [(*(NECK + way * q + UP * 1.1 * math.sin(q * math.pi)), 4.9 - 2.4 * q) for q in (-0.10, 0.2, 0.5, 0.8, 1.04)], 7, 9, 9)
for i in range(16):
    t = rng.uniform(0, 0.9)
    c_ = NECK + way * t + UP * (1.1 * math.sin(t * math.pi) + (4.6 - 2.2 * t) * 1.02)
    k.lump(c_ + s_ * rng.uniform(-1.3, 1.3), (rng.uniform(0.6, 1.1), rng.uniform(0.5, 0.9), 0.35), k.near(TURF_L, 0.2))
k = thing("head", 18)
roots = beast_head(k, S, HEAD)
LANTERNS = []
for s, root in zip((1, -1), roots):
    LANTERNS += antler(k, s, S * 0.92, True, True, root, 6, 1.5)

joints = {"bell": (15.3, -13.4, 2.78), "neck": tuple(NECK), "head": tuple(HEAD), **FLAMES}
things["bell"].pieces = [type(p)(p.part, p.v + vec(15.3, -13.4, 2.78), p.f, p.c, p.glow) for p in things["bell"].pieces]
for name, place in FLAMES.items():
    things[name].pieces = [type(p)(p.part, p.v + vec(*place), p.f, p.c, p.glow) for p in things[name].pieces]
save(things, OUT, joints, {"head": "neck"})
