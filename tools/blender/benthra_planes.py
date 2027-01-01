"""Benthra in clean planes: the diva of the deepest sea, a bodice of black shells, a mane of tentacles and a long tail. Used by make_planes.py.
The tail lies straight along -x here; hero_body.gd bends it with the bones coil_0..9, and her body with neck_0..3."""
import math
import numpy as np
from planes_kit import Head, cloth, dome, ear, free, grip, hand, hoop, kite, orb, plate, rope, shade, stone, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, spline, tube, unit, vec
from sirrok_planes import shingle

HELD = {}
H = Head(0.330, (0.030, 0, 1.800))
H.set_eyes((0.216, 0.128, 0.000), 0.098, 0.050, 0.036, 0.022)
SKIN, PALE = rgb("#2e4566"), rgb("#6689ae")
SHELL, EDGE, PLUM = rgb("#1c1a24"), rgb("#6c6678"), rgb("#4a3a5a")
SCALE, BLUE, SHINE = rgb("#1e2a58"), rgb("#3a5496"), rgb("#7a9ad8")
FIN, WEB, RIB = rgb("#4a3a70"), rgb("#8a6aa4"), rgb("#241c38")
MANE = [rgb("#2c1c4c"), rgb("#5c3a8c"), rgb("#9a6cc4")]
GLOVE, SHEEN = rgb("#15131c"), rgb("#4c4658")
TEAL, GLARE = rgb("#20d6cc"), rgb("#c4fff4")
TORSO = [(0.94, 0.160, 0.210, -0.008), (1.04, 0.142, 0.192, -0.006), (1.13, 0.104, 0.138, 0.002), (1.20, 0.096, 0.128, 0.006), (1.30, 0.112, 0.152, 0.010), (1.40, 0.116, 0.166, 0.006), (1.48, 0.090, 0.166, -0.004), (1.545, 0.060, 0.108, -0.010), (1.60, 0.048, 0.060, -0.012)]
ARMS = {"l": (vec(-0.004, 0.180, 1.475), vec(0.070, 0.345, 1.290), vec(0.252, 0.190, 1.345)),
        "r": (vec(-0.004, -0.180, 1.475), vec(0.110, -0.400, 1.330), vec(0.350, -0.470, 1.450))}
# the middle line of the tail (x, 0, z, radius) from its end to the hips
LINE = [(-2.78, 0, 0.640, 0.030), (-2.58, 0, 0.440, 0.056), (-2.32, 0, 0.240, 0.086), (-2.00, 0, 0.140, 0.118), (-1.50, 0, 0.160, 0.162), (-1.00, 0, 0.196, 0.204), (-0.55, 0, 0.212, 0.226), (-0.22, 0, 0.240, 0.240), (0.00, 0, 0.370, 0.250), (0.072, 0, 0.590, 0.240), (0.050, 0, 0.800, 0.222), (0.004, 0, 0.960, 0.194), (-0.006, 0, 1.080, 0.150)]
PATH = spline(LINE, 10)
LONG = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PATH[:, :3], axis=0), axis=1))])
JOINTS, GAP, FIRST = 10, 0.255, -0.150
NECK = (0.44, 0.80, 1.10, 1.33)
ROWS = spline(TORSO, 8)
ROWS = ROWS[np.argsort(ROWS[:, 0])]


def on(a, z, more=0.0):
    """A point of the body at angle a (0 = front) and height z, and the way out of it."""
    rx, ry, cx = (float(np.interp(z, ROWS[:, 0], ROWS[:, i])) for i in (1, 2, 3))
    return vec(cx + math.cos(a) * (rx + more), math.sin(a) * (ry + more), z), unit((math.cos(a) / rx, math.sin(a) / ry, 0))


def along(s):
    at = vec(*(float(np.interp(s, LONG, PATH[:, i])) for i in range(3)))
    a, b = (vec(*(float(np.interp(t, LONG, PATH[:, i])) for i in range(3))) for t in (s - 0.03, s + 0.03))
    d = unit(b - a)
    return at, float(np.interp(s, LONG, PATH[:, 3])), d, vec(-d[2], 0, d[0])


