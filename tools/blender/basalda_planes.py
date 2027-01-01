"""Basalda in clean planes: a grandmother of stone who feeds the colossi with lava. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, band, cloth, crack, flat_sole, free, grip, hand, hoop, leg_weights, light, limb_weights, ring, rope, sector_weights, shade, stone, wrap
from sculpt import F, Shape, ball, box, frame, loft, mix, rgb, smooth, tube, unit, vec

HELD = {"ladle": ("arms",)}
H = Head(0.500, (0.085, 0, 1.625))
H.set_eyes((0.232, 0.135, 0.0), 0.092, 0.030, 0.024, -0.008)
SKIN, PALE = rgb("#3b3a46"), rgb("#8f8c9e")
GREEN, MOSS, DARK = rgb("#35552f"), rgb("#6f9656"), rgb("#1c2c1a")
LINEN, CREAM, BURNT = rgb("#b59d72"), rgb("#ecdcb4"), rgb("#4a2c18")
IRON, EDGE = rgb("#2b2932"), rgb("#7c7888")
LEATHER, TAN = rgb("#4a2c1a"), rgb("#9a6238")
WOOD, LIGHT_WOOD = rgb("#7a4e2a"), rgb("#d09a5c")
HOT = [rgb("#ffc046"), rgb("#ff8e1c"), rgb("#ee5a10"), rgb("#b62c08")]
VEIN = rgb("#ff9a26")
TORSO = [(0.64, 0.335, 0.350, 0.020), (0.78, 0.325, 0.335, 0.030), (0.94, 0.340, 0.345, 0.040), (1.10, 0.325, 0.350, 0.030), (1.24, 0.260, 0.330, 0.005), (1.34, 0.175, 0.230, 0.000), (1.40, 0.110, 0.140, 0.000)]
AXIS, HOLD, FAT = unit((0.52, 0.85, 0.10)), vec(0.470, -0.365, 0.990), 0.0215
ARMS = {"l": (vec(0.0, 0.315, 1.235), vec(0.120, 0.500, 0.995), vec(0.350, 0.425, 0.965)),
        "r": (vec(0.0, -0.315, 1.235), vec(0.095, -0.500, 1.010), None)}
ARMS["r"] = (*ARMS["r"][:2], grip(Shape(""), HOLD, AXIS, FAT, (-0.20, 0.05, 1), 1.62, -1))
POT = vec(-0.700, 0, 0)


def side_of(name):
    return 1 if name == "l" else -1


def head():
    """Old, strict and kind: jowls, a big nose, a smile in one corner of her mouth."""
    s = Shape("skin", step=0.003)
    s.add(H.ball((-0.070, 0, 0.130), (0.400, 0.355, 0.340)))
    s.add(H.ball((0.060, 0, -0.130), (0.285, 0.290, 0.300)), 0.08)
    for y in (1, -1):
        s.add(H.ball((0.130, y * 0.195, -0.255), (0.155, 0.120, 0.140)), 0.03)  # jowls
        s.add(H.ball((0.235, y * 0.168, -0.120), (0.095, 0.098, 0.072)), 0.022)
    s.add(H.ball((0.245, 0, -0.270), (0.110, 0.145, 0.105)), 0.03)
    s.add(H.ball((0.262, 0, -0.395), (0.085, 0.110, 0.072)), 0.022)
    for y in (1, -1):
        s.add(H.tube([(0.340, y * 0.03, 0.082, 0.032), (0.322, y * 0.14, 0.100, 0.038), (0.232, y * 0.240, 0.070, 0.032)]), 0.022)
        s.cut(H.ball((0.360, y * 0.137, 0.000), (0.085, 0.098, 0.056)), 0.014)
    s.add(H.tube([(0.318, 0, 0.060, 0.034), (0.370, 0, -0.040, 0.036), (0.410, 0, -0.118, 0.052)]), 0.014)
    for y in (1, -1):
        s.add(H.ball((0.372, y * 0.060, -0.138), (0.048, 0.036, 0.034)), 0.008)
        s.cut(H.tube([(0.380, y * 0.112, -0.150, 0.010), (0.350, y * 0.170, -0.225, 0.014), (0.300, y * 0.190, -0.310, 0.005)]), 0.014)
        s.add(H.ball((0.285, y * 0.140, -0.055), (0.060, 0.070, 0.022)), 0.010)  # bags under the eyes
    s.cut(H.tube([(0.305, 0.150, -0.232, 0.008), (0.352, 0.075, -0.262, 0.012), (0.366, 0, -0.270, 0.012), (0.352, -0.075, -0.268, 0.011), (0.318, -0.125, -0.268, 0.005)]), 0.006)
    s.add(H.tube([(0.335, 0.075, -0.305, 0.014), (0.350, 0, -0.312, 0.024), (0.335, -0.075, -0.308, 0.014)]), 0.010)
    H.add_lids(s, 0.007, 0.014)
    for y in (1, -1):
        turn = frame(unit((-0.10, y * 0.10, 1)), (-0.15, y, 0))
        s.add(H.ball((-0.050, y * 0.365, -0.050), (0.120, 0.078, 0.036), turn), 0.012)
        s.cut(H.ball((-0.028, y * 0.398, -0.040), (0.080, 0.044, 0.024), turn), 0.005)
        s.add(H.ball((-0.035, y * 0.362, -0.155), (0.034, 0.030, 0.036)), 0.010)
    s.add(tube([(-0.02, 0, 1.28, 0.160), (0.010, 0, 1.40, 0.130), (0.045, 0, 1.52, 0.125)], 3), 0.03)
    return s


def hair():
    """Cooled lava combed up into a bun; it still glows between the strands."""
    out = []
    c, big = vec(-0.075, 0, 0.140), vec(0.425, 0.385, 0.370)
    def on(x, y, z, k=1.0):
        return c + unit((x, y, z)) * big * k
    black, ash = rgb("#1d1a20"), rgb("#57525c")
    top = vec(-0.200, 0, 0.520)
    # what burns under it
    n, rows = 14, ((0.20, 0.985), (0.45, 1.00), (0.75, 1.00), (1.00, 1.00))
    v, f, k = [], [], []
    for j, (t, r) in enumerate(rows):
        for i in range(n):
            a = i / n * math.tau
            edge = on(math.cos(a), math.sin(a), 0.56 if math.cos(a) > 0.45 else (0.20 if math.cos(a) > 0.05 else (-0.10 if math.cos(a) > -0.4 else -0.50)), 0.985)
            far = top + vec(math.cos(a), math.sin(a), 0) * 0.10
            p = edge + (far - edge) * ((t - 0.2) / 0.8)
            p = c + unit((p - c) / big) * big * 0.985 if j < 3 else p
            v.append(H.h(*p))
    for j in range(3):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
            k.append(HOT[(2, 1, 2)[j]] if i % 2 else HOT[(3, 2, 1)[j]])
    out.append(Piece("hair", v, f, np.array(k), True))
    rng = np.random.default_rng(7)
    def strand(points, i, up):
        v, f, t = rope([(*H.h(*p[:3]), p[3] * H.S) for p in points], 5, 1, 0.55, up, 0.5)
        out.append(Piece("hair", v, f, np.tile(mix(black, ash, 0.15 + 0.5 * ((i * 5) % 7) / 6), (len(f), 1))))
    count = 17
    for i in range(count):
        a = math.radians(-180 + 360 * (i + 0.5) / count)
        x, y = math.cos(a), math.sin(a)
        low = float(np.interp(x, [-1, -0.45, -0.2, 0.15, 0.55, 1], [-0.62, -0.50, -0.14, 0.14, 0.44, 0.54]))
        j = rng.uniform(-1, 1, 3)
        p0 = on(x, y, low, 0.98)
        mid_ = on(x * 0.80, y * 0.80, low * 0.45 + 0.55, 1.03 + 0.02 * j[0])
        up_ = on(x * 0.42 - 0.12, y * 0.45, 0.95, 1.07 + 0.02 * j[1])
        end = top + vec(x * 0.085, y * 0.085, -0.02)
        w = 0.058 + 0.008 * j[2]
        strand([(*on(x, y, low, 0.955), w * 0.16), (*on(x * 0.95, y * 0.95, low + 0.24, 0.985), w * 0.95), (*mid_, w * 1.18), (*up_, w * 0.95), (*end, w * 0.62)], i, tuple(unit((mid_ - c) * vec(1, 1, 0.8))))
    # the bun: stones around a hot heart
    b = top + vec(-0.005, 0, 0.165)
    heart = stone("hair", H.h(*b), [0.205 * H.S] * 3, HOT[1], 2, None, True, 0.05)
    heart.c = np.array([HOT[1 + i % 2] for i in range(20)])
    out.append(heart)
    for ring_, (count, lift, r, size) in enumerate(((7, -0.060, 0.162, 0.098), (6, 0.085, 0.132, 0.092), (1, 0.195, 0.0, 0.105))):
        for i in range(count):
            a = (i + 0.5 * ring_) / count * math.tau + 0.3
            d = vec(math.cos(a), math.sin(a), 0)
            at = b + d * r + vec(0, 0, lift)
            turn = frame(np.cross(vec(0, 0, 1), d) + vec(0, 0, 0.3 * (-1) ** i), d) if r else None
            one = stone("hair", H.h(*at), (size * H.S * 1.02, size * H.S * 1.12, size * H.S * 0.95), black, 20 + i + 7 * ring_, turn, False, 0.12)
            one.c = np.array([mix(black, ash, 0.1 + 0.7 * ((q * 7 + i * 3) % 10) / 9) for q in range(20)])
            out.append(one)
    # wooden spoons stuck through it
    for s_, x, z0, z1 in ((1, -0.185, 0.55, 0.90), (-1, -0.215, 0.58, 0.84)):
        p, q = vec(x, -s_ * 0.46, z0), vec(x - 0.03, s_ * 0.44, z1)
        v, f, _ = rope([(*H.h(*p), 0.0085), (*H.h(*(p + (q - p) * 0.6)), 0.0095), (*H.h(*q), 0.0105)], 5)
        out.append(Piece("spoon", v, f, WOOD * 1.35))
        w = unit(q - p)
        if s_ > 0:  # a deep one on this side, the other is just a stick
            d, a, n_ = frame(w, (1, 0, 0.35))
            o = vec(*H.h(*q)) + d * 0.050
            ring1 = [o + (d * math.cos(t) * 0.064 + a * math.sin(t) * 0.043) for t in np.linspace(0, math.tau, 9)[:-1]]
            ring2 = [o + (d * math.cos(t) * 0.046 + a * math.sin(t) * 0.029) + n_ * 0.002 for t in np.linspace(0, math.tau, 9)[:-1]]
            inner = [o + (d * math.cos(t) * 0.026 + a * math.sin(t) * 0.016) - n_ * 0.014 for t in np.linspace(0, math.tau, 9)[:-1]]
            outer = [o + (d * math.cos(t) * 0.036 + a * math.sin(t) * 0.024) - n_ * 0.027 for t in np.linspace(0, math.tau, 9)[:-1]]
            v = ring1 + ring2 + inner + outer
            f = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [(8 + i, 8 + (i + 1) % 8, 16 + (i + 1) % 8, 16 + i) for i in range(8)] + [tuple(range(16, 24))] + [(i, 24 + i, 24 + (i + 1) % 8, (i + 1) % 8) for i in range(8)] + [tuple(range(24, 32))[::-1]]
            out.append(Piece("spoon", v, f, np.array([LIGHT_WOOD] * 8 + [WOOD * 1.2] * 9 + [LIGHT_WOOD * 0.85] * 9)))
    return out


def dress():
    s = Shape("dress", step=0.0055)
    s.add(loft(TORSO))
    for y in (1, -1):
        s.add(ball((0.215, y * 0.130, 1.070), (0.165, 0.160, 0.135)), 0.07)
        s.add(tube([(0.0, y * 0.12, 1.330, 0.080), (0.0, y * 0.240, 1.285, 0.110), (0.0, y * 0.310, 1.235, 0.128)], 3), 0.05)
    for name, (a, e, w) in ARMS.items():
        d, d2 = unit(e - a), unit(w - e)
        s.add(tube([(*a, 0.130), (*(a + d * 0.12), 0.142), (*(e - d * 0.05), 0.118), (*(e + d2 * 0.02), 0.110), (*(e + d2 * 0.07), 0.108)], 4), 0.04)
        for t, r in ((0.062, 0.021), (0.098, 0.022)):  # rolled sleeves
            s.add(ring(e + d2 * t, d2 + vec(0.1, 0, 0.1), 0.092, r), 0.008)
        s.cut(tube([(*(e + d2 * 0.085), 0.078), (*(e + d2 * 0.25), 0.092)], 1), 0.0)
    s.cut(tube([(0.005, 0, 1.345, 0.140), (0.020, 0, 1.46, 0.170)], 1), 0.012)
    return s


def arms():
    """Forearms of somebody who has stirred stone for a thousand years."""
    s = Shape("arms", step=0.0036)
    for name, (a, e, w) in ARMS.items():
        d = unit(w - e)
        long = float(np.linalg.norm(w - e))
        s.add(tube([(*(e + d * 0.02), 0.084), (*(e + d * long * 0.45), 0.098), (*(e + d * long * 0.80), 0.074), (*w, 0.056)], 4), 0.0)
        s.add(ball(e + d * long * 0.45 + vec(0, side_of(name) * 0.030, 0.016), (0.085, 0.052, 0.058)), 0.03)
    grip(s, HOLD, AXIS, FAT, (-0.20, 0.05, 1), 1.62, -1)
    e, w = ARMS["l"][1:]
    hand(s, w + unit(w - e) * 0.02, (1, -0.22, 0.10), (-0.16, -0.22, 1), ((0.35, 0.40, 0.30), (0.30, 0.42, 0.32), (0.34, 0.44, 0.34), (0.42, 0.46, 0.34)), (0.34, 0.12, 0.14, 0.40), 1, 1.70)
    free(s, HOLD, AXIS, FAT + 0.004)
    return s


def boots():
    s = Shape("boots", step=0.005)
    for y in (1, -1):
        m, o = y * 0.180, y * 0.018
        s.add(tube([(-0.005, m, 0.10, 0.092), (-0.008, m, 0.22, 0.098), (0.0, m, 0.36, 0.115)], 3))
        s.add(ring((0.0, m, 0.350), (0, 0, 1), 0.104, 0.024), 0.012)
        s.add(ball((-0.042, m, 0.075), (0.082, 0.082, 0.075)), 0.02)
        s.add(tube([(0.0, m, 0.125, 0.088), (0.085, m + o * 0.5, 0.092, 0.084), (0.165, m + o, 0.072, 0.082), (0.195, m + o, 0.064, 0.072)], 4), 0.03)
        s.cut(box((0.05, m, -0.020), (0.4, 0.2, 0.045)), 0.0)
        sole = [(-0.065, m, 0.066), (0.0, m, 0.064), (0.100, m + o * 0.6, 0.078), (0.185, m + o, 0.084), (0.215, m + o, 0.072)]
        s.add((flat_sole(sole), vec(-0.17, m - 0.12, -0.002), vec(0.34, m + 0.12, 0.03)), 0.0)
    return s


def skirt():
    def f(u, v):
        a = np.radians(u * 360)
        k = v * 0.75 + 0.25 * smooth(0, 1, v)
        wave = (0.55 * np.sin(a * 7 + 0.5) + 0.45 * np.sin(a * 11 + 2)) * smooth(0.1, 1, v)
        x = 0.030 - 0.020 * k + np.cos(a) * (0.338 + 0.150 * k + 0.020 * wave)
        y = np.sin(a) * (0.348 + 0.155 * k + 0.020 * wave)
        return np.stack([x, y, 0.800 - 0.590 * v + 0.012 * np.sin(a * 9) * v], 1)
    return f


def apron(over):
    jag = np.random.default_rng(12).uniform(0, 1, 20)
    base = skirt()
    def f(u, v):  # the lower half lies on the skirt
        a = (u - 0.5) * (100 + 6 * v)
        p = base(((a % 360) / 360).astype(F), v * 0.86)
        out = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a)), 0 * a], 1)
        torn = np.interp(u * 11, np.arange(20), jag)
        p = p + out * (0.024 + 0.006 * v)[:, None]
        p[:, 2] += -0.055 * (torn - 0.5) * smooth(0.8, 1, v)
        return p
    def bib(u, v):
        half = np.interp(v, [0, 0.35, 1], [0.155, 0.205, 0.300])
        y = (u - 0.5) * 2 * half
        z = 1.245 - 0.455 * v
        return np.stack([over.front(y, z, start=0.75, far=0.8) + 0.014, y, z], 1)
    return f, bib


def strap(s_, over):
    """Of the cauldron: from her back over the shoulder, under the arm and back again."""
    line = []
    for y, z in ((0.205, 1.300), (0.215, 1.230), (0.232, 1.130), (0.262, 1.020)):
        line.append((float(over.front(y * s_, z, start=0.75, far=0.8)[0]) + 0.016, y * s_, z))
    back = [(-0.46, s_ * 0.17, 1.230), (-0.30, s_ * 0.19, 1.325), (-0.16, s_ * 0.195, 1.385), (0.02, s_ * 0.198, 1.412)]
    under = [(0.130, s_ * 0.395, 0.930), (-0.10, s_ * 0.390, 0.900), (-0.42, s_ * 0.27, 0.930)]
    out = []
    for points, side in ((back + line, None), ([line[-1]] + under, None)):
        points = np.array(points)
        v, f, k = [], [], []
        for i, p in enumerate(points):
            d = unit(points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)])
            n = unit(p - vec(0.02, p[1] * 0.45, min(p[2], 1.20) - 0.02))
            a = unit(np.cross(d, n))
            n = np.cross(a, d)
            v += [p + a * 0.034 + n * 0.006, p - a * 0.034 + n * 0.006, p - a * 0.034 - n * 0.010, p + a * 0.034 - n * 0.010]
        for i in range(len(points) - 1):
            for q in range(4):
                f.append((i * 4 + q, i * 4 + (q + 1) % 4, i * 4 + 4 + (q + 1) % 4, i * 4 + 4 + q))
                k.append(LEATHER * 1.5 if q in (0, 2) else TAN)
        f += [(0, 1, 2, 3), tuple(range(len(v) - 4, len(v)))]
        k += [TAN, TAN]
        out.append(Piece("strap", v, f, np.array(k)))
    p, q = np.array(line[1]), np.array(line[2])
    d = unit(q - p)
    n = unit(vec(1, s_ * 0.3, 0) - d * float(d @ vec(1, s_ * 0.3, 0)))
    b = hoop("metal", (p + q) / 2 + n * 0.014, n, 0.052, 0.010, 4, 4, EDGE * 1.5, False, 1.0, 0.5)
    out.append(b)
    v, f, _ = rope([(*((p + q) / 2 + n * 0.018 - d * 0.045), 0.006), (*((p + q) / 2 + n * 0.022 + d * 0.045), 0.005)], 4)
    out.append(Piece("metal", v, f, EDGE * 1.6))
    return out


def lava(part, c, r, seed, n=12, bubbles=6, drips=()):
    """A boiling surface with a few thick drips over the rim: (angle, length)."""
    c = vec(*c)
    rng = np.random.default_rng(seed)
    out = []
    ring_ = lambda k, z, turn=0.0: [c + vec(math.cos((i + turn) / n * math.tau) * r * k, math.sin((i + turn) / n * math.tau) * r * k, z + rng.uniform(-0.1, 0.1) * 0.05 * r) for i in range(n)]
    v = ring_(1.0, 0) + ring_(0.62, 0.02 * r) + ring_(0.28, 0.03 * r)
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [tuple(range(2 * n, 3 * n))]
    k = [HOT[3] if i % 3 else HOT[2] for i in range(n)] + [HOT[2] if i % 2 else HOT[1] for i in range(n)] + [HOT[1]]
    out.append(Piece(part, v, f, np.array(k), True))
    for i in range(bubbles):
        a, q = i * 2.4 + seed, r * (0.20 + 0.60 * (i / max(1, bubbles - 1)))
        size = r * (0.16 + 0.09 * (i % 3))
        one = stone(part, c + vec(math.cos(a) * q, math.sin(a) * q, 0.01 * r), (size, size, size * 0.80), HOT[1], 50 + i, None, True, 0.06)
        mid_ = one.v[[list(t) for t in one.f]].mean(1)[:, 2] - c[2]
        one.c = np.array([mix(HOT[2], HOT[0], float(np.clip(m / size * 1.1, 0, 1))) for m in mid_])
        out.append(one)
    return out


def drip(part, c, r, a, long, fat):
    d = vec(math.cos(a), math.sin(a), 0)
    c = vec(*c)
    points = [(*(c + d * r * 0.80 + vec(0, 0, fat * 0.3)), fat * 0.9), (*(c + d * r * 1.06 + vec(0, 0, fat * 0.5)), fat * 1.15), (*(c + d * r * 1.17 - vec(0, 0, long * 0.18)), fat * 1.1), (*(c + d * r * 1.15 - vec(0, 0, long * 0.62)), fat * 0.66), (*(c + d * r * 1.15 - vec(0, 0, long * 0.90)), fat * 0.92), (*(c + d * r * 1.15 - vec(0, 0, long * 1.05)), fat * 0.15)]
    v, f, t = rope(points, 5, 1, 0.75, tuple(d + vec(0, 0, 0.6)))
    return Piece(part, v, f, np.where((t < 0.5)[:, None], mix(HOT[2], HOT[1], t[:, None] * 2), mix(HOT[1], HOT[0], t[:, None] * 2 - 1)), True)


def cauldron():
    out = []
    rows = [(0.52, 0.17), (0.60, 0.30), (0.76, 0.415), (0.96, 0.450), (1.16, 0.425), (1.32, 0.360), (1.385, 0.350)]
    n = 14
    v, f, t = rope([(POT[0], 0, z, r) for z, r in rows], n, 1, 1.0, (1, 0, 0))
    k = [mix(IRON, EDGE, 0.10 + 0.32 * (i // n) / 6 + 0.10 * ((i * 5) % 7) / 6) for i in range(len(f))]
    out.append(Piece("pot", v, f[:-1], np.array(k[:-1])))
    out.append(hoop("pot", (POT[0], 0, 1.415), (0, 0, 1), 0.365, 0.040, n, 5, EDGE * 0.85))
    out.append(hoop("pot", (POT[0], 0, 0.965), (0, 0, 1), 0.452, 0.026, n, 4, LEATHER * 1.6, False, 1.5))
    out += lava("pot", (POT[0], 0, 1.405), 0.335, 1, 12, 8)
    for a, long in ((0.75, 0.22), (1.75, 0.34), (2.9, 0.27), (4.15, 0.36), (5.45, 0.24)):
        out.append(drip("pot", (POT[0], 0, 1.435), 0.345, a, long, 0.036))
    for s_ in (1, -1):
        out.append(stone("pot", (POT[0], s_ * 0.425, 1.215), (0.055, 0.045, 0.050), EDGE, 3, None, False, 0.05))
        out.append(hoop("pot", (POT[0], s_ * 0.475, 1.125), (0.12, 1, 0.12 * s_), 0.082, 0.017, 9, 4, EDGE * 1.15))
    for a in (0.9, 2.3, 3.98, 5.38):
        d = vec(math.cos(a), math.sin(a), 0)
        v, f, _ = rope([(*(POT + d * 0.265 + vec(0, 0, 0.66)), 0.062), (*(POT + d * 0.315 + vec(0, 0, 0.54)), 0.042), (*(POT + d * 0.345 + vec(0, 0, 0.43)), 0.026)], 5)
        out.append(Piece("pot", v, f, IRON * 1.25))
    return out


def ladle():
    """As long as her arm, with a hook at the end."""
    out = []
    a, b = HOLD - AXIS * 0.36, HOLD + AXIS * 0.30
    up = vec(0, 0, 1)
    points = [(*(a - AXIS * 0.030 + up * 0.088), 0.012), (*(a - AXIS * 0.075 + up * 0.075), 0.017), (*(a - AXIS * 0.085 + up * 0.022), 0.019), (*(a - AXIS * 0.040 - up * 0.008), 0.020), (*(a + AXIS * 0.04), FAT), (*HOLD, FAT), (*(b - AXIS * 0.04), FAT), (*b, FAT * 1.35)]
    v, f, t = rope(points, 6, 1, 1.0, (0.3, -0.2, 1))
    out.append(Piece("ladle", v, f, [EDGE * (1.05 if i % 2 else 0.80) for i in range(len(f))]))
    c = b + AXIS * 0.150 + vec(0, 0, 0.005)
    n = 11
    v, f, _ = rope([(*(c + up * z), r) for z, r in ((-0.155, 0.065), (-0.115, 0.135), (-0.040, 0.178), (0.030, 0.188))], n, 1, 1.0, (1, 0, 0))
    out.append(Piece("bowl", v, f[:-1], np.array([mix(IRON, EDGE, 0.25 + 0.15 * (i // n)) for i in range(len(f) - 1)])))
    out.append(hoop("bowl", c + up * 0.032, (0, 0, 1), 0.190, 0.019, n, 4, EDGE * 1.2))
    out += lava("bowl", c + up * 0.022, 0.172, 2, 10, 5)
    for a_, long in ((0.1, 0.30), (1.2, 0.17), (-1.0, 0.22)):
        out.append(drip("bowl", c + up * 0.045, 0.178, a_, long, 0.025))
    return out


def parts():
    skin, body, bare = head(), dress(), arms()
    front = H.front(skin)
    shapes = [(skin, 2300, True), (body, 1500, False), (bare, 1700, False), (boots(), 620, True)]
    made = H.eyes([(85, 50, "#2a1410", False), (50, 29, "#5a1e0c", True), (29, 12, "#ffae2c", True), (12, 0, "#3a1006", True)])
    made += H.lashes(front, "#17141b", 1.25)
    made += H.line(front, [(0.030, 0.078, 0.022), (0.085, 0.106, 0.038), (0.160, 0.134, 0.036), (0.235, 0.110, 0.022), (0.285, 0.070, 0.004)], "#17151b", 0.75, 4, 0.008)
    made += H.line(front, [(-0.125, -0.270, 0.003), (-0.060, -0.268, 0.008), (0.0, -0.270, 0.009), (0.070, -0.262, 0.008), (0.135, -0.236, 0.006), (0.165, -0.210, 0.002)], "#17141c", 0.6, 4, -0.002, "eyes", False)
    made += hair() + cauldron() + ladle()
    made.append(cloth("skirt", skirt(), 30, (0, 0.18, 0.40, 0.64, 0.86, 1), 0.014, GREEN * 1.25, DARK, GREEN * 0.75, True))
    low, bib = apron(body)
    made.append(cloth("apron", low, 11, (0, 0.20, 0.42, 0.64, 0.84, 0.93, 1), 0.012, CREAM * 0.96, LINEN * 0.7, BURNT * 1.25, True, 0.0))
    made.append(cloth("bib", bib, 8, (0, 0.10, 0.30, 0.52, 0.76, 1), 0.012, CREAM * 0.98, LINEN * 0.7, CREAM * 0.85, True))
    for s in (1, -1):
        made += strap(s, body)
        y, z = s * 0.128, 1.225
        x = float(body.front(y, z, start=0.75, far=0.8)[0]) + 0.026
        v, f, _ = rope([(x - 0.006, y, z, 0.020), (x + 0.008, y, z, 0.016)], 7)
        made.append(Piece("metal", v, f, LIGHT_WOOD))
        v, f, _ = rope([(x - 0.004, y * 0.98, z + 0.01, 0.026), (0.165, y * 1.02, 1.325, 0.024), (0.03, y * 1.05, 1.395, 0.024)], 4, 1, 0.35, (1, 0, 0.8), 0.5)
        made.append(Piece("bib", v, f, CREAM * 0.9))
    # patches sewn on the apron and the dress
    for u0, v0, du, dv, c, tilt in ((0.14, 0.44, 0.17, 0.17, LINEN * 1.02, 0.10), (0.72, 0.24, 0.15, 0.14, rgb("#c9b184"), -0.12)):
        def patch(u, v, u0=u0, v0=v0, du=du, dv=dv, tilt=tilt):
            p = low((u0 + u * du + (v - 0.5) * tilt * 0.3).astype(F), (v0 + v * dv + (u - 0.5) * tilt * 0.4).astype(F))
            o = np.stack([p[:, 0], p[:, 1], 0 * u], 1)
            return p + o / np.linalg.norm(o, axis=1, keepdims=True) * 0.010
        made.append(cloth("apron", patch, 3, (0, 0.5, 1), 0.010, c, c, c * 0.8, True))
        made[-1].c = np.tile(c, (len(made[-1].f), 1))
    edge = low(np.array([0.13, 0.36, 0.60, 0.88], F), np.array([0.985] * 4, F))
    for i, p in enumerate(edge):  # embers in the burnt hem
        out_ = unit((p[0], p[1], 0))
        made.append(stone("apron", p + out_ * 0.010, (0.013, 0.022, 0.012), HOT[1 + i % 2], i, frame((0, 0, 1), out_), True))
    lines = crack(skin, 0.5, [(0.085, 1.585), (0.098, 1.545), (0.088, 1.500), (0.100, 1.465)], 3, 0.005, 0.026) + crack(skin, 0.5, [(-0.095, 1.580), (-0.102, 1.530), (-0.085, 1.490)], 4, 0.005, 0.026)
    lines += crack(skin, 0.5, [(0.050, 1.745), (0.038, 1.712), (0.055, 1.685)], 5, 0.004, 0.020) + crack(skin, 0.5, [(-0.030, 1.750), (-0.045, 1.718), (-0.028, 1.695)], 6, 0.004, 0.018) + crack(skin, 0.5, [(-0.050, 1.405), (-0.030, 1.370), (-0.045, 1.345)], 7, 0.004, 0.018)
    veins = []
    for i, name in enumerate(("l", "r")):
        e, w = ARMS[name][1:]
        veins += wrap(bare, e + (w - e) * 0.42, e + (w - e) * 1.02, 0.07, (0.2, 1.7, 3.2, 4.7), 11 + i)
    def last(near):
        return light("skin", lines, near, 0.0054, VEIN) + light("arms", veins, near, 0.0062, VEIN)
    return shapes, made, last, []


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms"):
        c = shade(SKIN, PALE, n, 0.6, 0.4, -0.5, 0.9)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            on = q[0] > 0.1
            socket = on & (a > 0.050) & (a < 0.235) & (q[2] > -0.045) & (q[2] < 0.065)
            c[socket] = mix(c[socket], rgb("#1e1a26"), 0.50)
            lips = on & (a < 0.100) & (q[2] > -0.342) & (q[2] < -0.280) & (q[0] > 0.31)
            c[lips] = mix(c[lips], rgb("#6a5866"), 0.6)
            groove = on & (a < 0.16) & (q[2] > -0.285) & (q[2] < -0.225) & (n[:, 0] < 0.45)
            c[groove] = rgb("#1b1820")
        return c
    if part == "dress":
        return shade(GREEN * 0.95, MOSS, n, 0.75, 0.25, -0.4, 1.0)
    c = shade(rgb("#33211a"), rgb("#7a5440"), n)
    c[z < 0.026] = rgb("#15100d")
    return c


def skeleton():
    joints, parents = {"body": (0, 0, 0.74), "head": (0.02, 0, 1.40)}, {"head": "body"}
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        y = side_of(name)
        joints["arm_" + name], joints["fore_" + name] = tuple(map(float, a)), tuple(map(float, e))
        joints["leg_" + name], joints["shin_" + name] = (0.0, y * 0.170, 0.68), (0.0, y * 0.178, 0.36)
        parents["arm_" + name], parents["fore_" + name] = "body", "arm_" + name
        parents["leg_" + name], parents["shin_" + name] = "body", "leg_" + name
    for name, a in (("f", 0), ("bl", 130), ("br", 230)):
        joints["cloth_" + name], parents["cloth_" + name] = (0.03 + math.cos(math.radians(a)) * 0.30, math.sin(math.radians(a)) * 0.30, 0.80), "body"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes", "spoon"):
        return {"head": one}
    if part == "skin":
        w = smooth(1.36, 1.47, z)
        return {"head": w, "body": 1 - w}
    if part == "arms":
        return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
    if part in ("ladle", "bowl"):
        return {"fore_r": one}
    if part == "dress":
        return limb_weights(p, ARMS, TORSO, 0.0, 0.120, 0.05)
    if part == "boots":
        return {"shin_l": 1.0 * (y > 0), "shin_r": 1.0 * (y <= 0)}
    if part in ("skirt", "apron"):
        w = sector_weights(p, ("cloth_f", "cloth_bl", "cloth_br", "cloth_f"), (75, 180, 285, 360), 0.80, 0.18, 18, 0.03)
        return w
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (z < 1.33) | (q[2] > 0.36) | (q[0] < -0.16) & (q[2] > 0.05)
    if part == "dress":
        return z < 0.76
    if part == "boots":
        return z > 0.375
    return np.zeros(len(p), bool)
