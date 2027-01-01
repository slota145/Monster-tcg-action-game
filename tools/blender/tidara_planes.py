"""Tidara in clean planes: a laughing pearl diver in sailcloth who surfs on Brumbo, half ray and half whale. Used by make_planes.py.
Brumbo has his own root bone (`brumbo`, and under it `ray_*`), so he can also go somewhere without her."""
import math
import numpy as np
from planes_kit import Head, Piece, cloth, dome, hand, hoop, kite, limb_weights, orb, rope, shade, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, spline, tube, unit, vec

HELD = {}
SIZE = 0.93
BACK = 0.455  # how high the back of Brumbo is where she stands
U = BACK - 0.11  # everything of hers is given as if she stood straight on the ground; her knees are bent
H = Head(0.358, (0.034, 0, 1.752 + U))
H.set_eyes((0.212, 0.132, 0.000), 0.106, 0.060, 0.042, 0.014)
SKIN, PALE = rgb("#54709c"), rgb("#a6c2de")
SAIL, CREAM, SEAM = rgb("#a58c62"), rgb("#ecd9ae"), rgb("#8a6a40")
COBALT, SILK = rgb("#232a78"), rgb("#4350b4")
ROPE, TWINE = rgb("#7a4e24"), rgb("#c08a48")
PEARL = (rgb("#a79fb0"), rgb("#efe6e2"), rgb("#ffffff"))
CORAL, BLUSH, SHELL = rgb("#c04c48"), rgb("#f08a78"), rgb("#f4cdb4")
MANE = [rgb("#1b2f92"), rgb("#2457c0"), rgb("#1f93cc"), rgb("#3fd0cc"), rgb("#a8eee8"), rgb("#f2fffc")]
NAVY, DEEP, BELLY = rgb("#3c4f8a"), rgb("#1b2348"), rgb("#a9b5c8")
STAR, GLARE = rgb("#1fe0d0"), rgb("#b8fff4")
TORSO = [(z + U, a, b, c) for z, a, b, c in ((0.93, 0.126, 0.174, -0.010), (1.02, 0.122, 0.174, -0.008), (1.11, 0.092, 0.124, 0.000), (1.19, 0.081, 0.108, 0.005), (1.29, 0.097, 0.136, 0.010), (1.39, 0.102, 0.150, 0.006), (1.48, 0.080, 0.150, -0.004), (1.545, 0.055, 0.098, -0.010), (1.60, 0.044, 0.055, -0.012))]
ROWS = spline(TORSO, 8)
ROWS = ROWS[np.argsort(ROWS[:, 0])]
ARMS = {"l": (vec(-0.004, 0.162, 1.475 + U), vec(-0.120, 0.375, 1.330 + U), vec(-0.250, 0.580, 1.340 + U)),
        "r": (vec(-0.004, -0.162, 1.475 + U), vec(0.175, -0.340, 1.405 + U), vec(0.405, -0.405, 1.500 + U))}
THIGH, CALF = 0.440, 0.420


def whale(s):
    """The whole beast without his mouth."""
    s.add(ball((0.430, 0, 0.275), (0.440, 0.400, 0.185)))
    s.add(ball((-0.06, 0, 0.285), (0.640, 0.340, 0.170)), 0.10)
    s.add(tube([(-0.40, 0, 0.290, 0.150), (-0.72, 0, 0.280, 0.100), (-1.02, 0, 0.320, 0.060), (-1.25, 0, 0.400, 0.040)], 5), 0.08)
    for y in (1, -1):
        s.add(tube([(0.140, y * 0.22, 0.275, 0.300), (0.100, y * 0.48, 0.265, 0.255), (0.010, y * 0.70, 0.290, 0.185), (-0.110, y * 0.88, 0.370, 0.110), (-0.240, y * 0.975, 0.490, 0.030)], 5, 0.20, (0, y * -0.25, 1)), 0.05)
        s.add(tube([(-1.20, y * 0.01, 0.390, 0.060), (-1.30, y * 0.14, 0.430, 0.085), (-1.43, y * 0.28, 0.490, 0.050), (-1.54, y * 0.35, 0.540, 0.010)], 4, 0.24, (0.3, 0, 1)), 0.02)
        s.add(tube([(-0.56, y * 0.12, 0.265, 0.080), (-0.68, y * 0.25, 0.235, 0.055), (-0.79, y * 0.33, 0.225, 0.010)], 3, 0.25, (0, 0, 1)), 0.02)
        s.add(ball((0.560, y * 0.285, 0.350), (0.120, 0.075, 0.062)), 0.05)  # brows over the eyes
    s.add(tube([(-0.50, 0, 0.400, 0.075), (-0.62, 0, 0.500, 0.045), (-0.72, 0, 0.560, 0.006)], 4, 0.25, (0, 1, 0)), 0.02)
    return s


WHOLE = whale(Shape("whole", step=0.0075))


def jaws(p):
    """How far around the head a point is (0 = the nose, 1 = a corner of the mouth), and the lower and upper edge of the mouth there."""
    a = np.abs(np.arctan2(p[:, 1], p[:, 0] - 0.30)) / math.radians(72)
    rise = 0.185 + 0.085 * np.clip(a, 0, 1.2) ** 2
    open_ = np.sqrt(np.maximum(0, 1 - np.clip(a, 0, 1) ** 2.4))
    return a, rise - 0.048 * open_, rise + 0.044 * open_


def brumbo():
    s = whale(Shape("brumbo", step=0.0075))
    def mouth(p):
        a, lo, hi = jaws(p)
        return np.maximum(np.maximum(np.maximum(p[:, 2] - hi, lo - p[:, 2]), (a - 1) * 0.3), np.maximum(-(WHOLE(p) + 0.085), 0.35 - p[:, 0]))
    s.cut((mouth, vec(0.34, -0.42, 0.10), vec(0.90, 0.42, 0.32)), 0.006)
    return s


def skin_of(place, way, far=0.6):
    """Where a ray meets Brumbo."""
    p, d = np.array([place], F), unit(way)
    for _ in range(90):
        p = p + d * float(np.clip(WHOLE(p)[0], -0.02, 0.05)) * 0.8
    g, _ = WHOLE.look(p)
    return p[0], unit(g[0])


def top_of(x, y):
    return skin_of((x, y, 0.75), (0, 0, -1))[0]


def leg(y, x, turn):
    """Hip, knee, ankle and the way of the toes: both feet stay on his back."""
    hip = vec(-0.006, y * 0.082, 0.950 + U)
    foot = top_of(x, y * 0.125)
    ankle = foot + vec(0, 0, 0.066)
    d = ankle - hip
    far = float(np.linalg.norm(d))
    c = (THIGH ** 2 + far ** 2 - CALF ** 2) / (2 * THIGH * far)
    out = unit(vec(1, y * 0.30, 0) - unit(d) * float(vec(1, y * 0.30, 0) @ unit(d)))
    knee = hip + unit(d) * THIGH * c + out * THIGH * math.sqrt(max(0, 1 - c * c))
    return hip, knee, ankle, unit((math.cos(turn), math.sin(turn), 0))


