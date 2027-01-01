"""Velmo in clean planes: a dealer in secrets behind a porcelain mask, with half of his shop inside the coat. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, around, band, bones, boot, buckle, button, cloth, crack, ear, free, grip, hand, hoop, leg_weights, light, limb_weights, lock, pouch, rope, sector_weights, shade
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, tube, unit, vec

HELD = {"watch": ("arms",)}
SIZE = 1.10
H = Head(0.350, (0.032, 0, 1.462))
H.set_eyes((0.226, 0.128, 0.004), 0.092, 0.046, 0.036, 0.020, (0.090, 0.098))
SKIN, PALE = rgb("#5a55a8"), rgb("#aaa6ee")
COAT, WORN, LINING = rgb("#4c3236"), rgb("#a98480"), rgb("#4a2f48")
LEATHER, TAN = rgb("#5a3a28"), rgb("#9a6c4a")
SILVER, GOLD, AMBER = rgb("#c4c8d6"), rgb("#e8b040"), rgb("#ffb83a")
VIOLET, LILAC = rgb("#a24cff"), rgb("#e2b4ff")
NIGHT = (rgb("#0f0d15"), rgb("#24202e"), rgb("#4b455c"))
TORSO = [(0.66, 0.108, 0.148, -0.004), (0.76, 0.098, 0.136, 0.000), (0.87, 0.102, 0.144, 0.004), (1.00, 0.118, 0.172, 0.008), (1.10, 0.112, 0.186, 0.000), (1.18, 0.082, 0.155, -0.010), (1.23, 0.056, 0.090, -0.014)]
UP, HOLD = vec(0, 0, 1), vec(0.325, -0.300, 1.085)
ARMS = {"l": (vec(0.0, 0.212, 1.145), vec(0.000, 0.352, 0.945), vec(0.130, 0.440, 0.800)),
        "r": (vec(0.0, -0.212, 1.145), vec(0.060, -0.360, 0.960), None)}
ARMS["r"] = (*ARMS["r"][:2], grip(Shape(""), HOLD, UP, 0.006, (-0.15, -1, 0), 1.12, -1))
WATCH = vec(HOLD[0], HOLD[1], 0.845)


def side_of(name):
    return 1 if name == "l" else -1


def skull(s):
    s.add(H.ball((-0.075, 0, 0.155), (0.390, 0.310, 0.340)))
    s.add(H.ball((0.085, 0, -0.080), (0.262, 0.212, 0.310)), 0.09)
    return s


def head():
    s = skull(Shape("skin", step=0.0024))
    for y in (1, -1):
        s.add(H.tube([(-0.06, y * 0.222, -0.10, 0.048), (0.02, y * 0.172, -0.285, 0.045), (0.17, y * 0.062, -0.405, 0.042), (0.25, 0, -0.432, 0.042)]), 0.055)
        s.add(H.ball((0.195, y * 0.168, -0.105), (0.085, 0.080, 0.062)), 0.030)
        s.cut(H.ball((0.235, y * 0.235, -0.250), (0.100, 0.050, 0.085)), 0.040)
        s.cut(H.ball((0.350, y * 0.130, 0.0), (0.090, 0.098, 0.060)), 0.010)
    s.add(H.ball((0.285, 0, -0.415), (0.052, 0.050, 0.044)), 0.020)
    s.add(H.ball((0.220, 0, -0.265), (0.108, 0.135, 0.115)), 0.030)
    s.add(H.tube([(0.310, 0, 0.060, 0.028), (0.352, 0, -0.030, 0.024), (0.408, 0, -0.118, 0.026), (0.404, 0, -0.140, 0.025)]), 0.008)
    for y in (1, -1):
        s.add(H.ball((0.352, y * 0.036, -0.142), (0.036, 0.022, 0.022)), 0.005)
    # a smile that knows something: one corner goes up
    s.cut(H.tube([(0.255, 0.165, -0.185, 0.006), (0.314, 0.098, -0.243, 0.013), (0.345, 0.02, -0.270, 0.014), (0.335, -0.060, -0.262, 0.012), (0.290, -0.128, -0.222, 0.005)]), 0.005)
    s.add(H.tube([(0.300, 0.080, -0.292, 0.011), (0.326, 0, -0.302, 0.020), (0.305, -0.070, -0.298, 0.011)]), 0.006)
    s.add(tube([(-0.020, 0, 1.14, 0.075), (-0.012, 0, 1.22, 0.058), (0.0, 0, 1.34, 0.056)], 4), 0.012)
    return s


def mask():
    """Porcelain over the eyes, the brow and the bridge of the nose."""
    face = skull(Shape("", step=0.0024))
    for y in (1, -1):
        face.add(H.tube([(0.318, y * 0.03, 0.075, 0.032), (0.300, y * 0.13, 0.100, 0.034), (0.215, y * 0.225, 0.090, 0.030)]), 0.030)
        face.add(H.ball((0.205, y * 0.165, -0.100), (0.088, 0.082, 0.062)), 0.030)
    face.add(H.tube([(0.312, 0, 0.060, 0.030), (0.352, 0, -0.030, 0.026), (0.392, 0, -0.095, 0.027)]), 0.014)
    s = Shape("mask", step=0.0025)
    s.add((lambda p: face(p) - 0.0075, vec(*H.h(0.0, -0.36, -0.25)), vec(*H.h(0.5, 0.36, 0.5))))
    def outside(p):
        x, y, z = H.back(p)
        a = np.abs(y)
        low = np.interp(a, [0, 0.030, 0.075, 0.150, 0.215, 0.275, 0.32], [-0.105, -0.100, -0.115, -0.165, -0.130, -0.010, 0.10])
        return np.maximum(np.maximum(low - z, z - 0.345), 0.035 - x) * H.S
    low, high = vec(*H.h(-0.6, -0.6, -0.6)), vec(*H.h(0.6, 0.6, 0.7))
    s.cut((lambda p: -outside(p), low, high), 0.0)
    def holes(p):
        x, y, z = H.back(p)
        a = np.abs(y) - H.eye[1]
        up, lo = H.lid((a + H.wide[0]) / sum(H.wide))
        q = z - H.eye[2]
        gap = np.minimum(up - q, q - lo)
        gap = np.where((a < -H.wide[0]) | (a > H.wide[1]) | (x < 0.1), -0.03, gap)
        return -gap * H.S * 0.9
    s.cut((holes, low, high), 0.002)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.100, 0, 0.190), (0.392, 0.332, 0.335)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.345 + 0.9 * np.maximum(0, np.abs(y) - 0.12), 0.03 - x), np.maximum(z - 0.10, -0.12 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def hair():
    """Short and wild; a few locks fall over the mask."""
    out = []
    c, big = vec(-0.100, 0, 0.190), vec(0.405, 0.345, 0.350)
    on = lambda x, y, z, k=1.0: c + unit((x, y, z)) * big * k
    rng = np.random.default_rng(11)
    for row, count in ((0, 15), (1, 10)):
        for i in range(count):
            a = (i + 0.5 * row) / count * math.tau
            x, y = math.cos(a), math.sin(a)
            j = rng.uniform(-1, 1, 5)
            end = float(np.interp(x, [-1, -0.5, -0.1, 0.3, 0.6, 1], [-0.42, -0.30, 0.10, 0.32, 0.52, 0.62])) + 0.16 * row + 0.08 * j[0]
            fat = 0.088 + 0.014 * j[1]
            turn = 0.35 * (1 if x > 0.3 else 0.4)  # everything leans to his left
            points = [(*on(x * 0.30 - 0.08, y * 0.30, 1.0, 0.97 + 0.06 * row), 0.050), (*on(x * 0.75, y * 0.75 + 0.1 * turn, 0.55 + 0.3 * row, 1.07 + 0.07 * row), fat), (*on(x, y + turn * 0.5, end + 0.15, (0.99 if x < -0.2 else 1.06) + 0.07 * row + 0.03 * j[2]), fat * 0.80),
                (*(on(x, y + turn, end - 0.22, (0.93 if x < 0 else 1.16) + 0.16 * row + 0.08 * j[3]) + vec(0, 0, 0.02 + 0.05 * (j[4] > 0.2))), 0.004)]
            out.append(lock(H, c, points, NIGHT, k=0.85 + 0.3 * ((i * 5) % 7) / 6, flat=0.48))
    for y0, y1, z1, x1 in ((0.02, -0.075, 0.120, 0.360), (-0.06, -0.165, 0.155, 0.325), (0.08, 0.055, 0.150, 0.375), (0.14, 0.175, 0.190, 0.320), (-0.12, -0.245, 0.100, 0.245)):  # the fringe
        points = [(0.05, y0 * 0.6, 0.520, 0.050), (0.235, y0, 0.440, 0.068), (x1 - 0.005, (y0 + y1) / 2, 0.315, 0.050), (x1 + 0.005, y1, z1, 0.004)]
        out.append(lock(H, c, points, NIGHT, k=1.0 + 1.5 * abs(y0), flat=0.45))
    for i in range(11):  # the crown never lies down
        a = i * 2.4
        r_ = 0.05 + 0.020 * i
        x, y = -0.06 + math.cos(a) * r_, math.sin(a) * r_
        lean = vec(math.cos(a) * 0.5 - 0.15, math.sin(a) * 0.5 + 0.55, 0.50 - 0.03 * i)
        tall = 0.19 + 0.05 * ((i * 3) % 5) / 4
        z = 0.50 - 0.5 * r_ ** 1.5
        points = [(x, y, z, 0.062), (*(vec(x, y, z) + lean * tall * 0.45 + vec(0, 0, 0.035)), 0.060), (*(vec(x, y, z) + lean * tall * 1.25), 0.004)]
        out.append(lock(H, c, points, NIGHT, k=0.9 + 0.06 * (i % 4), flat=0.55, up=(1, 0.3, 0.4)))
    return out


def vest():
    s = Shape("vest", step=0.0036)
    s.add(loft(TORSO, 0.004))
    s.add(tube([(-0.012, 0, 1.18, 0.088), (-0.010, 0, 1.255, 0.070)], 1), 0.02)
    s.cut(tube([(-0.010, 0, 1.235, 0.059), (-0.008, 0, 1.30, 0.062)], 1), 0.0)
    return s


def trousers():
    s = Shape("trousers", step=0.0042)
    s.add(loft([(0.63, 0.085, 0.130, -0.004), (0.71, 0.110, 0.150, -0.004), (0.78, 0.102, 0.140, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.004, y * 0.078, 0.69, 0.094), (0.008, y * 0.094, 0.56, 0.086), (0.016, y * 0.104, 0.42, 0.068), (0.004, y * 0.108, 0.32, 0.060)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.0038)
    for y in (1, -1):
        boot(s, y * 0.108, 0.86, 0.335, 0.074)
    return s


def coat():
    s = Shape("coat", step=0.0040)
    s.add(loft(TORSO, 0.032))
    for y in (1, -1):
        s.add(ball((-0.060, y * 0.100, 1.10), (0.080, 0.100, 0.110)), 0.04)
        a, e, w = ARMS["l" if y > 0 else "r"]
        d2 = unit(w - e)
        s.add(tube([(-0.008, y * 0.07, 1.215, 0.040), (-0.004, y * 0.140, 1.185, 0.058), (*a, 0.072)], 4), 0.02)
        end = float(np.linalg.norm(w - e)) - 0.035
        s.add(tube([(*a, 0.076), (*(a + (e - a) * 0.5), 0.074), (*e, 0.068), (*(e + d2 * end * 0.6), 0.072), (*(e + d2 * end), 0.082)], 5), 0.03)
        s.cut(tube([(*(e + d2 * (end - 0.040)), 0.060), (*(w + d2 * 0.06), 0.078)], 1), 0.0)
    def front(p):
        open_ = np.interp(p[:, 2], [0.60, 0.80, 1.00, 1.12, 1.20], [0.085, 0.080, 0.095, 0.100, 0.095])
        return np.maximum(np.abs(p[:, 1]) - open_, -p[:, 0])
    s.cut((front, vec(0, -0.12, 0.60), vec(0.4, 0.12, 1.40)), 0.0)
    s.cut(tube([(-0.014, 0, 1.15, 0.088), (-0.010, 0, 1.30, 0.088)], 1), 0.0)
    return s


def belts():
    s = Shape("belts", step=0.0032)
    s.add(band(TORSO, 0.020, lambda a: 0.792 - 0.006 * np.cos(a), 0.020), 0.0)
    return s


def hands():
    s = Shape("arms", step=0.0024)
    a, e, w = ARMS["r"]
    at = grip(s, HOLD, UP, 0.006, (-0.15, -1, 0), 1.12, -1)
    s.add(tube([(*(e + (at - e) * 0.45), 0.040), (*at, 0.030)], 1), 0.02)
    free(s, HOLD, UP, 0.0095)
    a, e, w = ARMS["l"]  # the other one shows what he has for sale
    s.add(tube([(*(e + (w - e) * 0.45), 0.040), (*w, 0.028)], 1), 0.02)
    hand(s, w, unit((0.55, 0.52, -0.55)), (0.55, -0.35, 0.60), ((0.20, 0.25, 0.2), (0.28, 0.32, 0.25), (0.40, 0.42, 0.3), (0.50, 0.48, 0.35)), (0.34, 0.12, 0.14, 0.42), 1, 1.10)
    return s


def tails():
    """Wide and heavy; its left side is thrown open, so that the lining with the goods can be seen."""
    jag = np.random.default_rng(8).uniform(0, 1, 40)
    def f(u, v):
        a = np.radians(28 + 298 * u + (4 - 8 * u) * v)
        k = 0.75 * v + 0.25 * smooth(0, 1, v)
        wave = (0.6 * np.sin(a * 6 + 1.0) + 0.4 * np.sin(a * 10)) * smooth(0.05, 1, v)
        x = -0.004 - 0.050 * k + np.cos(a) * (0.140 + 0.235 * k + 0.022 * wave)
        y = np.sin(a) * (0.176 + 0.220 * k + 0.022 * wave)
        edge = np.clip(1 - u / 0.23, 0, 1)
        hinge = np.radians(28 + 298 * 0.23)
        hx, hy = -0.004 - 0.050 * k + np.cos(hinge) * (0.140 + 0.235 * k), np.sin(hinge) * (0.176 + 0.220 * k)
        far = edge * (0.10 + 0.24 * smooth(0, 0.9, v))
        o = smooth(0.0, 0.30, edge) * smooth(0.02, 0.45, v)
        x, y = mix(x, hx + far * 0.36 + 0.02 * np.sin(edge * 7), o), mix(y, hy + far * 0.94, o)
        z = 0.775 - 0.600 * v - 0.040 * np.interp(u * 30, np.arange(40), jag) * smooth(0.8, 1, v) + 0.030 * edge * v
        return np.stack([x, y, z], 1)
    return f


def shirt_tail():
    jag = (0.0, 0.5, 1.0, 0.5, 0.0)
    def f(u, v):
        a = np.radians(-52 + 104 * u)
        return np.stack([np.cos(a) * (0.116 + 0.045 * v), np.sin(a) * (0.150 + 0.030 * v), 0.775 - 0.190 * v + 0.045 * np.interp(u * 4, np.arange(5), jag) * v], 1)
    return f


def collar():
    """High and wide: he likes to hide his chin in it."""
    def f(u, v):
        a = np.radians(38 + 284 * u)
        side = np.abs(u - 0.5) * 2
        flare = 0.100 * np.sin(np.clip(v, 0, 1) * 1.45)
        x = -0.022 + np.cos(a) * (0.094 + flare * (1.0 + 0.2 * side))
        y = np.sin(a) * (0.108 + flare * 1.15)
        z = 1.190 + 0.155 * v * (1 - 0.35 * side ** 2) + 0.020 * np.exp(-((side - 0.72) / 0.18) ** 2) * v - 0.022 * np.cos(a)
        return np.stack([x, y, z], 1)
    return f


def lapel(s_, body):
    zs, ins, wide = (0.800, 0.960, 1.100, 1.195), (0.080, 0.092, 0.100, 0.096), (0.012, 0.050, 0.085, 0.045)
    def f(u, v):
        z = 1.195 - 0.390 * v
        y = np.interp(z, zs, ins) - 0.002 + np.interp(z, zs, wide) * u
        return np.stack([body.front(y * s_, z, start=0.35) + 0.008 + 0.010 * np.sin(u * 2.6), y * s_, z + 0.020 * u * (1 - v)], 1)
    return f


def place(f, u, v, e=0.01):
    """A place on cloth f and the way out from it."""
    p, a, b = (f(np.array([x], F), np.array([y], F))[0] for x, y in ((u, v), (u + e, v), (u, v + e)))
    n = unit(np.cross(a - p, b - p))
    return p, n


def goods(f):
    """Bottles, watches and keys on the lining."""
    out = []
    def at(u, v):
        p, n = place(f, u, v)
        n = n if n[0] > 0 else -n
        return p + n * 0.020, n
    for i, u in enumerate((0.035, 0.085, 0.135)):
        p, n = at(u, 0.52)
        out += pouch("goods", p - n * 0.004 - UP * 0.030, n, 0.028, 0.030, 0.026, LEATHER * 1.1, LEATHER * 1.1, SILVER)[:1]
        q = p + n * 0.016
        v, k, t = rope([(*(q - UP * 0.020), 0.018), (*(q + UP * 0.018), 0.021), (*(q + UP * 0.030), 0.010), (*(q + UP * 0.046), 0.009)], 6)
        out.append(Piece("goods", v, k, mix(VIOLET, LILAC, t[:, None]), True))
        v, k, t = rope([(*(q + UP * 0.044), 0.011), (*(q + UP * 0.060), 0.012)], 6)
        out.append(Piece("goods", v, k, rgb("#b08458")))
    for i, u in enumerate((0.045, 0.115)):
        p, n = at(u, 0.80)
        q = p + n * 0.006
        v, k, t = rope([(*(q - n * 0.008), 0.040), (*(q + n * 0.012), 0.040), (*(q + n * 0.018), 0.033)], 9)
        out.append(Piece("goods", v, k, GOLD if i else SILVER))
        out.append(button("goods", q + n * 0.016, n, 0.031, LILAC if i == 0 else rgb("#fff0c8"), 0.005, 9, True))
        a = np.cross(UP, n)
        for w, long in ((UP, 0.022), (a, 0.015)):
            v, k, t = rope([(*(q + n * 0.022), 0.003), (*(q + n * 0.022 + w * long), 0.002)], 4)
            out.append(Piece("goods", v, k, rgb("#2a1838")))
        for m in range(3):
            out.append(hoop("goods", q + UP * (0.048 + 0.018 * m), n if m % 2 else a, 0.008, 0.003, 6, 3, GOLD if i else SILVER))
    p, n = at(0.085, 0.27)
    a = np.cross(UP, n)
    out.append(hoop("goods", p + n * 0.010, n, 0.018, 0.0035, 8, 4, SILVER))
    for m in (-0.5, 0.1, 0.6):
        d = unit(-UP + a * m)
        v, k, t = rope([(*(p + n * 0.012 + d * 0.016), 0.0045), (*(p + n * 0.012 + d * 0.070), 0.0045)], 4)
        out.append(Piece("goods", v, k, SILVER * 1.1))
        v, k, t = rope([(*(p + n * 0.012 + d * 0.064), 0.005), (*(p + n * 0.012 + d * 0.064 + np.cross(d, n) * 0.018), 0.005)], 4)
        out.append(Piece("goods", v, k, SILVER * 1.1))
    return out


def watch():
    """Stolen time. It hangs in his fist and never stops."""
    out = []
    x = vec(1, 0, 0)
    v, f, t = rope([(*(WATCH + UP * 0.115), 0.0045), (*(HOLD + UP * 0.035), 0.0045)], 5)
    out.append(Piece("watch", v, f, GOLD))
    for i in range(6):
        z = WATCH + UP * (0.112 + 0.0165 * i)
        if z[2] < HOLD[2] - 0.066:
            out.append(hoop("watch", z, x if i % 2 else (0, 1, 0), 0.0105, 0.0042, 6, 4, GOLD * (1.05 if i % 2 else 0.9)))
    v, f, t = rope([(*(WATCH - x * 0.024), 0.060), (*(WATCH - x * 0.016), 0.078), (*(WATCH + x * 0.016), 0.078), (*(WATCH + x * 0.024), 0.060)], 12, side=(0, 0, 1))
    out.append(Piece("watch", v, f, GOLD * 0.92))
    for s in (1, -1):
        out.append(hoop("watch", WATCH + x * s * 0.021, x, 0.066, 0.008, 12, 4, rgb("#ffd978")))
        out.append(button("watch", WATCH + x * s * 0.020, x * s, 0.060, rgb("#fff2cc"), 0.006, 12, True))
        for k in range(12):
            q = k / 12 * math.tau
            out.append(button("watch", WATCH + x * s * 0.025 + vec(0, math.cos(q), math.sin(q)) * 0.048, x * s, 0.0035, rgb("#6a4420"), 0.003, 4))
        for w, long in ((unit((0, 0.25, 1)), 0.044), (unit((0, 1, -0.35)), 0.030)):
            v, f, t = rope([(*(WATCH + x * s * 0.029), 0.005), (*(WATCH + x * s * 0.029 + w * long), 0.0025)], 4)
            out.append(Piece("watch", v, f, rgb("#2a1a14")))
    v, f, t = rope([(*(WATCH + UP * 0.074), 0.012), (*(WATCH + UP * 0.096), 0.014), (*(WATCH + UP * 0.102), 0.009)], 7)
    out.append(Piece("watch", v, f, GOLD * 1.1))
    return out


def parts():
    skin, body, front_ = head(), coat(), mask()
    front, tail = H.front(skin), tails()
    shapes = [(skin, 1500, True), (front_, 760, True), (scalp(), 240, True), (vest(), 420, True), (body, 1400, False), (trousers(), 420, True), (boots(), 760, True), (belts(), 160, False), (hands(), 1500, False)]
    made = H.eyes([(88, 46, "#1c0f2c", False), (46, 25, "#7a2cf0", True), (25, 10, "#d79cff", True), (10, 0, "#2a0f4a", True)])
    made += H.line(front, [(-0.132, -0.220, 0.004), (-0.060, -0.262, 0.011), (0.02, -0.270, 0.013), (0.098, -0.243, 0.012), (0.172, -0.180, 0.004)], "#1a0d30", 0.5, 4, -0.004, both=False)
    for s in (1, -1):
        made.append(ear("eyes", H.h(-0.040, s * 0.270, 0.000), H.h(-0.200, s * 0.960, 0.330), (1, s * 0.25, -0.1), 0.150 * H.S, mix(SKIN, PALE, 0.55), rgb("#c47aae"), 0.020))
    made += hair() + watch() + goods(tail)
    leather = COAT * 1.45
    made.append(cloth("tails", tail, 30, (0, 0.14, 0.34, 0.56, 0.78, 0.94, 1), 0.014, leather, LINING * 1.25, WORN * 0.85, True, 0.014))
    made.append(cloth("shirt_tail", shirt_tail(), 6, (0, 0.5, 0.9, 1), 0.008, rgb("#4c4868"), LINING, rgb("#6c6890"), False))
    made.append(cloth("collar", collar(), 16, (0, 0.35, 0.70, 0.92, 1), 0.016, leather * 1.05, LINING * 0.85, WORN, False, 0.02))
    for s in (1, -1):
        made.append(cloth("collar", lapel(s, body), 3, (0, 0.2, 0.45, 0.75, 1), 0.012, leather * 1.2, LINING, WORN, s > 0))
        a, e, w = ARMS["l" if s > 0 else "r"]
        d2 = unit(w - e)
        end = e + d2 * (float(np.linalg.norm(w - e)) - 0.035)
        cuff = "cuff_l" if s > 0 else "cuff_r"  # wide cuffs with a strap
        v, f, t = rope([(*(end - d2 * 0.082), 0.084), (*(end - d2 * 0.072), 0.090), (*(end + d2 * 0.002), 0.101), (*(end + d2 * 0.006), 0.092), (*(end - d2 * 0.030), 0.066)], 9)
        made.append(Piece(cuff, v, f, np.where((t > 0.6)[:, None], LINING * 0.6, leather * 1.3) * np.ones((len(f), 1))))
        made.append(hoop(cuff, end - d2 * 0.050, d2, 0.0935, 0.0085, 9, 4, LEATHER * 1.15, squash=1.5))
        out_ = unit(vec(0.25, s, 0.45) - d2 * float(vec(0.25, s, 0.45) @ d2))
        made += buckle(cuff, end - d2 * 0.050 + out_ * 0.101, out_, d2, 0.021, SILVER, 0.0045)
    for z in (1.120, 1.055, 0.990, 0.925, 0.860):  # the vest is closed with small straps
        x = float(np.interp(z, (0.80, 1.0, 1.10, 1.18), (0.106, 0.130, 0.116, 0.076))) + 0.006
        v, f, t = rope([(x - 0.006, -0.040, z, 0.010), (x + 0.004, 0, z, 0.011), (x - 0.006, 0.040, z, 0.010)], 4, 1, 0.5, (1, 0, 0), 0.5)
        made.append(Piece("metal", v, f, LEATHER * 1.25))
        made.append(hoop("metal", (x + 0.006, 0, z), (1, 0, 0), 0.015, 0.0042, 4, 4, SILVER, False, 1.0, 0.5))
    made += buckle("metal", (0.126, 0.0, 0.787), (1, 0, 0), (0, 0, 1), 0.029, SILVER, 0.006)
    made += pouch("metal", (0.098, 0.088, 0.742), (1, 0.75, 0), 0.032, 0.040, 0.036, LEATHER * 1.0, LEATHER * 1.3, SILVER)
    for u, v_, w, t in ((0.32, 0.38, 0.050, 0.052), (0.31, 0.72, 0.062, 0.066), (0.48, 0.55, 0.058, 0.060), (0.66, 0.42, 0.048, 0.050), (0.655, 0.76, 0.064, 0.068), (0.80, 0.30, 0.040, 0.042), (0.86, 0.60, 0.056, 0.060), (0.835, 0.86, 0.050, 0.050)):  # pockets for things without receipts
        p, n = place(tail, u, v_)
        n = n if n @ vec(*(p[:2] + 0), 0) > 0 else -n
        made += pouch("pocket" + str(u), p + n * 0.004, n, w, t, w * 0.72, LEATHER * 1.0, LEATHER * 1.25, SILVER)
    for v_ in (0.16, 0.36, 0.56, 0.76):  # hooks along the right edge
        p, n = place(tail, 0.965, v_)
        n = n if n[0] > 0 else -n
        v, f, t = rope([(*(p + n * 0.010 + vec(0, -0.022, 0)), 0.011), (*(p + n * 0.016), 0.008), (*(p + n * 0.012 + vec(0, 0.026, 0)), 0.013)], 5)
        made.append(Piece("pocket0.9", v, f, SILVER))
    for v_ in (0.20, 0.44, 0.68, 0.90):  # and along the open one
        p, n = place(tail, 0.012, v_)
        made.append(button("goods", p + vec(0.012, 0.004, 0), (1, 0.2, 0), 0.012, SILVER, 0.012))
    for s in (1, -1):
        for u in (0.06, 0.15):
            p, n = place(collar(), u if s > 0 else 1 - u, 0.60)
            n = n if n @ vec(p[0], p[1], 0) > 0 else -n
            made.append(button("collar", p + n * 0.008, n, 0.0145, SILVER, 0.010))

    lines = crack(front_, 0.35, [H_yz(-0.050, 0.335), H_yz(-0.075, 0.250), H_yz(-0.030, 0.170), H_yz(-0.050, 0.100), H_yz(-0.016, 0.045)], 3, 0.003, 0.022) + crack(front_, 0.35, [H_yz(0.205, -0.060), H_yz(0.165, -0.095), H_yz(0.150, -0.140)], 6, 0.002, 0.012)
    def last(near):
        return light("mask", lines, near, 0.0042, AMBER)
    return shapes, made, last, []


def H_yz(y, z):
    return H.h(0, y, z)[1:]


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms"):
        c = shade(SKIN, PALE, n, 0.5, 0.5, -0.5, 0.8)
        if part == "skin":
            q = H.back(p)
            lips = (q[0] > 0.1) & (np.abs(q[1]) < 0.085) & (q[2] > -0.326) & (q[2] < -0.276)
            c[lips] = mix(c[lips], rgb("#6a4aa0"), 0.45)
        return c
    if part == "mask":
        c = shade(rgb("#b4aca8"), rgb("#fffaf0"), n, 0.35, 0.65, -0.5, 0.8)
        q = H.back(p)
        inside = (q[0] < 0.25) & (n[:, 0] < 0.3) & (np.abs(q[1]) < 0.20)
        c[inside] = rgb("#54485c")
        return c
    if part == "hair":
        return shade(NIGHT[0], NIGHT[1], n)
    if part == "vest":
        return shade(rgb("#3a3654"), rgb("#6e6a94"), n, 0.5, 0.5)
    if part == "trousers":
        return shade(rgb("#1f1c2a"), rgb("#454058"), n)
    if part == "belts":
        return shade(LEATHER, TAN, n)
    if part == "coat":
        return shade(COAT * 1.1, WORN * 0.9, n, 0.75, 0.25, -0.3, 1.1)
    c = shade(rgb("#33242c"), rgb("#70545c"), n)
    c[z < 0.024] = rgb("#15100f")
    high = z > 0.285
    c[high] = c[high] * 1.3
    return c


def skeleton():
    hang = {"cloth_fl": around(75, 0.13, 0.17, 0.775), "cloth_bl": around(135, 0.15, 0.17, 0.775), "cloth_br": around(225, 0.15, 0.17, 0.775), "cloth_fr": around(292, 0.13, 0.17, 0.775), "cloth_f": (0.11, 0, 0.77)}
    joints, parents = bones(ARMS, 0.74, (-0.006, 0, 1.25), (0, 0.080, 0.70), (0.014, 0.104, 0.415), hang)
    joints["float_watch"], parents["float_watch"] = tuple(map(float, WATCH)), "fore_r"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes", "mask"):
        return {"head": one}
    if part == "skin":
        w = smooth(1.21, 1.31, z)
        return {"head": w, "body": 1 - w}
    if part == "watch":
        return {"float_watch": one}
    if part == "arms":
        return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
    if part[:4] == "cuff":
        return {"fore_" + part[-1]: one}
    if part == "goods":
        return {"cloth_fl": one}
    if part[:6] == "pocket":
        u = float(part[6:])
        return {"cloth_" + ("fl" if u < 0.25 else "bl" if u < 0.5 else "br" if u < 0.72 else "fr"): one}
    if part == "coat":
        return limb_weights(p, ARMS, TORSO, 0.032, 0.068)
    if part in ("trousers", "boots"):
        return leg_weights(p, 0.66, 0.415, 0.045, hard=part == "boots")
    if part == "tails":
        return sector_weights(p, ("cloth_fl", "cloth_bl", "cloth_br", "cloth_fr"), (100, 180, 250, 360), 0.775, 0.13)
    if part == "shirt_tail":
        w = smooth(0.0, 0.10, 0.765 - z)
        return {"cloth_f": w, "body": 1 - w}
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.17) & (q[2] > 0.10) | (q[2] > 0.44) | (z < 1.20)
    if part == "mask":
        return H.back(p)[0] < 0.045
    if part == "trousers":
        return (z < 0.33) | (z > 0.765)
    if part == "coat":
        return z < 0.72
    if part == "vest":
        return (x < -0.02) & (z < 1.19) | (z < 0.74)
    return np.zeros(len(p), bool)
