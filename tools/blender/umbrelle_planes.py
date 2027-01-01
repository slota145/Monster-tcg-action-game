"""Umbrelle in clean planes: half dusk, half dawn, with a sunset under her umbrella. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, around, band, bones, boot, button, cloth, crack, ear, free, grip, hand, hoop, leg_weights, light, limb_weights, lock, rope, sector_weights, shade, wrap
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, tube, unit, vec

HELD = {"shaft": ("arms",)}
H = Head(0.335, (0.028, 0, 1.795))
H.set_eyes((0.214, 0.126, 0.000), 0.096, 0.050, 0.038, 0.016)
SKIN, PALE = rgb("#7468a8"), rgb("#c4b6ec")
COAT, LIT, CREAM = rgb("#7c2c50"), rgb("#d87096"), rgb("#f6e8c6")
BROWN, TAN = rgb("#3a281f"), rgb("#7a5a44")
GOLD, PEARL = rgb("#ffd25a"), rgb("#f4ead4")
DARK = (rgb("#0d0c14"), rgb("#26232f"), rgb("#565068"))
FAIR = (rgb("#b09a6a"), rgb("#f0e2b8"), rgb("#fffaea"))
SUN = [rgb("#ffe08a"), rgb("#ffbe5e"), rgb("#f79a62"), rgb("#d97a86"), rgb("#9a66a4")]
TORSO = [(0.94, 0.122, 0.170, -0.008), (1.04, 0.108, 0.148, -0.002), (1.15, 0.084, 0.112, 0.004), (1.27, 0.096, 0.132, 0.010), (1.39, 0.100, 0.150, 0.006), (1.48, 0.084, 0.158, -0.004), (1.545, 0.058, 0.105, -0.010), (1.59, 0.046, 0.060, -0.012)]
TOP, HOLD = vec(-0.790, -0.235, 2.270), vec(0.270, -0.262, 1.350)
AXIS, FAT = unit(TOP - HOLD), 0.0155
ARMS = {"l": (vec(-0.004, 0.172, 1.472), vec(-0.010, 0.262, 1.225), vec(0.075, 0.300, 1.005)),
        "r": (vec(-0.004, -0.172, 1.472), vec(0.045, -0.312, 1.240), None)}
ARMS["r"] = (*ARMS["r"][:2], grip(Shape(""), HOLD, AXIS, FAT, (0.25, -1, -0.15), 1.05, -1))


def head():
    s = Shape("skin", step=0.0023)
    s.add(H.ball((-0.075, 0, 0.150), (0.385, 0.305, 0.340)))
    s.add(H.ball((0.085, 0, -0.085), (0.258, 0.208, 0.308)), 0.10)
    for y in (1, -1):
        s.add(H.tube([(-0.05, y * 0.212, -0.12, 0.048), (0.02, y * 0.168, -0.280, 0.044), (0.17, y * 0.062, -0.395, 0.040), (0.25, 0, -0.418, 0.040)]), 0.06)
        s.add(H.ball((0.198, y * 0.172, -0.085), (0.078, 0.078, 0.055)), 0.030)
    s.add(H.ball((0.272, 0, -0.408), (0.048, 0.050, 0.042)), 0.022)
    s.add(H.ball((0.222, 0, -0.262), (0.108, 0.132, 0.112)), 0.032)
    for y in (1, -1):
        s.add(H.tube([(0.312, y * 0.03, 0.090, 0.026), (0.294, y * 0.13, 0.118, 0.028), (0.212, y * 0.220, 0.092, 0.026)]), 0.025)
        s.cut(H.ball((0.345, y * 0.130, 0.000), (0.085, 0.100, 0.066)), 0.016)
    s.add(H.tube([(0.300, 0, 0.070, 0.024), (0.336, 0, -0.020, 0.017), (0.384, 0, -0.108, 0.021)]), 0.014)
    for y in (1, -1):
        s.add(H.ball((0.346, y * 0.028, -0.126), (0.030, 0.019, 0.018)), 0.008)
    # a calm smile, a little raised on the bright side
    s.cut(H.tube([(0.282, 0.096, -0.216, 0.004), (0.322, 0.035, -0.252, 0.008), (0.330, 0, -0.250, 0.008), (0.322, -0.035, -0.250, 0.008), (0.278, -0.104, -0.208, 0.004)]), 0.004)
    H.add_lids(s, 0.007, 0.011)
    s.add(tube([(-0.014, 0, 1.52, 0.060), (-0.012, 0, 1.62, 0.046), (0.0, 0, 1.703, 0.047)], 4), 0.014)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.095, 0, 0.175), (0.398, 0.338, 0.345)))
    def face(p):
        x, y, z = H.back(p)
        return np.minimum(np.maximum(z - 0.330 + 0.8 * np.maximum(0, np.abs(y) - 0.10), 0.02 - x), np.maximum(z - 0.08, -0.08 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def hair():
    """A straight bob to the chin, black on one side and fair on the other."""
    out = []
    c, big = vec(-0.095, 0, 0.175), vec(0.400, 0.338, 0.368)
    on = lambda x, y, z, k=1.0: c + unit((x, y, z)) * big * k
    rng = np.random.default_rng(5)
    for s in (1, -1):
        looks = DARK if s > 0 else FAIR
        count = 14
        for i in range(count):
            a = math.radians(50 + 128 * i / (count - 1))
            x, y = math.cos(a), math.sin(a) * s
            j = rng.uniform(-1, 1, 3)
            low = -0.47 + 0.15 * smooth(0.3, -1, x) + 0.055 * j[0]
            w = 0.070 + 0.012 * j[2]
            side = on(x, y, 0.0, 0.97)
            lift = 1.0 + 0.075 * (i % 2) + 0.02 * j[1]
            points = [(0.02 + 0.10 * x - 0.06, s * 0.012, 0.548, 0.046), (*on(x * 0.72, y * 0.72 + s * 0.02, 0.80, 1.03 + 0.05 * (i % 2)), w * 1.05), (*on(x, y, 0.16, lift), w * 1.10), (side[0] * lift + 0.01, side[1] * lift * 1.01, -0.14, w * 1.05), (side[0] * 0.98 * lift + 0.02, side[1] * 0.93 * lift, low + 0.12, w * 0.80), (side[0] * 0.80 + 0.07, side[1] * 0.72, low, 0.006)]
            out.append(lock(H, c, points, looks, k=0.88 + 0.22 * ((i * 4) % 7) / 6, flat=0.42, up=(x, y, 0.12)))
        for y0, y1, z1, x1, w in ((0.035, 0.105, 0.175, 0.318, 0.070), (0.065, 0.200, 0.090, 0.262, 0.066), (0.10, 0.255, -0.03, 0.205, 0.060)):  # parted over the brow
            points = [(0.06, s * 0.015, 0.530, 0.045), (0.245, s * y0, 0.435, w), (x1 + 0.025, s * (y0 * 0.4 + y1 * 0.6), 0.300, w * 0.85), (x1, s * y1, z1, 0.006)]
            out.append(lock(H, c, points, looks, k=1.02 + y0, flat=0.40))
    return out


def feelers():
    out = []
    for s in (1, -1):
        line = [(*H.h(0.170, s * 0.085, 0.450), 0.0115), (*H.h(0.220, s * 0.120, 0.640), 0.0100), (*H.h(0.215, s * 0.180, 0.860), 0.0085), (*H.h(0.300, s * 0.285, 1.030), 0.0075), (*H.h(0.460, s * 0.370, 1.060), 0.0070), (*H.h(0.560, s * 0.410, 0.990), 0.0065)]
        v, f, t = rope(line, 5, 2)
        out.append(Piece("hair", v, f, mix(SKIN, PALE, (0.3 + 0.7 * t)[:, None])))
        at = vec(*H.h(0.585, s * 0.420, 0.955))
        v, f, t = rope([(*(at + vec(-0.012, -s * 0.004, 0.020)), 0.010), (*(at + vec(-0.004, 0, 0.010)), 0.024), (*(at + vec(0.004, 0, -0.008)), 0.026), (*(at + vec(0.010, s * 0.003, -0.030)), 0.008)], 6)
        out.append(Piece("hair", v, f, mix(rgb("#ffb83a"), rgb("#fff0b4"), t[:, None]), True))
    return out


def coat():
    """Fitted, closed to the chin."""
    s = Shape("coat", step=0.0038)
    s.add(loft(TORSO, 0.016))
    for y in (1, -1):
        s.add(ball((0.066, y * 0.060, 1.345), (0.058, 0.064, 0.066)), 0.035)
        a, e, w = ARMS["l" if y > 0 else "r"]
        d2 = unit(w - e)
        far = float(np.linalg.norm(w - e)) - 0.015
        s.add(tube([(-0.010, y * 0.06, 1.545, 0.034), (-0.006, y * 0.120, 1.515, 0.045), (*a, 0.055)], 4), 0.025)
        s.add(tube([(*a, 0.060), (*(a + (e - a) * 0.45), 0.054), (*e, 0.047), (*(e + d2 * far * 0.5), 0.046), (*(e + d2 * far), 0.046)], 5), 0.024)
        s.cut(tube([(*(e + d2 * (far - 0.03)), 0.034), (*(w + d2 * 0.06), 0.040)], 1), 0.0)
    s.add(tube([(-0.012, 0, 1.55, 0.070), (-0.010, 0, 1.60, 0.059)], 1), 0.014)
    return s


def collar():
    def f(u, v):
        a = np.radians(6 + 350 * u)
        r_ = 0.060 + 0.008 * v ** 2
        return np.stack([-0.010 + 0.006 * v + np.cos(a) * r_, np.sin(a) * r_, 1.585 + 0.088 * v - 0.010 * np.cos(a) * v - 0.012 * np.exp(-(np.minimum(u, 1 - u) / 0.05) ** 2) * v], 1)
    return f


def trousers():
    s = Shape("trousers", step=0.0042)
    s.add(loft([(0.90, 0.090, 0.140, -0.006), (0.99, 0.100, 0.142, -0.006), (1.07, 0.090, 0.124, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.006, y * 0.076, 0.94, 0.084), (0.008, y * 0.092, 0.76, 0.080), (0.018, y * 0.100, 0.54, 0.064), (-0.002, y * 0.102, 0.38, 0.062), (-0.008, y * 0.102, 0.22, 0.050)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.0036)
    for y in (1, -1):
        boot(s, y * 0.102, 0.86, 0.265, 0.064)
    return s


def hands():
    s = Shape("arms", step=0.0023)
    a, e, w = ARMS["r"]
    at = grip(s, HOLD, AXIS, FAT, (0.25, -1, -0.15), 1.05, -1)
    s.add(tube([(*(e + (at - e) * 0.55), 0.033), (*at, 0.027)], 1), 0.02)
    free(s, HOLD, AXIS, FAT + 0.003)
    a, e, w = ARMS["l"]
    s.add(tube([(*(e + (w - e) * 0.84), 0.028), (*w, 0.025)], 1), 0.02)
    hand(s, w, unit((0.22, 0.10, -1)), (-0.10, -1, 0.0), ((0.16, 0.22, 0.2), (0.22, 0.28, 0.2), (0.28, 0.34, 0.25), (0.34, 0.40, 0.3)), (0.20, 0.06, 0.08, 0.26), 1, 1.02)
    return s


def skirt(more=0.0, long=0.0):
    """Two long tails, open in front."""
    def f(u, v):
        half = 170 - 30 * v ** 1.2
        a = np.radians(180 + (u * 2 - 1) * half)
        k = 0.95 * v + 0.05 * v * v
        wave = np.sin(a * 7 + 0.6) * smooth(0.25, 1, v)
        x = -0.004 - 0.030 * k + np.cos(a) * (0.101 - more * 0.4 + 0.185 * k + 0.014 * wave)
        y = np.sin(a) * (0.131 - more * 0.4 + 0.170 * k + 0.014 * wave)
        return np.stack([x - more * np.cos(a) * 0.6 * v, y - more * np.sin(a) * 0.6 * v, 1.160 - (0.715 + long) * v + 0.045 * np.cos(a) * v * v], 1)
    return f


def umbrella():
    """Night outside, a sunset inside."""
    out = []
    low = HOLD - AXIS * 0.235
    v, f, t = rope([(*low, FAT), (*(HOLD + AXIS * 0.3), FAT), (*(TOP + AXIS * 0.05), FAT * 0.9)], 7)
    out.append(Piece("shaft", v, f, mix(rgb("#4c3222"), rgb("#8a6444"), ((np.arange(len(f)) * 3 % 7) / 6)[:, None])))
    d = vec(0.65, 0, 0.76)  # the crook turns up in front of her
    o = low - AXIS * 0.01 + d * 0.052
    hook = [(*(low + AXIS * 0.02), FAT * 1.25)] + [(*(o - d * 0.052 * math.cos(q) - AXIS * 0.060 * math.sin(q)), FAT * k) for q, k in ((0.0, 1.35), (0.6, 1.4), (1.2, 1.4), (1.8, 1.4), (2.4, 1.35), (3.1, 1.25))] + [(*(o + d * 0.056 + AXIS * 0.030), FAT * 0.9)]
    v, f, t = rope(hook, 6)
    out.append(Piece("shaft", v, f, mix(rgb("#2e1f18"), rgb("#6a4a36"), ((np.arange(len(f)) * 2 % 6) / 5)[:, None])))
    out.append(hoop("umbrella", low + AXIS * 0.035, AXIS, FAT + 0.004, 0.006, 8, 4, GOLD * 0.9))
    v, f, t = rope([(*(TOP + AXIS * 0.01), 0.030), (*(TOP + AXIS * 0.05), 0.020), (*(TOP + AXIS * 0.16), 0.004)], 6)
    out.append(Piece("umbrella", v, f, rgb("#5a4030")))
    a = unit(np.cross(AXIS, vec(0, 1, 0)))
    b = np.cross(AXIS, a)
    ribs, n = 8, 32
    steps = [(r * 0.8, drop * 0.8) for r, drop in ((0.0, 0.0), (0.16, 0.010), (0.34, 0.050), (0.52, 0.120), (0.68, 0.212), (0.84, 0.350))]
    def at(j, i, more=0.0):
        r, drop = steps[j]
        m = i % 4
        q = i * math.tau / n
        sag = (1, 0.945, 0.925, 0.945)[m]  # cloth hangs in between the ribs
        return TOP + (a * math.cos(q) + b * math.sin(q)) * r * sag - AXIS * (drop + more - (0.0, 0.05, 0.07, 0.05)[m] * r)
    for inside in (False, True):
        v, f, c = [], [], []
        for j in range(len(steps)):
            v += [at(j, i, 0.012 if inside else 0.0) for i in range(n)]
        for j in range(len(steps) - 1):
            for i in range(n):
                k = (i + 1) % n
                f.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i) if j else (i, n + k, n + i))
                up = 0.5 + 0.5 * math.cos((i + 0.5) * math.tau / n - 2.6)  # the sun stands low
                if inside:
                    tone = np.clip(j * 0.80 + up * 1.1 - 0.25 + 0.16 * ((i * 5 + j * 3) % 4) / 3, 0, 3.999)
                    c.append(mix(SUN[int(tone)], SUN[int(tone) + 1], tone % 1))
                else:
                    c.append(mix(rgb("#191923"), rgb("#4a485e"), 0.12 * j + 0.22 * ((i // 2) % 2) + 0.05 * (i % 2)))
        out.append(Piece("canopy", v, f, np.array(c), inside))
    last = len(steps) - 1
    for i in range(n):
        v, f, t = rope([(*at(last, i, 0.006), 0.0095), (*at(last, (i + 1) % n, 0.006), 0.0095)], 4)
        out.append(Piece("umbrella", v, f, rgb("#14141c")))
    for i in range(0, n, 4):
        v, f, t = rope([(*at(j, i, -0.004), 0.0085 - 0.0006 * j) for j in range(last + 1)], 4, 1, 1, tuple(AXIS))
        out.append(Piece("umbrella", v, f, rgb("#121219")))
        v, f, t = rope([(*at(j, i, 0.018), 0.0060) for j in range(1, last + 1)], 4, 1, 1, tuple(AXIS))
        out.append(Piece("umbrella", v, f, rgb("#5a3a30")))
        v, f, t = rope([(*(TOP - AXIS * 0.36), 0.0055), (*at(3, i, 0.020), 0.0050)], 4)
        out.append(Piece("umbrella", v, f, rgb("#5a3a30")))
        tip = at(last, i, 0.006)
        way = unit(tip - TOP + AXIS * 0.1)
        v, f, t = rope([(*(tip - way * 0.01), 0.011), (*(tip + way * 0.018), 0.014), (*(tip + way * 0.036), 0.004)], 5)
        out.append(Piece("umbrella", v, f, GOLD, True))
    out.append(hoop("umbrella", TOP - AXIS * 0.36, AXIS, 0.020, 0.010, 8, 4, rgb("#6a4a36"), squash=1.6))
    rng = np.random.default_rng(12)
    for i in range(13):  # first stars
        q, r = i * 2.4 + 0.3, 0.16 + 0.44 * ((i * 5) % 13) / 12
        drop = float(np.interp(r, [k[0] for k in steps], [k[1] for k in steps]))
        p = TOP + (a * math.cos(q) + b * math.sin(q)) * r * 0.93 - AXIS * (drop + 0.030)
        size = rng.uniform(0.020, 0.044)
        v = [p + (a * math.cos(k * math.pi / 4) + b * math.sin(k * math.pi / 4)) * size * (1 if k % 2 == 0 else 0.22) for k in range(8)] + [p - AXIS * 0.005, p + AXIS * 0.002]
        out.append(Piece("umbrella", v, [(k, (k + 1) % 8, 8) for k in range(8)] + [((k + 1) % 8, k, 9) for k in range(8)], rgb("#fff8dc"), True))
    return out


def parts():
    skin, body, arms = head(), coat(), hands()
    front = H.front(skin)
    shapes = [(skin, 1700, True), (scalp(), 240, True), (body, 1500, False), (trousers(), 440, True), (boots(), 700, True), (arms, 1500, False)]
    made = []
    for s, iris in ((1, ("#7a2cf0", "#cf98ff")), (-1, ("#f09a14", "#ffe27a"))):  # one eye of each parent
        eyes = H.eyes([(85, 30, "#f4eefc", False), (30, 25, "#1c1030", False), (25, 11, iris[0], True), (11, 9, iris[1], True), (9, 0, "#140c20", True)])
        made += [p for p in eyes if p.v[:, 1].mean() * s > 0]
    made += H.lashes(front, "#150e1c", 1.0, 0.030)
    for s, c in ((1, "#1c1824"), (-1, "#cdb684")):
        made += [p for p in H.line(front, [(0.040, 0.098, 0.011), (0.085, 0.132, 0.017), (0.145, 0.158, 0.016), (0.205, 0.158, 0.011), (0.255, 0.126, 0.003)], c, 0.6, 4, 0.004) if p.v[:, 1].mean() * s > 0]
    made += H.line(front, [(0.0, -0.236, 0.011), (0.022, -0.231, 0.011), (0.062, -0.233, 0.007), (0.104, -0.208, 0.002)], "#8a4a84", 0.6, 4, 0.0)
    made += H.line(front, [(0.0, -0.268, 0.015), (0.035, -0.264, 0.013), (0.080, -0.236, 0.004)], "#a05c96", 0.7, 4, 0.0)
    made += H.line(front, [(0.0, -0.250, 0.005), (0.050, -0.244, 0.006), (0.108, -0.206, 0.002)], "#2c1838", 0.6, 4, 0.001)
    for s in (1, -1):
        made.append(ear("eyes", H.h(-0.060, s * 0.300, 0.020), H.h(-0.220, s * 1.120, -0.170), (1, s * 0.15, 0.25), 0.118 * H.S, mix(SKIN, PALE, 0.60), rgb("#d489a8"), 0.016))
    made += hair() + feelers() + umbrella()
    cloth_ = COAT * 1.30
    made.append(cloth("skirt", skirt(), 26, (0, 0.10, 0.30, 0.55, 0.80, 0.965, 1), 0.012, cloth_, CREAM * 0.80, CREAM, True, 0.014))
    made.append(cloth("skirt", skirt(0.022, 0.050), 22, (0.62, 0.80, 0.97, 1), 0.006, CREAM * 0.92, CREAM * 0.72, CREAM * 1.05, True))
    made.append(cloth("coat_trim", collar(), 15, (0, 0.5, 0.88, 1), 0.010, cloth_, CREAM * 0.7, CREAM, False, 0.02))
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        d = unit(w - e)
        end = e + d * (float(np.linalg.norm(w - e)) - 0.015)
        v, f, t = rope([(*(end - d * 0.070), 0.049), (*(end - d * 0.062), 0.054), (*(end + d * 0.002), 0.059), (*(end + d * 0.004), 0.050), (*(end - d * 0.02), 0.038)], 8)
        made.append(Piece("cuff_" + name, v, f, np.where((t > 0.6)[:, None], CREAM * 0.7, cloth_ * 1.15) * np.ones((len(f), 1))))
        made.append(hoop("cuff_" + name, end, d, 0.0565, 0.0060, 8, 4, CREAM))
        made.append(hoop("cuff_" + name, end - d * 0.064, d, 0.0525, 0.0045, 8, 4, CREAM * 0.9))
        out_ = unit(vec(0.35, 1 if name == "l" else -1, 0.2) - d * float(vec(0.35, 1 if name == "l" else -1, 0.2) @ d))
        made.append(button("cuff_" + name, end - d * 0.030 + out_ * 0.055, out_, 0.008, PEARL))
    for i in range(7):  # pearl buttons, a little to her left
        z = 1.560 - 0.067 * i
        y = 0.030 + 0.014 * smooth(1.55, 1.40, z) - 0.008 * smooth(1.35, 1.2, z)
        x = float(body.front(y, z, start=0.3)[0])
        made.append(button("coat_trim", (x, y, z), (1, 0.25, 0.05), 0.0115, PEARL, 0.011))
    line = [(float(body.front(y, z, start=0.3)[0]) + 0.001, y, z, 0.0042) for z, y in ((1.575, 0.010), (1.49, 0.018), (1.38, 0.022), (1.26, 0.016), (1.16, 0.010))]
    v, f, t = rope(line, 4, 2, 0.6, (1, 0, 0))
    made.append(Piece("coat_trim", v, f, COAT * 0.55))
    def waist(u, v):
        a = np.radians(8 + 344 * u)
        return np.stack([0.003 + np.cos(a) * (0.106 + 0.006 * v), np.sin(a) * (0.136 + 0.007 * v), 1.172 - 0.040 * v], 1)
    made.append(cloth("coat_trim", waist, 18, (0, 1), 0.010, COAT * 1.05, COAT, COAT * 0.95, True))
    for s in (1, -1):  # seams of the pockets
        p, q = skirt()(np.array([0.5 + s * 0.30, 0.5 + s * 0.40], F), np.array([0.13, 0.20], F))
        off = vec(0.5, s, 0) * 0.008
        v, f, t = rope([(*(p + off), 0.006), (*(q + off), 0.006)], 4)
        made.append(Piece("skirt", v, f, CREAM * 0.85))
        made.append(hoop("boot_trim", (-0.006, s * 0.102, 0.262), (0.06, 0, 1), 0.062, 0.010, 9, 4, BROWN * 1.9))
    marks = crack(skin, 0.4, [H.h(0, *q)[1:] for q in ((0.160, -0.060), (0.150, -0.130), (0.165, -0.200), (0.130, -0.290))], 3, 0.002, 0.008) + crack(skin, 0.4, [H.h(0, *q)[1:] for q in ((-0.160, -0.060), (-0.150, -0.130), (-0.165, -0.200), (-0.130, -0.290))], 4, 0.002, 0.008)
    marks += crack(skin, 0.4, [H.h(0, *q)[1:] for q in ((0.0, 0.300), (0.008, 0.225), (-0.004, 0.160))], 5, 0.001, 0.010)
    a, e, w = ARMS["l"]
    veins = wrap(arms, w - vec(0, 0, -0.005), w + vec(0.020, 0.008, -0.085), 0.045, (0.6, 2.2, 4.2), 8, 2)
    def last(near):
        return light("skin", marks, near, 0.0027, GOLD) + light("arms", veins, near, 0.0028, GOLD)
    return shapes, made, last, []


def colour(part, p, n):
    x, y, z = p.T
    if part in ("skin", "arms"):
        c = shade(SKIN, PALE, n, 0.45, 0.55, -0.5, 0.8)
        if part == "skin":
            q = H.back(p)
            a = np.abs(q[1])
            lid = (q[0] > 0.1) & (a > 0.045) & (a < 0.225) & (q[2] > 0.014) & (q[2] < 0.085)
            c[lid] = mix(c[lid], rgb("#4a2c6a"), 0.5)
            c = mix(c, rgb("#c07aa8"), (0.28 * np.exp(-(((a - 0.17) / 0.06) ** 2 + ((q[2] + 0.12) / 0.05) ** 2)) * (q[0] > 0.1))[:, None])
        return c
    if part == "hair":
        return np.where((y > 0)[:, None], DARK[1], FAIR[1] * 0.9)
    if part == "trousers":
        return shade(rgb("#1e1a26"), rgb("#48405a"), n)
    if part == "coat":
        return shade(COAT * 0.95, LIT, n, 0.6, 0.35, -0.35, 1.1)
    c = shade(BROWN, TAN, n)
    c[z < 0.022] = rgb("#15100f")
    return c


def skeleton():
    hang = {"cloth_fl": around(50, 0.10, 0.13, 1.13), "cloth_bl": around(130, 0.10, 0.13, 1.13), "cloth_br": around(230, 0.10, 0.13, 1.13), "cloth_fr": around(310, 0.10, 0.13, 1.13), "umbrella": ARMS["r"][0]}
    return bones({"l": ARMS["l"]}, 1.02, (-0.004, 0, 1.62), (0, 0.084, 0.96), (0.016, 0.100, 0.525), hang)


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes"):
        return {"head": one}
    if part == "skin":
        w = smooth(1.57, 1.66, z)
        return {"head": w, "body": 1 - w}
    if part in ("umbrella", "canopy", "shaft", "cuff_r"):
        return {"umbrella": one}
    if part == "cuff_l":
        return {"fore_l": one}
    if part == "arms":
        return {"fore_l": 1.0 * (y > 0), "umbrella": 1.0 * (y <= 0)}
    if part == "coat":  # the right arm is one with the umbrella
        out = limb_weights(p, ARMS, TORSO, 0.016, 0.054, 0.026)
        out["umbrella"] = out.pop("arm_r") + out.pop("fore_r")
        return out
    if part in ("trousers", "boots", "boot_trim"):
        return leg_weights(p, 0.92, 0.525, hard=part != "trousers")
    if part == "skirt":
        return sector_weights(p, ("cloth_fl", "cloth_bl", "cloth_br", "cloth_fr"), (90, 180, 270, 360), 1.12, 0.16)
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.14) & (q[2] > -0.05) | (q[2] > 0.42) | (z < 1.60)
    if part == "trousers":
        return (z < 0.25) | (z > 1.05)
    if part == "coat":
        return z < 1.10
    return np.zeros(len(p), bool)
