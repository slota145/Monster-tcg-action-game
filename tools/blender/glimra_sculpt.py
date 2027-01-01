"""Glimra, sculpted after her card: one soft skin under a real coat. Used by make_sculpts.py."""
import math
import numpy as np
from sculpt import F, Shape, ball, box, frame, line_distance, loft, mix, noise, rgb, sheet, smooth, spline, tube, unit, vec

SKIN, PALE, DARK = rgb("#8d7d74"), rgb("#cfbeb0"), rgb("#4c403c")
GOLD = rgb("#ffb52e")
BELT = 0.0  # how much farther out the belts lie
PLAIN = False  # only the big forms, for glimra_planes.py
# the head is made in its own units: 1 = from chin to crown, 0 = between the eyes
S, AT = 0.372, vec(0.034, 0, 1.812)


def h(x, y, z):
    return (AT[0] + S * x, S * y, AT[2] + S * z)


def hb(c, r, turn=None):
    return ball(h(*c), [a * S for a in r], turn)


def ht(points, steps=6, **more):
    return tube([(*h(*p[:3]), p[3] * S) for p in points], steps, **more)


def head_shape():
    s = Shape("skin", step=0.0024)
    s.add(hb((-0.075, 0, 0.155), (0.395, 0.315, 0.345)))
    s.add(hb((0.085, 0, -0.085), (0.262, 0.215, 0.315)), 0.10)
    for y in (1, -1):
        s.add(ht([(-0.05, y * 0.222, -0.12, 0.050), (0.02, y * 0.178, -0.285, 0.046), (0.18, y * 0.066, -0.400, 0.044), (0.255, 0, -0.420, 0.046)]), 0.05 * 1.2)
        s.add(hb((0.200, y * 0.178, -0.080), (0.080, 0.080, 0.052)), 0.028)  # cheekbones
        s.add(hb((0.235, y * 0.142, -0.165), (0.080, 0.078, 0.075)), 0.03)
        s.add(hb((0.120, y * 0.158, -0.215), (0.130, 0.072, 0.120)), 0.04)  # cheeks lifted by the smile
    s.add(hb((0.280, 0, -0.420), (0.050, 0.055, 0.044)), 0.02)
    s.add(hb((0.225, 0, -0.275), (0.112, 0.140, 0.115)), 0.03)
    for y in (1, -1):
        s.add(ht([(0.320, y * 0.03, 0.085, 0.030), (0.300, y * 0.13, 0.115, 0.034), (0.215, y * 0.225, 0.085, 0.030)]), 0.022)
        s.cut(hb((0.345, y * 0.135, 0.005), (0.085, 0.098, 0.062)), 0.022)
    s.add(ht([(0.305, 0, 0.075, 0.030), (0.345, 0, -0.01, 0.021), (0.392, 0, -0.088, 0.024), (0.412, 0, -0.120, 0.029)]), 0.016)
    for y in (1, -1):
        s.add(hb((0.356, y * 0.039, -0.140), (0.038, 0.024, 0.024)), 0.010)
        s.cut(hb((0.384, y * 0.020, -0.162), (0.024, 0.011, 0.010)), 0.006)
    # an open grin
    s.cut((mouth, vec(*h(0.1, -0.2, -0.45)), vec(*h(0.5, 0.2, -0.15))), 0.005)
    base, s.lips = head_front(s), []
    for line, r in ((upper, 0.0105), (lower, 0.0135)):
        pts = []
        for t in np.linspace(-1, 1, 13):
            y = t * WIDE
            z = line(y)
            pts.append((base(y, z + (0.012 if line is upper else -0.016)) + 0.006 - 0.012 * abs(t), y, z + (0.006 if line is upper else -0.006), r * (1 - 0.55 * abs(t) ** 2) * (1 - (0.25 * math.exp(-(t / 0.12) ** 2) if line is upper else 0))))
        s.lips.append(pts)
        if not PLAIN:
            s.add(ht(pts, 2), 0.006)
    # eyelids over the eyes
    for y in (1, -1):
        s.add((lids(y), vec(*h(0.1, y * 0.13 - 0.16, -0.12)), vec(*h(0.4, y * 0.13 + 0.16, 0.13))), 0.007)
    for y in (1, -1):  # ears
        d = unit((-0.35, y * 0.16, 0.90))
        turn = frame(d, (-0.25, y, 0))
        s.add(hb((-0.06, y * 0.315, -0.01), (0.150, 0.088, 0.032), turn), 0.016)
        s.cut(hb((-0.030, y * 0.350, 0.005), (0.112, 0.056, 0.026), turn), 0.008)
        rim = [(0.035, y * 0.318, -0.01, 0.014), (0.020, y * 0.345, 0.085, 0.016), (-0.050, y * 0.368, 0.125, 0.017), (-0.115, y * 0.375, 0.085, 0.016), (-0.120, y * 0.362, -0.01, 0.015), (-0.070, y * 0.335, -0.10, 0.018), (-0.030, y * 0.318, -0.125, 0.020)]
        s.add(ht(rim, 5), 0.006)
        s.add(ht([(-0.10, y * 0.325, 0.10, 0.030), (-0.135, y * 0.372, 0.20, 0.006)], 1), 0.014)
    # the neck goes down under the coat
    s.add(tube([(-0.030, 0, 1.47, 0.080), (-0.020, 0, 1.56, 0.051), (-0.006, 0, 1.70, 0.047)], 5), 0.025)
    for y in (1, -1):
        s.add(tube([(0.050, y * 0.014, 1.525, 0.012), (0.018, y * 0.038, 1.60, 0.011), (-0.012, y * 0.060, 1.69, 0.010)], 5), 0.018)
        s.add(tube([(0.062, y * 0.018, 1.512, 0.012), (0.052, y * 0.060, 1.522, 0.011), (0.040, y * 0.10, 1.515, 0.010)], 5), 0.02)
    s.add(loft([(1.20, 0.088, 0.060, 0.004), (1.30, 0.108, 0.085, 0.010), (1.40, 0.104, 0.105, 0.006), (1.48, 0.078, 0.110, -0.005), (1.54, 0.050, 0.08, -0.012)]), 0.03)
    return s


WIDE = 0.124
EYE, BALL = (0.212, 0.130, 0.004), 0.100


def upper(y):
    return -0.258 + 0.09 * y + 0.052 * (np.abs(y) / WIDE) ** 2.2


def lower(y):
    return -0.206 + 0.09 * y - 0.122 * (1 - np.clip(np.abs(y) / WIDE, 0, 1) ** 2) ** 0.62


def mouth(p):
    q = (p - AT) / S
    y, z = q[:, 1], q[:, 2]
    up, lo = upper(y), lower(y)
    return np.maximum(np.maximum(lo - z, z - up) * 0.75, np.maximum(0.12 - q[:, 0], np.abs(y) - WIDE)) * S


def lids(side):
    c = vec(*h(EYE[0], side * EYE[1], EYE[2]))
    def f(p):
        q = (p - c) / S
        shell = np.sqrt((q * q).sum(1)) - (BALL + 0.012)
        y = q[:, 1] * side
        t = np.clip((y + 0.086) / 0.180, 0, 1)
        up = -0.006 + 0.049 * np.abs(np.sin(math.pi * t ** 0.85)) ** 0.75 + 0.022 * t
        lo = -0.010 - 0.036 * np.abs(np.sin(math.pi * t ** 1.2)) ** 0.8 + 0.022 * t
        open_ = np.maximum(q[:, 2] - up, lo - q[:, 2])
        open_ = np.where((y < -0.086) | (y > 0.094), 0.02, open_)
        return np.maximum(np.maximum(shell, -(shell + 0.030)), -open_ * 0.9) * S
    return f


def head_front(s):
    def f(y, z):
        x = s.front(y * S, AT[2] + z * S, start=0.3, far=0.4)[0]
        return (x - AT[0]) / S
    return f