LEGS = {"l": leg(1, 0.235, math.radians(16)), "r": leg(-1, -0.290, math.radians(-38))}


def on(a, z, more=0.0):
    """A point of the body at angle a (0 = front) and height z, and the way out of it."""
    rx, ry, cx = (float(np.interp(z + U, ROWS[:, 0], ROWS[:, i])) for i in (1, 2, 3))
    return vec(cx + math.cos(a) * (rx + more), math.sin(a) * (ry + more), z + U), unit((math.cos(a) / rx, math.sin(a) / ry, 0))


WIDE = 0.106


def lips(y):
    """The upper and the lower edge of her open laugh: a nearly straight upper one, a deep round lower one."""
    t = np.clip(np.abs(y) / WIDE, 0, 1)
    up = -0.180 + 0.024 * t ** 2
    return up, up - 0.074 * (1 - t ** 2.6)


def laugh(s):
    """Opens the mouth in shape s and gives the upper teeth."""
    front = H.front(s)
    ys = np.linspace(-WIDE, WIDE, 13)
    face = np.array([front(y, -0.25) for y in ys])
    def f(p):
        x, y, z = H.back(p)
        up, lo = lips(y)
        return np.maximum(np.maximum(z - up, lo - z), np.maximum(np.abs(y) - WIDE, np.interp(y, ys, face) - 0.085 - x)) * H.S * 0.8
    s.cut((f, vec(*H.h(0.1, -WIDE, -0.36)), vec(*H.h(0.5, WIDE, -0.15))), 0.003)
    v, faces, c = [], [], []
    cut = np.linspace(-0.90, 0.90, 9) * WIDE
    for i, (a, b) in enumerate(zip(cut[:-1], cut[1:])):
        for y in (a + 0.0008, b - 0.0008):
            up, lo = lips(np.array([y]))
            x = float(np.interp(y, ys, face)) - 0.022
            low = max(float(up[0]) - 0.032, float(lo[0]) + 0.004)
            v += [H.h(x, y, float(up[0]) + 0.012), H.h(x + 0.002, y, low)]
        faces.append((4 * i, 4 * i + 1, 4 * i + 3, 4 * i + 2))
        c.append(rgb("#fffaf2") * (1.10 - 0.05 * (i % 2)))
    return [Piece("teeth", v, faces, np.array(c))]


