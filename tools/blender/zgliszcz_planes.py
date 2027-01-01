"""Ashorn in clean planes: the guard of the burnt forest, charred wood with embers inside, a deer skull and burning antlers. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import around, bones, cloth, gash, dome, hand, hoop, leg_weights, sector_weights, shade, slab, strand
from sculpt import F, Shape, ball, box, loft, mix, rgb, smooth, tube, unit, vec

HELD = {}
CHAR, BARK, ASH = rgb("#1d191c"), rgb("#4b444a"), rgb("#a9a0a2")
BONE, PALE, HOLLOW = rgb("#b5a486"), rgb("#fff4da"), rgb("#1c1226")
HORN = [rgb("#4a342a"), rgb("#8a6650"), rgb("#a07a5c")]
FIRE = [rgb("#c8340e"), rgb("#ff6a1c"), rgb("#ffa832"), rgb("#ffe88a")]
VIOLET = [rgb("#5a1cc4"), rgb("#8a3cf4"), rgb("#b070ff"), rgb("#ead0ff")]
CLOTH, RAG, HEM = rgb("#5a4438"), rgb("#94785e"), rgb("#b89a78")
UP = vec(0, 0, 1)
TORSO = [(0.96, 0.120, 0.160, -0.020), (1.08, 0.108, 0.144, -0.006), (1.20, 0.116, 0.158, 0.008), (1.36, 0.146, 0.215, 0.022), (1.52, 0.162, 0.262, 0.030), (1.66, 0.140, 0.246, 0.030), (1.76, 0.100, 0.160, 0.040), (1.84, 0.074, 0.088, 0.062)]
ARMS = {"l": (vec(0.030, 0.335, 1.625), vec(-0.020, 0.490, 1.290), vec(0.140, 0.560, 0.985)),
        "r": (vec(0.030, -0.335, 1.625), vec(-0.005, -0.500, 1.295), vec(0.185, -0.545, 1.005))}
WAY = {"l": unit((0.36, 0.08, -1)), "r": unit((0.52, -0.04, -0.90))}
LOOK = [BARK, mix(BARK, ASH, 0.55), ASH]
TIPS = {}


def both():
    return (("l", 1), ("r", -1))


def torso():
    """Muscles of burnt wood: long plates with deep gaps between them."""
    s = Shape("torso", step=0.0042)
    s.add(loft(TORSO))
    for y in (1, -1):
        turn = lambda a: np.array([unit((1, y * 0.15, 0)), (0, math.cos(a), y * math.sin(a)), (0, -y * math.sin(a), math.cos(a))], F)
        s.add(ball((0.128, y * 0.110, 1.580), (0.085, 0.128, 0.072), turn(0.18)), 0.004)
        s.add(ball((0.126, y * 0.104, 1.462), (0.078, 0.116, 0.050), turn(0.24)), 0.004)
        s.add(ball((0.106, y * 0.090, 1.370), (0.068, 0.098, 0.042), turn(0.30)), 0.004)
        for i, z in enumerate((1.275, 1.200, 1.130)):
            s.add(ball((0.090 - 0.006 * i, y * 0.046, z), (0.046, 0.045, 0.037)), 0.003)
            s.add(ball((0.050 - 0.006 * i, y * 0.118, z + 0.010), (0.066, 0.036, 0.040)), 0.004)
        s.add(tube([(0.020, y * 0.05, 1.790, 0.066), (0.010, y * 0.160, 1.735, 0.074), (0.014, y * 0.285, 1.660, 0.078)], 4), 0.012)
        s.add(ball((-0.095, y * 0.110, 1.530), (0.070, 0.118, 0.150), None), 0.010)
        s.add(ball((-0.080, y * 0.080, 1.250), (0.052, 0.072, 0.130)), 0.010)
        s.add(tube([(0.060, y * 0.050, 1.72, 0.030), (0.120, y * 0.060, 1.86, 0.026)], 1), 0.010)  # tendons of the neck
    s.add(tube([(0.030, 0, 1.72, 0.095), (0.085, 0, 1.86, 0.082), (0.130, 0, 1.96, 0.078)], 4), 0.020)
    return s


def skull():
    """The skull of a deer. Long, narrow, and it looks at you."""
    s = Shape("skull", step=0.0028)
    s.add(ball((0.165, 0, 2.045), (0.150, 0.122, 0.112)))
    s.add(tube([(0.215, 0, 2.055, 0.098), (0.315, 0, 1.985, 0.080), (0.405, 0, 1.885, 0.058), (0.470, 0, 1.790, 0.047), (0.492, 0, 1.745, 0.038)], 5), 0.03)
    for y in (1, -1):
        s.add(tube([(0.235, y * 0.045, 2.125, 0.026), (0.290, y * 0.108, 2.108, 0.027), (0.250, y * 0.142, 2.045, 0.024), (0.275, y * 0.118, 1.980, 0.026), (0.335, y * 0.066, 1.950, 0.022)], 4), 0.010)  # the rim of the eye
        s.add(tube([(0.235, y * 0.132, 1.995, 0.024), (0.120, y * 0.140, 1.995, 0.020), (0.050, y * 0.110, 2.020, 0.016)], 3), 0.008)  # the cheek bone
        s.add(ball((0.105, y * 0.075, 2.120), (0.048, 0.042, 0.050)), 0.015)  # under the antlers
        s.cut(ball((0.305, y * 0.112, 2.047), (0.078, 0.072, 0.056)), 0.004)
        s.cut(tube([(0.415, y * 0.024, 1.925, 0.010), (0.462, y * 0.024, 1.852, 0.018), (0.505, y * 0.018, 1.795, 0.014)], 3), 0.003)  # the nose
        s.add(tube([(0.440, y * 0.030, 1.800, 0.022), (0.490, y * 0.026, 1.735, 0.018), (0.500, y * 0.020, 1.690, 0.007)], 3), 0.006)  # two points at the end
        s.cut(tube([(0.335, y * 0.100, 1.900, 0.024), (0.430, y * 0.082, 1.800, 0.020)], 1), 0.012)
    s.cut(box((0.520, 0, 1.690), (0.060, 0.008, 0.060)), 0.002)
    s.cut(tube([(0.10, 0, 2.168, 0.007), (0.215, 0, 2.166, 0.007), (0.300, 0, 2.092, 0.006), (0.385, 0, 1.985, 0.005)], 3), 0.002)  # the seam
    return s


def jaw():
    s = Shape("jaw", step=0.0030)
    for y in (1, -1):
        s.add(tube([(0.140, y * 0.095, 1.990, 0.026), (0.175, y * 0.090, 1.910, 0.032), (0.290, y * 0.058, 1.838, 0.024), (0.400, y * 0.028, 1.745, 0.019), (0.440, y * 0.012, 1.700, 0.014)], 4), 0.008)
    return s


def arms():
    s = Shape("arms", step=0.0032)
    for name, y in both():
        a, e, w = ARMS[name]
        d, d2 = unit(e - a), unit(w - e)
        s.add(ball(a + vec(0.0, y * 0.005, 0.010), (0.098, 0.090, 0.098)))
        s.add(tube([(*(a + d * 0.05), 0.072), (*(a + d * 0.15), 0.084), (*(e - d * 0.06), 0.060), (*e, 0.056)], 4), 0.02)
        s.add(tube([(*e, 0.056), (*(e + d2 * 0.10), 0.078), (*(e + d2 * 0.22), 0.062), (*w, 0.042)], 4), 0.012)
        curl = ((0.35, 0.50, 0.40), (0.40, 0.55, 0.42), (0.45, 0.58, 0.45), (0.50, 0.62, 0.48))
        TIPS[name] = hand(s, w, WAY[name], (-0.25, -y, 0.0), curl, (0.48, 0.18, 0.22, 0.62), 1, 1.95)[0]
    return s


def legs():
    s = Shape("legs", step=0.0042)
    for name, y in both():
        s.add(tube([(0.000, y * 0.098, 0.99, 0.086), (0.035, y * 0.146, 0.80, 0.096), (0.060, y * 0.172, 0.62, 0.070)], 4), 0.02)
        s.add(tube([(0.060, y * 0.172, 0.58, 0.064), (0.000, y * 0.184, 0.42, 0.084), (-0.030, y * 0.190, 0.24, 0.054), (-0.014, y * 0.190, 0.11, 0.058)], 4), 0.010)
        s.add(ball((0.020, y * 0.192, 0.066), (0.095, 0.068, 0.058)), 0.02)
        for q in (-0.50, -0.16, 0.18, 0.54):  # feet like roots
            c = vec(0.060, y * 0.192 + q * 0.085, 0.060)
            to = unit((1, q * 0.75, 0))
            s.add(tube([(*c, 0.036), (*(c + to * 0.090 + UP * 0.012), 0.033), (*(c + to * 0.165 - UP * 0.022), 0.024)], 3), 0.006)
        s.add(tube([(-0.02, y * 0.190, 0.055, 0.040), (-0.105, y * 0.200, 0.030, 0.022)], 1), 0.01)
        s.cut(box((0.05, y * 0.19, -0.05), (0.4, 0.2, 0.05)), 0.0)
    return s


def bark():
    """Slabs over the limbs; some end in splinters."""
    out = []
    for name, y in both():
        a, e, w = ARMS[name]
        d, d2 = unit(e - a), unit(w - e)
        arm, fore, leg, shin = "arm_" + name, "fore_" + name, "leg_" + name, "shin_" + name
        o = unit((0.05, y, 0.25))
        out.append(slab(arm, a + vec(-0.02, -y * 0.095, 0.120), a + vec(0.0, y * 0.120, -0.055), tuple(unit((0.15, y * 0.55, 1))), 0.118, LOOK, 1, 0.42))
        out.append(slab(arm, a + vec(0.085, -y * 0.040, 0.085), a + vec(0.055, y * 0.085, -0.115), tuple(unit((1, y * 0.55, 0.25))), 0.088, LOOK, 2, 0.42))
        out.append(slab(arm, a + vec(-0.095, -y * 0.030, 0.085), a + vec(-0.060, y * 0.090, -0.110), tuple(unit((-1, y * 0.55, 0.25))), 0.085, LOOK, 3, 0.42, True))
        out.append(slab(arm, a + vec(0.0, y * 0.100, 0.030), a + d * 0.215 + o * 0.085, (0, y, 0.3), 0.078, LOOK, 4, 0.40, True, 0.95))
        for i, (q, long) in enumerate(((0.3, 0.17), (2.2, 0.20), (4.0, 0.18))):
            x1 = unit(np.cross(d, vec(0, y, 0.3)))
            side = x1 * math.cos(q) + np.cross(d, x1) * math.sin(q)
            out.append(slab(arm, a + d * 0.130 + side * 0.066, a + d * (0.130 + long) + side * 0.062, tuple(side), 0.050, LOOK, 10 + i, 0.45, i == 1, 0.92))
        for i, (q, start, long, split) in enumerate(((0.2, 0.055, 0.20, False), (1.9, 0.040, 0.23, False), (3.3, 0.060, 0.21, False), (4.9, 0.050, 0.20, False))):
            x1 = unit(np.cross(d2, vec(0, y, 0.3)))
            side = x1 * math.cos(q) + np.cross(d2, x1) * math.sin(q)
            out.append(slab(fore, e + d2 * (start + long) + side * 0.052, e + d2 * start + side * 0.072, tuple(side), 0.047, LOOK, 20 + i, 0.45, split, 0.94 + 0.05 * i))
        back = unit((-0.9, y * 0.45, 0))
        for i, (t, up, long) in enumerate(((0.02, 0.9, 0.190), (0.090, 1.2, 0.170), (0.150, 1.5, 0.120))):  # splinters of the elbow
            p = e + d2 * t + back * 0.050
            out.append(strand(fore, [(*p, 0.030), (*(p + unit(back + UP * up) * long * 0.45), 0.026), (*(p + unit(back * 0.8 + UP * up) * long), 0.002)], LOOK, 4, 0.55, (0.3, y, 0)))
        # thigh, knee, shin
        k = y * 0.165
        out.append(slab(leg, (0.088, k * 0.98, 0.800), (0.126, k * 1.02, 0.655), (1, y * 0.15, 0.1), 0.074, LOOK, 30, 0.42))
        out.append(slab(leg, (0.040, k + y * 0.074, 0.800), (0.060, k + y * 0.074, 0.650), (0.1, y, 0), 0.066, LOOK, 31, 0.42, True, 0.92))
        out.append(slab(leg, (-0.070, k, 0.880), (-0.010, k, 0.660), (-1, 0, 0), 0.070, LOOK, 32, 0.42, False, 0.88))
        out.append(slab(shin, (0.112, k * 1.05, 0.520), (0.140, k * 1.05, 0.655), (1, 0, 0.1), 0.060, LOOK, 33, 0.60, False, 1.08))
        out.append(slab(shin, (0.030, k * 1.14, 0.190), (0.092, k * 1.10, 0.500), (1, y * 0.1, 0), 0.066, LOOK, 34, 0.45))
        out.append(slab(shin, (-0.020, k * 1.14 + y * 0.055, 0.200), (0.020, k * 1.10 + y * 0.080, 0.505), (0, y, 0), 0.058, LOOK, 35, 0.45, True, 0.94))
        out.append(slab(shin, (-0.080, k * 1.12, 0.220), (-0.055, k * 1.10, 0.520), (-1, 0, 0), 0.062, LOOK, 36, 0.45, True, 0.88))
        for q in (-0.50, -0.16, 0.18, 0.54):  # claws of the feet
            c = vec(0.060, y * 0.192 + q * 0.085, 0.060)
            to = unit((1, q * 0.75, 0))
            out.append(strand(shin, [(*(c + to * 0.150 - UP * 0.010), 0.023), (*(c + to * 0.200 - UP * 0.022), 0.018), (*(c + to * 0.255 - UP * 0.055), 0.002)], [ASH, PALE * 0.85, BONE], 5, 0.8, (0, 0, 1)))
        for i, (at, way, r) in enumerate(TIPS[name]):  # claws of the shadow
            in_ = unit(vec(-0.25, -y, 0.0))
            long = 0.150 if i < 4 else 0.115
            at = at - way * 0.012
            out.append(strand(fore, [(*at, r * 1.20), (*(at + way * long * 0.35), r * 1.25), (*(at + way * long * 0.72 - in_ * 0.004), r * 0.75), (*(at + way * long + vec(0.012, 0, -0.018)), 0.001)], VIOLET, 5, 0.8, tuple(in_), 1, True))
    for i in range(7):  # the spine
        z = 1.70 - 0.095 * i
        x = float(np.interp(z, [1.0, 1.2, 1.36, 1.52, 1.66, 1.76], [-0.135, -0.118, -0.140, -0.155, -0.125, -0.070]))
        out.append(slab("plates", (x + 0.030, 0, z - 0.050), (x - 0.022, 0, z + 0.040), (-1, 0, 0.4), 0.040, LOOK, 50 + i, 0.6, True))
    return out


def mantle():
    """Feathers of ash on the shoulders and the back."""
    out = []
    grey = [rgb("#4a434c"), rgb("#8d848c"), rgb("#c9c0c4")]
    rng = np.random.default_rng(6)
    for row, (z, rx, ry, count, low, high, tall, up) in enumerate(((1.58, 0.155, 0.235, 9, 96, 264, 0.25, -0.35), (1.68, 0.135, 0.255, 11, 82, 278, 0.31, 0.25), (1.765, 0.100, 0.190, 11, 74, 286, 0.33, 0.85), (1.83, 0.075, 0.110, 8, 88, 272, 0.27, 1.5))):
        for i in range(count):
            a = math.radians(low + (high - low) * i / (count - 1))
            j = rng.uniform(-1, 1, 4)
            o = vec(math.cos(a), math.sin(a) * 1.15, 0)
            p = vec(0.030 + math.cos(a) * rx, math.sin(a) * ry, z)
            way = unit(o + UP * (up + 0.30 * j[0]) + vec(-0.35, 0.15 * j[1], 0))
            long = tall * (1 + 0.28 * j[2]) * (1.15 if abs(math.sin(a)) > 0.6 else 0.9)
            n = unit(UP + o * 0.5)
            fat = 0.054 + 0.010 * j[3]
            out.append(strand("mantle", [(*(p - way * 0.03), fat * 0.7), (*(p + way * long * 0.30 + UP * 0.012), fat), (*(p + way * long * 0.68 + UP * 0.010), fat * 0.62), (*(p + way * long), 0.002)], grey, 4, 0.38, tuple(n), 0.88 + 0.08 * ((i * 3 + row) % 4)))
    return out


def antlers():
    out = []
    rng = np.random.default_rng(2)
    def branch(line, r0, r1, burn, seed):
        line = [vec(*p) for p in line]
        m = len(line)
        points = [(*p, mix(r0, r1, i / (m - 1)) * rng.uniform(0.92, 1.10)) for i, p in enumerate(line)]
        out.append(strand("antlers", points, HORN, 6, 0.85, (1, 0.05, 0.1), 1.0, False, 2))
        tip, way = line[-1], unit(line[-1] - line[-2])
        if burn:
            out.append(strand("antlers", [(*(tip - way * 0.030), r1 * 1.18), (*(tip + way * burn * 0.30), r1 * 1.25), (*(tip + way * burn * 0.68 + UP * 0.012), r1 * 0.75), (*(tip + way * burn + UP * 0.040), 0.001)], FIRE, 5, 0.85, (1, 0.05, 0.1), 1, True))
        else:
            out.append(strand("antlers", [(*(tip - way * 0.006), r1 * 1.0), (*(tip + way * 0.060 + UP * 0.012), 0.002)], HORN[1:], 5, 0.85, (1, 0.05, 0.1)))
    for _, y in both():
        branch(((0.110, y * 0.070, 2.125), (0.075, y * 0.170, 2.205), (0.045, y * 0.300, 2.250), (0.035, y * 0.430, 2.305), (0.050, y * 0.530, 2.420), (0.085, y * 0.575, 2.550)), 0.046, 0.026, 0.20, 1)
        branch(((0.060, y * 0.220, 2.225), (0.115, y * 0.235, 2.320), (0.150, y * 0.225, 2.400)), 0.028, 0.014, 0, 2)
        branch(((0.040, y * 0.345, 2.265), (0.070, y * 0.350, 2.400), (0.110, y * 0.330, 2.500)), 0.029, 0.015, 0.10, 3)
        branch(((0.035, y * 0.440, 2.310), (0.015, y * 0.570, 2.350), (0.010, y * 0.680, 2.440)), 0.030, 0.018, 0.16, 4)
        branch(((0.045, y * 0.500, 2.380), (-0.040, y * 0.560, 2.470), (-0.075, y * 0.575, 2.550)), 0.024, 0.014, 0.11, 5)
        branch(((0.055, y * 0.265, 2.235), (-0.030, y * 0.330, 2.270), (-0.090, y * 0.400, 2.300)), 0.022, 0.012, 0, 6)
        out.append(hoop("antlers", (0.108, y * 0.078, 2.133), (-0.35, y, 0.8), 0.044, 0.012, 7, 4, HORN[1]))
    return out


def rags(seed, a0, a1, top, r, flare, long, teeth):
    jag = np.random.default_rng(seed).uniform(0.25, 1, 40)
    def f(u, v):
        a = np.radians(a0 + (a1 - a0) * u)
        q = u * teeth
        torn = np.abs((q % 1) * 2 - 1) * np.interp(q, np.arange(40), jag)
        w = 0.016 * np.sin(a * 7 + seed) * v
        return np.stack([-0.014 + np.cos(a) * (r[0] + flare * v + w), np.sin(a) * (r[1] + flare * v + w), top - long * v + 0.11 * torn * smooth(0.70, 1, v)], 1)
    return f


def wraps():
    """Cloth thrown around the hips and across."""
    out = []
    for i, (z, tilt, r, k) in enumerate(((1.085, 0.05, 0.0, 1.0), (1.045, -0.09, 0.010, 0.86), (1.005, 0.06, 0.020, 1.06))):
        def f(u, v, z=z, tilt=tilt, r=r):
            a = u * math.tau
            bulge = 0.016 * np.sin(v * math.pi)
            return np.stack([-0.014 + np.cos(a) * (0.134 + r + bulge), np.sin(a) * (0.176 + r + bulge), z + 0.034 - 0.068 * v + tilt * np.sin(a + 0.4) * 0.6], 1)
        out.append(cloth("belts", f, 19, (0, 0.5, 1), 0.014, RAG * k, CLOTH * 0.6, HEM * k, True))
    return out


def pieces_near(made, part):
    """The closest place on the flat pieces of a part."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    v, f = [], []
    for p in made:
        if p.part == part and not p.glow:
            f += [tuple(i + len(v) for i in one) for one in p.f]
            v += p.v.tolist()
    tree = BVHTree.FromPolygons(v, f)
    return lambda _part, p: [tuple(q) for q in tree.find_nearest(Vector([float(x) for x in p]))[:2]]