def crack(s, points, seed):
    """A jagged line on the skin through (y, z) in units of the head, with side branches."""
    rng = np.random.default_rng(seed)
    lines = []
    def walk(a, b, n, r):
        pts = [np.array(a) + (np.array(b) - np.array(a)) * i / n + (rng.uniform(-r, r, 2) if 0 < i < n else 0) for i in range(n + 1)]
        return pts
    for a, b in zip(points[:-1], points[1:]):
        pts = walk(a, b, 4, 0.012)
        lines.append(pts)
        for k in (1, 3):
            d = rng.uniform(-1, 1, 2)
            lines.append(walk(pts[k], pts[k] + d / np.linalg.norm(d) * 0.05, 2, 0.008))
    out = []
    for l in lines:
        l = np.array(l)
        x = s.front(l[:, 0] * S, AT[2] + l[:, 1] * S, start=0.3, far=0.5)
        out.append(np.stack([x, l[:, 0] * S, AT[2] + l[:, 1] * S], 1))
    return out


def skin_paint(cracks):
    def paint(p, n, bend):
        q = (p - AT) / S
        x, y, z = q.T
        c = mix(SKIN, PALE, smooth(-0.2, 0.9, n[:, 2] * 0.4 + n[:, 0] * 0.6)[:, None])
        c = c * (1 + 0.07 * noise(p, 0.03, 1) + 0.05 * noise(p, 0.009, 2))[:, None]
        c = mix(c, DARK, np.clip(-bend * 0.008, 0, 0.45)[:, None])
        c = mix(c, PALE * 1.1, np.clip(bend * 0.006, 0, 0.35)[:, None])
        on_face = (x > 0.1) & (z < 0.3) & (z > -0.5)
        # colour: warm cheeks and nose, lips, dark lids
        def tint(c, color, m):
            return mix(c, rgb(color), (m * on_face)[:, None])
        for s in (1, -1):
            c = tint(c, "#a8685c", 0.42 * np.exp(-(((y - s * 0.17) / 0.075) ** 2 + ((z + 0.12) / 0.055) ** 2)))
            c = tint(c, "#3a2430", 0.75 * np.exp(-(((y - s * 0.137) / 0.085) ** 4 + ((z - 0.045) / 0.045) ** 4)) * (z > 0.0))
        for s in (1, -1):
            a = y * s - EYE[1]
            t = np.clip((a + 0.086) / 0.180, 0, 1)
            top = EYE[2] - 0.006 + 0.049 * np.abs(np.sin(math.pi * t ** 0.85)) ** 0.75 + 0.022 * t
            m = smooth(0.020, 0.010, np.abs(z - top - 0.004)) * ((a > -0.080) & (a < 0.130))
            wing = smooth(0.012, 0.006, np.abs(z - (EYE[2] + 0.016 + 0.55 * (a - 0.088)))) * ((a > 0.075) & (a < 0.125))
            c = tint(c, "#120a10", np.clip(m + wing, 0, 1))
        c = tint(c, "#a8685c", 0.3 * np.exp(-((y / 0.05) ** 2 + ((z + 0.14) / 0.05) ** 2)))
        up, lo = upper(y), lower(y)
        side = smooth(WIDE + 0.012, WIDE - 0.01, np.abs(y))
        lips = np.maximum(smooth(0.021, 0.013, np.abs(z - up - 0.006)), smooth(0.026, 0.016, np.abs(z - lo + 0.008))) * side
        c = tint(c, "#6a3c3c", lips * 0.75)
        inside = (z < up - 0.004) & (z > lo + 0.004) & (np.abs(y) < WIDE) & (n[:, 0] < 0.5)
        deep = inside & (x < 0.30)
        c[deep] = mix(rgb("#2a0c12"), rgb("#8a3038"), smooth(-0.30, -0.345, z[deep])[:, None])
        rough = np.full(len(p), 0.55, F) - 0.2 * lips * on_face
        # eyebrows, sharp and amused
        for s in (1, -1):
            a = y * s
            mid = np.interp(a, [0.035, 0.10, 0.19, 0.265], [0.088, 0.128, 0.160, 0.118])
            w = np.interp(a, [0.030, 0.06, 0.16, 0.27], [0.010, 0.024, 0.020, 0.002])
            m = smooth(1.15, 0.8, np.abs(z - mid) / w) * ((a > 0.03) & (a < 0.27)) * (1 + 0.25 * np.sin((a * 1.0 + z * 1.6) * 260))
            c = tint(c, "#0f2a1e", np.clip(m, 0, 1))
        d = np.full(len(p), 9, F)
        for l in cracks:
            d = np.minimum(d, line_distance(p, l))
        m = smooth(0.0021, 0.0010, d)
        c = mix(c, DARK * 0.8, (0.6 * smooth(0.0052, 0.002, d))[:, None])
        c = mix(c, GOLD, m[:, None])
        return c, rough, np.zeros(len(p), F), c * m[:, None]
    return paint


def eye_shape():
    s = Shape("eyes", step=0.0016)
    for y in (1, -1):
        s.add(hb((EYE[0], y * EYE[1], EYE[2]), (BALL, BALL, BALL)))
    def paint(p, n, bend):
        q = (p - AT) / S
        side = np.sign(q[:, 1])
        y, z = q[:, 1] - side * (EYE[1] - 0.004), q[:, 2] - (EYE[2] + 0.010)
        r = np.sqrt(y * y + z * z)
        c = np.tile(rgb("#f6ead2"), (len(p), 1)) * (1 - 0.45 * smooth(0.02, 0.055, z))[:, None]
        a = np.arctan2(z, y)
        iris = mix(rgb("#ffd34a"), rgb("#c86a08"), np.clip(smooth(0.020, 0.040, r) + 0.25 * np.sin(a * 17) * smooth(0.012, 0.03, r), 0, 1)[:, None])
        m = smooth(0.0465, 0.0435, r)
        c = mix(c, iris, m[:, None])
        glow = iris * (m * 0.55)[:, None]
        k = smooth(0.0165, 0.0140, r) + smooth(0.0400, 0.0445, r) * m
        c = mix(c, rgb("#1a0c06"), np.clip(k, 0, 1)[:, None])
        glow = glow * (1 - np.clip(k, 0, 1))[:, None]
        light = smooth(0.0115, 0.009, np.sqrt((y - 0.016) ** 2 + (z - 0.018) ** 2))
        c = mix(c, rgb("#ffffff"), light[:, None])
        glow = glow + light[:, None]
        return c, np.full(len(p), 0.12, F), np.zeros(len(p), F), glow
    s.paint = paint
    return s


def teeth_shape():
    s = Shape("teeth", step=0.0018)
    s.add(ht([(0.10, 0.130, -0.225, 0.030), (0.228, 0.095, -0.262, 0.040), (0.286, 0.048, -0.272, 0.042), (0.300, 0, -0.275, 0.042), (0.286, -0.048, -0.272, 0.042), (0.228, -0.095, -0.262, 0.040), (0.10, -0.130, -0.225, 0.030)], flat=0.5, side=(1, 0, 0)))
    s.add(hb((0.17, 0, -0.372), (0.085, 0.070, 0.034)))  # the tongue
    def paint(p, n, bend):
        x, y, z = ((p - AT) / S).T
        c = np.tile(rgb("#fffaf0"), (len(p), 1))
        line = np.abs((np.abs(y) * (1 + 0.5 * np.abs(y)) / 0.036) % 1 - 0.0)
        line = np.minimum(line, 1 - line)
        c = c * (1 - 0.42 * smooth(0.10, 0.02, line))[:, None]
        m = z < -0.325
        c[m] = rgb("#a8484e")
        return c, np.full(len(p), 0.22, F), np.zeros(len(p), F), c * 0.0
    s.paint = paint
    return s


