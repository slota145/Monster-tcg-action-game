"""Ignik in clean planes: a head of coal under a blaze of fire, a long red coat and an ember over the hand. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, around, band, bones, boot, buckle, button, cloth, crack, dome, flame, hand, kite, leg_weights, light, limb_weights, rope, seat, sector_weights, shade, slab, stone, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, tube, unit, vec

HELD = {"ember": ("arms",)}
SIZE = 1.13
H = Head(0.345, (0.034, 0, 1.428))
H.set_eyes((0.218, 0.128, 0.000), 0.106, 0.072, 0.050, 0.062, (0.108, 0.116))
COAL, PALE = rgb("#211e26"), rgb("#77717f")
COAT, BRIGHT, DARK, RIM = rgb("#a42a24"), rgb("#e8573a"), rgb("#4a1420"), rgb("#ff8a50")
VEST, VESTLIGHT = rgb("#4c1f24"), rgb("#93494a")
LEATHER, TAN, BRASS = rgb("#2a2124"), rgb("#64525a"), rgb("#e0a044")
HOT = [rgb(c) for c in ("#fff7c4", "#ffe98a", "#ffcf4a", "#ff9a2a", "#ff6a1c")]
RED = [rgb(c) for c in ("#ffe27a", "#ffc043", "#ff8f26", "#fb5d1a", "#d8340f")]
EMBER = rgb("#ff9430")
TORSO = [(0.66, 0.104, 0.140, -0.004), (0.76, 0.092, 0.126, 0.000), (0.87, 0.096, 0.136, 0.004), (1.00, 0.112, 0.166, 0.008), (1.10, 0.108, 0.182, 0.000), (1.18, 0.080, 0.152, -0.010), (1.23, 0.054, 0.088, -0.014)]
UP = vec(0, 0, 1)
ARMS = {"l": (vec(0.0, 0.206, 1.145), vec(-0.030, 0.345, 0.945), vec(0.085, 0.395, 0.770)),
        "r": (vec(0.0, -0.206, 1.145), vec(0.020, -0.350, 0.945), vec(0.215, -0.405, 1.020))}
WAY = {"l": unit((0.28, 0.02, -1)), "r": unit((0.93, -0.10, 0.28))}
COALBALL = ARMS["r"][2] + WAY["r"] * 0.085 + vec(0.020, 0.0, 0.215)
OPEN = ((0.60, 0.80, 1.00, 1.12, 1.20), (0.100, 0.085, 0.078, 0.084, 0.090))


def head():
    """A piece of coal cut like a mask: a sharp brow, high cheeks, no mouth."""
    s = Shape("skin", step=0.0026)
    s.add(H.ball((-0.070, 0, 0.150), (0.395, 0.325, 0.335)))
    s.add(H.ball((0.080, 0, -0.100), (0.280, 0.228, 0.325)), 0.07)
    for y in (1, -1):
        s.add(H.tube([(-0.06, y * 0.235, -0.10, 0.050), (0.03, y * 0.180, -0.275, 0.048), (0.18, y * 0.070, -0.395, 0.046), (0.25, 0, -0.425, 0.046)]), 0.045)
        s.add(H.tube([(0.338, y * 0.022, 0.060, 0.032), (0.318, y * 0.120, 0.138, 0.036), (0.205, y * 0.250, 0.205, 0.030)]), 0.012)
        s.add(H.tube([(0.310, y * 0.070, -0.160, 0.030), (0.245, y * 0.200, -0.095, 0.046), (0.100, y * 0.290, -0.020, 0.035)]), 0.020)
        s.cut(H.ball((0.345, y * 0.132, 0.004), (0.085, 0.118, 0.080)), 0.006)
        s.cut(H.ball((0.255, y * 0.245, -0.250), (0.110, 0.060, 0.100)), 0.030)
    s.add(H.tube([(0.330, 0, 0.070, 0.030), (0.365, 0, -0.060, 0.034), (0.350, 0, -0.190, 0.036), (0.290, 0, -0.400, 0.040)]), 0.030)
    H.add_lids(s, 0.005, 0.012)
    s.add(tube([(-0.020, 0, 1.14, 0.075), (-0.012, 0, 1.22, 0.056), (0.0, 0, 1.306, 0.056)], 4), 0.012)
    return s


def fire():
    """It grows from the whole top and back of the head: no bare coal from behind."""
    out = []
    c, big = vec(-0.085, 0, 0.205), vec(0.372, 0.318, 0.312)
    rng = np.random.default_rng(5)
    out.append(dome("glowcap", H.h(-0.110, 0, 0.190), (-0.50, 0, 1), (0, 1, 0), 0.300 * H.S, 0.365 * H.S, 0.345 * H.S, [(86, RED[2]), (70, RED[1]), (52, HOT[2]), (26, HOT[1]), (0, HOT[0])], True, 12))
    k = 0
    for lift, count, low, high, tall, fat, looks in ((-0.74, 5, 128, 232, 0.44, 0.100, [RED[2], RED[2], RED[3], RED[4]]), (-0.45, 5, 118, 242, 0.50, 0.100, RED), (-0.12, 10, 74, 286, 0.66, 0.125, RED), (0.30, 9, 52, 308, 0.86, 0.130, RED), (0.52, 9, 20, 340, 0.96, 0.125, HOT), (0.76, 7, 0, 309, 1.16, 0.145, HOT), (0.95, 4, 30, 300, 1.46, 0.165, HOT)):
        for i in range(count):
            a = math.radians(low + (high - low) * i / (count - 1))
            j = rng.uniform(-1, 1, 5)
            flat = math.sqrt(1 - lift ** 2)
            o = vec(math.cos(a) * flat, math.sin(a) * flat, lift)
            way = vec(o[0] * 0.42 - 0.26 + 0.05 * j[0], o[1] * 0.58 + 0.06 * j[1], 0.62 + 0.55 * max(0, lift))
            long = tall * (1 + 0.20 * j[2]) * (0.52 if o[0] > 0.45 else 0.78 if o[0] > 0.1 else 1.0)
            out.append(flame(f"hair{k % 5}", H.h(*(c + o * big * 0.90)), way, long * H.S, fat * H.S * (1 + 0.10 * j[3]), looks, 0.075 * (1 if k % 2 else -1) * (1 + 0.5 * j[4]), tuple(o + vec(0.05, 0, 0)), 1.0))
            k += 1
    skull = head()
    for row, (z, n, tall) in enumerate(((-0.08, 9, 0.40), (-0.19, 8, 0.38), (-0.30, 7, 0.36), (-0.41, 6, 0.34))):  # the nape: low fire close to the bone
        for i in range(n):
            a = math.radians(112 + 136 * (i + 0.25 * (row % 2)) / (n - 0.75))
            p, o = seat(skull, H.h(-0.10 + math.cos(a) * 0.45, math.sin(a) * 0.45, z))
            way = unit(UP - o * float(UP @ o)) + o * 0.30
            out.append(flame(f"hair{k % 5}", p + o * 0.004, way, tall * (1 + 0.15 * rng.uniform(-1, 1)) * H.S, 0.120 * H.S, [RED[2], RED[2], RED[3], RED[4]], 0.06 * (-1) ** k, tuple(o)))
            k += 1
    for i, (y, z, x, tall) in enumerate(((0.05, 0.62, -0.14, 1.34), (-0.13, 0.58, -0.10, 1.05), (0.17, 0.55, -0.20, 1.02))):  # the three great tongues
        out.append(flame(f"hair{i}", H.h(x, y, z - 0.20), (-0.16 - 0.06 * i, y * 1.3, 1), tall * 1.28 * H.S, 0.215 * H.S, [HOT[0], HOT[1], HOT[2], RED[2], RED[3], RED[4]], 0.085 * (-1) ** i, (1, 0.2, 0)))
    for i, p in enumerate(((0.16, 0.34, 0.92), (-0.10, -0.44, 1.10), (0.10, -0.26, 1.24), (-0.34, 0.36, 1.34), (-0.05, 0.16, 1.98), (-0.52, -0.16, 1.18))):  # sparks that got away
        t = 0.062 + 0.018 * (i % 3)
        o = vec(*H.h(*p))
        out.append(strand(f"hair{i % 5}", [(*o, 0.001), (*(o + vec(-0.3, 0.1, 1) * t * 0.45), 0.0115), (*(o + vec(-0.35, 0.3, 1) * t), 0.001)], [HOT[1], HOT[2], RED[3]], 4, 0.5, (1, 0.2, 0), 1, True))
    for i in range(9):  # the broken edge of the coal in front of the fire
        a = math.radians(-76 + 152 * i / 8)
        lift = 0.52 - 0.16 * (1 - math.cos(a)) + 0.05 * (i % 2)
        o = unit((math.cos(a) * 1.0, math.sin(a) * 1.0, lift * 1.15))
        p = vec(*H.h(*(vec(-0.070, 0, 0.150) + o * vec(0.395, 0.325, 0.335) * 0.97)))
        out.append(slab("crown", p - UP * 0.022 - o * 0.002, p + UP * (0.046 + 0.020 * ((i * 2) % 3)) - vec(0.014, 0, 0), tuple(o), 0.0265, [COAL * 1.3, mix(COAL, PALE, 0.55), PALE], 20 + i, 0.55, i % 2 == 0))
    return out


def vest():
    s = Shape("vest", step=0.0036)
    s.add(loft(TORSO, 0.004))
    s.add(ball((0.045, 0.062, 1.055), (0.072, 0.080, 0.070)), 0.03)
    s.add(ball((0.045, -0.062, 1.055), (0.072, 0.080, 0.070)), 0.03)
    return s


def points():
    """The two points of the vest over the trousers."""
    jag = (0.0, 0.35, 1.0, 0.30, 1.0, 0.35, 0.0)
    def f(u, v):
        a = np.radians(-44 + 88 * u)
        return np.stack([np.cos(a) * (0.108 + 0.034 * v), np.sin(a) * (0.138 + 0.028 * v), 0.805 - (0.050 + 0.110 * np.interp(u * 6, np.arange(7), jag)) * v], 1)
    return f


def trousers():
    s = Shape("trousers", step=0.0042)
    s.add(loft([(0.63, 0.083, 0.124, -0.004), (0.71, 0.106, 0.142, -0.004), (0.78, 0.098, 0.132, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.004, y * 0.076, 0.69, 0.090), (0.010, y * 0.092, 0.56, 0.080), (0.016, y * 0.104, 0.42, 0.060), (0.000, y * 0.108, 0.33, 0.060), (-0.002, y * 0.108, 0.25, 0.050)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.0038)
    for y in (1, -1):
        boot(s, y * 0.108, 0.90, 0.265, 0.066)
    return s


def coat():
    s = Shape("coat", step=0.0040)
    s.add(loft(TORSO, 0.030))
    for y in (1, -1):
        s.add(ball((-0.060, y * 0.098, 1.10), (0.078, 0.098, 0.108)), 0.04)
        s.add(ball((0.040, y * 0.105, 1.07), (0.085, 0.085, 0.090)), 0.03)
        a, e, w = ARMS["l" if y > 0 else "r"]
        d2 = unit(w - e)
        s.add(tube([(-0.008, y * 0.07, 1.212, 0.040), (-0.004, y * 0.140, 1.190, 0.058), (*a, 0.071)], 4), 0.018)
        end = float(np.linalg.norm(w - e)) - 0.030
        s.add(tube([(*a, 0.073), (*(a + (e - a) * 0.5), 0.067), (*e, 0.060), (*(e + d2 * (end - 0.045)), 0.064)], 5), 0.025)
        s.cut(tube([(*(e + d2 * (end - 0.030)), 0.030), (*(w + d2 * 0.06), 0.070)], 1), 0.0)
    s.cut((lambda p: np.maximum(np.abs(p[:, 1]) - np.interp(p[:, 2], *OPEN), -p[:, 0]), vec(0, -0.12, 0.60), vec(0.4, 0.12, 1.40)), 0.0)
    s.cut(tube([(-0.014, 0, 1.15, 0.086), (-0.010, 0, 1.30, 0.086)], 1), 0.0)
    return s


def hands():
    s = Shape("arms", step=0.0024)
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        s.add(tube([(*(e + (w - e) * 0.45), 0.038), (*w, 0.028)], 1), 0.02)
    hand(s, ARMS["r"][2], WAY["r"], (-0.28, 0.08, 1), ((0.20, 0.30, 0.25), (0.14, 0.26, 0.25), (0.20, 0.32, 0.3), (0.34, 0.42, 0.35)), (0.42, 0.14, 0.18, 0.50), 1, 1.16)
    hand(s, ARMS["l"][2], WAY["l"], (-0.10, -1, 0.05), ((0.35, 0.50, 0.4), (0.42, 0.58, 0.4), (0.50, 0.62, 0.45), (0.58, 0.68, 0.5)), (0.30, 0.10, 0.12, 0.38), 1, 1.12)
    return s


def tails():
    """Long, wide and a little burnt; two sharp points in front."""
    jag = np.random.default_rng(4).uniform(0, 1, 40)
    def f(u, v):
        a = np.radians(33 + 294 * u - (5 - 10 * u) * v)
        k = 0.70 * v + 0.30 * smooth(0, 1, v)
        wave = (0.6 * np.sin(a * 5 + 0.6) + 0.4 * np.sin(a * 9 + 2)) * smooth(0.05, 1, v)
        side = np.abs(u - 0.5) * 2
        x = -0.004 - 0.090 * k + np.cos(a) * (0.128 + 0.213 * k + 0.026 * wave)
        y = np.sin(a) * (0.160 + 0.213 * k + 0.026 * wave)
        z = 0.775 - 0.565 * v - 0.045 * np.interp(u * 26, np.arange(40), jag) * smooth(0.8, 1, v) - 0.060 * smooth(0.80, 1.0, side) * v + 0.020 * smooth(0.5, 0.0, side) * v
        return np.stack([x, y, z], 1)
    return f


def collar():
    """Two long points in front, low behind the head, so that the fire has room."""
    def f(u, v):
        a = np.radians(34 + 292 * u)
        side = np.abs(u - 0.5) * 2
        flare = 0.092 * np.sin(np.clip(v, 0, 1) * 1.45)
        x = -0.020 + np.cos(a) * (0.090 + flare * (1.0 + 0.05 * side))
        y = np.sin(a) * (0.106 + flare * (1.05 + 0.60 * smooth(0.55, 0.95, side)))
        z = 1.192 + (0.120 + 0.095 * smooth(0.45, 0.92, side)) * v - 0.022 * np.cos(a)
        return np.stack([x, y, z], 1)
    return f


def lapel(s_, body):
    wide = ((0.800, 0.930, 1.075, 1.130, 1.195), (0.006, 0.040, 0.098, 0.070, 0.050))
    def f(u, v):
        z = 1.200 - 0.390 * v
        y = np.interp(z, *OPEN) - 0.002 + np.interp(z, *wide) * u
        return np.stack([body.front(y * s_, z, start=0.35) + 0.008 + 0.010 * np.sin(u * 2.6), y * s_, z + 0.020 * u * (1 - v)], 1)
    return f


def ember():
    """A burning piece of coal: fire in the cracks between its plates."""
    out = [stone("ember", COALBALL, (0.066, 0.066, 0.066), HOT[2], 2, None, True, 0.04)]
    g = (1 + math.sqrt(5)) / 2
    ways = [unit(p) for p in ((0, 1, g), (0, -1, g), (0, 1, -g), (0, -1, -g), (1, g, 0), (-1, g, 0), (1, -g, 0), (-1, -g, 0), (g, 0, 1), (g, 0, -1), (-g, 0, 1), (-g, 0, -1))]
    rng = np.random.default_rng(9)
    for i, d in enumerate(ways):
        u, a, n = None, None, d
        a = unit(np.cross(n, vec(0.21, 0.33, 0.92)))
        u = np.cross(n, a)
        r = 0.0365 * rng.uniform(0.92, 1.06)
        low = [COALBALL + n * 0.050 + (a * math.cos(q) + u * math.sin(q)) * r * 0.9 for q in (np.arange(5) / 5 * math.tau + i)]
        mid = [COALBALL + n * 0.066 + (a * math.cos(q) + u * math.sin(q)) * r for q in (np.arange(5) / 5 * math.tau + i)]
        top = [COALBALL + n * 0.078 + (a * math.cos(q) + u * math.sin(q)) * r * 0.55 for q in (np.arange(5) / 5 * math.tau + i)]
        f = [(k + 5 * m, (k + 1) % 5 + 5 * m, (k + 1) % 5 + 5 * m + 5, k + 5 * m + 5) for m in (0, 1) for k in range(5)] + [(10, 11, 12, 13, 14), (4, 3, 2, 1, 0)]
        out.append(Piece("ember", low + mid + top, f, np.array([mix(COAL, rgb("#b04a24"), 0.55)] * 5 + [mix(COAL, PALE, 0.25 + 0.1 * (k % 3)) for k in range(5)] + [mix(COAL, PALE, 0.62), COAL])))
    for i, (x, y, tall, fat, looks) in enumerate(((-0.030, 0.0, 0.300, 0.060, HOT), (-0.045, 0.050, 0.215, 0.046, RED), (-0.040, -0.052, 0.235, 0.048, RED), (-0.082, 0.010, 0.235, 0.048, RED), (0.030, 0.030, 0.170, 0.036, HOT), (0.035, -0.034, 0.145, 0.034, RED))):
        out.append(flame("ember", COALBALL + vec(x, y, 0.030), (-0.25 + x, y * 2, 1), tall, fat, looks, 0.08 * (-1) ** i, (1, y * 6, 0)))
    for p in ((0.06, 0.09, 0.20), (-0.05, -0.10, 0.27), (-0.10, 0.06, 0.34)):
        o = COALBALL + vec(*p)
        out.append(strand("ember", [(*o, 0.001), (*(o + vec(-0.01, 0, 0.018)), 0.008), (*(o + vec(-0.016, 0.006, 0.042)), 0.001)], [HOT[1], HOT[2], RED[3]], 4, 0.5, (1, 0.2, 0), 1, True))
    return out


def place(f, u, v, e=0.01):
    p, a, b = (f(np.array([x], F), np.array([y], F))[0] for x, y in ((u, v), (u + e, v), (u, v + e)))
    n = unit(np.cross(a - p, b - p))
    return p, (n if n @ vec(p[0], p[1], 0) > 0 else -n)


def parts():
    skin, body, tail, legs, chest = head(), coat(), tails(), trousers(), vest()
    shapes = [(skin, 900, True), (chest, 420, True), (body, 1400, False), (legs, 460, True), (boots(), 700, True), (hands(), 1700, False)]
    made = H.eyes([(88, 50, "#ff8a1e", True), (50, 26, "#ffbf3c", True), (26, 0, "#fff6c0", True)], spark=False)
    made += fire() + ember()
    red = COAT * 1.12
    made.append(cloth("tails", tail, 30, (0, 0.14, 0.34, 0.56, 0.78, 0.94, 1), 0.014, red, DARK, mix(BRIGHT, RIM, 0.4), True, 0.014))
    made.append(cloth("points", points(), 7, (0, 0.5, 0.88, 1), 0.009, VESTLIGHT * 1.05, VEST * 0.6, VESTLIGHT * 1.35, True))
    def neck(u, v):  # bare coal where the vest is open
        z = 1.205 - 0.150 * v
        y = (u - 0.5) * 2 * (z - 1.055) * 0.62
        return np.stack([chest.front(y, z, start=0.3) + 0.004, y, z], 1)
    made.append(cloth("collar", neck, 5, (0, 0.3, 0.6, 0.85, 0.97), 0.004, mix(COAL, PALE, 0.35), COAL, mix(COAL, PALE, 0.35), True))
    made.append(cloth("collar", collar(), 18, (0, 0.35, 0.70, 0.92, 1), 0.016, red * 1.08, DARK * 1.2, RIM, False, 0.02))
    for s in (1, -1):
        made.append(cloth("collar", lapel(s, body), 3, (0, 0.16, 0.34, 0.66, 1), 0.012, mix(COAT, BRIGHT, 0.45), DARK, RIM * 0.95, s > 0))
        name = "l" if s > 0 else "r"
        a, e, w = ARMS[name]
        d2 = unit(w - e)
        end = e + d2 * (float(np.linalg.norm(w - e)) - 0.030)
        v, f, t = rope([(*(end - d2 * 0.084), 0.073), (*(end - d2 * 0.076), 0.081), (*(end + d2 * 0.000), 0.094), (*(end + d2 * 0.005), 0.085), (*(end - d2 * 0.034), 0.030)], 8)
        made.append(Piece("cuff_" + name, v, f, np.where((t > 0.6)[:, None], DARK * 0.8, mix(COAT, BRIGHT, 0.40)) * np.ones((len(f), 1))))
        out_ = unit(vec(-0.4, s, 0.2) - d2 * float(vec(-0.4, s, 0.2) @ d2))
        for q in (0.060, 0.030):
            made.append(button("cuff_" + name, end - d2 * q + out_ * 0.083, out_, 0.010, BRASS, 0.010))
        edge = []  # the neck of the vest
        for i in range(6):
            z = 1.060 + 0.140 * i / 5
            q = s * (z - 1.055) * 0.62
            edge.append((float(chest.front(q, z, start=0.3)[0]) + 0.003, q, z, 0.0095))
        made.append(strand("collar", edge, [VESTLIGHT * 1.35, VESTLIGHT * 1.2], 4, 0.6, (1, 0, 0.2)))
        made.append(slab("collar", (-0.004, s * 0.120, 1.246), (-0.002, s * 0.222, 1.206), (0, s * 0.35, 1), 0.030, [COAT * 1.3, BRIGHT, BRIGHT], 40 + s, 0.25))
        made.append(button("collar", (-0.003, s * 0.142, 1.252), (0, s * 0.35, 1), 0.010, BRASS, 0.008))
        y = s * 0.104
        knee = "knee_" + name  # pieces of coal over the knees
        made.append(kite(knee, (0.070, y, 0.420), (1, s * 0.12, 0.05), (0, 0, 1), 0.050, 0.062, 0.070, 0.026, mix(COAL, PALE, 0.55), mix(COAL, PALE, 0.30)))
        made.append(slab(knee, (0.062, y * 1.02, 0.350), (0.046, y * 1.04, 0.265), (1, s * 0.1, 0), 0.040, [COAL * 1.5, mix(COAL, PALE, 0.5), COAL * 1.5], 50 + s, 0.35))
        y = s * 0.108
        v, f, t = rope([(-0.005, y, 0.235, 0.064), (-0.005, y, 0.244, 0.073), (-0.005, y, 0.292, 0.084), (-0.005, y, 0.297, 0.073), (-0.005, y, 0.27, 0.050)], 8)
        made.append(Piece(knee, v, f, np.where((t > 0.7)[:, None], LEATHER * 0.6, TAN * 0.95) * np.ones((len(f), 1))))
        u = 0.30 if s > 0 else 0.70
        p, n = place(tail, u, 0.20)  # slanted pockets
        d = unit(vec(-n[1], n[0], 0) * (1 if s > 0 else -1) * 0.5 - UP)
        made.append(slab("pocket" + str(u), p + n * 0.006 - d * 0.065, p + n * 0.012 + d * 0.065, tuple(n), 0.020, [BRIGHT, mix(COAT, BRIGHT, 0.5), BRIGHT], 60 + s, 0.30))
    for z in (0.985, 0.925, 0.865, 0.805):
        x = float(chest.front(0.0, z, start=0.3)[0])
        made.append(button("collar", (x - 0.001, 0.0, z), (1, 0, 0.05), 0.0095, BRASS, 0.008))
    marks = crack(skin, 0.4, [HY(0.235, -0.065), HY(0.200, -0.150), HY(0.155, -0.215)], 2, 0.002, 0.010) + crack(skin, 0.4, [HY(-0.110, 0.290), HY(-0.075, 0.220), HY(-0.095, 0.165)], 5, 0.003, 0.012)
    def last(near):
        return light("skin", marks, near, 0.0036, EMBER)
    return shapes, made, last, []


def HY(y, z):
    return H.h(0, y, z)[1:]


def colour(part, p, n):
    x, y, z = p.T
    if part == "skin":
        c = shade(COAL, PALE, n, 0.55, 0.45, -0.35, 0.95)
        q = H.back(p)
        socket = (q[0] > 0.1) & (np.abs(q[1]) > 0.04) & (np.abs(q[1]) < 0.24) & (q[2] > -0.05) & (q[2] < 0.085)
        c[socket] = mix(c[socket], rgb("#5a2414"), 0.55)  # lit by the eyes
        return c
    if part == "arms":
        c = shade(COAL * 1.15, PALE, n, 0.5, 0.5, -0.4, 0.9)
        near = np.clip(1 - np.linalg.norm(p - COALBALL, axis=1) / 0.30, 0, 1) * np.clip(n[:, 2], 0, 1)
        return mix(c, rgb("#ff8a3c"), (near * 1.1).clip(0, 0.7)[:, None])
    if part == "vest":
        c = shade(VEST, VESTLIGHT, n, 0.4, 0.6)
        return c
    if part == "trousers":
        return shade(rgb("#1e1b25"), rgb("#4b4656"), n)
    if part == "coat":
        return shade(COAT * 0.92, BRIGHT, n, 0.75, 0.25, -0.35, 1.15)
    c = shade(LEATHER * 1.05, TAN, n)
    c[z < 0.024] = rgb("#140e0e")
    return c


def skeleton():
    hang = {"cloth_fl": around(75, 0.13, 0.16, 0.775), "cloth_bl": around(135, 0.14, 0.16, 0.775), "cloth_br": around(225, 0.14, 0.16, 0.775), "cloth_fr": around(285, 0.13, 0.16, 0.775)}
    joints, parents = bones(ARMS, 0.74, (-0.006, 0, 1.225), (0, 0.078, 0.70), (0.014, 0.104, 0.415), hang)
    for i in range(5):
        joints[f"hair_{i}"], parents[f"hair_{i}"] = H.h(-0.14, 0, 0.30), "head"
    joints["float_ember"], parents["float_ember"] = tuple(map(float, COALBALL)), "fore_r"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("eyes", "crown", "glowcap"):
        return {"head": one}
    if part[:4] == "hair":
        return {"hair_" + part[4]: one}
    if part == "skin":
        w = smooth(1.19, 1.28, z)
        return {"head": w, "body": 1 - w}
    if part == "ember":
        return {"float_ember": one}
    if part == "arms":
        return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
    if part[:4] == "cuff":
        return {"fore_" + part[-1]: one}
    if part[:4] == "knee":
        return {"shin_" + part[-1]: one}
    if part[:6] == "pocket":
        return {"cloth_bl" if float(part[6:]) < 0.5 else "cloth_br": one}
    if part == "coat":
        return limb_weights(p, ARMS, TORSO, 0.030, 0.066)
    if part in ("trousers", "boots"):
        return leg_weights(p, 0.66, 0.415, 0.045, hard=part == "boots")
    if part == "tails":
        return sector_weights(p, ("cloth_fl", "cloth_bl", "cloth_br", "cloth_fr"), (105, 180, 255, 360), 0.775, 0.13)
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        return (H.back(p)[0] < -0.10) & (H.back(p)[2] > 0.20) | (z < 1.20)
    if part == "trousers":
        return (z < 0.255) | (z > 0.765)
    if part == "coat":
        return z < 0.764
    if part == "vest":
        return (x < -0.02) & (z < 1.19) | (z < 0.70)
    return np.zeros(len(p), bool)
