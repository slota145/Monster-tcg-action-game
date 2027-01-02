"""The colossus seen from afar, for the menu: assets/models/colossus.glb, drawn after art/koncepty/kolos.jpg.
Usage: blender -b --factory-startup -P tools/blender/make_colossus.py
Forward is +X, up is +Z (Godot: +X, +Y). The moving parts are separate objects with the origin at their joint;
src/world/colossus.gd turns them by name. The town on its back is the one of make_hub.py told in few words."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planes_kit import Rock, fit, hew
from sculpt import F, mix, rgb, unit, vec
from town_kit import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "models", "colossus.glb")
JOINTS = {"body": (0, 0, 13), "market": (0, 0, 13), "neck": (9, 0, 13.6), "head": (17.2, 0, 19.2), "tail": (-9.5, 0, 13.6)}
PARENTS = {"market": "body", "neck": "body", "head": "neck", "tail": "body"}
LEGS = (7.0, 0.0, -7.0)
MOSS, MOSS_L = rgb("#27504a"), rgb("#4f9a78")
things = {}


def thing(name, seed=1):
    things[name] = Kit(seed)
    return things[name]


def roots(k, points, seed, n=3):
    """Old roots and hanging moss."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        o = rng.uniform(-0.35, 0.35, 3)
        k.line([(*(vec(*p[:3]) + o), p[3] * rng.uniform(0.7, 1.1)) for p in points], rgb("#3a2c34"), 4, 2, False, 1.0, rgb("#6a5250"))


def hanging(k, at, n, long, seed, spread=(1.0, 0.6)):
    rng = np.random.default_rng(seed)
    for i in range(n):
        p = vec(*at) + vec(rng.uniform(-1, 1) * spread[0], rng.uniform(-1, 1) * spread[1], rng.uniform(-0.2, 0.2))
        q = long * rng.uniform(0.5, 1.1)
        k.line([(*p, 0.16), (*(p - UP * q * 0.4), 0.22), (*(p - UP * q), 0.01)], MOSS * 1.1, 4, 1, False, 0.5, rgb("#7ab86a"))


# --- the body: an egg of blocks
k = thing("body", 2)
C, R = vec(-0.2, 0, 12.6), vec(11.2, 5.4, 4.3)
rocks, rng = [], np.random.default_rng(4)
n = 120
for i in range(n):
    t = 1 - 2 * (i + 0.5) / n  # along the body, so that the ends are not crowded
    q = i * 2.39996
    o = vec(t, math.cos(q) * math.sqrt(1 - t * t), math.sin(q) * math.sqrt(1 - t * t))
    p = C + o * R
    if p[2] > 16.2:
        continue
    out = unit(o / R)
    d = unit(vec(1, 0, 0) - out * float(out[0])) if abs(out[0]) < 0.95 else vec(0, 0, 1)
    rocks.append(Rock("x", p - out * 0.35, (0.95, 1.65 * rng.uniform(0.85, 1.2), 1.45 * rng.uniform(0.85, 1.2)), 300 + i, 1.4, [out, d, np.cross(out, d)], rng.uniform(0.85, 1.1)))
fit(rocks, 0.20)
k.blocks(rocks, ROCK, ROCK_L, 0.10)
v, f = [], []
for i in range(13):
    a = -math.pi / 2 + math.pi * i / 12
    for j in range(16):
        b = j / 16 * math.tau
        v.append(C + vec(math.sin(a), math.cos(a) * math.cos(b), math.cos(a) * math.sin(b)) * (R - 0.15))
for i in range(12):
    for j in range(16):
        f.append((16 * i + j, 16 * i + (j + 1) % 16, 16 * i + 16 + (j + 1) % 16, 16 * i + 16 + j))
lit = [math.sin(i * 1.3) + math.sin(i * 0.41 + 2) > 0.45 for i in range(len(f))]
k.put(v, [one for one, q in zip(f, lit) if q], CRACK, True)
k.put(v, [one for one, q in zip(f, lit) if not q], rgb("#17142c"))
for x in (-8, -4.5, -1, 3, 6.5):
    hanging(k, (x, -5.6, 13.4), 5, 2.2, int(x * 3 + 90), (1.4, 0.2))