def parts():
    chest, face, limbs = torso(), skull(), arms()
    shapes = [(chest, 1500, True), (face, 1500, True), (jaw(), 260, True), (limbs, 2100, False), (legs(), 1300, True)]
    made = bark() + mantle() + antlers() + wraps()
    made.append(cloth("tails", rags(3, 52, 308, 1.02, (0.158, 0.200), 0.145, 0.400, 9), 37, (0, 0.25, 0.55, 0.80, 1), 0.012, CLOTH * 1.25, CLOTH * 0.5, RAG, True))
    def flap(u, v):
        w = (u - 0.5) * (0.235 - 0.115 * v ** 2)
        torn = np.abs(((u * 3) % 1) * 2 - 1)
        return np.stack([0.148 + 0.075 * v - 0.30 * w ** 2 * 4 + 0.010 * np.sin(u * 9) * v, w + 0.012 * v, 1.030 - 0.540 * v - 0.10 * (1 - np.abs(u * 2 - 1)) * v + 0.060 * torn * smooth(0.7, 1, v)], 1)
    made.append(cloth("flap", flap, 7, (0, 0.25, 0.5, 0.75, 1), 0.012, RAG * 0.95, CLOTH * 0.6, HEM, True))
    for s in (1, -1):
        eye, out_ = vec(0.254, s * 0.092, 2.044), unit((0.90, s * 0.42, 0.02))
        made.append(dome("eyes", eye, tuple(out_), (0, 0, 1), 0.034, 0.031, 0.030, [(90, VIOLET[0] * 0.55), (70, VIOLET[0]), (44, VIOLET[1]), (20, VIOLET[3]), (0, rgb("#ffffff"))], True, 9))
        for i in range(4):  # teeth
            p = vec(0.335 + 0.026 * i, s * (0.062 - 0.008 * i), 1.868 - 0.025 * i)
            made.append(strand("teeth", [(*p, 0.011), (*(p + vec(-0.006, 0, -0.026)), 0.009), (*(p + vec(-0.010, 0, -0.036)), 0.003)], [PALE, PALE, BONE], 4, 0.8, (0, 1, 0)))
    f = lambda *points: [(float(chest.front(y, z, start=0.45)[0]), y, z) for y, z in points]
    hot = [FIRE[0], FIRE[2], FIRE[3], FIRE[2], FIRE[0]]
    dim = [FIRE[0] * 0.8, FIRE[1], FIRE[2], FIRE[1], FIRE[0] * 0.8]
    def last(near):
        out = [gash("torso", f((0.010, 1.700), (-0.012, 1.620), (0.012, 1.540), (-0.008, 1.450), (0.010, 1.360), (0.0, 1.285)), near, 0.034, hot)]
        for s in (1, -1):
            for r, line in ((0.020, ((0.010, 1.515), (0.080, 1.512), (0.150, 1.535), (0.215, 1.580))), (0.017, ((0.012, 1.416), (0.075, 1.410), (0.150, 1.435))), (0.013, ((0.010, 1.322), (0.060, 1.318), (0.115, 1.335))), (0.014, ((0.060, 1.625 + 0.01 * s), (0.110, 1.598), (0.170, 1.612)))):
                out.append(gash("torso", f(*[(s * y, z) for y, z in line]), near, r, dim))
        for name, y in both():  # embers between the slabs
            a, e, w = ARMS[name]
            d2 = unit(w - e)
            out.append(gash("fore_" + name, [e + d2 * t + vec(0.10, y * 0.035, 0.03) for t in (0.06, 0.12, 0.18, 0.24)], pieces_near(made, "fore_" + name), 0.016, dim))
            out.append(gash("arm_" + name, [a + vec(0.20, y * (-0.05 + 0.040 * i), 0.075 - 0.030 * i) for i in range(4)], pieces_near(made, "arm_" + name), 0.019, dim))
            out.append(gash("shin_" + name, [(0.25, y * 0.186, 0.45 - 0.055 * i) for i in range(4)], pieces_near(made, "shin_" + name), 0.013, dim))
        return out
    return shapes, made, last, []


