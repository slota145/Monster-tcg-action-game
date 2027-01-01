"""Perlok in clean planes: a great crab under a shell of fitted plates, with a crest of pearls. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Piece, armour, button, dome, hoop, orb, shade, stone, strand
from sculpt import F, Shape, ball, frame, mix, rgb, smooth, spline, tube, unit, vec

HELD = {}
NAVY, BLUE, SKY, FOAM = rgb("#1c2f58"), rgb("#2f62a8"), rgb("#6ea6e4"), rgb("#4a9cc0")
RED, CORAL, PINK = rgb("#6e2a34"), rgb("#cf5d54"), rgb("#f59a8c")
CREAM, SAND = rgb("#f2c898"), rgb("#a8664e")
IVORY, GREY = rgb("#fffaf2"), rgb("#a4acc2")
UP = vec(0, 0, 1)
TEETH = []
SHELL, SIZE3 = vec(-0.190, 0, 0.700), vec(0.740, 0.870, 0.560)
FACE, FSIZE = vec(0.300, 0, 0.560), vec(0.560, 0.640, 0.330)


def pitch(degrees):
    """Turns the front (+X) up."""
    a = math.radians(degrees)
    return np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]], F)


TILT, NOD = pitch(21), pitch(10)
# name: side, shoulder, elbow, wrist, the way it points, the side on which it opens, size
CLAWS = {"claw_l": (1, vec(0.34, 0.52, 0.52), vec(0.62, 0.98, 0.56), vec(0.90, 1.02, 0.50), unit((0.97, -0.10, -0.02)), unit((0.06, 0.96, 0.22)), 1.0),
         "claw_r": (-1, vec(0.34, -0.52, 0.54), vec(0.52, -1.00, 0.60), vec(0.64, -1.10, 0.84), unit((0.36, 0.06, 0.93)), unit((0.55, 0.78, -0.26)), 1.10)}


def both():
    return (("l", 1), ("r", -1))


def under():
    """The dark inside of the shell, and the face."""
    s = Shape("under", step=0.0075)
    s.add(ball(SHELL, SIZE3 * vec(0.985, 0.985, 0.985), TILT.T))
    s.cut((lambda p: ((p - SHELL) @ TILT)[:, 2] + 0.03, SHELL - 1.2, SHELL + 1.2), 0.01)
    s.add(ball(FACE, FSIZE * 0.985, NOD.T), 0.0)
    return s


def claws():
    """Each claw: a faceted palm of stone and two pincers."""
    palm, white = Shape("palms", step=0.0055), Shape("pincers", step=0.0050)
    for s, _, _, w, d, o, k in CLAWS.values():
        n = np.cross(d, o)
        c = w + d * 0.245 * k
        palm.add(ball(c - d * 0.02 * k, (0.265 * k, 0.215 * k, 0.190 * k), (d, o, n)))
        palm.add(tube([(*(w - d * 0.02), 0.105 * k), (*(w + d * 0.10 * k), 0.165 * k)], 1), 0.05)
        palm.add(ball(c + d * 0.13 * k + o * 0.105 * k, (0.130 * k, 0.115 * k, 0.130 * k), (d, o, n)), 0.05)
        palm.add(ball(c + d * 0.11 * k - o * 0.120 * k, (0.120 * k, 0.095 * k, 0.115 * k), (d, o, n)), 0.05)
        palm.add(tube([(*(c - d * 0.20 * k - o * 0.13 * k), 0.040), (*(c - o * 0.205 * k), 0.046), (*(c + d * 0.16 * k - o * 0.190 * k), 0.034)], 3), 0.03)
        for side, fat, long in ((1, 0.118, 0.47), (-1, 0.094, 0.38)):
            r = c + d * 0.165 * k + o * side * 0.118 * k
            line = [(*(r - d * 0.05 * k), fat * 0.9 * k), (*(r + d * long * 0.25 * k + o * side * 0.060 * k), fat * k), (*(r + d * long * 0.58 * k + o * side * 0.066 * k), fat * 0.78 * k), (*(r + d * long * 0.86 * k + o * side * 0.008 * k), fat * 0.44 * k), (*(r + d * long * 1.05 * k - o * side * 0.070 * k), 0.008)]
            white.add(tube(line, 4, 0.82, n))
            fine = spline(line, 4)
            for j, big in ((6, 0.058), (9, 0.050), (12, 0.036)):  # teeth on the inside
                p = fine[j, :3] - o * side * fine[j, 3] * 0.62
                TEETH.append(strand("claw_l" if s > 0 else "claw_r", [(*p, big * k), (*(p - o * side * big * 0.75 * k), big * 0.62 * k), (*(p - o * side * big * 1.45 * k + d * 0.018), 0.003)], [GREY * 1.15, IVORY * 0.95, IVORY], 5, 0.85, tuple(n)))
    return palm, white


def limb(part, a, b, r, looks, side, k=1.0):
    """One link of armour: a narrow joint, a wide collar, a waist."""
    a, b = vec(*a), vec(*b)
    d = b - a
    return strand(part, [(*(a + d * t), r * q) for t, q in ((0.0, 0.62), (0.10, 0.98), (0.45, 0.90), (0.84, 1.14), (0.97, 0.86), (1.0, 0.50))], looks, 7, 0.90, side, k)


def arms():
    out = []
    looks = [mix(RED, CORAL, 0.55), CORAL, PINK]
    for part, (s, a, e, w, d, o, k) in CLAWS.items():
        m = a + (e - a) * 0.52
        out += [stone(part, a, (0.125,) * 3, RED, 3), limb(part, a, m, 0.128, looks, (0.2, 0, 1)), limb(part, m, e, 0.142, looks, (0.2, 0, 1), 1.05)]
        out += [stone(part, e, (0.118,) * 3, RED * 1.1, 4), limb(part, e, w + d * 0.01, 0.140, looks, (0.3, 0.1, 1), 1.02)]
        n = np.cross(d, o)
        c = w + d * 0.245 * k
        for i, (x, y, z) in enumerate(((-0.10, 0.10, 1), (0.04, -0.08, 1), (0.12, 0.12, 1), (-0.10, 0.10, -1), (0.04, -0.08, -1), (0.12, 0.12, -1))):  # studs
            q = math.sqrt(max(0.05, 1 - (x / 0.265) ** 2 - (y / 0.215) ** 2)) * 0.190 * z
            p = c + (d * x + o * y + n * q) * k
            out.append(strand(part, [(*(p - n * z * 0.02), 0.036), (*(p + n * z * 0.018), 0.030), (*(p + n * z * 0.046), 0.006)], [BLUE, SKY, mix(SKY, IVORY, 0.5)], 6, 1.0, tuple(d)))
        for x in (-0.10, 0.02, 0.13):  # thorns on the back of the claw
            p = c + (d * x - o * 0.215 * math.sqrt(1 - (x / 0.30) ** 2)) * k
            out.append(strand(part, [(*(p + o * 0.02), 0.044), (*(p - o * 0.030), 0.034), (*(p - o * 0.085 + d * 0.025), 0.003)], [BLUE, SKY, mix(SKY, IVORY, 0.6)], 5, 0.8, tuple(n)))
        out.append(hoop(part, w + d * 0.015, d, 0.128 * k, 0.028, 9, 4, NAVY * 1.3))
    return out


def feet():
    out = []
    for i in range(3):
        for name, s in both():
            part = f"leg_{i}_{name}"
            x, back = 0.14 - i * 0.31, 0.12 - i * 0.16
            p = [vec(x, s * 0.52, 0.47), vec(x + back * 0.25, s * 0.80, 0.60), vec(x + back * 0.7, s * 1.08, 0.66), vec(x + back * 1.15, s * 1.30, 0.36), vec(x + back * 1.35, s * 1.36, 0.0)]
            looks = [mix(RED, CORAL, 0.5), CORAL, PINK]
            side = (1, 0, 0.1)
            out.append(stone(part, p[0], (0.10,) * 3, RED, 5 + i))
            for a, b, r, k in ((p[0], p[1], 0.094, 0.94), (p[1], p[2], 0.098, 1.0), (p[2], p[3], 0.086, 1.04)):
                out.append(limb(part, a, b, r, looks, side, k))
            for q, r in ((p[1], 0.070), (p[2], 0.072), (p[3], 0.056)):
                out.append(stone(part, q, (r,) * 3, RED * 1.15, 6))
            a, b = p[3], p[4]
            out.append(strand(part, [(*(a + (b - a) * t), r) for t, r in ((0, 0.046), (0.10, 0.074), (0.45, 0.060), (0.80, 0.032), (1.0, 0.004))], [CORAL, PINK, CORAL, RED], 6, 0.85, side))
    return out


def shell():
    """Rows of fitted plates and a broken rim."""
    rng = np.random.default_rng(11)
    seeds, tones = [], []
    for k, (up, n) in enumerate(((7, 17), (28, 14), (49, 10), (69, 6), (90, 1))):
        for i in range(n):
            a, e = (i + 0.5 * (k % 2) + 0.13 * rng.uniform(-1, 1)) / n * math.tau, math.radians(min(90, up + 2.5 * rng.uniform(-1, 1)))
            seeds.append((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            base = (mix(BLUE, SKY, 0.16), BLUE * 1.06, mix(BLUE, SKY, 0.34), mix(BLUE, FOAM, 0.38))[int(rng.integers(0, 4))]
            tones.append(base * (0.92 + 0.035 * k))
    low = [(math.cos(i / 17 * math.tau), math.sin(i / 17 * math.tau), -0.27) for i in range(17)]
    out = armour("shell", SHELL, SIZE3 * 1.01, seeds + low, 0.040, tones, 0.968, TILT, 17)
    n = 34  # the rim: every second corner stands out
    v, f, c = [], [], []
    for i in range(n):
        a = i / n * math.tau
        o = vec(math.cos(a), math.sin(a), 0)
        far = (1.20 if i % 2 == 0 else 1.10) + 0.02 * math.sin(i * 1.7)
        for r, z in ((1.00, 0.055), (1.10, 0.045), (far, -0.055 - 0.02 * (i % 2 == 0)), (far - 0.03, -0.095), (0.96, -0.055)):
            v.append(o * SIZE3 * r + UP * z)
    for i in range(n):
        j = (i + 1) % n
        for k in range(5):
            m = (k + 1) % 5
            f.append((i * 5 + k, j * 5 + k, j * 5 + m, i * 5 + m))
            c.append((SKY * 0.95, BLUE * (1.12 if i % 2 else 1.0), SKY * 1.02, NAVY * 0.7, NAVY)[k])
    out.append(Piece("shell", np.array(v, F) @ TILT.T + SHELL, f, np.array(c)))
    return out


def face():
    """Plates of the face: coral above, cream below."""
    seeds, tones = [], []
    for up, angles in ((58, (-60, 0, 60)), (28, (-76, -46, -16, 16, 46, 76)), (-4, (-88, -62, -36, -12, 12, 36, 62, 88)), (-34, (-72, -42, -14, 14, 42, 72)), (-60, (-50, 0, 50))):
        for a in angles:
            e, q = math.radians(up), math.radians(a)
            seeds.append((math.cos(q) * math.cos(e), math.sin(q) * math.cos(e), math.sin(e)))
            tones.append((mix(CORAL, PINK, 0.35 + 0.006 * up) if up > 0 else CORAL if up > -20 else CREAM * (0.96 if up > -50 else 0.84)) * (1.0 + 0.03 * math.cos(a)))
    edge = [(math.cos(math.radians(q)) * 0.9, s * 1.0, z) for s in (1, -1) for q, z in ((112, 0.5), (112, 0.0), (112, -0.5))]
    return armour("face", FACE, FSIZE * 1.005, seeds + edge, 0.030, tones, 0.962, NOD, 6)


def eyes():
    out = []
    for name, s in both():
        root, neck, top = vec(0.700, s * 0.215, 0.760), vec(0.775, s * 0.232, 0.870), vec(0.800, s * 0.245, 0.960)
        out.append(strand("eyes", [(*root, 0.088), (*(root + (neck - root) * 0.5), 0.066), (*neck, 0.058), (*top, 0.086), (*(top + UP * 0.03), 0.080)], [CORAL, CORAL, PINK], 7, 1.0, (1, 0, 0)))
        c = vec(0.800, s * 0.250, 1.060)
        out.append(stone("eyes", c - vec(0.030, 0, 0), (0.088, 0.098, 0.136), mix(RED, CORAL, 0.6), 9, None, False, 0.04))
        o = unit((1, s * 0.20, 0.12))
        out.append(dome("eyes", c + o * 0.012, tuple(o), (0, 0, 1), 0.090, 0.128, 0.080, [(95, rgb("#0c5c70")), (74, rgb("#12b4c4")), (50, rgb("#3ae6ea")), (15, rgb("#b8fffa")), (0, rgb("#f0ffff"))], True, 10))
        out.append(button("eyes", c + o * 0.090 + vec(0, -0.022, 0.052), o, 0.017, rgb("#ffffff"), 0.004, 6, True))
        # a heavy lid: this one has seen many tides
        out.append(strand("eyes", [(*(c + vec(0.055, -s * 0.100, 0.052)), 0.022), (*(c + vec(0.072, -s * 0.045, 0.096)), 0.038), (*(c + vec(0.055, s * 0.040, 0.130)), 0.042), (*(c + vec(0.010, s * 0.105, 0.120)), 0.022)], [CORAL, PINK, CORAL], 5, 0.7, (1, 0, 1)))
    return out


def pearls():
    """From over the eyes to the back."""
    out = []
    low, mid_, top = rgb("#9a7ca6"), rgb("#dcc4c6"), rgb("#f8eede")
    for i, r in enumerate((0.070, 0.108, 0.150, 0.118, 0.142, 0.100, 0.116, 0.084, 0.068, 0.050)):
        e = math.radians(28 + 124 * i / 9)
        y = 0.20 * math.sin(i / 9 * 5.2)
        p = vec(math.cos(e), y, math.sin(e))
        p = p / np.linalg.norm(p) * SIZE3
        n = unit(p / SIZE3 ** 2)
        out.append(orb("shell", TILT @ (p + n * (0.035 + r * 0.62)) + SHELL, r, low, mid_, top, 14, 9))
        out.append(hoop("shell", TILT @ (p + n * 0.045) + SHELL, TILT @ n, r * 0.66, 0.016 + r * 0.10, 10, 4, mix(BLUE, SKY, 0.65)))
    for i, (a, up, r) in enumerate(((62, 30, 0.046), (80, 46, 0.036), (-58, 40, 0.042), (-84, 28, 0.032), (118, 34, 0.040), (-126, 44, 0.036))):  # lost ones
        q, e = math.radians(a), math.radians(up)
        p = vec(math.cos(q) * math.cos(e), math.sin(q) * math.cos(e), math.sin(e)) * SIZE3
        out.append(orb("shell", TILT @ (p + unit(p / SIZE3 ** 2) * (0.030 + r * 0.6)) + SHELL, r, low, mid_, top, 9, 5))
    return out


def parts():
    palm, white = claws()
    return [(under(), 420, True), (palm, 300, False), (white, 460, False)], arms() + feet() + shell() + face() + eyes() + pearls() + TEETH, lambda near: [], []


def colour(part, p, n):
    if part == "palms":
        return shade(BLUE * 0.72, SKY, n, 0.65, 0.35, -0.6, 0.95)
    if part == "pincers":
        c = shade(GREY, IVORY, n, 0.6, 0.4, -0.7, 0.55)
        for s, _, _, w, d, o, k in CLAWS.values():  # blue where they leave the palm
            t = (p - w) @ d
            m = (np.linalg.norm(p - w - d * 0.4, axis=1) < 0.75) & (t < 0.475 * k)
            c[m] = mix(c[m], SKY, 0.35)
        return c
    q = (p - SHELL) @ TILT
    return np.where((q[:, 2] > -0.10)[:, None] & (np.abs(((q / SIZE3) ** 2).sum(1) - 0.97) < 0.06)[:, None], NAVY * 0.75, RED * 0.8)


def skeleton():
    joints, parents = {"body": (0, 0, 0.5), "head": (0.70, 0, 0.76)}, {"head": "body"}
    for part, (_, a, *_more) in CLAWS.items():
        joints[part], parents[part] = tuple(map(float, a)), "body"
    for i in range(3):
        for name, s in both():
            joints[f"leg_{i}_{name}"] = (0.14 - i * 0.31, s * 0.54, 0.47)
    return joints, parents


def weights(part, p):
    one = np.ones(len(p), F)
    if part == "eyes":
        return {"head": one}
    if part[:4] in ("leg_", "claw"):
        return {part: one}
    if part in ("palms", "pincers"):
        return {"claw_l": 1.0 * (p[:, 1] > 0), "claw_r": 1.0 * (p[:, 1] <= 0)}
    return {"body": one}


def unseen(part, p):
    return np.zeros(len(p), bool)