def hair_shape():
    s = Shape("hair", step=0.0026)
    s.add(hb((-0.115, 0, 0.215), (0.375, 0.325, 0.325)))
    s.cut((lambda p: hairline(p), vec(*h(-0.6, -0.5, -0.5)), vec(*h(0.6, 0.5, 0.45))), 0.012)
    rng = np.random.default_rng(5)
    s.locks = []
    for row, (count, z0, back) in enumerate(((8, 0.335, 0.05), (9, 0.44, -0.08), (9, 0.44, -0.24), (9, 0.33, -0.33), (8, 0.20, -0.36), (7, 0.06, -0.36), (6, -0.08, -0.34))):
        for i in range(count):
            t = (i + 0.5 * (row % 2)) / (count - 1) * 2 - 1
            a = t * (1.15 if row < 2 else 1.35)
            y = math.sin(a) * (0.27 if row < 1 else 0.30)
            x = back + 0.24 * math.cos(a) if row < 2 else back + 0.10 * math.cos(a)
            z = z0 - (1 - math.cos(a)) * (0.26 if row < 4 else 0.08)
            j = rng.uniform(-1, 1, 4)
            up = [0.185, 0.19, 0.13, 0.05, -0.02, -0.05, -0.07][row]
            long = 0.33 + 0.07 * j[0] + 0.05 * (row in (1, 2))
            p = [(x - 0.01, y * 0.86, z - 0.085, 0.020), (x - long * 0.1, y * 1.04, z + up * 0.45, 0.044), (x - long * 0.35, y * 1.12 + 0.01 * j[1], z + up, 0.058 + 0.014 * j[2]), (x - long * 0.75, y * 1.22 + 0.02 * j[1], z + up * 1.1 - 0.02, 0.040), (x - long * 1.08, y * 1.34 + 0.03 * j[1], z + up * 1.5 + 0.03 * j[3], 0.004)]
            s.locks.append((p, unit((p[-1][0] - p[-2][0], p[-1][1] - p[-2][1], p[-1][2] - p[-2][2]))))
            s.add(ht(p, 5, flat=0.62, side=(0.25, -math.sin(a) * 0.9, math.cos(a))), 0.010)
            for turn in (-1, 1):  # two thinner strands beside each lock
                w = rng.uniform(0.6, 1.0, 3)
                thin = [(q[0] + 0.03 * w[2], q[1] + turn * m * 0.030 * w[0] * math.cos(a), q[2] + turn * m * 0.030 * w[0] * abs(math.sin(a)) + m * 0.022 * w[1], q[3] * r) for q, m, r in zip(p, (0.3, 1.0, 1.7, 2.1, 2.9), (0.7, 0.55, 0.50, 0.42, 0.8))]
                s.add(ht(thin, 5, flat=0.7, side=(0.25, -math.sin(a) * 0.9, math.cos(a))), 0.004)
    for y in (1, -1):  # in front of the ears
        s.add(ht([(0.10, y * 0.275, 0.16, 0.040), (0.045, y * 0.298, 0.05, 0.032), (0.03, y * 0.285, -0.08, 0.005)], 5, flat=0.5, side=(0, 1, 0)), 0.012)
    def strands(p):
        q = (p - AT) / S
        return 0.0012 * np.sin(np.arctan2(q[:, 1], q[:, 2] + 0.35) * 120 + 2.0 * noise(p, 0.05, 4)) + 0.0006 * noise(p * vec(0.25, 1, 1), 0.004, 6)
    s.push(strands, h(-1, -1, -1), h(1, 1, 1))
    def paint(p, n, bend):
        x, y, z = ((p - AT) / S).T
        c = mix(rgb("#06301f"), rgb("#27a06a"), np.clip(0.36 + 0.40 * n[:, 2] + bend * 0.006, 0, 1)[:, None])
        c = mix(c, rgb("#4cf0a4"), (smooth(-0.25, -0.80, x) * 0.7)[:, None])
        return c, np.full(len(p), 0.66, F), np.zeros(len(p), F), c * 0
    s.paint = paint
    return s


def feelers_shape():
    """Two long threads of light that grow out of her forehead."""
    s = Shape("feelers", step=0.0018)
    for y in (1, -1):
        line = [(0.085, y * 0.030, 1.900, 0.0095), (0.108, y * 0.036, 1.955, 0.0080), (0.098, y * 0.052, 2.060, 0.0062), (0.020, y * 0.085, 2.150, 0.0054), (-0.110, y * 0.135, 2.185, 0.0048), (-0.235, y * 0.190, 2.150, 0.0044)]
        s.add(tube(line, 8))
        s.add(ball((-0.240, y * 0.192, 2.148), (0.019, 0.012, 0.012)), 0.006)
    def paint(p, n, bend):
        c = mix(rgb("#d87a10"), rgb("#ffc040"), smooth(1.92, 2.15, p[:, 2])[:, None])
        return c, np.full(len(p), 0.35, F), np.zeros(len(p), F), c * (0.25 + 0.45 * smooth(1.92, 2.15, p[:, 2]))[:, None]
    s.paint = paint
    return s


def hairline(p):
    """Inside = the face, where no hair grows."""
    x, y, z = ((p - AT) / S).T
    edge = 0.300 - 1.5 * np.abs(y) ** 2.0 + 0.012 * np.sin(np.abs(y) * 60)
    face = np.maximum(z - edge, 0.02 - x)
    ear = np.maximum(z - 0.10, -0.12 - x)
    return np.minimum(face, ear) * S


def head_parts():
    skin = head_shape()
    cracks = crack(skin, [(0.245, -0.02), (0.20, -0.14), (0.205, -0.30), (0.15, -0.42)], 2) + crack(skin, [(0.20, -0.14), (0.13, -0.10)], 4) + crack(skin, [(-0.05, 0.33), (-0.075, 0.22), (-0.03, 0.15)], 5) + crack(skin, [(0.10, -0.58), (0.05, -0.72), (0.08, -0.86), (0.02, -0.98)], 7)
    skin.paint, skin.cracks = skin_paint(cracks), cracks
    return [skin, eye_shape(), teeth_shape(), hair_shape(), feelers_shape()]


# --- the body. Joints of the arms: shoulder, elbow, wrist
ARMS = {"l": (vec(-0.005, 0.178, 1.468), vec(0.060, 0.400, 1.245), vec(0.290, 0.455, 1.150)),
        "r": (vec(-0.005, -0.178, 1.468), vec(0.070, -0.430, 1.300), vec(0.205, -0.535, 1.510))}
TORSO = [(0.90, 0.112, 0.160, -0.005), (0.99, 0.118, 0.168, -0.008), (1.12, 0.090, 0.122, 0.002), (1.24, 0.103, 0.136, 0.010), (1.36, 0.112, 0.156, 0.008), (1.44, 0.102, 0.166, 0.0), (1.50, 0.078, 0.140, -0.008), (1.545, 0.056, 0.085, -0.014)]
LEATHER, WORN, NIGHT = rgb("#472919"), rgb("#98643e"), rgb("#22130e")


def side_of(name):
    return 1 if name == "l" else -1


def hand(s, wrist, d, n, curls, spread, thumb, size=1.22):
    """Palm and five fingers; d = where the fingers go, n = where the palm looks. Gives the tips for the claws."""
    side = 1 if wrist[1] > 0 else -1
    d, a, n = frame(d, n)
    a = a * side * (1 if thumb > 0 else -1)
    k = size
    c = wrist + d * 0.050 * k
    s.add(tube([(*(wrist - d * 0.03), 0.026), (*(wrist + d * 0.015), 0.025 * k)], 1), 0.02)
    s.add(ball(c, (0.046 * k, 0.040 * k, 0.019 * k), (d, a, n)), 0.02)
    s.add(ball(c + d * 0.018 * k, (0.030 * k, 0.041 * k, 0.017 * k), (d, a, n)), 0.012)
    tips = []
    for i, (long, r) in enumerate(((0.070, 0.0108), (0.080, 0.0112), (0.074, 0.0106), (0.058, 0.0094))):
        t = (i - 1.5) / 1.5
        root = c + a * (-t * 0.032 * k) + d * (0.036 - 0.006 * abs(t)) * k
        w = unit(d - a * t * spread[i] )
        line = [(*(root - w * 0.02 * k), r * k)]
        at, bend = root, 0.0
        line.append((*at, r * 1.12 * k))
        for part, c1 in zip((0.44, 0.31, 0.25), curls[i]):
            bend += c1
            way = w * math.cos(bend) + n * math.sin(bend)
            at = at + way * long * part * k
            line.append((*at, r * k * (1.06 if part > 0.3 else 0.72)))
        s.add(tube(line, 4), 0.006)
        tips.append((at, way, r * k))
    w = unit(d * 0.55 + a * 0.85 + n * 0.25)
    root = c + a * 0.026 * k - d * 0.020 * k
    mid = root + w * 0.040 * k
    w2 = unit(d * 0.85 + a * 0.30 + n * 0.50)
    tip = mid + w2 * 0.042 * k
    s.add(tube([(*(root - w * 0.01), 0.016 * k), (*root, 0.0165 * k), (*mid, 0.0128 * k), (*tip, 0.0082 * k)], 4), 0.010)
    tips.append((tip, w2, 0.0095 * k))
    return tips, c, n