# --- the town
k = thing("market", 3)
WIDE = (13.2, 8.2)
def deck(z, half, mid, seed, foot=1.3, stones=True, turf=True):
    """A terrace: an oval of turf with a wall of blocks around it."""
    rng = np.random.default_rng(seed)
    n = int(math.tau * (half[0] + half[1]) / 2 / 1.25)
    for i in range(n):
        b = (i + rng.uniform(-0.1, 0.1)) / n * math.tau
        x, y = mid[0] + math.cos(b) * half[0], mid[1] + math.sin(b) * half[1]
        turn = math.degrees(math.atan2(math.sin(b) * half[0], math.cos(b) * half[1]))
        k.box((x, y, z - foot), (0.95, math.tau * math.hypot(math.sin(b) * half[0], math.cos(b) * half[1]) / n * 0.97, foot + rng.uniform(0.12, 0.34)), k.near(mix(ROCK_L, STONE_L, 0.35), 0.12), 0.10, turn)
    v = [(mid[0], mid[1], z + 0.05)] + [(mid[0] + math.cos(b) * half[0], mid[1] + math.sin(b) * half[1], z) for b in np.arange(28) / 28 * math.tau]
    k.put(v, [(0, 1 + i, 1 + (i + 1) % 28) for i in range(28)], np.array([mix(TURF, TURF_L, rng.uniform(0.1, 0.6)) for _ in range(28)]))
deck(16.7, WIDE, (-0.3, 0), 1, 1.7)
deck(18.3, (8.6, 4.3), (-1.2, 3.0), 2, 1.9)
deck(20.1, (4.4, 2.7), (-2.6, 4.0), 3, 2.1)
for b, r in ((-95, 2.6), (-40, 2.6), (-140, 2.6), (22, 2.4)):  # the empty terraces
    q = math.radians(b)
    x, y = math.cos(q) * WIDE[0], math.sin(q) * WIDE[1]
    k.turned((x, y, 14.6), [(0, 0.8), (1.3, r * 0.85), (1.9, r), (2.1, r)], 12, mix(ROCK_L, STONE, 0.5))
    k.turned((x, y, 16.68), [(0, r * 0.9), (0.06, r * 0.9)], 12, PAVE_L)
ROOFS = [rgb(q) for q in ("#8a3440", "#b08a3c", "#3a7a8a", "#4a5688", "#b0623a", "#7a3a5a")]
def home(x, y, z, turn, i, big=0.52):
    k.move((x, y, z), turn, big)
    k.house(2.9, 2.5, 2.0 + 0.3 * (i % 2), 4.2 + 0.25 * (i % 3), ROOFS[i % 6], -1 if i % 2 else 1, 1 if i % 3 else 0, PLASTER * (0.95 + 0.05 * (i % 3)), False, 5)
    k.move()
for i, (x, y, z, turn) in enumerate(((-9.6, -2.6, 16.7, 12), (-7.2, -4.4, 16.7, -6), (-4.6, -5.3, 16.7, 4), (2.4, -5.6, 16.7, -4), (8.9, -2.6, 16.7, -14), (10.2, 0.6, 16.7, -30), (-10.6, 0.8, 16.7, 30),
                                     (-7.2, 1.4, 18.3, 10), (-4.4, 0.6, 18.3, -4), (5.0, 1.6, 18.3, -8), (3.2, 4.2, 18.3, 6), (-4.6, 3.2, 20.1, 8), (-0.9, 3.4, 20.1, -10))):
    home(x, y, z, turn, i)
def tree(x, y, z, high, violet, big=1.0):
    k.line([(x, y, z, 0.28 * big), (x + 0.15, y, z + high * 0.5, 0.20 * big), (x - 0.1, y, z + high, 0.12 * big)], rgb("#4a3034"), 5)
    k.leaves((x, y, z + high + 0.5 * big), (1.5 * big, 1.3 * big, 1.05 * big), (PLUM if violet else LEAF), (PLUM_L if violet else LEAF_L), 15, 0.42)
for one in ((11.4, -1.6, 16.7, 1.7, True, 0.9), (-12.0, -1.0, 16.7, 1.7, True, 0.95), (6.6, -4.6, 16.7, 1.4, False, 0.8), (6.7, 3.3, 18.3, 1.9, False, 1.15), (-9.0, 3.2, 18.3, 1.8, True, 1.0), (-6.4, 4.8, 20.1, 1.9, False, 1.15), (9.6, 4.0, 16.7, 2.2, False, 1.1)):
    tree(*one)
