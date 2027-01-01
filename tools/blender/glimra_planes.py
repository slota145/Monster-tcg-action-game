"""Glimra in clean planes: the forms of glimra_sculpt.py with few big faces, one colour each. Used by make_planes.py."""
import math
import numpy as np
import glimra_sculpt as G
from glimra_sculpt import AT, EYE, BALL, GOLD, LEATHER, S, WORN, h, skeleton  # noqa: F401 (make_planes.py takes skeleton)
from sculpt import F, Shape, frame, mix, noise, rgb, sheet, smooth, spline, tube, unit, vec

G.PLAIN = True
G.BELT = 0.006
Shape.push = lambda self, *_: self  # no small folds and strands
SKIN, PALE = rgb("#85756e"), rgb("#d0beb0")
CLOTH, LIT = rgb("#c98a1c"), rgb("#f2b838")


class Piece:
    """Points and faces with a colour for each face; part = whose bones it follows."""
    def __init__(self, part, v, f, c, glow=False):
        self.part, self.v, self.f, self.glow = part, np.asarray(v, F), [tuple(int(i) for i in one) for one in f], glow
        self.c = np.broadcast_to(np.asarray(c, F), (len(self.f), 3))


def rope(points, sides, steps=1, flat=1.0, side=None, turn=0.0):
    """A tube with `sides` flat sides along (x, y, z, radius). Gives points, faces and where along it each face is (0-1)."""
    p = spline(points, steps) if steps > 1 and len(points) > 2 else np.array(points, F)
    at, r = p[:, :3], p[:, 3]
    way = np.gradient(at, axis=0)
    a = None
    v, f, t = [], [], []
    for i in range(len(p)):
        d = unit(way[i])
        up = vec(*side) if side is not None else (a if a is not None else (vec(0, 0, 1) if abs(d[2]) < 0.9 else vec(1, 0, 0)))
        a = unit(up - d * float(up @ d))
        b = np.cross(d, a)
        for k in range(sides):
            q = (k + turn) / sides * math.tau
            v.append(at[i] + (a * math.cos(q) * flat + b * math.sin(q)) * r[i])
    for i in range(len(p) - 1):
        for k in range(sides):
            f.append((i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k))
            t.append((i + 0.5) / (len(p) - 1))
    last = (len(p) - 1) * sides
    f += [tuple(range(sides))[::-1], tuple(range(last, last + sides))]
    return v, f, np.array(t + [0.0, 1.0], F)


def cloth(part, f, nu, rows, thick, face, inside, edge, turned=False, rim=0.0):
    """Cloth of flat panels; rows = where v is cut; the outermost strips (rim wide in u) are the hem."""
    us = np.linspace(rim, 1 - rim, nu - 1 if rim else nu + 1)
    us = np.concatenate([[0.0], us, [1.0]]) if rim else us
    rows = np.array(rows, F)
    def g(u, v):
        return f(np.interp(u * (len(us) - 1), np.arange(len(us)), us).astype(F), np.interp(v * (len(rows) - 1), np.arange(len(rows)), rows).astype(F))
    p, q, uv, back = sheet(g, len(us), len(rows), thick)
    back = 1 - back if turned else back
    middle = np.array([uv[i].mean(0) for i in q])
    column, row = np.floor(middle[:, 0] * (len(us) - 1)), np.floor(middle[:, 1] * (len(rows) - 1))
    hem = (row >= len(rows) - 2) | (bool(rim) & ((column <= 0) | (column >= len(us) - 2)))
    behind = np.array([back[i].mean() for i in q])
    c = np.where((behind > 0.9)[:, None], inside, np.where(hem[:, None] | (behind > 0.1)[:, None], edge, face))
    return Piece(part, p, q, c)


