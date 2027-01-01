"""Kettlo in clean planes: an old beaten kettle that swallowed the echo of a giant. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Piece, Rock, button, cloth, dome, fist_rocks, fit, hew, hoop, strand
from sculpt import F, mix, rgb, smooth, unit, vec

HELD = {}
SOOT, OLD, COPPER, WARM, SHINE = rgb("#2c1512"), rgb("#6a301e"), rgb("#a8562f"), rgb("#cf7b48"), rgb("#f7b98a")
VERD = rgb("#5f8f80")
STEEL, BRIGHT = rgb("#6f7078"), rgb("#b4b6ba")
LEATHER = rgb("#54301e")
METAL = (OLD * 0.85, WARM * 1.08)
UP = vec(0, 0, 1)
# (height, radius) from the bottom to the neck, in the size of the kettle
SIDE = ((0.000, 0.440), (0.045, 0.560), (0.085, 0.618), (0.120, 0.628), (0.150, 0.612), (0.165, 0.585), (0.235, 0.598), (0.310, 0.596), (0.385, 0.580), (0.455, 0.550), (0.520, 0.505), (0.580, 0.445), (0.625, 0.392), (0.650, 0.362))
SPOUT = math.radians(68)


def both():
    return (("l", 1), ("r", -1))


def radius(h):
    return float(np.interp(h, [p[0] for p in SIDE], [p[1] for p in SIDE]))


def copper(a, h, rng, k=1.0):
    """Beaten metal: a broad light from the front, soot below, green where water ran."""
    light = 0.5 + 0.5 * math.cos(a - 0.55)
    c = mix(mix(OLD, COPPER, 0.35 + 0.65 * light), WARM, 0.45 * light * float(smooth(0.1, 0.6, h)))
    c = mix(c, SHINE, 0.55 * max(0.0, math.cos((a - 0.35) * 2.2)) ** 14 * (1 if abs(a - 0.35) < 0.7 else 0))
    c = mix(c, SOOT, 0.55 * float(smooth(0.20, 0.0, h)))
    green = math.sin(a * 3.1 + 1.3) * math.sin(h * 9 + a * 1.7) + 0.35 * math.sin(a * 11 + h * 23)
    return mix(c, VERD, 0.24 * float(smooth(0.62, 1.1, green))) * rng.uniform(0.92, 1.08) * k


def patch(part, place, a, h, wide, tall, colour, rim, studs, turn=0.0):
    """A plate riveted on the belly: a = angle, h = height of its middle."""
    def f(u, v):
        x, y = (u * 2 - 1) * wide, (v * 2 - 1) * tall
        x, y = x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)
        hh = h + y
        r = np.interp(hh, [p[0] for p in SIDE], [p[1] for p in SIDE]) + 0.012
        q = a + x / radius(h)
        return place(np.stack([np.cos(q) * r, np.sin(q) * r, hh], 1))
    out = [cloth(part, f, 4, (0, 0.16, 0.84, 1), 0.020, colour, colour * 0.5, rim, False, 0.14)]
    for u, v in ((0.10, 0.12), (0.90, 0.12), (0.10, 0.88), (0.90, 0.88)):
        p = f(np.array([u], F), np.array([v], F))[0]
        o = unit((math.cos(a), math.sin(a), 0.25))
        out.append(button(part, p + o * 0.008, o, 0.017, studs, 0.012))
    return out


def kettle(part, z=0.0, k=1.0):
    """The pot with its spout and handle; its bottom at height z, k = size."""
    rng = np.random.default_rng(12)
    place = lambda p: (np.asarray(p, F).reshape(-1, 3) * k + vec(0, 0, z)).astype(F)
    one = lambda *p: place(p)[0]
    out = []
    n = 22
    v, f, c = [], [], []
    for i, (h, r) in enumerate(SIDE):
        for j in range(n):
            a = j / n * math.tau
            dent = 0.0
            for da, dh, deep in ((-0.62, 0.36, 0.045), (2.6, 0.30, 0.055), (-1.9, 0.44, 0.045), (0.55, 0.50, 0.022), (-2.7, 0.24, 0.035)):
                far = math.hypot(((a - da + math.pi) % math.tau - math.pi) * r, h - dh)
                dent += deep * float(smooth(0.15, 0.0, far))
            r_ = r - dent + (0.005 * rng.uniform(-1, 1) if 5 < i < 12 else 0)
            v.append((math.cos(a) * r_, math.sin(a) * r_, h))
    for i in range(len(SIDE) - 1):
        h = (SIDE[i][0] + SIDE[i + 1][0]) / 2
        for j in range(n):
            m, a = (j + 1) % n, (j + 0.5) / n * math.tau
            a = a - math.tau if a > math.pi else a
            p, q, s, t = i * n + j, i * n + m, (i + 1) * n + m, (i + 1) * n + j
            tone = 1.28 if i in (2, 3) else 0.62 if i == 4 else 1.0
            if 5 <= i < 12:  # hammered: every panel is bent once
                one_way, paint = ((p, q, t), (q, s, t)) if i % 2 else ((p, q, s), (p, s, t)), copper(a, h, rng, tone)
                for g, dim in zip(one_way, (0.985, 1.015)):
                    f.append(g)
                    c.append(paint * dim)
            else:
                f.append((p, q, s, t))
                c.append(copper(a, h, rng, tone))
    f.append(tuple(range(n))[::-1])
    c.append(SOOT)
    out.append(Piece(part, place(v), f, np.array(c)))
    out.append(hoop(part, one(0, 0, 0.668), UP, 0.362 * k, 0.030 * k, n, 6, WARM * 1.05))
    for j in range(n):  # rivets of the belt
        a = (j + 0.5) / n * math.tau
        o = vec(math.cos(a), math.sin(a), 0)
        out.append(button(part, one(*(o * 0.622 + UP * 0.100)), o, 0.016 * k, SHINE * 0.9, 0.014 * k))
    for a, h, w, t, steel, turn in ((-0.42, 0.455, 0.080, 0.066, True, 0.22), (-0.62, 0.255, 0.082, 0.086, True, -0.05), (0.66, 0.345, 0.115, 0.125, False, 0.05), (2.5, 0.42, 0.10, 0.075, True, 0.2), (-1.95, 0.30, 0.105, 0.090, False, 0.25), (-2.75, 0.47, 0.085, 0.06, True, -0.3), (3.0, 0.24, 0.09, 0.075, False, 0.1)):
        if steel:
            out += patch(part, place, a, h, w, t, STEEL * 1.05, BRIGHT, BRIGHT * 1.15, turn)
        else:
            out += patch(part, place, a, h, w, t, mix(COPPER, OLD, 0.25), WARM, SHINE, turn)
    # the spout: wide at the belly, a swan's neck, a lip
    d = vec(math.cos(SPOUT), math.sin(SPOUT), 0)
    side = (-math.sin(SPOUT), math.cos(SPOUT), 0)
    line = [(0.42, 0.25, 0.200), (0.57, 0.27, 0.180), (0.68, 0.345, 0.142), (0.755, 0.455, 0.108), (0.815, 0.575, 0.086), (0.870, 0.675, 0.078), (0.915, 0.735, 0.090)]
    out.append(strand(part, [(*one(*(d * r + UP * h)), q * k) for r, h, q in line], [OLD, COPPER, WARM, COPPER * 1.1, WARM, SHINE], 9, 1.0, side))
    tip, way = one(*(d * 0.918 + UP * 0.739)), unit(d * 0.6 + UP * 0.8)
    out.append(hoop(part, tip, way, 0.084 * k, 0.017 * k, 9, 5, SHINE * 0.95, False, 1.0, 0.5))
    out.append(button(part, tip - way * 0.004 * k, way, 0.078 * k, SOOT * 0.6, 0.006 * k, 9))
    out.append(hoop(part, one(*(d * 0.575 + UP * 0.272)), unit(d * 0.86 + UP * 0.35), 0.180 * k, 0.018 * k, 11, 4, WARM * 0.95))
    # the handle: two arms on hinges and a grip of worn leather
    arch = [(0.415, 0.615), (0.452, 0.760), (0.440, 0.920), (0.360, 1.060), (0.215, 1.145)]
    for s in (1, -1):
        out.append(strand(part, [(*one(0, s * y, h), r * k) for (y, h), r in zip(arch, (0.040, 0.034, 0.032, 0.032, 0.034))], [OLD, COPPER, WARM, COPPER, WARM], 6, 0.75, (1, 0, 0)))
        o = vec(0, s, 0.25)
        out.append(hoop(part, one(0, s * 0.415, 0.610), unit(o), 0.050 * k, 0.020 * k, 8, 4, WARM))
        out.append(button(part, one(0, s * 0.420, 0.610), o, 0.042 * k, STEEL * 1.1, 0.036 * k, 6))
    grip = []
    for i in range(15):  # wound round and round
        t = i / 14 * 2 - 1
        grip.append((*one(0, t * 0.275, 1.168 - 0.075 * t * t), (0.060 if i % 2 else 0.051) * k * (0.82 if i in (0, 14) else 1)))
    out.append(strand(part, grip, [LEATHER, LEATHER * 1.35, LEATHER * 1.1, LEATHER * 1.45, LEATHER], 8, 1.0, (1, 0, 0)))
    return out, place


def fire(part, z, k):
    """Embers behind the slots of the belt."""
    out = []
    for i in range(11):
        a = math.radians(-46 + i * 9.5)
        tall = (0.0, 0.014, 0.026, 0.040, 0.052, 0.058, 0.052, 0.042, 0.030, 0.016, 0.0)[i]
        o = vec(math.cos(a), math.sin(a), 0)
        for r, more, looks, glow in ((0.596, 0.012, [SOOT * 0.8, SOOT], False), (0.604, 0.0, [rgb("#ff5a12"), rgb("#ffb030"), rgb("#ffe27a")], True)):
            fat = (0.017 + more) * k
            p = lambda h: (*(o * r * k + UP * (z + h * k)), fat)
            base = 0.215
            line = [p(base - tall - 0.016), p(base - tall), p(base + tall), p(base + tall + 0.016)]
            line[0], line[3] = (*line[0][:3], fat * 0.45), (*line[3][:3], fat * 0.45)
            if i in (0, 10) and glow:
                continue
            out.append(strand(part, line, looks, 6, 0.55, tuple(o), 1.0, glow))
    return out


def lid():
    """Thrown open towards the front: somebody looks out."""
    rng = np.random.default_rng(3)
    tilt = math.radians(36)
    c = vec(-0.100, 0, 1.365)
    x, u = vec(math.cos(tilt), 0, math.sin(tilt)), vec(-math.sin(tilt), 0, math.cos(tilt))
    at = lambda r, a, h: c + x * math.cos(a) * r + vec(0, 1, 0) * math.sin(a) * r + u * h
    n = 20
    rows = ((0.330, -0.030), (0.400, -0.022), (0.418, 0.000), (0.405, 0.022), (0.345, 0.050), (0.255, 0.098), (0.140, 0.132), (0.050, 0.140))
    v, f, k = [], [], []
    for i, (r, h) in enumerate(rows):
        v += [at(r + 0.004 * rng.uniform(-1, 1) * (i > 3), (j + 0.5 * (i % 2)) / n * math.tau, h) for j in range(n)]
    for i in range(len(rows) - 1):
        for j in range(n):
            m, a = (j + 1) % n, (j + 0.5) / n * math.tau
            a = a - math.tau if a > math.pi else a
            f.append((i * n + j, i * n + m, (i + 1) * n + m, (i + 1) * n + j))
            k.append(SOOT if i == 0 else copper(a, 0.35 + 0.05 * i, rng, 1.25 if i in (1, 2) else 1.05))
    f += [tuple(range(n))[::-1], tuple(range((len(rows) - 1) * n, len(rows) * n))]
    k += [SOOT * 0.7, WARM]
    out = [Piece("head", v, f, np.array(k))]
    out.append(strand("head", [(*(c + u * h), r) for h, r in ((0.130, 0.056), (0.152, 0.036), (0.180, 0.034), (0.196, 0.066), (0.226, 0.082), (0.256, 0.064), (0.270, 0.026))], [OLD, COPPER, WARM, SHINE], 9, 1.0, (0, 1, 0)))
    return out


def eyes(rim):
    """Two coals in the dark, and a brow that has had enough."""
    out = [dome("body", (0, 0, rim - 0.060), (0, 0, 1), (1, 0, 0), 0.350, 0.350, 0.215, [(90, SOOT * 0.35), (60, SOOT * 0.45), (30, SOOT * 0.5), (0, SOOT * 0.5)], False, 14)]
    for _, s in both():
        c = vec(0.255, s * 0.135, rim + 0.070)
        o = unit((1, s * 0.30, 0.42))
        out.append(dome("body", c, tuple(o), (0, 0, 1), 0.104, 0.084, 0.060, [(95, rgb("#c23a0c")), (74, rgb("#ff7a14")), (50, rgb("#ffb02c")), (22, rgb("#fff0a0")), (0, rgb("#fffbe6"))], True, 11))
        a, b = c + vec(0.072, -s * 0.120, 0.012), c + vec(0.020, s * 0.120, 0.112)
        m = (a + b) / 2 + vec(0.034, 0, 0.012)
        out.append(strand("body", [(*a, 0.020), (*m, 0.046), (*b, 0.024)], [SOOT * 0.55, SOOT * 0.8, SOOT * 0.55], 5, 0.8, (1, 0, 0.5)))
    return out


def pipe(part, a, b, r, looks=(COPPER, WARM, COPPER)):
    """A pipe with a flange at both ends."""
    a, b = vec(*a), vec(*b)
    d = b - a
    out = [strand(part, [(*a, r), (*(a + d * 0.5), r * 0.94), (*b, r)], list(looks), 8, 1.0, (0.2, 0.3, 0.9))]
    for t in (0.16, 0.84):
        out.append(hoop(part, a + d * t, d, r * 1.06, r * 0.30, 8, 4, WARM * 1.08, False, 1.2, 0.5))
    return out


def joint(part, c, axis, r):
    """A hinge: a drum with a bolt on both sides."""
    c, n = vec(*c), unit(axis)
    out = [strand(part, [(*(c - n * r * 0.95), r * 0.80), (*(c - n * r * 0.72), r), (*(c + n * r * 0.72), r), (*(c + n * r * 0.95), r * 0.80)], [OLD, COPPER, OLD], 9, 1.0, (0.3, 0.1, 1))]
    return out + [button(part, c + n * s * r * 0.95, n * s, r * 0.46, BRIGHT, r * 0.24) for s in (1, -1)]


ARMS = {"l": (vec(-0.120, 0.565, 0.760), vec(-0.170, 0.870, 0.610), vec(-0.030, 1.080, 0.770)), "r": (vec(0.060, -0.575, 0.760), vec(0.090, -0.860, 0.680), vec(0.290, -0.870, 0.950))}


def limbs():
    out, rocks = [], []
    for name, s in both():
        a, e, w = ARMS[name]
        arm, fore, leg, shin = "arm_" + name, "fore_" + name, "leg_" + name, "shin_" + name
        o = unit((a[0] * 0.5, s, 0.1))
        out += [hoop("body", a + o * 0.022, o, 0.088, 0.026, 10, 4, STEEL * 1.1), button("body", a - o * 0.02, o, 0.085, OLD * 0.7, 0.045, 10)]
        out += pipe(arm, a - o * 0.02, e, 0.050) + joint(arm, e, (0.9, -s * 0.15, -0.5), 0.078)
        out += pipe(fore, e, w, 0.050)
        d = unit(w - e)
        cuff = w + d * 0.015
        out.append(strand(fore, [(*(cuff - d * 0.050), 0.070), (*(cuff - d * 0.030), 0.090), (*(cuff + d * 0.030), 0.098), (*(cuff + d * 0.050), 0.080)], [OLD, WARM, SHINE], 9, 1.0, (0, 0, 1)))
        way = unit((0.80, -s * 0.18, 0.42))
        rocks += fist_rocks(fore, w + d * 0.085 + way * 0.030, way, unit((-0.35, 0, 1)), -s, 1.28, 30 if s > 0 else 70, METAL, fore)
        hip, knee, foot = vec(0.0, s * 0.270, 0.470), vec(0.070, s * 0.375, 0.290), vec(0.0, s * 0.395, 0.110)
        out += pipe(leg, hip, knee, 0.058) + joint(shin, knee, (0.15, 1, 0), 0.084) + pipe(shin, knee, foot, 0.055) + joint(shin, foot, (0, 1, 0), 0.066)
        rocks += [Rock(shin, (0.050, s * 0.400, 0.062), (0.130, 0.090, 0.062), 90, 1.25, None, 1.0, shin, METAL), Rock(shin, (0.180, s * 0.400, 0.048), (0.080, 0.088, 0.048), 91, 1.25, None, 1.1, shin, METAL, cuts=3), Rock(shin, (-0.085, s * 0.398, 0.050), (0.055, 0.070, 0.050), 92, 1.25, None, 0.9, shin, METAL, cuts=3)]
    fit(rocks, 0.008)
    return out + hew(rocks, *METAL, 0.008, 1.16)


def parts():
    pot, _ = kettle("body", 0.42, 1.02)
    rim = 0.42 + 0.668 * 1.02
    return [], pot + fire("body", 0.42, 1.02) + lid() + eyes(rim) + limbs(), lambda near: [], []


def colour(part, p, n):
    return np.broadcast_to(COPPER, p.shape)


def skeleton():
    joints, parents = {"body": (0, 0, 0.5), "head": (-0.34, 0, 1.17)}, {"head": "body"}
    for name, s in both():
        a, e, _ = ARMS[name]
        joints.update({"arm_" + name: tuple(map(float, a)), "fore_" + name: tuple(map(float, e)), "leg_" + name: (0, s * 0.27, 0.47), "shin_" + name: (0.07, s * 0.375, 0.29)})
        parents.update({"arm_" + name: "body", "fore_" + name: "arm_" + name, "shin_" + name: "leg_" + name})
    return joints, parents


def weights(part, p):
    return {part: np.ones(len(p), F)}


def unseen(part, p):
    return np.zeros(len(p), bool)