def arms_shape():
    s = Shape("arms", step=0.0026)
    s.tips = []
    for name, (a, e, w) in ARMS.items():
        d = unit(w - e)
        s.add(tube([(*(e + d * 0.045), 0.038), (*(e + d * 0.085), 0.043), (*(e + d * 0.15), 0.037), (*w, 0.026)], 5), 0.0)
        for off, r in ((0.012, 0.030), (-0.012, 0.028)):
            x = np.cross(d, vec(0, 0, 1))
            s.add(tube([(*(e + d * 0.05 + x * off), r), (*(e + d * 0.10 + x * off * 1.3), r * 0.95), (*(e + d * 0.19 + x * off * 0.5), 0.016)], 5), 0.02)
    a, e, w = ARMS["l"]
    tips, s.left, _ = hand(s, w, (0.96, 0.10, -0.10), (-0.10, 0.0, -1.0), ((0.30, 0.45, 0.35), (0.10, 0.55, 0.40), (0.25, 0.60, 0.45), (0.45, 0.60, 0.45)), (0.42, 0.14, 0.22, 0.55), 1)
    s.tips += tips
    a, e, w = ARMS["r"]
    tips, s.right, s.palm = hand(s, w, (0.15, -0.12, 1.0), (0.95, 0.05, 0.05), ((0.55, 0.55, 0.30), (0.50, 0.55, 0.30), (0.55, 0.55, 0.30), (0.60, 0.55, 0.30)), (0.30, 0.10, 0.12, 0.35), 1)
    s.tips += tips
    cracks = []
    rng = np.random.default_rng(8)
    for name, (a, e, w) in ARMS.items():
        d = unit(w - e)
        for turn in (0.6, 2.3, 4.2):
            x = unit(np.cross(d, vec(0.2, 0.3, 1)))
            y = np.cross(d, x)
            line = []
            for i, t in enumerate(np.linspace(0.10, 0.34, 9)):
                q = turn + rng.uniform(-0.35, 0.35) + t
                p = e + d * t + (x * math.cos(q) + y * math.sin(q)) * 0.05
                for _ in range(8):  # onto the skin
                    g, _b = s.look(p[None, :].astype(F))
                    p = p - g[0] * s(p[None, :].astype(F))[0]
                line.append(p)
                if i in (2, 4, 6):
                    cracks.append(np.array([p, p + (x * rng.uniform(-1, 1) + d * 0.6) * 0.022, p + (x * rng.uniform(-1, 1) + d) * 0.036]))
            cracks.append(np.array(line))
    s.paint, s.cracks = skin_paint(cracks), cracks
    return s


def claws_shape(tips):
    s = Shape("claws", step=0.0018)
    for at, way, r in tips:
        s.add(tube([(*(at - way * 0.006), r * 0.80), (*(at + way * 0.014), r * 0.86), (*(at + way * 0.036 + vec(0, 0, -0.002)), r * 0.50), (*(at + way * 0.060 + vec(0, 0, -0.007)), r * 0.08)], 4))
    def paint(p, n, bend):
        d = np.min([np.linalg.norm(p - at, axis=1) for at, _, _ in tips], 0)
        c = mix(rgb("#0c7a50"), rgb("#8affcf"), smooth(0.0, 0.055, d)[:, None]) * (0.8 + 0.3 * n[:, 2:3])
        return c, np.full(len(p), 0.16, F), np.zeros(len(p), F), c * 0.5
    s.paint = paint
    return s


def leather(seams=(), base=LEATHER, worn=WORN, rough=0.48, grain=1.0):
    """Worn leather: dark in the folds, light on the edges, with stitches along the seams."""
    def paint(p, n, bend):
        big, small = noise(p, 0.07, 11), noise(p, 0.016, 12)
        c = base * (1 + 0.16 * big + 0.10 * small)[:, None]
        c = mix(c, NIGHT, np.clip(-bend * 0.011 + 0.10 * (n[:, 2] < -0.3), 0, 0.75)[:, None])
        edge = np.clip(bend * 0.010 - 0.04 + 0.10 * small, 0, 0.8)
        c = mix(c, worn, edge[:, None])
        c = mix(c, worn * 0.9, (0.22 * smooth(0.25, 0.9, n[:, 2]))[:, None])
        rg = np.clip(rough + 0.10 * big - 0.12 * edge, 0.2, 1)
        for line in seams:
            d = line_distance(p, line)
            c = mix(c, NIGHT, (0.8 * smooth(0.0030, 0.0012, d))[:, None])
            dash = np.sin((p @ unit(vec(0.3, 0.35, 0.9))) * 900) > 0.0
            c = mix(c, rgb("#c8925a"), (0.6 * smooth(0.0016, 0.0008, np.abs(d - 0.0062)) * dash)[:, None])
        return c, rg.astype(F), np.zeros(len(p), F), c * 0
    return paint


def folds(around, way, size, high, far):
    """Creases across a limb near a joint."""
    around, way = vec(*around), unit(way)
    def f(p):
        q = p - around
        t = q @ way
        near = np.exp(-(np.linalg.norm(q, axis=1) / far) ** 2)
        return -high * near * (np.abs(np.sin(t / size * math.pi + 2.2 * noise(p, 0.05, 21))) ** 0.7 - 0.5)
    return f, around - far * 2, around + far * 2


def coat_shape():
    s = Shape("coat", step=0.0042)
    s.add(loft(TORSO, 0.016))
    for y in (1, -1):
        s.add(ball((0.074, y * 0.070, 1.352), (0.062, 0.066, 0.064)), 0.045)
        s.add(ball((-0.050, y * 0.085, 1.40), (0.060, 0.075, 0.090)), 0.04)
        s.add(tube([(-0.008, y * 0.050, 1.545, 0.040), (-0.008, y * 0.120, 1.508, 0.050), (-0.005, y * 0.172, 1.472, 0.060)], 4), 0.03)
    for name, (a, e, w) in ARMS.items():
        d, d2 = unit(e - a), unit(w - e)
        s.add(tube([(*a, 0.064), (*(a + d * 0.07), 0.066), (*(a + d * 0.17), 0.058), (*(e - d * 0.03), 0.054), (*(e + d2 * 0.02), 0.055), (*(e + d2 * 0.075), 0.056)], 5), 0.028)
    for name, (a, e, w) in ARMS.items():
        d, d2 = unit(e - a), unit(w - e)
        s.push(*folds(a + d * 0.06, d, 0.040, 0.007, 0.07))
        s.push(*folds(e - d * 0.06, d + d2 * 0.3, 0.028, 0.010, 0.07))
        s.push(*folds(e + d2 * 0.01, d2, 0.026, 0.008, 0.05))
        # a rolled cuff, open so that the arm comes out of it
        for k, (t, r) in enumerate(((0.056, 0.0125), (0.078, 0.0135), (0.098, 0.0115))):
            s.add(ring(e + d2 * t, d2 + 0.10 * vec(0.3, 0, 1) * (k - 1), 0.053 + 0.004 * k, r), 0.005)
        s.cut(tube([(*(e + d2 * 0.085), 0.046), (*(e + d2 * 0.20), 0.052)], 1), 0.004)
    s.push(*folds((0.02, 0, 1.17), (0.1, 0.15, 1), 0.040, 0.0045, 0.13))
    # open at the neck in a deep V
    def neck(p):
        t = np.clip((p[:, 2] - 1.285) / 0.27, -0.2, 1.3)
        return np.maximum(np.abs(p[:, 1]) - 0.066 * t, -p[:, 0] - 0.005)
    s.cut((neck, vec(-0.01, -0.12, 1.24), vec(0.3, 0.12, 1.68)), 0.006)
    s.cut(loft([(1.50, 0.062, 0.070, -0.012), (1.56, 0.066, 0.070, -0.014), (1.62, 0.070, 0.074, -0.016)]), 0.008)
    f = lambda y, z: float(s.front(y, z)[0])
    seams = [[(f(0.0, z), 0.0, z) for z in np.linspace(1.08, 1.29, 12)]]
    for y in (1, -1):
        seams.append([(f(y * w, z), y * w, z) for z, w in zip(np.linspace(1.06, 1.48, 18), np.interp(np.linspace(0, 1, 18), [0, 0.3, 0.7, 1], [0.072, 0.060, 0.085, 0.135]))])
        a, e, w = ARMS["l" if y > 0 else "r"]
        seams.append([(*(a + vec(x, -y * 0.022 + y * 0.012 * zz, zz)),) for x, zz in [(0.066 * math.cos(t), 0.066 * math.sin(t)) for t in np.linspace(-1.6, 4.0, 20)]])
    for line in [] if PLAIN else seams:
        s.cut(tube([(*p, 0.0022) for p in line], 1), 0.004)
    s.paint = leather(seams)
    s.f = f
    return s