def head():
    s = Shape("skin", step=0.0023)
    s.add(H.ball((-0.075, 0, 0.150), (0.380, 0.300, 0.340)))
    s.add(H.ball((0.085, 0, -0.050), (0.258, 0.214, 0.262)), 0.10)
    for y in (1, -1):
        s.add(H.tube([(-0.05, y * 0.190, -0.10, 0.044), (0.03, y * 0.122, -0.210, 0.035), (0.155, y * 0.040, -0.300, 0.030), (0.215, 0, -0.318, 0.028)]), 0.055)
        s.add(H.ball((0.196, y * 0.158, -0.100), (0.090, 0.088, 0.078)), 0.028)  # cheeks pushed up by the laugh
    s.add(H.ball((0.236, 0, -0.318), (0.034, 0.032, 0.028)), 0.022)
    s.add(H.ball((0.216, 0, -0.226), (0.102, 0.118, 0.092)), 0.030)
    for y in (1, -1):
        s.add(H.tube([(0.312, y * 0.03, 0.092, 0.022), (0.296, y * 0.13, 0.124, 0.024), (0.212, y * 0.220, 0.102, 0.022)]), 0.024)
        s.cut(H.ball((0.345, y * 0.132, 0.004), (0.085, 0.104, 0.070)), 0.016)
    s.add(H.tube([(0.302, 0, 0.066, 0.021), (0.328, 0, -0.024, 0.011), (0.378, 0, -0.082, 0.015)]), 0.013)
    for y in (1, -1):
        s.add(H.ball((0.340, y * 0.021, -0.096), (0.024, 0.015, 0.014)), 0.008)
    s.teeth = laugh(s)
    H.add_lids(s, 0.007, 0.011)
    s.add(tube([(-0.014, 0, 1.52 + U, 0.056), (-0.012, 0, 1.60 + U, 0.049), (0.0, 0, 1.70 + U, 0.049)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.098, 0, 0.175), (0.396, 0.328, 0.350)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.315 + 0.8 * np.maximum(0, np.abs(y) - 0.10), 0.02 - x), np.maximum(z - 0.02, -0.06 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def mane():
    """Ribbons thrown back by the wind like a breaking wave, in seven groups that float on their own; pearls on strings between them."""
    out, lines = [], []
    c, big = vec(-0.098, 0, 0.175), vec(0.400, 0.334, 0.356)
    rng = np.random.default_rng(21)
    k = 0
    for row, (tilt, count, half, long, fat, rise) in enumerate(((0.44, 9, 1.00, 1.75, 0.115, 0.06), (0.85, 8, 1.40, 2.05, 0.150, 0.10), (1.25, 7, 1.70, 2.25, 0.170, 0.00), (0.45, 9, 2.45, 2.05, 0.170, -0.16), (0.02, 9, 2.60, 1.80, 0.165, -0.36), (-0.42, 9, 2.55, 1.50, 0.155, -0.62))):
        for i in range(count):
            t = i / (count - 1) * 2 - 1
            a = t * half if row < 3 else math.pi + t * (math.pi - half + 0.95)
            j = rng.uniform(-1, 1, 5)
            d = unit((math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt) * (1 - 0.40 * t * t if row < 3 else 1)))
            root = c + d * big * (0.90 if row in (0, 3, 4, 5) else 0.80)
            flow = unit((-1.0, 0.42 * math.sin(a) + 0.14 * j[0], rise + 0.14 * j[1] - 0.25 * abs(t) * (row < 3)))
            l = long * (1 + 0.16 * j[2])
            side = unit(np.cross(flow, (0.1, j[3] * 0.5, 1)))
            up = np.cross(side, flow)
            turn = 1 if k % 2 else -1
            points = []
            for q, r in ((0.0, 0.60), (0.09, 0.95), (0.20, 1.0), (0.33, 0.96), (0.46, 0.84), (0.58, 0.72), (0.70, 0.58), (0.81, 0.42), (0.91, 0.24), (1.0, 0.01)):
                off = d * (0.045, 0.09, 0.14, 0.16, 0.16, 0.14)[row] * (1 - (1 - min(1, q * 3.2)) ** 2)
                if row < 3:  # over the head first, close to it
                    off = off + d * big * 0.05 * math.sin(min(1, q * 2.5) * math.pi)
                curl = max(0.0, q - 0.66) / 0.34
                p = root + off + flow * l * q + up * l * (0.070 * math.sin(q * 7.5 + row * 1.1 + 0.6 * j[4]) - 0.16 * math.sin(q * math.pi) * (row < 1)) + side * turn * l * 0.045 * math.sin(q * 5)
                p = p + (up * 0.10 * curl ** 2 * ((1 if k % 3 else -0.7) if row > 2 else (-1 if k % 3 else -0.3)) - flow * 0.05 * curl ** 3) * l
                e = (p - c) / (big * 1.02)  # never through the skull
                n = float(np.linalg.norm(e))
                if n < 1 and q > 0:
                    p = c + e / n * big * 1.02
                if row < 3:  # no end sticks up over the crown
                    p[2] = min(p[2], 0.50 - 0.22 * max(0.0, q - 0.35))
                points.append((*H.h(*p), fat * r * H.S))
            part = "tress_6" if row == 0 else f"tress_{(0 if t < -0.33 else 1 if t < 0.34 else 2) + (3 if row > 2 else 0)}"
            out.append(strand(part, points, MANE, 6, 0.34, tuple(up + d * 0.3), 0.86 + 0.28 * ((k * 7) % 5) / 4))
            lines.append((part, points, up))
            k += 1
    for at, first, last in ((10, 2, 7), (15, 2, 7), (20, 2, 7), (26, 2, 7), (30, 2, 7), (35, 2, 7), (39, 2, 7)):  # pearls along a ribbon
        part, points, up = lines[at]
        line = spline([(*(vec(*p[:3]) + unit(vec(*p[:3]) - vec(*H.h(-0.35, 0, 0.05))) * p[3] * 0.38), p[3]) for p in points[first:last]], 4)
        for m, p in enumerate(line[::2]):
            big_ = m % 4 == 1
            out.append(orb(part, p[:3], 0.0165 if big_ else 0.0095, *PEARL, sides=6, rows=4))
        out.append(scallop(part, line[-1][:3], unit(line[-1][:3] - vec(*H.h(-0.5, 0, 0))), (-1, 0, 0.2), 0.030))
    for y in (1, -1):  # short ones in front of the ear fins
        for x, z, drop, r in ((0.100, 0.20, 0.52, 0.036), (-0.02, -0.06, 0.62, 0.055)):
            points = [(x, y * 0.262, z + 0.08, 0.026), (x + 0.01, y * 0.300, z - drop * 0.25, r), (x - 0.05, y * 0.305, z - drop * 0.55, r * 0.9), (x - 0.02, y * 0.320, z - drop * 0.85, r * 0.55), (x - 0.12, y * 0.365, z - drop, 0.003)]
            out.append(strand("hair", [(*H.h(*p[:3]), p[3] * H.S) for p in points], MANE[:5], 5, 0.5, (0.3, y, 0), 1.05))
    return out


def scallop(part, c, n, up, r, tone=None):
    """A small fan-shaped shell."""
    up, n = unit(up), unit(n)
    up = unit(up - n * float(up @ n))
    a, c = np.cross(up, n), vec(*c)
    m = 7
    rim = [c + (up * math.cos(q) + a * math.sin(q)) * r * (1.0 if i % 2 else 0.90) for i, q in enumerate(np.linspace(-1.75, 1.75, m))]
    hinge = c - up * r * 0.62
    high = [hinge + (p - hinge) * 0.62 + n * r * (0.42 if i % 2 else 0.30) for i, p in enumerate(rim)]
    v = [hinge + n * r * 0.10] + rim + high
    f, k = [], []
    tone = SHELL if tone is None else tone
    for i in range(m - 1):
        f += [(0, 1 + m + i, 1 + m + i + 1), (1 + i, 1 + i + 1, 1 + m + i + 1, 1 + m + i)]
        k += [tone * (0.92 if i % 2 else 1.08), mix(tone, BLUSH, 0.45) * (0.92 if i % 2 else 1.05)]
    f.append(tuple([0] + list(range(m, 0, -1))))
    k.append(tone * 0.6)
    return Piece(part, v, f, np.clip(np.array(k), 0, 1))


def ears():
    """Fans instead of ears: a coral web between four ribs, each with a hollow edge."""
    out = []
    for s in (1, -1):
        root = vec(*H.h(-0.050, s * 0.278, 0.000))
        ways = [unit((-0.40, s * 0.62, 0.92)), unit((-0.42, s * 0.95, 0.38)), unit((-0.36, s * 0.98, -0.18)), unit((-0.20, s * 0.72, -0.72))]
        longs = [0.235, 0.190, 0.140, 0.105]
        m = len(ways)
        roots = [root + (ways[0] - ways[-1]) * 0.026 * (0.5 - i / (m - 1)) for i in range(m)]
        tips = [r + w * l for r, w, l in zip(roots, ways, longs)]
        def web(u, v):
            at = u * (m - 1)
            i = np.minimum(at.astype(int), m - 2)
            t = (at - i)[:, None]
            a, b = np.array(roots)[i] * (1 - t) + np.array(roots)[i + 1] * t, np.array(tips)[i] * (1 - t) + np.array(tips)[i + 1] * t
            return a + (b - a) * v[:, None] * (1 - 0.34 * np.sin(t * math.pi) * v[:, None])
        p = cloth("eyes", web, (m - 1) * 4, (0, 0.35, 0.7, 1), 0.005, BLUSH, BLUSH * 0.95, SHELL)
        far = np.linalg.norm(np.array([p.v[list(f)].mean(0) for f in p.f]) - root, axis=1) / 0.17
        p.c = mix(CORAL, mix(BLUSH, SHELL, 0.35), np.clip(far, 0, 1)[:, None])
        out.append(p)
        for i, (a, b) in enumerate(zip(roots, tips)):
            out.append(strand("eyes", [(*(a - ways[i] * 0.012), 0.012), (*(a * 0.6 + b * 0.4), 0.0085), (*b, 0.0045), (*(b + ways[i] * 0.022), 0.0005)], [SKIN * 0.95, mix(SKIN, PALE, 0.5), PALE], 5, 0.9))
        at = vec(*H.h(0.020, s * 0.285, -0.175))
        out += [orb("eyes", at, 0.0085, *PEARL, sides=6, rows=4), orb("eyes", at - vec(0, 0, 0.026), 0.0150, *PEARL, sides=7, rows=5)]
    return out


def bodice():
    s = Shape("bodice", step=0.0032)
    s.add(loft(TORSO, 0.010))
    for y in (1, -1):
        s.add(ball((0.070, y * 0.064, 1.370 + U), (0.070, 0.071, 0.074)), 0.032)
    def high(p):  # a round neck, straps, room for the arms, lower on the back
        a = np.abs(p[:, 1])
        top = np.where(p[:, 0] > -0.005, 1.404, 1.440) + 0.22 * smooth(0.056, 0.082, a) - 0.30 * smooth(0.108, 0.140, a)
        return top + U - p[:, 2]
    s.cut((high, vec(-0.3, -0.3, 1.30 + U), vec(0.3, 0.3, 1.75 + U)), 0.003)
    s.cut(tube([(-0.012, 0, 1.53 + U, 0.066), (-0.010, 0, 1.70 + U, 0.080)], 1), 0.0)
    return s


def bare():
    s = Shape("arms", step=0.0025)
    s.add(loft(TORSO))
    for name, (a, e, w) in ARMS.items():
        y = 1 if name == "l" else -1
        s.add(tube([(-0.008, y * 0.06, 1.540 + U, 0.034), (-0.006, y * 0.108, 1.520 + U, 0.041), (*a, 0.048)], 4), 0.025)
        s.add(tube([(*a, 0.048), (*(a + (e - a) * 0.45), 0.042), (*e, 0.035), (*(e + (w - e) * 0.35), 0.038), (*w, 0.0245)], 5), 0.022)
    relaxed = ((0.10, 0.12, 0.10), (0.14, 0.18, 0.14), (0.20, 0.26, 0.2), (0.28, 0.34, 0.3))
    hand(s, ARMS["l"][2], unit((-0.45, 0.85, -0.12)), (0.10, 0.10, -1), relaxed, (0.26, 0.10, 0.10, 0.30), 1, 1.0)
    hand(s, ARMS["r"][2], unit((0.92, -0.14, 0.30)), (0.40, 0.10, -1), ((0.05, 0.08, 0.06), (0.05, 0.10, 0.08), (0.08, 0.12, 0.1), (0.12, 0.16, 0.1)), (0.42, 0.16, 0.16, 0.46), 1, 1.0)
    return s


def legs():
    """Long bare legs and bare feet; the shorts are another shape."""
    s = Shape("legs", step=0.0030)
    for name, (h, k, a, toes) in LEGS.items():
        d, e = unit(k - h), unit(a - k)
        s.add(tube([(*h, 0.086), (*(h + (k - h) * 0.35), 0.086), (*(h + (k - h) * 0.78), 0.065), (*k, 0.052), (*(k + e * 0.10), 0.053), (*(k + e * 0.18), 0.053), (*(k + e * 0.33), 0.036), (*a, 0.029)], 4), 0.02)
        s.add(ball(k + unit(vec(1, 0, 0) - d * d[0]) * 0.016, (0.040, 0.038, 0.046)), 0.016)
        s.add(ball(a - toes * 0.022 - vec(0, 0, 0.034), (0.034, 0.030, 0.032)), 0.018)
        side = np.cross(vec(0, 0, 1), toes)
        s.add(tube([(*(a - vec(0, 0, 0.006)), 0.030), (*(a + toes * 0.055 - vec(0, 0, 0.026)), 0.030), (*(a + toes * 0.105 - vec(0, 0, 0.042)), 0.025)], 3), 0.02)
        inner = -1 if name == "l" else 1
        for i in range(5):
            o = side * inner * (0.032 - 0.0155 * i)
            s.add(tube([(*(a + toes * 0.085 + o * 0.9 - vec(0, 0, 0.046)), 0.014), (*(a + toes * (0.158 - 0.0075 * i - 0.004 * (i == 0)) + o * 1.15 - vec(0, 0, 0.053)), 0.0125 if i == 0 else 0.0092)], 1), 0.006)
    return s


def shorts():
    s = Shape("shorts", step=0.004)
    s.add(loft([(0.90 + U, 0.095, 0.130, -0.008), (0.97 + U, 0.121, 0.160, -0.010), (1.06 + U, 0.108, 0.142, -0.004)]))
    for h, k, _, _ in LEGS.values():
        s.add(tube([(*h, 0.100), (*(h + (k - h) * 0.35), 0.097), (*(h + (k - h) * 0.52), 0.090)], 3), 0.03)
    return s


def skirt():
    """Sailcloth below, cobalt silk above it: open in front, long and torn behind, pulled back by the wind."""
    out = []
    def layer(a0, a1, front, back, lean, more, top, torn, wide):
        def f(u, v):
            a = a0 + (a1 - a0) * u
            k = v ** 1.1
            behind = (1 - np.cos(a)) / 2
            fold = np.sin(a * 7 + 0.9) * 0.65 + np.sin(a * 4 - 0.6) * 0.35
            r = wide * k + 0.042 * fold * smooth(0.1, 1, v) + more
            long = front + (back - front) * behind ** 1.3
            long = long + torn * (np.sin(a * 23) * 0.5 + np.sin(a * 11 + 2) * 0.5) * smooth(0.75, 1, v)
            return np.stack([-0.008 - lean * behind * v ** 1.5 + np.cos(a) * (0.116 + r), np.sin(a) * (0.160 + r), top + U - long * v + 0.07 * behind * np.sin(v * 5 + a) * v], 1)
        return f
    for name, f, n, rows, face, lit in (("sail", layer(0.42, math.tau - 0.75, 0.34, 0.66, 0.46, 0.012, 1.045, 0.034, 0.17), 40, (0, 0.12, 0.28, 0.46, 0.64, 0.82, 0.96, 1), mix(SAIL, CREAM, 0.72), CREAM),
                                        ("silk", layer(-0.30, math.tau - 1.25, 0.17, 0.44, 0.40, 0.026, 1.062, 0.016, 0.15), 38, (0, 0.14, 0.34, 0.56, 0.78, 0.95, 1), SILK, SILK * 1.3)):
        p = cloth("gown", f, n, rows, 0.009, face, face * 0.55, lit, True)
        middle = np.array([p.v[list(q)].mean(0) for q in p.f])
        a = np.arctan2(middle[:, 1], middle[:, 0])
        fold = np.sin(a * 7 + 0.9) * 0.65 + np.sin(a * 4 - 0.6) * 0.35
        p.c = np.clip(p.c * (0.92 + 0.20 * fold)[:, None], 0, 1)
        out.append(p)
    return out


def belt():
    """Two ropes wound around each other, a pearl for a buckle, strings of pearls and a tassel."""
    out = []
    n = 60
    for k in range(3):
        points = []
        for i in range(n + 1):
            q = i / n * math.tau
            p, o = on(q, 1.052 - 0.014 * math.cos(q), 0.034 + 0.011 * math.cos(q * 11 + k * math.tau / 3))
            points.append((*(p + vec(0, 0, 0.017 * math.sin(q * 11 + k * math.tau / 3))), 0.0120))
        v, f, t = rope(points, 5)
        out.append(Piece("belt", v, f, np.where((np.arange(len(f)) % 5 < 2)[:, None], TWINE, mix(ROPE, TWINE, 0.45))))
    c, o = on(0.0, 1.040, 0.052)
    out.append(dome("belt", c, o, (0, 0, 1), 0.050, 0.050, 0.026, [(90, TWINE), (78, PEARL[0]), (50, PEARL[1]), (22, PEARL[2]), (0, PEARL[2])], False, 10))
    for a, b, drop in ((0.25, 1.30, 0.085), (1.15, 2.30, 0.090), (-0.25, -1.30, 0.090), (-1.15, -2.30, 0.085), (0.35, 1.9, 0.150), (-0.35, -1.9, 0.150)):
        m = 13 if drop < 0.1 else 18
        for i in range(m):
            t = i / (m - 1)
            p, o = on(a + (b - a) * t, 1.035 - drop * 4 * t * (1 - t), 0.050 + 0.045 * math.sin(t * math.pi) + 0.20 * drop)
            out.append(orb("belt", p, 0.0120 if i % 3 == 1 else 0.0095, *PEARL, sides=6, rows=4))
    top, _ = on(-0.10, 1.020, 0.070)
    line = [(*top, 0.0095), (*(top + vec(0.030, -0.014, -0.090)), 0.0095), (*(top + vec(0.022, -0.030, -0.180)), 0.0095)]
    out.append(strand("belt", line, [TWINE, ROPE, TWINE], 5, 1.0))
    end = vec(*line[-1][:3])
    out.append(orb("belt", end, 0.0150, *PEARL, sides=7, rows=5))
    for i in range(6):
        q = i / 6 * math.tau
        out.append(strand("belt", [(*end, 0.006), (*(end + vec(math.cos(q) * 0.014, math.sin(q) * 0.014, -0.030)), 0.0075), (*(end + vec(math.cos(q) * 0.022, math.sin(q) * 0.022, -0.075)), 0.002)], [ROPE, TWINE, CREAM], 4, 0.8))
    return out


def lacing(front):
    """The cord in front, seams, and shells on the straps; front(y, z) = where the bodice is."""
    out = []
    at = lambda y, z, more=0.004: vec(front(y, z + U) + more, y, z + U)
    zs = np.linspace(1.375, 1.115, 7)
    dark = [at(0.0, z, 0.0015) for z in np.linspace(1.395, 1.090, 9)]
    out.append(strand("bodice_trim", [(*p, 0.011) for p in dark], [SEAM * 0.55, SEAM * 0.5], 4, 0.18, (1, 0, 0), turn=0.0))
    for i, (a, b) in enumerate(zip(zs[:-1], zs[1:])):
        for s in (1, -1):
            w = 0.027
            out.append(strand("bodice_trim", [(*at(-s * w, a), 0.0048), (*(at(0, (a + b) / 2, 0.009 + 0.002 * s)), 0.0052), (*at(s * w, b), 0.0048)], [ROPE, TWINE, ROPE], 5, 0.9))
    for s in (1, -1):
        for z in zs:
            out.append(orb("bodice_trim", at(s * 0.027, z, 0.002), 0.0068, ROPE * 0.8, ROPE, TWINE, sides=6, rows=4))
        line = [at(s * (0.082 - 0.030 * smooth(1.34, 1.12, np.float32(z))), z, 0.002) for z in np.linspace(1.385, 1.10, 8)]
        out.append(strand("bodice_trim", [(*p, 0.0036) for p in line], [SEAM, SEAM], 4, 0.6, (1, 0, 0)))
    for s, y, z, r in ((1, 0.083, 1.440, 0.026), (1, 0.090, 1.490, 0.022), (-1, 0.083, 1.440, 0.026), (-1, 0.074, 1.395, 0.022)):
        out.append(scallop("bodice_trim", at(s * y, z, 0.002), (1, 0, 0.45), (0, s * 0.2, 1), r))
    return out


def jewels():
    """Strings on the neck, ropes and pearls on the wrists, and the coral shoulder."""
    out = []
    for name, (a, e, w) in ARMS.items():
        d = unit(w - e)
        for k in range(3):
            out.append(hoop("wrist_" + name, w - d * (0.012 + 0.017 * k), d + vec(0.10 * (k - 1), 0.06, 0.05), 0.0305 + 0.0015 * k, 0.0066, 9, 5, TWINE if k % 2 else mix(ROPE, TWINE, 0.5)))
        out.append(orb("wrist_" + name, w - d * 0.03 - vec(0, 0, 0.055), 0.0125, *PEARL, sides=7, rows=5))
        out.append(strand("wrist_" + name, [(*(w - d * 0.03 - vec(0, 0, 0.030)), 0.003), (*(w - d * 0.03 - vec(0, 0, 0.048)), 0.003)], [ROPE, ROPE], 4, 1.0))
    a, e, _ = ARMS["l"]
    d = unit(e - a)
    for k in range(2):
        out.append(hoop("upper_l", a + d * (0.135 + 0.022 * k), d + vec(0, 0.05, 0.12 * k), 0.046, 0.0062, 10, 5, TWINE if k else mix(ROPE, TWINE, 0.5)))
    top = a + vec(-0.002, 0.004, 0.034)
    rng = np.random.default_rng(5)
    for k, (w, l) in enumerate((((0.15, 0.95, -0.45), 0.110), ((0.75, 0.70, -0.35), 0.100), ((-0.65, 0.75, -0.40), 0.100), ((0.45, 0.90, -0.75), 0.120), ((-0.25, 0.90, -0.80), 0.120))):  # petals of shell
        w = unit(w)
        n = unit(vec(0, 0.4, 1) - w * float(vec(0, 0.4, 1) @ w))
        out.append(kite("upper_l", top + w * 0.060 - vec(0, 0, 0.012), n, w, 0.040, l * 0.55, 0.060, 0.016, mix(CORAL, SHELL, 0.25 + 0.15 * (k % 2)), BLUSH))
    for k, (x, y, lean, tall) in enumerate(((0.030, -0.020, 0.25, 0.130), (-0.010, -0.014, -0.05, 0.170), (-0.050, 0.000, -0.40, 0.140), (0.010, 0.020, 0.15, 0.125), (-0.030, 0.030, -0.25, 0.120))):  # branches of coral
        root = top + vec(x, y, -0.006)
        way = unit((lean, 0.42, 1))
        tip = root + way * tall
        mid = root + way * tall * 0.5 + vec(0.008 * (-1) ** k, 0.006, 0)
        out.append(strand("upper_l", [(*root, 0.0135), (*mid, 0.0105), (*tip, 0.0075), (*(tip + way * 0.010), 0.003)], [CORAL, mix(CORAL, BLUSH, 0.5), BLUSH], 5, 1.0))
        for s in (1, -1):
            b = root + (mid - root) * 0.9 if s > 0 else mid + (tip - mid) * 0.35
            w = unit(way + vec(0.75 * s, 0.35 * rng.uniform(-1, 1), 0))
            out.append(strand("upper_l", [(*b, 0.0085), (*(b + w * tall * 0.24), 0.0068), (*(b + w * tall * 0.24 + way * tall * 0.16), 0.0045)], [mix(CORAL, BLUSH, 0.3), BLUSH], 5, 1.0))
    out.append(scallop("upper_l", top + vec(0.050, 0.010, 0.012), (0.8, 0.45, 0.55), (-0.2, 0.2, 1), 0.040, rgb("#f6dcb8")))
    out.append(scallop("upper_l", top + vec(0.020, 0.055, 0.010), (0.45, 0.8, 0.5), (0, 0.1, 1), 0.030, rgb("#e8c49a")))
    for p, r in (((0.064, 0.044, -0.014), 0.0135), ((0.050, 0.064, -0.020), 0.0115), ((-0.030, 0.070, 0.000), 0.0125), ((0.072, 0.014, -0.036), 0.0105)):
        out.append(orb("upper_l", top + vec(*p), r, *PEARL, sides=7, rows=5))
    return out


def necklaces(near):
    out = []
    for z, drop, rx, m, r in ((1.560, 0.040, 0.062, 22, 0.0095), (1.545, 0.088, 0.080, 28, 0.0110)):
        for i in range(m):
            q = i / m * math.tau
            f = (1 + math.cos(q)) / 2
            c = vec(-0.012 + math.cos(q) * rx * 1.3, math.sin(q) * rx * 1.2, z - drop * f ** 2 + U)
            p, n = near("arms", c)
            k = r * (1.35 if i == 0 else 1.0)
            out.append(orb("bodice_trim", vec(*p) + vec(*n) * k * 0.75, k, *PEARL, sides=6, rows=5))
    return out


def sandals(near):
    """Rope wound from the toes to below the knee, close to the skin."""
    out = []
    for name, (h, k, a, toes) in LEGS.items():
        e = unit(a - k)
        x = unit(vec(1, 0, 0) - e * e[0])
        y = np.cross(e, x)
        for turn in (1, -1):
            points = []
            for i in range(37):
                t = i / 36
                q = turn * (t * math.tau * 2.25 + math.pi * 0.5) + (0 if turn > 0 else math.pi * 0.0)
                c = k + e * (0.165 + 0.225 * t)
                p, _ = near("legs", c + (x * math.cos(q) + y * math.sin(q)) * 0.055)
                p = vec(*p)
                points.append((*(p + unit(p - c - e * float((p - c) @ e)) * 0.003), 0.0062))
            out.append(strand("rope_" + name, points, [TWINE, mix(ROPE, TWINE, 0.4), TWINE, mix(ROPE, TWINE, 0.4)], 4, 0.9))
        out.append(hoop("rope_" + name, k + e * 0.160, e, 0.0500, 0.0070, 11, 5, TWINE))
        side = np.cross(vec(0, 0, 1), toes)
        for s in (1, -1):  # over the foot, crossed
            points = []
            for t in np.linspace(0, 1, 7):
                c = a + toes * (0.012 + 0.090 * t) + side * s * (0.045 - 0.090 * t) * (1 if t != 0.5 else 0) + vec(0, 0, 0.03 - 0.035 * t)
                p, n = near("legs", c)
                points.append((*(vec(*p) + vec(*n) * 0.003), 0.0060))
            out.append(strand("foot_" + name, points, [TWINE, ROPE, TWINE], 4, 0.9))
        sole = [(*(a + toes * t + side * (0.004 if name == "l" else -0.004) * 1 - vec(0, 0, 0.0655)), r) for t, r in ((-0.056, 0.018), (-0.03, 0.036), (0.03, 0.033), (0.10, 0.046), (0.15, 0.040), (0.172, 0.016))]
        out.append(strand("foot_" + name, sole, [ROPE * 0.9, ROPE], 8, 0.16, (0, 0, 1)))
    return out


def star(part, p, n, r, way=0.0):
    """Four thin rays that lie on the skin, and a bright middle."""
    n = unit(n)
    a = unit(np.cross(n, (0.2, 1, 0.1)))
    b = np.cross(n, a)
    a, b = a * math.cos(way) + b * math.sin(way), b * math.cos(way) - a * math.sin(way)
    v = [p + n * (0.006 + r * 0.12)]
    for i in range(8):
        q = i / 8 * math.tau
        v.append(p + n * 0.0045 + (a * math.cos(q) + b * math.sin(q)) * r * ((1.0 if i % 4 == 0 else 0.72) if i % 2 == 0 else 0.20))
    return Piece(part, v, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)], np.array([mix(STAR, GLARE, 0.45) if i in (0, 7, 3, 4) else STAR for i in range(8)]), True)