def colour(part, p, n):
    x, y, z = p.T
    if part == "skull":
        c = shade(BONE, PALE, n, 0.55, 0.45, -0.5, 0.8)
        for s in (1, -1):
            d = np.linalg.norm((p - vec(0.305, s * 0.112, 2.047)) / vec(0.078, 0.072, 0.056), axis=1)
            hole = (d < 1.05) & (p[:, 1] * s > 0.02)
            c[hole] = HOLLOW
            nose = np.linalg.norm((p - vec(0.452, s * 0.022, 1.852)) / vec(0.050, 0.019, 0.070), axis=1) < 0.95
            c[nose] = rgb("#3a2a34")
        low = smooth(1.80, 1.69, z)[:, None]
        return mix(c, rgb("#8a7258"), low * 0.45)
    if part == "jaw":
        return shade(rgb("#75664f"), BONE * 1.1, n)
    if part == "torso":
        c = shade(CHAR, mix(BARK, ASH, 0.45), n, 0.5, 0.5, -0.45, 0.95)
        hot = np.clip(1 - np.hypot(y / 0.07, (z - 1.50) / 0.22), 0, 1) * (x > 0.05)
        return mix(c, rgb("#c0481c"), (hot * 0.55)[:, None])
    return shade(CHAR * 1.1, mix(BARK, ASH, 0.55), n, 0.5, 0.5, -0.45, 0.95)