# the tower of letters, higher than everything
k.turned((-2.5, 4.9, 20.1), [(0, 1.05), (3.2, 0.82), (3.3, 1.15), (3.6, 1.15)], 9, rgb("#b8a888"))
k.turned((-2.5, 4.9, 23.7), [(0, 0.80), (1.1, 0.78)], 9, rgb("#c8b890"))
k.turned((-2.5, 4.9, 24.7), [(0, 1.20), (1.0, 0.72), (2.2, 0.36), (3.6, 0.02)], 9, TEAL * 0.9)
for z, r in ((21.2, 0.98), (24.0, 0.79)):
    for a in (-60, -120):
        q = math.radians(a)
        k.window((-2.5 + math.cos(q) * r, 4.9 + math.sin(q) * r, z), a, 0.34, 0.52)
# the market: a striped stall, a violet tent, small awnings; a fire in the middle
for x, y, tone, tone2 in ((-1.6, -4.4, RED, CREAM), (5.2, -3.4, TEAL, CREAM), (-2.2, -6.5, GOLD * 1.1, CREAM), (8.0, -5.0, rgb("#d07a3a"), CREAM)):
    for sx in (-0.8, 0.8):
        for sy, h in ((-0.5, 1.1), (0.5, 1.45)):
            k.box((x + sx, y + sy, 16.7), (0.1, 0.1, h), WOOD_L)
    for i in range(6):
        x0 = x - 1.0 + i / 3
        k.put([(x0, y - 0.75, 17.72), (x0 + 1 / 3, y - 0.75, 17.72), (x0 + 1 / 3, y + 0.6, 18.25), (x0, y + 0.6, 18.25), (x0, y - 0.75, 17.55), (x0 + 1 / 3, y - 0.75, 17.55)], [(0, 1, 2, 3), (4, 5, 1, 0)], tone if i % 2 else tone2)
    k.box((x, y - 0.35, 16.7), (1.7, 0.45, 0.45), WOOD_L, 0.03)
    k.put([(x - 0.7, y + 0.35, 17.0), (x + 0.7, y + 0.35, 17.0), (x + 0.7, y + 0.35, 17.6), (x - 0.7, y + 0.35, 17.6)], [(0, 1, 2, 3)], WARM, True)
for i in range(8):
    a, b = i / 8 * math.tau, (i + 1) / 8 * math.tau
    p = lambda q, r, z: (1.0 + math.cos(q) * r, -2.6 + math.sin(q) * r, z)
    tone = VIOLET if i % 2 else rgb("#a06ad0")
    k.put([p(a, 0.95, 16.7), p(b, 0.95, 16.7), p(b, 0.9, 17.7), p(a, 0.9, 17.7), p(a, 1.25, 17.6), p(b, 1.25, 17.6), (1.0, -2.6, 19.5)], [(0, 1, 2, 3), (4, 5, 6)], np.array([tone * 0.8, tone]))
for i in range(4):
    a = i * 1.7
    k.line([(3.2 + math.cos(a) * 0.12, -3.0 + math.sin(a) * 0.12, 16.9, 0.22), (3.2 + math.cos(a) * 0.15, -3.0, 17.3, 0.16), (3.2, -3.0 + math.sin(a) * 0.1, 17.8 + 0.1 * i, 0.01)], rgb("#ff9a2a"), 5, 1, True)
# stairs between the levels, strings of lights
for (x0, y0, z0), (x1, y1, z1), n in (((0.6, -2.0, 16.7), (-0.2, -0.3, 18.3), 8), ((-2.0, 0.6, 18.3), (-2.4, 2.2, 20.1), 9), ((7.6, 0.2, 16.7), (6.6, 1.4, 18.3), 8)):
    for i in range(n):
        t = (i + 0.5) / n
        k.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 - 0.4), (1.0, 0.34, 0.4 + (z1 - z0) * (i + 1) / n), STONE_L * (0.9 + 0.1 * (i % 2)), 0, 0)
for a, b in (((-9.0, -5.0, 18.6), (-3.6, -6.6, 18.5)), ((-3.6, -6.6, 18.5), (4.0, -6.4, 18.6)), ((4.0, -6.4, 18.6), (9.6, -4.6, 18.7)), ((-7.5, -0.6, 20.4), (-1.2, -0.9, 20.3)), ((-1.2, -0.9, 20.3), (6.0, 0.2, 20.4)), ((-5.6, 2.2, 22.3), (0.6, 2.2, 22.2))):
    k.string(a, b, 0.5, 0.8, 1.5, (LIGHT, LIGHT, rgb("#ff9a6a")))
    k.box((*a[:2], a[2] - 2.1), (0.12, 0.12, 2.2), WOOD_L)