def eyes():
    out = []
    for s in (1, -1):
        c = vec(*h(EYE[0], s * EYE[1], EYE[2]))
        d = unit((BALL, -s * 0.006, 0.006))
        d, a, b = frame(d, (0, 0, 1))
        n = 10
        def circle(angle, lift=1.0, at=(0.0, 0.0), n=n):
            o = math.sin(angle)
            return [c + (d * math.cos(angle) + a * (at[0] + o * math.cos((k + 0.5) / n * math.tau)) + b * (at[1] + o * math.sin((k + 0.5) / n * math.tau))) * BALL * S * lift for k in range(n)]
        def strip(rings, colours, glow):
            v = sum(rings, [])
            f = [(i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k) for i in range(len(rings) - 1) for k in range(n)]
            out.append(Piece("eyes", v, f, [colours[i // n] for i in range(len(f))], glow))
        big, small, black = math.radians(28), math.radians(24), math.radians(10)
        strip([circle(math.radians(85)), circle(math.radians(52)), circle(big)], [rgb("#cfc4b0"), rgb("#f6ecd8")], False)
        strip([circle(big), circle(small), circle(black)], [rgb("#3a1606"), rgb("#ffb01e")], True)
        out.append(Piece("eyes", circle(black), [tuple(range(n))], rgb("#160a06"), True))
        out.append(Piece("eyes", circle(math.radians(5.5), 1.03, (0.17 * s * 0 + 0.14, 0.16), 6), [tuple(range(6))], rgb("#ffffff"), True))
    return out


def face(skin):
    """Brows, lids, lips and the cracks of light lie on the skin as forms of their own."""
    out = []
    front = G.head_front(skin)
    for s in (1, -1):
        y = np.array([0.036, 0.075, 0.135, 0.200, 0.262])
        z = np.interp(y, [0.035, 0.10, 0.19, 0.265], [0.084, 0.128, 0.166, 0.128])
        w = [0.016, 0.027, 0.024, 0.017, 0.003]
        v, f, t = rope([(*h(front(float(a) * s, float(b)) + 0.004, a * s, b), c * S) for a, b, c in zip(y, z, w)], 4, 1, 0.62, (1, 0, 0.3), 0.5)
        out.append(Piece("eyes", v, f, rgb("#0d3323")))
        t = np.linspace(0, 1, 7)
        a = -0.086 + 0.180 * t
        top = EYE[2] - 0.006 + 0.049 * np.sin(math.pi * t ** 0.85).clip(0, 1) ** 0.75 + 0.022 * t
        line = [(a_, z_, r_) for a_, z_, r_ in zip(a, top, [0.006, 0.010, 0.013, 0.014, 0.013, 0.012, 0.011])] + [(0.128, 0.050, 0.002)]
        pts = []
        for a_, z_, r_ in line:
            y_ = (EYE[1] + a_) * s
            ball = EYE[0] + math.sqrt(max(0.0, (BALL + 0.014) ** 2 - a_ ** 2 - (z_ - EYE[2]) ** 2))
            pts.append((*h(max(ball, front(y_, z_)) + 0.001, y_, z_ + 0.003), r_ * S))
        v, f, t = rope(pts, 4, 1, 1.0, (1, 0, 0), 0.5)
        out.append(Piece("eyes", v, f, rgb("#1a0e18")))
    for line, c in zip(skin.lips, ("#70403f", "#8a5450")):
        v, f, t = rope([(*h(*p[:3]), p[3] * S * 1.15) for p in line[::2]], 5, 1, 0.9, (1, 0, 0))
        out.append(Piece("eyes", v, f, rgb(c)))
    return out


def light(part, lines, near, r):
    """Cracks: thin ridges that shine, laid on the planes; near(part, point) -> the closest place there and its normal."""
    out = []
    for line in lines:
        steps = np.linalg.norm(np.diff(line, axis=0), axis=1)
        if steps.max() > 0.07:  # missed the skin
            line = line[:int(np.argmax(steps > 0.07)) + 1]
        if len(line) < 2:
            continue
        line = np.array([near(part, a + (b - a) * t) for a, b in zip(line[:-1], line[1:]) for t in (0.0, 0.5)] + [near(part, line[-1])], F)
        line, normal = line[:, 0], line[:, 1]
        line = line + normal * r * 0.25
        size = r * np.interp(np.linspace(0, 1, len(line)), [0, 0.4, 1], [0.8, 1.0, 0.35])
        v, f, t = rope([(*p, q) for p, q in zip(line, size)], 3, 1, 0.8, normal.mean(0))
        out.append(Piece(part, v, f, GOLD, True))
    return out


def clear_of_fan(line):
    """Locks that would go through the crystals on her back turn to the side instead."""
    out = []
    if line[1][2] < 0.24:  # the low ones lie along the neck and end in a sharp flick
        x, y, z = np.array(line[1][:3])
        way = unit((-0.12, 2.9 * y, -0.50))
        line = [(x + 0.03 + way[0] * 0.30 * t, y * 0.90 + way[1] * 0.30 * t, z + way[2] * 0.30 * t + 0.07 * t ** 3, r) for t, r in ((-0.15, 0.03), (0.10, 0.044), (0.38, 0.046), (0.68, 0.040), (1.0, 0.004))]
    for x, y, z, r in line:
        wall = -0.53 - 0.20 * max(0.0, z)
        more = max(0.0, wall - x)
        side = 1 if line[1][1] >= 0 else -1
        out.append((x + more, y + side * more * 0.85, z + more * (0.55 if line[1][2] > 0.25 else -0.45), r))
    return out, unit(np.array(out[-1][:3]) - np.array(out[-2][:3]))


def hair(base):
    out = []
    low, mid, tip = rgb("#0a3a28"), rgb("#178052"), rgb("#58e8a2")
    for n, (line, _) in enumerate(base.locks):
        p = [(*(np.array(q[:3]) * S + AT), q[3] * S * k) for q, k in zip(line, (1.6, 1.25, 1.15, 0.85, 0.5))]
        a, b = np.array(p[-2]), np.array(p[-1])
        p[-1] = tuple(b + (b - a) * np.array([0.45, 0.45, 0.45, 0.0]))  # long sharp ends
        y = line[1][1]
        v, f, t = rope(p, 5, 1, 0.66, (0.3, y * 2.2, 1.0) if line[1][2] > 0.22 else (-1, 0, 0.2), 0.5)
        shade = 0.90 + 0.20 * ((n * 7) % 5) / 4
        c = np.where((t < 0.5)[:, None], mix(low, mid, smooth(0.0, 0.5, t)[:, None]), mix(mid, tip, (smooth(0.5, 1.0, t) * 0.85)[:, None]))
        out.append(Piece("hair", v, f, c * shade))
    return out


def feelers():
    out = []
    for y in (1, -1):
        line = [(0.085, y * 0.030, 1.900, 0.0105), (0.108, y * 0.036, 1.955, 0.0092), (0.098, y * 0.052, 2.060, 0.0076), (0.020, y * 0.085, 2.150, 0.0066), (-0.110, y * 0.135, 2.185, 0.0060), (-0.235, y * 0.190, 2.150, 0.0055)]
        v, f, t = rope(line, 5, 2)
        out.append(Piece("hair", v, f, mix(rgb("#e08a1c"), rgb("#ffcf52"), t[:, None]), True))
        v, f, t = rope([(-0.222, y * 0.184, 2.153, 0.006), (-0.238, y * 0.191, 2.149, 0.017), (-0.258, y * 0.199, 2.143, 0.013), (-0.272, y * 0.205, 2.139, 0.002)], 6)
        out.append(Piece("hair", v, f, rgb("#ffe27a"), True))
    return out


def claws(tips):
    out = []
    for at, way, r in tips:
        r = r * 1.25
        v, f, t = rope([(*(at - way * 0.008), r * 0.80), (*(at + way * 0.016), r * 0.92), (*(at + way * 0.042 + vec(0, 0, -0.002)), r * 0.52), (*(at + way * 0.072 + vec(0, 0, -0.008)), r * 0.04)], 5)
        out.append(Piece("claws", v, f, mix(rgb("#0f8a5c"), rgb("#8affcf"), t[:, None])))
    return out


def sash():
    s = Shape("sash", step=0.0034)
    for z, tilt, t in ((1.092, 0.012, 0.022), (1.050, -0.014, 0.024), (1.008, 0.008, 0.023)):
        s.add(G.band(G.WAIST, t, lambda a, z=z, tilt=tilt: z + tilt * np.sin(a + 0.4), 0.029), 0.004)
    return s


def parts():
    """Shapes to be cut into planes: [(shape, faces to keep, mirrored)], and the pieces that are made of planes already."""
    skin, _, _, base, _ = G.head_parts()
    arms, coat = G.arms_shape(), G.coat_shape()
    base.locks = [clear_of_fan(line) for line, _ in base.locks]
    base.ops = base.ops[:2]  # the cap; the locks are made of planes below
    shapes = [(skin, 1900, True), (base, 260, True), (arms, 1700, False), (coat, 1500, False), (sash(), 420, False), (G.belts_shape(), 900, False),
        (G.metal_shape(coat), 900, False), (G.legs_shape(), 520, True), (G.boots_shape(), 1100, True)]
    teeth = Shape("teeth", step=0.004)
    teeth.add(G.ht([(0.10, 0.130, -0.222, 0.030), (0.228, 0.095, -0.258, 0.040), (0.286, 0.048, -0.268, 0.042), (0.300, 0, -0.271, 0.042), (0.286, -0.048, -0.268, 0.042), (0.228, -0.095, -0.258, 0.040), (0.10, -0.130, -0.222, 0.030)], flat=0.5, side=(1, 0, 0)))
    shapes.append((teeth, 60, True))
    skirt = LEATHER * 1.45
    made = eyes() + face(skin) + hair(base) + feelers() + claws(arms.tips)
    made.append(cloth("tails", G.tails(), 30, (0, 0.16, 0.36, 0.56, 0.76, 0.955, 1), 0.013, skirt, rgb("#38212c"), WORN, True, 0.016))
    made.append(cloth("collar", G.collar(), 16, (0, 0.45, 0.88, 1), 0.012, LEATHER * 1.5, rgb("#4a2a20"), WORN, False, 0.02))
    for s in (1, -1):
        made.append(cloth("collar", G.lapel(coat, s), 3, (0, 0.12, 0.20, 0.25, 0.31, 0.45, 0.72, 1), 0.012, LEATHER * 1.7, LEATHER, WORN, s > 0))
    for s, f in zip((1, -1), G.straps()):
        made.append(cloth("collar", f, 4, (0, 0.3, 0.6, 0.9, 1), 0.014, LEATHER * 1.7, LEATHER, WORN, s > 0, 0.12))
    made.append(cloth("sash_tail", G.sash_tail(), 5, (0, 0.12, 0.26, 0.40, 0.54, 0.68, 0.82, 0.94, 1), 0.009, CLOTH * 1.1, CLOTH * 0.62, LIT, True))
    def last(near):
        return light("skin", skin.cracks, near, 0.0040) + light("arms", arms.cracks, near, 0.0036)
    return shapes, made, last, arms, base


def colour(part, p, n):
    """One colour for each face of a shape, from its middle and where it looks."""
    x, y, z = p.T
    up, k = n[:, 2], len(p)
    if part in ("skin", "arms"):
        c = mix(SKIN, PALE, smooth(-0.5, 0.8, up * 0.5 + n[:, 0] * 0.5)[:, None])
        if part == "skin":
            q = ((p - AT) / S).T
            a = np.abs(q[1])
            on = q[0] > 0.1
            c = mix(c, rgb("#b0705f"), (0.30 * np.exp(-(((a - 0.17) / 0.06) ** 2 + ((q[2] + 0.13) / 0.05) ** 2)) * on)[:, None])
            lid = on & (a > 0.045) & (a < 0.235) & (q[2] > 0.012) & (q[2] < 0.085)
            c[lid] = mix(c[lid], rgb("#4a2c3c"), 0.60)
            mouth = on & (q[2] < G.upper(a) + 0.004) & (q[2] > G.lower(a) - 0.004) & (a < G.WIDE) & (q[0] < front_of_mouth(a))
            c[mouth] = rgb("#3a0f16")
        return c
    if part == "hair":
        return np.tile(rgb("#0c402c"), (k, 1))
    if part == "teeth":
        return np.tile(rgb("#fff6e6"), (k, 1))
    if part == "metal":
        return mix(rgb("#b07a24"), rgb("#ffe09a"), smooth(-0.3, 0.9, up * 0.6 + n[:, 0] * 0.5)[:, None])
    if part == "sash":
        return mix(CLOTH * 0.85, LIT, smooth(-0.4, 0.8, up)[:, None])
    if part == "trousers":
        return mix(rgb("#2c2733"), rgb("#544c5c"), smooth(-0.4, 1.0, up * 0.5 + n[:, 0] * 0.6)[:, None])
    base = {"coat": LEATHER * 1.35, "belts": rgb("#3a1c10"), "boots": rgb("#573421")}[part]
    c = mix(base * 0.85, base * 1.35, smooth(-0.4, 0.9, up * 0.7 + n[:, 0] * 0.3)[:, None])
    if part == "boots":
        c[z < 0.022] = rgb("#1c1210")
        c[z > 0.43] = c[z > 0.43] * 1.25
    return c


def front_of_mouth(a):
    return 0.318 - 0.9 * a ** 2


def weights(part, p):
    return G.weights(part, p)


def unseen(part, p):
    if part == "hair":
        return np.zeros(len(p), bool)
    return G.unseen(part, p)
