"""Carmesine in clean planes: a countess of the night, in a black gown that opens into the wings of a bat. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, bones, boot, cloth, ear, frame, hand, hoop, kite, leg_weights, limb_weights, lock, rope, sector_weights, shade, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, spline, tube, unit, vec

HELD = {}
H = Head(0.325, (0.030, 0, 1.790))
H.set_eyes((0.216, 0.126, -0.004), 0.100, 0.050, 0.036, 0.022)
SKIN, PALE = rgb("#a894ba"), rgb("#dccbe4")
INK = (rgb("#1b1426"), rgb("#4a3d62"), rgb("#8272a6"))
WINE = (rgb("#3c0814"), rgb("#8a1226"), rgb("#c0203a"))
FIRE = (rgb("#5c0a1c"), rgb("#b0182f"), rgb("#e83a50"))  # the ruby streaks: they tell her from her shadow in a fight
BLACK, SHEEN = rgb("#17131d"), rgb("#4b4159")
SILK, DEEP, HEM = rgb("#c01c34"), rgb("#6a0c20"), rgb("#332b3e")
RUBY, SPARK = rgb("#ea1434"), rgb("#ff6a68")
SILVER = rgb("#8a8298")
TORSO = [(0.96, 0.124, 0.172, -0.008), (1.05, 0.108, 0.150, -0.004), (1.15, 0.080, 0.106, 0.004), (1.27, 0.094, 0.130, 0.010), (1.39, 0.102, 0.148, 0.006), (1.48, 0.082, 0.154, -0.004), (1.545, 0.056, 0.102, -0.010), (1.60, 0.044, 0.056, -0.012)]
ARMS = {"l": (vec(-0.004, 0.166, 1.475), vec(-0.020, 0.325, 1.265), vec(0.085, 0.475, 1.110)),
        "r": (vec(-0.004, -0.166, 1.475), vec(0.030, -0.335, 1.255), vec(0.205, -0.435, 1.345))}
ROWS = spline(TORSO, 8)
ROWS = ROWS[np.argsort(ROWS[:, 0])]
SLIT = math.radians(24)  # where the gown opens


def on(a, z, more=0.0):
    """A point of the body at angle a (0 = front) and height z, and the way out of it."""
    rx, ry, cx = (float(np.interp(z, ROWS[:, 0], ROWS[:, i])) for i in (1, 2, 3))
    return vec(cx + math.cos(a) * (rx + more), math.sin(a) * (ry + more), z), unit((math.cos(a) / rx, math.sin(a) / ry, 0))


def head():
    s = Shape("skin", step=0.0023)
    s.add(H.ball((-0.075, 0, 0.150), (0.380, 0.300, 0.340)))
    s.add(H.ball((0.095, 0, -0.070), (0.262, 0.222, 0.300)), 0.10)
    for y in (1, -1):
        s.add(H.tube([(-0.05, y * 0.196, -0.11, 0.046), (0.03, y * 0.156, -0.240, 0.050), (0.16, y * 0.062, -0.340, 0.046), (0.24, 0, -0.372, 0.040)]), 0.075)
        s.add(H.ball((0.180, y * 0.140, -0.120), (0.098, 0.088, 0.085)), 0.050)  # full cheeks, no hollows under them
    s.add(H.ball((0.264, 0, -0.366), (0.042, 0.042, 0.038)), 0.030)
    s.add(H.ball((0.222, 0, -0.255), (0.108, 0.118, 0.104)), 0.040)
    for y in (1, -1):
        s.add(H.tube([(0.306, y * 0.03, 0.092, 0.020), (0.290, y * 0.13, 0.122, 0.022), (0.208, y * 0.218, 0.100, 0.020)]), 0.035)
        s.cut(H.ball((0.345, y * 0.130, 0.000), (0.080, 0.096, 0.060)), 0.018)
    s.add(H.tube([(0.300, 0, 0.060, 0.017), (0.332, 0, -0.030, 0.012), (0.368, 0, -0.100, 0.015)]), 0.014)
    for y in (1, -1):
        s.add(H.ball((0.338, y * 0.021, -0.114), (0.024, 0.014, 0.013)), 0.009)
    H.add_lids(s, 0.007, 0.011)
    s.add(tube([(-0.014, 0, 1.52, 0.056), (-0.012, 0, 1.60, 0.047), (0.0, 0, 1.70, 0.047)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.095, 0, 0.165), (0.400, 0.334, 0.362)))
    s.add(H.ball((-0.160, 0, -0.100), (0.290, 0.280, 0.330)), 0.06)
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.318 + 0.55 * np.maximum(0, np.abs(y) - 0.10), 0.03 - x), np.maximum(z - 0.02, -0.07 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def waves(part, start, end, w, looks, out, swing=0.040, bends=2.0, phase=0.0, k=1.0, via=()):
    """One long lock: from the root over the points of via down to its end, in soft waves."""
    line = [vec(*start), *(vec(*q) for q in via), vec(*end)]
    steps = np.cumsum([0.0] + [float(np.linalg.norm(b - a)) for a, b in zip(line[:-1], line[1:])])
    steps /= steps[-1]
    out = unit(out)
    path = np.array(line)
    n = 17
    smoothed = spline([(*q, 0.01) for q in path], 8)[:, :3] if len(path) > 2 else path
    along = np.linspace(0, 1, len(smoothed))
    points = []
    for i in range(n):
        t = i / (n - 1)
        p = np.array([np.interp(t, along, smoothed[:, j]) for j in range(3)])
        side = unit(np.cross(out, (0, 0, 1)))
        free_ = smooth(0.22, 0.60, t)
        q = (1.75 - p[2]) / 0.235 * math.tau + phase * 0.16
        p = p + side * swing * 0.62 * free_ * math.sin(q) + out * swing * (0.55 + 0.45 * math.sin(q + 1.2)) * free_
        wide = w * float(np.interp(t, (0, 0.12, 0.45, 0.75, 0.92, 1), (0.60, 0.95, 1.05, 0.95, 0.55, 0.05)))
        points.append((*p, wide))
    return strand(part, points, looks, 5, 0.50, tuple(out), k)


def mane():
    out = []
    c, big = vec(-0.095, 0, 0.165), vec(0.404, 0.338, 0.372)
    at = lambda x, y, z, m=1.0: vec(*H.h(*(c + unit((x, y, z)) * big * m)))
    part_y = 0.42  # the parting is over her left eye
    # the long curtain behind: black outside, wine inside
    for i in range(13):
        q = math.radians(94 + (266 - 94) * i / 12)
        x, y = math.cos(q), math.sin(q)
        root = at(x * 0.35 - 0.1, part_y * 0.35 + y * 0.35, 0.95, 1.00)
        over = at(x, y, 0.30, 1.07)
        nape = vec(-0.060 + x * 0.095, y * 0.128, 1.655)
        back = vec(-0.055 + x * 0.120, y * 0.172, 1.480)
        low = 1.120 + 0.050 * ((i * 5) % 4) / 3 + 0.06 * abs(y)
        end = vec(-0.085 + x * 0.120, y * 0.150, low)
        out.append(waves("tress_b", root, end, 0.040, FIRE if i in (3, 4, 9) else INK, (x, y, 0.15), 0.040, 2.1, i * 0.9, 0.85 + 0.45 * ((i * 4) % 7) / 6, (over, nape, back)))
    for i in range(10):
        q = math.radians(82 + (278 - 82) * i / 9)
        x, y = math.cos(q), math.sin(q)
        root = vec(-0.030 + x * 0.085, y * 0.092, 1.760)
        end = vec(-0.055 + x * 0.100, y * 0.165, 1.190 + 0.045 * (i % 3))
        out.append(waves("tress_b", root, end, 0.038, WINE, (x, y, 0), 0.026, 2.0, i * 1.3, 0.9 + 0.2 * (i % 2), (vec(-0.040 + x * 0.088, y * 0.108, 1.640), vec(-0.040 + x * 0.100, y * 0.160, 1.470))))
    # the great wave from the parting over her right side, falling in front of the shoulder
    for i, (x0, x1, y1, z1, tip, w) in enumerate((
            (0.72, 0.100, -0.120, 1.12, 0.045, 0.040), (0.55, 0.070, -0.165, 1.16, 0.0, 0.042), (0.35, 0.030, -0.195, 1.20, -0.01, 0.042),
            (0.10, -0.015, -0.200, 1.24, 0.0, 0.040), (0.80, 0.118, -0.080, 1.22, 0.02, 0.030))):
        root = at(x0 * 0.9, part_y * 0.55, 0.95 - 0.25 * x0, 1.0)
        lift = at(x0 * 0.85 + 0.05, -0.35, 0.78 - 0.1 * x0, 1.13)
        side = at(x0 * 0.62 + 0.12, -0.98, 0.08, 1.13)
        jaw = vec(0.030 + 0.048 * x0, -0.122 - 0.006 * i, 1.650)
        chest = vec(0.030 + 0.070 * x0, -0.135 - 0.020 * (i % 4), 1.470)
        out.append(waves("tress_r", root, (x1, y1, z1), w, FIRE if i in (1, 2) else INK, (0.45, -1, 0.1), 0.040, 2.2, 0.5 + i * 0.7, 1.0 + 0.30 * ((i * 2) % 3) / 2, (lift, side, jaw, chest)))
    for i in range(4):
        x0 = 0.25 + 0.17 * i
        root = vec(0.010 + 0.030 * i, -0.100, 1.740)
        out.append(waves("tress_r", root, (0.045 + 0.020 * i, -0.150 + 0.018 * i, 1.19 + 0.03 * (i % 2)), 0.032, WINE, (0.2, -1, 0), 0.030, 2.1, 1.0 + i, 1.0, (vec(0.020 + 0.02 * i, -0.112, 1.640), vec(0.030 + 0.02 * i, -0.130, 1.470))))
    # her left side: swept behind the ear
    for i, x0 in enumerate((0.75, 0.55, 0.32, 0.08)):
        root = at(x0 * 0.95, part_y * 0.75, 0.92 - 0.25 * x0, 1.0)
        side = at(x0 * 0.55 - 0.02, 0.95, 0.42 - 0.08 * i, 1.07)
        behind = at(-0.42, 0.92, 0.02 - 0.05 * i, 1.09)
        down = vec(-0.045 - 0.012 * i, 0.130, 1.620)
        shoulder = vec(-0.045 - 0.018 * i, 0.170, 1.480)
        out.append(waves("tress_l", root, (-0.035 - 0.030 * i, 0.185 - 0.01 * i, 1.24 - 0.02 * i), 0.037, FIRE if i == 1 else INK, (-0.2, 1, 0.1), 0.036, 2.2, i * 0.8, 0.95 + 0.35 * (i % 2), (side, behind, down, shoulder)))
    for i in range(6):  # over the parting, so that no skin is seen from above
        t = i / 5
        a = c + unit((0.78 - 1.25 * t, part_y * 0.50, 0.90)) * big * 1.00
        for w in (1, -1):
            b = c + unit((0.70 - 1.20 * t, part_y * 0.50 + w * 0.50, 0.86)) * big * 1.10
            d = c + unit((0.56 - 1.15 * t, part_y * 0.50 + w * 1.10, 0.50)) * big * 1.08
            out.append(lock(H, c, [(*a, 0.050), (*b, 0.082), (*d, 0.060)], FIRE if i in (1, 2) and w < 0 else (INK[0], INK[1], INK[2]), k=0.95 + 0.3 * (i % 2), flat=0.45, up=(0, w * 0.5, 1)))
    # the volume on the crown
    for i in range(9):
        q = math.radians(-70 + 220 * i / 8 + 90)
        x, y = math.cos(q), math.sin(q)
        points = [(*(c + unit((0.45 - 0.11 * i, part_y * 0.75, 0.9)) * big * 1.0), 0.045), (*(c + unit((x * 0.45 - 0.05, y * 0.5 + 0.05, 0.80)) * big * 1.09), 0.085), (*(c + unit((x, y, 0.38)) * big * 1.08), 0.088), (*(c + unit((x, y, -0.05)) * big * 1.05), 0.055)]
        if x < 0.45:
            out.append(lock(H, c, points, FIRE if i == 6 else INK, k=0.9 + 0.35 * ((i * 4) % 5) / 4, flat=0.42, up=(x, y, 0.5)))
    return out


def bat(part, c, out_, up, wide, looks, glow=True, lift=0.35):
    """A little bat of cut ruby: two wings of three panels and a pointed body."""
    u, a, n = frame(up, out_)
    c = vec(*c)
    made = []
    for s in (1, -1):
        at = lambda x, z, y=0.0: c + a * s * wide * x + u * wide * z + n * wide * y
        edge = [at(0.06, 0.12), at(0.42, 0.36 + lift * 0.3, 0.10), at(1.0, 0.42 + lift, -0.05), at(0.82, 0.10, 0.02), at(0.60, 0.16, 0.06), at(0.42, -0.10, 0.08), at(0.24, 0.02, 0.05), at(0.06, -0.16)]
        v = edge + [q - n * wide * 0.035 for q in edge]
        m = len(edge)
        front = [(0, 1, 5, 6), (0, 6, 7), (1, 4, 5), (1, 2, 4), (2, 3, 4)]
        f = front + [tuple(m + i for i in one[::-1]) for one in front] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
        tone = [0.9, 0.7, 1.15, 0.85, 1.1]
        colours = [mix(looks[0], looks[1], k - 0.6) for k in tone] * 2 + [looks[1]] * m
        made.append(Piece(part, v, f, np.array(colours), glow))
        v, f, _ = rope([(*at(0.05, 0.20), 0.05 * wide), (*at(0.10, 0.44), 0.004 * wide)], 4)
        made.append(Piece(part, v, f, looks[1], glow))
    v, f, t = rope([(*(c - u * wide * 0.34), 0.01 * wide), (*(c - u * wide * 0.10), 0.13 * wide), (*(c + u * wide * 0.12), 0.11 * wide), (*(c + u * wide * 0.26), 0.05 * wide)], 5)
    made.append(Piece(part, v, f, mix(looks[0], looks[1], (0.2 + 0.6 * (np.arange(len(f)) % 2))[:, None]), glow))
    return made


def drop(part, c, size, glow=True, up=(0, 0, 1)):
    """A cut ruby in the shape of a drop."""
    d, c = unit(up), vec(*c)
    v, f, _ = rope([(*(c - d * size * 0.85), size * 0.16), (*(c - d * size * 0.35), size * 0.60), (*(c + d * size * 0.15), size * 0.44), (*(c + d * size * 1.25), size * 0.02)], 6)
    shine = np.array([(0.05, 0.75, 0.25, 0.55, 0.0, 0.35)[i % 6] for i in range(len(f))])
    return Piece(part, v, f, mix(RUBY * 0.85, SPARK, shine[:, None]), glow)


def bodice():
    s = Shape("bodice", step=0.0034)
    s.add(loft(TORSO, 0.011))
    for y in (1, -1):
        s.add(ball((0.068, y * 0.064, 1.372), (0.062, 0.067, 0.068)), 0.032)
    def high(p):
        a = np.abs(np.arctan2(p[:, 1], p[:, 0]))
        y = np.abs(p[:, 1])
        front = 1.400 + 0.036 * np.exp(-((y - 0.075) / 0.040) ** 2) + 0.03 * smooth(0.09, 0.14, y)
        return np.where(a < 1.5, front, mix(front, 1.400, smooth(1.5, 2.6, a))) - p[:, 2]
    s.cut((high, vec(-0.3, -0.3, 1.34), vec(0.3, 0.3, 1.7)), 0.003)
    return s


def bare():
    s = Shape("arms", step=0.0025)
    s.add(loft(TORSO))
    for y in (1, -1):
        s.add(ball((0.058, y * 0.060, 1.380), (0.056, 0.060, 0.060)), 0.034)
    for name, (a, e, w) in ARMS.items():
        y = 1 if name == "l" else -1
        s.add(tube([(-0.008, y * 0.06, 1.540, 0.034), (-0.006, y * 0.112, 1.520, 0.042), (*a, 0.050)], 4), 0.025)
        s.add(tube([(*a, 0.050), (*(a + (e - a) * 0.45), 0.044), (*e, 0.038), (*(e + (w - e) * 0.35), 0.040), (*w, 0.027)], 5), 0.022)
        s.add(tube([(*(a + unit(e - a) * 0.062), 0.0535), (*(a + (e - a) * 0.50), 0.0465), (*(a + (e - a) * 0.9), 0.041)], 2), 0.0)  # the edge of the sleeve
        s.add(tube([(*(w - unit(w - e) * 0.030), 0.032), (*(w - unit(w - e) * 0.006), 0.034)], 1), 0.002)
    hand(s, ARMS["r"][2], unit((0.72, -0.35, 0.30)), (-0.25, 0.05, 1), ((0.12, 0.14, 0.10), (0.20, 0.24, 0.16), (0.32, 0.34, 0.2), (0.44, 0.44, 0.3)), (0.24, 0.10, 0.10, 0.30), 1, 1.02)
    hand(s, ARMS["l"][2], unit((0.55, 0.62, -0.50)), (0.1, -0.45, -1), ((0.10, 0.12, 0.10), (0.18, 0.20, 0.14), (0.26, 0.28, 0.2), (0.34, 0.34, 0.2)), (0.22, 0.08, 0.08, 0.26), -1, 1.02)
    return s


def legs():
    s = Shape("trousers", step=0.0044)
    for y in (1, -1):
        s.add(tube([(-0.006, y * 0.080, 0.96, 0.086), (0.010, y * 0.092, 0.74, 0.073), (0.018, y * 0.096, 0.52, 0.054), (0.002, y * 0.098, 0.40, 0.053), (-0.006, y * 0.100, 0.28, 0.048)], 5), 0.02)
    return s


def boots():
    s = Shape("boots", step=0.0036)
    for y in (1, -1):
        boot(s, y * 0.100, 0.84, 0.430, 0.062)
    return s


def gown(more=0.0):
    """To the ground in deep folds, open in front of her left leg."""
    def f(u, v):
        gap = 0.03 + 0.62 * smooth(0.18, 1.0, v)
        a = SLIT + gap + (math.tau - 2 * gap) * u
        k = v ** 1.35
        fold = np.sin(a * 8 + 0.4) * 0.7 + np.sin(a * 5 - 1.0) * 0.3
        r = 0.010 + 0.300 * k + 0.050 * fold * smooth(0.25, 1, v) + more
        edge = np.minimum(u, 1 - u)
        r = r + 0.045 * smooth(0.10, 0.0, edge) * smooth(0.3, 1, v)  # the edges turn outwards
        z = 1.080 - 1.045 * v + 0.014 * fold * smooth(0.5, 1, v)
        return np.stack([-0.004 - 0.050 * k + np.cos(a) * (0.106 + r), np.sin(a) * (0.146 + r), z], 1)
    return f


def skirt():
    p = cloth("gown", gown(), 46, (0, 0.07, 0.16, 0.30, 0.40, 0.48, 0.56, 0.64, 0.72, 0.80, 0.88, 0.955, 1), 0.024, SHEEN * 0.62, SILK, rgb("#8a1428"), True, 0.022)
    middle = np.array([p.v[list(f)].mean(0) for f in p.f])
    a = np.arctan2(middle[:, 1], middle[:, 0])
    fold = np.sin(a * 8 + 0.4) * 0.7 + np.sin(a * 5 - 1.0) * 0.3
    p.c = np.clip(p.c * (0.94 + 0.26 * fold)[:, None], 0, 1)
    outside = p.c[:, 0] < SILK[0] * 0.5
    dye = smooth(0.62, 0.06, middle[:, 2] - 0.20 * np.sin(a * 8 + 0.4)) ** 1.3  # crimson climbs the folds from the hem, like flames
    p.c[outside] = mix(p.c[outside], mix(SILK, RUBY, 0.45) * (0.90 + 0.14 * fold[outside])[:, None], dye[outside][:, None])
    return [p]


def wing(s):
    """A panel of the gown like the wing of a bat: bones of black velvet, crimson between them."""
    part = "pinion_" + ("l" if s > 0 else "r")
    hip, wrist = vec(-0.015, s * 0.150, 1.055), vec(-0.060, s * 0.500, 0.985)
    tips = [vec(-0.060, s * 0.240, 0.560), vec(-0.070, s * 0.375, 0.440), vec(-0.095, s * 0.560, 0.330), vec(-0.170, s * 0.690, 0.270)]
    marks = (0.0, 0.34, 0.68, 1.0)
    def f(u, v):
        t = np.array(u, F)
        top = hip + np.outer(t, wrist - hip) + np.outer(-0.090 * np.sin(t * math.pi), (0, 0, 1)) + np.outer(0.045 * np.sin(t * math.pi), (1, 0, 0))
        low = np.stack([np.interp(t, marks, [q[i] for q in tips]) for i in range(3)], 1)
        gap = np.zeros(len(t), F)
        for a, b in zip(marks[:-1], marks[1:]):
            inside = (t >= a) & (t <= b)
            gap = np.where(inside, np.maximum(0, np.sin((t - a) / (b - a) * math.pi)) ** 0.8, gap)
        low = low + np.outer(gap * 0.120, (0, 0, 1))
        belly = np.sin(v * math.pi) * (0.030 + 0.035 * gap)
        return top + (low - top) * v[:, None] + np.outer(belly, (-0.9, 0, 0))
    out = []
    p = cloth(part, f, 12, (0, 0.25, 0.5, 0.75, 1), 0.009, SILK, SHEEN * 0.55, DEEP * 0.8, s > 0)
    middle = np.array([p.v[list(one)].mean(0) for one in p.f])
    p.c = np.clip(p.c * mix(0.72, 1.15, np.clip((1.05 - middle[:, 2]) / 0.6, 0, 1))[:, None], 0, 1)
    out.append(p)
    roots = [hip, hip + (wrist - hip) * 0.60 + vec(0.03, 0, -0.085), wrist, wrist]
    for i, (a, b) in enumerate(zip(roots, tips)):
        if i == 0:
            continue
        mid = (a + b) / 2 + vec(-0.030, s * 0.022 * i, 0.010)
        r = (0, 0.0100, 0.0120, 0.0200)[i]
        out.append(strand(part, [(*a, r), (*mid, r * 0.95), (*(b + (mid - b) * 0.25), r * 0.7), (*(b - vec(0, 0, 0.030)), 0.001)], [SHEEN, SHEEN * 0.9, BLACK * 1.6], 5, 0.8, (1, 0, 0)))
    top = [hip + (wrist - hip) * t + vec(0.045 * math.sin(t * math.pi), 0, -0.090 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 7)]
    out.append(strand(part, [(*q, 0.0165 + 0.004 * math.sin(i)) for i, q in enumerate(top)], [SHEEN * 1.05, SHEEN * 0.85], 5, 1.0, (1, 0, 0)))
    out.append(strand(part, [(*(wrist + vec(0, -s * 0.010, -0.020)), 0.022), (*(wrist + vec(0.008, s * 0.010, 0.030)), 0.018), (*(wrist + vec(0.030, s * 0.030, 0.075)), 0.009), (*(wrist + vec(0.060, s * 0.035, 0.105)), 0.001)], [SHEEN, SILVER * 0.8, SILVER], 5, 0.9, (1, 0, 0)))
    return out


def drapes():
    """The fold around the shoulders, and the sleeves that hang from her elbows."""
    out = []
    n = 26
    for layer, (drop_, more, r, tone) in enumerate(((0.0, 0.020, 0.021, 1.0), (-0.030, 0.028, 0.020, 0.80))):
        line = []
        for i in range(n):
            q = i / n * math.tau
            c, s = math.cos(q), math.sin(q)
            line.append(vec(-0.004 + c * (0.118 + more - 0.012 * abs(s)), s * (0.218 + more), 1.418 + drop_ + 0.022 * s * s - 0.018 * max(0, c) * math.exp(-(s / 0.25) ** 2)))
        v, f, k = [], [], []
        for i, p in enumerate(line):
            d = unit(line[(i + 1) % n] - line[i - 1])
            o = unit(np.cross(d, (0, 0, 1)))
            up = np.cross(o, d)
            for j in range(5):
                q = j / 5 * math.tau
                v.append(p + o * math.cos(q) * r * 0.75 + up * math.sin(q) * r * 1.25)
        for i in range(n):
            for j in range(5):
                f.append((i * 5 + j, i * 5 + (j + 1) % 5, ((i + 1) % n) * 5 + (j + 1) % 5, ((i + 1) % n) * 5 + j))
                k.append(mix(BLACK, SHEEN, (0.55, 0.95, 0.45, 0.10, 0.2)[j]) * tone * (1.0 + 0.16 * (i % 2)))
        out.append(Piece("drape", v, f, np.array(k) if layer else np.clip(mix(DEEP, RUBY, 0.55) * (np.array(k) / SHEEN.mean()).clip(0.55, 1.35), 0, 1)))
    for name, (a, e, w) in ARMS.items():
        s = 1 if name == "l" else -1
        def f(u, v, a=a, e=e, w=w, s=s):
            top = np.where((u < 0.5)[:, None], a + np.outer(0.55 + 0.9 * u, e - a), e + np.outer(1.5 * (u - 0.5), w - e))
            long = 0.34 * np.sin(np.clip(u * 0.94 + 0.03, 0, 1) * math.pi) ** 1.2
            q = top + np.outer(-long * v - 0.020, (0, 0, 1)) + np.outer(0.030 * np.sin(u * 9) * v, (0.6, s * 0.8, 0))
            return q + np.outer(v * long * 0.18, (-1, s * 0.25, 0))
        out.append(cloth("sleeve_" + name, f, 8, (0, 0.5, 0.9, 1), 0.007, SHEEN * 0.60, SILK * 0.92, HEM, s < 0))
    return out


def jewels():
    out = []
    band_ = [(*(vec(-0.013 + math.cos(q) * 0.053, math.sin(q) * 0.053, 1.612 + 0.010 * math.cos(q) * -1)), ) for q in np.linspace(0, math.tau, 15)[:-1]]
    v, f, k = [], [], []
    for p in band_:
        p = vec(*p)
        o = unit((p - vec(-0.013, 0, p[2])))
        v += [p - vec(0, 0, 0.017), p + o * 0.005 - vec(0, 0, 0.015), p + o * 0.005 + vec(0, 0, 0.015), p + vec(0, 0, 0.017)]
    m = len(band_)
    for i in range(m):
        for j in range(3):
            f.append((i * 4 + j, i * 4 + j + 1, ((i + 1) % m) * 4 + j + 1, ((i + 1) % m) * 4 + j))
            k.append(BLACK * 1.1 if j != 1 else mix(BLACK, SHEEN, 0.35 + 0.3 * (i % 2)))
    out.append(Piece("jewel", v, f, np.array(k)))
    out.append(kite("jewel", (0.044, 0, 1.600), (1, 0, 0), (0, 0, 1), 0.020, 0.024, 0.024, 0.008, SILVER, SILVER * 1.3))
    out.append(drop("jewel", (0.052, 0, 1.598), 0.015))
    out.append(drop("jewel", (0.060, 0, 1.538), 0.030, up=(-0.35, 0, 1)))
    for z, size in ((1.405, 0.030), (1.345, 0.020)):  # on the bodice
        p, n = on(0.0, z, 0.016 + (0.010 if z > 1.38 else 0.020))
        out.append(kite("jewel", p, (1, 0, 0.05), (0, 0, 1), size * 0.72, size * 1.2, size * 1.2, 0.012, RUBY * 0.8, RUBY))
        out.append(drop("jewel", p + n * 0.010, size * 0.45))
    for s in (1, -1):  # silver tendrils, and a pointed edge of the corset
        for z0, turn, long in ((1.300, 0.10, 0.10), (1.225, 0.08, 0.085), (1.150, 0.07, 0.07)):
            line = []
            for i in range(7):
                t = i / 6
                a = s * (turn + long * 5.2 * t)
                p, _n = on(a, z0 + 0.050 * math.sin(t * 4.2), 0.014)
                line.append((*p, 0.0058 * (1 - 0.75 * t)))
            out.append(strand("jewel", line, [SILVER, SILVER * 0.75], 4, 0.6, (1, 0, 0)))
        line = [(*on(s * q, z, 0.017)[0], r) for q, z, r in ((0.0, 0.985, 0.012), (0.45, 1.045, 0.011), (1.1, 1.085, 0.011), (2.1, 1.085, 0.011), (math.pi, 1.080, 0.011))]
        out.append(strand("jewel", line, [SHEEN, SHEEN * 1.2], 5, 0.7, (0, 0, 1)))
        out.append(hoop("jewel", H.h(0.000, s * 0.298, -0.145), (1, 0, 0), 0.007, 0.0022, 7, 3, SILVER * 1.2))
        out.append(drop("earring", H.h(0.000, s * 0.302, -0.235), 0.019))
    for m in (1, -1):  # the tops of the boots
        out.append(hoop("boots", (-0.006, m * 0.100, 0.436), (0, 0, 1), 0.066, 0.0100, 10, 4, SHEEN * 1.15))
    line = [(*on(0.0, z, 0.013 + m)[0], r) for z, m, r in ((1.31, 0.006, 0.004), (1.22, 0, 0.007), (1.12, 0.0, 0.007), (1.00, 0.002, 0.003))]
    out.append(strand("jewel", line, [SILVER * 0.9, SILVER * 0.7], 4, 0.7, (1, 0, 0)))
    return out


def parts():
    skin, body, arms = head(), bodice(), bare()
    front = H.front(skin)
    shapes = [(skin, 1700, True), (scalp(), 620, True), (body, 800, False), (arms, 2000, False), (legs(), 420, True), (boots(), 620, True)]
    made = H.eyes([(85, 34, "#f4eaf2", False), (34, 29, "#4a0414", False), (29, 12, "#ff2038", True), (12, 9, "#ff9a8a", True), (9, 0, "#22040c", True)])
    made += H.lashes(front, "#0e0a14", 1.25, 0.040)
    made += H.line(front, [(0.046, 0.108, 0.006), (0.090, 0.132, 0.011), (0.150, 0.166, 0.010), (0.205, 0.164, 0.006), (0.250, 0.132, 0.002)], "#16101c", 0.5, 4, 0.003)
    made += H.line(front, [(0.0, -0.216, 0.012), (0.024, -0.209, 0.014), (0.064, -0.212, 0.009), (0.112, -0.184, 0.002)], "#960e28", 0.8, 4, 0.0)
    made += H.line(front, [(0.0, -0.251, 0.019), (0.036, -0.245, 0.017), (0.084, -0.212, 0.004)], "#c41c36", 0.9, 4, 0.0)
    made += H.line(front, [(0.0, -0.231, 0.004), (0.052, -0.224, 0.005), (0.122, -0.176, 0.003)], "#3a0612", 0.6, 4, 0.004)
    for s in (1, -1):  # the tips of two fangs
        y, z = s * 0.044, -0.226
        x = front(y, z)
        v, f, _ = rope([(*H.h(x + 0.006, y, z + 0.002), 0.0024), (*H.h(x + 0.010, y, z - 0.022), 0.0004)], 4)
        made.append(Piece("eyes", v, f, rgb("#fff6ee")))
        made.append(ear("eyes", H.h(-0.035, s * 0.296, -0.050), H.h(-0.110, s * 0.372, 0.170), (1, s * 0.6, 0.0), 0.036, mix(SKIN, PALE, 0.60), rgb("#8a6a90"), 0.008))
    made += mane() + skirt() + wing(1) + wing(-1) + drapes() + jewels()
    made += bat("hair", H.h(0.150, 0.315, 0.330), (0.50, 0.85, 0.25), (-0.30, -0.10, 1), 0.085, (rgb("#9a1024"), rgb("#f04a50")), False)
    palm = ARMS["r"][2] + vec(0.055, -0.030, 0.0)
    for name, (x, y, z), size in (("float_a", (0.010, -0.005, 0.170), 0.040), ("float_b", (-0.045, -0.060, 0.255), 0.020), ("float_c", (0.055, 0.050, 0.245), 0.017), ("float_d", (0.050, -0.055, 0.110), 0.015)):
        made.append(drop(name, palm + vec(x, y, z), size))
    for q, r, z, size in ((0.4, 0.72, 1.62, 0.105), (2.6, 0.78, 1.30, 0.085), (4.5, 0.70, 1.78, 0.070)):  # they circle around her
        o = vec(math.cos(q), math.sin(q), 0)
        d = vec(-math.sin(q), math.cos(q), 0)
        made += bat("spin", o * r + vec(0, 0, z), d * -1 + vec(0, 0, 0.5), unit(d * -0.5 + vec(0, 0, 0.9)), size, (RUBY * 0.8, SPARK))
    return shapes, made, lambda near: [], []


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms", "trousers"):
        c = shade(SKIN, PALE, n, 0.45, 0.55, -0.6, 0.7)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            lid = (q[0] > 0.1) & (a > 0.040) & (a < 0.240) & (q[2] > 0.010) & (q[2] < 0.086)
            c[lid] = mix(c[lid], rgb("#6a2a4a"), 0.50)
            c = mix(c, rgb("#c47c98"), (0.35 * np.exp(-(((a - 0.19) / 0.05) ** 2 + ((q[2] + 0.13) / 0.05) ** 2)) * (q[0] > 0.1))[:, None])
        elif part == "arms":
            for name, (a, e, w) in ARMS.items():
                mine = ((y > 0) == (name == "l")) & (np.abs(y) > 0.155)
                d = unit(w - e)
                sleeve = mine & ((p - w) @ d < 0.002) & ((p - a) @ unit(e - a) > 0.056)
                c[sleeve] = shade(BLACK, SHEEN, n[sleeve], 0.6, 0.4, -0.3, 1.0)
                nails = mine & ((p - w) @ d > 0.128)
                c[nails] = rgb("#a0102a")
        return c
    if part == "hair":
        return shade(INK[0], INK[1], n)
    if part == "bodice":
        c = shade(BLACK, SHEEN, n, 0.45, 0.55, -0.4, 1.0)
        a = np.degrees(np.arctan2(y, x))
        seam = np.abs(((np.abs(a) + 14) % 36) - 18) < 2.6
        c[seam] = c[seam] * 0.72
        return c
    c = shade(BLACK, SHEEN * 1.05, n, 0.4, 0.6, -0.3, 1.0)
    c[z < 0.022] = rgb("#0c0a10")
    return c


def skeleton():
    hang = {"gown_f": (0.09, 0, 1.06), "gown_l": (0, 0.13, 1.06), "gown_b": (-0.10, 0, 1.06), "gown_r": (0, -0.13, 1.06), "spin": (0, 0, 1.050),
            "pinion_l": (-0.01, 0.150, 1.050), "pinion_r": (-0.01, -0.150, 1.050), "tress_b": (-0.07, 0, 1.72), "tress_l": (-0.02, 0.10, 1.72), "tress_r": (0.03, -0.11, 1.72)}
    palm = ARMS["r"][2] + vec(0.055, -0.030, 0.14)
    for name in ("float_a", "float_b", "float_c", "float_d"):
        hang[name] = tuple(palm)
    joints, parents = bones(ARMS, 1.02, (-0.004, 0, 1.64), (0, 0.084, 0.96), (0.018, 0.096, 0.500), hang)
    for name in ("float_a", "float_b", "float_c", "float_d"):
        parents[name] = "fore_r"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes", "earring"):
        return {"head": one}
    if part == "skin":
        w = smooth(1.58, 1.66, z)
        return {"head": w, "body": 1 - w}
    if part[:6] == "tress_":
        w = smooth(1.74, 1.62, z)
        return {"head": 1 - w, part: w}
    if part == "spin" or part[:6] in ("float_", "pinion"):
        return {part: one}
    if part == "arms":
        return limb_weights(p, ARMS, TORSO, 0.0, 0.052, 0.026)
    if part == "drape":
        out = smooth(0.120, 0.215, np.abs(y)) * 0.62
        return {"body": 1 - out, "arm_l": out * (y > 0), "arm_r": out * (y <= 0)}
    if part[:7] == "sleeve_":
        a, e, w = ARMS[part[-1]]
        d = unit(w - e)
        k = smooth(-0.05, 0.05, (p[:, :2] - e[:2]) @ d[:2])
        return {"arm_" + part[-1]: 1 - k, "fore_" + part[-1]: k}
    if part in ("trousers", "boots"):
        return leg_weights(p, 0.92, 0.500, hard=part != "trousers")
    if part == "gown":
        return sector_weights(p, ("gown_f", "gown_l", "gown_b", "gown_r", "gown_f"), (45, 135, 225, 315, 360), 1.04, 0.24, 28)
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.14) & (q[2] > -0.05) | (q[2] > 0.44) | (z < 1.56)
    if part == "trousers":
        return (z < 0.38) | (z > 0.94)
    if part == "bodice":
        return z < 1.00
    if part == "arms":
        return (z < 1.34) & (np.abs(y) < 0.13)
    return np.zeros(len(p), bool)
