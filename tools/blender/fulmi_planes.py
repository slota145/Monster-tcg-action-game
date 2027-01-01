"""Fulmi in clean planes: the runner of the storm, laughing, with lightning in the bag and in the hair. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, band, bolt, bones, boot, buckle, button, cloth, crack, ear, grin, hand, hoop, leg_weights, light, limb_weights, rope, shade, wrap
from sculpt import F, Shape, ball, box, loft, mix, rgb, smooth, tube, unit, vec

HELD = {"parcel": ("arms",)}
H = Head(0.350, (0.044, 0, 1.718))
H.set_eyes((0.222, 0.128, 0.006), 0.092, 0.036, 0.022, 0.034)
SKIN, PALE = rgb("#4c4a58"), rgb("#a3a1b2")
ORANGE, BRIGHT, RUST = rgb("#a8481c"), rgb("#ee8a40"), rgb("#5c2a18")
LEATHER, TAN, BRASS = rgb("#4e3020"), rgb("#9a6c48"), rgb("#e0a844")
SHIRT, CREAM = rgb("#8f8472"), rgb("#ece2cc")
SCARF, MINT = rgb("#1c6e5c"), rgb("#5cd0aa")
EMBER, FLASH = rgb("#ff9a3c"), rgb("#ffe89a")
TORSO = [(0.88, 0.112, 0.150, -0.004), (0.98, 0.102, 0.142, 0.000), (1.09, 0.100, 0.142, 0.004), (1.23, 0.118, 0.172, 0.010), (1.36, 0.118, 0.196, 0.002), (1.45, 0.088, 0.168, -0.010), (1.51, 0.060, 0.100, -0.014)]
ARMS = {"l": (vec(-0.004, 0.222, 1.418), vec(-0.020, 0.375, 1.195), vec(0.075, 0.440, 0.975)),
        "r": (vec(-0.004, -0.222, 1.418), vec(0.050, -0.385, 1.200), vec(0.245, -0.425, 1.295))}
WAY = {"l": unit((0.25, 0.12, -1)), "r": unit((0.92, -0.06, 0.28))}
PALM = ARMS["r"][2] + WAY["r"] * 0.085
BOX = PALM + vec(0.030, -0.005, 0.255)


def head():
    s = Shape("skin", step=0.0023)
    s.add(H.ball((-0.075, 0, 0.155), (0.385, 0.300, 0.335)))
    s.add(H.ball((0.085, 0, -0.085), (0.260, 0.205, 0.315)), 0.09)
    for y in (1, -1):
        s.add(H.tube([(-0.06, y * 0.215, -0.11, 0.048), (0.02, y * 0.175, -0.285, 0.046), (0.18, y * 0.072, -0.415, 0.044), (0.262, 0, -0.440, 0.044)]), 0.055)
        s.add(H.ball((0.198, y * 0.172, -0.090), (0.082, 0.076, 0.056)), 0.028)
        s.add(H.ball((0.215, y * 0.142, -0.170), (0.085, 0.075, 0.070)), 0.030)  # cheeks lifted by the grin
        s.add(H.ball((0.285, y * 0.026, -0.425), (0.046, 0.044, 0.040)), 0.018)
    s.add(H.ball((0.225, 0, -0.270), (0.110, 0.142, 0.118)), 0.030)
    for y in (1, -1):
        s.add(H.tube([(0.326, y * 0.03, 0.070, 0.032), (0.306, y * 0.13, 0.100, 0.034), (0.218, y * 0.225, 0.110, 0.028)]), 0.020)
        s.cut(H.ball((0.348, y * 0.130, 0.000), (0.084, 0.096, 0.058)), 0.012)
    s.add(H.tube([(0.308, 0, 0.066, 0.028), (0.354, 0, -0.020, 0.021), (0.414, 0, -0.110, 0.024)]), 0.010)
    for y in (1, -1):
        s.add(H.ball((0.360, y * 0.034, -0.130), (0.036, 0.021, 0.021)), 0.006)
    s.teeth, s.edges = grin(H, s, 0.138, -0.205, -0.325, 0.022, 8)
    H.add_lids(s, 0.007, 0.012)
    s.add(tube([(-0.020, 0, 1.40, 0.075), (-0.014, 0, 1.50, 0.066), (0.002, 0, 1.596, 0.066)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.095, 0, 0.185), (0.385, 0.318, 0.325)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.335 + 0.7 * np.maximum(0, np.abs(y) - 0.08), 0.00 - x), np.maximum(z - 0.08, -0.12 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def feather(part, root, way, tall, wide, up, hot, k):
    """A feather: two flat halves that meet in a ridge, notched near the end."""
    d = unit(way)
    n = unit(vec(*up) - d * float(vec(*up) @ d))
    a = np.cross(n, d)
    root = vec(*root)
    rows = ((0.0, 0.30), (0.20, 0.80), (0.45, 1.0), (0.70, 0.74), (0.87, 0.38))
    bow = lambda t: n * tall * 0.10 * math.sin(t * math.pi * 0.8)
    v, f, c = [], [], []
    for t, w in rows:
        p = root + d * tall * t + bow(t)
        v += [p + a * wide * w, p + n * wide * 0.22, p - a * wide * w, p - n * wide * 0.16]
    v.append(root + d * tall + bow(1.0))
    low, mid_, tip = rgb("#a8a4b6"), rgb("#fbf9ff"), (rgb("#ff5a10") if hot else rgb("#ffffff"))
    for i in range(len(rows)):
        t = (i + 0.5) / len(rows)
        tone = mix(low, mid_, smooth(0, 0.45, t)) if t < 0.5 else mix(mid_, tip, smooth(0.45, 0.85, t))
        for q in range(4):
            if i < len(rows) - 1:
                f.append((4 * i + q, 4 * i + (q + 1) % 4, 4 * i + 4 + (q + 1) % 4, 4 * i + 4 + q))
            else:
                f.append((4 * i + q, 4 * i + (q + 1) % 4, 4 * len(rows)))
            c.append(tone * k * (1.14, 1.04, 0.94, 0.98)[q])
    f.append((3, 2, 1, 0))
    c.append(low)
    return Piece(part, v, f, np.array(c))


def crest():
    """Feathers standing up under high voltage, swept back by the run."""
    out = []
    c, big = vec(-0.095, 0, 0.185), vec(0.385, 0.318, 0.325)
    rng = np.random.default_rng(3)
    k = 0
    for lift, count, tall, wide in ((-0.42, 6, 0.50, 0.078), (0.02, 12, 0.60, 0.074), (0.34, 12, 0.78, 0.084), (0.66, 10, 0.98, 0.092), (0.90, 5, 1.08, 0.090)):
        for i in range(count):
            a = math.radians(-138 + 276 * (i + 0.5) / count) if lift < 0.9 else i / count * math.tau
            if lift < 0.1:
                a = math.radians(62 + 236 * i / (count - 1))  # the lowest row leaves the face free
            if lift < 0:
                a = math.radians(112 + 136 * i / (count - 1))
            j = rng.uniform(-1, 1, 4)
            flat = math.sqrt(1 - lift ** 2)
            x, y, z = math.cos(a) * flat, math.sin(a) * flat, lift
            root = c + vec(x, y, z) * big * 0.93
            way = vec(x * 0.60 - 0.42 + 0.08 * j[0], y * 0.72 + 0.08 * j[1], 0.30 + lift * 0.85 if lift > 0 else -0.05)
            long = tall * (1 + 0.14 * j[2]) * (0.80 if x > 0.55 and lift < 0.5 else 1.0)
            out.append(feather(f"hair{k % 5}", H.h(*root), way, long * H.S, wide * H.S, (x + 0.35, y, z * 0.6) if lift > 0 else (x, y, 0.5), k % 3 == 0 or (k % 7 == 2), 0.94 + 0.07 * j[3]))
            k += 1
    for row, (lift, count, low, high) in enumerate(((-0.52, 6, 122, 238), (-0.28, 8, 106, 254), (-0.02, 10, 84, 276), (0.24, 11, 66, 294), (0.48, 10, 56, 304), (0.70, 9, 50, 310), (0.87, 7, 45, 315), (0.97, 5, 0, 300))):
        for i in range(count):  # these lie on the back of the head like tiles: without them the skull shows from behind
            a = math.radians(low + (high - low) * (i + 0.5 * (row % 2)) / (count - 1 + 0.5))
            j = rng.uniform(-1, 1, 3)
            flat = math.sqrt(1 - lift ** 2)
            out_ = vec(math.cos(a) * flat, math.sin(a) * flat, lift)
            rise = unit(vec(0, 0, 1) - out_ * lift + vec(0, 0.10 * j[0], 0))
            out.append(feather(f"hair{k % 5}", H.h(*(c + out_ * big * 1.00)), rise + out_ * (0.12 + 0.14 * max(0, lift) + 0.06 * j[1]) + vec(-0.30, 0, 0) * max(0, lift), (0.42 + 0.10 * max(0, lift) + 0.05 * j[2]) * H.S, 0.125 * H.S, tuple(out_), k % 4 == 1, 0.74 + 0.085 * ((i * 5 + row * 3) % 4)))
            k += 1
    for i, (p, q) in enumerate((((0.02, 0.16, 0.95), (0.16, 0.66, 1.34)), ((-0.20, -0.30, 0.85), (-0.28, -0.86, 1.16)), ((0.14, -0.06, 0.98), (0.44, -0.34, 1.50)), ((-0.40, 0.12, 0.95), (-0.92, 0.26, 1.40)), ((0.20, 0.10, 0.70), (0.64, 0.34, 0.98)))):
        out.append(bolt(f"hair{i}", H.h(*p), H.h(*q), 0.0095, 30 + i, 5, 0.030))
        m = (np.array(p) * 0.45 + np.array(q) * 0.55)
        out.append(bolt(f"hair{i}", H.h(*m), H.h(*(m + np.array([0.12, -0.14 + 0.07 * i, 0.20]))), 0.006, 40 + i, 3, 0.018))
    return out


def shirt():
    s = Shape("shirt", step=0.0040)
    s.add(loft(TORSO, 0.006))
    s.add(ball((0.060, 0.070, 1.325), (0.070, 0.085, 0.075)), 0.03)
    s.add(ball((0.060, -0.070, 1.325), (0.070, 0.085, 0.075)), 0.03)
    return s


def jacket():
    s = Shape("coat", step=0.0040)
    s.add(loft(TORSO, 0.030))
    for y in (1, -1):
        s.add(ball((0.045, y * 0.105, 1.330), (0.090, 0.105, 0.100)), 0.03)
        s.add(ball((-0.060, y * 0.110, 1.36), (0.080, 0.105, 0.110)), 0.04)
        a, e, w = ARMS["l" if y > 0 else "r"]
        s.add(tube([(-0.010, y * 0.07, 1.495, 0.038), (-0.006, y * 0.150, 1.455, 0.055), (*a, 0.070)], 4), 0.02)
        s.add(tube([(*a, 0.074), (*(a + (e - a) * 0.5), 0.068), (*(e - unit(e - a) * 0.01), 0.062)], 4), 0.025)
    def front(p):
        open_ = np.interp(p[:, 2], [0.98, 1.10, 1.25, 1.38, 1.50], [0.125, 0.115, 0.088, 0.078, 0.070])
        return np.maximum(np.abs(p[:, 1]) - open_, -p[:, 0])
    s.cut((front, vec(0, -0.14, 0.90), vec(0.4, 0.14, 1.70)), 0.0)
    s.cut((lambda p: p[:, 2] - 1.075 - 0.030 * smooth(0.05, -0.12, p[:, 0]) - 0.006 * np.sin(p[:, 1] * 60), vec(-0.4, -0.5, 0.7), vec(0.4, 0.23, 1.16)), 0.0)
    s.cut(tube([(-0.014, 0, 1.44, 0.088), (-0.010, 0, 1.60, 0.088)], 1), 0.0)
    return s


def trousers():
    s = Shape("trousers", step=0.0042)
    s.add(loft([(0.85, 0.092, 0.140, -0.004), (0.93, 0.118, 0.160, -0.004), (1.01, 0.106, 0.146, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.004, y * 0.086, 0.91, 0.102), (0.010, y * 0.104, 0.73, 0.092), (0.018, y * 0.114, 0.54, 0.072), (0.002, y * 0.118, 0.42, 0.074), (-0.004, y * 0.118, 0.33, 0.066)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.0038)
    for y in (1, -1):
        boot(s, y * 0.118, 0.96, 0.370, 0.070)
    return s


def belts():
    """The belt, and the strap of the bag from his right shoulder to the left hip."""
    s = Shape("belts", step=0.0032)
    s.add(band(TORSO, 0.022, lambda a: 1.000 - 0.008 * np.cos(a), 0.021), 0.0)
    over = loft([(z, rx + 0.034, ry + 0.036, x) for z, rx, ry, x in TORSO[:-1]] + [(1.53, 0.070, 0.110, -0.014)])[0]
    p0, n = vec(0.06, -0.115, 1.47), unit((0.06, 0.60, 0.42))
    def strap(p):
        return np.maximum(np.maximum(over(p) - 0.013, -(over(p) + 0.010)), np.abs((p - p0) @ n) - 0.022)
    s.add((strap, vec(-0.22, -0.28, 0.88), vec(0.26, 0.28, 1.56)), 0.0)
    return s


def arms():
    s = Shape("arms", step=0.0025)
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        d = unit(w - e)
        s.add(tube([(*(e - d * 0.02), 0.045), (*(e + d * 0.07), 0.050), (*(e + d * 0.16), 0.038), (*w, 0.028)], 4), 0.0)
    hand(s, ARMS["r"][2], WAY["r"], (-0.25, 0.05, 1), ((0.16, 0.26, 0.25), (0.12, 0.24, 0.25), (0.18, 0.30, 0.3), (0.30, 0.40, 0.35)), (0.42, 0.14, 0.18, 0.52), 1, 1.22)
    hand(s, ARMS["l"][2], WAY["l"], (-0.10, -1, 0.05), ((0.25, 0.35, 0.3), (0.28, 0.40, 0.3), (0.34, 0.45, 0.35), (0.42, 0.5, 0.4)), (0.45, 0.16, 0.18, 0.55), 1, 1.22)
    return s


def tail():
    """The long end of the scarf; the wind never lets it down."""
    def f(u, v):
        w = (u - 0.5) * 0.150 * (1 - 0.20 * v) * (0.55 + 0.45 * smooth(0, 0.25, v))
        a = v * 8.0 + 0.4
        z = 1.535 + 0.085 * v + 0.055 * np.sin(a) * smooth(0, 0.3, v)
        notch = 0.07 * (1 - np.abs(u * 2 - 1)) * smooth(0.85, 1, v)
        return np.stack([-0.085 - 0.78 * v + notch, 0.055 + 0.050 * np.sin(a * 0.8 + 1) * v + 0.45 * w + 0.035 * np.sin(v * 12), z + w], 1)
    return f


def scarf():
    out = []
    for z, r, fat, tilt, seed in ((1.475, 0.108, 0.046, 0.030, 1), (1.532, 0.096, 0.042, -0.020, 2), (1.505, 0.120, 0.034, 0.045, 3)):
        rng = np.random.default_rng(seed)
        line = []
        for i in range(14):
            q = i / 13 * math.tau + math.pi
            line.append((-0.002 + math.cos(q) * r, math.sin(q) * r * 1.10, z - tilt * math.cos(q) + rng.uniform(-0.007, 0.007), fat * rng.uniform(0.86, 1.10)))
        v, f, t = rope(line, 7, 1, 0.80, (0, 0, 1), 0.3)
        out.append(Piece("scarf", v, f, np.array([mix(SCARF, MINT, 0.25 + 0.55 * ((i * 3) % 7) / 6) for i in range(len(f))])))
    def knot(u, v):
        w = (u - 0.5) * (0.045 + 0.075 * v)
        return np.stack([0.118 + 0.040 * np.sin(v * 2.2), 0.045 + w + 0.015 * v, 1.475 - 0.170 * v + 0.030 * np.abs(u - 0.5) * v], 1)
    out.append(cloth("scarf", knot, 3, (0, 0.5, 0.9, 1), 0.012, mix(SCARF, MINT, 0.6), SCARF, MINT, True))
    out.append(cloth("tail", tail(), 3, np.linspace(0, 1, 13), 0.009, mix(SCARF, MINT, 0.55), mix(SCARF, MINT, 0.25), MINT * 1.05, True, 0.10))
    return out


def satchel():
    """A bag full of storms."""
    out = []
    c = vec(-0.030, 0.262, 0.870)
    def block(part, at, size, colour, lean=0.0, k=0.90):
        v = [at + vec(x * size[0] * (k if z > 0 else 1), y * size[1] + lean * z * size[2], z * size[2]) for z in (-1, 1) for x, y in ((-1, -0.75), (-0.82, -1), (0.82, -1), (1, -0.75), (1, 0.75), (0.82, 1), (-0.82, 1), (-1, 0.75))]
        f = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8))[::-1], tuple(range(8, 16))]
        return Piece(part, v, f, np.array([colour * s_ for s_ in (0.85, 0.7, 0.85, 0.95, 1.0, 1.05, 1.0, 0.85, 0.6, 0.45)]))
    out.append(block("bag", c, (0.140, 0.062, 0.098), TAN * 0.85))
    for x in (-0.135, 0.135):
        out.append(block("bag", c + vec(x, 0, -0.01), (0.012, 0.066, 0.092), LEATHER * 1.2))
    def flap(u, v):
        q = np.clip(v * 2.2, 0, 1)
        y = -0.052 + 0.120 * np.minimum(v * 2.6, 1) + 0.012 * np.sin(v * 3)
        z = 0.106 + 0.010 * np.sin(q * math.pi) - 0.165 * np.maximum(0, v - 0.36) / 0.64 - 0.020 * np.sin(u * math.pi) * smooth(0.7, 1, v)
        return c + np.stack([(u - 0.5) * 0.272, y, z], 1)
    out.append(cloth("bag", flap, 5, (0, 0.38, 0.62, 0.90, 1), 0.010, LEATHER * 1.55, LEATHER, TAN, False, 0.05))
    out += buckle("bag", c + vec(0.0, 0.083, -0.030), (0, 1, 0.1), (0, 0, 1), 0.024, BRASS, 0.005)
    for x in (-0.085, 0.085):
        out.append(button("bag", c + vec(x, 0.078, -0.035), (0, 1, 0.1), 0.009, BRASS))
    for i, (x, y, lean, tall) in enumerate(((-0.075, 0.000, (-0.30, 0.20, 1), 0.125), (0.000, -0.012, (0.05, 0.05, 1), 0.165), (0.065, 0.004, (0.35, 0.25, 1), 0.120))):  # rolled letters that shine
        d = unit(lean)
        p = c + vec(x, y, 0.085)
        v, f, t = rope([(*p, 0.021), (*(p + d * tall), 0.021)], 7)
        col = np.array([rgb("#fff3c4") if q % 2 else rgb("#ffdf8c") for q in range(len(f))])
        out.append(Piece("bag", v, f, col, True))
        out.append(hoop("bag", p + d * tall * 0.62, d, 0.021, 0.005, 7, 4, rgb("#c0583a")))
        out.append(hoop("bag", p + d * tall, d, 0.013, 0.004, 7, 4, rgb("#d8a050")))
    for i, (p, q) in enumerate((((0.03, 0.0, 0.14), (0.15, 0.09, 0.27)), ((-0.06, 0.0, 0.14), (-0.19, 0.08, 0.25)), ((0.10, 0.03, 0.10), (0.21, 0.10, 0.11)))):
        out.append(bolt("bag", c + vec(*p), c + vec(*q), 0.0085, 50 + i, 4, 0.022))
    return out


def parcel():
    """It floats over his palm and wants to be delivered."""
    out = []
    w, tall = 0.118, 0.088
    e = 0.90
    def slab(half, thick, k, colour):
        v = []
        for z, s_ in ((-1, e), (-e, 1), (e, 1), (1, e)):
            v += [BOX + vec(x * half[0] * s_, y * half[1] * s_, z * thick) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [(4 * r_ + i, 4 * r_ + (i + 1) % 4, 4 * r_ + 4 + (i + 1) % 4, 4 * r_ + 4 + i) for r_ in range(3) for i in range(4)] + [(3, 2, 1, 0), (12, 13, 14, 15)]
        return Piece("parcel", v, f, np.array([colour * s_ for s_ in k]))
    shades = (0.7, 0.75, 0.8, 0.7, 0.88, 1.0, 0.94, 0.86, 1.12, 1.12, 1.12, 1.12, 0.6, 1.08)
    out.append(slab((w, w), tall, shades, rgb("#d0a468")))
    string = rgb("#6a4226")
    for half in ((w + 0.004, 0.011), (0.011, w + 0.004)):
        out.append(slab(half, tall + 0.004, (1,) * 14, string))
    for s in (1, -1):  # a bow
        o = BOX + vec(0, 0, tall + 0.006)
        v, f, t = rope([(*o, 0.006), (*(o + vec(0.020, s * 0.032, 0.026)), 0.007), (*(o + vec(0.006, s * 0.062, 0.022)), 0.007), (*(o + vec(-0.012, s * 0.040, 0.008)), 0.006), (*o, 0.005)], 4, 2)
        out.append(Piece("parcel", v, f, string * 1.35))
        v, f, t = rope([(*o, 0.006), (*(o + vec(0.045, s * 0.030, 0.006)), 0.006), (*(o + vec(0.075, s * 0.045, 0.002)), 0.003)], 4)
        out.append(Piece("parcel", v, f, string * 1.2))
    label = [BOX + vec(w + 0.002, y, z) for y, z in ((0.035, -0.055), (0.095, -0.055), (0.095, -0.015), (0.035, -0.015))]
    out.append(Piece("parcel", label + [p + vec(0.003, 0, 0) for p in label], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], CREAM))
    for i, (p, q) in enumerate((((0.11, 0.10, 0.08), (0.22, 0.17, 0.20)), ((-0.11, 0.09, 0.04), (-0.24, 0.17, 0.13)), ((0.11, -0.10, -0.05), (0.22, -0.19, -0.10)), ((-0.10, -0.11, 0.08), (-0.17, -0.22, 0.20)), ((0.02, 0.12, -0.07), (-0.04, 0.24, -0.13)))):
        out.append(bolt("parcel", BOX + vec(*p), BOX + vec(*q), 0.0095, 60 + i, 4, 0.024))
    return out


def sleeves():
    """Rolled up over the elbow; small feathers grow on the forearms."""
    out = []
    for name in ("l", "r"):
        s = 1 if name == "l" else -1
        a, e, w = ARMS[name]
        d, d2 = unit(e - a), unit(w - e)
        top = e - d * 0.050
        v, f, t = rope([(*top, 0.068), (*(top + d * 0.010), 0.079), (*(top + d * 0.058), 0.082), (*(top + d * 0.068), 0.070), (*(top + d * 0.040), 0.046)], 9)
        out.append(Piece("arm_" + name, v, f, np.where((t > 0.7)[:, None], RUST, BRIGHT * 0.92) * np.ones((len(f), 1))))
        out.append(hoop("arm_" + name, top + d * 0.036, d, 0.078, 0.007, 9, 4, ORANGE * 0.9))
        out_ = unit(vec(-0.55, s, 0.15) - d2 * float(vec(-0.55, s, 0.15) @ d2))
        for i in range(5):
            t = 0.055 + 0.034 * i
            side = unit(out_ + np.cross(d2, out_) * 0.35 * (-1) ** i)
            out.append(feather("fore_" + name, e + d2 * t + side * 0.030, side * 0.75 - d2 * 0.80, 0.140 - 0.012 * i, 0.019, side, i % 2 == 1, 1.05))
    return out


def lapel(s_, body):
    zs, ins, wide = (1.10, 1.25, 1.38, 1.47), (0.115, 0.088, 0.078, 0.070), (0.006, 0.050, 0.082, 0.050)
    def f(u, v):
        z = 1.465 - 0.300 * v
        y = np.interp(z, zs, ins) - 0.002 + np.interp(z, zs, wide) * u
        return np.stack([body.front(y * s_, z, start=0.35) + 0.008 + 0.010 * np.sin(u * 2.6), y * s_, z + 0.030 * u * (1 - v)], 1)
    return f


def parts():
    skin, body, bare, legs = head(), jacket(), arms(), trousers()
    front = H.front(skin)
    shapes = [(skin, 1800, True), (scalp(), 200, True), (shirt(), 480, True), (body, 1100, False), (legs, 460, True), (boots(), 760, True), (belts(), 520, False), (bare, 1800, False)]
    made = skin.teeth + H.eyes([(85, 48, "#0e3a34", False), (48, 30, "#18b892", True), (30, 12, "#6affd8", True), (12, 0, "#f0fffa", True)], spark=False)
    made += H.lashes(front, "#16141c", 1.0)
    made += H.line(front, [(0.030, 0.052, 0.012), (0.070, 0.082, 0.024), (0.145, 0.140, 0.024), (0.215, 0.180, 0.016), (0.290, 0.196, 0.003)], "#f2f0f6", 0.7, 4, 0.006)
    up, lo = skin.edges(np.linspace(-0.138, 0.138, 9))
    for line, r in ((up + 0.006, 0.0075), (lo - 0.007, 0.0095)):
        made += H.line(front, [(y, z, r * (1 - 0.6 * (abs(y) / 0.138) ** 3)) for y, z in zip(np.linspace(-0.138, 0.138, 9), line)], "#36323e", 0.8, 4, 0.0, both=False)
    for s in (1, -1):
        made.append(ear("eyes", H.h(-0.030, s * 0.285, 0.010), H.h(-0.300, s * 0.640, 0.330), (0.75, s * 0.7, -0.1), 0.085 * H.S, mix(SKIN, PALE, 0.45), rgb("#8a5a5e"), 0.012))
    made += crest() + scarf() + satchel() + parcel() + sleeves()
    jacket_ = ORANGE * 1.25
    for s in (1, -1):
        made.append(cloth("trim", lapel(s, body), 3, (0, 0.2, 0.5, 0.8, 1), 0.012, mix(ORANGE, BRIGHT, 0.55), RUST, BRIGHT, s > 0))
        for z in (1.275, 1.205, 1.135):  # toggles on leather loops
            y = s * (float(np.interp(z, (1.10, 1.25, 1.38), (0.115, 0.088, 0.078))) + 0.032)
            x = float(body.front(y, z, start=0.35)[0])
            v, f, _ = rope([(x - 0.004, y - s * 0.030, z + 0.004, 0.0075), (x + 0.004, y, z, 0.0085), (x - 0.006, y + s * 0.030, z - 0.004, 0.0075)], 4)
            made.append(Piece("trim", v, f, LEATHER * 1.4))
            v, f, _ = rope([(x + 0.010, y - s * 0.006, z + 0.018, 0.0075), (x + 0.012, y, z, 0.0105), (x + 0.010, y + s * 0.006, z - 0.018, 0.0075)], 5)
            made.append(Piece("trim", v, f, rgb("#e0b070")))
        y = s * 0.118
        for i in range(4):  # wraps around the boots
            z = 0.155 + 0.052 * i
            made.append(hoop("wraps", (-0.006, y, z), (0.16 * (-1) ** i, 0.10, 1), 0.0595 + 0.0032 * i, 0.0105, 9, 4, mix(LEATHER, TAN, 0.9 + 0.25 * (i % 2)), squash=1.7))
        v, f, t = rope([(-0.006, y, 0.335, 0.070), (-0.006, y, 0.342, 0.084), (-0.006, y, 0.392, 0.088), (-0.006, y, 0.400, 0.077), (-0.006, y, 0.37, 0.055)], 9)
        made.append(Piece("wraps", v, f, np.where((t > 0.7)[:, None], LEATHER * 0.6, TAN * 0.95) * np.ones((len(f), 1))))
        made.append(bolt("wraps", (0.17, y + s * 0.06, 0.03), (-0.02, y + s * 0.14, 0.24), 0.0085, 70 + s, 5, 0.030))
        made.append(bolt("wraps", (-0.07, y + s * 0.04, 0.03), (-0.17, y + s * 0.07, 0.17), 0.0075, 74 + s, 4, 0.024))
    made += buckle("trim", (0.134, 0, 0.992), (1, 0, 0), (0, 0, 1), 0.030, BRASS, 0.0065)
    made += buckle("trim", (0.166, -0.022, 1.300), (1, 0, 0.1), (0.1, 0.57, -0.82), 0.026, BRASS, 0.0055)
    flat = lambda points: [H.h(0, *q)[1:] for q in points]
    marks = crack(skin, 0.4, flat(((0.235, -0.030), (0.205, -0.110), (0.212, -0.200))), 2, 0.003, 0.012) + crack(skin, 0.4, flat(((-0.120, 0.300), (-0.085, 0.225), (-0.110, 0.165))), 5, 0.003, 0.012)
    burns = crack(legs, 0.4, [(0.125, 0.86), (0.085, 0.80), (0.120, 0.72), (0.100, 0.64)], 6, 0.006, 0.030) + crack(legs, 0.4, [(-0.090, 0.78), (-0.130, 0.71), (-0.100, 0.63), (-0.125, 0.56)], 7, 0.006, 0.030)
    veins = []
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        veins += wrap(bare, e + unit(w - e) * 0.05, w, 0.055, (0.8, 2.6, 4.6), 9 if name == "l" else 10, 2)
    def last(near):
        return light("skin", marks, near, 0.0038, EMBER) + light("trousers", burns, near, 0.0050, EMBER) + light("arms", veins, near, 0.0038, EMBER)
    return shapes, made, last, []


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms"):
        c = shade(SKIN, PALE, n, 0.5, 0.5, -0.5, 0.85)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            on = q[0] > 0.1
            socket = on & (a > 0.045) & (a < 0.225) & (q[2] > -0.045) & (q[2] < 0.072)
            c[socket] = mix(c[socket], rgb("#24222e"), 0.55)
            up, lo = EDGES(q[1])
            mouth = on & (q[2] < up) & (q[2] > lo) & (a < 0.138)
            c[mouth] = rgb("#30141c")
        return c
    if part == "hair":
        return shade(rgb("#a8a4b6"), rgb("#f0eef6"), n)
    if part == "shirt":
        return shade(SHIRT, CREAM, n, 0.5, 0.5)
    if part == "trousers":
        return shade(rgb("#221f28"), rgb("#4e4a58"), n)
    if part == "belts":
        return shade(LEATHER * 1.05, TAN * 0.95, n)
    if part == "coat":
        return shade(ORANGE * 0.95, BRIGHT * 0.95, n, 0.75, 0.25, -0.35, 1.1)
    c = shade(LEATHER, TAN, n)
    c[z < 0.024] = rgb("#1a110d")
    return c


def EDGES(y):
    return grin(H, _plain(), 0.138, -0.205, -0.325, 0.022, 8)[1](y)


def _plain():
    return Shape("").add(ball(H.h(0.1, 0, -0.2), 0.1))


def skeleton():
    joints, parents = bones(ARMS, 0.97, (-0.006, 0, 1.49), (0, 0.090, 0.90), (0.016, 0.114, 0.525), {"cloth_bs": (-0.10, 0.05, 1.53)})
    for i in range(5):
        joints[f"hair_{i}"], parents[f"hair_{i}"] = H.h(-0.14, 0, 0.30), "head"
    joints["float_parcel"], parents["float_parcel"] = tuple(map(float, BOX)), "fore_r"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes", "teeth"):
        return {"head": one}
    if part[:4] == "hair":
        return {"hair_" + part[4]: one}
    if part == "skin":
        w = smooth(1.45, 1.55, z)
        return {"head": w, "body": 1 - w}
    if part == "parcel":
        return {"float_parcel": one}
    if part == "tail":
        w = smooth(0.0, 0.12, -0.085 - x)
        return {"cloth_bs": w, "body": 1 - w}
    if part == "arms":
        return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
    if part[:4] in ("arm_", "fore"):
        return {part: one}
    if part == "coat":
        return limb_weights(p, ARMS, TORSO, 0.030, 0.066)
    if part in ("trousers", "boots", "wraps"):
        return leg_weights(p, 0.86, 0.525, hard=part != "trousers")
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.20) & (q[2] > 0.05) | (q[2] > 0.44) | (z < 1.46)
    if part == "trousers":
        return (z < 0.36) | (z > 0.995)
    if part == "shirt":
        return (x < -0.02) & (z > 1.13) | (np.abs(y) > 0.16) & (z > 1.13) | (z < 0.965)
    return np.zeros(len(p), bool)