def beast():
    """Eyes, teeth, gills, scars and the map of stars."""
    out = []
    for s in (1, -1):
        c, n = skin_of((0.90, s * 0.62, 0.48), (-0.52, -s * 0.62, -0.30))
        look = unit(n + vec(0.35, 0, 0.20))
        out.append(dome("brumbo", c - look * 0.006, look, (0.0, 0, 1), 0.054, 0.046, 0.024, [(90, DEEP * 0.5), (72, rgb("#b8780e")), (52, rgb("#ffc21e")), (30, rgb("#ffe27a"))] + [(0, rgb("#ffe27a"))], True, 12))
        out.append(dome("brumbo", c + look * 0.0150 + vec(0.006, 0, 0), look, (0, 0, 1), 0.016, 0.032, 0.006, [(90, DEEP * 0.25), (0, DEEP * 0.25)], True, 8))
        out.append(dome("brumbo", c + look * 0.019 + vec(0.012, -s * 0.004, 0.016), look, (0, 0, 1), 0.009, 0.009, 0.006, [(90, GLARE), (0, GLARE)], True, 6))
        u = unit(vec(0, 0, 1) - look * look[2])
        x = np.cross(u, look)
        if x[0] < 0:
            x = -x  # towards the nose
        for lift, r, tone in ((0.040, 0.021, NAVY * 1.05), (-0.044, 0.012, NAVY * 0.85)):  # lids: the upper one comes down to the nose, he is up to something
            line = [(*(c + x * t * 0.066 + u * (lift * (1 - 0.35 * t * t) - 0.012 * t * (lift > 0)) + look * (0.014 - 0.012 * t * t)), r * (1 - 0.55 * t * t)) for t in np.linspace(-1, 1, 7)]
            out.append(strand("brumbo", line, [tone, tone * 1.2, tone], 6, 0.8, tuple(look)))
        for k in range(4):  # gills
            x0 = 0.235 - 0.050 * k
            line = []
            for t in np.linspace(0, 1, 5):
                p, n = skin_of((x0 - 0.030 * math.sin(t * math.pi), s * (0.60 - 0.18 * t), 0.44 + 0.16 * t), (0, -s * 0.75, -0.55))
                line.append((*(p + n * 0.001), 0.010 * math.sin((t * 0.8 + 0.1) * math.pi)))
            out.append(strand("brumbo", line, [DEEP * 0.45, DEEP * 0.45], 4, 0.5, tuple(n)))
        p, n = skin_of((1.2, s * 0.075, 0.34), (-1, 0, -0.05))
        out.append(strand("brumbo", [(*(p + vec(0, s * 0.022, 0.004)), 0.003), (*p, 0.010), (*(p - vec(0, s * 0.018, 0.006)), 0.004)], [DEEP * 0.4, DEEP * 0.4], 4, 0.6, tuple(n)))
    for upper, m in ((True, 15), (False, 14)):  # teeth, a few of them chipped
        for i in range(m):
            a = math.radians(64) * (i / (m - 1) * 2 - 1)
            d = vec(math.cos(a), math.sin(a), 0)
            q = np.array([vec(0.30, 0, 0) + d * 0.40], F)
            _, lo, hi = jaws(q)
            z = float(hi[0]) if upper else float(lo[0])
            p, n = skin_of((0.30 + d[0] * 0.75, d[1] * 0.75, z), -d)
            tall = (0.046 if upper else 0.038) * (1 - 0.45 * abs(i / (m - 1) * 2 - 1) ** 2) * (1.15 if i % 3 == 0 else 0.90)
            way = vec(0, 0, -1 if upper else 1)
            root = p - d * 0.024 - way * 0.008
            out.append(strand("brumbo", [(*root, 0.0185), (*(root + way * tall * 0.55 + d * 0.003), 0.0125), (*(root + way * tall), 0.001)], [rgb("#e8dcc8"), rgb("#fffaf0"), rgb("#ffffff")], 5, 0.6, tuple(d)))
    for (x, y), r, way in (((0.560, 0.030), 0.062, 0.2), ((0.400, 0.235), 0.044, 0.5), ((0.440, -0.215), 0.052, 0.0), ((0.060, -0.190), 0.066, 0.3), ((0.030, 0.250), 0.046, 0.1), ((-0.270, 0.105), 0.056, 0.4), ((-0.520, -0.100), 0.040, 0.2),
                           ((0.060, 0.520), 0.060, 0.1), ((-0.030, 0.740), 0.044, 0.4), ((0.130, -0.470), 0.048, 0.5), ((0.000, -0.690), 0.058, 0.2), ((-0.090, -0.860), 0.036, 0.0), ((-0.090, 0.870), 0.034, 0.2), ((0.680, -0.130), 0.036, 0.6)):
        p, n = skin_of((x, y, 0.80), (0, 0, -1))
        out.append(star("brumbo", p, n, r, way))
    rng = np.random.default_rng(4)
    dots = [(x + rng.uniform(-0.02, 0.02), s * (0.10 + 0.10 * math.sin(i * 1.3) + 0.03)) for s in (1, -1) for i, x in enumerate(np.linspace(0.62, -0.60, 13))]
    dots += [(0.20 - 0.33 * (t - 0.3) ** 1.0 + rng.uniform(-0.05, 0.05), s * t) for s in (1, -1) for t in np.linspace(0.36, 0.84, 9)]
    dots += [(x, s * 0.022) for s in (1, -1) for x in np.linspace(-0.78, -1.12, 5)]
    for x, y in dots:
        p, n = skin_of((x, y, 0.80), (0, 0, -1))
        r = rng.uniform(0.0075, 0.0130)
        out.append(dome("brumbo", p + n * 0.001, n, (1, 0, 0.1), r, r, 0.005, [(90, STAR), (0, GLARE)], True, 6))
    for line in (((0.20, 0.50), (0.10, 0.60), (0.03, 0.66), (-0.08, 0.70)), ((0.13, 0.69), (0.04, 0.63), (-0.05, 0.60)), ((0.16, -0.58), (0.06, -0.62), (-0.06, -0.60)), ((0.30, 0.10), (0.34, 0.16), (0.36, 0.22)), ((-0.02, -0.80), (-0.10, -0.77), (-0.16, -0.78))):
        points, k = [], len(line)
        for i, (x, y) in enumerate(line):
            p, n = skin_of((x, y, 0.80), (0, 0, -1))
            points.append((*(p + n * 0.002), 0.0105 * math.sin((i / (k - 1) * 0.8 + 0.1) * math.pi)))
        out.append(strand("brumbo", points, [rgb("#8f8096"), rgb("#b29aa4"), rgb("#8f8096")], 4, 0.45, (0, 0, 1)))
    return out