for i in range(46):  # bushes
    b = k.rng.uniform(0, math.tau)
    r = k.rng.uniform(0.80, 0.96)
    x, y = math.cos(b) * WIDE[0] * r, math.sin(b) * WIDE[1] * r
    if not (-3.8 < x < -1.6 and y < 0):
        k.leaves((x, y, 16.95), (0.55, 0.5, 0.42), LEAF * 0.9, LEAF_L * 0.9, 3, 0.8)
# a spring that falls from the edge to the ground
W = -1.0
k.put([(W - 0.5, -5.2, 16.84), (W + 0.5, -5.0, 16.84), (W + 0.75, -8.75, 16.98), (W - 0.75, -8.75, 16.98)], [(0, 1, 2, 3)], rgb("#8ad0ff"), False, "water")
rows = [(16.98, 8.75, 0.75), (16.5, 9.25, 0.78), (15.0, 9.5, 0.72), (11.0, 9.65, 0.74), (6.0, 9.75, 0.85), (1.5, 9.8, 1.05), (-0.6, 9.8, 1.3)]
for lift in (0, 0.16):
    v = [(W + s * w * 0.72 * (1 - lift), -y - lift, z) for z, y, w in rows for s in (-1, -0.33, 0.33, 1)]
    k.put(v, [(4 * i + j, 4 * i + j + 1, 4 * i + 5 + j, 4 * i + 4 + j) for i in range(len(rows) - 1) for j in range(3)], rgb("#8ad0ff"), False, "water")

# --- six legs like pillars
for i, x in enumerate(LEGS):
    for side, s in (("l", 1), ("r", -1)):
        name = "%d%s" % (i, side)
        hip, knee = vec(x, s * 3.7, 13.0), vec(x + 0.5, s * 6.3, 7.4)
        JOINTS["leg_" + name], JOINTS["shin_" + name] = tuple(hip), tuple(knee)
        PARENTS["shin_" + name] = "leg_" + name
        k = thing("leg_" + name, 20 + i)
        stone_limb(k, [(x - 0.1, s * 4.9, 15.2, 2.0), (x + 0.1, s * 5.9, 12.6, 2.75), (x + 0.3, s * 6.3, 10.0, 2.35), (x + 0.5, s * 6.3, 7.6, 1.55)], 4, 8, 31 + 2 * i + (s > 0), 1.0, 0.32, 1.05)
        for j in range(5):
            k.lump((x + k.rng.uniform(-1.6, 1.6), s * (5.6 + k.rng.uniform(0, 1.2)), 14.8 + k.rng.uniform(-0.3, 0.3)), (1.0, 0.8, 0.45), k.near(mix(MOSS, MOSS_L, 0.5), 0.2))
        roots(k, [(x - 1.6, s * 7.6, 13.6, 0.16), (x - 0.9, s * 8.6, 11.4, 0.14), (x + 0.6, s * 8.5, 9.2, 0.11), (x + 0.2, s * 7.8, 7.6, 0.05)], 40 + i, 2)
        hanging(k, (x, s * 8.3, 11.8), 4, 1.8, 60 + i, (1.3, 0.2))
        k = thing("shin_" + name, 26 + i)
        stone_limb(k, [(x + 0.5, s * 6.3, 7.9, 1.45), (x + 0.3, s * 6.3, 6.3, 1.40), (x + 0.1, s * 6.3, 3.6, 1.15), (x + 0.3, s * 6.3, 1.5, 1.45)], 4, 7, 61 + 2 * i + (s > 0), 1.0, 0.22)
        rocks = []
        for j, (dx, dy, a, b_, h) in enumerate(((1.15, 0.62, 1.05, 0.62, 0.95), (1.15, -0.62, 1.05, 0.62, 0.95), (-0.55, 0.0, 1.0, 1.15, 0.85))):  # a cloven hoof
            rocks.append(Rock("x", (x + 0.2 + dx, s * 6.3 + dy, 0.75), (a, b_, h), 80 + j, 1.8, [(0.94, 0, -0.34), (0, 1, 0), (0.34, 0, 0.94)], 0.9))
        fit(rocks, 0.12)
        for one in hew(rocks, rgb("#2c2638"), rgb("#6a6078"), 0.08):
            one.v[:, 2] = np.maximum(one.v[:, 2], 0.0)
            k.take(one)
        for j in range(4):
            k.lump((x + k.rng.uniform(-0.9, 0.9), s * (6.5 + k.rng.uniform(0, 0.9)), 5.4 + j * 0.6), (0.5, 0.45, 0.35), k.near(mix(MOSS, MOSS_L, 0.4), 0.2))

