"""Aurelin in clean planes: the painter of the northern lights, a long white coat, a big brush and two curtains of aurora. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, around, bones, boot, button, cloth, free, grip, hand, hoop, kite, leg_weights, limb_weights, rope, sector_weights, shade, slab, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, spline, tube, unit, vec

HELD = {"brush": ("arms",)}
H = Head(0.300, (0.030, 0, 1.742))
H.set_eyes((0.214, 0.126, 0.000), 0.098, 0.040, 0.030, 0.020)
SKIN, PALE = rgb("#747c90"), rgb("#c6ccda")
COAT, WHITE, INSIDE, SILVER = rgb("#98a2bc"), rgb("#f6f8ff"), rgb("#5c6484"), rgb("#b4bccc")
CLOTH, GREY = rgb("#1e1e28"), rgb("#555766")
LEATHER, TAN = rgb("#2c1c18"), rgb("#7a5240")
WOOD = [rgb("#5a3018"), rgb("#8a5030"), rgb("#6a3c20")]
HAIR, SHEEN = rgb("#a4accc"), rgb("#ffffff")
GREEN, BLUE, VIOLET = rgb("#2ee89a"), rgb("#3a9cff"), rgb("#a85cff")
TINTS = (GREEN, BLUE, VIOLET)
TORSO = [(0.90, 0.104, 0.140, -0.004), (1.00, 0.090, 0.122, 0.000), (1.12, 0.098, 0.138, 0.004), (1.26, 0.116, 0.176, 0.010), (1.38, 0.114, 0.194, 0.002), (1.47, 0.084, 0.166, -0.010), (1.53, 0.056, 0.094, -0.014)]
HOLD, AXIS, FAT = vec(0.235, -0.455, 0.925), unit((-0.62, 0.20, 0.72)), 0.0165
ARMS = {"l": (vec(-0.004, 0.216, 1.435), vec(-0.110, 0.385, 1.185), vec(-0.235, 0.165, 1.075)),
        "r": (vec(-0.004, -0.216, 1.435), vec(0.000, -0.385, 1.180), None)}
GRIP = (0.25, -1, 0.15)
ARMS["r"] = (*ARMS["r"][:2], grip(Shape(""), HOLD, AXIS, FAT, GRIP, 1.10, -1))
UP = vec(0, 0, 1)


def head():
    """Calm and proud, half a smile."""
    s = Shape("skin", step=0.0021)
    s.add(H.ball((-0.075, 0, 0.150), (0.385, 0.300, 0.340)))
    s.add(H.ball((0.085, 0, -0.090), (0.258, 0.208, 0.315)), 0.10)
    for y in (1, -1):
        s.add(H.tube([(-0.05, y * 0.210, -0.12, 0.048), (0.02, y * 0.176, -0.295, 0.046), (0.17, y * 0.078, -0.420, 0.044), (0.25, 0, -0.442, 0.046)]), 0.06)
        s.add(H.ball((0.198, y * 0.170, -0.085), (0.078, 0.076, 0.055)), 0.030)
        s.add(H.ball((0.190, y * 0.130, -0.230), (0.090, 0.080, 0.110)), 0.040)  # no hollow cheeks
    s.add(H.ball((0.272, 0, -0.430), (0.050, 0.056, 0.044)), 0.022)
    s.add(H.ball((0.222, 0, -0.272), (0.108, 0.134, 0.118)), 0.034)
    for y in (1, -1):
        s.add(H.tube([(0.314, y * 0.03, 0.088, 0.028), (0.296, y * 0.13, 0.114, 0.030), (0.212, y * 0.220, 0.092, 0.026)]), 0.022)
        s.cut(H.ball((0.345, y * 0.130, 0.000), (0.085, 0.100, 0.064)), 0.016)
    s.add(H.tube([(0.302, 0, 0.070, 0.026), (0.344, 0, -0.025, 0.019), (0.394, 0, -0.118, 0.022)]), 0.014)
    for y in (1, -1):
        s.add(H.ball((0.350, y * 0.030, -0.136), (0.031, 0.020, 0.018)), 0.008)
    s.cut(H.tube([(0.282, 0.100, -0.228, 0.004), (0.322, 0.036, -0.264, 0.008), (0.330, 0, -0.262, 0.008), (0.322, -0.036, -0.262, 0.008), (0.280, -0.096, -0.244, 0.004)]), 0.004)
    H.add_lids(s, 0.007, 0.012)
    s.add(tube([(-0.020, 0, 1.44, 0.066), (-0.012, 0, 1.53, 0.053), (0.002, 0, 1.635, 0.053)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.090, 0, 0.190), (0.400, 0.330, 0.345)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.365 + 1.1 * np.maximum(0, np.abs(y) - 0.03), 0.02 - x), np.maximum(z - 0.06, -0.10 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.50))), 0.004)
    return s


def hair():
    """Parted in the middle, blown to his left; the ends are dipped in paint."""
    out = []
    rng = np.random.default_rng(21)
    def one(part, points, tint, k=1.0, up=None, flat=0.45):
        looks = [HAIR, SHEEN, SHEEN * 0.97, mix(SHEEN, tint, 0.65), tint * 1.05]
        out.append(strand(part, [(*H.h(*p[:3]), p[3] * H.S) for p in points], looks, 5, flat, up, k, False, 2))
    for s in (1, -1):  # two locks that frame the face
        one("hairfront", [(0.205, s * 0.020, 0.500, 0.050), (0.255, s * 0.130, 0.420, 0.082), (0.190, s * 0.262, 0.210, 0.080), (0.115, s * 0.318, -0.060, 0.066), (0.090, s * 0.335, -0.330, 0.048), (0.120, s * 0.320, -0.560, 0.020), (0.150, s * 0.300, -0.660, 0.002)], TINTS[1 if s > 0 else 0], 0.98, (0.7, s, 0.2))
        one("hairfront", [(0.140, s * 0.030, 0.530, 0.055), (0.165, s * 0.200, 0.440, 0.092), (0.070, s * 0.335, 0.190, 0.092), (-0.010, s * 0.370, -0.120, 0.080), (-0.050, s * 0.390, -0.420, 0.058), (-0.030, s * 0.380, -0.680, 0.026), (0.010, s * 0.360, -0.800, 0.002)], TINTS[0 if s > 0 else 2], 0.90, (0.3, s, 0.2))
    for i in range(7):  # combed back over the crown
        a = math.radians(-78 + 26 * i)
        y = math.sin(a)
        one("hairfront", [(0.105, y * 0.10, 0.525, 0.060), (-0.060, y * 0.220, 0.560 - 0.06 * abs(y), 0.098), (-0.290, y * 0.300, 0.440 - 0.10 * abs(y), 0.108), (-0.440, y * 0.300, 0.170, 0.100), (-0.485, y * 0.280, -0.120, 0.070)], SHEEN, 0.90 + 0.05 * (i % 3), (-0.2, y, 1))
    k = 0
    for row, (z, count, long) in enumerate(((0.30, 5, 2.15), (0.08, 6, 2.00), (-0.14, 5, 1.70))):
        for i in range(count):
            t = i / (count - 1) * 2 - 1
            j = rng.uniform(-1, 1, 5)
            root = vec(-0.370 + 0.10 * t * t, t * 0.285, z)
            flow = unit((-0.92 + 0.12 * j[0], 0.62 + 0.16 * j[1] + 0.12 * t, -0.30 + 0.16 * row * -1 + 0.24 * j[2]))
            side = unit(np.cross(flow, UP))
            up = np.cross(side, flow)
            points = []
            for q, r in ((0, 0.085), (0.14, 0.112), (0.34, 0.108), (0.54, 0.084), (0.72, 0.058), (0.87, 0.030), (1.0, 0.003)):
                drop = vec(-0.06, 0, -0.34) * math.sin(min(1, q * 2) * math.pi / 2) * (0.6 + 0.3 * row)
                curl = up * (0.30 * max(0, q - 0.55) ** 1.4 * (2.4 + j[3]) )
                points.append((*(root + flow * long * q * (1 + 0.14 * j[4]) + drop + curl + up * 0.085 * math.sin(q * 7 + k) * q), r * 1.5))
            one(f"tress_{k % 4}", points, TINTS[k % 3], 0.90 + 0.05 * (k % 3), tuple(up + side * 0.4), 0.42)
            k += 1
    return out


def coat():
    s = Shape("coat", step=0.0040)
    s.add(loft(TORSO, 0.026))
    for y in (1, -1):
        s.add(ball((0.045, y * 0.090, 1.335), (0.085, 0.092, 0.095)), 0.04)
        a, e, w = ARMS["l" if y > 0 else "r"]
        d2 = unit(w - e)
        s.add(tube([(-0.008, y * 0.07, 1.505, 0.040), (-0.006, y * 0.145, 1.485, 0.056), (*a, 0.066)], 4), 0.018)
        end = float(np.linalg.norm(w - e)) - 0.040
        s.add(tube([(*a, 0.067), (*(a + (e - a) * 0.5), 0.060), (*e, 0.054), (*(e + d2 * (end - 0.045)), 0.056)], 5), 0.022)
        s.cut(tube([(*(e + d2 * (end - 0.030)), 0.030), (*(w + d2 * 0.06), 0.070)], 1), 0.0)
    s.cut(tube([(-0.014, 0, 1.47, 0.078), (-0.010, 0, 1.62, 0.078)], 1), 0.0)
    return s


def hands():
    s = Shape("arms", step=0.0022)
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        s.add(tube([(*(e + (w - e) * 0.45), 0.036), (*w, 0.028)], 1), 0.02)
    grip(s, HOLD, AXIS, FAT, GRIP, 1.10, -1)
    free(s, HOLD, AXIS, FAT + 0.003)
    a, e, w = ARMS["l"]
    hand(s, w, unit((-0.12, -0.95, -0.20)), (-1, 0.05, 0.1), ((0.25, 0.35, 0.3), (0.30, 0.40, 0.3), (0.35, 0.45, 0.35), (0.42, 0.50, 0.4)), (0.28, 0.10, 0.12, 0.36), 1, 1.08)
    return s


def trousers():
    s = Shape("trousers", step=0.0042)
    s.add(loft([(0.86, 0.084, 0.122, -0.004), (0.94, 0.100, 0.134, -0.004), (1.02, 0.092, 0.124, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.004, y * 0.074, 0.92, 0.086), (0.012, y * 0.086, 0.76, 0.076), (0.018, y * 0.092, 0.59, 0.056), (0.002, y * 0.094, 0.48, 0.056), (0.0, y * 0.094, 0.40, 0.050)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.0036)
    for y in (1, -1):
        boot(s, y * 0.094, 0.92, 0.430, 0.064)
    return s


def tails():
    """Wide and light, as if there was no weight in them; open in front."""
    def f(u, v):
        a = np.radians(24 + 312 * u - (7 - 14 * u) * v)
        k = 0.62 * v + 0.38 * v * v
        wave = (0.6 * np.sin(a * 5 + 0.4) + 0.4 * np.sin(a * 8 + 2)) * smooth(0.05, 1, v)
        side = np.abs(u - 0.5) * 2
        x = -0.004 - 0.130 * k + np.cos(a) * (0.124 + 0.245 * k + 0.030 * wave)
        y = np.sin(a) * (0.154 + 0.265 * k + 0.030 * wave)
        z = 1.022 - 0.652 * v - 0.085 * smooth(0.55, 1.0, side) * v + 0.030 * np.sin(a * 5 + 1.2) * smooth(0.6, 1, v)
        return np.stack([x, y, z], 1)
    return f


def collar():
    def f(u, v):
        a = np.radians(26 + 308 * u)
        side = np.abs(u - 0.5) * 2
        flare = 0.040 * v + 0.022 * v * smooth(0.6, 1.0, side)
        x = -0.014 + np.cos(a) * (0.074 + flare)
        y = np.sin(a) * (0.086 + flare * 1.1)
        return np.stack([x, y, 1.492 + (0.118 + 0.022 * smooth(0.5, 0.9, side)) * v - 0.020 * np.cos(a)], 1)
    return f


def on_coat(body, y, z, more=0.0):
    return vec(float(body.front(y, z, start=0.42)[0]) + more, y, z)


def strip(body, line, wide, colour, edge, lift=0.006, part="trim"):
    """A band that lies on the front of the coat along (y, z)."""
    line = np.array(line, F)
    def f(u, v):
        t = u * (len(line) - 1)
        c = np.stack([np.interp(t, np.arange(len(line)), line[:, i]) for i in range(2)], 1)
        d = np.gradient(c, axis=0)
        d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
        w = np.interp(t, np.arange(len(line)), np.broadcast_to(wide, len(line)))
        q = c + np.stack([-d[:, 1], d[:, 0]], 1) * ((v - 0.5) * 2 * w)[:, None]
        return np.array([on_coat(body, y, z, lift) for y, z in q], F)
    p = cloth(part, f, (len(line) - 1) * 2, (0, 0.5, 1), 0.007, colour, edge, edge, False)
    away = np.array([np.cross(p.v[q[1]] - p.v[q[0]], p.v[q[2]] - p.v[q[0]])[0] for q in p.f])
    return p if (away > 0).mean() > 0.3 else p


def front(body):
    """The closing edge that goes aside at the top, a diamond, and the stroke he did not wash out."""
    edge = [(0.006, 1.010), (-0.006, 1.120), (-0.022, 1.240), (-0.042, 1.345), (-0.052, 1.415), (-0.006, 1.452), (0.040, 1.485)]
    out = [strip(body, edge, 0.009, SILVER * 1.1, SILVER * 0.7)]
    for i, (dz, tint) in enumerate(((0.030, GREEN), (0.000, BLUE), (-0.030, VIOLET))):
        line = [(-0.020 + 0.012 * i, 1.235 + dz), (0.035, 1.262 + dz), (0.085, 1.305 + dz), (0.118 + 0.006 * i, 1.352 + dz), (0.140, 1.405 + dz)]
        p = strip(body, line, np.array([0.004, 0.016, 0.019, 0.015, 0.003], F), tint * 0.95, tint * 0.8, 0.008)
        out.append(p)
    p = on_coat(body, -0.034, 1.408, 0.014)
    out.append(kite("trim", p, (1, 0, 0.1), UP, 0.016, 0.022, 0.022, 0.012, rgb("#e8f6ff"), SILVER))
    return out


def brush():
    """As long as a staff: brown wood, a silver ferrule, hair that drips with light."""
    top, low = HOLD + AXIS * 0.335, HOLD - AXIS * 0.300
    v = []
    points = [(*(top + AXIS * 0.10), 0.003), (*top, 0.0095), (*(HOLD + AXIS * 0.12), 0.0150), (*HOLD, FAT), (*(HOLD - AXIS * 0.15), 0.0185), (*low, 0.0150)]
    v.append(strand("brush", points, WOOD, 7, 1.0, (1, 0, 0.2), 1.0, False, 2))
    v.append(strand("brush", [(*(low + AXIS * 0.012), 0.0190), (*(low - AXIS * 0.030), 0.0225), (*(low - AXIS * 0.085), 0.0270)], [SILVER * 0.8, WHITE, SILVER], 8, 1.0, (1, 0, 0.2)))
    for q in (0.0, 0.060):
        v.append(hoop("brush", low - AXIS * (0.008 + q), AXIS, 0.0215 + q * 0.06, 0.0048, 8, 4, SILVER))
    tip = low - AXIS * 0.085
    bend = unit(vec(0.9, 0, 0.35) - AXIS * float(vec(0.9, 0, 0.35) @ AXIS))
    v.append(strand("brush", [(*tip, 0.0265), (*(tip - AXIS * 0.050), 0.0420), (*(tip - AXIS * 0.085), 0.0400)], [WOOD[2], TAN, TAN * 1.2], 8, 1.0, (1, 0, 0.2)))
    v.append(strand("brush", [(*(tip - AXIS * 0.078), 0.0405), (*(tip - AXIS * 0.125 + bend * 0.006), 0.0330), (*(tip - AXIS * 0.170 + bend * 0.026), 0.0180), (*(tip - AXIS * 0.205 + bend * 0.064), 0.001)], [GREEN, mix(GREEN, WHITE, 0.45), mix(GREEN, WHITE, 0.25), BLUE], 7, 1.0, (1, 0, 0.2), 1.0, True))
    for i in range(3):  # drops
        o = tip - AXIS * (0.19 + 0.035 * i) + bend * (0.09 + 0.045 * i)
        v.append(strand("brush", [(*o, 0.001), (*(o + vec(0.004, 0, -0.012)), 0.0095 - 0.002 * i), (*(o + vec(0.02, 0, 0.012)), 0.001)], [GREEN, TINTS[i]], 5, 1.0, None, 1.0, True))
    return v


def aurora():
    """Two curtains of light beside him, three folds each: brightest at the hem, going out upwards."""
    out = []
    rng = np.random.default_rng(8)
    for s, name in ((1, "aurora_l"), (-1, "aurora_r")):
        for k, tint in enumerate(TINTS):
            n = 30
            line, tall = [], []
            for i in range(n):
                t = i / (n - 1)
                fade = math.sin(math.pi * min(1, 0.06 + t * 0.90)) ** 0.7
                x = -0.20 - 0.10 * k - 0.30 * t + 0.085 * math.sin(t * 9.5 + k * 0.9)
                y = s * (0.40 + 0.06 * k + (1.02 - 0.12 * k) * t)
                z = 1.42 - 0.205 * k + 0.56 * t ** 1.3 - 0.14 * math.sin(t * math.pi) + 0.045 * math.sin(t * 9.5 + 1.2 + k)
                line.append(vec(x, y, z))
                tall.append((0.36 - 0.05 * k) * fade * (0.72 + 0.22 * math.sin(t * 13 + k * 2) + 0.20 * rng.uniform(-1, 1)) + 0.012)
            out.append(strand(name, [(*p, 0.002 + 0.012 * math.sin(math.pi * (0.04 + 0.92 * i / (n - 1))) ** 0.6) for i, p in enumerate(line)], [tint, mix(tint, WHITE, 0.6), tint], 4, 0.8, (0, 0, 1), 1.0, True))
            rows = (0.0, 0.22, 0.48, 0.74, 1.0)
            v = [p + vec(-0.06 * q * s * 0, s * 0.10 * q, q) * h for q in rows for p, h in zip(line, tall)]
            f, c = [], []
            for m in range(len(rows) - 1):
                for i in range(n - 1):
                    f.append((m * n + i, m * n + i + 1, (m + 1) * n + i + 1, (m + 1) * n + i))
                    c.append((mix(tint, WHITE, 0.30), tint, tint * 0.66, tint * 0.36)[m] * (1.0 if i % 3 else 1.12))
            out.append(Piece(name, v, f, np.array(c), True))
    return out


def ribbon():
    """The stroke that goes around him."""
    out = []
    for k, tint in enumerate(TINTS):
        line = []
        for i in range(25):
            t = i / 24
            a = math.radians(-60 + 285 * t + 3 * k)
            r = 0.640 + 0.006 * k
            line.append((math.cos(a) * r, math.sin(a) * r, 0.80 - 0.029 * k + 0.13 * math.sin(a + 0.6), 0.001 + 0.0230 * math.sin(math.pi * t) ** 0.5 * (1 - 0.45 * t)))
        out.append(strand("spin", line, [mix(tint, WHITE, 0.3), tint, tint * 0.8], 4, 0.35, (0, 0, 1), 1.0, True))
    return out


def parts():
    skin, body, tail, legs = head(), coat(), tails(), trousers()
    brow = H.front(skin)
    shapes = [(skin, 1800, True), (scalp(), 240, True), (body, 1500, False), (legs, 420, True), (boots(), 800, True), (hands(), 1700, False)]
    made = H.eyes([(86, 38, "#1c5a48", False), (38, 18, "#2ee8a0", True), (18, 8, "#a8ffd8", True), (8, 0, "#f0fff8", True)])
    made += H.lashes(brow, "#3a3e50", 1.05, 0.020)
    made += H.line(brow, [(0.042, 0.104, 0.008), (0.090, 0.132, 0.015), (0.150, 0.160, 0.014), (0.215, 0.160, 0.004)], "#eef2ff", 0.6, 4, 0.004)
    made += H.line(brow, [(0.0, -0.246, 0.010), (0.022, -0.242, 0.010), (0.062, -0.244, 0.006), (0.100, -0.222, 0.002)], "#8a84a0", 0.6, 4, 0.0)
    made += H.line(brow, [(0.0, -0.279, 0.014), (0.035, -0.276, 0.012), (0.078, -0.250, 0.004)], "#9c96b4", 0.7, 4, 0.0)
    made += H.line(brow, [(0.0, -0.262, 0.005), (0.050, -0.257, 0.005), (0.106, -0.220, 0.002)], "#3c3850", 0.6, 4, 0.001)
    made += hair() + front(body) + brush() + aurora() + ribbon()
    made.append(cloth("tails", tail, 32, (0, 0.14, 0.34, 0.56, 0.78, 0.94, 1), 0.013, mix(COAT, WHITE, 0.70), INSIDE, SILVER * 0.95, True, 0.016))
    made.append(cloth("collar", collar(), 18, (0, 0.5, 0.88, 1), 0.012, mix(COAT, WHITE, 0.85), INSIDE * 0.8, SILVER, False, 0.02))
    made.append(strand("collar", [(-0.012, 0, 1.485, 0.064), (-0.010, 0, 1.530, 0.060), (-0.006, 0, 1.562, 0.058)], [CLOTH * 1.3, GREY], 9, 1.0, (1, 0, 0)))
    for s in (1, -1):
        name = "l" if s > 0 else "r"
        a, e, w = ARMS[name]
        d2 = unit(w - e)
        end = e + d2 * (float(np.linalg.norm(w - e)) - 0.040)
        v, f, t = rope([(*(end - d2 * 0.090), 0.058), (*(end - d2 * 0.082), 0.067), (*end, 0.076), (*(end + d2 * 0.005), 0.068), (*(end - d2 * 0.034), 0.028)], 9)
        made.append(Piece("cuff_" + name, v, f, np.where((t > 0.6)[:, None], INSIDE * 0.8, mix(COAT, WHITE, 0.80)) * np.ones((len(f), 1))))
        made.append(hoop("cuff_" + name, end - d2 * 0.086, d2, 0.064, 0.0055, 9, 4, SILVER * 0.9))
        y = s * 0.094
        v, f, t = rope([(-0.004, y, 0.370, 0.066), (-0.004, y, 0.380, 0.077), (-0.004, y, 0.450, 0.086), (-0.004, y, 0.456, 0.075), (-0.004, y, 0.42, 0.050)], 8)
        made.append(Piece("knee_" + name, v, f, np.where((t > 0.7)[:, None], LEATHER * 0.6, TAN * 0.95) * np.ones((len(f), 1))))
        for z in (0.17, 0.21, 0.25):  # laces
            made.append(strand("knee_" + name, [(0.060, y - 0.022, z, 0.004), (0.068, y, z + 0.012, 0.005), (0.060, y + 0.022, z + 0.024, 0.004)], [TAN * 1.3, TAN * 1.3], 4, 0.7, (1, 0, 0)))
    return shapes, made, lambda near: [], []


def colour(part, p, n):
    x, y, z = p.T
    if part == "skin":
        c = shade(SKIN, PALE, n, 0.45, 0.55, -0.55, 0.75)
        q = H.back(p)
        lid = (q[0] > 0.1) & (np.abs(q[1]) > 0.036) & (np.abs(q[1]) < 0.24) & (q[2] > 0.012) & (q[2] < 0.080)
        c[lid] = mix(c[lid], rgb("#4e5a78"), 0.40)
        return c
    if part == "hair":
        return shade(HAIR, SHEEN, n, 0.6, 0.3, -0.3, 0.8)
    if part == "coat":
        return shade(COAT, WHITE, n, 0.55, 0.45, -0.55, 0.65)
    if part == "trousers":
        return shade(CLOTH, GREY, n)
    if part == "arms":
        return shade(rgb("#14141c"), rgb("#4a4a5a"), n)
    c = shade(LEATHER, TAN, n)
    c[z < 0.024] = rgb("#140e0e")
    return c


def skeleton():
    hang = {"cloth_fl": around(70, 0.13, 0.16, 1.010), "cloth_bl": around(135, 0.14, 0.16, 1.010), "cloth_br": around(225, 0.14, 0.16, 1.010), "cloth_fr": around(290, 0.13, 0.16, 1.010),
            "aurora_l": (-0.20, 0.36, 1.42), "aurora_r": (-0.20, -0.36, 1.42), "spin": (0.0, 0, 0.80)}
    joints, parents = bones(ARMS, 0.97, (-0.006, 0, 1.545), (0, 0.076, 0.93), (0.016, 0.092, 0.585), hang)
    for i in range(4):
        joints[f"tress_{i}"], parents[f"tress_{i}"] = H.h(-0.34, 0, 0.10), "head"
    for a, b in (("leg_l", "hang_l"), ("leg_r", "hang_r")):  # he does not walk
        joints[b] = joints.pop(a)
        parents[b] = parents.pop(a)
        for k in parents:
            parents[k] = b if parents[k] == a else parents[k]
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("eyes", "hair", "hairfront"):
        return {"head": one}
    if part[:5] in ("tress", "auror") or part == "spin":
        return {part: one}
    if part == "skin":
        w = smooth(1.52, 1.60, z)
        return {"head": w, "body": 1 - w}
    if part == "brush":
        return {"fore_r": one}
    if part == "arms":
        return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
    if part[:4] == "cuff":
        return {"fore_" + part[-1]: one}
    if part[:4] == "knee":
        return {"shin_" + part[-1]: one}
    if part == "coat":
        return limb_weights(p, ARMS, TORSO, 0.026, 0.062)
    if part in ("trousers", "boots"):
        out = leg_weights(p, 0.88, 0.585, 0.045, hard=part == "boots")
        return {k.replace("leg_", "hang_"): w for k, w in out.items()}
    if part == "tails":
        return sector_weights(p, ("cloth_fl", "cloth_bl", "cloth_br", "cloth_fr"), (105, 180, 255, 360), 1.010, 0.13)
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.12) & (q[2] > -0.05) | (q[2] > 0.44) | (z < 1.515)
    if part == "trousers":
        return (z < 0.405) | (z > 1.005)
    if part == "coat":
        return z < 0.955
    return np.zeros(len(p), bool)
