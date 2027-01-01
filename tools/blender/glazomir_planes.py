"""Boldrum in clean planes: a wall on two legs, of hewn boulders that lean on each other. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Piece, Rock, button, feather, fit, hew, moss, stone, strand
from sculpt import F, frame, mix, rgb, unit, vec

HELD = {}
DARK, PALE = rgb("#45434f"), rgb("#aaa6a8")
GAP = rgb("#1d1a22")
GOLD = [rgb("#ff8a14"), rgb("#ffb52e"), rgb("#ffe48a")]
MOSS, LEAF, TIP = rgb("#5d7a2e"), rgb("#54762c"), rgb("#a6c455")
UP = vec(0, 0, 1)


def both():
    return (("l", 1), ("r", -1))


def lean(x=0.0, y=0.0, z=0.0):
    """Axes turned by these angles."""
    a, b, c = (np.array(m, F) for m in (
        ((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))),
        ((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))),
        ((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1))))
    return (c @ b @ a).T


def boulders():
    """Name: block. Those of one body are fitted together, the head apart."""
    r = {}
    r["nape"] = Rock("body", (-0.24, 0.02, 1.80), (0.27, 0.23, 0.21), 1, 1.4, None, 1.04)
    r["spine"] = Rock("body", (-0.33, 0, 1.46), (0.20, 0.17, 0.20), 2, 1.4, None, 0.92)
    r["loin"] = Rock("body", (-0.22, 0, 1.00), (0.19, 0.22, 0.20), 3, 1.3, None, 0.9)
    r["belt"] = Rock("body", (0.03, 0, 0.735), (0.235, 0.33, 0.115), 4, 1.15, None, 0.96)
    r["buckle"] = Rock("body", (0.235, 0, 0.765), (0.075, 0.15, 0.085), 5, 1.2, None, 1.04)
    for name, s in both():
        k = 10 if s > 0 else 40
        def add(part, at, size, square=1.35, turn=None, tone=1.0, cuts=6):
            nonlocal k
            k += 1
            return Rock(part, (at[0], s * at[1], at[2]), size, k, square, turn, tone, cuts=cuts)
        r["chest" + name] = add("body", (0.225, 0.300, 1.340), (0.265, 0.315, 0.215), 1.3, lean(s * 0.10, 0.10, s * 0.20), 1.05)
        r["rib" + name] = add("body", (0.190, 0.325, 1.090), (0.215, 0.215, 0.135), 1.3, lean(s * 0.22), 0.95)
        r["abs" + name] = add("body", (0.285, 0.118, 0.985), (0.115, 0.125, 0.072), 1.25, lean(0, 0, s * 0.2), 1.05, 4)
        r["low" + name] = add("body", (0.255, 0.112, 0.860), (0.115, 0.118, 0.066), 1.25, lean(0, 0, s * 0.2), 0.98, 4)
        r["side" + name] = add("body", (0.040, 0.300, 0.910), (0.190, 0.140, 0.130), 1.35, None, 0.9)
        r["trap" + name] = add("body", (-0.120, 0.345, 1.695), (0.325, 0.285, 0.225), 1.35, lean(s * -0.30), 1.0)
        r["back" + name] = add("body", (-0.310, 0.310, 1.290), (0.235, 0.280, 0.285), 1.35, lean(0, 0.1), 0.93)
        r["neck" + name] = add("body", (0.215, 0.200, 1.640), (0.110, 0.090, 0.100), 1.5, None, 0.86, 4)
        arm, fore, leg, shin = "arm_" + name, "fore_" + name, "leg_" + name, "shin_" + name
        r["shoulder" + name] = add(arm, (0.000, 0.850, 1.520), (0.335, 0.290, 0.320), 1.5, lean(s * -0.34, 0, s * 0.18), 1.06, 8)
        r["blade" + name] = add(arm, (-0.160, 1.000, 1.240), (0.155, 0.120, 0.160), 1.4, None, 0.92, 4)
        r["biceps" + name] = add(arm, (0.070, 0.915, 1.115), (0.190, 0.185, 0.190), 1.45, lean(0, 0, s * 0.3), 1.0)
        r["fore" + name] = add(fore, (0.130, 0.940, 0.745), (0.245, 0.195, 0.290), 1.3, lean(0, -0.10, s * 0.15), 1.05, 8)
        r["guard" + name] = add(fore, (-0.060, 1.120, 0.800), (0.185, 0.130, 0.310), 1.25, lean(s * 0.12, -0.05, s * -0.25), 0.97)
        r["elbow" + name] = add(fore, (-0.120, 0.940, 0.860), (0.130, 0.120, 0.170), 1.4, None, 0.9, 4)
        r["hand" + name] = add(fore, (0.170, 1.000, 0.370), (0.235, 0.285, 0.150), 1.2, lean(0, 0.12), 0.98)
        for i in range(4):  # a fist on the ground: knuckles, a band of gold, the ends of the fingers
            y = 1.0 + (i - 1.5) * 0.150
            r[f"knuckle{i}{name}"] = add(fore, (0.405, y, 0.385), (0.105, 0.073, 0.088), 1.25, lean(0, 0.35), 1.08, 3)
            r[f"tip{i}{name}"] = add(fore, (0.440, y, 0.150), (0.085, 0.071, 0.100), 1.25, lean(0, -0.12), 1.0, 3)
            r[f"end{i}{name}"] = add(fore, (0.310, y, 0.078), (0.080, 0.066, 0.066), 1.25, None, 0.82, 3)
        r["thumb" + name] = add(fore, (0.270, 0.655, 0.400), (0.100, 0.078, 0.090), 1.25, lean(0, 0.4, s * 0.2), 1.06, 3)
        r["thumbtip" + name] = add(fore, (0.385, 0.655, 0.215), (0.078, 0.070, 0.090), 1.25, lean(0, -0.1), 1.0, 3)
        r["thigh" + name] = add(leg, (0.040, 0.300, 0.555), (0.190, 0.178, 0.175), 1.4, None, 1.0)
        r["knee" + name] = add(shin, (0.175, 0.312, 0.425), (0.085, 0.108, 0.092), 1.35, None, 1.10, 4)
        r["shin" + name] = add(shin, (0.020, 0.325, 0.280), (0.145, 0.145, 0.160), 1.3, None, 0.97)
        r["foot" + name] = add(shin, (0.040, 0.335, 0.085), (0.190, 0.160, 0.085), 1.2, None, 0.92)
        for i, y in enumerate((-0.108, 0, 0.108)):
            r[f"toe{i}{name}"] = add(shin, (0.250, 0.335 + y, 0.058), (0.085, 0.052, 0.058), 1.2, None, 1.05, 3)
    fit(list(r.values()), 0.018)
    return r


def face():
    """Carved, not piled: a square skull, a shelf of a brow, a jaw that closes like a gate."""
    out = []
    def add(at, size, seed, square=1.2, turn=None, tone=1.0, cuts=4):
        out.append(Rock("head", at, size, seed, square, turn, tone, "head", (mix(DARK, PALE, 0.10), PALE * 1.06), cuts=cuts))
    add((0.315, 0, 1.715), (0.160, 0.178, 0.190), 101, 1.2, None, 1.03)
    add((0.390, 0, 1.475), (0.160, 0.182, 0.092), 102, 1.15, lean(0, 0.06), 1.04)
    add((0.430, 0, 1.585), (0.110, 0.122, 0.024), 103, 1.1, None, 1.0, 2)  # the upper lip
    add((0.505, 0, 1.690), (0.042, 0.037, 0.088), 104, 1.1, lean(0, -0.22), 1.16, 2)
    for s in (1, -1):
        add((0.440, s * 0.088, 1.795), (0.090, 0.108, 0.030), 110 + s, 1.12, lean(s * 0.24, 0.10, s * -0.10), 1.14, 3)
        add((0.415, s * 0.140, 1.628), (0.090, 0.055, 0.060), 120 + s, 1.25, lean(0, 0, s * 0.3), 1.06)
        add((0.330, s * 0.178, 1.545), (0.100, 0.038, 0.075), 130 + s, 1.2, None, 0.95, 3)
        add((0.285, s * 0.190, 1.700), (0.055, 0.032, 0.062), 140 + s, 1.2, None, 0.98, 3)
    pieces = hew(out, DARK, PALE, 0.008)
    pieces.append(stone("head", (0.385, 0, 1.575), (0.115, 0.150, 0.100), GAP, 7, None, False, 0.05))
    for s in (1, -1):  # narrow eyes: two planes of light
        a, b = vec(0.487, s * 0.040, 1.708), vec(0.452, s * 0.150, 1.748)
        m = (a + b) / 2 + vec(0.006, 0, 0)
        v = [a, m + UP * 0.030, b, m - UP * 0.036, m + vec(0.014, 0, -0.003)]
        v += [p - vec(0.05, 0, 0) for p in v[:4]]
        f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)] + [((i + 1) % 4, i, 5 + i, 5 + (i + 1) % 4) for i in range(4)] + [(5, 6, 7, 8)]
        pieces.append(Piece("head", v, f, np.array([GOLD[1], GOLD[2], rgb("#fff4c8"), GOLD[2]] + [GOLD[0]] * 5), True))
    for one in pieces:  # a little bigger, and over the chest
        one.v = ((one.v - vec(0.30, 0, 1.58)) * 1.14 + vec(0.345, 0, 1.675)).astype(F)
    return pieces


def diamond():
    """The golden frame sunk in the chest, and the dark in it."""
    c, out_ = vec(0.478, 0, 1.190), unit((1, 0, 0.16))
    u, a, n = frame(UP, out_)
    corner = [u * 0.185, a * 0.155, -u * 0.185, -a * 0.155]
    v, f, k = [], [], []
    for size, lift in ((0.55, -0.07), (1.0, 0.0), (0.84, 0.030), (0.62, 0.030), (0.54, -0.020)):
        v += [c + q * size + n * lift for q in corner]
    for row, tone in enumerate((0, 0, 2, 1)):
        for i in range(4):
            j = (i + 1) % 4
            f.append((row * 4 + i, row * 4 + j, row * 4 + 4 + j, row * 4 + 4 + i))
            k.append(GOLD[tone] * (1.0, 0.90, 0.84, 0.95)[i])
    gold = Piece("body", v, f, np.array(k), True)
    well = Piece("body", [c + q * 0.55 - n * 0.018 for q in corner] + [c - n * 0.05], [(i, (i + 1) % 4, 4) for i in range(4)], np.array([rgb("#5a3218"), rgb("#3c2012"), rgb("#2a160e"), rgb("#48280f")]))
    return [gold, well]


def bands(r):
    """Gold between the joints of the fingers."""
    out = []
    for name, s in both():
        part = "fore_" + name
        line = [(vec(0.428, s * (1.0 + (i - 1.5) * 0.150), 0.268), 0.064, 0.076) for i in range(4)] + [(vec(0.335, s * 0.655, 0.305), 0.064, 0.066)]
        for i, (c, w, deep) in enumerate(line):
            turn = lean(0, 0.42 if i == 4 else 0.05)
            out.append(Rock(part, c, (deep, w, 0.026), 200 + i, 1.02, turn, 1.0, f"band{i}{name}", (GOLD[0], GOLD[2]), True, 0))
    return hew(out, *GOLD[:2], 0.006, 1.0)


def garden(r):
    """Moss on the blocks, grass and ferns in it, ivy over the chest."""
    out = []
    rng = np.random.default_rng(8)
    beds = (("nape", (-0.02, 0.05), 0.20), ("trapl", (-0.06, 0.02), 0.20), ("trapr", (0.06, -0.06), 0.14), ("shoulderl", (-0.06, 0.06), 0.20), ("shoulderr", (0.08, -0.04), 0.15),
            ("handl", (-0.06, 0.10), 0.13), ("handr", (-0.08, -0.06), 0.11), ("guardr", (0.0, 0.0), 0.12), ("chestl", (0.02, 0.12), 0.12), ("backl", (-0.06, 0.0), 0.14), ("kneer", (0.0, 0.0), 0.06), ("blader", (0.0, 0.0), 0.10))
    for i, (name, at, wide) in enumerate(beds):
        out += moss(r[name], at, wide, mix(MOSS, LEAF, 0.5 * (i % 2)) * (1.0 + 0.06 * (i % 3)), 300 + i)
    for name, at, count, tall in (("nape", (0.0, 0.10), 11, 0.20), ("nape", (-0.10, -0.06), 7, 0.15), ("trapl", (-0.08, 0.04), 9, 0.17), ("trapr", (0.05, -0.08), 6, 0.13), ("shoulderl", (-0.10, 0.08), 9, 0.18), ("shoulderr", (0.06, -0.02), 7, 0.14), ("handl", (-0.10, 0.12), 4, 0.09)):
        b = r[name]
        top = b.c + vec(at[0], at[1], 0)
        z = min((far - float((top - b.c)[:2] @ n[:2])) / n[2] for n, far in b.planes if n[2] > 0.15)
        root = top + UP * z
        for i in range(count):
            a = i / count * math.tau + rng.uniform(-0.3, 0.3)
            o = vec(math.cos(a), math.sin(a), 0)
            long, far = tall * rng.uniform(0.7, 1.15), rng.uniform(0.25, 0.75)
            p = root + o * 0.03 * rng.uniform(0.3, 1.6)
            out.append(strand(b.part, [(*(p - UP * 0.02), 0.011), (*(p + UP * long * 0.55 + o * long * far * 0.35), 0.013), (*(p + UP * long * 0.90 + o * long * far), 0.001)], [LEAF * 0.8, LEAF, TIP], 3, 0.5, tuple(o)))
        for i in range(2 if tall > 0.16 else 0):
            a = rng.uniform(0, math.tau)
            o = vec(math.cos(a), math.sin(a), 0)
            out.append(feather(b.part, [(*root, 0.006), (*(root + o * 0.08 + UP * 0.10), 0.034), (*(root + o * 0.19 + UP * 0.12), 0.030), (*(root + o * 0.28 + UP * 0.05), 0.003)], [LEAF * 0.75, LEAF, TIP], (0, 0, 1), 4, 0.2, 0.45))
    # ivy: down between the shoulder and the head, over the left side of the chest
    line = [vec(0.06, 0.30, 1.905), vec(0.23, 0.31, 1.77), vec(0.395, 0.290, 1.625), vec(0.492, 0.300, 1.50), vec(0.528, 0.270, 1.38), vec(0.512, 0.300, 1.25)]
    out.append(strand("body", [(*p, 0.013 - 0.0015 * i) for i, p in enumerate(line)], [LEAF * 0.7, LEAF * 0.8, LEAF], 4, 1.0, (1, 0, 0), 1.0, False, 2))
    for i in range(13):
        t = i / 12 * (len(line) - 1.001)
        p = line[int(t)] + (line[int(t) + 1] - line[int(t)]) * (t % 1)
        side = (-1) ** i
        d = unit((0.25, side, -0.55 + 0.2 * rng.uniform(-1, 1)))
        big = rng.uniform(0.036, 0.054)
        n = unit((0.9, 0.1 * side, 0.5))
        x = unit(np.cross(n, d))
        v = [p, p + d * big * 0.55 + x * big * 0.62, p + d * big * 1.5, p + d * big * 0.55 - x * big * 0.62, p + d * big * 0.6 + n * 0.014, p + d * big * 0.6 - n * 0.006]
        tone = mix(LEAF, TIP, rng.uniform(0.1, 0.6))
        out.append(Piece("body", v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], np.array([tone, tone * 1.12, tone * 0.95, tone * 0.85] + [tone * 0.6] * 4)))
    return out


def core():
    """Nearly black stone seen in the gaps."""
    out = [stone("body", (-0.03, 0, 1.38), (0.34, 0.55, 0.42), GAP, 1, None, False, 0.04), stone("body", (0.06, 0, 0.92), (0.22, 0.32, 0.24), GAP, 2, None, False, 0.04)]
    for name, s in both():
        for part, c, size in (("arm_", (0.0, 0.84, 1.42), (0.22, 0.20, 0.30)), ("arm_", (0.04, 0.92, 1.08), (0.13, 0.13, 0.20)), ("fore_", (0.06, 0.98, 0.72), (0.20, 0.19, 0.30)), ("fore_", (0.24, 1.0, 0.27), (0.20, 0.28, 0.17)),
                              ("leg_", (0.03, 0.30, 0.58), (0.13, 0.13, 0.17)), ("shin_", (0.04, 0.32, 0.27), (0.11, 0.11, 0.22))):
            out.append(stone(part + name, (c[0], s * c[1], c[2]), size, GAP, 3, None, False, 0.04))
    return out


def parts():
    r = boulders()
    return [], hew(list(r.values()), DARK, PALE, 0.014) + core() + face() + diamond() + bands(r) + garden(r), lambda near: [], []


def colour(part, p, n):
    return np.broadcast_to(DARK, p.shape)


def skeleton():
    joints, parents = {"body": (0, 0, 0.85), "head": (0.30, 0, 1.64)}, {"head": "body"}
    for name, s in both():
        joints.update({"arm_" + name: (0, s * 0.64, 1.50), "fore_" + name: (0.04, s * 0.95, 0.98), "leg_" + name: (0, s * 0.28, 0.72), "shin_" + name: (0.02, s * 0.31, 0.44)})
        parents.update({"arm_" + name: "body", "fore_" + name: "arm_" + name, "shin_" + name: "leg_" + name})
    return joints, parents


def weights(part, p):
    return {part: np.ones(len(p), F)}


def unseen(part, p):
    return np.zeros(len(p), bool)