def head():
    """A wide, grand face in the middle of a high note."""
    s = Shape("skin", step=0.0023)
    s.add(H.ball((-0.075, 0, 0.150), (0.385, 0.305, 0.338)))
    s.add(H.ball((0.085, 0, -0.085), (0.258, 0.212, 0.305)), 0.10)
    for y in (1, -1):
        s.add(H.tube([(-0.05, y * 0.212, -0.12, 0.048), (0.02, y * 0.176, -0.285, 0.046), (0.16, y * 0.072, -0.425, 0.043), (0.235, 0, -0.455, 0.042)]), 0.055)
        s.add(H.ball((0.204, y * 0.178, -0.080), (0.080, 0.078, 0.048)), 0.026)
    s.add(H.ball((0.252, 0, -0.446), (0.050, 0.056, 0.040)), 0.022)
    s.add(H.ball((0.222, 0, -0.290), (0.108, 0.132, 0.142)), 0.030)
    for y in (1, -1):
        s.add(H.tube([(0.314, y * 0.03, 0.090, 0.025), (0.298, y * 0.13, 0.126, 0.028), (0.212, y * 0.224, 0.104, 0.025)]), 0.022)
        s.cut(H.ball((0.345, y * 0.132, 0.000), (0.085, 0.102, 0.068)), 0.016)
    s.add(H.tube([(0.302, 0, 0.070, 0.024), (0.346, 0, -0.020, 0.018), (0.390, 0, -0.108, 0.021)]), 0.012)
    for y in (1, -1):
        s.add(H.ball((0.350, y * 0.028, -0.128), (0.030, 0.019, 0.018)), 0.008)
    lips = []
    for i in range(13):  # full lips around the open mouth
        q = i / 12 * math.tau
        lips.append((0.318 - 0.030 * abs(math.cos(q)) - 0.018 * (math.sin(q) < 0), math.cos(q) * 0.082, -0.286 + math.sin(q) * 0.094, 0.022))
    s.add(H.tube(lips, 2), 0.008)
    s.cut(H.ball((0.345, 0, -0.286), (0.150, 0.066, 0.078)), 0.006)
    H.add_lids(s, 0.007, 0.012)
    s.add(tube([(-0.014, 0, 1.52, 0.062), (-0.012, 0, 1.60, 0.055), (0.0, 0, 1.70, 0.055)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.098, 0, 0.175), (0.396, 0.332, 0.345)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.315 + 0.8 * np.maximum(0, np.abs(y) - 0.10), 0.02 - x), np.maximum(z - 0.02, -0.06 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def mane():
    """Tentacles that float up and back, each with a curled end; rows from the brow to the nape."""
    out = []
    c, big = vec(-0.098, 0, 0.175), vec(0.398, 0.334, 0.350)
    rng = np.random.default_rng(12)
    k = 0
    for row, (tilt, count, half, long, fat, rise) in enumerate(((0.50, 7, 1.20, 1.15, 0.088, 0.85), (0.90, 8, 1.55, 1.45, 0.104, 0.80), (1.30, 7, 1.75, 1.70, 0.112, 0.62), (0.45, 7, 2.55, 1.55, 0.104, 0.28), (0.02, 8, 2.70, 1.40, 0.100, -0.10), (-0.42, 7, 2.75, 1.20, 0.092, -0.45))):
        for i in range(count):
            t = i / (count - 1) * 2 - 1
            a = t * half if row < 3 else math.pi + t * (math.pi - half + 1.05)
            j = rng.uniform(-1, 1, 5)
            d = unit((math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt) * (1 - 0.35 * t * t if row < 3 else 1)))
            root = c + d * big * 0.88
            flow = unit((-1.0, 0.95 * math.sin(a) + 0.22 * j[0], rise + 0.25 * j[1] - 0.35 * abs(t) * (row < 3)))
            l = long * (1 + 0.16 * j[2])
            side = unit(np.cross(flow, (0.2, j[3] * 0.4, 1)))
            turn = 1 if (k % 2) else -1
            up = np.cross(side, flow)
            points = []
            for q, r in ((0.0, 0.72), (0.12, 1.0), (0.28, 0.96), (0.45, 0.82), (0.61, 0.66), (0.75, 0.50), (0.86, 0.38), (0.94, 0.27), (0.99, 0.17), (1.0, 0.05)):
                curl = max(0.0, q - 0.62) / 0.38  # the end rolls up
                p = root + d * 0.20 * l * (1 - (1 - min(1, q * 2)) ** 2) + flow * l * min(q, 0.78) + side * turn * l * 0.085 * math.sin(q * 6.5 + j[4])
                w = curl * 4.6
                p = p + (flow * math.sin(w) + up * (1 - math.cos(w)) * (1 if k % 3 else -1)) * 0.095 * l * (1 - 0.25 * curl) * (curl > 0)
                points.append((*H.h(*p), fat * r * H.S * 1.42))
            tone = 0.80 + 0.30 * ((k * 3) % 5) / 4
            part = f"tress_{(0 if row < 2 else 3 if row > 3 else 1) + (1 if row == 2 else 0) + (2 if a < 0 or a > math.pi else 0) % 3}"
            out.append(strand(part, points, MANE, 6, 0.86, tuple(up), tone, False, 2))
            if k % 3 == 0:  # lights along some of them
                for m in (2, 3, 4):
                    p = vec(*points[m][:3]) + up * points[m][3] * 0.86
                    out.append(stone(part, p, (0.0085, 0.0085, 0.0065), TEAL, k + m, None, True))
            k += 1
    return out


def lure():
    """Her own spotlight."""
    points = [(*H.h(0.230, 0, 0.300), 0.0240), (*H.h(0.330, 0, 0.540), 0.0190), (*H.h(0.500, 0, 0.840), 0.0145), (*H.h(0.780, 0, 0.990), 0.0115), (*H.h(1.060, 0, 0.930), 0.0095), (*H.h(1.220, 0, 0.700), 0.0080)]
    out = [strand("tress_6", points, [MANE[0] * 1.2, MANE[1] * 0.9, PLUM], 6, 1.0, None, 1.0, False, 2)]
    end = vec(*points[-1][:3])
    out.append(strand("tress_6", [(*(end + vec(0, 0, 0.020)), 0.014), (*(end - vec(0, 0, 0.004)), 0.020), (*(end - vec(0, 0, 0.016)), 0.015)], [SHELL * 1.6, EDGE], 7, 1.0, (1, 0, 0)))
    out.append(strand("tress_6", [(*(end - vec(0, 0, 0.010)), 0.016), (*(end - vec(0, 0, 0.045)), 0.039), (*(end - vec(0, 0, 0.082)), 0.042), (*(end - vec(0, 0, 0.116)), 0.026), (*(end - vec(0, 0, 0.134)), 0.004)], [TEAL, GLARE, rgb("#ffffff"), GLARE], 8, 1.0, (1, 0, 0), 1.0, True))
    return out


def bodice():
    s = Shape("bodice", step=0.0034)
    s.add(loft(TORSO, 0.012))
    for y in (1, -1):
        s.add(ball((0.076, y * 0.074, 1.372), (0.078, 0.080, 0.082)), 0.030)
    def high(p):
        a = np.abs(np.arctan2(p[:, 1], p[:, 0]))
        y = np.abs(p[:, 1])
        front = 1.414 + 0.040 * np.exp(-((y - 0.080) / 0.042) ** 2) + 0.03 * smooth(0.10, 0.15, y)
        return np.where(a < 1.5, front, mix(front, 1.400, smooth(1.5, 2.6, a))) - p[:, 2]
    s.cut((high, vec(-0.3, -0.3, 1.34), vec(0.3, 0.3, 1.7)), 0.003)
    return s


def bare():
    s = Shape("arms", step=0.0025)
    s.add(loft(TORSO))
    for name, (a, e, w) in ARMS.items():
        y = 1 if name == "l" else -1
        s.add(tube([(-0.008, y * 0.06, 1.542, 0.038), (-0.006, y * 0.118, 1.522, 0.050), (*a, 0.060)], 4), 0.025)
        s.add(tube([(*a, 0.061), (*(a + (e - a) * 0.45), 0.055), (*e, 0.045), (*(e + (w - e) * 0.35), 0.047), (*w, 0.029)], 5), 0.022)
    a, e, w = ARMS["r"]
    hand(s, w, unit((0.86, -0.18, 0.34)), (-0.20, 0.10, 1), ((0.06, 0.10, 0.10), (0.10, 0.16, 0.14), (0.18, 0.24, 0.2), (0.28, 0.34, 0.3)), (0.34, 0.12, 0.14, 0.42), 1, 1.10)
    a, e, w = ARMS["l"]
    hand(s, w, unit((-0.10, -0.90, 0.10)), (-1, 0.10, -0.05), ((0.10, 0.14, 0.12), (0.08, 0.14, 0.12), (0.12, 0.18, 0.12), (0.18, 0.22, 0.2)), (0.26, 0.10, 0.10, 0.34), 1, 1.06)
    return s


def shells():
    """Shell plates on the bodice and three tiers of them over the hips, like the train of a concert gown."""
    out = []
    tone = [SHELL * 1.35, SHELL * 1.7, SHELL * 1.15]
    for k, (z, count, wide, hi, lo) in enumerate(((1.300, 9, 0.058, 0.052, 0.070), (1.225, 9, 0.052, 0.050, 0.066), (1.150, 9, 0.055, 0.050, 0.068), (1.075, 9, 0.070, 0.052, 0.075))):
        for i in range(count):
            q = (i + 0.5 * (k % 2)) / count * math.tau
            p, n = on(q, z, 0.017)
            out.append(kite("bodice_trim", p, n + vec(0, 0, 0.10), (0, 0, 1), wide, hi, lo, 0.014, tone[(i * 2 + k) % 3], EDGE * 0.9))
    out.append(kite("bodice_trim", on(0, 1.345, 0.030)[0], (1, 0, 0.1), (0, 0, 1), 0.024, 0.060, 0.090, 0.012, EDGE, EDGE * 1.4))
    for s in (1, -1):  # a fan of shell ribs over the breast plates
        m = vec(0.076, s * 0.074, 1.372)
        for j in range(5):
            q = math.radians(-52 + 26 * j)
            o = unit((1, s * (0.25 + math.sin(q) * 0.75), 0))
            line = []
            for t in np.linspace(-0.95, 0.62, 6):
                w = vec(o[0] * math.cos(t), o[1] * math.cos(t) , math.sin(t))
                line.append((*(m + w * vec(0.0935, 0.0955, 0.097)), 0.0062 * (1 - 0.35 * abs(t))))
            out.append(strand("bodice_trim", line, [EDGE * 0.7, EDGE * 1.1, EDGE], 4, 0.6, tuple(o)))
    for k, (z, r, drop, wide, count, flare) in enumerate(((0.985, 0.030, 0.150, 0.082, 12, 0.34), (0.880, 0.052, 0.170, 0.098, 12, 0.40), (0.770, 0.072, 0.200, 0.112, 11, 0.42))):
        for i in range(count):
            q = (i + 0.5 * (k % 2)) / count * math.tau
            if math.cos(q) > 0.90 - 0.22 * k:  # open in front: the scales are seen
                continue
            s = float(np.interp(z, PATH[60:, 2], LONG[60:]))
            at, rad, d, back = along(s)
            n = vec(math.cos(q), math.sin(q), 0)
            p = vec(at[0], 0, z) + n * (rad + r)
            side = 1.0 + 0.25 * abs(math.sin(q))
            out.append(kite("hips", p - vec(0, 0, 0.02) + n * drop * 0.12, n + vec(0, 0, flare), n * -flare + vec(0, 0, 1), wide, 0.080, drop * side, 0.026, tone[(i + k) % 3], mix(EDGE, WEB, 0.35)))
    return out


def gorget():
    """A high collar, black pearls and two fans of fin behind the head."""
    out = []
    for z, r, k in ((1.560, 0.0735, 1.0), (1.592, 0.0685, 1.3), (1.624, 0.0655, 1.0)):
        out.append(hoop("collar", (-0.011, 0, z), (0.10, 0, 1), r, 0.0165, 12, 4, SHELL * 1.5 * k, False, 1.1, 0.5))
    out.append(kite("collar", (0.060, 0, 1.578), (1, 0, 0.1), (0, 0, 1), 0.026, 0.044, 0.046, 0.016, EDGE, EDGE * 1.4))
    for row, (r0, drop, count, size) in enumerate(((0.100, 0.055, 15, 0.0150), (0.122, 0.112, 19, 0.0165))):
        for i in range(count):
            q = math.radians(-128 + 256 * i / (count - 1))
            x, y = math.cos(q), math.sin(q)
            z = 1.545 - drop * (0.5 + 0.5 * x) ** 1.5 - 0.012 * row
            p = vec(-0.012 + x * r0 * 0.92, y * r0 * 1.12, z)
            out.append(orb("collar", p + vec(0.012 * max(0, x), 0, 0.006), size, SHELL, SHELL * 2.0, rgb("#b8b4cc"), 7, 5))
    for s in (1, -1):
        m = 6
        tips, roots = [], []
        for i in range(m):
            q = math.radians(62 + 19.5 * i)
            o = unit((math.cos(q) * 0.85 - 0.12, s * math.sin(q), 0))
            roots.append(vec(-0.016 + math.cos(q) * 0.066, s * math.sin(q) * 0.100, 1.530 + 0.008 * i))
            tall = (0.17, 0.265, 0.330, 0.360, 0.350, 0.310)[i]
            tips.append(roots[-1] + o * (0.215, 0.235, 0.220, 0.190, 0.160, 0.130)[i] + vec(0, 0, tall))
        roots, tips = np.array(roots), np.array(tips)
        def web(u, v, roots=roots, tips=tips):
            at = u * (m - 1)
            i = np.minimum(at.astype(int), m - 2)
            t = (at - i)[:, None]
            a, b = roots[i] * (1 - t) + roots[i + 1] * t, tips[i] * (1 - t) + tips[i + 1] * t
            dip = 1 - 0.34 * np.sin(t * math.pi)
            p = a + (b - a) * v[:, None] * mix(1.0, dip, v[:, None])
            return p + np.stack([-0.05 * np.sin(v * math.pi) * (1 - 0.3 * u), np.zeros(len(u)), np.zeros(len(u))], 1)
        p = cloth("collar", web, 10, (0, 0.34, 0.68, 0.90, 1), 0.007, WEB * 0.78, FIN * 1.05, WEB * 1.15, s > 0)
        out.append(p)
        for i in range(m):
            a, b = roots[i], tips[i]
            mid_ = (a + b) / 2 + vec(-0.05 * (1 - 0.3 * i / (m - 1)), 0, 0)
            out.append(strand("collar", [(*a, 0.0125), (*mid_, 0.0105), (*b, 0.0070), (*(b + (b - mid_) * 0.22), 0.001)], [SHELL * 1.4, EDGE * 0.8, EDGE], 5, 0.9))
    return out


def scales():
    out = []
    rng = np.random.default_rng(5)
    s, row = 0.06, 0
    while s < LONG[-1] - 0.06:
        at, r, d, back = along(s)
        gap = 0.052 + 0.26 * r
        count = 6 if r < 0.07 else 8 if r < 0.12 else 10 if r < 0.19 else 12
        upright = d[2] > 0.5
        for i in range(count):
            q = (i + 0.5 * (row % 2)) / count * math.tau
            n = back * math.cos(q) + vec(0, 1, 0) * math.sin(q)
            if not upright and n[2] < -0.50 and at[2] < 0.3:
                continue  # lies on the ground
            o = unit(n + d * 0.06)
            light = max(0.0, float(n @ unit((0.35, 0, 1))) if not upright else -math.cos(q))  # a paler way down her front and along the back
            face = mix(mix(SCALE, BLUE, float(rng.uniform(0.15, 0.75))), SHINE, 0.42 * light ** 2) * float(rng.uniform(0.92, 1.08))
            out.append(shingle("scales", at + n * (r + 0.002), unit(-d - o * float(-d @ o)), np.cross(n, d), o, gap * 1.22, r * math.sin(math.pi / count) * 1.22, 0.008 + 0.022 * r, face, mix(SCALE, SHINE, 0.30)))
        s += gap * 0.80
        row += 1
    return out


def core():
    from planes_kit import Piece
    v, f, _ = rope([(*p[:3], p[3] * 0.975) for p in PATH[::3]], 14, 1, 1.0, (0, 1, 0))
    return [Piece("core", v, f, SCALE * 1.1)]


def fin(part, root, ways, longs, wide, thick=0.008, dip=0.30, bow=(0, 0, 0)):
    """A torn fin: a web between ribs that start close to each other."""
    out, m = [], len(ways)
    root = vec(*root)
    ways = np.array([unit(w) for w in ways], F)
    roots = np.array([root + w * 0.02 + (ways[-1] - ways[0]) * wide * (i / (m - 1) - 0.5) for i, w in enumerate(ways)], F)
    tips = roots + ways * np.array(longs, F)[:, None]
    def web(u, v):
        at = u * (m - 1)
        i = np.minimum(at.astype(int), m - 2)
        t = (at - i)[:, None]
        a, b = roots[i] * (1 - t) + roots[i + 1] * t, tips[i] * (1 - t) + tips[i + 1] * t
        torn = 1 - (dip + 0.10 * np.sin(i * 2.3 + 1)[:, None]) * np.sin(t * math.pi)
        return a + (b - a) * v[:, None] * mix(1.0, torn, v[:, None]) + vec(*bow) * np.sin(v * math.pi)[:, None]
    p = cloth(part, web, (m - 1) * 2, (0, 0.3, 0.6, 0.86, 1), thick, WEB, FIN * 1.15, WEB * 1.2)
    far = np.linalg.norm(np.array([p.v[list(f)].mean(0) for f in p.f]) - root, axis=1) / max(longs)
    p.c = np.clip(p.c * mix(0.62, 1.12, np.clip(far, 0, 1))[:, None], 0, 1)
    out.append(p)
    for a, b in zip(roots, tips):
        mid_ = (a + b) / 2 + vec(*bow)
        out.append(strand(part, [(*a, 0.020), (*mid_, 0.013), (*b, 0.006), (*(b + (b - mid_) * 0.12), 0.001)], [SCALE, FIN, WEB], 5, 0.9))
    return out


def fins():
    out = []
    end = LINE[0][:3]
    for s in (1, -1):  # the two lobes of her tail
        out += fin("fluke", (end[0] + 0.03, s * 0.012, end[2] - 0.03), [(-0.25, s * 0.10, 1), (-0.30, s * 0.45, 0.92), (-0.32, s * 0.85, 0.70), (-0.30, s * 1.15, 0.36), (-0.18, s * 1.25, 0.02)], [0.30, 0.50, 0.66, 0.74, 0.56], 0.04)
    for s, tall in ((1.55, 0.15), (1.95, 0.19), (2.35, 0.20)):  # a low crest along the back of the tail
        at, r, d, back = along(s)
        out += fin("fluke2", at + back * (r - 0.015), [-d * 0.2 + back * 0.9, -d * 0.7 + back * 0.75, -d * 1.1 + back * 0.45], [tall * 0.7, tall, tall * 1.15], 0.10, 0.007, 0.25)
    return out


def dots():
    """Rows of light, like those of deep-sea fish."""
    return [((0.118, -0.135), (0.158, -0.118), (0.196, -0.092), (0.226, -0.058)), ((0.060, 0.205), (0.096, 0.222), (0.134, 0.226))]


def parts():
    skin, body, arms = head(), bodice(), bare()
    front = H.front(skin)
    shapes = [(skin, 1800, True), (scalp(), 240, True), (body, 800, False), (arms, 2100, False)]
    made = H.eyes([(85, 36, "#0c3c46", False), (36, 16, "#22d8d0", True), (16, 8, "#9afff0", True), (8, 0, "#eafffa", True)])
    made += H.lashes(front, "#0a0c16", 1.25, 0.040)
    made += H.line(front, [(0.040, 0.098, 0.008), (0.085, 0.138, 0.015), (0.145, 0.180, 0.015), (0.205, 0.188, 0.010), (0.262, 0.160, 0.003)], "#0e0c18", 0.6, 4, 0.004)
    made.append(cloth("eyes", lambda u, v: np.stack([np.full(len(u), H.h(0.262, 0, 0)[0]) - 0.014 * np.abs(u - 0.5), (u - 0.5) * 0.104 * H.S, H.at[2] + (-0.222 - 0.026 * v) * H.S], 1), 6, (0, 0.5, 1), 0.006, rgb("#e8ecf4"), rgb("#8a90a0"), rgb("#e8ecf4")))  # the upper teeth
    made += mane() + lure() + shells() + gorget() + core() + scales() + fins()
    for s in (1, -1):
        for line in dots():
            for i, (y, z) in enumerate(line):
                made.append(stone("eyes", H.h(front(y * s, z) + 0.006, y * s, z), (0.0042, 0.0052, 0.0052), TEAL if i % 2 else GLARE, i, None, True))
        name = "l" if s > 0 else "r"
        a, e, w = ARMS[name]
        d = unit(e - a)
        for k in range(2):
            for i in range(5):  # on the shoulder and the arm
                q = math.radians(-55 + 27 * i)
                o = unit(np.cross(d, vec(1, 0, 0)))
                o = o if o[2] > 0 else -o
                n = unit(o * math.cos(q) + unit(np.cross(o, d)) * math.sin(q))
                made.append(stone("arm_" + name, a + d * (0.055 + 0.060 * k + 0.014 * math.cos(q)) + n * 0.0605, (0.0062, 0.0062, 0.0062), TEAL if (i + k) % 2 else GLARE, i + k, None, True))
        made.append(hoop("arm_" + name, a + (e - a) * 0.80, d, 0.0515, 0.0060, 10, 4, EDGE))
        made.append(ear("eyes", H.h(-0.045, s * 0.296, -0.070), H.h(-0.190, s * 0.500, 0.120), (1, s * 0.5, 0.0), 0.052, WEB * 0.9, FIN, 0.008))
        made.append(ear("eyes", H.h(-0.050, s * 0.292, -0.110), H.h(-0.170, s * 0.450, -0.110), (1, s * 0.5, 0.0), 0.034, WEB * 0.8, FIN, 0.007))
    return shapes, made, lambda near: [], []


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms"):
        c = shade(SKIN, PALE, n, 0.45, 0.55, -0.6, 0.75)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            lid = (q[0] > 0.1) & (a > 0.036) & (a < 0.246) & (q[2] > 0.012) & (q[2] < 0.100)
            c[lid] = mix(c[lid], rgb("#2a1c50"), 0.62)
            d = np.hypot(q[1] / 0.082, (q[2] + 0.286) / 0.094)
            lips = (d < 1.34) & (q[0] > 0.18)
            c[lips] = shade(rgb("#1e1226"), rgb("#5a3a5e"), n[lips])
            hole = (d < 0.86) & (q[0] > 0.1) & (q[0] < 0.300)
            c[hole] = mix(rgb("#3a0c22"), rgb("#8a3450"), smooth(-0.30, -0.35, q[2][hole])[:, None])
        else:
            for name, (a, e, _w) in ARMS.items():
                mine = (y > 0) == (name == "l")
                t = np.clip((p - e) @ (_w - e) / float((_w - e) @ (_w - e)), 0, 1.5)  # below the elbow, the hand too
                far = np.linalg.norm(p - e - t[:, None] * (_w - e), axis=1)
                glove = mine & (((p - a) @ unit(e - a) > 0.80 * float(np.linalg.norm(e - a))) & (np.abs(y) > 0.21) | (far < 0.10) & (t > 0) & (x > 0.02) | (np.linalg.norm(p - _w - vec(-0.01, 0.09 * np.sign(-a[1]) * (name == "l"), 0), axis=1) < 0.15) & (x > 0.150))
                glove |= mine & (x > 0.165) & (z < 1.44) & (np.abs(y) < 0.23)  # the hand on her heart
                c[glove] = shade(GLOVE, SHEEN, n[glove], 0.6, 0.4, 0.0, 1.0)
        return c
    if part == "hair":
        return shade(MANE[0], MANE[1] * 0.8, n)
    return shade(SHELL * 1.1, EDGE * 0.85, n, 0.5, 0.45, -0.3, 1.0)


def skeleton():
    joints, parents = {"body": (0, 0, 0.30)}, {}
    up = "body"
    for i in range(JOINTS):
        x = FIRST - GAP * i
        joints[f"coil_{i}"] = (x, 0, float(np.interp(x, PATH[:70, 0], PATH[:70, 2])))
        parents[f"coil_{i}"] = up
        up = f"coil_{i}"
    up = "body"
    for i, z in enumerate(NECK):
        joints[f"neck_{i}"] = (float(np.interp(z, PATH[70:, 2], PATH[70:, 0])), 0, z)
        parents[f"neck_{i}"] = up
        up = f"neck_{i}"
    joints["head"], parents["head"] = (-0.004, 0, 1.640), up
    for name, (a, e, _w) in ARMS.items():
        joints["arm_" + name], joints["fore_" + name] = tuple(map(float, a)), tuple(map(float, e))
        parents["arm_" + name], parents["fore_" + name] = up, "arm_" + name
    for i in range(7):
        joints[f"tress_{i}"], parents[f"tress_{i}"] = H.h(0.24, 0, 0.30) if i == 6 else H.h(-0.16, 0, 0.18), "head"
    return joints, parents


def column(p):
    """Everything from the ground to the shoulders bends softly."""
    x, _, z = p.T
    out = {"body": np.ones(len(p), F)}
    def over(name, before, w):
        out[name] = out[before] * w
        out[before] = out[before] * (1 - w)
    before = "body"
    low = z < 0.48 + 0.6 * np.maximum(0, -x - 0.3)
    for i in range(JOINTS):
        at = FIRST - GAP * i
        over(f"coil_{i}", before, smooth(at + (0.085 if i else 0.17), at - (0.085 if i else 0.13), x) * low)
        before = f"coil_{i}"
    before = "body"
    for i, h in enumerate(NECK):
        over(f"neck_{i}", before, smooth(h - 0.09, h + 0.09, z) * (x > -0.45))
        before = f"neck_{i}"
    return out


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes"):
        return {"head": one}
    if part[:5] == "tress" or part[:4] == "arm_":
        return {part: one}
    if part == "skin":
        w = smooth(1.58, 1.66, z)
        return {"head": w, "neck_3": 1 - w}
    if part == "collar":
        return {"neck_3": one}
    if part == "fluke":
        return {f"coil_{JOINTS - 1}": one}
    if part == "hips":
        return {"neck_1": 1 - smooth(0.90, 1.02, z), "neck_2": smooth(0.90, 1.02, z)}
    if part == "arms":
        from planes_kit import limb_weights
        out = limb_weights(p, ARMS, TORSO, 0.0, 0.060, 0.026)
        rest = out.pop("body")
        for name, w in column(p).items():
            out[name] = w * rest
        return out
    return column(p)


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.14) & (q[2] > -0.05) | (q[2] > 0.42) | (z < 1.585)
    if part == "bodice":
        return z < 1.00
    if part == "arms":
        return (z < 1.36) & (np.abs(y) < 0.16) & (x < 0.13)
    return np.zeros(len(p), bool)