def ring(c, n, big, small, wide=1.0):
    """A thick ring around n; wide = its second half-axis."""
    c, n = vec(*c), unit(n)
    def f(p):
        q = p - c
        t = q @ n
        r = np.sqrt(np.maximum(((q - t[:, None] * n) ** 2).sum(1), 0)) - big
        return np.sqrt(r * r + t * t) - small
    return f, c - big - small, c + big + small


def band(rows, thick, z_of, high):
    """A strap around the body: rows = the loft under it, z_of(angle) = its middle, high = half its width."""
    f0, low, top = loft(rows)
    def f(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        return np.maximum(np.maximum(f0(p) - thick, -(f0(p) + 0.012)), np.abs(p[:, 2] - z_of(a)) - high)
    z = z_of(np.linspace(-3.2, 3.2, 40))
    return f, vec(low[0] - thick, low[1] - thick, z.min() - high), vec(top[0] + thick, top[1] + thick, z.max() + high)


WAIST = [(0.88, 0.140, 0.190, -0.006), (0.99, 0.137, 0.187, -0.008), (1.05, 0.124, 0.160, -0.003), (1.12, 0.108, 0.140, 0.002), (1.20, 0.112, 0.146, 0.006)]


def sash_shape():
    s = Shape("sash", step=0.0034)
    for k, (z, tilt, t) in enumerate(((1.090, 0.012, 0.017), (1.050, -0.014, 0.020), (1.012, 0.008, 0.019))):
        s.add(band(WAIST, t, lambda a, z=z, tilt=tilt: z + tilt * np.sin(a + 0.4), 0.026), 0.007)
    s.push(lambda p: 0.0020 * np.sin(p[:, 2] * 260 + 2.0 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 2) + 1.5 * noise(p, 0.05, 3)), (-0.3, -0.3, 0.95), (0.3, 0.3, 1.15))
    def paint(p, n, bend):
        a = np.arctan2(p[:, 1], p[:, 0]) * 0.15
        c = rgb("#c08a20") * (1 + 0.12 * noise(p, 0.03, 5))[:, None]
        c = mix(c, rgb("#ffd66a"), (weave(a, p[:, 2]) * 0.55)[:, None])
        c = mix(c, rgb("#4a2a08"), np.clip(-bend * 0.012, 0, 0.8)[:, None])
        return c, np.full(len(p), 0.55, F), np.zeros(len(p), F), c * 0
    s.paint = paint
    return s


def weave(u, v):
    """Gold threads in zigzag, like cracks in stone."""
    z = np.abs(((u * 60 + np.abs((v * 42) % 1 - 0.5) * 1.1) % 1) - 0.5)
    return smooth(0.10, 0.04, z)


def belts_shape():
    s = Shape("belts", step=0.003)
    s.add(band(WAIST, 0.030 + BELT, lambda a: 1.062 - 0.012 * np.cos(a), 0.0135), 0.002)
    s.add(band(WAIST, 0.031 + BELT, lambda a: 0.985 - 0.040 * np.sin(a - 0.2), 0.0145), 0.002)
    # the pouch on her right hip
    turn = frame((0.25, -0.05, -0.15), (0.15, -1, 0.05))
    s.add(box((0.055, -0.222, 0.925), (0.046, 0.055, 0.028), turn, 0.014), 0.004)
    s.add(box((0.056, -0.236, 0.952), (0.050, 0.030, 0.024), turn, 0.012), 0.002)
    for name in ("l", "r"):  # boots and the thigh get their straps
        y = side_of(name) * 0.112
        for z, r, x in ((0.148, 0.064, -0.004), (0.285, 0.082, -0.012)):
            s.add(ring((x, y, z), (0.05, 0, 1), r, 0.0085), 0.0)
            s.add(ring((x, y, z + 0.009), (0.05, 0, 1), r, 0.0075), 0.003)
    for dz in (-0.010, 0.0, 0.010):
        s.add(ring((0.010, 0.104, 0.775 + dz), (0.06, -0.10, 1), 0.0955, 0.0070), 0.004)
    s.paint = leather(base=rgb("#4a2818"), rough=0.42)
    return s


def metal_shape(coat):
    s = Shape("metal", step=0.0018)
    def buckle(at, n, size, up=(0, 0, 1)):
        n = unit(n)
        t = frame(up, n)
        c = vec(*at)
        s.add(box(c, (size, size * 1.15, 0.0045), t, 0.004), 0)
        s.cut(box(c, (size * 0.62, size * 0.78, 0.02), t, 0.003), 0.001)
        s.add(tube([(*(c - t[1] * size), 0.0034), (*(c + t[1] * size * 0.9), 0.0026)], 1), 0.001)
    buckle((0.162 + BELT, 0.020, 1.048), (1, 0.12, 0.12), 0.026)
    buckle((0.143 + BELT * 0.75, -0.115 - BELT * 0.65, 1.008), (0.75, -0.65, 0), 0.021)
    for name in ("l", "r"):
        y = side_of(name) * 0.112
        for z, r, x in ((0.152, 0.064, -0.004), (0.290, 0.082, -0.012)):
            w = unit((1, side_of(name) * 0.7, 0))
            buckle(vec(x, y, z) + w * (r + 0.007), w, 0.0165)
    w = unit((1, 0.5, 0))
    buckle(vec(0.010, 0.104, 0.782) + w * 0.103, w, 0.019)
    for z in (1.125, 1.175, 1.225, 1.272):
        s.add(ball((coat.f(0.014, z) + 0.002, 0.014, z), (0.0055, 0.0095, 0.0095)), 0)
    for y in (1, -1):
        s.add(ball((0.020, y * 0.196, 1.532), (0.0095, 0.0095, 0.006)), 0)
    def paint(p, n, bend):
        c = mix(rgb("#8a5a18"), rgb("#ffdc8a"), np.clip(0.42 + 0.3 * n[:, 2] + bend * 0.004 + 0.15 * noise(p, 0.006, 3), 0, 1)[:, None])
        return c, np.full(len(p), 0.30, F), np.full(len(p), 0.75, F), c * 0
    s.paint = paint
    return s


def legs_shape():
    s = Shape("trousers", step=0.0042)
    s.add(loft([(0.86, 0.085, 0.140, -0.004), (0.93, 0.115, 0.172, -0.006), (1.00, 0.118, 0.168, -0.008), (1.06, 0.105, 0.145, -0.002)]))
    seams = []
    for name in ("l", "r"):
        y = side_of(name)
        s.add(tube([(-0.004, y * 0.082, 0.94, 0.100), (0.008, y * 0.096, 0.80, 0.090), (0.016, y * 0.106, 0.64, 0.071), (0.016, y * 0.110, 0.53, 0.060), (-0.002, y * 0.112, 0.42, 0.058)], 6), 0.03)
        s.add(ball((0.038, y * 0.110, 0.535), (0.040, 0.044, 0.050)), 0.03)
        s.push(*folds((0.02, y * 0.108, 0.56), (0.25, 0.1, 1), 0.034, 0.008, 0.085))
        s.push(*folds((0.0, y * 0.06, 0.90), (0.5, y * 0.8, 1), 0.040, 0.008, 0.090))
        seams.append([(0.010, y * (0.100 + r), z) for z, r in ((0.95, 0.088), (0.80, 0.087), (0.64, 0.069), (0.50, 0.062))])
    def paint(p, n, bend):
        c = rgb("#332c36") * (1 + 0.10 * noise(p, 0.04, 5) + 0.08 * noise(p * vec(1, 1, 0.25), 0.005, 6))[:, None]
        c = mix(c, rgb("#0e0a12"), np.clip(-bend * 0.012, 0, 0.8)[:, None])
        c = mix(c, rgb("#6a6070"), np.clip(bend * 0.008 + 0.10 * n[:, 0], 0, 0.5)[:, None])
        for l in seams:
            c = mix(c, rgb("#0e0a12"), (0.7 * smooth(0.003, 0.001, line_distance(p, l)))[:, None])
        return c, np.full(len(p), 0.72, F), np.zeros(len(p), F), c * 0
    s.paint = paint
    return s