# --- the neck, the head with its antlers, the tail
k = thing("neck", 7)
stone_limb(k, [(7.6, 0, 13.4, 4.3), (11.0, 0, 14.9, 3.9), (14.4, 0, 17.2, 3.0), (17.0, 0, 19.0, 2.1)], 6, 9, 9, 0.95, 0.36)
for i in range(24):
    t = k.rng.uniform(0, 0.9)
    k.lump((8.5 + 8 * t, k.rng.uniform(-1.6, 1.6), 17.5 + 3.3 * t + k.rng.uniform(-0.2, 0.1)), (0.9, 0.8, 0.5), k.near(mix(MOSS, MOSS_L, 0.6), 0.2))
for i in range(26):  # a mane of moss under it
    t = k.rng.uniform(0, 1)
    p = vec(10.5 + 7.0 * t, k.rng.uniform(-1.9, 1.9), 11.6 + 5.4 * t)
    q = k.rng.uniform(2.0, 4.2)
    k.line([(*(p + UP * 0.5), 0.30), (*(p - UP * q * 0.35), 0.38), (*(p - UP * q * 0.75 - vec(0.3, 0, 0)), 0.2), (*(p - UP * q - vec(0.2, 0, 0)), 0.01)], MOSS * 1.1, 4, 1, False, 0.55, rgb("#6fa85a"))
roots(k, [(8.5, -3.8, 15.6, 0.24), (11.0, -4.2, 13.6, 0.22), (13.5, -3.2, 13.4, 0.17), (15.0, -2.2, 14.6, 0.08)], 7, 4)
k = thing("head", 8)
S = 1.12
growing = beast_head(k, S, JOINTS["head"])
for s, root in zip((1, -1), growing):
    antler(k, s, S * 0.96, True, True, root, 6, 1.7)
k = thing("tail", 9)
line = [(-9.0, 0, 13.9, 2.7), (-12.5, 0, 12.9, 2.1), (-16.5, 0, 10.6, 1.5), (-20.5, 0, 8.3, 0.9), (-24.5, 0, 7.6, 0.25)]
from planes_kit import rope
v, f, t = rope(line, 8, 3)
on = [math.sin(i * 2.1) + math.sin(i * 0.7) > 0.5 for i in range(len(f))]
k.put(v, [one for one, q in zip(f, on) if q], CRACK, True)
k.put(v, [one for one, q in zip(f, on) if not q], rgb("#1b1730"))
from sculpt import spline
fine = spline(line, 10)
for i in range(13):  # rows of scales, each over the next one
    a = min(len(fine) - 2, int(i / 13 * (len(fine) - 1)))
    c, r, d = fine[a, :3], float(fine[a, 3]), unit(fine[a + 1, :3] - fine[a, :3])
    side = vec(0, 1, 0)
    up = np.cross(side, d) * (1 if np.cross(side, d)[2] > 0 else -1)
    for j in range(7):
        b = (j + 0.5 * (i % 2)) / 7 * math.tau
        o = side * math.sin(b) + up * math.cos(b)
        q = np.cross(d, o)
        long, wide = 1.25 + 0.55 * r, r * 0.52
        p = c + o * r * 0.98
        tone = mix(ROCK, ROCK_L, 0.35 + 0.35 * max(0.0, float(o[2])) + k.rng.uniform(-0.1, 0.15))
        v = [p - d * 0.2 - q * wide * 0.8, p - d * 0.2 + q * wide * 0.8, p + d * long * 0.55 + q * wide + o * 0.16, p + d * long + o * 0.30, p + d * long * 0.55 - q * wide + o * 0.16, p + d * long * 0.4 + o * (0.28 + 0.1 * r)]
        k.put(v, [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)], np.array([tone * 0.8, tone, tone * 1.15, tone * 1.22, tone * 0.95]))
save(things, OUT, JOINTS, PARENTS, 2.2, 16)