def skeleton():
    hang = {"cloth_fl": around(65, 0.15, 0.18, 1.02), "cloth_bl": around(135, 0.15, 0.18, 1.02), "cloth_br": around(225, 0.15, 0.18, 1.02), "cloth_fr": around(295, 0.15, 0.18, 1.02), "cloth_f": (0.15, 0, 1.03)}
    return bones(ARMS, 1.02, (0.100, 0, 1.88), (0.0, 0.120, 0.96), (0.060, 0.172, 0.585), hang)


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("skull", "jaw", "antlers", "eyes", "teeth"):
        return {"head": one}
    if part[:4] in ("arm_", "fore", "leg_", "shin"):
        return {part: one}
    if part == "torso":
        w = smooth(1.82, 1.93, z)
        return {"head": w, "body": 1 - w}
    if part == "arms":
        out = {}
        for name, s in both():
            a, e, w = ARMS[name]
            m = 1.0 * ((y > 0) == (s > 0))
            fore = smooth(-0.035, 0.035, (p - e) @ unit(unit(e - a) + unit(w - e))) * m
            out["arm_" + name], out["fore_" + name] = m - fore, fore
        return out
    if part == "legs":
        return leg_weights(p, 1.5, 0.585, 0.04)
    if part == "tails":
        return sector_weights(p, ("cloth_fl", "cloth_bl", "cloth_br", "cloth_fr"), (112, 180, 248, 360), 1.02, 0.10)
    if part == "flap":
        w = smooth(0.0, 0.08, 1.02 - z)
        return {"cloth_f": w, "body": 1 - w}
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "torso":
        return (z < 1.00) | (z > 1.99)
    if part == "legs":
        return z > 1.00
    return np.zeros(len(p), bool)
