"""Rootusk in clean planes: a wild boar of mud and roots, a marsh on its back and a frog that does not mind. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import button, coat_of, dome, ear, feather, gash, seat, shade, strand, tuft
from sculpt import F, Shape, ball, box, mix, noise, rgb, smooth, spline, tube, unit, vec

HELD = {}
MUD, WET, CLAY = rgb("#3a2619"), rgb("#7a5337"), rgb("#a67850")
ROOT, PALE = rgb("#6e4c30"), rgb("#c29a66")
MOSS, LEAF, LIME, REED = rgb("#456a26"), rgb("#7aae3c"), rgb("#b4d85c"), rgb("#c0ac58")
WATER = [rgb("#0f8f8a"), rgb("#22d8cc"), rgb("#a8fff2"), rgb("#22d8cc"), rgb("#0f8f8a")]
HAIR = [MUD * 0.9, MUD * 1.25, WET]
UP = vec(0, 0, 1)


def both():
    return (("l", 1), ("r", -1))


def hide():
    """A mountain of withers, a low rump."""
    s = Shape("hide", step=0.0085)
    s.add(ball((0.26, 0, 1.14), (0.50, 0.430, 0.520)))
    s.add(ball((-0.14, 0, 1.02), (0.55, 0.425, 0.430)), 0.14)
    s.add(ball((-0.64, 0, 0.94), (0.38, 0.350, 0.370)), 0.14)
    s.add(ball((0.56, 0, 1.06), (0.27, 0.320, 0.370)), 0.12)
    for _, y in both():
        s.add(ball((0.36, y * 0.250, 1.02), (0.270, 0.220, 0.330)), 0.08)
        s.add(ball((-0.62, y * 0.200, 0.92), (0.270, 0.190, 0.280)), 0.07)
    return s


def legs():
    s = Shape("legs", step=0.0065)
    for _, y in both():
        a, b = y * 0.380, y * 0.347
        s.add(ball((0.39, y * 0.335, 0.890), (0.190, 0.140, 0.250)))
        s.add(tube([(0.40, a, 0.80, 0.160), (0.420, a, 0.64, 0.128), (0.440, a, 0.50, 0.098)], 4), 0.05)
        s.add(tube([(0.445, a, 0.53, 0.108), (0.475, a, 0.44, 0.110), (0.480, a, 0.27, 0.080), (0.480, a, 0.14, 0.094)], 4), 0.02)
        s.add(ball((-0.64, y * 0.305, 0.860), (0.210, 0.130, 0.240)))
        s.add(tube([(-0.62, b, 0.76, 0.155), (-0.580, b, 0.62, 0.120), (-0.590, b, 0.52, 0.088)], 4), 0.05)
        s.add(tube([(-0.580, b, 0.55, 0.094), (-0.650, b, 0.43, 0.092), (-0.710, b, 0.28, 0.068), (-0.680, b, 0.14, 0.082)], 4), 0.02)
    return s


def hooves():
    s = Shape("hooves", step=0.0050)
    for _, y in both():
        for x, w in ((0.500, y * 0.380), (-0.655, y * 0.347)):
            for q in (1, -1):
                s.add(tube([(x - 0.020, w + q * 0.040, 0.130, 0.056), (x + 0.020, w + q * 0.050, 0.065, 0.060), (x + 0.085, w + q * 0.046, 0.035, 0.040)], 3), 0.0)
                s.add(tube([(x - 0.095, w + q * 0.046, 0.150, 0.026), (x - 0.115, w + q * 0.050, 0.095, 0.016)], 1), 0.0)
    s.cut(box((0, 0, -0.05), (1.4, 0.8, 0.05)), 0.0)
    return s


def head():
    """Low and heavy; the brow does all the talking."""
    s = Shape("head", step=0.0062)
    s.add(ball((0.98, 0, 1.030), (0.360, 0.310, 0.350)))
    s.add(ball((0.90, 0, 0.920), (0.330, 0.300, 0.300)), 0.08)
    s.add(tube([(1.08, 0, 1.000, 0.260), (1.30, 0, 0.890, 0.195), (1.46, 0, 0.808, 0.160), (1.530, 0, 0.775, 0.150)], 4), 0.07)
    s.add(tube([(1.02, 0, 0.740, 0.190), (1.28, 0, 0.650, 0.125), (1.480, 0, 0.598, 0.070)], 3, 0.8, (0, 0, 1)), 0.035)
    s.add(tube([(1.12, 0, 1.240, 0.060), (1.30, 0, 1.090, 0.050), (1.48, 0, 0.970, 0.040)], 3), 0.05)
    for _, y in both():
        s.add(tube([(1.385, y * 0.055, 1.020, 0.040), (1.270, y * 0.165, 1.120, 0.062), (1.110, y * 0.265, 1.190, 0.060)], 4), 0.030)  # brows
        s.add(tube([(1.420, y * 0.130, 0.850, 0.045), (1.240, y * 0.235, 0.900, 0.070), (1.040, y * 0.290, 0.920, 0.080)], 4), 0.045)  # cheeks
        s.add(ball((1.330, y * 0.165, 0.735), (0.140, 0.085, 0.090)), 0.04)  # where the tusks grow
        s.cut(ball((1.245, y * 0.232, 1.030), (0.098, 0.064, 0.056)), 0.012)
        for i in range(3):  # a wrinkled nose
            x, z = 1.400 + 0.060 * i, 0.965 - 0.032 * i
            s.add(tube([(x + 0.015, 0, z + 0.012, 0.020), (x - 0.010, y * 0.080, z - 0.016, 0.021), (x - 0.045, y * 0.135, z - 0.080, 0.014)], 3), 0.012)
    return s


def snout():
    s = Shape("snout", step=0.0055)
    d, n = unit((0.93, 0, -0.36)), unit((0.36, 0, 0.93))
    c = vec(1.655, 0, 0.728)
    s.add(tube([(*(c - d * 0.060), 0.168), (*(c - d * 0.005), 0.186)], 1, 0.84, tuple(n)))
    s.cut((lambda p: -((p - c) @ d - 0.045), c - 0.4, c + 0.5), 0.012)
    for _, y in both():
        s.cut(ball(c + d * 0.060 + vec(0, y * 0.072, 0) + n * 0.010, (0.070, 0.034, 0.050), (d, (0, 1, 0), n)), 0.008)
    return s


def frog():
    s = Shape("frog", step=0.0042)
    f = FROG
    s.add(ball(f + vec(-0.02, 0, 0.085), (0.145, 0.108, 0.088), ((0.90, 0, 0.44), (0, 1, 0), (-0.44, 0, 0.90))))
    s.add(ball(f + vec(0.095, 0, 0.145), (0.100, 0.104, 0.062)), 0.03)
    for _, y in both():
        s.add(ball(f + vec(0.100, y * 0.062, 0.200), (0.042, 0.037, 0.040)), 0.012)
        s.add(tube([(*(f + vec(-0.09, y * 0.070, 0.045)), 0.050), (*(f + vec(0.015, y * 0.150, 0.075)), 0.040), (*(f + vec(-0.080, y * 0.150, 0.012)), 0.024), (*(f + vec(0.040, y * 0.190, 0.000)), 0.018)], 3), 0.010)
        s.add(tube([(*(f + vec(0.070, y * 0.085, 0.085)), 0.030), (*(f + vec(0.100, y * 0.125, 0.030)), 0.022), (*(f + vec(0.150, y * 0.135, -0.004)), 0.020)], 3), 0.010)
    return s


def roots(skin):
    """Thick roots from the withers down the shoulders and ribs; they melt where they branch."""
    s = Shape("roots", step=0.0070)
    ways = []
    for _, y in both():
        for way, fat in ((((0.16, 0.06, 1.70), (0.30, 0.24, 1.56), (0.42, 0.42, 1.36), (0.46, 0.50, 1.10), (0.36, 0.50, 0.86), (0.44, 0.48, 0.70)), 0.078), (((0.04, 0.05, 1.66), (0.08, 0.26, 1.50), (0.10, 0.44, 1.26), (0.02, 0.50, 1.02), (0.08, 0.46, 0.80)), 0.070),
                (((0.30, 0.24, 1.56), (0.54, 0.30, 1.40), (0.66, 0.38, 1.20), (0.64, 0.40, 0.98)), 0.052), (((0.08, 0.26, 1.50), (-0.16, 0.34, 1.36), (-0.36, 0.44, 1.14), (-0.46, 0.44, 0.92), (-0.42, 0.40, 0.76)), 0.056),
                (((-0.06, 0.06, 1.52), (-0.34, 0.20, 1.40), (-0.60, 0.30, 1.22), (-0.80, 0.36, 1.00), (-0.80, 0.34, 0.80)), 0.052), (((0.02, 0.50, 1.02), (-0.14, 0.48, 0.92), (-0.20, 0.42, 0.76)), 0.040), (((0.46, 0.50, 1.10), (0.60, 0.46, 1.00), (0.66, 0.40, 0.84)), 0.040), (((0.10, 0.44, 1.26), (0.26, 0.48, 1.14), (0.24, 0.50, 0.96)), 0.040)):
            line = []
            for i, (x, a, z) in enumerate(way):
                p, n = seat(skin, (x, y * a, z))
                r = fat * (1 - 0.72 * i / (len(way) - 1))
                line.append((*(p + n * r * 0.15), r))
            fine = spline(line, 4)
            s.add(tube(fine, 1), 0.022)
            ways.append(line)
    return s, ways


def moss(skin):
    s = Shape("moss", step=0.0085)
    for x, y, r in ((-0.74, 0.02, 0.19), (-0.50, -0.08, 0.22), (-0.24, 0.10, 0.25), (0.02, -0.08, 0.28), (0.26, 0.08, 0.28), (0.46, -0.05, 0.22), (-0.44, 0.22, 0.14), (-0.10, -0.26, 0.17), (0.22, -0.27, 0.16), (0.10, 0.25, 0.15), (-0.72, -0.18, 0.12), (0.52, 0.16, 0.14)):
        p, n = seat(skin, (x, y, 1.9 if x > -0.3 else 1.5))
        a = unit(np.cross(n, vec(0, 1, 0)))
        s.add(ball(p + n * 0.005, (r * 1.15, r, r * 0.34), (a, np.cross(n, a), n)), 0.035)
    return s


SKIN = hide()
FROG = seat(SKIN, (0.62, 0.20, 1.75))[0] + vec(-0.03, 0.0, 0.020)


def marsh(ground):
    """Three tufts that sway by themselves: blades, ferns, bulrushes and flowers."""
    out = []
    rng = np.random.default_rng(9)
    def top(x, y):
        return float(seat(ground, (x, y, 1.8 if x > -0.2 else 1.55))[0][2])
    for i, (x, tall) in enumerate(((-0.40, 0.56), (-0.02, 0.80), (0.34, 0.82))):
        part = f"tail_{i + 1}"
        for k in range(22):
            a, far = k * 2.4, 0.03 + 0.25 * (k / 22)
            px, py = x + math.cos(a) * far * 0.95, math.sin(a) * far * 1.15
            z = top(px, py) - 0.02
            long = tall * rng.uniform(0.50, 1.0) * (1.05 - 0.9 * far)
            o = vec(math.cos(a) * (0.25 + far) - 0.28, math.sin(a) * (0.25 + far * 1.4), 0)
            p = vec(px, py, z)
            line = [(*p, 0.020), (*(p + o * long * 0.18 + UP * long * 0.36), 0.030), (*(p + o * long * 0.50 + UP * long * 0.72), 0.021), (*(p + o * long * 1.05 + UP * long * 0.93), 0.001)]
            look = ([MOSS * 0.8, LEAF, LIME], [MOSS * 0.7, MOSS * 1.2, LEAF], [MOSS, REED * 0.9, REED])[k % 3]
            out.append(strand(part, line, look, 4, 0.28, tuple(unit(o + vec(0.3, 0, 0.1)) * -1), 1.0))
        for k in range(3):  # ferns
            a = k * 2.1 + i + 0.5
            o = vec(math.cos(a) - 0.3, math.sin(a) * 1.1, 0)
            p = vec(x, 0, 0) + o * 0.14
            p[2] = top(p[0], p[1]) - 0.02
            long = tall * 0.72
            line = [(*(p + o * long * (0.20 * t + 0.50 * t * t) + UP * long * (0.95 * t - 0.25 * t * t)), 0.075 * (1 - t) ** 0.6 + 0.004) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
            out.append(feather(part, line, [MOSS, LEAF * 0.95, LEAF, LIME * 0.95], tuple(unit(UP - o * 0.3)), 8, 0.22))
        for k in range(2):  # bulrushes
            y = (0.11, -0.13)[k] * (1 if i % 2 else -1)
            a = vec(x - 0.03, y, top(x, y) - 0.03)
            b = a + vec(-0.14 - 0.05 * k, y * 0.7, tall * (1.06 - 0.16 * k))
            d = unit(b - a)
            out.append(strand(part, [(*a, 0.014), (*((a + b) / 2 + vec(0.02, 0, 0)), 0.012), (*b, 0.010)], [LEAF, REED], 4, 1.0, (1, 0, 0)))
            out.append(strand(part, [(*(b - d * 0.01), 0.018), (*(b + d * 0.02), 0.038), (*(b + d * 0.13), 0.036), (*(b + d * 0.16), 0.014)], [rgb("#5a3820"), rgb("#94643a"), rgb("#6e4628")], 7, 1.0, (1, 0, 0)))
            out.append(strand(part, [(*(b + d * 0.15), 0.008), (*(b + d * 0.23), 0.002)], [REED, REED], 4, 1.0, (1, 0, 0)))
        fy = (-0.25, 0.26, -0.27)[i]
        c = vec(x + 0.06, fy, top(x + 0.06, fy) + 0.13)
        out.append(strand(part, [(*(c - UP * 0.16), 0.010), (*c, 0.009)], [MOSS, LEAF], 4, 1.0, (1, 0, 0)))
        for k in range(6):
            a = k * math.tau / 6
            o = vec(math.cos(a), math.sin(a), 0)
            out.append(strand(part, [(*c, 0.012), (*(c + o * 0.050 + UP * 0.020), 0.030), (*(c + o * 0.105 + UP * 0.062), 0.002)], [rgb("#d8cdea"), rgb("#ffffff"), rgb("#ffffff")], 4, 0.35, tuple(UP - o * 0.5)))
        out.append(button(part, c + UP * 0.012, UP, 0.022, rgb("#ffc83c"), 0.018, 6, True))
    return out


def bristles(skin, face, limbs):
    """Wet hair: a beard of mud under the belly, a mane on the neck, collars over the hooves."""
    out = []
    rng = np.random.default_rng(3)
    for i in range(13):
        x = 0.60 - 0.115 * i
        for s in (1, -1):
            j = rng.uniform(-1, 1, 2)
            out.append(coat_of("hair", skin, (x, s * (0.17 + 0.03 * j[0]), 0.45), (-0.35, s * 0.15, -1), 0.17 + 0.09 * j[1], 0.046 + 0.010 * j[0], HAIR, 1.0, 1.0 + 0.5 * j[0]))
    for row, (x, r, count) in enumerate(((0.66, 0.50, 13), (0.74, 0.47, 13))):  # where the neck meets the head
        for i in range(count):
            a = math.radians(40 + 280 * i / (count - 1)) + math.pi
            o = vec(0, math.sin(a), -math.cos(a))
            o = -o if o[2] > 0.75 else o
            out.append(coat_of("hair", skin, vec(x, 0, 1.04) + o * r, vec(-0.45, 0, -1.0) + o * 0.15, 0.25, 0.056, [MUD, MUD * 1.4, WET * 1.1], 0.95 + 0.05 * (i % 3), 0.16))
    for name, s in both():
        for i, (at, way, long) in enumerate((((1.02, s * 0.36, 1.06), (-0.9, s * 0.5, -0.1), 0.25), ((1.03, s * 0.36, 0.97), (-0.9, s * 0.5, -0.4), 0.28), ((1.04, s * 0.35, 0.88), (-0.8, s * 0.45, -0.7), 0.28), ((1.06, s * 0.33, 0.79), (-0.7, s * 0.35, -0.9), 0.26), ((0.92, s * 0.34, 1.12), (-1, s * 0.5, 0.1), 0.24), ((0.90, s * 0.36, 0.95), (-1, s * 0.5, -0.4), 0.27), ((1.16, s * 0.28, 0.70), (-0.5, s * 0.3, -1), 0.20))):
            out.append(coat_of("headhair", face, at, way, long, 0.060, [MUD, WET, CLAY * 0.9], 0.95 + 0.05 * (i % 2), 0.38))
        for i in range(3):  # a beard
            out.append(coat_of("headhair", face, (1.10 + 0.13 * i, s * 0.07, 0.45), (-0.3, s * 0.1, -1), 0.19 - 0.03 * i, 0.042, HAIR, 1.0, 1.4))
        for part, x, w, n in (("shin_front_", 0.480, s * 0.380, 9), ("shin_", -0.685, s * 0.347, 8)):
            for i in range(n):
                a = i / n * math.tau
                o = vec(math.cos(a), math.sin(a), 0)
                out.append(tuft(part + name, vec(x, w, 0.235) + o * 0.060, o * 0.45 - UP, 0.17, 0.046, o, [MUD, WET * 0.9, CLAY * 0.85], 0.95 + 0.05 * (i % 3)))
        for part, at, way in (("leg_front_", (0.30, s * 0.40, 0.56), (-0.6, 0, -1)), ("leg_front_", (0.34, s * 0.45, 0.60), (-0.3, s * 0.3, -1)), ("leg_", (-0.72, s * 0.36, 0.60), (-0.7, 0, -1)), ("leg_", (-0.78, s * 0.38, 0.74), (-0.8, s * 0.1, -0.9))):
            out.append(coat_of(part + name, limbs, at, way, 0.18, 0.050, HAIR, 1.05, 0.40))
    for k in range(11):  # grass between the ears
        y = (k - 5) * 0.036
        p, n = seat(face, (0.97 + 0.05 * (k % 3), y, 1.5))
        long = 0.27 + 0.06 * ((k * 2) % 3)
        out.append(strand("headhair", [(*(p - UP * 0.02), 0.018), (*(p + vec(-0.05, y * 0.5, long * 0.45)), 0.028), (*(p + vec(-0.16, y * 1.3, long * 0.9)), 0.001)], [MOSS, LEAF, LIME], 4, 0.3, (1, 0, 0.3)))
    return out


def tusks():
    out = []
    ivory = [rgb(c) for c in ("#7a5836", "#b08c58", "#dcc088", "#f2e0b4", "#fff6dc", "#ffffff")]
    for name, s in both():
        line = [(1.300, s * 0.150, 0.720, 0.078), (1.395, s * 0.300, 0.650, 0.090), (1.520, s * 0.455, 0.650, 0.086), (1.640, s * 0.545, 0.770, 0.074), (1.690, s * 0.560, 0.960, 0.056), (1.660, s * 0.530, 1.140, 0.032), (1.590, s * 0.490, 1.270, 0.002)]
        out.append(strand("tusks", line, ivory, 7, 0.90, (0, 1, 0.2), 1.0, False, 2))
        small = [(1.420, s * 0.120, 0.700, 0.034), (1.460, s * 0.185, 0.700, 0.034), (1.480, s * 0.205, 0.780, 0.024), (1.465, s * 0.200, 0.860, 0.002)]
        out.append(strand("tusks", small, ivory[1:], 5, 0.9, (0, 1, 0)))
    return out


def parts():
    face, limbs, toad = head(), legs(), frog()
    wood, ways = roots(SKIN)
    green = moss(SKIN)
    shapes = [(SKIN, 1000, True), (limbs, 1300, True), (hooves(), 420, True), (face, 1700, True), (snout(), 320, True), (wood, 2300, False), (green, 900, False), (toad, 800, False)]
    made = marsh(green) + bristles(SKIN, face, limbs) + tusks()
    for name, s in both():
        o = unit((0.66, s * 0.74, 0.02))
        c = vec(1.235, s * 0.214, 1.032)
        made.append(dome("eyes", c, tuple(o), tuple(unit((-0.12, s * 0.16, 1))), 0.068, 0.044, 0.044, [(90, WATER[0] * 0.5), (72, WATER[0]), (50, WATER[1]), (24, WATER[2]), (0, rgb("#ffffff"))], True, 9))
        made.append(ear("ears", (0.985, s * 0.205, 1.290), (0.880, s * 0.500, 1.620), (1, s * 0.30, -0.1), 0.125, WET * 1.05, rgb("#8a4c40"), 0.030))
        for q, k in ((0.35, 0.8), (-0.4, 1.0)):
            made.append(tuft("ears", (0.980, s * (0.225 + 0.03 * q), 1.300), (-0.30, s * (0.55 + 0.4 * q), 1), 0.24 * k, 0.040, (1, s * 0.3, 0), [MUD, WET, CLAY], 1.0))
        e = FROG + vec(0.100, s * 0.062, 0.200)
        o = unit((0.72, s * 0.68, 0.18))
        made.append(dome("frogeyes", e + o * 0.012, tuple(o), (0, 0, 1), 0.030, 0.030, 0.030, [(85, rgb("#a8601c")), (62, rgb("#ffb02c")), (0, rgb("#ffd868"))], True, 8))
        made.append(button("frogeyes", e + o * 0.040, o, 0.013, rgb("#140e0c"), 0.004, 6))
    made.append(strand("tail_0", [(-0.96, 0, 1.02, 0.052), (-1.10, 0, 1.00, 0.040), (-1.23, 0, 1.06, 0.032), (-1.27, 0, 1.19, 0.028), (-1.20, 0, 1.30, 0.024)], [MUD * 1.2, WET, ROOT], 6, 1.0, (0, 1, 0), 1.0, False, 2))
    for k in range(7):
        a = k * 2.4
        o = vec(0.3 * math.cos(a), 0.45 * math.sin(a), 1)
        made.append(strand("tail_0", [(-1.205, 0, 1.285, 0.020), (*(vec(-1.205, 0, 1.285) + o * 0.11), 0.030), (*(vec(-1.205, 0, 1.285) + o * 0.24 + vec(0.03, 0, 0)), 0.001)], [WET, CLAY, LEAF] if k % 2 else [MUD, WET, CLAY], 4, 0.5, (1, 0.2, 0)))
    def last(near):
        out = []
        for _, s in both():
            for r, line in ((0.026, ((0.22, 0.50, 1.34), (0.25, 0.52, 1.22), (0.20, 0.52, 1.10))), (0.022, ((-0.06, 0.50, 1.24), (-0.12, 0.50, 1.12), (-0.10, 0.50, 1.00))), (0.020, ((-0.24, 0.50, 1.02), (-0.30, 0.48, 0.90), (-0.28, 0.45, 0.80))), (0.022, ((-0.56, 0.42, 1.10), (-0.64, 0.44, 0.98), (-0.62, 0.42, 0.86))),
                    (0.018, ((0.52, 0.45, 1.28), (0.55, 0.45, 1.18), (0.54, 0.48, 1.10))), (0.017, ((-0.28, 0.34, 1.32), (-0.42, 0.38, 1.22), (-0.48, 0.40, 1.12)))):
                out.append(gash("hide", [(x, s * y, z) for x, y, z in line], near, r * 0.80, WATER))
            out.append(gash("legs", [(0.50, s * 0.52, 0.80), (0.53, s * 0.52, 0.71), (0.51, s * 0.50, 0.62)], near, 0.020, WATER))
            out.append(gash("legs", [(-0.56, s * 0.48, 0.80), (-0.52, s * 0.48, 0.71), (-0.52, s * 0.46, 0.63)], near, 0.018, WATER))
            out.append(gash("head", [(1.34, s * 0.28, 0.93), (1.40, s * 0.24, 0.90), (1.46, s * 0.20, 0.86)], near, 0.014, WATER))
            out.append(gash("head", [(1.10, s * 0.35, 0.96), (1.16, s * 0.33, 0.90), (1.18, s * 0.32, 0.83)], near, 0.014, WATER))
        return out
    return shapes, made, last, []


def colour(part, p, n):
    x, y, z = p.T
    if part == "roots":
        return shade(ROOT * 0.75, PALE, n, 0.6, 0.35, -0.5, 0.95)
    if part == "moss":
        return shade(MOSS * 0.8, LEAF * 1.05, n, 0.9, 0.1, -0.2, 1.0)
    if part == "hooves":
        return shade(rgb("#1c1e24"), rgb("#6c7280"), n)
    if part == "snout":
        c = shade(rgb("#4c2f26"), rgb("#9c6c58"), n, 0.5, 0.5, -0.5, 0.9)
        d = unit((0.93, 0, -0.36))
        q = p - vec(1.655, 0, 0.728)
        c[(q @ d < 0.040) & (n @ d > -0.2) & (np.abs(np.abs(y) - 0.072) < 0.036) & (np.abs(q[:, 2]) < 0.07) & (q @ d > -0.03)] = rgb("#1e0f0e")
        return c
    if part == "frog":
        c = shade(rgb("#3c8424"), rgb("#a6e254"), n, 0.8, 0.2, -0.3, 0.9)
        q = p - FROG
        c[(q[:, 0] > 0.02) & (n[:, 2] < -0.05) & (np.abs(q[:, 1]) < 0.10) & (q[:, 2] > 0.03)] = rgb("#ece4b0")
        return c
    c = shade(MUD, CLAY * 0.92, n, 0.62, 0.38, -0.55, 1.05)
    if part in ("hide", "head"):  # wet at the bottom, green at the top, never one brown
        spots = noise(p, 0.17, 4)
        c = mix(c, MUD * 0.9, (0.45 * smooth(0.05, 0.6, spots))[:, None])
        c = mix(c, CLAY * 1.05, (0.35 * smooth(0.1, 0.6, -spots) * (n[:, 2] > -0.2))[:, None])
        c = mix(c, MOSS, (0.55 * smooth(0.55, 0.95, n[:, 2]) * smooth(-0.2, 0.3, noise(p, 0.11, 8)))[:, None])
    if part == "head":
        for s in (1, -1):
            d = (p - vec(1.245, s * 0.222, 1.032)) / vec(0.104, 0.086, 0.060)
            c[(d * d).sum(1) < 1] = rgb("#140d0b")
    return c


def skeleton():
    joints = {"body": (0, 0, 0.9), "head": (0.70, 0, 1.06), "tail_0": (-0.95, 0, 1.0), "frog": tuple(map(float, FROG))}
    for i, x in enumerate((-0.40, -0.02, 0.34)):
        joints[f"tail_{i + 1}"] = (x, 0, float(seat(SKIN, (x, 0, 1.8))[0][2]))
    parents = {name: "body" for name in joints if name != "body"}
    for name, s in both():
        for leg, shin, a, b in (("leg_front_", "shin_front_", (0.40, s * 0.33, 0.90), (0.445, s * 0.380, 0.52)), ("leg_", "shin_", (-0.66, s * 0.33, 0.88), (-0.590, s * 0.347, 0.535))):
            joints[leg + name], joints[shin + name] = a, b
            parents[leg + name], parents[shin + name] = "body", leg + name
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("head", "snout", "eyes", "ears", "headhair", "tusks"):
        return {"head": one}
    if part in ("frog", "frogeyes"):
        return {"frog": one}
    if part[:4] in ("leg_", "shin", "tail"):
        return {part: one}
    if part in ("legs", "hooves"):
        out = {}
        low = smooth(0.57, 0.48, z)
        for name, s in both():
            for end, m in (("front_", x > 0), ("", x <= 0)):
                k = 1.0 * ((y > 0) == (s > 0)) * m
                out["leg_" + end + name], out["shin_" + end + name] = k * (1 - low), k * low
        return out
    return {"body": one}


def unseen(part, p):
    return np.zeros(len(p), bool)