def parts():
    skin, body, arms = head(), bodice(), bare()
    front = H.front(skin)
    shapes = [(skin, 2000, True), (scalp(), 240, True), (body, 900, False), (arms, 2000, False), (legs(), 1500, False), (shorts(), 320, False), (brumbo(), 3000, True)]
    made = skin.teeth + H.eyes([(85, 50, "#f4fbff", False), (50, 42, "#0c3c58", False), (42, 27, "#14aac4", True), (27, 17, "#6cf4ea", True), (17, 0, "#06202e", True)])
    made += H.lashes(front, "#0c1024", 1.15, 0.050)
    made += H.line(front, [(0.056, 0.172, 0.006), (0.095, 0.196, 0.0105), (0.145, 0.208, 0.0105), (0.205, 0.192, 0.007), (0.252, 0.160, 0.002)], "#141c48", 0.6, 4, 0.004)
    ys = np.linspace(0, WIDE, 6)
    up, lo = lips(ys)
    made += H.line(front, [(y, z + 0.007, 0.0110 * (1 - 0.7 * (y / WIDE) ** 2)) for y, z in zip(ys, up)], "#d2564e", 0.7, 4, 0.0)
    made += H.line(front, [(y, z - 0.007, 0.0140 * (1 - 0.8 * (y / WIDE) ** 2)) for y, z in zip(ys, lo)], "#ee7c6c", 0.8, 4, 0.0)
    for s in (1, -1):  # freckles of light
        for y, z, r in ((0.100, -0.088, 0.0060), (0.135, -0.098, 0.0080), (0.172, -0.080, 0.0065), (0.205, -0.055, 0.0075), (0.152, -0.126, 0.0060), (0.190, -0.112, 0.0055), (0.225, 0.010, 0.0060), (0.030, 0.240, 0.0060), (0.080, 0.262, 0.0070), (0.130, 0.245, 0.0055)):
            p = vec(*H.h(front(s * y, z), s * y, z))
            made.append(dome("eyes", p, (1, s * y * 3, 0.1), (0, 0, 1), r * H.S * 1.5, r * H.S * 1.5, 0.0022, [(90, STAR), (0, GLARE)], True, 5))
    made += mane() + ears() + skirt() + belt() + jewels() + beast()
    made += lacing(lambda y, z: float(body.front(y, z)[0]))
    def last(near):
        out = sandals(near) + necklaces(near)
        rng = np.random.default_rng(9)
        for name, (a, e, w) in ARMS.items():
            for i in range(13):
                t = 0.05 + 0.85 * i / 12
                c = a + (e - a) * t
                p, n = near("arms", c + vec(rng.uniform(-0.3, 1), rng.uniform(-0.4, 0.4), rng.uniform(0.3, 1)) * 0.07)
                r = rng.uniform(0.0035, 0.0062)
                out.append(dome("dots_" + name, p, n, (0.1, 0.2, 1), r, r, 0.002, [(90, STAR), (0, GLARE)], True, 5))
        for name, (h, k, a, _) in LEGS.items():
            for i in range(9):
                c = h + (k - h) * (0.60 + 0.05 * i)
                p, n = near("legs", c + vec(rng.uniform(0.3, 1), rng.uniform(-1, 1), 0.1) * 0.09)
                r = rng.uniform(0.0035, 0.0065)
                out.append(dome("thigh_" + name, p, n, (0.1, 0.2, 1), r, r, 0.002, [(90, STAR), (0, GLARE)], True, 5))
        return out
    return shapes, made, last, []


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms", "legs"):
        c = shade(SKIN, PALE, n, 0.45, 0.55, -0.6, 0.7) if part != "skin" else shade(SKIN * 1.08, PALE * 1.06, n, 0.35, 0.65, -1.5, 0.55)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            lid = (q[0] > 0.1) & (a > 0.040) & (a < 0.240) & (q[2] > 0.016) & (q[2] < 0.110)
            c[lid] = mix(c[lid], rgb("#7a78b0"), 0.35)
            c = mix(c, rgb("#e08a90"), (0.42 * np.exp(-(((a - 0.18) / 0.055) ** 2 + ((q[2] + 0.11) / 0.05) ** 2)) * (q[0] > 0.1))[:, None])
            up, lo = lips(q[1])
            inside = (q[2] < up - 0.004) & (q[2] > lo + 0.004) & (a < WIDE) & (q[0] > 0.12)
            c[inside] = np.where((q[2] < lo + 0.032)[:, None], rgb("#d0505a"), rgb("#5a1424"))[inside]
        return c
    if part == "hair":
        return shade(MANE[0] * 0.8, MANE[1], n)
    if part == "bodice":
        c = shade(SAIL, CREAM, n, 0.45, 0.5, -0.7, 0.6)
        return c
    if part == "shorts":
        return shade(rgb("#181a28"), rgb("#3c4058"), n)
    if part == "brumbo":
        c = shade(DEEP, NAVY, n, 0.9, 0.15, -0.2, 1.0)
        pale = smooth(0.10, -0.45, n[:, 2]) * smooth(0.40, 0.25, z - 0.25 * np.abs(y)) * (x > -1.15)
        a, lo, hi = jaws(p)
        lip = (x > 0.3) & (a < 1.05) & (z < lo + 0.004)
        c = mix(c, BELLY * (0.85 + 0.25 * np.clip(n[:, 2:3] * 0.5 + 0.5, 0, 1)), np.maximum(pale, 0.95 * lip)[:, None])
        inside = (WHOLE(p) < -0.012) & (x > 0.3) & (a < 1.02)
        c[inside] = np.where((z < lo + 0.014)[:, None], rgb("#c0505c"), rgb("#4a0f1e"))[inside]
        return np.clip(c, 0, 1)
    return np.broadcast_to(SKIN, (len(p), 3)).copy()