def boots_shape():
    s = Shape("boots", step=0.0038)
    for name in ("l", "r"):
        y = side_of(name)
        m = y * 0.112
        out = y * 0.012
        s.add(tube([(0.0, m, 0.085, 0.050), (-0.004, m, 0.15, 0.053), (-0.014, m, 0.27, 0.070), (-0.010, m, 0.36, 0.074), (0.0, m, 0.46, 0.074)], 6))
        # the foot: heel, instep, toe
        s.add(ball((-0.032, m, 0.050), (0.048, 0.042, 0.050)), 0.03)
        s.add(tube([(0.0, m, 0.100, 0.046), (0.060, m + out * 0.5, 0.066, 0.043), (0.125, m + out, 0.046, 0.040), (0.158, m + out, 0.042, 0.034)], 5), 0.03)
        s.cut(box((0.05, m, -0.030), (0.3, 0.1, 0.045)), 0.004)
        s.push(*folds((0.0, m, 0.130), (0.5, 0, 1), 0.024, 0.008, 0.055))
        s.push(*folds((-0.01, m, 0.34), (0.1, 0.1, 1), 0.040, 0.005, 0.08))
        # a turned down top with a notch in front
        cuff = Shape("cuff")
        cuff.ops.append(("add", *tube([(0.0, m, 0.425, 0.096), (0.002, m, 0.48, 0.097), (0.006, m, 0.555, 0.112)], 4), 0))
        s.add(tube([(0.0, m, 0.415, 0.0905), (0.002, m, 0.47, 0.092), (0.006, m, 0.515, 0.101)], 4), 0.004)
        s.cut(box((0.0, m, 0.625), (0.2, 0.15, 0.062)), 0.006)
        s.cut(tube([(0.004, m, 0.49, 0.068), (0.008, m, 0.60, 0.110)], 1), 0.006)
        s.cut(box((0.105, m, 0.535), (0.055, 0.010, 0.040), frame((0, 0.0, 1), (1, 0, 0.0)), 0.004), 0.008)
        # sole
        sole = [(-0.050, m, 0.030), (0.0, m, 0.028), (0.070, m + out * 0.6, 0.036), (0.135, m + out, 0.038), (0.165, m + out, 0.032)]
        s.add((flat_sole(sole), vec(-0.11, m - 0.07, -0.002), vec(0.22, m + 0.07, 0.03)), 0.0)
    def paint(p, n, bend):
        c, r, mt, g = leather(base=rgb("#3d2317"))(p, n, bend)
        m = smooth(0.0225, 0.0195, p[:, 2])
        c = mix(c, rgb("#1c1210"), m[:, None])
        c = mix(c, c * 0.72, (smooth(0.30, 0.02, p[:, 2]) * (1 - m))[:, None])
        return c, mix(r, 0.8, m), mt, g
    s.paint = paint
    return s


def flat_sole(line):
    def f(p):
        best = np.full(len(p), 9, F)
        for a, b in zip(line[:-1], line[1:]):
            d = vec(b[0] - a[0], b[1] - a[1])
            q = p[:, :2] - vec(*a[:2])
            t = np.clip(q @ d / float(d @ d), 0, 1)
            best = np.minimum(best, np.linalg.norm(q - t[:, None] * d, axis=1) - (a[2] + (b[2] - a[2]) * t) - 0.007)
        heel = np.where((p[:, 0] > 0.008) & (p[:, 0] < 0.055), 0.009, 0.0)  # an arch behind the heel
        return np.maximum(np.maximum(best, p[:, 2] - 0.021), heel - p[:, 2])
    return f


