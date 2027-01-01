"""Squalia in clean planes: a white wolf of the gale with the beak of a raven and a mane of wind crystals. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import button, coat_of, dome, ear, feather, prism, shade, strand, tuft
from sculpt import F, Shape, ball, box, mix, rgb, smooth, spline, tube, unit, vec

HELD = {}
DIM, FUR, WHITE = rgb("#a9a3b8"), rgb("#dcd8e2"), rgb("#fffdf8")
BEAK, HORN = rgb("#201f29"), rgb("#6a6878")
DEEP, TEAL, MINT, ICE = rgb("#187a76"), rgb("#35a899"), rgb("#74d8c2"), rgb("#d6fff2")
LOOK = [mix(DIM, FUR, 0.5), FUR, WHITE * 1.05]
UP = vec(0, 0, 1)
HEAD = (0.84, 0, 1.38)


def both():
    return (("l", 1), ("r", -1))


def body():
    """A deep chest, a tucked waist, a strong rump."""
    s = Shape("body", step=0.0060)
    s.add(ball((0.36, 0, 1.02), (0.300, 0.215, 0.285)))
    s.add(ball((0.10, 0, 1.07), (0.320, 0.185, 0.225)), 0.10)
    s.add(tube([(-0.05, 0, 1.11, 0.165), (-0.24, 0, 1.12, 0.140), (-0.45, 0, 1.09, 0.185)], 4), 0.08)
    s.add(ball((-0.52, 0, 1.08), (0.215, 0.185, 0.205)), 0.08)
    s.add(tube([(0.38, 0, 1.12, 0.220), (0.60, 0, 1.28, 0.180), (0.82, 0, 1.42, 0.135), (0.92, 0, 1.47, 0.120)], 4), 0.10)
    s.add(tube([(0.44, 0, 0.90, 0.120), (0.60, 0, 1.06, 0.110), (0.70, 0, 1.22, 0.080)], 3), 0.06)  # the keel of the chest
    for _, y in both():
        s.add(ball((0.34, y * 0.120, 1.08), (0.165, 0.110, 0.200)), 0.05)
        s.add(ball((-0.44, y * 0.110, 1.06), (0.190, 0.105, 0.190)), 0.05)
    return s


def legs():
    s = Shape("legs", step=0.0055)
    for _, y in both():
        w = y * 0.2185
        s.add(ball((0.37, y * 0.168, 0.965), (0.125, 0.082, 0.205)))
        s.add(tube([(0.38, y * 0.180, 0.90, 0.098), (0.350, y * 0.205, 0.74, 0.082), (0.365, w, 0.60, 0.058)], 4), 0.04)
        s.add(tube([(0.360, w, 0.62, 0.060), (0.405, w, 0.50, 0.060), (0.440, w, 0.32, 0.043), (0.435, w, 0.21, 0.047), (0.445, w, 0.09, 0.044)], 4), 0.02)
        s.add(ball((-0.42, y * 0.155, 0.970), (0.180, 0.092, 0.220), ((0.90, 0, -0.43), (0, 1, 0), (0.43, 0, 0.90))))
        s.add(tube([(-0.38, y * 0.185, 0.88, 0.125), (-0.290, y * 0.215, 0.72, 0.090), (-0.270, y * 0.228, 0.60, 0.060)], 4), 0.04)
        s.add(tube([(-0.275, y * 0.228, 0.62, 0.062), (-0.360, y * 0.228, 0.50, 0.056), (-0.495, y * 0.228, 0.375, 0.040), (-0.480, y * 0.228, 0.24, 0.041), (-0.455, y * 0.228, 0.09, 0.042)], 4), 0.02)
        s.add(ball((-0.512, y * 0.228, 0.385), (0.036, 0.030, 0.046)), 0.02)
        for x, a in ((0.455, w), (-0.445, y * 0.228)):  # paws
            s.add(ball((x + 0.010, a, 0.058), (0.085, 0.070, 0.052)), 0.02)
            for q in (-0.75, -0.25, 0.25, 0.75):
                c = vec(x + 0.050, a + q * 0.062, 0.048)
                s.add(tube([(*c, 0.032), (*(c + vec(0.050, q * 0.014, 0.008)), 0.033), (*(c + vec(0.088, q * 0.022, -0.012)), 0.024)], 3), 0.008)
    s.cut(box((0, 0, -0.05), (1.2, 0.6, 0.05)), 0.0)
    return s


def head():
    s = Shape("head", step=0.0042)
    s.add(ball((0.985, 0, 1.500), (0.205, 0.172, 0.168)))
    s.add(ball((0.900, 0, 1.450), (0.170, 0.150, 0.160)), 0.06)
    s.add(tube([(1.050, 0, 1.500, 0.135), (1.170, 0, 1.462, 0.112), (1.240, 0, 1.445, 0.092)], 3), 0.05)
    s.add(tube([(0.960, 0, 1.395, 0.105), (1.080, 0, 1.365, 0.082), (1.170, 0, 1.345, 0.062)], 3), 0.04)
    for _, y in both():
        s.add(tube([(1.215, y * 0.050, 1.535, 0.024), (1.130, y * 0.108, 1.598, 0.034), (1.000, y * 0.142, 1.618, 0.034)], 4), 0.022)  # brows
        s.add(tube([(1.190, y * 0.080, 1.430, 0.034), (1.080, y * 0.132, 1.440, 0.042), (0.960, y * 0.150, 1.440, 0.050)], 4), 0.030)
        s.cut(ball((1.135, y * 0.138, 1.530), (0.068, 0.036, 0.040)), 0.010)
    return s


def beak():
    s = Shape("beak", step=0.0036)
    s.add(tube([(1.165, 0, 1.462, 0.108), (1.270, 0, 1.455, 0.092), (1.370, 0, 1.418, 0.068), (1.448, 0, 1.352, 0.040), (1.476, 0, 1.285, 0.016), (1.474, 0, 1.245, 0.006)], 5, 0.80, (0, 1, 0)))
    s.add(tube([(1.140, 0, 1.560, 0.026), (1.270, 0, 1.545, 0.022), (1.380, 0, 1.480, 0.016), (1.455, 0, 1.390, 0.012)], 4), 0.020)  # the ridge
    s.cut(box((1.28, 0, 1.325), (0.19, 0.2, 0.055), ((0.985, 0, -0.17), (0, 1, 0), (0.17, 0, 0.985))), 0.006)
    for _, y in both():
        s.cut(tube([(1.270, y * 0.084, 1.474, 0.010), (1.325, y * 0.082, 1.462, 0.013)], 1), 0.004)
    return s


def jaw():
    s = Shape("jaw", step=0.0036)
    s.add(tube([(1.090, 0, 1.318, 0.078), (1.205, 0, 1.268, 0.064), (1.300, 0, 1.230, 0.040), (1.370, 0, 1.212, 0.010)], 4, 0.72, (0, 1, 0)))
    s.cut(box((1.28, 0, 1.322), (0.24, 0.2, 0.050), ((0.935, 0, -0.355), (0, 1, 0), (0.355, 0, 0.935))), 0.004)
    return s


def fur(coat, face):
    """The ruff in rows, each on the skin; tufts where the limbs bend."""
    out = []
    rng = np.random.default_rng(4)
    neck = [(vec(0.34, 0, 1.10), 0.30, 15, 0.20, 0.060), (vec(0.45, 0, 1.17), 0.29, 15, 0.21, 0.062), (vec(0.56, 0, 1.25), 0.27, 15, 0.21, 0.062), (vec(0.67, 0, 1.325), 0.24, 14, 0.20, 0.060), (vec(0.78, 0, 1.395), 0.21, 13, 0.19, 0.056)]
    d = unit((0.82, 0, 0.58))
    x = vec(0, 1, 0)
    y = np.cross(d, x)
    for row, (c, r, count, long, fat) in enumerate(neck):
        for i in range(count):
            a = (i + 0.5 * (row % 2)) / count * math.tau
            o = x * math.cos(a) + y * math.sin(a)
            j = rng.uniform(-1, 1, 3)
            low = max(0.0, -float(o[2]))
            way = -d * 0.9 + o * 0.25 - UP * (0.55 + 0.5 * low) + x * 0.12 * j[0]
            out.append(coat_of("fur", coat, c + o * r, way, long * (1 + 0.18 * j[1]) * (1 + 0.35 * low), fat * (1 + 0.1 * j[2]), LOOK, 0.90 + 0.04 * ((i * 3 + row) % 4), 0.24))
    for z, xx in ((1.14, 0.68), (1.05, 0.66), (0.95, 0.60), (0.86, 0.50)):  # the front of the chest
        for q in (-1, 0, 1):
            out.append(coat_of("fur", coat, (xx + 0.05, q * 0.075, z), (-0.15, q * 0.3, -1), 0.17, 0.052, LOOK, 0.94 + 0.03 * q, 0.26))
    for i in range(9):  # around the root of the tail
        a = i / 9 * math.tau
        o = vec(0.15, math.cos(a), math.sin(a))
        out.append(tuft("fur", vec(-0.665, 0, 1.115) + o * 0.085, vec(-1, 0, 0.12) + o * 0.55, 0.23, 0.052, o, LOOK, 0.92 + 0.04 * (i % 3)))
    for i in range(5):  # along the back
        out.append(coat_of("fur", coat, (0.16 - 0.16 * i, 0.03 * (-1) ** i, 1.40), (-1, 0, 0), 0.20, 0.052, LOOK, 1.0, 0.16))
    for name, s in both():
        for p, way, long, part in (((0.300, s * 0.205, 0.76), (-0.55, 0, -0.9), 0.17, "leg_front_"), ((0.315, s * 0.212, 0.68), (-0.35, 0, -1), 0.15, "leg_front_"), ((-0.475, s * 0.195, 0.86), (-0.45, 0, -0.9), 0.19, "leg_"), ((-0.385, s * 0.212, 0.74), (-0.35, 0, -1), 0.16, "leg_")):
            out.append(tuft(part + name, p, way, long, 0.042, (-1, 0, 0.3), LOOK, 0.95, 1.0))
        for i, (at, way, long) in enumerate((((1.02, s * 0.2, 1.43), (-0.9, s * 0.55, -0.35), 0.20), ((0.98, s * 0.2, 1.37), (-0.8, s * 0.5, -0.75), 0.21), ((1.03, s * 0.17, 1.33), (-0.7, s * 0.35, -0.95), 0.17), ((0.93, s * 0.2, 1.47), (-1, s * 0.5, -0.05), 0.20), ((0.90, s * 0.2, 1.38), (-1, s * 0.5, -0.55), 0.20))):  # cheeks
            out.append(coat_of("headfur", face, at, way, long, 0.048, LOOK, 0.97 + 0.03 * (i % 2), 0.42))
        for i, (at, long) in enumerate((((0.88, s * 0.07, 1.68), 0.17), ((0.82, s * 0.13, 1.60), 0.18), ((0.80, s * 0.05, 1.60), 0.18))):  # behind the ears
            out.append(coat_of("headfur", face, at, (-1, s * 0.25, -0.1), long, 0.050, LOOK, 0.97, 0.30))
    return out


def mane():
    """A few great crystals behind the ears, many smaller ones around them."""
    looks = ([TEAL * 1.1, MINT, ICE], [MINT * 0.9, mix(MINT, ICE, 0.55), rgb("#ffffff")])
    out = []
    for i, (x, z, y, back, tall) in enumerate(((0.80, 1.48, 0.02, 0.35, 0.60), (0.66, 1.40, -0.06, 0.62, 0.80), (0.70, 1.42, 0.10, 0.42, 0.68), (0.50, 1.30, 0.05, 0.85, 0.72), (0.84, 1.49, -0.10, 0.25, 0.42), (0.84, 1.49, 0.12, 0.20, 0.36),
            (0.58, 1.33, -0.13, 0.75, 0.52), (0.56, 1.32, 0.15, 0.70, 0.46), (0.40, 1.24, -0.06, 1.05, 0.56), (0.36, 1.22, 0.09, 1.15, 0.42), (0.72, 1.38, -0.16, 0.35, 0.36), (0.26, 1.20, 0.0, 1.4, 0.40), (0.44, 1.22, -0.15, 0.95, 0.33),
            (0.12, 1.20, 0.04, 1.7, 0.27), (0.68, 1.37, 0.17, 0.5, 0.32), (0.0, 1.20, -0.03, 1.9, 0.20), (0.60, 1.37, 0.03, 0.55, 0.66), (0.44, 1.25, 0.15, 0.95, 0.36), (0.30, 1.20, -0.09, 1.3, 0.34))):
        out.append(("body", *prism(vec(x, y, z) - UP * 0.05, (-back, y * 2.6, 1.0), tall + 0.05, 0.022 + 0.062 * tall, looks[i % 2], 20 + i, 0.62)))
    return out


def tail():
    out = []
    for i, (y, up, tall) in enumerate(((0.0, 0.62, 1.05), (0.26, 0.40, 1.0), (-0.26, 0.42, 0.98), (0.50, 0.10, 0.84), (-0.50, 0.12, 0.86), (0.12, 0.05, 0.90), (-0.14, 0.85, 0.86))):
        line = []
        for t, r in ((0, 0.018), (0.2, 0.060), (0.45, 0.098), (0.7, 0.090), (0.88, 0.052), (1.0, 0.006)):
            curl = max(0.0, t - 0.6) ** 2 * 1.1
            line.append((-0.69 - tall * (t * 0.95 - curl * 0.35), y * tall * t * (1 + 0.35 * t), 1.12 + tall * (up * t * 1.25 - 0.55 * t * t * (0.6 + up) + curl), r))
        tone = 1.0 - 0.05 * (i % 3)
        out.append(feather(f"tail_{i}", line, [DEEP * tone, TEAL * tone, TEAL * 1.15 * tone, MINT * tone, ICE * 0.96], (0.25, y * 0.9 + 0.12, 1), 5, 0.30, 0.80))
        ribs = [(*p[:3], 0.011 * (1 - 0.8 * k / 11)) for k, p in enumerate(spline(line, 2))]
        out.append(strand(f"tail_{i}", [(p[0], p[1], p[2] + 0.006, p[3]) for p in ribs], [DEEP * 0.8, TEAL, ICE], 4, 1.0, (0, 0.2, 1)))
    return out


def wind():
    """Two ribbons of wind that go round; their ends curl up."""
    out = []
    for turn, low, size in ((0.0, 0.36, 1.0), (math.pi, 0.52, 0.94)):
        points = []
        for i in range(27):
            t = i / 26
            a = turn + t * 2.35
            r = (0.95 + 0.06 * math.sin(t * 7)) * size
            curl = max(0, t - 0.66) / 0.34
            w = curl * 6.0
            k = r - 0.15 * curl * math.sin(w)
            points.append((math.cos(a) * k, math.sin(a) * k, low + 0.34 * t + 0.05 * math.sin(t * 9) + 0.15 * min(1, curl * 2) * (1 - math.cos(w)), 0.006 + 0.078 * math.sin(t * math.pi) ** 0.9))
        out.append(strand("spin", points, [TEAL, MINT * 0.92, mix(MINT, ICE, 0.45), MINT * 0.92, TEAL], 4, 0.16, (0, 0, 1), 0.92, True))
    return out


def parts():
    coat, face = body(), head()
    shapes = [(coat, 1100, True), (legs(), 1900, True), (face, 1000, True), (beak(), 420, True), (jaw(), 200, True)]
    made = fur(coat, face) + tail() + wind()
    made.append(strand("mouth", [(1.080, 0, 1.350, 0.050), (1.200, 0, 1.318, 0.052), (1.280, 0, 1.290, 0.032), (1.340, 0, 1.272, 0.006)], [rgb("#4a1c2c"), rgb("#a04458"), rgb("#c8687a")], 6, 0.42, (0.3, 0, 1)))  # the tongue
    for name, s in both():
        o = unit((0.62, s * 0.78, 0.10))
        c = vec(1.118, s * 0.112, 1.530)
        slant = unit((-0.25, s * 0.15, 1))
        made.append(dome("eyes", c, tuple(o), tuple(slant), 0.056, 0.033, 0.036, [(90, DEEP * 0.6), (72, rgb("#0fbfa6")), (48, rgb("#4ff5dc")), (22, rgb("#d8fff6")), (0, rgb("#ffffff"))], True, 9))
        made.append(ear("ears", (0.915, s * 0.105, 1.625), (0.800, s * 0.215, 1.955), (1, s * 0.55, 0), 0.084, WHITE * 0.97, rgb("#b88a98"), 0.020))
        made.append(tuft("ears", (0.935, s * 0.105, 1.640), (-0.28, s * 0.30, 1), 0.17, 0.030, (1, s * 0.4, 0), LOOK, 1.0))
        for x, a, part in ((0.455, s * 0.2185, "shin_front_"), (-0.445, s * 0.228, "shin_")):
            for q in (-0.75, -0.25, 0.25, 0.75):
                p = vec(x + 0.130, a + q * 0.080, 0.040)
                made.append(strand(part + name, [(*p, 0.014), (*(p + vec(0.030, q * 0.006, 0.004)), 0.013), (*(p + vec(0.066, q * 0.012, -0.028)), 0.001)], [BEAK, BEAK, HORN], 5, 0.8, (0, 1, 0)))
    return shapes, made, lambda near: [], mane()


def colour(part, p, n):
    x, y, z = p.T
    if part in ("beak", "jaw"):
        c = shade(BEAK, HORN, n, 0.75, 0.25, -0.1, 1.0)
        return mix(c, rgb("#3a1622"), (0.7 * ((n[:, 2] > 0.5) & (part == "jaw")))[:, None])
    c = shade(DIM, WHITE, n, 0.62, 0.38, -0.65, 0.65)
    if part == "head":
        for s in (1, -1):
            d = (p - vec(1.135, s * 0.125, 1.530)) / vec(0.082, 0.060, 0.046)
            c[(d * d).sum(1) < 1] = rgb("#2c2a3c")
    return c


def skeleton():
    joints = {"body": (0, 0, 0.95), "head": HEAD, "spin": (0, 0, 0.6)}
    parents = {"head": "body"}
    for i in range(7):
        joints[f"tail_{i}"], parents[f"tail_{i}"] = (-0.71, 0, 1.12), "body"
    for name, s in both():
        for leg, shin, a, b in (("leg_front_", "shin_front_", (0.38, s * 0.19, 0.96), (0.365, s * 0.2185, 0.60)), ("leg_", "shin_", (-0.43, s * 0.19, 0.98), (-0.275, s * 0.228, 0.60))):
            joints[leg + name], joints[shin + name] = a, b
            parents[leg + name], parents[shin + name] = "body", leg + name
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("head", "beak", "jaw", "eyes", "ears", "headfur", "mouth"):
        return {"head": one}
    if part[:4] in ("leg_", "shin", "tail", "spin"):
        return {part: one}
    if part == "legs":
        out = {}
        low = smooth(0.64, 0.56, z)
        for name, s in both():
            for end, m in (("front_", x > 0), ("", x <= 0)):
                k = 1.0 * ((y > 0) == (s > 0)) * m
                out["leg_" + end + name], out["shin_" + end + name] = k * (1 - low), k * low
        return out
    w = smooth(0.78, 0.92, x + 0.4 * (z - 1.4))
    return {"head": w, "body": 1 - w}


def unseen(part, p):
    return np.zeros(len(p), bool)