WAIST = 1.120 + U


def skeleton():
    f = lambda p: tuple(float(q) for q in p)
    joints = {"brumbo": (0.0, 0.0, 0.28), "ray_l": (0.10, 0.30, 0.28), "ray_r": (0.10, -0.30, 0.28), "ray_tip_l": (0.0, 0.64, 0.29), "ray_tip_r": (0.0, -0.64, 0.29), "ray_tail_0": (-0.46, 0, 0.29), "ray_tail_1": (-0.82, 0, 0.29), "ray_tail_2": (-1.15, 0, 0.36)}
    parents = {"ray_l": "brumbo", "ray_r": "brumbo", "ray_tip_l": "ray_l", "ray_tip_r": "ray_r", "ray_tail_0": "brumbo", "ray_tail_1": "ray_tail_0", "ray_tail_2": "ray_tail_1"}
    joints["body"] = (0, 0, 0.95 + U)
    joints["waist"], parents["waist"] = (0, 0, WAIST), "body"
    joints["head"], parents["head"] = (-0.004, 0, 1.640 + U), "waist"
    for name, (a, e, _w) in ARMS.items():
        joints["arm_" + name], joints["fore_" + name] = f(a), f(e)
        parents["arm_" + name], parents["fore_" + name] = "waist", "arm_" + name
    for name, (h, k, a, _t) in LEGS.items():
        joints["leg_" + name], joints["shin_" + name], joints["foot_" + name] = f(h), f(k), f(a)
        parents["leg_" + name], parents["shin_" + name], parents["foot_" + name] = "body", "leg_" + name, "shin_" + name
    for name, at in {"gown_l": (0, 0.13, 1.04 + U), "gown_b": (-0.11, 0, 1.04 + U), "gown_r": (0, -0.13, 1.04 + U)}.items():
        joints[name], parents[name] = at, "body"
    for i in range(7):
        joints[f"tress_{i}"], parents[f"tress_{i}"] = H.h(0.20, 0, 0.34) if i == 6 else H.h(-0.20, 0, 0.18), "head"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    high = smooth(WAIST - 0.06, WAIST + 0.07, z)
    if part in ("hair", "eyes", "teeth"):
        return {"head": one}
    if part[:5] == "tress" or part[:5] == "foot_":
        return {part: one}
    if part == "skin":
        w = smooth(1.58 + U, 1.66 + U, z)
        return {"head": w, "waist": 1 - w}
    if part == "brumbo":
        t0, t1, t2 = smooth(-0.34, -0.60, x), smooth(-0.72, -0.94, x), smooth(-1.08, -1.24, x)
        fin = smooth(0.26, 0.48, np.abs(y)) * (x > -0.5) * (x < 0.48)
        tip = smooth(0.56, 0.76, np.abs(y)) * (x > -0.5)
        side = np.where(y > 0, 1.0, 0.0)
        out = {"brumbo": (1 - t0) * (1 - fin), "ray_tail_0": t0 * (1 - t1), "ray_tail_1": t1 * (1 - t2), "ray_tail_2": t2}
        for name, m in (("l", side), ("r", 1 - side)):
            out["ray_" + name], out["ray_tip_" + name] = fin * (1 - tip) * m, fin * tip * m
        return out
    if part in ("arms", "bodice"):
        out = limb_weights(p, ARMS, TORSO, 0.0, 0.052, 0.026) if part == "arms" else {"body": one}
        rest = out.pop("body")
        out["body"], out["waist"] = rest * (1 - high), rest * high
        return out
    if part == "bodice_trim":
        return {"body": 1 - high, "waist": high}
    if part[:6] == "wrist_":
        return {"fore_" + part[-1]: one}
    if part[:6] == "upper_":
        return {"arm_" + part[-1]: 0.75 * one, "waist": 0.25 * one}
    if part[:5] == "dots_":
        return {"arm_" + part[-1]: one}
    if part[:6] == "thigh_":
        return {"leg_" + part[-1]: one}
    if part[:5] == "rope_":
        return {"shin_" + part[-1]: one}
    if part in ("legs", "shorts"):
        out = {}
        hip = smooth(1.00 + U, 0.88 + U, z)
        out["body"] = 1 - hip
        left = smooth(-0.02, 0.02, y)
        for name, m in (("l", left), ("r", 1 - left)):
            _, k, a, _t = LEGS[name]
            knee, ankle = smooth(k[2] + 0.05, k[2] - 0.05, z), smooth(a[2] + 0.030, a[2] - 0.012, z)
            out["leg_" + name], out["shin_" + name], out["foot_" + name] = hip * m * (1 - knee), hip * m * knee * (1 - ankle), hip * m * knee * ankle
        return out
    if part == "gown":
        a = np.degrees(np.arctan2(y, x)) % 360
        hang = smooth(0.0, 0.18, 1.045 + U - z)
        l, r = smooth(155, 120, a), smooth(205, 240, a)
        return {"body": 1 - hang, "gown_l": hang * l, "gown_r": hang * r, "gown_b": hang * (1 - l) * (1 - r)}
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.14) & (q[2] > -0.05) | (q[2] > 0.42) | (z < 1.60 + U)
    if part == "bodice":
        return z < 1.00 + U
    if part == "arms":
        return (z < 1.34 + U) & (np.abs(y) < 0.15)
    if part == "legs":
        return z > 0.775 + U
    if part == "shorts":
        return z > 1.05 + U
    return np.zeros(len(p), bool)
