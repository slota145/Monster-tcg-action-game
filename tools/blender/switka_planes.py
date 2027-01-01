"""Lumoth in clean planes: a great moth that ate a lantern; white fur, four wings of warm glass, pink eyes. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, button, dome, hoop, rope, shade, stone, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, tube, unit, vec

HELD = {}
H = Head(0.365, (0.060, 0, 1.655))
FUR, WHITE, DIM = rgb("#efdfbd"), rgb("#fffdf4"), rgb("#c8a880")
JOINT, SHELL = rgb("#8a6450"), rgb("#d0a888")
AMBER, CREAM, PALE, HONEY, VEIN = rgb("#e0a850"), rgb("#fbeec0"), rgb("#fffbe2"), rgb("#f4cf80"), rgb("#b88a48")
ROSE = [rgb(c) for c in ("#6a1f3c", "#b83a66", "#ec6a92", "#ffa6bc", "#ffe0e4")]
UP = vec(0, 0, 1)
TUFT = [FUR, WHITE * 1.06, WHITE * 1.16]
LIMBS = {}
for _name, _s in (("l", 1), ("r", -1)):
    LIMBS["arm_" + _name] = (vec(0.010, _s * 0.165, 1.350), vec(0.030, _s * 0.320, 1.130), vec(0.220, _s * 0.415, 0.985), 1.0)
    LIMBS["arm_low_" + _name] = (vec(0.020, _s * 0.120, 1.200), vec(0.045, _s * 0.245, 1.010), vec(0.200, _s * 0.300, 0.860), 0.84)


def head():
    """A heart-shaped mask that ends in a small beak; proud, not sweet."""
    s = Shape("skin", step=0.0028)
    s.add(H.ball((-0.060, 0, 0.140), (0.370, 0.335, 0.320)))
    s.add(H.ball((0.080, 0, -0.060), (0.255, 0.250, 0.260)), 0.07)
    s.add(H.tube([(0.150, 0, -0.150, 0.170), (0.245, 0, -0.290, 0.085), (0.305, 0, -0.420, 0.018)], 4), 0.05)
    s.add(H.tube([(0.270, 0, 0.240, 0.060), (0.325, 0, 0.040, 0.046), (0.345, 0, -0.140, 0.040), (0.318, 0, -0.330, 0.028)], 4), 0.030)
    for y in (1, -1):
        s.add(H.tube([(0.300, y * 0.050, 0.110, 0.030), (0.265, y * 0.170, 0.215, 0.040), (0.120, y * 0.300, 0.235, 0.040)]), 0.018)  # a stern brow
        s.add(H.tube([(0.285, y * 0.080, -0.170, 0.030), (0.200, y * 0.210, -0.130, 0.045), (0.060, y * 0.300, -0.020, 0.040)]), 0.022)
        s.cut(H.ball((0.240, y * 0.190, 0.045), (0.112, 0.176, 0.238), SLANT(y)), 0.006)
    s.add(tube([(-0.010, 0, 1.42, 0.085), (0.010, 0, 1.52, 0.070), (0.030, 0, 1.60, 0.070)], 3), 0.02)
    return s


def SLANT(y):
    a = 0.30
    u = unit((0, y * math.sin(a), math.cos(a)))
    n = unit((0.80, y * 0.60, 0.0))
    x = np.cross(u, n)
    return np.array([unit(np.cross(x, u)), x, u], F)


def eyes():
    out = []
    for s in (1, -1):
        m = SLANT(s)
        c = vec(*H.h(0.172, s * 0.172, 0.045))
        o = unit((0.82, s * 0.57, 0.02))
        out.append(dome("eyes", c, tuple(o), tuple(m[2]), 0.180 * H.S, 0.252 * H.S, 0.112 * H.S, [(92, ROSE[0] * 0.8), (74, ROSE[1]), (54, ROSE[2]), (32, ROSE[3]), (0, ROSE[3])], True, 11))
        u, a, n = m[2], np.cross(m[2], o), o
        for du, da, r in ((0.066, -0.026 * s, 0.026), (-0.058, 0.032 * s, 0.013)):
            out.append(button("eyes", c + n * 0.105 * H.S + (u * du + a * da) * H.S, n, r * H.S, rgb("#ffffff"), 0.003, 6, True))
    return out


def body():
    s = Shape("body", step=0.0040)
    s.add(loft([(0.90, 0.070, 0.105, -0.004), (0.99, 0.104, 0.142, -0.004), (1.07, 0.088, 0.116, 0.004), (1.15, 0.072, 0.090, 0.010), (1.24, 0.092, 0.120, 0.016), (1.34, 0.112, 0.156, 0.014), (1.42, 0.100, 0.150, 0.004), (1.48, 0.070, 0.090, 0.000)]))
    s.add(ball((-0.050, 0, 1.33), (0.110, 0.125, 0.130)), 0.03)
    return s


def legs():
    s = Shape("legs", step=0.0040)
    for y in (1, -1):
        s.add(tube([(0.000, y * 0.070, 0.975, 0.084), (0.028, y * 0.088, 0.840, 0.086), (0.055, y * 0.096, 0.690, 0.050)], 4))
        s.add(tube([(0.052, y * 0.096, 0.640, 0.044), (0.010, y * 0.100, 0.540, 0.056), (-0.040, y * 0.102, 0.390, 0.030)], 4), 0.0)
        s.add(tube([(-0.044, y * 0.102, 0.345, 0.028), (-0.030, y * 0.102, 0.280, 0.034), (-0.018, y * 0.102, 0.235, 0.026)], 3), 0.0)
    return s


def arms():
    s = Shape("arms", step=0.0032)
    for a, e, w, k in LIMBS.values():
        d, d2 = unit(e - a), unit(w - e)
        s.add(tube([(*a, 0.050 * k), (*(a + (e - a) * 0.45), 0.052 * k), (*(e - d * 0.030), 0.034 * k)], 4))
        s.add(tube([(*(e + d2 * 0.030), 0.032 * k), (*(e + d2 * 0.105 * k), 0.045 * k), (*(w - d2 * 0.018), 0.025 * k)], 4), 0.0)
    return s


def joints_():
    """Dark knobs between the parts of the limbs, and long thin fingers."""
    out = []
    for name, (a, e, w, k) in LIMBS.items():
        s = 1 if name[-1] == "l" else -1
        fore = name.replace("arm", "fore")
        d2 = unit(w - e)
        out.append(stone(name, e, (0.036 * k,) * 3, JOINT, 3, None, False, 0.06))
        out.append(stone(fore, w, (0.026 * k,) * 3, JOINT, 4, None, False, 0.06))
        n = unit(vec(-0.35, -s * 0.5, 1) - d2 * float(vec(-0.35, -s * 0.5, 1) @ d2))
        x = np.cross(d2, n)
        palm = w + d2 * 0.018 * k
        out.append(strand(fore, [(*palm, 0.020 * k), (*(palm + d2 * 0.030 * k), 0.030 * k), (*(palm + d2 * 0.062 * k), 0.026 * k)], [SHELL, mix(SHELL, WHITE, 0.6), SHELL], 6, 0.55, tuple(n)))
        for i, (q, long) in enumerate(((-0.55, 0.085), (-0.10, 0.100), (0.35, 0.092), (1.25, 0.066))):
            o = unit(d2 + x * q)
            p = palm + d2 * (0.052 if i < 3 else 0.022) * k + x * q * 0.030 * k
            down = -n
            line = [(*p, 0.0105 * k), (*(p + o * long * 0.50 * k), 0.0095 * k), (*(p + unit(o + down * 0.45) * long * 0.95 * k), 0.0070 * k), (*(p + unit(o + down * 0.85) * long * 1.40 * k), 0.0008)]
            out.append(strand(fore, line, [mix(SHELL, WHITE, 0.7), SHELL, JOINT, JOINT * 0.8], 5, 0.9, tuple(n)))
        d = unit(e - a)
        for at, r, m, long, count in ((a + d * 0.045 * k, 0.046, name, 0.110, 6), (a + d * 0.120 * k, 0.046, name, 0.095, 6), (e + d2 * 0.070 * k, 0.034, fore, 0.085, 5)):  # fur
            way = d if m == name else d2
            x1 = unit(np.cross(way, vec(0.3, 0.1, 1)))
            x2 = np.cross(way, x1)
            for i in range(count):
                q = (i + 0.3) / count * math.tau
                o = x1 * math.cos(q) + x2 * math.sin(q)
                out.append(tuft(m, at + o * r * k * 0.8, unit(way + o * 0.45), long * k, 0.026 * k, o, 0.90 + 0.05 * (i % 3)))
    for name, s in (("l", 1), ("r", -1)):
        leg, y = "hang_" + name, s * 0.098
        out.append(stone(leg, (0.062, y, 0.665), (0.050, 0.046, 0.052), SHELL, 5, None, False, 0.08))
        out.append(stone(leg, (0.092, y, 0.668), (0.026, 0.028, 0.032), mix(SHELL, WHITE, 0.55), 6, None, False, 0.06))
        out.append(stone(leg, (-0.043, y * 1.04, 0.366), (0.031,) * 3, JOINT, 7, None, False, 0.06))
        for q in (-0.35, 0.35):  # two toes
            p = vec(-0.018, y * 1.04 + q * 0.030, 0.240)
            out.append(strand(leg, [(*p, 0.021), (*(p + vec(0.018, q * 0.030, -0.055)), 0.022), (*(p + vec(0.045, q * 0.050, -0.105)), 0.014), (*(p + vec(0.060, q * 0.056, -0.155)), 0.001)], [mix(SHELL, WHITE, 0.6), SHELL, JOINT, JOINT * 0.7], 5, 0.85, (1, 0, 0.3)))
        for z, r, c, long, count in ((0.930, 0.082, vec(0.006, y * 0.80, 0), 0.105, 8), (0.850, 0.084, vec(0.028, y * 0.92, 0), 0.105, 8), (0.765, 0.066, vec(0.044, y, 0), 0.090, 7), (0.590, 0.050, vec(0.028, y * 1.02, 0), 0.090, 7), (0.500, 0.046, vec(-0.004, y * 1.03, 0), 0.080, 6)):
            for i in range(count):
                q = (i + 0.5 * (z > 0.8)) / count * math.tau
                o = vec(math.cos(q), math.sin(q), 0)
                back = vec(-0.30, 0, 0) if z < 0.6 else vec(0.12, 0, 0)
                out.append(tuft(leg, c + UP * z + o * r * 0.86, unit(-UP + o * 0.12 + back), long, 0.036, o, 0.88 + 0.05 * (i % 4)))
    return out


def tuft(part, root, way, long, fat, out, k=1.0, looks=TUFT):
    """A lock of thick fur: lies on the body, its tip stands away."""
    root, way, o = vec(*root), unit(way), vec(*out)
    return strand(part, [(*root, fat * 0.60), (*(root + way * long * 0.36 + o * fat * 0.30), fat), (*(root + way * long * 0.72 + o * fat * 0.25), fat * 0.58), (*(root + way * long + o * fat * 0.55), 0.001)], looks, 4, 0.48, tuple(o), k)


def ruff():
    """The great collar, and the fur of the chest, the hips and the head."""
    out = []
    rng = np.random.default_rng(8)
    for row, (z, rx, ry, count, long, fat, down) in enumerate(((1.310, 0.108, 0.148, 13, 0.150, 0.056, 2.6), (1.365, 0.128, 0.172, 14, 0.175, 0.062, 1.7), (1.415, 0.128, 0.172, 14, 0.170, 0.062, 1.0), (1.462, 0.112, 0.145, 13, 0.150, 0.060, 0.35), (1.488, 0.098, 0.118, 12, 0.130, 0.060, -0.55))):
        for i in range(count):
            a = (i + 0.5 * (row % 2)) / count * math.tau
            o = vec(math.cos(a), math.sin(a), 0)
            j = rng.uniform(-1, 1, 3)
            front = max(0.0, math.cos(a))
            long_ = long * (1 + 0.14 * j[0]) * (1 + 0.28 * front * (row < 2))
            if row == 4 and math.cos(a) > 0.35:
                long_ *= 0.70
            out.append(tuft("ruff", (0.006 + o[0] * rx * 0.82, o[1] * ry * 0.82, z), unit(o * (1.0 if row > 1 else 0.55) - UP * (down + 0.15 * j[1])), long_, fat * (1 + 0.1 * j[2]), unit(o + UP * (0.15 + 0.30 * row)), 0.86 + 0.045 * ((i * 3 + row) % 4)))
    for row, (z, rx, ry, count, long) in enumerate(((1.000, 0.102, 0.140, 12, 0.095), (0.950, 0.090, 0.128, 12, 0.090))):
        for i in range(count):
            a = (i + 0.5 * row) / count * math.tau
            o = vec(math.cos(a), math.sin(a), 0)
            out.append(tuft("ruff", (o[0] * rx * 0.88, o[1] * ry * 0.88, z), unit(o * 0.16 - UP), long, 0.042, o, 0.88 + 0.05 * ((i * 3) % 4)))
    c, big = vec(-0.060, 0, 0.140), vec(0.370, 0.335, 0.320)
    k = 0
    for lift, count, low, high, long in ((-0.45, 7, 110, 250, 0.27), (-0.14, 9, 88, 272, 0.29), (0.14, 10, 76, 284, 0.29), (0.42, 10, 64, 296, 0.29), (0.68, 9, 52, 308, 0.28), (0.88, 7, 40, 320, 0.26)):  # the back of the head
        for i in range(count):
            a = math.radians(low + (high - low) * i / (count - 1))
            flat = math.sqrt(1 - lift ** 2)
            o = vec(math.cos(a) * flat, math.sin(a) * flat, lift)
            way = unit(vec(-0.9, 0, -0.8) - o * float(vec(-0.9, 0, -0.8) @ o) + o * 0.10)
            p = vec(*H.h(*(c + o * big * 0.97)))
            out.append(tuft("fur", p - way * 0.02, way, long * H.S, 0.118 * H.S, o, 0.86 + 0.045 * ((i * 3 + k) % 4)))
        k += 1
    for s in (1, -1):  # cheeks
        for i, (x, z, long) in enumerate(((0.040, 0.110, 0.30), (0.040, 0.000, 0.26))):
            p = H.h(x, s * 0.300, z)
            out.append(tuft("fur", p, unit((-0.35, s * 0.75, -0.55 - 0.1 * i)), long * H.S, 0.080 * H.S, unit((0.55, s, 0.25)), 0.95 + 0.04 * i))
    for i, y in enumerate((-0.10, 0.0, 0.10)):  # a small crest between the antennae
        out.append(tuft("fur", H.h(0.100, y, 0.400), unit((-0.55, y * 2, 1)), (0.24 + 0.06 * (i == 1)) * H.S, 0.070 * H.S, (1, 0, 0.5), 1.0))
    return out


def antennae():
    """Two feathers that hear the light."""
    out = []
    for s in (1, -1):
        line = []
        for i in range(15):
            t = i / 14
            line.append(vec(*H.h(0.130 - 0.10 * t - 0.20 * t ** 2, s * (0.135 + 0.86 * t ** 0.85 - 0.28 * t ** 3), 0.400 + 0.40 * t + 0.72 * t ** 2)))
        out.append(strand("antennae", [(*p, 0.0125 - 0.010 * i / 14) for i, p in enumerate(line)], [JOINT, VEIN, HONEY], 5, 1.0, (1, 0.1, 0.1)))
        for i in range(1, 14):
            t = i / 14
            d = unit(line[i + 1] - line[i - 1])
            n = unit((1, 0, 0.25) - d * float(vec(1, 0, 0.25) @ d))
            x = np.cross(d, n)
            long = 0.138 * math.sin(math.pi * min(1, 0.22 + 0.80 * t)) ** 0.7
            for side in (1, -1):
                o = unit(x * side + d * 0.55)
                out.append(strand("antennae", [(*(line[i] - o * 0.003), 0.0075), (*(line[i] + o * long * 0.5), 0.0100), (*(line[i] + unit(o + d * 0.35) * long), 0.001)], [VEIN, mix(HONEY, WHITE, 0.25), WHITE], 3, 0.5, tuple(n), 1 + 0.06 * (i % 2)))
    return out


def lantern():
    """What is left of the lantern: panes of warm glass between dark ribs."""
    out = []
    bands = [(-0.050, 1.020, 0.070), (-0.130, 0.970, 0.118), (-0.225, 0.880, 0.158), (-0.305, 0.770, 0.172), (-0.360, 0.650, 0.160), (-0.392, 0.535, 0.120), (-0.405, 0.455, 0.066), (-0.408, 0.415, 0.006)]
    v, f, t = rope([(x, 0, z, r) for x, z, r in bands], 10, 1, 1.0, (0, 1, 0), 0.5)
    looks = np.array([rgb(c) for c in ("#a8642a", "#d88a3a", "#f0a848", "#ffc862", "#ffe08a", "#fff0b0", "#fffbe0", "#fffbe0")], F)
    at = t * (len(looks) - 1)
    c = np.stack([np.interp(at, np.arange(len(looks)), looks[:, i]) for i in range(3)], 1)
    c = c * np.array([1.0 + 0.045 * (-1) ** (i % 10 + i // 10) for i in range(len(f))])[:, None]
    out.append(Piece("lantern", v, f, c, True))
    for i in range(1, 7):
        a, b, m = vec(bands[i - 1][0], 0, bands[i - 1][1]), vec(bands[i + 1][0], 0, bands[i + 1][1]), bands[i]
        out.append(hoop("lantern", (m[0], 0, m[1]), unit(b - a), m[2] * 1.015, 0.0105 if i < 6 else 0.008, 10, 4, mix(JOINT, VEIN, 0.35 + 0.08 * i), squash=1.1))
    p = vec(-0.408, 0, 0.430)
    out.append(strand("lantern", [(*p, 0.030), (*(p + vec(-0.003, 0, -0.035)), 0.020), (*(p + vec(-0.004, 0, -0.080)), 0.001)], [JOINT, VEIN, HONEY], 6, 1.0, (1, 0, 0)))
    for i in range(6):  # fur where the lantern begins
        a = i / 6 * math.tau
        d, o = unit((-0.75, 0, -0.60)), unit((-0.45 * math.cos(a), math.sin(a), 0.75 * math.cos(a)))
        out.append(tuft("lantern", vec(-0.055, 0, 1.010) + o * 0.062, unit(d + o * 0.35), 0.110, 0.042, o, 0.95))
    return out


UPPER = [(0.20, 1.60), (0.44, 1.86), (0.74, 2.10), (1.02, 2.26), (1.26, 2.33), (1.43, 2.28), (1.47, 2.12), (1.42, 1.94), (1.34, 1.78), (1.27, 1.62), (1.16, 1.48), (1.00, 1.37), (0.78, 1.30), (0.48, 1.27)]
LOWER = [(0.34, 1.26), (0.62, 1.27), (0.86, 1.23), (1.04, 1.13), (1.13, 0.99), (1.10, 0.84), (1.00, 0.72), (0.90, 0.60), (0.76, 0.51), (0.61, 0.50), (0.48, 0.57), (0.35, 0.70), (0.20, 0.90)]


def wings():
    """Panes of warm glass between veins; the edge is scalloped, and each upper wing has an eye."""
    out = []
    for name, s in (("l", 1), ("r", -1)):
        for part, root, edge, back in ((f"wing_t_{name}", (0.085, 1.400), UPPER, 0.30), (f"wing_b_{name}", (0.070, 1.230), LOWER, 0.24)):
            top = "_t_" in part
            fine = []  # the edge with a small dent between every two veins
            for i, p in enumerate(edge):
                fine.append((p, 1.0))
                if i < len(edge) - 1:
                    q = edge[i + 1]
                    fine.append((((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 1.0 if i < 4 and top else 0.975))
            def at(p, lift=0.0):
                far = math.hypot(p[0] - root[0], p[1] - root[1])
                return vec(-0.105 - back * far + 0.10 * far * far * 0.35 + lift + (0.03 if top else -0.035), s * p[0], p[1])
            rings = (0.0, 0.30, 0.52, 0.70, 0.84, 0.94, 1.0)
            v, m = [at(root)], len(fine)
            for k in rings[1:]:
                for i, (p, dent) in enumerate(fine):
                    q = [root[j] + (p[j] - root[j]) * k * (dent if k > 0.9 else 1) for j in (0, 1)]
                    v.append(at(q, (0.016 if i % 2 else -0.004) * k))
            f, c = [], []
            tones = (AMBER, HONEY, CREAM, PALE, None, mix(CREAM, WHITE, 0.3))
            for r in range(len(rings) - 1):
                for i in range(m - 1):
                    if r == 0:
                        f.append((0, 1 + i, 2 + i))
                    else:
                        a, b = 1 + (r - 1) * m + i, 1 + r * m + i
                        f.append((a, b, b + 1, a + 1))
                    tone = tones[r]
                    if tone is None:
                        tone = mix(AMBER, HONEY, 0.35) if (i // 2) % 3 != 1 else CREAM
                    elif r == 3 and (i // 2) % 4 == 2:
                        tone = HONEY
                    c.append(tone * (1.0 if i % 2 else 0.93) * (1 - 0.02 * (r % 2)))
            out.append(Piece(part, v, f, np.array(c), True))
            for i, p in enumerate(edge):
                k = 0.97
                n = 6
                big = 0.019 if i == 0 or (top and i < 3) else 0.0085
                line = []
                for q in range(n):
                    t = q / (n - 1) * k
                    line.append((*at([root[j] + (p[j] - root[j]) * t for j in (0, 1)], -0.004 * t), big * (1 - 0.65 * t)))
                if i == 0 or i % 2:
                    out.append(strand(part, line, [VEIN * 0.9, VEIN, HONEY * 0.9], 4, 1.0, (1, 0, 0)))
            line = [(*at(p, 0.0), 0.0075) for p, _ in (fine[:9] if top else fine[:5])]
            out.append(strand(part, line, [VEIN, HONEY * 0.9], 4, 1.0, (1, 0, 0)))  # the front edge is stronger
            if top:
                c_, e = at((0.90, 1.79)), 0.012
                n = unit(np.cross(at((0.95, 1.79)) - c_, at((0.90, 1.84)) - c_))
                n = n if n[0] > 0 else -n
                for side in (1, -1):  # seen from both sides
                    for r, lift, tone in ((0.145, 0.014, AMBER), (0.122, 0.018, rgb("#ffe9a0")), (0.104, 0.022, ROSE[1]), (0.080, 0.026, ROSE[2]), (0.042, 0.030, ROSE[3])):
                        out.append(button(part, c_ + n * side * lift, n * side, r, tone, 0.002, 11, True))
    return out


def parts():
    shapes = [(head(), 900, True), (body(), 420, True), (legs(), 420, True), (arms(), 620, False)]
    return shapes, eyes() + joints_() + ruff() + antennae() + lantern() + wings(), lambda near: [], []


def colour(part, p, n):
    c = shade(mix(FUR, DIM, 0.15), WHITE, n, 0.5, 0.5, -0.5, 0.75)
    if part == "skin":
        q = H.back(p)
        for s in (1, -1):
            m = SLANT(s)
            d = (p - vec(*H.h(0.225, s * 0.182, 0.045))) @ m.T / H.S
            hole = (q[0] > 0.02) & ((d[:, 1] / 0.192) ** 2 + (d[:, 2] / 0.264) ** 2 < 1) & (d[:, 0] < 0.05)
            c[hole] = mix(ROSE[0], JOINT, 0.3)
    return c


def skeleton():
    joints = {"body": (0, 0, 1.05), "head": (0.010, 0, 1.500), "tail_0": (-0.050, 0, 1.010)}
    parents = {"head": "body", "tail_0": "body"}
    for name, (a, e, w, k) in LIMBS.items():
        fore = name.replace("arm", "fore")
        joints[name], joints[fore] = tuple(map(float, a)), tuple(map(float, e))
        parents[name], parents[fore] = "body", name
    for name, s in (("l", 1), ("r", -1)):
        joints["hang_" + name], parents["hang_" + name] = (0, s * 0.080, 0.960), "body"
        joints["wing_t_" + name], joints["wing_b_" + name] = (-0.075, s * 0.085, 1.400), (-0.105, s * 0.070, 1.230)
        parents["wing_t_" + name] = parents["wing_b_" + name] = "body"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("eyes", "fur", "antennae"):
        return {"head": one}
    if part == "skin":
        w = smooth(1.46, 1.56, z)
        return {"head": w, "body": 1 - w}
    if part == "lantern":
        return {"tail_0": one}
    if part == "legs":
        return {"hang_l": 1.0 * (y > 0), "hang_r": 1.0 * (y <= 0)}
    if part == "arms":  # every point belongs to the nearest limb
        d, names = [], []
        for name, (a, e, w, k) in LIMBS.items():
            d += [tube([(*a, 0.045 * k), (*e, 0.040 * k)], 1)[0](p), tube([(*e, 0.040 * k), (*w, 0.030 * k)], 1)[0](p)]
            names += [name, name.replace("arm", "fore")]
        best = np.argmin(np.array(d), 0)
        return {name: 1.0 * (best == i) for i, name in enumerate(names)}
    if part[:4] in ("arm_", "fore", "hang", "wing"):
        return {part: one}
    return {"body": one}


def unseen(part, p):
    if part == "skin":
        return p[:, 2] < 1.43
    return np.zeros(len(p), bool)
