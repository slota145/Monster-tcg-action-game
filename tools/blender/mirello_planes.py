"""Mirello in clean planes: an actor of liquid mirror, a fan of mirror shards behind his head, three mirrors that play his faces. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, around, bones, boot, button, cloth, grin, hand, hoop, leg_weights, limb_weights, rope, sector_weights, shade, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, tube, unit, vec

HELD = {}
H = Head(0.312, (0.034, 0, 1.712))
H.set_eyes((0.216, 0.128, 0.000), 0.098, 0.050, 0.034, 0.018)
DEEP, STEEL, SILVER, WHITE = rgb("#4a5266"), rgb("#8e98ae"), rgb("#ccd4e2"), rgb("#fbfdff")
TEAL, SEA = rgb("#0a4a54"), rgb("#1c929c")
GOLD, BRASS = rgb("#f2c04c"), rgb("#a06c1c")
CLOTH, GREY = rgb("#1c1e28"), rgb("#4c5064")
LEATHER, TAN = rgb("#241411"), rgb("#523325")
WARM, LILAC = rgb("#ffe6b0"), rgb("#b49aff")
UP = vec(0, 0, 1)
TORSO = [(0.90, 0.104, 0.138, -0.004), (1.00, 0.092, 0.124, 0.000), (1.12, 0.102, 0.144, 0.004), (1.26, 0.122, 0.186, 0.010), (1.38, 0.118, 0.204, 0.002), (1.47, 0.084, 0.168, -0.010), (1.53, 0.056, 0.094, -0.014)]
ARMS = {"l": (vec(-0.004, 0.226, 1.432), vec(0.040, 0.450, 1.290), vec(0.170, 0.640, 1.385)),
        "r": (vec(-0.004, -0.226, 1.432), vec(0.050, -0.420, 1.205), vec(0.232, -0.222, 1.222))}


def chrome(n, k=1.0):
    """A mirror made of planes: a dark horizon, a bright sky, a second light from below."""
    up = n[:, 2] * 0.72 + n[:, 0] * 0.34 + n[:, 1] * 0.22
    at = [-1.0, -0.62, -0.30, -0.04, 0.10, 0.34, 0.62, 1.0]
    looks = np.array([STEEL, DEEP, STEEL * 0.95, DEEP * 1.15, STEEL * 1.1, SILVER, WHITE, SILVER * 1.05], F)
    return np.stack([np.interp(up, at, looks[:, i]) for i in range(3)], 1) * k


def normals(p):
    out = []
    for f in p.f:
        a = np.zeros(3)
        for i in range(1, len(f) - 1):
            a = a + np.cross(p.v[f[i]] - p.v[f[0]], p.v[f[i + 1]] - p.v[f[0]])
        out.append(unit(a))
    return np.array(out, F)


def head():
    """He has just said something very witty."""
    s = Shape("skin", step=0.0022)
    s.add(H.ball((-0.075, 0, 0.150), (0.380, 0.296, 0.335)))
    s.add(H.ball((0.085, 0, -0.090), (0.258, 0.206, 0.315)), 0.10)
    for y in (1, -1):
        s.add(H.tube([(-0.05, y * 0.212, -0.12, 0.048), (0.03, y * 0.192, -0.275, 0.052), (0.17, y * 0.112, -0.392, 0.050), (0.25, 0, -0.418, 0.052)]), 0.06)
        s.add(H.ball((0.200, y * 0.170, -0.085), (0.080, 0.076, 0.054)), 0.028)
        s.add(H.ball((0.206, y * 0.138, -0.180), (0.086, 0.076, 0.080)), 0.034)
    s.add(H.ball((0.278, 0, -0.408), (0.052, 0.070, 0.046)), 0.024)
    s.add(H.ball((0.224, 0, -0.272), (0.108, 0.138, 0.118)), 0.034)
    for y in (1, -1):
        s.add(H.tube([(0.314, y * 0.03, 0.084, 0.028), (0.298, y * 0.13, 0.110, 0.030), (0.212, y * 0.220, 0.096, 0.026)]), 0.022)
        s.cut(H.ball((0.345, y * 0.130, 0.000), (0.085, 0.100, 0.062)), 0.015)
    s.add(H.tube([(0.304, 0, 0.070, 0.026), (0.348, 0, -0.022, 0.019), (0.402, 0, -0.116, 0.022)]), 0.012)
    for y in (1, -1):
        s.add(H.ball((0.352, y * 0.030, -0.134), (0.031, 0.020, 0.018)), 0.008)
        s.add(H.ball((-0.030, y * 0.305, 0.000), (0.055, 0.024, 0.090)), 0.012)  # ears
    s.teeth, s.edges = grin(H, s, 0.118, -0.216, -0.284, 0.024, 6)
    H.add_lids(s, 0.007, 0.012)
    s.add(tube([(-0.020, 0, 1.42, 0.072), (-0.012, 0, 1.51, 0.056), (0.002, 0, 1.605, 0.055)], 4), 0.014)
    s.add(ball((0.030, 0, 1.425), (0.075, 0.100, 0.060)), 0.03)  # the chest in the open collar
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.090, 0, 0.185), (0.392, 0.316, 0.338)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.330 + 0.7 * np.maximum(0, np.abs(y) - 0.08), 0.02 - x), np.maximum(z - 0.10, -0.12 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.50))), 0.004)
    return s


def hair():
    """A wave just before it breaks, over his right brow; short and combed back at the sides."""
    out = []
    def one(points, k=1.0, up=None, flat=0.5, looks=None):
        out.append(strand("hairfront", [(*H.h(*p[:3]), p[3] * H.S) for p in points], looks or [STEEL * 1.1, SILVER, WHITE, SILVER, WHITE], 5, flat, up, k, False, 2))
    for i in range(7):  # the back of the wave: from the brow over the crown
        t = i / 6
        y = 0.225 - 0.40 * t
        one([(0.150, y * 0.98, 0.215, 0.075), (0.225, y - 0.01, 0.345, 0.100), (0.200, y - 0.05, 0.485, 0.118), (0.060, y * 0.95 - 0.07, 0.560, 0.120), (-0.140, y * 0.95 - 0.05, 0.545, 0.118), (-0.330, y * 0.85 - 0.02, 0.400, 0.105), (-0.420, y * 0.75, 0.220, 0.050)],
            0.88 + 0.06 * (i % 3), (0.3, 0.1, 1), 0.52)
    for i in range(5):  # its crest: up from the brow, over to his right, and it rolls under itself
        t = i / 4
        x, big, far = 0.310 - 0.280 * t, (0.84, 1.12, 0.96, 1.26, 1.02)[i], (-150, -96, -128, -66, -40)[i]
        c = vec(0, -0.300 - 0.06 * t, 0.500 + 0.04 * t)  # the middle of the roll
        line = [(x - 0.10, 0.215, 0.270 + 0.10 * t, 0.055), (x - 0.03, 0.150, 0.430 + 0.08 * t, 0.095), (x, 0.010, 0.590 + 0.07 * t, 0.118)]
        for part, r, fat in ((0.0, 0.245, 0.124), (0.22, 0.252, 0.116), (0.44, 0.245, 0.096), (0.64, 0.225, 0.070), (0.84, 0.190, 0.038), (1.0, 0.165, 0.002)):
            q = math.radians(68 + (far - 68) * part)
            r += 0.055 * max(0.0, part - 0.7) * (1 if i % 2 else -1)
            line.append((x + 0.02 * math.sin(q) + (0.07, -0.02, 0.05, -0.06, -0.10)[i] * part ** 2, c[1] - math.cos(q) * r * big, c[2] + math.sin(q) * r * big, fat))
        one(line, (0.98, 0.86, 1.04, 0.90, 1.0)[i], None, 0.42, [STEEL * 1.1, SILVER, WHITE, WHITE, SILVER, STEEL * 1.2, WHITE])
    for s in (1, -1):
        for j, (z, l) in enumerate(((0.250, 1.0), (0.150, 0.98), (0.055, 0.92))):  # the sides
            one([(0.150 - 0.05 * j, s * (0.215 + 0.022 * j), z + 0.02, 0.060), (0.020 - 0.03 * j, s * (0.285 + 0.010 * j), z + 0.040, 0.105), (-0.170, s * 0.305, z + 0.030, 0.118), (-0.320 * l, s * 0.245, z - 0.010, 0.095), (-0.415 * l, s * 0.150, z - 0.060, 0.020)], 0.80 + 0.06 * j, (0, s, 0.25), 0.34, [STEEL, STEEL * 1.25, SILVER, STEEL * 1.3, STEEL])
        one([(0.095, s * 0.270, 0.080, 0.036), (0.090, s * 0.288, -0.040, 0.030), (0.105, s * 0.276, -0.140, 0.003)], 0.85, (0, s, 0), 0.5, [STEEL, SILVER, STEEL])
    for i in range(5):  # the nape
        y = (i - 2) * 0.095
        one([(-0.400, y * 1.1, 0.160, 0.080), (-0.440, y * 1.15, 0.000, 0.085), (-0.390, y, -0.150, 0.055), (-0.350, y * 0.9, -0.235, 0.004)], 0.84 + 0.05 * (i % 2), (-1, 0, 0), 0.4, [STEEL, SILVER, STEEL * 1.2])
    return out


def coat():
    s = Shape("coat", step=0.0040)
    s.add(loft(TORSO, 0.026))
    for y in (1, -1):
        s.add(ball((0.045, y * 0.090, 1.335), (0.090, 0.098, 0.095)), 0.04)
        a, e, w = ARMS["l" if y > 0 else "r"]
        d2 = unit(w - e)
        s.add(tube([(-0.008, y * 0.07, 1.505, 0.040), (-0.006, y * 0.145, 1.485, 0.056), (*a, 0.066)], 4), 0.018)
        end = float(np.linalg.norm(w - e)) - 0.050
        s.add(tube([(*a, 0.066), (*(a + (e - a) * 0.5), 0.060), (*e, 0.054), (*(e + d2 * end), 0.046)], 5), 0.022)
    def neck(p):  # open nearly to the breastbone
        x, y, z = p.T
        return np.maximum(1.345 + 1.9 * np.abs(y) - z, 0.035 - x) * 0.45
    s.cut((neck, vec(0, -0.2, 1.3), vec(0.3, 0.2, 1.65)), 0.0)
    s.cut(tube([(-0.014, 0, 1.46, 0.080), (-0.010, 0, 1.62, 0.084)], 1), 0.0)
    return s


def hands():
    s = Shape("arms", step=0.0022)
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        s.add(tube([(*(e + (w - e) * 0.60), 0.036), (*w, 0.029)], 1), 0.02)
    a, e, w = ARMS["l"]
    hand(s, w, unit((0.45, 0.88, 0.12)), (0.25, -0.20, 1), ((0.10, 0.12, 0.10), (0.16, 0.20, 0.16), (0.24, 0.30, 0.2), (0.34, 0.40, 0.3)), (0.24, 0.08, 0.10, 0.30), 1, 1.20)
    a, e, w = ARMS["r"]
    hand(s, w, unit((-0.20, 0.92, 0.34)), (-1, -0.20, 0.0), ((0.08, 0.14, 0.12), (0.10, 0.16, 0.14), (0.14, 0.20, 0.16), (0.20, 0.26, 0.2)), (0.24, 0.08, 0.08, 0.28), 1, 1.12)
    return s


def trousers():
    s = Shape("trousers", step=0.0042)
    s.add(loft([(0.86, 0.084, 0.122, -0.004), (0.94, 0.100, 0.134, -0.004), (1.02, 0.092, 0.124, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.004, y * 0.074, 0.92, 0.086), (0.012, y * 0.086, 0.76, 0.078), (0.018, y * 0.092, 0.59, 0.058), (0.002, y * 0.094, 0.48, 0.056), (0.0, y * 0.094, 0.40, 0.050)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.0036)
    for y in (1, -1):
        boot(s, y * 0.094, 0.94, 0.470, 0.064)
    return s


# --- the coat's gold
def on_coat(body, y, z, more=0.0):
    return vec(float(body.front(y, z, start=0.42)[0]) + more, y, z)


def strip(body, line, wide, lift=0.006, colour=None):
    line = np.array(line, F)
    colour = GOLD if colour is None else colour
    def f(u, v):
        t = u * (len(line) - 1)
        c = np.stack([np.interp(t, np.arange(len(line)), line[:, i]) for i in range(2)], 1)
        d = np.gradient(c, axis=0)
        d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
        q = c + np.stack([-d[:, 1], d[:, 0]], 1) * ((v - 0.5) * 2 * wide)[:, None]
        return np.array([on_coat(body, y, z, lift) for y, z in q], F)
    return cloth("trim", f, (len(line) - 1) * 2, (0, 0.5, 1), 0.007, colour, colour * 0.7, colour * 0.7, False)


def trims(body):
    out = [strip(body, [(0, 1.020), (0, 1.130), (0, 1.240), (0, 1.335)], 0.010)]
    for s in (1, -1):
        out.append(strip(body, [(s * 0.052, 1.020), (s * 0.062, 1.130), (s * 0.104, 1.250), (s * 0.138, 1.340), (s * 0.150, 1.410)], 0.0055))
        out.append(strip(body, [(s * 0.004, 1.342), (s * 0.034, 1.402), (s * 0.066, 1.455)], 0.010, 0.008))
    for z in (1.07, 1.14, 1.21, 1.28):
        out.append(button("trim", on_coat(body, 0, z, 0.008), (1, 0, 0.1), 0.0105, WARM, 0.010))
    return out


def peplum():
    """Short skirts of the doublet, with points."""
    def f(u, v):
        a = np.radians(5 + 350 * u)
        k = 0.7 * v + 0.3 * v * v
        point = np.abs(((u * 6) % 1) - 0.5) * 2  # 1 between the panels
        front = smooth(0.12, 0.0, np.minimum(u, 1 - u))
        x = -0.002 + np.cos(a) * (0.120 + 0.060 * k)
        y = np.sin(a) * (0.152 + 0.062 * k)
        return np.stack([x, y, 1.024 - (0.120 + 0.045 * (1 - point) + 0.05 * front) * v], 1)
    return f


def shoulder(s):
    """A cap of slashed teal with gold bars."""
    a, e, _ = ARMS["l" if s > 0 else "r"]
    d = unit(e - a)
    out = vec(0.10, s, 0.35)
    out = unit(out - d * float(out @ d))
    side = np.cross(d, out)
    name = "arm_" + ("l" if s > 0 else "r")
    def f(grow, colour, edge, u0=-118, u1=118, part=name, lo=0.0, hi=1.0, thick=0.012, n=9):
        def g(u, v):
            q = np.radians(u0 + (u1 - u0) * u)
            t = lo + (hi - lo) * v
            r = 0.050 + 0.046 * np.sin(np.clip(0.18 + t * 0.72, 0, 1) * math.pi) ** 0.8 + grow
            c = a - d * 0.055 + np.outer(t * 0.150, d)
            return c + np.outer(np.cos(q) * r, out) + np.outer(np.sin(q) * r, side)
        return cloth(part, g, n, (0, 0.3, 0.65, 1) if hi - lo > 0.5 else (0, 1), thick, colour, TEAL * 0.6, edge)
    cap = [f(0.0, mix(TEAL, SEA, 0.55), GOLD)]
    cap.append(f(0.007, GOLD, GOLD * 0.8, lo=0.0, hi=0.10, thick=0.008))
    for q in (-90, -45, 0, 45, 90):
        cap.append(f(0.007, GOLD, GOLD * 0.8, q - 4, q + 4, n=1, thick=0.008))
    return cap


# --- mirrors
def pane(part, root, way, out, long, wide, tone, rim=GOLD, thick=0.010, shape=None, glow=False):
    """A shard of a mirror with a bevelled frame; out = where its bright side looks."""
    d = unit(way)
    n = unit(vec(*out) - d * float(vec(*out) @ d))
    a = np.cross(n, d)
    shape = shape or ((0.0, -0.34), (0.78, -1.0), (1.0, 0.0), (0.78, 1.0), (0.0, 0.34))
    m = len(shape)
    mid = np.array([sum(q[0] for q in shape) / m, 0.0])
    def at(t, w, lift, k=1.0):
        t, w = mid[0] + (t - mid[0]) * k, w * k
        return vec(*root) + d * long * t + a * wide * w + n * lift
    edge = min(0.90, 1 - 0.011 / wide)
    v = [at(t, w, -thick) for t, w in shape] + [at(t, w, thick) for t, w in shape] + [at(t, w, thick, edge) for t, w in shape] + [at(t, w, thick * 0.4, edge * 0.97) for t, w in shape]
    v += [at(mid[0] + 0.12, 0.10, thick * 0.9), at(mid[0] + 0.05, -0.12, -thick * 2.4)]
    f, c = [], []
    for i in range(m):  # its back is cut too
        f.append((4 * m + 1, i, (i + 1) % m))
        c.append((STEEL * 0.78, STEEL * 1.05, DEEP * 1.25, STEEL * 0.9, mix(STEEL, LILAC, 0.3))[i % 5])
    for i in range(m):
        j = (i + 1) % m
        f += [(i, m + i, m + j, j), (m + i, 2 * m + i, 2 * m + j, m + j), (2 * m + i, 3 * m + i, 3 * m + j, 2 * m + j), (3 * m + i, 4 * m, 3 * m + j)]
        c += [rim * 0.75, rim * (1.1 if i % 2 else 0.95), rim * 0.55, tone[i % len(tone)]]
    return Piece(part, v, [q[::-1] for q in f], np.clip(np.array(c), 0, 1), glow)


def fan():
    """Nine shards behind his head, like the tail of a peacock."""
    out = []
    for i in range(9):
        q = math.radians(-84 + 21 * i)
        y, z = math.sin(q), math.cos(q)
        long = 0.335 + 0.120 * math.cos(q) ** 2 + (0.03 if i % 2 else 0.0)
        root = vec(-0.066 - 0.012 * (i % 2), y * 0.105, 1.505 + z * 0.065)
        way = unit((-0.34 + 0.42 * abs(y) ** 2, y, z * 0.95 + 0.14))
        k = [SILVER, WHITE, mix(SILVER, LILAC, 0.22), mix(WHITE, WARM, 0.35), STEEL * 1.25]
        out.append(pane("fan", root, way, (1, 0, 0.30), long, 0.066, k[i % 5:] + k[:i % 5]))
    return out


SHARDS = (("mirror_0", vec(0.10, 0.72, 1.80), (0.90, -0.30, 0.34), "furious"), ("mirror_1", vec(0.12, -0.74, 1.52), (0.90, 0.32, 0.36), "proud"), ("mirror_2", vec(0.16, 0.84, 0.98), (0.84, -0.30, 0.48), "laughing"))


def faces():
    """Three mirrors play three roles of his."""
    out = []
    shape = ((-0.02, -0.18), (0.32, -0.92), (0.80, -0.86), (1.0, 0.16), (0.70, 0.94), (0.20, 0.80))
    for name, c, look, role in SHARDS:
        n = unit(look)
        up = unit(UP - n * float(UP @ n))
        a = np.cross(up, n)  # his left is on the right of the picture
        out.append(pane(name, c - up * 0.20, up, n, 0.40, 0.135, [STEEL * 1.15, SILVER * 0.92, SILVER, STEEL * 1.25, SILVER * 0.96, STEEL * 1.2], mix(WHITE, LILAC, 0.18), 0.009, shape))
        def at(y, z, lift=0.0):
            return c + a * y + up * z + n * (0.017 + lift)
        def flat(points, colour, lift=0.0, glow=False):
            out.append(Piece(name, [at(y, z, lift) for y, z in points], [tuple(range(len(points)))], colour, glow))
        def bar(points, r, colour, lift=0.006, glow=False):
            out.append(strand(name, [(*at(y, z, lift), q * r) for y, z, q in points], [colour, colour], 4, 0.5, tuple(n), 1.0, glow))
        # the mask: a jaw, cheeks, a brow; hair swept up
        face_ = [(0, -0.092), (0.030, -0.078), (0.054, -0.030), (0.057, 0.030), (0.040, 0.066), (-0.040, 0.066), (-0.057, 0.030), (-0.054, -0.030), (-0.030, -0.078)]
        v = [at(y, z) for y, z in face_] + [at(0, -0.010, 0.030), at(0, 0.040, 0.020)]
        k = len(face_)
        f = [(i, (i + 1) % k, k) for i in range(k) if i != 4] + [(4, k + 1, k), (k + 1, 5, k), (4, 5, k + 1)]
        out.append(Piece(name, v, f, np.array([WHITE * (1.0, 0.88, 0.80, 0.94)[i % 4] for i in range(len(f))])))
        for j, (y, z, w) in enumerate(((-0.040, 0.058, 0.030), (-0.008, 0.068, 0.034), (0.026, 0.066, 0.032))):
            bar([(y, z - 0.004, 0.5), (y - 0.004, z + 0.028, 1.0), (y - 0.022, z + 0.046, 0.7), (y - 0.046, z + 0.044, 0.05)], w * 0.62, (SILVER, WHITE, STEEL * 1.3)[j], 0.012)
        for s in (1, -1):
            e = 0.0265 * s
            if role == "laughing":
                bar([(e - 0.014, 0.004, 0.3), (e, 0.014, 1.0), (e + 0.014, 0.004, 0.3)], 0.0050, DEEP * 0.7, 0.026)
                bar([(e - 0.016, 0.026, 0.3), (e, 0.036, 1.0), (e + 0.016, 0.028, 0.3)], 0.0046, DEEP, 0.022)
            else:
                flat([(e - 0.013, 0.004), (e, -0.002), (e + 0.013, 0.004), (e + 0.008, 0.013), (e - 0.008, 0.013)][::1], rgb("#ffcf4a"), 0.027, True)
                fierce = 0.010 if role == "furious" else -0.004
                bar([(e - s * 0.014, 0.020 - fierce, 1.0), (e + s * 0.003, 0.025, 1.0), (e + s * 0.019, 0.022 + fierce * 0.8, 0.3)], 0.0056, DEEP * 0.8, 0.026)
        bar([(0, 0.016, 0.5), (0, -0.018, 1.2)], 0.0060, SILVER * 0.9, 0.032)
        if role == "proud":
            bar([(-0.018, -0.046, 0.3), (0, -0.048, 1.0), (0.022, -0.040, 0.3)], 0.0046, DEEP * 0.7, 0.020)
        elif role == "furious":
            flat([(-0.022, -0.066), (0.022, -0.066), (0.014, -0.034), (-0.014, -0.034)], DEEP * 0.35, 0.026)
            flat([(-0.013, -0.041), (0.013, -0.041), (0.012, -0.035), (-0.012, -0.035)], WHITE, 0.0275)
        else:
            flat([(-0.030, -0.032), (-0.012, -0.066), (0.012, -0.066), (0.030, -0.032)], DEEP * 0.35, 0.026)
            flat([(-0.026, -0.034), (-0.022, -0.042), (0.022, -0.042), (0.026, -0.034)], WHITE, 0.0275)
    return out


def cape(u, v):
    """Liquid mirror from his left shoulder across the back; the hem runs out over the floor."""
    a = np.radians(64 + 186 * u)  # from the left side round the back
    fall = np.clip(v / 0.84, 0, 1)
    pool = np.clip((v - 0.84) / 0.16, 0, 1)
    fold = (0.55 * np.sin(a * 6.0 + 0.5) + 0.45 * np.sin(a * 11.0 + 1.7)) * smooth(0.04, 0.7, v)
    r = 0.045 + 0.060 * fall + 0.190 * fall ** 2.2 + 0.150 * pool * (1 + 0.5 * np.sin(a * 7.0))
    top = smooth(0.0, 0.14, v)
    x = -0.030 + np.cos(a) * (0.052 + 0.058 * top + r + 0.030 * fold) - 0.085 * fall
    y = 0.030 * (1 - fall) + np.sin(a) * (0.160 + 0.038 * top + r * 1.05 + 0.030 * fold)
    high = 1.515 - 0.055 * np.abs(np.sin(a)) - 0.030 * smooth(0.55, 1.0, u)
    z = high * (1 - fall) + 0.018 * fall + 0.012 * (1 - pool) * smooth(0.8, 1, fall)
    return np.stack([x, y, z], 1).astype(F)


def mantle():
    p = cloth("cape", cape, 34, tuple(np.linspace(0, 0.84, 15)) + (0.90, 0.95, 1.0), 0.012, SILVER, STEEL, WHITE)
    mid = np.array([p.v[list(f)].mean(0) for f in p.f], F)
    a, z = np.arctan2(mid[:, 1], mid[:, 0] + 0.05) % math.tau, mid[:, 2]
    # long streaks of a reflection run down with the folds and bend a little on the way
    flow = a * 9.0 + 0.9 * np.sin(z * 2.6 + a)
    at = (0.5 + 0.5 * np.sin(flow)) * 0.75 + 0.25 * (0.5 + 0.5 * np.sin(flow * 2.3 + 1.1))
    stops = [0.0, 0.25, 0.40, 0.55, 0.72, 1.0]
    looks = np.array([DEEP * 1.3, STEEL * 0.80, STEEL * 1.15, SILVER, WHITE, WHITE], F)
    look = np.stack([np.interp(at, stops, looks[:, i]) for i in range(3)], 1)
    tint = np.sin(a * 2.4 + z * 1.6)[:, None]
    look = mix(look, look * np.where(tint > 0, LILAC * 1.3, WARM * 1.04), 0.32 * np.abs(tint) ** 1.5)
    inner = (p.c == STEEL.astype(p.c.dtype)).all(1)
    look[inner] = mix(look[inner], DEEP, 0.55)
    return Piece("cape", p.v, p.f, np.clip(look, 0, 1))


POSES = (((0.05, 0.06), (0.10, 0.10), (-0.07, 0.05), (-0.06, 0.115), (0.045, -0.10), (-0.030, -0.11)),
         ((0.07, 0.00), (0.11, 0.045), (-0.05, 0.03), (-0.02, 0.075), (0.030, -0.11), (-0.055, -0.09)),
         ((0.06, 0.015), (0.030, -0.030), (-0.08, 0.075), (-0.12, 0.11), (0.020, -0.11), (-0.045, -0.105)))


def reflections():
    """The roles he has played stand in the cape."""
    out = []
    ink = DEEP * 0.42
    for (u, v, k), pose in zip(((0.30, 0.34, 1.15), (0.62, 0.42, 1.2), (0.46, 0.60, 1.25), (0.80, 0.60, 1.1), (0.14, 0.58, 1.1)), POSES + POSES[:2]):
        def at(y, z):
            uv = (np.array([u + y / 1.35], F), np.array([v - z / 1.62], F))
            p = cape(*uv)[0]
            e = 0.01
            du, dv = cape(uv[0] + e, uv[1])[0] - p, cape(uv[0], uv[1] + e)[0] - p
            n = unit(np.cross(du, dv))
            if n[0] * p[0] + n[1] * p[1] < 0:
                n = -n
            return p + n * 0.016
        def limb(points, r):
            o = at(points[0][0] * k, points[0][1] * k)
            out.append(strand("cape", [(*at(y * k, z * k), q * r * k) for y, z, q in points], [ink, ink], 4, 0.25, (o[0], o[1], 0)))
        limb([(0, 0.055, 0.6), (0.002, 0.035, 1.0), (0, -0.005, 0.7), (0, -0.030, 0.85)], 0.030)
        limb([(0, 0.062, 0.5), (0.002, 0.080, 1.0), (0.001, 0.100, 0.5)], 0.017)
        for side, (e, w) in enumerate((pose[0:2], pose[2:4])):
            s = 1 if side == 0 else -1
            limb([(s * 0.018, 0.046, 1.0), (*e, 0.8), (*w, 0.3)], 0.0105)
        for s, foot in ((1, pose[4]), (-1, pose[5])):
            limb([(s * 0.010, -0.025, 1.0), (foot[0] * 0.75, foot[1] * 0.55, 0.85), (*foot, 0.4)], 0.014)
    return out


def drops():
    """Spilled mirror around the hem."""
    out = []
    for x, y, r in ((-0.62, 0.22, 0.050), (-0.56, -0.26, 0.036), (-0.30, 0.56, 0.042), (-0.70, -0.02, 0.028)):
        v = [vec(x + math.cos(q) * r * 1.25, y + math.sin(q) * r, 0.006) for q in np.linspace(0, math.tau, 8)[:-1]]
        w = [vec(x + math.cos(q) * r * 0.85, y + math.sin(q) * r * 0.66, 0.018) for q in np.linspace(0, math.tau, 8)[:-1]]
        f = [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)] + [tuple(range(7, 14))]
        out.append(Piece("cape", v + w, f, np.array([STEEL if i % 2 else SILVER for i in range(7)] + [WHITE])))
    return out


def cuffs():
    out = []
    for name, looks, big in (("l", (BRASS * 1.4, GOLD, WARM), 1.0), ("r", (STEEL, SILVER, WHITE), 0.80)):
        a, e, w = ARMS[name]
        d = unit(w - e)
        end = w - d * 0.018
        v, f, t = rope([(*end, 0.032), (*(end + d * 0.004), 0.039), (*(end - d * 0.055), 0.049), (*(end - d * 0.112 * big), 0.066 * (0.6 + 0.4 * big)), (*(end - d * 0.116 * big), 0.058 * (0.6 + 0.4 * big)), (*(end - d * 0.06), 0.040)], 9)
        made = Piece("cuff_" + name, v, f, looks[1])
        n = normals(made)
        out.append(Piece("cuff_" + name, v, f, shade(looks[0], looks[2], n, 0.6, 0.4, -0.7, 0.9) if name == "l" else chrome(n)))
        out.append(hoop("cuff_" + name, end - d * 0.108 * big, d, 0.066 * (0.6 + 0.4 * big), 0.0060, 9, 4, looks[2]))
        out.append(hoop("cuff_" + name, end - d * 0.040, d, 0.047, 0.0045, 9, 4, looks[2]))
    for s in (1, -1):
        y = s * 0.094
        v, f, t = rope([(-0.004, y, 0.395, 0.066), (-0.004, y, 0.405, 0.080), (-0.004, y, 0.490, 0.092), (-0.004, y, 0.497, 0.080), (-0.004, y, 0.46, 0.050)], 8)
        out.append(Piece("knee_" + ("l" if s > 0 else "r"), v, f, np.where((t > 0.7)[:, None], LEATHER * 0.6, TAN * 0.95) * np.ones((len(f), 1))))
    return out


def parts():
    skin, body, legs = head(), coat(), trousers()
    brow = H.front(skin)
    shapes = [(skin, 1900, False), (scalp(), 240, True), (body, 1500, False), (legs, 420, True), (boots(), 800, True), (hands(), 1900, False)]
    made = H.eyes([(86, 47, "#dfe5f0", False), (47, 38, "#5a3206", False), (38, 15, "#ffb41a", True), (15, 0, "#341a04", False)])
    made += H.lashes(brow, "#20242e", 0.95)
    for s, rise in ((1, 0.034), (-1, 0.0)):  # one brow goes up
        v, f, _ = rope([(*H.h(brow(y * s, z) + 0.004, y * s, z), r * H.S) for y, z, r in ((0.036, 0.078 + rise * 0.3, 0.013), (0.090, 0.106 + rise, 0.022), (0.150, 0.132 + rise * 0.9, 0.019), (0.222, 0.116 + rise * 0.3, 0.005))], 4, 1, 0.6, (1, 0, 0.3), 0.5)
        made.append(Piece("eyes", v, f, DEEP * 0.72))
    made += skin.teeth
    for side, r in ((0, 0.010), (1, 0.013)):  # lips
        line = []
        for y in np.linspace(-0.122, 0.122, 9):
            z = skin.edges(np.array([y]))[side][0] + (0.008 if side == 0 else -0.010)
            line.append((*H.h(brow(float(y), float(z)) + 0.002, float(y), float(z)), r * H.S * max(0.25, 1 - (y / 0.122) ** 2)))
        v, f, _ = rope(line, 4, 1, 0.7, (1, 0, 0.2), 0.5)
        made.append(Piece("eyes", v, f, STEEL * (0.72 if side == 0 else 0.92)))
    made += hair() + trims(body) + fan() + faces() + reflections() + drops() + cuffs()
    for s in (1, -1):
        made += shoulder(s)
    made.append(cloth("peplum", peplum(), 24, (0, 0.45, 0.90, 1), 0.012, mix(TEAL, SEA, 0.55), TEAL * 0.5, GOLD, True, 0.014))
    made.append(mantle())
    # the cape is pinned to his shoulder
    made.append(button("trim", (0.050, 0.168, 1.490), (0.8, 0.25, 0.6), 0.030, GOLD, 0.016, 7))
    made.append(button("trim", (0.062, 0.172, 1.499), (0.8, 0.25, 0.6), 0.017, WHITE, 0.012, 6))
    made.append(strand("trim", [(0.055, 0.160, 1.485, 0.022), (0.020, 0.170, 1.515, 0.040), (-0.060, 0.170, 1.500, 0.052), (-0.120, 0.140, 1.470, 0.040)], [SILVER, WHITE, STEEL, SILVER], 5, 0.5, (0, 0.2, 1)))
    return shapes, made, lambda near: [], []


def colour(part, p, n):
    x, y, z = p.T
    if part == "skin":
        c = mix(chrome(n), shade(STEEL * 0.82, mix(SILVER, WHITE, 0.35), n, 0.45, 0.55, -0.45, 1.0), 0.66)
        q = H.back(p)
        lid = (q[0] > 0.1) & (np.abs(q[1]) > 0.036) & (np.abs(q[1]) < 0.24) & (q[2] > 0.012) & (q[2] < 0.080)
        c[lid] = mix(c[lid], DEEP, 0.40)
        inside = (q[0] > 0.1) & (q[2] < -0.18) & (q[2] > -0.36) & (np.abs(q[1]) < 0.125) & (n[:, 0] < 0.45) & (np.abs(n[:, 2]) > 0.55)
        c[inside] = mix(c[inside], DEEP * 0.5, 0.6)
        return c
    if part == "hair":
        return chrome(n, 0.85)
    if part == "coat":
        return shade(TEAL, SEA, n, 0.5, 0.5, -0.5, 0.85)
    if part == "trousers":
        return shade(CLOTH, GREY, n)
    if part == "arms":
        return np.where((y > 0)[:, None], shade(BRASS, mix(GOLD, WARM, 0.35), n, 0.7, 0.3, -0.7, 0.7), mix(chrome(n), SILVER, 0.35))
    c = shade(LEATHER, TAN, n)
    c[z < 0.024] = rgb("#140e0e")
    return c


def skeleton():
    hang = {"cloth_fl": around(60, 0.12, 0.15, 1.02), "cloth_fr": around(300, 0.12, 0.15, 1.02), "cloth_bl": (-0.10, 0.10, 1.44), "cloth_br": (-0.12, -0.10, 1.44), "fan": (-0.07, 0, 1.50)}
    for name, c, _, _ in SHARDS:
        hang[name] = c
    return bones(ARMS, 0.97, (-0.006, 0, 1.530), (0, 0.076, 0.93), (0.016, 0.092, 0.585), hang)


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("eyes", "hair", "hairfront", "teeth"):
        return {"head": one}
    if part[:6] == "mirror" or part[:4] == "arm_":
        return {part: one}
    if part == "fan":
        return {"body": one}
    if part == "skin":
        w = smooth(1.49, 1.57, z)
        return {"head": w, "body": 1 - w}
    if part == "arms":
        return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
    if part[:4] == "cuff":
        return {"fore_" + part[-1]: one}
    if part[:4] == "knee":
        return {"shin_" + part[-1]: one}
    if part == "coat":
        return limb_weights(p, ARMS, TORSO, 0.026, 0.062)
    if part in ("trousers", "boots"):
        return leg_weights(p, 0.88, 0.585, 0.045, hard=part == "boots")
    if part == "peplum":
        return sector_weights(p, ("cloth_fl", "body", "cloth_fr"), (110, 250, 360), 1.000, 0.20)
    if part == "cape":
        hang, l = smooth(1.42, 1.10, z), smooth(-0.10, 0.14, y)
        return {"body": 1 - hang, "cloth_bl": hang * l, "cloth_br": hang * (1 - l)}
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.12) & (q[2] > -0.05) | (q[2] > 0.44) | (z < 1.36)
    if part == "trousers":
        return (z < 0.43) | (z > 1.005)
    if part == "coat":
        return z < 0.955
    return np.zeros(len(p), bool)