# --- cloth: points, faces and colours made straight from a map (u, v)
def cloth(points, faces, uv, back, colour, rough=0.5):
    """colour(u, v, back, points) -> rgb."""
    a, b, c = points[faces[:, 0]], points[faces[:, 1]], points[faces[:, 2]]
    fn = np.cross(b - a, c - a)
    n = np.zeros_like(points)
    for i in range(4):
        np.add.at(n, faces[:, i], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    col = colour(uv[:, 0], uv[:, 1], back, points, n)
    k = len(points)
    return points.astype(F), faces, col, np.full(k, rough, F), np.zeros(k, F), col * 0


def worn_leather(u, v, back, p, n, inner="#2c1a22"):
    c = LEATHER * (1 + 0.16 * noise(p, 0.07, 11) + 0.10 * noise(p, 0.016, 12))[:, None]
    c = mix(c, WORN, (0.25 * smooth(0.1, 0.9, n[:, 2]) * (back == 0))[:, None])
    inside = rgb(inner) * (1 + 0.1 * noise(p, 0.02, 13))[:, None]
    return np.where((back == 1)[:, None], inside, c)


def tails():
    """The long coat below the belt: one piece of leather, open in front, with deep folds."""
    def wave(a, v):
        return (0.55 * np.sin(a * 5.0 + 0.7) + 0.35 * np.sin(a * 9.0 + 2.1 + v * 1.2) + 0.18 * np.sin(a * 14 + v * 2.0)) * smooth(0.05, 1.0, v)
    def turn(u, v):  # the front opens wider towards the ground
        half = 144 - 26 * smooth(0.0, 1.0, v)
        return np.radians(180 + (u * 2 - 1) * half)
    def f(u, v):
        a = turn(u, v)
        corner = np.exp(-(np.minimum(u, 1 - u) / 0.07) ** 2)
        k = smooth(0, 1, v) * 0.35 + v * 0.65
        rx = 0.138 + 0.215 * k + 0.040 * wave(a, v)
        ry = 0.186 + 0.165 * k + 0.040 * wave(a, v)
        z = 1.035 - 0.735 * v - 0.030 * v * corner + 0.012 * np.sin(a * 7) * v + 0.13 * v ** 3 * np.exp(-((u - 0.5) / 0.055) ** 2)
        x = -0.006 - 0.045 * k + np.cos(a) * rx + 0.03 * corner * v
        y = np.sin(a) * (ry + 0.030 * corner * v)
        p = np.stack([x, y, z], 1)
        r = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        return p + r * (0.0018 * noise(p.astype(F), 0.060, 31) + 0.0008 * noise(p.astype(F), 0.014, 32))[:, None]
    def colour(u, v, back, p, n):
        c = worn_leather(u, v, back, p, n)
        a = turn(u, v)
        c = c * (1 + 0.30 * np.clip(wave(a, v), -1, 1) * (1 - 2 * back))[:, None]  # light on the ridges, dark between them
        edge = np.minimum(np.minimum(u, 1 - u) * 1.9, (1 - v) * 0.74)
        c = mix(c, WORN * 1.05, (smooth(0.019, 0.016, edge) * (back == 0) * 0.75)[:, None])
        c = mix(c, NIGHT, (0.8 * smooth(0.0022, 0.0010, np.abs(edge - 0.0195)))[:, None])
        dash = np.sin((u * 1.9 + v * 0.74) * 560) > -0.2
        c = mix(c, rgb("#e0ac70"), (0.9 * smooth(0.0016, 0.0008, np.abs(edge - 0.024)) * dash * (back == 0))[:, None])
        for s in (0.30, 0.5, 0.70):
            c = mix(c, NIGHT, (0.7 * smooth(0.0016, 0.0006, np.abs(u - s)) * (back == 0))[:, None])
        return mix(c, c * 0.62, smooth(0.75, 1.0, v)[:, None] * 0.5)
    return f if PLAIN else cloth(*flipped(sheet(f, 420, 200, 0.011)), colour, 0.5)


def collar():
    """Stands up around the neck and goes over into the lapels."""
    def f(u, v):
        a = np.radians(48 + 264 * u)
        side = np.abs(u - 0.5) * 2
        high = 0.120 - 0.030 * side ** 3
        flare = 0.012 + 0.040 * v ** 1.4
        x = -0.014 + np.cos(a) * (0.064 + flare + 0.012 * side * v)
        y = np.sin(a) * (0.074 + flare * 1.1)
        z = 1.530 + high * v - 0.016 * np.cos(a) + 0.006 * np.sin(a * 5) * v
        return np.stack([x, y, z], 1)
    return f


def rim_colour(wu, wv):
    def colour(u, v, back, p, n):
        c = worn_leather(u, v, back, p, n, "#3a2018")
        edge = np.minimum(np.minimum(u, 1 - u) * wu, (1 - v) * wv)
        c = mix(c, WORN * 1.1, (smooth(0.0055, 0.0030, edge) * 0.9)[:, None])
        c = mix(c, NIGHT, (0.7 * smooth(0.0016, 0.0006, np.abs(edge - 0.0062)))[:, None])
        dash = np.sin((u * wu + v * wv) * 620) > -0.2
        return mix(c, rgb("#e0ac70"), (0.8 * smooth(0.0014, 0.0007, np.abs(edge - 0.0095)) * dash)[:, None])
    return colour


def lapel(coat, s):
    """From the collar to the last button; lies on the coat with a notch."""
    t = np.linspace(0, 1, 30)
    z = 1.555 - 0.280 * t
    inner = np.interp(t, [0, 0.5, 1], [0.062, 0.032, 0.003])
    outer = np.interp(t, [0, 0.18, 0.24, 0.30, 0.42, 1.0], [0.098, 0.108, 0.098, 0.136, 0.134, 0.016])
    drop = np.interp(t, [0, 0.18, 0.24, 0.30, 0.42, 1.0], [0.0, -0.022, -0.010, 0.012, -0.010, 0.0])
    grid = np.zeros((30, 14, 3), F)
    for i in range(30):
        y = inner[i] + (outer[i] - inner[i]) * np.linspace(0, 1, 14)
        zz = z[i] + drop[i] * np.linspace(0, 1, 14)
        grid[i, :, 1], grid[i, :, 2] = y, zz
    y, zz = grid[:, :, 1].ravel(), grid[:, :, 2].ravel()
    over = coat.front(np.maximum(y, 0.070 * np.maximum(0, (zz - 1.285) / 0.27) + 0.006) * s, zz, start=0.3)
    grid[:, :, 0] = over.reshape(30, 14) + 0.012 + 0.008 * np.sin(np.linspace(0, 1, 14) * math.pi * 0.8)
    grid[:, :, 1] *= s
    def f(u, v):
        a, b = u * 13, v * 29
        i, j = np.minimum(b.astype(int), 28), np.minimum(a.astype(int), 12)
        p, q = (b - i)[:, None], (a - j)[:, None]
        return (grid[i, j] * (1 - q) + grid[i, j + 1] * q) * (1 - p) + (grid[i + 1, j] * (1 - q) + grid[i + 1, j + 1] * q) * p
    return f


def sash_tail():
    def f(u, v):
        w = 0.052 + 0.045 * v
        x = 0.166 + BELT + 0.095 * v ** 1.2 + 0.022 * np.sin(v * 6.0 + u * 1.5) * v + 0.008 * np.sin(u * 9 + v * 5)
        y = 0.050 + 0.135 * v + (u - 0.5) * w * 2 * 0.95 + 0.014 * np.sin(v * 7)
        z = 1.030 - 0.50 * v - 0.030 * (u - 0.5) + 0.010 * np.sin(u * 40) * smooth(0.97, 1, v)
        return np.stack([x, y, z], 1)
    def colour(u, v, back, p, n):
        c = rgb("#c08a20") * (1 + 0.12 * noise(p, 0.03, 5) + 0.25 * np.sin(v * 6.0 + u * 1.5 + 1))[:, None]
        c = mix(c, rgb("#ffd66a"), (weave(v * 0.5, u * 0.14) * 0.6)[:, None])
        edge = np.minimum(u, 1 - u)
        return mix(c, rgb("#7a4c10"), (0.7 * smooth(0.06, 0.03, edge) + 0.5 * smooth(0.95, 1, v) + 0.3 * back)[:, None].clip(0, 1))
    return f if PLAIN else cloth(*sheet(f, 60, 220, 0.006), colour, 0.55)


def straps():
    """On the shoulders, with a button."""
    out = []
    for s in (1, -1):
        def f(u, v, s=s):
            y = 0.085 + 0.140 * v
            drop = np.interp(v, [0, 0.5, 1], [1.586, 1.568, 1.530])
            x = -0.004 + (u - 0.5) * (0.060 + 0.018 * v) 
            return np.stack([x, y * s, drop - 1.9 * (u - 0.5) ** 2 * 0.06 - 0.010 * smooth(0.8, 1, v)], 1)
        out.append(f if PLAIN else cloth(*(sheet if s < 0 else turned_sheet)(f, 40, 70, 0.011), rim_colour(0.07, 0.14), 0.45))
    return out


def flipped(made):
    """The other side of the cloth is the outer one."""
    p, q, uv, back = made
    return p, q, uv, 1 - back


def turned_sheet(*args):
    return flipped(sheet(*args))


def cloth_shape(name, *made, light=0.1):
    s = Shape(name, light=light)
    s.extra = list(made)
    return s


def all_parts():
    arms, coat = arms_shape(), coat_shape()
    made = [cloth(*sheet(collar(), 200, 60, 0.010), rim_colour(0.5, 0.12), 0.45)]
    for s in (1, -1):
        made.append(cloth(*(sheet if s < 0 else turned_sheet)(lapel(coat, s), 60, 120, 0.009), rim_colour(0.09, 0.28), 0.45))
    return head_parts() + [arms, claws_shape(arms.tips), coat, sash_shape(), belts_shape(), metal_shape(coat), legs_shape(), boots_shape(),
        cloth_shape("tails", tails()), cloth_shape("collar", *made, *straps()), cloth_shape("sash_tail", sash_tail())]


def prism(root, way, tall, fat, look, seed, foot=0.62):
    """A cut crystal: six bevelled sides, a slanted point. Gives points, faces and colours; the game adds the shine."""
    rng = np.random.default_rng(seed)
    d = unit(way)
    a = unit(np.cross(d, vec(0.31, 0.52, 0.79)))
    b = np.cross(d, a)
    n = 6
    turn = rng.uniform(0, 1)
    wide = [fat * rng.uniform(0.82, 1.12) for _ in range(n)]
    tip = a * fat * rng.uniform(-0.3, 0.3) + b * fat * rng.uniform(-0.3, 0.3)
    points, colours = [], []
    for t, k, c in ((0.0, foot, 0), (0.10, max(foot, 0.95), 0), (0.70, 1.0, 1), (0.74, 0.93, 1)):
        for i in range(n):
            for e in (-0.11, 0.11):  # two points at each edge: a narrow bevel that catches light
                q = (i + 0.5 + e + turn) / n * math.tau
                h_ = t + (0.05 * math.sin(i * 2.1 + seed) if t > 0.5 else 0)
                points.append(root + d * tall * h_ + (a * math.cos(q) + b * math.sin(q)) * wide[i] * k)
                colours.append(look[c])
    m = 2 * n
    for i in range(n):
        for e in (-0.11, 0.11):
            q = (i + 0.5 + e + turn) / n * math.tau
            points.append(root + d * tall * 0.985 + tip + (a * math.cos(q) + b * math.sin(q)) * fat * 0.07)
            colours.append(look[2])
    points.append(root + d * tall + tip)
    colours.append(look[2])
    faces = []
    if foot == 1.0:
        m = 2 * n
        points.append(root - d * tall * 0.24 - tip)
        colours.append(look[2])
        for i in range(m):
            faces.append((i, 5 * m + 1, (i + 1) % m))
    for r_ in range(4):
        for i in range(m):
            faces.append((r_ * m + i, r_ * m + (i + 1) % m, (r_ + 1) * m + (i + 1) % m, (r_ + 1) * m + i))
    for i in range(m):
        faces.append((4 * m + i, 4 * m + (i + 1) % m, 5 * m))
    return np.array(points, F), faces, np.array(colours, F)


GREEN = [rgb("#0a5a3c"), rgb("#1fb673"), rgb("#9dffd2")]
HONEY = [rgb("#8a4c08"), rgb("#f09c1c"), rgb("#ffe79a")]
AQUA = [rgb("#1b6f74"), rgb("#5fd0c8"), rgb("#dcfff6")]
CLEAR = [rgb("#a8c8e8"), rgb("#e6f0ff"), rgb("#ffffff")]


def crystals(arms, hair):
    """All crystals with the bone that carries them: [(bone, points, faces, colours)]."""
    out = []
    rng = np.random.default_rng(11)
    back = vec(-0.135, 0, 1.33)
    k = 0
    for ring_, count, r0, tall, fat, lean in ((0, 15, 0.10, 0.60, 0.056, -0.34), (1, 14, 0.08, 0.47, 0.046, -0.62), (2, 10, 0.05, 0.31, 0.036, -1.15), (3, 11, 0.10, 0.26, 0.028, -0.15), (4, 6, 0.02, 0.17, 0.030, -2.4)):
        for i in range(count):
            a = math.radians(-128 + 256 * (i + 0.3 * (ring_ % 2)) / (count - 1)) + rng.uniform(-0.07, 0.07)
            size = (1.0 + 0.24 * math.sin(i * 2.6 + ring_ * 1.3)) * (1.18 if 0.1 < a < 1.7 and ring_ == 0 else 1.0)
            look = (GREEN, HONEY, GREEN, AQUA, GREEN, HONEY)[(i * 2 + ring_ + (i % 3)) % 6]
            y, z = math.sin(a), math.cos(a)
            k += 1
            out.append(("fan", *prism(back + vec(-0.01 * ring_, y * r0, z * r0), (lean * 0.6 + rng.uniform(-0.08, 0.08), y, z), tall * size, fat * rng.uniform(0.8, 1.15), look, k)))
    for bone, at, way, tall, fat, look in (("fore_r", arms.right + arms.palm * 0.068 + vec(0, 0, -0.045), (0.10, -0.06, 1.0), 0.270, 0.054, CLEAR),):
        out.append((bone, *prism(at, way, tall, fat, look, 77, 1.0)))
    for i, (x, y, z, look) in enumerate(((0.30, 0.60, 1.66, HONEY), (-0.12, -0.74, 1.02, GREEN), (0.40, -0.52, 0.84, AQUA), (0.12, 0.70, 0.70, GREEN))):
        out.append((f"float_{i}", *prism(vec(x, y, z - 0.05), (0.25, 0.12, 1), 0.150, 0.031, look, 90 + i, 1.0)))
    for i, (line, way) in enumerate(hair.locks):  # emeralds that grow out of her hair
        if i % 3 == 1 and 6 < i < 46:
            at = (np.array(line[-2][:3]) * 0.85 + np.array(line[-1][:3]) * 0.15) * S + AT
            out.append(("head", *prism(at.astype(F), unit(way) + vec(0, 0, 0.25), 0.075 + 0.012 * (i % 4), 0.0155, GREEN, 120 + i)))
    return out


# --- what the game needs: joints, who follows which bone, and how many triangles stay
def skeleton():
    joints, parents = {"body": (0, 0, 1.00), "head": (-0.01, 0, 1.60), "fan": (-0.12, 0, 1.33)}, {"head": "body", "fan": "body"}
    for name in ("l", "r"):
        y = side_of(name)
        a, e, w = ARMS[name]
        joints["arm_" + name], joints["fore_" + name] = tuple(map(float, a)), tuple(map(float, e))
        joints["leg_" + name], joints["shin_" + name] = (0.0, y * 0.088, 0.95), (0.012, y * 0.110, 0.525)
        parents["arm_" + name], parents["fore_" + name] = "body", "arm_" + name
        parents["leg_" + name], parents["shin_" + name] = "body", "leg_" + name
    for name, a in (("fl", 68), ("bl", 132), ("br", 228), ("fr", 292)):
        joints["cloth_" + name] = (math.cos(math.radians(a)) * 0.14, math.sin(math.radians(a)) * 0.18, 1.02)
        parents["cloth_" + name] = "body"
    joints["cloth_fs"], parents["cloth_fs"] = (0.155, 0.05, 1.03), "body"
    for i, at in enumerate(((0.30, 0.60, 1.66), (-0.12, -0.74, 1.02), (0.40, -0.52, 0.84), (0.12, 0.70, 0.70))):
        joints[f"float_{i}"], parents[f"float_{i}"] = at, "body"
    return joints, parents


def weights(part, p):
    """{bone: how much} for every point of a part."""
    x, y, z = p.T
    one, left = np.ones(len(p), F), y > 0
    out = {}
    if part in ("hair", "eyes", "teeth", "feelers"):
        return {"head": one}
    if part == "skin":
        h_ = smooth(1.57, 1.70, z)
        return {"head": h_, "body": 1 - h_}
    if part in ("arms", "claws"):
        return {"fore_l": one * left, "fore_r": one * ~left}
    if part == "coat":
        body = loft(TORSO, 0.016)[0](p)
        rest = one.copy()
        for name in ("l", "r"):
            a, e, w = ARMS[name]
            limb = tube([(*(a + unit(e - a) * 0.03), 0.060), (*e, 0.055), (*w, 0.050)], 1)[0](p)
            m = smooth(-0.030, 0.030, np.maximum(body, -0.05) - limb) * (left if name == "l" else ~left) * smooth(0.10, 0.17, np.abs(y))
            fore = smooth(-0.045, 0.045, (p - e) @ unit(unit(e - a) + unit(w - e))) * m
            out["arm_" + name], out["fore_" + name] = m - fore, fore
            rest = rest - m
        out["body"] = rest
        return out
    if part in ("trousers", "boots", "belts", "metal"):
        hip = smooth(1.00, 0.86, z) if part == "trousers" else 1.0 * (z < 0.86)
        knee = smooth(0.565, 0.485, z) if part == "trousers" else 1.0 * (z < 0.62)
        l = smooth(-0.025, 0.025, y)
        for name, m in (("l", l), ("r", 1 - l)):
            out["leg_" + name], out["shin_" + name] = hip * (1 - knee) * m, hip * knee * m
        out["body"] = one * (1 - hip)
        return out
    if part == "tails":
        top = smooth(0.0, 0.16, 1.035 - z)
        a = np.degrees(np.arctan2(y, x)) % 360
        k = np.stack([1 - smooth(85, 115, a), smooth(85, 115, a) * (1 - smooth(160, 200, a)), smooth(160, 200, a) * (1 - smooth(245, 275, a)), smooth(245, 275, a)])
        for i, name in enumerate(("fl", "bl", "br", "fr")):
            out["cloth_" + name] = k[i] * top
        out["body"] = 1 - top
        return out
    if part == "sash_tail":
        top = smooth(0.0, 0.08, 1.03 - z)
        return {"cloth_fs": top, "body": 1 - top}
    return {"body": one}


TRIANGLES = {"skin": 5600, "eyes": 700, "teeth": 400, "feelers": 700, "hair": 6400, "arms": 3600, "claws": 600, "coat": 3600, "sash": 1000, "belts": 1800, "metal": 1500,
    "trousers": 1500, "boots": 2600, "tails": 1900, "collar": 1500, "sash_tail": 500}
# more room in the texture for what people look at
ROOM = {"skin": 1.9, "eyes": 2.4, "teeth": 1.3, "hair": 1.0, "arms": 1.15, "metal": 1.1, "tails": 0.75, "trousers": 0.7}


def unseen(part, p):
    """Faces that nobody can see: the skin under the coat, the scalp under the hair."""
    x, y, z = p.T
    if part == "skin":
        q = ((p - AT) / S).T
        scalp = (q[0] < -0.16) & (q[2] > 0.17) | (q[2] > 0.42)
        return scalp | (z < 1.50) & ((np.abs(y) > 0.085) | (x < 0.02)) | (z < 1.24)
    if part == "trousers":
        return (z < 0.455) | (z > 1.06)
    if part == "coat":
        return z < 1.02
    return np.zeros(len(p), bool)


THIN = ("tails", "collar", "sash_tail")  # cloth: the other side is close


def tail_sides(p, normal):
    """Four panels of the coat, the leather and the lining of each apart."""
    a = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360
    outside = normal[:, 0] * p[:, 0] + normal[:, 1] * p[:, 1] > 0
    return np.digitize(a, (115, 180, 245)) * 2 + outside


SIDES = {"tails": tail_sides}
CAGE = {"hair": 0.013}  # how far the light mesh may lie from the sculpture
