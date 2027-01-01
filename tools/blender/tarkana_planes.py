"""Tarkana in clean planes: the champion of the arena, bronze, crimson and two fists of sunlight. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, band, bones, button, cloth, crack, dome, flame, flat_sole, grin, hoop, kite, leg_weights, light, limb_weights, lock, plate, rope, sector_weights, shade, wrap
from sculpt import F, Shape, ball, box, frame, loft, mix, rgb, smooth, tube, unit, vec

HELD = {}
H = Head(0.350, (0.040, 0, 1.915))
H.set_eyes((0.216, 0.128, 0.000), 0.094, 0.044, 0.032, 0.014)
SKIN, PALE = rgb("#5e3220"), rgb("#c07a4c")
BRONZE, RIM = rgb("#7a5430"), rgb("#a87640")
CRIMSON, LIT, DARK = rgb("#8e1a24"), rgb("#c8323a"), rgb("#4a0c16")
GOLD, GLARE, SUN = rgb("#e8a024"), rgb("#ffd45a"), rgb("#fff0a8")
MANE = (rgb("#4a0e10"), rgb("#a82a18"), rgb("#ffae2c"))
TORSO = [(0.96, 0.128, 0.184, -0.004), (1.08, 0.110, 0.152, 0.000), (1.19, 0.100, 0.138, 0.006), (1.34, 0.132, 0.196, 0.010), (1.47, 0.134, 0.220, 0.002), (1.56, 0.104, 0.196, -0.010), (1.62, 0.072, 0.120, -0.016)]
ARMS = {"l": (vec(0.0, 0.272, 1.520), vec(0.090, 0.475, 1.280), vec(0.330, 0.530, 1.270)),
        "r": (vec(0.0, -0.272, 1.520), vec(0.050, -0.545, 1.440), vec(0.110, -0.590, 1.690))}
RING = vec(-0.330, 0, 1.560)


def side_of(name):
    return 1 if name == "l" else -1


def head():
    s = Shape("skin", step=0.0023)
    s.add(H.ball((-0.075, 0, 0.152), (0.385, 0.300, 0.336)))
    s.add(H.ball((0.085, 0, -0.088), (0.260, 0.212, 0.312)), 0.09)
    for y in (1, -1):
        s.add(H.tube([(-0.06, y * 0.212, -0.11, 0.048), (0.01, y * 0.172, -0.280, 0.045), (0.17, y * 0.070, -0.408, 0.041), (0.255, 0, -0.430, 0.041)]), 0.055)  # a strong jaw
        s.add(H.ball((0.202, y * 0.178, -0.085), (0.082, 0.076, 0.054)), 0.028)
        s.add(H.ball((0.215, y * 0.148, -0.168), (0.085, 0.075, 0.070)), 0.030)
        s.add(H.ball((0.285, y * 0.026, -0.432), (0.046, 0.044, 0.040)), 0.018)
    s.add(H.ball((0.225, 0, -0.275), (0.110, 0.145, 0.120)), 0.030)
    for y in (1, -1):
        s.add(H.tube([(0.318, y * 0.03, 0.080, 0.027), (0.300, y * 0.13, 0.108, 0.030), (0.215, y * 0.222, 0.096, 0.026)]), 0.022)
        s.cut(H.ball((0.346, y * 0.130, 0.000), (0.084, 0.098, 0.062)), 0.014)
    s.add(H.tube([(0.304, 0, 0.068, 0.027), (0.346, 0, -0.020, 0.020), (0.396, 0, -0.108, 0.024)]), 0.012)
    for y in (1, -1):
        s.add(H.ball((0.352, y * 0.032, -0.128), (0.034, 0.022, 0.020)), 0.007)
    s.teeth, s.edges = grin(H, s, 0.134, -0.200, -0.326, 0.014, 8)
    H.add_lids(s, 0.007, 0.012)
    s.add(tube([(-0.020, 0, 1.52, 0.088), (-0.014, 0, 1.64, 0.070), (0.002, 0, 1.78, 0.066)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.100, 0, 0.180), (0.395, 0.330, 0.340)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.320 + 0.8 * np.maximum(0, np.abs(y) - 0.10), 0.02 - x), np.maximum(z - 0.08, -0.08 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def mane():
    """A corona: wild, thrown up and back from the brow, long behind, every end on fire."""
    out = []
    c, big = vec(-0.100, 0, 0.180), vec(0.400, 0.335, 0.352)
    rng = np.random.default_rng(8)
    def one(d, flow, long, fat, n, part="hair", spark=0.0, stand=0.34):
        """d = where on the head, flow = where the wind takes it; units of the head."""
        d = unit(d)
        root = c + d * big * 0.90
        flow = unit(flow)
        bend = np.cross(flow, d) * (1 if n % 2 else -1)
        points = []
        for t, r in ((0.0, 0.62), (0.18, 1.0), (0.42, 0.98), (0.70, 0.62), (0.88, 0.30), (1.0, 0.02)):
            p = root + d * long * stand * (1 - (1 - t) ** 2) + flow * long * t ** 1.35 + bend * long * 0.13 * math.sin(t * 4.6) + vec(0, 0, 0.45 * long * max(0, t - 0.55) ** 1.5)
            points.append((*p, fat * r))
        out.append(lock(H, c, points, MANE, part, 0.84 + 0.30 * ((n * 7) % 5) / 4, 0.60, tuple(d), 6))
        if spark:
            a, b = vec(*points[3][:3]), vec(*points[5][:3])
            out.append(flame(part + "_hot", H.h(*(a * 0.75 + b * 0.25 + d * fat * 0.20)), b - a + vec(0, 0, 0.05), spark, 0.021, [GOLD, GLARE, SUN], 0.12))
    n = 0
    for row, (tilt, count, half, long, fat) in enumerate(((0.62, 8, 1.15, 0.62, 0.122), (0.92, 9, 1.45, 0.78, 0.135), (1.25, 8, 1.70, 0.84, 0.140), (1.62, 8, 1.60, 0.86, 0.140))):
        for i in range(count):  # rows from the brow over the top of the head
            t = i / (count - 1) * 2 - 1 + (0.5 / count if row % 2 else 0)
            a = t * half
            j = rng.uniform(-1, 1, 4)
            z = math.sin(tilt) if row < 3 else 0.75
            flat = math.cos(tilt) if row < 2 else (0.25 if row == 2 else -0.62)
            d = vec(flat * math.cos(a) + (0.05 if row < 2 else 0), math.sin(a) * (0.85 - 0.1 * row), z * (1 - 0.55 * abs(t) ** 2))
            one(d, (-1.0, 0.42 * math.sin(a) + 0.20 * j[0], (0.42, 0.30, 0.10, -0.25)[row] - 0.55 * abs(t) + 0.16 * j[1]), long * (1 + 0.20 * j[2]), fat, n, "hair", 0.17 + 0.03 * j[3] if (i + row) % 2 else 0.0)
            n += 1
    for g in range(3):  # down her back, each group on its own bone
        for i in range(8):
            t = (i + 0.5 * (g % 2)) / 7.5 * 2 - 1
            a = math.pi - t * 1.75
            j = rng.uniform(-1, 1, 4)
            d = vec(math.cos(a), math.sin(a), 0.30 - 0.42 * g)
            one(d, (-0.42 + 0.20 * abs(t), 0.50 * math.sin(a), -0.95), (1.00 - 0.06 * g) * (1 + 0.14 * j[0]), 0.128, n, f"hair{g}", 0.19 + 0.03 * j[1] if i % 2 == g % 2 else 0.0, 0.34)
            n += 1
    for y in (1, -1):  # beside the face
        for x, z0, drop, r in ((0.050, 0.20, 0.46, 0.052), (-0.060, 0.12, 0.74, 0.072), (-0.170, 0.04, 0.90, 0.080)):
            points = [(x, y * 0.275, z0 + 0.12, 0.045), (x - 0.02, y * 0.380, z0 - 0.06, r), (x - 0.05, y * 0.450, z0 - drop * 0.48, r * 0.95), (x - 0.06, y * 0.450, z0 - drop * 0.80, r * 0.60), (x - 0.02, y * 0.540, z0 - drop, 0.004)]
            out.append(lock(H, c, points, MANE, "hair", 0.9 + z0 * 0.8, 0.5, (0.35, y, 0.1)))
    return out


def breastplate():
    s = Shape("steel", step=0.0034)
    s.add(loft(TORSO, 0.020))
    for y in (1, -1):
        s.add(ball((0.084, y * 0.080, 1.400), (0.096, 0.096, 0.098)), 0.030)
    s.add(tube([(0.140, 0, 1.24, 0.020), (0.158, 0, 1.38, 0.026), (0.110, 0, 1.54, 0.022)], 3), 0.040)
    for k, z in enumerate((1.245, 1.180, 1.115)):  # lames around the waist
        s.add(band(TORSO, 0.030 - 0.003 * k, lambda a, z=z: z + 0.030 * np.cos(a) ** 8 * (np.cos(a) > 0), 0.028), 0.0)
    s.add(tube([(-0.014, 0, 1.560, 0.112), (-0.014, 0, 1.625, 0.090)], 1), 0.010)
    s.cut(tube([(-0.008, 0, 1.58, 0.078), (-0.006, 0, 1.72, 0.086)], 1), 0.0)
    for name, (a, e, _w) in ARMS.items():
        s.cut(tube([(*(a - vec(0, side_of(name) * 0.02, 0)), 0.076), (*(a + (e - a) * 0.5), 0.100)], 1), 0.01)
    return s


def bare():
    """Arms that have thrown many over the rope."""
    s = Shape("arms", step=0.0030)
    for name, (a, e, w) in ARMS.items():
        y = side_of(name)
        d, d2 = unit(e - a), unit(w - e)
        s.add(tube([(-0.008, y * 0.14, 1.505, 0.060), (*a, 0.078)], 1), 0.02)
        s.add(ball(a + d * 0.04 + vec(0, y * 0.008, 0.012), (0.090, 0.088, 0.092)), 0.02)
        s.add(tube([(*a, 0.072), (*(a + d * 0.13), 0.076), (*(e - d * 0.05), 0.060), (*e, 0.054)], 4), 0.02)
        up = unit(d2 - d * float(d2 @ d))
        s.add(ball(a + d * 0.165 + up * 0.024, (0.088, 0.062, 0.066), frame(d, up)), 0.016)  # biceps
        s.add(ball(a + d * 0.145 - up * 0.022, (0.094, 0.060, 0.058), frame(d, up)), 0.016)
        s.add(tube([(*e, 0.053), (*(e + d2 * 0.07), 0.066), (*(e + d2 * 0.15), 0.056), (*w, 0.046)], 4), 0.02)
    return s


def tunic():
    s = Shape("trousers", step=0.0044)
    s.add(loft([(0.90, 0.096, 0.158, -0.004), (1.00, 0.122, 0.192, -0.004), (1.10, 0.110, 0.154, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.004, y * 0.092, 0.98, 0.112), (0.010, y * 0.120, 0.80, 0.106), (0.014, y * 0.140, 0.62, 0.082), (0.004, y * 0.146, 0.50, 0.074), (-0.006, y * 0.146, 0.38, 0.070)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.004)
    for y in (1, -1):
        m, o = y * 0.146, y * 0.016
        s.add(ball((-0.036, m, 0.058), (0.056, 0.050, 0.058)))
        s.add(tube([(0.0, m, 0.125, 0.060), (0.064, m + o * 0.5, 0.080, 0.054), (0.140, m + o, 0.056, 0.049), (0.180, m + o, 0.050, 0.040)], 4), 0.02)
        s.add(tube([(0.0, m, 0.08, 0.056), (-0.004, m, 0.17, 0.060)], 1), 0.02)
        s.cut(box((0.05, m, -0.030), (0.3, 0.1, 0.045)), 0.0)
        sole = [(-0.058, m, 0.036), (0.0, m, 0.034), (0.080, m + o * 0.6, 0.044), (0.155, m + o, 0.046), (0.190, m + o, 0.037)]
        s.add((flat_sole(sole), vec(-0.12, m - 0.08, -0.002), vec(0.26, m + 0.08, 0.03)), 0.0)
    return s


def brick(part, c, size, turn, colour, edge, cut=0.28):
    """A block with cut edges; size = half-axes, turn = three axes as rows."""
    c, s, m = vec(*c), vec(*size), np.array(turn, F)
    k = float(min(size)) * cut
    v, faces, tones = [], [], []
    at = {}
    for axis in range(3):
        a, b = [q for q in range(3) if q != axis]
        for way in (1, -1):
            quad = []
            for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                p = np.zeros(3, F)
                p[axis], p[a], p[b] = way * s[axis], x * (s[a] - k), y * (s[b] - k)
                sign = np.zeros(3, int)
                sign[axis], sign[a], sign[b] = way, x, y
                at[(axis, tuple(sign))] = len(v)
                quad.append(len(v))
                v.append(c + p @ m)
            faces.append(tuple(quad))
            tones.append(colour)
    for a in range(3):  # edges between the faces a and b
        for b in range(a + 1, 3):
            o = 3 - a - b
            for x in (1, -1):
                for y in (1, -1):
                    p, q = np.zeros(3, int), np.zeros(3, int)
                    p[a], p[b], p[o] = x, y, 1
                    q[a], q[b], q[o] = x, y, -1
                    faces.append((at[(a, tuple(p))], at[(b, tuple(p))], at[(b, tuple(q))], at[(a, tuple(q))]))
                    tones.append(edge)
    for x in (1, -1):
        for y in (1, -1):
            for z in (1, -1):
                faces.append(tuple(at[(a, (x, y, z))] for a in range(3)))
                tones.append(edge)
    return Piece(part, v, faces, np.array(tones))


def gauntlet(name, d, n, curls, thumb, splay):
    """A hand of golden blocks around a core of light: d = where the fingers go, n = where the palm looks."""
    out, part = [], "fist_" + name
    _a, e, w = ARMS[name]
    d2, n = unit(w - e), unit(n)
    for t0, r0, t1, r1, tone in ((0.055, 0.094, 0.175, 0.076, GOLD * 1.02), (0.045, 0.102, 0.075, 0.100, GLARE), (0.168, 0.084, 0.200, 0.088, GLARE)):  # a cuff that opens towards the elbow
        v, f, _ = rope([(*(e + d2 * t0), r0 * 0.80), (*(e + d2 * t0), r0), (*(e + d2 * t1), r1), (*(e + d2 * t1), r1 * 0.75)], 8)
        out.append(Piece(part, v, f, tone))
    out.append(kite(part, e + d2 * 0.085 - n * 0.082, -n, -d2, 0.056, 0.070, 0.070, 0.026, GLARE, SUN * 0.95))
    d, a, n = frame(d, n)
    a = a * side_of(name)  # towards the thumb
    k = 1.0
    palm = w + d * 0.105
    turn = np.array([d, a, n])
    out.append(brick(part, palm - n * 0.016, (0.078, 0.088, 0.036), turn, GOLD * 1.05, GLARE, 0.34))
    out.append(Piece(part, *rope([(*(palm - d * 0.05 + n * 0.018), 0.040), (*(palm + n * 0.028), 0.060), (*(palm + d * 0.06 + n * 0.018), 0.044)], 7)[:2], SUN, True))  # the light inside
    for i in range(4):
        t = 1.5 - i
        at = palm + d * 0.084 + a * t * 0.0445 * k - n * 0.012
        way0 = unit(d + a * t * splay)
        bend, inner = 0.0, [(*(at - d * 0.02), 0.014)]
        for part_, long in enumerate((0.078, 0.060, 0.048)):
            long *= (0.96, 1.05, 1.0, 0.86)[i]
            bend += curls[part_]
            way = way0 * math.cos(bend) + n * math.sin(bend)
            up = -way0 * math.sin(bend) + n * math.cos(bend)
            side = np.cross(up, way)
            out.append(brick(part, at + way * long * 0.50 - up * 0.006, (long * 0.45, 0.0200, 0.0225), np.array([way, side, up]), GOLD * (1.10 - 0.04 * ((i + part_) % 2)), GLARE, 0.36))
            at = at + way * long
            inner.append((*(at + up * 0.004), 0.0155))
        out.append(Piece(part, *rope(inner, 5)[:2], SUN, True))
    at, inner = palm - d * 0.035 + a * 0.085 + n * 0.006, []
    for way, long in thumb(d, a, n):
        way = unit(way)
        inner.append((*at, 0.018))
        side = unit(np.cross(way, n + a * 0.2))
        out.append(brick(part, at + way * long * 0.52, (long * 0.47, 0.0245, 0.0240), np.array([way, side, np.cross(way, side)]), GOLD * 1.08, GLARE, 0.36))
        at = at + way * long
    inner.append((*at, 0.012))
    out.append(Piece(part, *rope(inner, 5)[:2], SUN, True))
    return out


def armour():
    out = []
    steel = BRONZE * 1.0
    for name, (a, e, _w) in ARMS.items():
        s_ = side_of(name)
        d = unit(vec(0, s_ * 0.9, -0.42))
        top = a + vec(-0.005, s_ * -0.055, 0.045)
        for k in range(3):
            p = top + d * (0.058 * k)
            out.append(plate("pauldron_" + name, p, p + d * 0.092, 0.098 + 0.004 * k, 0.122 - 0.002 * k, (0.05, s_ * 0.30, 1), 96, 8, steel * (1 - 0.06 * (k % 2)), RIM, 0.013))
        out.append(kite("pauldron_" + name, a + vec(0.0, s_ * -0.060, 0.135), (0, s_ * 0.3, 1), (0, s_, -0.35), 0.090, 0.080, 0.070, 0.030, steel * 1.1, RIM))
        out.append(button("gorget", (0.118, s_ * 0.175, 1.500), (1, s_ * 0.5, 0.35), 0.036, GOLD * 1.05, 0.026, 8))
        m = s_ * 0.146
        for k in range(3):
            z = 1.010 - 0.068 * k
            out.append(plate("tassets", (-0.01, s_ * (0.090 + 0.014 * k), z), (0.0, s_ * (0.104 + 0.014 * k), z - 0.094), 0.116 + 0.003 * k, 0.136 + 0.003 * k, (0.75, s_ * 0.80, 0), 50, 5, steel * (1 - 0.06 * (k % 2)), RIM, 0.012))
        v, f, t = rope([(-0.004, m, 0.120, 0.070), (-0.012, m, 0.200, 0.080), (-0.016, m, 0.300, 0.094), (-0.004, m, 0.420, 0.090), (0.004, m, 0.490, 0.084)], 7, 1, 1.12, (1, 0, 0))
        out.append(Piece("greaves", v, f, [steel * (1.14 if i % 7 in (0, 6) else 0.94) for i in range(len(f))]))
        out.append(kite("greaves", (0.070, m, 0.560), (1, s_ * 0.10, 0.05), (0, 0, 1), 0.098, 0.120, 0.110, 0.056, steel * 1.15, RIM))
        for z, r in ((0.150, 0.082), (0.470, 0.094)):
            out.append(hoop("greaves", (-0.008, m, z), (0.05, 0, 1), r, 0.010, 9, 4, RIM * 0.95))
        out.append(kite("greaves", (0.118, m + s_ * 0.010, 0.090), (0.65, 0, 1), (1, 0, -0.5), 0.052, 0.072, 0.060, 0.020, steel * 1.05, RIM))
    for z, r, x in ((1.560, 0.122, -0.004), (1.622, 0.092, -0.010)):
        out.append(hoop("gorget", (x, 0, z), (-0.14, 0, 1), r, 0.011, 12, 4, RIM))
    c = vec(0.192, 0, 1.385)  # the sun on her chest
    out.append(dome("gorget", c, (1, 0, 0.05), (0, 0, 1), 0.058, 0.058, 0.030, ((88, GOLD), (52, GLARE), (24, SUN), (0, SUN)), True))
    out.append(hoop("gorget", c, (1, 0, 0.05), 0.062, 0.010, 12, 4, GOLD * 1.15))
    for i in range(12):
        q = i / 12 * math.tau
        r = vec(0, math.sin(q), math.cos(q))
        long = 0.066 if i % 2 == 0 else 0.042
        a, b = c + r * 0.070 + vec(-0.006, 0, 0), vec(0, math.cos(q), -math.sin(q)) * 0.016
        p = [a - b, a + b, c + r * (0.070 + long) + vec(-0.012 - 0.3 * long * abs(math.sin(q)), 0, 0), a + vec(0.016, 0, 0)]
        out.append(Piece("gorget", p, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], GOLD * 1.15))
    return out


def belt():
    s = Shape("belts", step=0.0034)
    s.add(band(TORSO, 0.046, lambda a: 1.045 - 0.006 * np.cos(a), 0.030), 0.0)
    return s


def drape(front):
    jag = np.random.default_rng(3 if front else 5).uniform(0, 1, 12)
    s_ = 1 if front else -1
    wide, long = (34, 0.60) if front else (50, 0.74)
    def f(u, v):
        a = np.radians((u * 2 - 1) * wide * (1 + 0.10 * v))
        r = 0.158 + (0.060 if front else 0.190) * v + 0.016 * np.sin(u * 15 + 1) * v
        x = s_ * np.cos(a) * r
        y = np.sin(a) * (0.200 + 0.06 * v) * s_
        return np.stack([x, y, 1.030 - long * v - 0.100 * np.interp(u * 9, np.arange(12), jag) * smooth(0.65, 1, v)], 1)
    return f


def halo():
    """The ring of sunlight behind her."""
    out = [hoop("halo", RING, (1, 0, 0), 0.600, 0.015, 36, 4, SUN, True), hoop("halo", RING - vec(0.008, 0, 0), (1, 0, 0), 0.600, 0.027, 36, 4, rgb("#ff9a20"), True, 0.4)]
    for i in range(16):
        q = i / 16 * math.tau + 0.1
        r, along = vec(0, math.cos(q), math.sin(q)), vec(0, -math.sin(q), math.cos(q))
        out.append(flame("halo", RING + r * 0.600, along + r * (0.34 if i % 3 else 0.55), 0.15 + 0.05 * (i % 3), 0.017, [GLARE, rgb("#ffb030"), rgb("#ff7a1a")], 0.10, (1, 0, 0)))
    return out


def parts():
    skin, body, arms = head(), breastplate(), bare()
    front = H.front(skin)
    shapes = [(skin, 1900, True), (scalp(), 240, True), (body, 1100, False), (arms, 1500, False), (tunic(), 440, True), (boots(), 560, True), (belt(), 240, False)]
    made = skin.teeth + H.eyes([(85, 44, "#fff4dc", False), (44, 28, "#a85a0c", True), (28, 12, "#ffc832", True), (12, 0, "#fff8d0", True)], spark=False)
    made += H.lashes(front, "#1c0c0a", 1.25, 0.034)
    made += H.line(front, [(0.036, 0.078, 0.013), (0.080, 0.110, 0.024), (0.145, 0.150, 0.024), (0.210, 0.158, 0.016), (0.275, 0.130, 0.003)], "#5a1410", 0.7, 4, 0.006)
    ys = np.linspace(-0.134, 0.134, 9)
    up, lo = skin.edges(ys)
    for line, r in ((up + 0.007, 0.0115), (lo - 0.010, 0.0150)):
        made += H.line(front, [(y, z, r * (1 - 0.6 * (abs(y) / 0.134) ** 3)) for y, z in zip(ys, line)], "#8a2030", 0.8, 4, 0.0, both=False)
    made += mane() + armour() + halo()
    made += gauntlet("r", unit(ARMS["r"][2] - ARMS["r"][1]), (1, 0.55, 0), (1.42, 1.50, 0.95), lambda d, a, n: ((d * 0.35 + n * 1.0, 0.070), (-a * 1.0 + n * 0.35 + d * 0.25, 0.070)), 0.0)
    made += gauntlet("l", unit((1, 0.10, 0.06)), (-0.10, -0.10, 1), (0.22, 0.34, 0.34), lambda d, a, n: ((a * 0.85 + d * 0.45 + n * 0.45, 0.070), (d * 0.75 + a * 0.25 + n * 0.55, 0.058)), 0.16)
    made.append(cloth("drape_f", drape(True), 7, (0, 0.25, 0.5, 0.75, 1), 0.010, LIT * 0.92, DARK * 1.3, CRIMSON, False))
    made.append(cloth("drape_b", drape(False), 9, (0, 0.2, 0.4, 0.6, 0.8, 1), 0.010, LIT * 0.90, DARK * 1.3, CRIMSON, False))
    made.append(kite("gorget", (0.166, 0, 1.050), (1, 0, 0), (0, 0, 1), 0.078, 0.058, 0.080, 0.030, BRONZE * 1.5, RIM))
    for s in (1, -1):
        for q in (38, 62, 88):
            a = math.radians(q) * s
            made.append(button("gorget", (math.cos(a) * 0.168, math.sin(a) * 0.214, 1.045), (math.cos(a), math.sin(a), 0), 0.013, RIM, 0.012))
    marks = []
    for s in (1, -1):  # thin lines of light: on the cheeks, the forehead and the neck
        marks += crack(skin, 0.4, [H.h(0, s * 0.205, z)[1:] for z in (-0.070, -0.130)] + [H.h(0, s * 0.165, -0.205)[1:]], 3 + s, 0.002, 0.008)
        marks += crack(skin, 0.4, [(s * 0.045, 1.735), (s * 0.055, 1.690), (s * 0.030, 1.655)], 6 + s, 0.002, 0.010)
    marks += crack(skin, 0.4, [H.h(0, *q)[1:] for q in ((0.060, 0.290), (0.045, 0.215), (0.060, 0.150))], 5, 0.001, 0.010)
    veins = []
    for i, name in enumerate(("l", "r")):
        a, e, w = ARMS[name]
        d, d2 = unit(e - a), unit(w - e)
        veins += wrap(arms, a + d * 0.11, e - d * 0.03, 0.07, (0.4, 2.5, 4.4), 8 + i, 2)
        for t in (0.150, 0.180):
            made.append(hoop("gold_" + name, a + d * t, d, 0.094 if t < 0.16 else 0.092, 0.0045, 12, 4, GLARE, True))
    def last(near):
        return light("skin", marks, near, 0.0034, GLARE) + light("arms", veins, near, 0.0042, GLARE)
    return shapes, made, last, []


def colour(part, p, n):
    if part in ("skin", "arms"):
        c = shade(SKIN, PALE, n, 0.45, 0.55, -0.5, 0.8)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            c = mix(c, rgb("#c0583a"), (0.25 * np.exp(-(((a - 0.17) / 0.06) ** 2 + ((q[2] + 0.13) / 0.05) ** 2)) * (q[0] > 0.1))[:, None])
            mouth = (q[0] > 0.05) & (a < 0.15) & (q[2] > -0.37) & (q[2] < -0.13) & (n[:, 0] < 0.2) & (q[0] < 0.315)
            c[mouth] = rgb("#5a1418")
        return c
    if part == "hair":
        return shade(MANE[0], MANE[1] * 0.8, n)
    if part == "steel":
        c = shade(rgb("#3c2618"), rgb("#9a6a3c"), n, 0.7, 0.35, -0.3, 1.1)
        low = p[:, 2] < 1.27
        c[low] = c[low] * (0.78 + 0.24 * (np.floor((p[low, 2] - 1.08) / 0.065) % 2))[:, None]
        return c
    if part == "trousers":
        return shade(rgb("#231d22"), rgb("#4c4248"), n)
    if part == "belts":
        return shade(rgb("#3c261a"), rgb("#8a5c38"), n)
    c = shade(rgb("#3e2a1c"), rgb("#9c6e42"), n)
    c[p[:, 2] < 0.024] = rgb("#15110f")
    return c


def skeleton():
    hang = {"cloth_f": (0.14, 0, 1.02), "cloth_b": (-0.15, 0, 1.02), "halo": tuple(map(float, RING)), "hair_0": H.h(-0.35, 0, 0.22), "hair_1": H.h(-0.35, 0, 0.0), "hair_2": H.h(-0.35, 0, -0.20)}
    joints, parents = bones(ARMS, 1.04, (-0.01, 0, 1.70), (0.0, 0.100, 1.00), (0.012, 0.142, 0.550), hang)
    for g in range(3):
        parents[f"hair_{g}"] = "head"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "hair_hot", "eyes", "teeth"):
        return {"head": one}
    if part[:4] == "hair":
        at = np.array(H.h(0, 0, 0.25 - 0.22 * int(part[4])), F)
        w = smooth(0.0, 0.16, at[2] - z + 0.3 * np.maximum(0, -0.12 - x))
        return {"hair_" + part[4]: w, "head": 1 - w}
    if part == "skin":
        w = smooth(1.66, 1.78, z)
        return {"head": w, "body": 1 - w}
    if part[:5] == "fist_":
        return {"fore_" + part[5]: one}
    if part[:5] == "gold_" or part[:9] == "pauldron_":
        return {"arm_" + part[-1]: one} if part[0] == "g" else {"arm_" + part[-1]: 0.45 * one, "body": 0.55 * one}
    if part == "arms":
        out = limb_weights(p, ARMS, TORSO, 0.0, 0.080)
        return out
    if part == "halo":
        return {"halo": one}
    if part == "tassets":
        return leg_weights(p, 2.0, 0.0, hard=True)
    if part == "greaves":
        return leg_weights(p, 2.0, 0.605, hard=True)
    if part in ("trousers", "boots"):
        return leg_weights(p, 0.97, 0.550, hard=part == "boots")
    if part[:6] == "drape_":
        w = smooth(0.0, 0.14, 1.03 - z)
        return {"cloth_" + part[6]: w, "body": 1 - w}
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.14) & (q[2] > 0.0) | (q[2] > 0.43) | (z < 1.56)
    if part == "trousers":
        return (z < 0.42) | (z > 1.07)
    if part == "steel":
        return z < 1.05
    if part == "arms":
        return np.abs(y) < 0.16
    return np.zeros(len(p), bool)
