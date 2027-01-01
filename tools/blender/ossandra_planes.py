"""Ossandra in clean planes: a lady of the last dance, in bones and plum silk, with a ring of vertebrae. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, bones, boot, cloth, ear, frame, free, grip, hand, hoop, kite, leg_weights, limb_weights, lock, plate, rope, sector_weights, shade, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, spline, tube, unit, vec

HELD = {"fan": ("arms",)}
H = Head(0.325, (0.030, 0, 1.790))
H.set_eyes((0.216, 0.126, 0.000), 0.096, 0.044, 0.032, 0.022)
SKIN, PALE = rgb("#857b9e"), rgb("#d4cae4")
BONE, IVORY, OLD = rgb("#c4ae8a"), rgb("#f4e8cc"), rgb("#8a7456")
PLUM, SILK, NIGHT = rgb("#5a1c4c"), rgb("#642653"), rgb("#2a0c2a")
INK = (rgb("#0e0b16"), rgb("#2a2436"), rgb("#5c5078"))
GLOVE, SHEEN = rgb("#14101c"), rgb("#4c4262")
GHOST, GLARE = rgb("#6a2ad8"), rgb("#a878f4")
TORSO = [(0.96, 0.124, 0.172, -0.008), (1.05, 0.106, 0.148, -0.004), (1.15, 0.080, 0.106, 0.004), (1.27, 0.094, 0.130, 0.010), (1.39, 0.100, 0.148, 0.006), (1.48, 0.082, 0.154, -0.004), (1.545, 0.056, 0.102, -0.010), (1.60, 0.044, 0.056, -0.012)]
HOLD, AXIS, FAT = vec(0.235, -0.400, 1.440), unit((0.10, -0.28, 0.95)), 0.0150
ARMS = {"l": (vec(-0.004, 0.166, 1.475), vec(0.040, 0.315, 1.265), vec(0.245, 0.410, 1.230)),
        "r": (vec(-0.004, -0.166, 1.475), vec(0.050, -0.365, 1.265), None)}
ARMS["r"] = (*ARMS["r"][:2], grip(Shape(""), HOLD, AXIS, FAT, (0.10, -1, -0.25), 1.00, -1))
ROWS = spline(TORSO, 8)
ROWS = ROWS[np.argsort(ROWS[:, 0])]


def on(a, z, more=0.0):
    """A point of the body at angle a (0 = front) and height z, and the way out of it."""
    rx, ry, cx = (float(np.interp(z, ROWS[:, 0], ROWS[:, i])) for i in (1, 2, 3))
    return vec(cx + math.cos(a) * (rx + more), math.sin(a) * (ry + more), z), unit((math.cos(a) / rx, math.sin(a) / ry, 0))


def head():
    s = Shape("skin", step=0.0023)
    s.add(H.ball((-0.075, 0, 0.150), (0.380, 0.300, 0.340)))
    s.add(H.ball((0.085, 0, -0.080), (0.255, 0.200, 0.295)), 0.10)
    for y in (1, -1):
        s.add(H.tube([(-0.05, y * 0.204, -0.12, 0.046), (0.02, y * 0.164, -0.270, 0.042), (0.17, y * 0.058, -0.380, 0.037), (0.25, 0, -0.400, 0.037)]), 0.055)
        s.add(H.ball((0.204, y * 0.172, -0.078), (0.078, 0.076, 0.046)), 0.026)  # high cheekbones
    s.add(H.ball((0.272, 0, -0.390), (0.046, 0.046, 0.040)), 0.022)
    s.add(H.ball((0.222, 0, -0.266), (0.106, 0.124, 0.110)), 0.030)
    for y in (1, -1):
        s.add(H.tube([(0.312, y * 0.03, 0.088, 0.024), (0.296, y * 0.13, 0.120, 0.026), (0.212, y * 0.220, 0.098, 0.024)]), 0.024)
        s.cut(H.ball((0.345, y * 0.130, 0.000), (0.085, 0.100, 0.064)), 0.016)
    s.add(H.tube([(0.302, 0, 0.070, 0.023), (0.344, 0, -0.020, 0.016), (0.392, 0, -0.112, 0.019)]), 0.013)
    for y in (1, -1):
        s.add(H.ball((0.350, y * 0.026, -0.130), (0.029, 0.018, 0.017)), 0.008)
    s.cut(H.tube([(0.284, 0.096, -0.222, 0.004), (0.322, 0.035, -0.256, 0.007), (0.330, 0, -0.254, 0.007), (0.322, -0.035, -0.254, 0.007), (0.280, -0.102, -0.212, 0.004)]), 0.004)
    H.add_lids(s, 0.007, 0.011)
    s.add(tube([(-0.014, 0, 1.52, 0.056), (-0.012, 0, 1.60, 0.049), (0.0, 0, 1.70, 0.049)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.095, 0, 0.175), (0.392, 0.326, 0.345)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.325 + 0.8 * np.maximum(0, np.abs(y) - 0.10), 0.02 - x), np.maximum(z - 0.02, -0.06 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def updo():
    """Everything drawn up into a knot; the nape is covered too."""
    out = []
    c, big = vec(-0.095, 0, 0.175), vec(0.398, 0.334, 0.360)
    at = lambda x, y, z, k=1.0: c + unit((x, y, z)) * big * k
    knot = vec(-0.270, 0, 0.590)
    for i in range(22):  # from all around the hairline to the knot
        a = (i + 0.5) / 22 * math.tau
        x, y = math.cos(a), math.sin(a)
        low = float(np.interp(x, (-0.7, -0.45, 0.05, 0.40, 0.75), (-0.52, -0.30, -0.16, 0.22, 0.42)))
        root = at(x, y, low, 0.985)
        w = 0.074 + 0.010 * ((i * 5) % 3)
        k1, k2 = at(x * 0.95 - 0.05, y, max(low + 0.38, 0.30), 1.05 + 0.05 * (i % 2)), at(x * 0.45 - 0.32, y * 0.5, 0.86, 1.06)
        points = [(*root, 0.050), (*k1, w), (*k2, w * 0.92), (*(knot + vec(x * 0.07, y * 0.07, -0.09)), 0.046)]
        out.append(lock(H, c, points, INK, k=0.85 + 0.35 * ((i * 4) % 7) / 6, flat=0.45, up=(x, y, 0.35)))
    for i in range(9):  # the knot: strands that go around one another
        a = i / 9 * math.tau
        points = []
        for t in range(5):
            q = a + t * 0.42
            r = 0.165 * math.sin((t + 0.6) / 5.2 * math.pi)
            points.append((*(knot + vec(math.cos(q) * r, math.sin(q) * r, -0.13 + 0.080 * t)), (0.056, 0.090, 0.098, 0.084, 0.036)[t]))
        out.append(lock(H, tuple(knot - vec(0, 0, 0.2)), points, INK, k=0.85 + 0.35 * (i % 3) / 2, flat=0.62, up=(math.cos(a + 0.8), math.sin(a + 0.8), 0.2)))
    for s in (1, -1):  # loose strands beside the face
        for x, y, z, long, w in ((0.13, 0.250, 0.22, 0.66, 0.042),):
            points = [(x, s * y, z, 0.022), (x + 0.03, s * (y + 0.050), z - long * 0.25, w), (x - 0.01, s * (y + 0.018), z - long * 0.55, w * 0.9), (x + 0.03, s * (y + 0.045), z - long * 0.82, w * 0.6), (x + 0.005, s * (y + 0.015), z - long, 0.003)]
            out.append(lock(H, c, points, INK, k=1.0, flat=0.5, up=(0.3, s, 0)))
        points = [(0.10, s * 0.02, 0.535, 0.040), (0.262, s * 0.085, 0.420, 0.062), (0.262, s * 0.200, 0.270, 0.052), (0.190, s * 0.268, 0.130, 0.030), (0.080, s * 0.305, 0.080, 0.004)]
        out.append(lock(H, c, points, INK, k=1.15, flat=0.40))
    return out


def bone(part, a, b, r, colour=IVORY, glow=False):
    """A shaft with a knuckle at each end."""
    a, b = vec(*a), vec(*b)
    points = [(*(a + (b - a) * t), r * k) for t, k in ((0, 0.9), (0.07, 1.9), (0.17, 1.5), (0.28, 0.85), (0.72, 0.85), (0.83, 1.5), (0.93, 1.9), (1, 0.9))]
    v, f, t = rope(points, 6)
    tone = np.where((np.abs(t - 0.5) > 0.24)[:, None], colour, colour * 0.84)
    return Piece(part, v, f, tone, glow)


def dress_top():
    s = Shape("bodice", step=0.0034)
    s.add(loft(TORSO, 0.011))
    for y in (1, -1):
        s.add(ball((0.066, y * 0.062, 1.372), (0.062, 0.066, 0.068)), 0.032)
    def high(p):  # a heart-shaped edge in front, lower on the back
        a = np.abs(np.arctan2(p[:, 1], p[:, 0]))
        y = np.abs(p[:, 1])
        front = 1.398 + 0.044 * np.exp(-((y - 0.070) / 0.036) ** 2) + 0.02 * smooth(0.09, 0.14, y)
        top = np.where(a < 1.5, front, mix(front, 1.370, smooth(1.5, 2.6, a)))
        return (top - p[:, 2])
    s.cut((high, vec(-0.3, -0.3, 1.34), vec(0.3, 0.3, 1.7)), 0.003)
    return s


def bare():
    s = Shape("arms", step=0.0025)
    s.add(loft(TORSO))
    for name, (a, e, w) in ARMS.items():
        y = 1 if name == "l" else -1
        d, d2 = unit(e - a), unit(w - e)
        s.add(tube([(-0.008, y * 0.06, 1.540, 0.034), (-0.006, y * 0.112, 1.520, 0.042), (*a, 0.050)], 4), 0.025)
        s.add(tube([(*a, 0.050), (*(a + (e - a) * 0.45), 0.043), (*e, 0.037), (*(e + (w - e) * 0.35), 0.040), (*w, 0.026)], 5), 0.022)
        s.add(tube([(*(a + (e - a) * 0.50), 0.047), (*(a + (e - a) * 0.56), 0.046)], 1), 0.0)  # the edge of the glove
    grip(s, HOLD, AXIS, FAT, (0.10, -1, -0.25), 1.00, -1)
    free(s, HOLD, AXIS, FAT + 0.003)
    a, e, w = ARMS["l"]
    hand(s, w, unit((0.90, 0.30, 0.02)), (-0.10, -0.15, 1), ((0.10, 0.12, 0.10), (0.16, 0.20, 0.16), (0.24, 0.30, 0.2), (0.34, 0.40, 0.3)), (0.22, 0.08, 0.08, 0.26), 1, 1.02)
    return s


def legs():
    s = Shape("trousers", step=0.0044)
    for y in (1, -1):
        s.add(tube([(-0.006, y * 0.080, 0.96, 0.084), (0.006, y * 0.094, 0.70, 0.074), (0.014, y * 0.100, 0.50, 0.058), (-0.006, y * 0.100, 0.28, 0.048)], 5), 0.02)
    return s


def boots():
    s = Shape("boots", step=0.0038)
    for y in (1, -1):
        boot(s, y * 0.100, 0.84, 0.34, 0.060)
    return s


def gown(more=0.0):
    """Wide to the ground, in deep folds, a little raised in front."""
    def f(u, v):
        a = np.radians(180 + 360 * u)
        k = v ** 1.20
        fold = np.sin(a * 9 + 0.7) * 0.7 + np.sin(a * 5 - 1.0) * 0.3
        r = 0.420 * k + 0.052 * fold * smooth(0.12, 1, v) + more
        top = 1.085
        long = 1.045 - 0.135 * np.exp(-((((a + math.pi) % math.tau) - math.pi) / 0.75) ** 2)
        z = top - long * v + 0.016 * fold * smooth(0.5, 1, v)
        return np.stack([-0.004 - 0.035 * k + np.cos(a) * (0.106 + r), np.sin(a) * (0.144 + r), z], 1)
    return f


def skirt():
    out = []
    p = cloth("gown", gown(), 54, (0, 0.10, 0.24, 0.42, 0.62, 0.82, 0.955, 1), 0.012, SILK, NIGHT * 1.3, SILK * 1.25, True)
    middle = np.array([p.v[list(f)].mean(0) for f in p.f])
    a = np.arctan2(middle[:, 1], middle[:, 0])
    fold = np.sin(a * 9 + 0.7) * 0.7 + np.sin(a * 5 - 1.0) * 0.3
    tone = (0.86 + 0.24 * fold)[:, None] * mix(1.10, 0.80, np.clip((1.05 - middle[:, 2]), 0, 1))[:, None]
    p.c = np.clip(p.c * tone, 0, 1)
    out.append(p)
    f = gown(0.014)
    n = 18
    for i in range(n):  # bones along the hem, every third one stands
        u = (i + 0.5) / n
        du = 0.34 / n
        if i % 3 == 1:
            q = f(np.array([u, u], F), np.array([0.79, 0.93], F))
        else:
            q = f(np.array([u - du, u + du], F), np.array([0.885, 0.925 if i % 2 else 0.875], F))
            o = unit((q[0] + q[1]) * vec(1, 1, 0))
            q = q + o * 0.020
        out.append(bone("gown", q[0], q[1], 0.0125))
    return out


def ribs():
    """What holds the dress: ribs around the waist, plates on the hips, a collar of ribs behind the neck."""
    out = []
    looks = [IVORY, BONE * 1.08, OLD]
    for s in (1, -1):
        for k in range(5):
            z0 = 1.292 - 0.047 * k
            line = []
            for t in np.linspace(0, 1, 9):
                p, n = on(s * (0.05 + 2.75 * t), z0 + 0.045 * math.sin(t * math.pi * 0.62) - 0.008 * k * t, 0.018)
                line.append((*p, 0.0145 * (1 - 0.45 * t)))
            out.append(strand("ribs", line, looks, 5, 0.62, (0, 0, 1)))
        # the shoulders: a big plate and a beak over it
        a = ARMS["l" if s > 0 else "r"][0]
        part = "pauldron_" + ("l" if s > 0 else "r")
        d = unit(vec(0, s * 0.9, -0.40))
        top = a + vec(-0.004, s * -0.040, 0.034)
        for k in range(2):
            out.append(plate(part, top + d * 0.050 * k, top + d * (0.050 * k + 0.085), 0.070 + 0.006 * k, 0.094 + 0.004 * k, (0.05, s * 0.30, 1), 84, 7, BONE * (1.12 - 0.12 * k), IVORY, 0.011))
        for x in (0.040, -0.045):
            out.append(strand(part, [(*(top + vec(x, 0, 0.055)), 0.016), (*(top + vec(x * 1.3, s * 0.055, 0.085)), 0.024), (*(top + vec(x * 1.5, s * 0.125, 0.078)), 0.015), (*(top + vec(x * 1.6, s * 0.190, 0.112)), 0.001)], [BONE, IVORY, IVORY], 5, 0.6, (0, 0, 1)))
        for i in range(5):  # the collar
            q = math.radians(74 + 24 * i)
            root = vec(-0.014 + math.cos(q) * 0.070, s * math.sin(q) * 0.094, 1.535 + 0.006 * i)
            o = unit((math.cos(q) * 0.9 - 0.25, s * math.sin(q), 0))
            tall = 0.255 + 0.032 * i - (0.03 if i == 4 else 0)
            out.append(strand("ribs", [(*(root - o * 0.012), 0.012), (*(root + o * 0.078 + vec(0, 0, 0.050)), 0.0185), (*(root + o * 0.145 + vec(0, 0, tall * 0.48)), 0.0175), (*(root + o * 0.160 + vec(0, 0, tall * 0.80)), 0.0130), (*(root + o * 0.128 + vec(0, 0, tall * 1.10)), 0.001)], [BONE * 0.9, IVORY, IVORY, BONE * 1.1], 5, 0.62, tuple(o)))
    for i in range(10):  # the hips
        q = (i + 0.5) / 10 * math.tau
        p, n = on(q, 1.052, 0.026)
        wide = 0.046 + 0.010 * abs(math.sin(q))
        out.append(kite("ribs", p + n * 0.016, n + vec(0, 0, 0.35), (n[0] * -0.4, n[1] * -0.4, 1), wide, 0.060, 0.115, 0.020, BONE * (1.10 if i % 2 else 0.98), IVORY))
    spine = [(*on(0, z, 0.022 + m)[0], r) for z, m, r in ((1.345, 0.008, 0.008), (1.29, 0.0, 0.017), (1.20, 0.0, 0.018), (1.12, 0.0, 0.018), (1.02, 0.016, 0.016), (0.955, 0.034, 0.002))]
    out.append(strand("ribs", spine, [IVORY, IVORY, BONE * 1.1], 5, 0.7, (1, 0, 0)))
    for z in np.arange(1.10, 1.37, 0.045):  # the back
        p, n = on(math.pi, float(z), 0.014)
        out.append(kite("ribs", p, n, (0, 0, 1), 0.030, 0.022, 0.030, 0.018, BONE * 1.05, IVORY))
    return out


def needles():
    out = []
    for s in (1, -1):
        a, b = H.h(-0.290, s * 0.480, 0.810), H.h(-0.220, -s * 0.400, 0.470)
        v, f, t = rope([(*a, 0.0085), (*b, 0.0060), (*(vec(*b) + (vec(*b) - vec(*a)) * 0.10), 0.001)], 5)
        out.append(Piece("hair", v, f, IVORY))
        d = unit(vec(*a) - vec(*b))
        for w in (1, -1):
            k = vec(*a) + vec(0, 0, 1) * w * 0.011
            v, f, _ = rope([(*(k - d * 0.014), 0.008), (*k, 0.0155), (*(k + d * 0.014), 0.008)], 6)
            out.append(Piece("hair", v, f, IVORY * 1.04))
    return out


def fan():
    """Thirteen long bones on one pin, a knuckle at every end."""
    out = []
    n = unit(vec(1, 0.25, 0) - AXIS * float(vec(1, 0.25, 0) @ AXIS))
    side = np.cross(n, AXIS)
    v, f, t = rope([(*(HOLD - AXIS * 0.085), FAT * 0.5), (*(HOLD - AXIS * 0.075), FAT * 1.35), (*(HOLD - AXIS * 0.055), FAT), (*(HOLD + AXIS * 0.075), FAT)], 8)
    out.append(Piece("fan", v, f, OLD * 1.1))
    pin = HOLD - AXIS * 0.010
    m = 13
    half = math.radians(66)
    def at(r, q, up=0.0):
        return pin + (AXIS * math.cos(q) + side * math.sin(q)) * r + n * up
    for i in range(m):
        q = (i / (m - 1) * 2 - 1) * half
        w = half / (m - 1)
        lift = 0.0045 * (1 if i % 2 else -1)
        edge = [(0.088, 0.55), (0.200, 0.86), (0.330, 0.98), (0.372, 0.62), (0.415, 0.0), (0.372, -0.62), (0.330, -0.98), (0.200, -0.86), (0.088, -0.55)]
        k = len(edge)
        low = [at(r, q + w * t, lift - 0.0030) for r, t in edge]
        high = [at(r, q + w * t, lift + 0.0030) for r, t in edge]
        mid = [at(0.10, q, lift + 0.008), at(0.335, q, lift + 0.011), at(0.10, q, lift - 0.008), at(0.335, q, lift - 0.011)]
        v = low + high + mid
        f = [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)]
        c = [IVORY] * k
        tone = BONE * (1.16 if i % 2 else 1.02)
        for base, a, b, way in ((k, 2 * k, 2 * k + 1, 1), (0, 2 * k + 2, 2 * k + 3, -1)):
            for face in ((0, 1, a), (1, 2, b, a), (2, 3, b), (3, 4, b), (4, 5, b), (5, 6, b), (6, 7, a, b), (7, 8, a), (8, 0, a)):
                one = tuple(base + j if j < k else j for j in face)
                f.append(one if way > 0 else one[::-1])
                c.append(tone if face[0] < 4 else tone * 0.84)
        out.append(Piece("fan", v, f, np.array(c)))
    for r, tone in ((0.150, GHOST), (0.262, GHOST)):  # cords of violet light between them
        for up in (0.0115, -0.0115):
            v, f, _ = rope([(*at(r, q, up), 0.0036) for q in np.linspace(-half, half, m)], 4)
            out.append(Piece("fan", v, f, mix(tone, GLARE, 0.4), True))
    return out


def dance():
    """The ring of glowing vertebrae around her."""
    out, n = [], 32
    tilt = 0.30
    c = vec(0, 0, 1.050)
    x, y, up = vec(math.cos(tilt), 0, math.sin(tilt)), vec(0, 1, 0), vec(-math.sin(tilt), 0, math.cos(tilt))
    for i in range(n):
        q = i / n * math.tau
        o = x * math.cos(q) + y * math.sin(q)
        d = -x * math.sin(q) + y * math.cos(q)
        at = c + o * 0.800
        v, f, t = rope([(*(at - d * 0.050), 0.028), (*(at - d * 0.030), 0.037), (*(at + d * 0.030), 0.037), (*(at + d * 0.050), 0.028)], 6)
        out.append(Piece("ring", v, f, mix(GHOST, GLARE, (0.25 + 0.5 * (np.arange(len(f)) % 3 == 0))[:, None]), True))
        for w, long in ((up, 0.085), (unit(o - up * 0.7), 0.064), (unit(-o - up * 0.7), 0.064)):
            v, f, _ = rope([(*(at + w * 0.022), 0.020), (*(at + w * long - d * 0.012), 0.004)], 4)
            out.append(Piece("ring", v, f, GLARE, True))
    return out


def parts():
    skin, body, arms = head(), dress_top(), bare()
    front = H.front(skin)
    shapes = [(skin, 1700, True), (scalp(), 240, True), (body, 900, False), (arms, 1900, False), (legs(), 260, True), (boots(), 560, True)]
    made = H.eyes([(85, 34, "#f0eafa", False), (34, 28, "#2a1440", False), (28, 12, "#9a3cff", True), (12, 9, "#d8a4ff", True), (9, 0, "#160a24", True)])
    made += H.lashes(front, "#0e0a14", 1.15, 0.036)
    made += H.line(front, [(0.040, 0.092, 0.008), (0.085, 0.128, 0.014), (0.145, 0.164, 0.014), (0.205, 0.172, 0.009), (0.262, 0.146, 0.003)], "#14101c", 0.6, 4, 0.004)
    made += H.line(front, [(0.0, -0.238, 0.012), (0.022, -0.232, 0.013), (0.062, -0.236, 0.008), (0.102, -0.214, 0.002)], "#5a1038", 0.7, 4, 0.0)
    made += H.line(front, [(0.0, -0.274, 0.018), (0.035, -0.270, 0.016), (0.078, -0.242, 0.004)], "#7a1a4c", 0.8, 4, 0.0)
    made += H.line(front, [(0.0, -0.254, 0.005), (0.050, -0.248, 0.006), (0.106, -0.212, 0.002)], "#220818", 0.6, 4, 0.001)
    made += updo() + needles() + ribs() + skirt() + fan() + dance()
    for name in ("l", "r"):  # a small bone ring where each glove ends
        a, e, _w = ARMS[name]
        d = unit(e - a)
        made.append(hoop("gold_" + name, a + (e - a) * 0.54, d, 0.046, 0.0050, 9, 4, BONE * 1.1))
    for s in (1, -1):  # plates on the boots, earrings
        m = s * 0.100
        made.append(kite("boot_trim", (0.056, m, 0.250), (1, 0, 0.05), (0, 0, 1), 0.050, 0.090, 0.110, 0.022, BONE, IVORY))
        made.append(kite("boot_trim", (0.095, m + s * 0.008, 0.076), (0.65, 0, 1), (1, 0, -0.5), 0.044, 0.062, 0.050, 0.016, BONE * 1.05, IVORY))
        made.append(ear("eyes", H.h(-0.045, s * 0.292, -0.060), H.h(-0.120, s * 0.372, 0.130), (1, s * 0.5, 0.0), 0.040 * 0.9, mix(SKIN, PALE, 0.55), rgb("#7a6488"), 0.008))
        made.append(bone("hair", H.h(0.015, s * 0.262, -0.150), H.h(0.020, s * 0.268, -0.300), 0.0050))
    return shapes, made, lambda near: [], []


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms"):
        c = shade(SKIN, PALE, n, 0.45, 0.55, -0.6, 0.7)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            lid = (q[0] > 0.1) & (a > 0.040) & (a < 0.240) & (q[2] > 0.010) & (q[2] < 0.088)
            c[lid] = mix(c[lid], rgb("#5a2a7a"), 0.60)
            c = mix(c, rgb("#a8709c"), (0.35 * np.exp(-(((a - 0.19) / 0.05) ** 2 + ((q[2] + 0.13) / 0.05) ** 2)) * (q[0] > 0.1))[:, None])
        else:
            for name, (a, e, _w) in ARMS.items():
                mine = (y > 0) == (name == "l")
                glove = mine & ((p - a) @ unit(e - a) > 0.54 * float(np.linalg.norm(e - a))) & (np.abs(y) > 0.19)
                c[glove] = shade(GLOVE, SHEEN, n[glove], 0.6, 0.4, 0.0, 1.0)
        return c
    if part == "hair":
        return shade(INK[0], INK[1], n)
    if part == "bodice":
        return shade(OLD * 0.95, IVORY * 0.94, n, 0.5, 0.45, -0.5, 0.9)
    if part == "trousers":
        return shade(rgb("#1c1222"), rgb("#3c2a46"), n)
    c = shade(OLD * 0.9, IVORY * 0.95, n)
    c[z < 0.022] = rgb("#2a2018")
    return c


def skeleton():
    hang = {"gown_f": (0.09, 0, 1.06), "gown_l": (0, 0.13, 1.06), "gown_b": (-0.10, 0, 1.06), "gown_r": (0, -0.13, 1.06), "spin": (0, 0, 1.050)}
    return bones(ARMS, 1.02, (-0.004, 0, 1.64), (0, 0.084, 0.96), (0.014, 0.100, 0.500), hang)


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes"):
        return {"head": one}
    if part == "skin":
        w = smooth(1.58, 1.66, z)
        return {"head": w, "body": 1 - w}
    if part == "ring":
        return {"spin": one}
    if part == "fan":
        return {"fore_r": one}
    if part == "arms":
        return limb_weights(p, ARMS, TORSO, 0.0, 0.052, 0.026)
    if part[:5] == "gold_":
        return {"arm_" + part[-1]: one}
    if part[:9] == "pauldron_":
        return {"arm_" + part[-1]: 0.35 * one, "body": 0.65 * one}
    if part in ("trousers", "boots", "boot_trim"):
        return leg_weights(p, 0.92, 0.500, hard=part != "trousers")
    if part == "gown":
        return sector_weights(p, ("gown_f", "gown_l", "gown_b", "gown_r", "gown_f"), (45, 135, 225, 315, 360), 1.07, 0.22, 28)
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.14) & (q[2] > -0.05) | (q[2] > 0.42) | (z < 1.60)
    if part == "trousers":
        return (z < 0.30) | (z > 0.94)
    if part == "bodice":
        return z < 1.02
    if part == "arms":
        return (z < 1.34) & (np.abs(y) < 0.15)
    return np.zeros(len(p), bool)
