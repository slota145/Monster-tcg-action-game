"""Rimvald in clean planes: the captain who walked out of the ice, half steel, half winter. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import Head, Piece, band, cloth, crack, flat_sole, free, grip, hand, hoop, leg_weights, kite, light, limb_weights, plate, ring, rope, sector_weights, shade, shard
from sculpt import F, Shape, ball, box, frame, loft, mix, rgb, smooth, tube, unit, vec

HELD = {"shaft": ("arms",)}
ICE = ("ice",)
H = Head(0.365, (0.034, 0, 1.935))
H.set_eyes((0.222, 0.130, 0.0), 0.092, 0.034, 0.026, 0.012)
SKIN, PALE = rgb("#3f5670"), rgb("#9db8cc")
STEEL, SHINE = rgb("#4a5060"), rgb("#c0c8d4")
COAT, WORN, LINING = rgb("#3e3836"), rgb("#8d8078"), rgb("#211f2a")
FROST, BROWN, TAN = rgb("#dcebf4"), rgb("#4a3020"), rgb("#94683e")
BLUE = rgb("#8fe6ff")
DEEP = [rgb("#0f4f96"), rgb("#2b8fd8"), rgb("#a8e6ff")]
SKY = [rgb("#1c6cb4"), rgb("#52b4ec"), rgb("#d4f4ff")]
TORSO = [(0.96, 0.130, 0.182, -0.004), (1.08, 0.122, 0.168, 0.000), (1.20, 0.130, 0.180, 0.006), (1.36, 0.154, 0.222, 0.010), (1.50, 0.148, 0.240, 0.000), (1.60, 0.108, 0.205, -0.012), (1.66, 0.075, 0.125, -0.018)]
AXIS, HOLD, FAT = unit((1, -0.10, -0.36)), vec(0.240, -0.440, 1.060), 0.0245
ARMS = {"l": (vec(0.0, 0.285, 1.555), vec(0.020, 0.430, 1.285), vec(0.125, 0.475, 1.030)),
        "r": (vec(0.0, -0.285, 1.555), vec(0.060, -0.455, 1.310), vec(0.255, -0.490, 1.145))}
ARMS["r"] = (*ARMS["r"][:2], grip(Shape(""), HOLD, AXIS, FAT, (0.12, -1, 0.12), 1.26))
SHARDS = vec(0.0, 0.300, 1.585)


def side_of(name):
    return 1 if name == "l" else -1


def head():
    s = Shape("skin", step=0.0024)
    s.add(H.ball((-0.075, 0, 0.155), (0.390, 0.300, 0.340)))
    s.add(H.ball((0.080, 0, -0.090), (0.265, 0.212, 0.320)), 0.08)
    for y in (1, -1):
        s.add(H.tube([(-0.06, y * 0.232, -0.10, 0.050), (0.01, y * 0.208, -0.290, 0.052), (0.15, y * 0.110, -0.415, 0.050), (0.26, 0, -0.440, 0.050)]), 0.050)  # a square jaw
        s.add(H.ball((0.205, y * 0.182, -0.085), (0.085, 0.072, 0.050)), 0.028)
        s.cut(H.ball((0.235, y * 0.255, -0.235), (0.110, 0.050, 0.095)), 0.040)  # hollow cheeks
        s.add(H.ball((0.288, y * 0.040, -0.415), (0.048, 0.050, 0.050)), 0.020)
    s.add(H.ball((0.225, 0, -0.260), (0.105, 0.130, 0.120)), 0.030)
    for y in (1, -1):
        s.add(H.tube([(0.345, y * 0.025, 0.062, 0.032), (0.326, y * 0.13, 0.082, 0.040), (0.235, y * 0.225, 0.088, 0.032)]), 0.018)
        s.cut(H.ball((0.350, y * 0.132, -0.010), (0.080, 0.090, 0.055)), 0.007)
    s.add(H.tube([(0.318, 0, 0.070, 0.030), (0.374, 0, -0.020, 0.024), (0.416, 0, -0.100, 0.028), (0.412, 0, -0.130, 0.029)]), 0.006)
    for y in (1, -1):
        s.add(H.ball((0.358, y * 0.042, -0.142), (0.042, 0.026, 0.026)), 0.004)
        s.cut(H.tube([(0.365, y * 0.085, -0.150, 0.008), (0.325, y * 0.135, -0.235, 0.010), (0.290, y * 0.150, -0.300, 0.004)]), 0.008)
    s.cut(H.tube([(0.300, 0.115, -0.264, 0.006), (0.345, 0.05, -0.252, 0.011), (0.352, 0, -0.254, 0.011), (0.345, -0.05, -0.252, 0.011), (0.300, -0.115, -0.264, 0.006)]), 0.004)
    s.add(H.tube([(0.305, 0.075, -0.292, 0.012), (0.328, 0, -0.290, 0.022), (0.305, -0.075, -0.292, 0.012)]), 0.005)
    H.add_lids(s)
    for y in (1, -1):  # long ears, swept back
        turn = frame(unit((-0.55, y * 0.30, 0.78)), (-0.25, y, 0))
        s.add(H.ball((-0.070, y * 0.305, 0.020), (0.160, 0.078, 0.030), turn), 0.006)
        s.cut(H.ball((-0.045, y * 0.338, 0.030), (0.115, 0.046, 0.022), turn), 0.003)
        s.add(H.tube([(-0.110, y * 0.330, 0.090, 0.046), (-0.190, y * 0.385, 0.215, 0.028), (-0.265, y * 0.430, 0.320, 0.005)], 3, flat=0.5, side=(-0.25, y, 0)), 0.005)
    s.add(tube([(-0.025, 0, 1.56, 0.085), (-0.018, 0, 1.68, 0.066), (-0.006, 0, 1.80, 0.062)], 4), 0.012)
    return s


def scalp():
    s = Shape("hair", step=0.004)
    s.add(H.ball((-0.110, 0, 0.195), (0.385, 0.322, 0.325)))
    def face(p):
        x, y, z = H.back(p)
        edge = 0.300 + 0.10 * np.abs(y) * (np.abs(y) < 0.14) - 2.3 * np.maximum(0, np.abs(y) - 0.10) ** 1.6
        return np.minimum(np.maximum(z - edge, 0.02 - x), np.maximum(z - 0.10, -0.13 - x)) * H.S
    s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
    return s


def hair():
    """Combed back from the forehead, then taken by a wind that never stops: to his right and behind."""
    out = []
    low, mid, tip = rgb("#8296aa"), rgb("#d3dee8"), rgb("#ffffff")
    c, big = vec(-0.110, 0, 0.195), vec(0.400, 0.335, 0.350)
    def on(x, y, z, k=1.0):
        return c + unit((x, y, z)) * big * k
    def lock(points, n, part="hair", flat=0.50, up=None):
        mid_at = np.array(points[len(points) // 2][:3]) - c
        v, f, t = rope([(*H.h(*p[:3]), p[3] * H.S) for p in points], 5, 1, flat, tuple(unit(mid_at * vec(1, 1.4, 1.2))) if up is None else up, 0.5)
        col = np.where((t < 0.35)[:, None], mix(low, mid, smooth(0.0, 0.35, t)[:, None]), mix(mid, tip, smooth(0.35, 1.0, t)[:, None]))
        out.append(Piece(part, v, f, col * (0.90 + 0.14 * ((n * 7) % 5) / 4)))
    rng = np.random.default_rng(4)
    for row in range(2):  # from the hairline over the top, some above the others
        count = (9, 6)[row]
        for i in range(count):
            t = i / (count - 1) * 2 - 1
            a = t * (1.50, 1.15)[row]
            sy, cx = math.sin(a), math.cos(a)
            j = rng.uniform(-1, 1, 5)
            z, high = 0.30 - 0.36 * abs(t) ** 1.7, 1.06 + 0.10 * row + 0.045 * j[0]
            fat = 1.0 + 0.25 * j[1]
            turn = -0.10 * row
            points = [(*on((1.00 - 0.45 * row) * cx, 0.95 * sy, z - 0.02 + 0.42 * row, 0.93), 0.048), (*on((0.84 - 0.45 * row) * cx, 0.95 * sy + turn * 0.5, z + 0.24 + 0.40 * row, high), 0.088 * fat), (*on(-0.15 + 0.1 * j[2], 0.85 * sy + turn, 0.85 - 0.45 * abs(t), high), 0.096 * fat), (*on(-0.80, 0.80 * sy - 0.10 + turn, 0.42 - 0.35 * abs(t), high + 0.02), 0.090 * fat),
                (*on(-0.95, 0.70 * sy - 0.20 + turn, -0.28 - 0.25 * abs(t), 1.16 + 0.1 * j[3]), 0.052), (*on(-1.0, 0.65 * sy - 0.42 + turn, -0.62 - 0.2 * abs(t) + 0.2 * j[4], 1.50), 0.004)]
            lock(points, i + row * 3)
    k = 0
    for g in range(3):  # the loose ends, each group on its own bone
        for i in range(7):
            y = (i - 3) / 3
            j = rng.uniform(-1, 1, 5)
            z = 0.24 - 0.26 * g + 0.05 * j[0]
            a = on(-0.90 + 0.25 * abs(y), 0.80 * y, z - 0.10, 0.95)
            long = 1.22 + 0.20 * j[1] - 0.14 * g
            wind = vec(-0.72, -0.62 - 0.12 * y, -0.20 - 0.10 * g + 0.10 * j[2])
            wave = vec(0, 0.3, 1) * 0.065
            points = [(*a, 0.060)]
            for s_, w, r in ((0.22, -0.3, 0.090), (0.50, -1.0, 0.082), (0.78, 0.2, 0.056), (1.08, 1.1 + 0.3 * j[3], 0.004)):
                fall = vec(-0.04, 0, -0.16) * min(1.0, s_ * 2.5)
                points.append((*(a + wind * long * s_ + wave * w + fall), r))
            lock(points, k + 3, f"hair{g}", 0.46, (0.1, -0.4, 1))
            k += 1
    for i in range(8):  # down the back of his neck, where the wind opens the rest
        y = -0.55 + 1.45 * i / 7
        j = rng.uniform(-1, 1, 2)
        x = -0.95 + 0.45 * max(0.0, abs(y) - 0.3)
        p = on(x, y, -0.05, 1.0)
        points = [(*on(x, y, 0.25, 0.98), 0.060), (*p, 0.088), (*(p + vec(-0.05, -0.02, -0.24)), 0.080), (*(p + vec(-0.12, -0.08 - 0.03 * j[0], -0.46)), 0.055), (*(p + vec(-0.24, -0.20, -0.66 + 0.06 * j[1])), 0.004)]
        lock(points, i * 2, "hair", 0.5, (-1, y, 0.1))
    for y, z0, drop, out_ in ((1, 0.13, 0.62, 0.03), (1, 0.02, 0.58, 0.07), (-1, 0.13, 0.52, -0.16), (-1, 0.02, 0.55, -0.24)):  # beside the face
        x = 0.00 if z0 > 0.1 else -0.13
        points = [(x, y * 0.285, z0 + 0.14, 0.045), (x - 0.03, y * 0.345, z0 - 0.04, 0.066), (x - 0.06, y * 0.345 + out_ * 0.4, z0 - drop * 0.45, 0.056), (x - 0.10, y * 0.315 + out_ * 1.2, z0 - drop * 0.80, 0.030), (x - 0.18, y * 0.33 + out_ * 2.0, z0 - drop, 0.004)]
        lock(points, int(z0 * 100), "hair", 0.5, (0.35, y, 0.1))
    return out


def breastplate():
    """Steel: a breastplate with a ridge, a gorget, lames on the arm, knees and greaves."""
    s = Shape("steel", step=0.0034)
    s.add(loft(TORSO, 0.006))
    for y in (1, -1):
        s.add(ball((0.090, y * 0.085, 1.440), (0.096, 0.100, 0.105)), 0.012)
    s.add(tube([(0.150, 0, 1.30, 0.020), (0.178, 0, 1.43, 0.024), (0.120, 0, 1.58, 0.020)], 3), 0.030)
    for k, z in enumerate((1.300, 1.240, 1.180)):
        s.add(band(TORSO, 0.020 - 0.003 * k, lambda a, z=z: z + 0.030 * np.cos(a) ** 8 * (np.cos(a) > 0), 0.026), 0.0)
    s.add(tube([(-0.014, 0, 1.600, 0.108), (-0.014, 0, 1.655, 0.086), (-0.010, 0, 1.720, 0.088)], 2), 0.006)
    s.add(ring((-0.010, 0, 1.722), (-0.12, 0, 1), 0.084, 0.009), 0.003)
    s.cut(tube([(-0.008, 0, 1.69, 0.074), (-0.006, 0, 1.80, 0.080)], 1), 0.0)
    return s


def armour():
    """Plates made of flat faces from the start: lames on the arm, a vambrace, tassets, knees and greaves."""
    out = []
    steel, rim = STEEL * 1.35, SHINE
    a, e, w = ARMS["r"]
    d, d2 = unit(e - a), unit(w - e)
    side = vec(0.05, -1, 0.35)
    for k in range(4):
        top = a + d * (-0.045 + 0.062 * k) + vec(0, -0.012, 0.018)
        out.append(plate("lames", top, top + d * 0.085, 0.088 - 0.006 * k, 0.112 - 0.006 * k, side, 88, 7, steel * (1 - 0.04 * (k % 2)), rim, 0.012))
    out.append(kite("lames", a + vec(0.0, -0.075, 0.075), (0, -0.6, 1), (0.05, -1, -0.5), 0.088, 0.075, 0.075, 0.034, steel * 1.1, rim))
    for t0, t1, r0, r1, c in ((0.030, 0.145, 0.070, 0.056, steel), (0.060, 0.090, 0.073, 0.070, rim * 0.9)):
        v, f, _ = rope([(*(e + d2 * t0), r0), (*(e + d2 * t1), r1)], 8)
        out.append(Piece("vambrace", v, f, c))
    for t, r in ((0.150, 0.064), (0.172, 0.068)):  # frozen fur at the glove
        out.append(hoop("vambrace", e + d2 * t, d2, r - 0.014, 0.018, 9, 5, FROST * (1 if t < 0.16 else 0.9)))
    out.append(hoop("gorget", (-0.010, 0, 1.722), (-0.12, 0, 1), 0.088, 0.010, 12, 4, rim))
    for z, r, x in ((1.600, 0.136, -0.004), (1.650, 0.104, -0.012)):
        out.append(hoop("gorget", (x, 0, z), (-0.16, 0, 1), r, 0.011, 12, 4, rim * 0.85))
    for y in (-0.085, -0.045, 0.045, 0.085):  # rivets
        out.append(Piece("gorget", *rope([(0.176 - abs(y) * 0.10, y, 1.338 + 0.02 * abs(y), 0.0075), (0.192 - abs(y) * 0.10, y, 1.338, 0.005)], 5)[:2], rim))
    v, f, _ = rope([(0.130, 0, 1.580, 0.010), (0.186, 0, 1.510, 0.016), (0.206, 0, 1.430, 0.017), (0.190, 0, 1.335, 0.013)], 4, 1, 0.7, (1, 0, 0))
    out.append(Piece("gorget", v, f, rim * 0.9))  # the ridge
    for s_ in (1, -1):
        m = s_ * 0.135
        for k in range(3):
            z = 1.030 - 0.066 * k
            out.append(plate("tassets", (-0.01, s_ * (0.085 + 0.010 * k), z), (0.0, s_ * (0.095 + 0.010 * k), z - 0.090), 0.108 + 0.003 * k, 0.126 + 0.003 * k, (1, s_ * 0.40, 0), 42, 4, steel * (1 - 0.05 * (k % 2)), rim, 0.012))
        rows = [(-0.004, m, 0.125, 0.070), (-0.012, m, 0.200, 0.080), (-0.016, m, 0.300, 0.092), (-0.004, m, 0.420, 0.086), (0.004, m, 0.490, 0.080)]
        v, f, t = rope(rows, 7, 1, 1.12, (1, 0, 0))
        out.append(Piece("greaves", v, f, [steel * (1.12 if i % 7 in (0, 6) else 0.95) for i in range(len(f))]))
        out.append(kite("greaves", (0.050, m, 0.545), (1, s_ * 0.10, 0.05), (0, 0, 1), 0.088, 0.095, 0.105, 0.060, steel * 1.1, rim))
        out.append(kite("greaves", (0.046, m, 0.655), (1, s_ * 0.10, 0.25), (0, 0, 1), 0.080, 0.045, 0.050, 0.046, steel, rim))
        out.append(kite("greaves", (0.000, m + s_ * 0.080, 0.545), (0, s_, 0), (0, 0, 1), 0.046, 0.050, 0.050, 0.022, steel, rim))
        for z in (0.215, 0.360):  # straps
            v, f, _ = rope([(-0.013, m, z - 0.014, 0.0965), (-0.013, m, z + 0.014, 0.0975)], 7, 1, 1.10, (1, 0, 0))
            out.append(Piece("greaves", v, f, BROWN * 1.3))
    return out


def coat():
    s = Shape("coat", step=0.0042)
    s.add(loft(TORSO, 0.036))
    for y in (1, -1):
        s.add(ball((0.060, y * 0.105, 1.440), (0.105, 0.120, 0.115)), 0.03)
        s.add(ball((-0.075, y * 0.120, 1.48), (0.080, 0.110, 0.120)), 0.04)
    s.add(tube([(-0.010, -0.080, 1.655, 0.040), (-0.006, -0.190, 1.605, 0.062), (0.0, -0.270, 1.560, 0.078)], 4), 0.02)
    s.add(tube([(-0.010, 0.080, 1.655, 0.040), (-0.006, 0.190, 1.605, 0.062), (0.0, 0.262, 1.562, 0.074)], 4), 0.02)
    a, e, w = ARMS["r"]
    d, d2 = unit(e - a), unit(w - e)
    s.add(tube([(*a, 0.082), (*(a + d * 0.10), 0.082), (*(e - d * 0.04), 0.066), (*(e + d2 * 0.02), 0.064), (*(e + d2 * 0.06), 0.060)], 5), 0.03)
    a, e, w = ARMS["l"]  # the left sleeve was torn off by the ice
    s.add(tube([(*a, 0.084), (*(a + unit(e - a) * 0.07), 0.088)], 1), 0.03)
    def front(p):
        open_ = np.interp(p[:, 2], [0.90, 1.10, 1.32, 1.50, 1.60, 1.68], [0.105, 0.100, 0.135, 0.150, 0.125, 0.11])
        return np.maximum(np.abs(p[:, 1]) - open_, 0.0 - p[:, 0])
    s.cut((front, vec(0, -0.16, 0.90), vec(0.4, 0.16, 1.80)), 0.0)
    s.cut(tube([(-0.014, 0, 1.58, 0.106), (-0.010, 0, 1.75, 0.100)], 1), 0.0)
    return s


def tunic():
    """Dark cloth under the steel, and the trousers."""
    s = Shape("trousers", step=0.0044)
    s.add(loft([(0.90, 0.095, 0.155, -0.004), (1.00, 0.120, 0.172, -0.004), (1.10, 0.112, 0.155, 0)]))
    for y in (1, -1):
        s.add(tube([(-0.004, y * 0.092, 0.98, 0.110), (0.008, y * 0.114, 0.80, 0.100), (0.014, y * 0.130, 0.62, 0.082), (0.004, y * 0.135, 0.50, 0.072), (-0.006, y * 0.135, 0.40, 0.070)], 5), 0.03)
    return s


def boots():
    s = Shape("boots", step=0.004)
    for y in (1, -1):
        m, o = y * 0.135, y * 0.014
        s.add(ball((-0.036, m, 0.058), (0.056, 0.050, 0.058)))
        s.add(tube([(0.0, m, 0.125, 0.060), (0.064, m + o * 0.5, 0.080, 0.054), (0.140, m + o, 0.056, 0.049), (0.182, m + o, 0.050, 0.040)], 4), 0.02)
        s.add(tube([(0.0, m, 0.08, 0.056), (-0.004, m, 0.17, 0.060)], 1), 0.02)
        s.cut(box((0.05, m, -0.030), (0.3, 0.1, 0.045)), 0.0)
        sole = [(-0.058, m, 0.036), (0.0, m, 0.034), (0.080, m + o * 0.6, 0.044), (0.155, m + o, 0.046), (0.192, m + o, 0.037)]
        s.add((flat_sole(sole), vec(-0.12, m - 0.08, -0.002), vec(0.26, m + 0.08, 0.03)), 0.0)
        for z, r in ((0.420, 0.098), (0.452, 0.104)):  # a rolled top of fur
            s.add(ring((-0.002, m, z), (0.06, 0, 1), r - 0.014, 0.019), 0.010)
    return s


def belts():
    s = Shape("belts", step=0.0034)
    s.add(band(TORSO, 0.046, lambda a: 1.088 - 0.010 * np.cos(a), 0.021), 0.0)
    s.add(band(TORSO, 0.050, lambda a: 1.035 - 0.034 * np.sin(a + 0.3), 0.016), 0.0)
    return s


def glove():
    s = Shape("arms", step=0.0026)
    a, e, w = ARMS["r"]
    at = grip(s, HOLD, AXIS, FAT, (0.12, -1, 0.12), 1.26)
    d = unit(at - e)
    s.add(tube([(*(e + d * 0.02), 0.052), (*(e + d * 0.10), 0.050), (*at, 0.033)], 3), 0.02)
    free(s, HOLD, AXIS, FAT + 0.0035)
    return s


def ice_arm():
    """Living ice: an arm with muscles of crystal."""
    s = Shape("ice", step=0.0042)
    a, e, w = ARMS["l"]
    d, d2 = unit(e - a), unit(w - e)
    s.add(ball(a + vec(0, 0.01, 0.0), (0.108, 0.105, 0.105)))
    s.add(tube([(*a, 0.088), (*(a + d * 0.13), 0.092), (*(e - d * 0.03), 0.064), (*e, 0.062)], 4), 0.02)
    s.add(ball(a + d * 0.15 + vec(0.03, 0.02, 0), (0.060, 0.058, 0.085)), 0.02)
    s.add(tube([(*e, 0.060), (*(e + d2 * 0.07), 0.080), (*(e + d2 * 0.17), 0.060), (*w, 0.042)], 4), 0.02)
    hand(s, w, unit(d2 + vec(0.1, 0, 0)), (-0.15, -1, 0.0), ((0.35, 0.50, 0.40), (0.30, 0.50, 0.40), (0.35, 0.55, 0.40), (0.45, 0.60, 0.45)), (0.40, 0.14, 0.18, 0.50), 1, 1.55)
    return s


def tails():
    jag = np.random.default_rng(6).uniform(0, 1, 40)
    def f(u, v):
        a = np.radians(180 + (u * 2 - 1) * (146 - 20 * smooth(0, 1, v)))
        k = v * 0.7 + 0.3 * smooth(0, 1, v)
        wave = (0.6 * np.sin(a * 5 + 0.4) + 0.4 * np.sin(a * 9 + 2)) * smooth(0.05, 1, v)
        x = -0.006 - 0.060 * k + np.cos(a) * (0.172 + 0.200 * k + 0.034 * wave)
        y = np.sin(a) * (0.222 + 0.180 * k + 0.034 * wave)
        torn = np.interp(u * 32, np.arange(40), jag)
        z = 1.055 - 0.660 * v - 0.100 * torn * smooth(0.80, 1, v)
        return np.stack([x, y, z], 1)
    return f


def tunic_tail():
    jag = (0.1, 0.9, 0.2, 1.0, 0.0, 0.7, 0.3, 0.9, 0.1)
    def f(u, v):
        a = np.radians(-58 + 116 * u)
        k = v
        x = np.cos(a) * (0.140 + 0.050 * k) + 0.010 * np.sin(u * 20) * v
        y = np.sin(a) * (0.190 + 0.040 * k)
        z = 1.030 - 0.260 * v - 0.075 * np.interp(u * 8, np.arange(9), jag) * smooth(0.6, 1, v)
        return np.stack([x, y, z], 1)
    return f


def collar():
    def f(u, v):
        a = np.radians(40 + 280 * u)
        side = np.abs(u - 0.5) * 2
        flare = 0.014 + 0.075 * v ** 1.3
        x = -0.020 + np.cos(a) * (0.108 + flare + 0.020 * side * v)
        y = np.sin(a) * (0.120 + flare * 1.15)
        z = 1.632 + (0.165 - 0.020 * side ** 3) * v + 0.022 * np.exp(-((side - 0.80) / 0.16) ** 2) * v - 0.020 * np.cos(a)
        return np.stack([x, y, z], 1)
    return f


def lapel(s_, body):
    """Folded back along the open edge, from the collar down to the chest."""
    zs, ins = (1.645, 1.560, 1.460, 1.340), (0.120, 0.142, 0.150, 0.139)
    wide = (0.030, 0.090, 0.066, 0.006)
    def f(u, v):
        z = 1.655 - 0.315 * v
        y = np.interp(z, zs[::-1], ins[::-1]) - 0.002 + np.interp(z, zs[::-1], wide[::-1]) * u
        x = body.front(y * s_, z, start=0.4) + 0.010 + 0.012 * np.sin(u * 2.6)
        return np.stack([x, y * s_, z + 0.030 * u * (1 - v)], 1)
    return f


def rag(x, y, z, seed, long, wide):
    """A strip of torn sail that the wind holds up behind him."""
    def f(u, v):
        w = (u - 0.5) * wide * (1 - 0.65 * v)
        a = v * 5.0 + seed
        return np.stack([x - long * v, y - 0.10 * v * long + 0.045 * np.sin(a) * v + 0.3 * w, z - long * (0.55 * v - 0.25 * v * v) + 0.035 * np.sin(a * 1.3) * v + w], 1)
    return f


def glaive():
    """A mast, a guard of steel and a blade of ice."""
    out, gems = [], []
    a, b = HOLD - AXIS * 0.86, HOLD + AXIS * 0.60
    v, f, t = rope([(*(a + (b - a) * k), FAT * r) for k, r in ((0, 1.0), (0.3, 1.04), (0.5, 0.97), (0.66, 0.99), (0.85, 1.08), (1, 1.15))], 7, 1, 1.0, (0, 0.2, 1))
    out.append(Piece("shaft", v, f, mix(rgb("#4c321f"), rgb("#8a5f3a"), ((np.arange(len(f)) * 3 % 7) / 6)[:, None])))
    for k in (-0.79, -0.75, -0.71, 0.225, 0.262, 0.299, 0.44, 0.475):  # rope
        out.append(hoop("rope", HOLD + AXIS * k, AXIS + vec(0.06, 0, 0.1), FAT + 0.007, 0.018, 9, 5, rgb("#b99a68") * (0.92 + 0.5 * (k % 0.07))))
    v, f, t = rope([(*(a - AXIS * 0.05), FAT * 0.9), (*(a - AXIS * 0.02), FAT * 1.5), (*(a + AXIS * 0.03), FAT * 1.4)], 6)
    out.append(Piece("metal", v, f, STEEL * 1.4))
    v, f, t = rope([(*(b - AXIS * 0.10), FAT * 1.35), (*(b - AXIS * 0.02), FAT * 1.55), (*(b + AXIS * 0.05), FAT * 1.75)], 6)
    out.append(Piece("metal", v, f, STEEL * 1.5))
    up = unit(vec(0, 0, 1) - AXIS * AXIS[2])
    side = np.cross(AXIS, up)
    v, f, t = rope([(*(b + up * 0.125 - AXIS * 0.035), 0.008), (*(b + up * 0.085), 0.019), (*(b + AXIS * 0.008), 0.027), (*(b - up * 0.085), 0.019), (*(b - up * 0.125 - AXIS * 0.035), 0.008)], 5)
    out.append(Piece("metal", v, f, SHINE * 0.85))
    b = b + AXIS * 0.02
    rows = ((0.00, 0.050, -0.045), (0.07, 0.085, -0.085), (0.16, 0.078, -0.125), (0.25, 0.098, -0.100), (0.36, 0.088, -0.142), (0.47, 0.112, -0.108), (0.58, 0.132, -0.088), (0.68, 0.150, -0.020), (0.80, 0.205, 0.200))
    points, colours, faces = [], [], []
    for i, (x, top, low) in enumerate(rows):
        m, thick = (top * 0.55 + low * 0.45), 0.030 * (1 - 0.75 * (i / 8) ** 2) * (1 + 0.12 * (-1) ** i)
        for z, s_, c in ((top, 0, 2), (m, 1, 1), (low, 0, 2), (m, -1, 0)):
            points.append(b + AXIS * (x + 0.03 * s_ * (i % 2)) + up * z + side * thick * s_)
            colours.append((DEEP[1], SKY[1], SKY[2] * 0.92)[c])
    for i in range(len(rows) - 1):
        for k in range(4):
            p, q = i * 4 + k, i * 4 + (k + 1) % 4
            faces += [(p, q, q + 4), (p, q + 4, p + 4)] if (i + k) % 2 else [(p, q, p + 4), (q, q + 4, p + 4)]
    faces.append((0, 1, 2, 3))
    gems.append(("fore_r", np.array(points, F), faces, np.array(colours, F)))
    for k, (x, z) in enumerate(((0.12, -0.095), (0.30, -0.105), (0.42, -0.110))):
        gems.append(("fore_r", *shard(b + AXIS * x + up * z, AXIS * 0.4 - up, 0.10, 0.018, SKY, 60 + k, 4)))
    return out, gems


def frozen():
    """Crystals: the crest on his shoulder that grows with pain, blades along the arm, ice on coat and boots."""
    out = []
    crest = (((0.00, 0.00, 0.04), (-0.05, 0.35, 1.0), 0.62, 0.085), ((0.06, -0.05, 0.05), (0.30, 0.02, 1.0), 0.40, 0.066), ((-0.08, -0.02, 0.05), (-0.55, 0.05, 1.0), 0.52, 0.078), ((0.03, 0.08, 0.02), (0.12, 0.95, 0.85), 0.50, 0.074),
        ((-0.06, 0.08, 0.02), (-0.60, 0.80, 0.75), 0.46, 0.072), ((0.09, 0.05, 0.01), (0.85, 0.55, 0.65), 0.33, 0.062), ((0.00, 0.10, -0.03), (0.05, 1.0, 0.20), 0.34, 0.060), ((-0.10, 0.02, -0.01), (-1.0, 0.30, 0.35), 0.36, 0.062),
        ((0.08, -0.02, 0.00), (1.0, 0.05, 0.25), 0.22, 0.052), ((-0.09, 0.08, -0.05), (-0.75, 0.85, -0.10), 0.27, 0.050), ((0.07, 0.09, -0.05), (0.65, 0.90, -0.15), 0.24, 0.046), ((-0.02, 0.03, 0.06), (-0.25, 0.75, 1.0), 0.44, 0.055))
    for i, (at, way, tall, fat) in enumerate(crest):
        out.append(("shards", *shard(SHARDS + vec(*at) - unit(way) * 0.05, way, tall + 0.05, fat, (DEEP, SKY)[i % 2], 10 + i, 6 if tall > 0.3 else 5, 0.7, 0.42)))
    a, e, w = ARMS["l"]
    d, d2 = unit(e - a), unit(w - e)
    for i, (bone, at, way, tall, fat) in enumerate((("arm_l", a + d * 0.16 + vec(-0.02, 0.06, 0), (-0.3, 1, 0.5), 0.20, 0.042), ("arm_l", a + d * 0.22 + vec(-0.05, 0.03, 0), (-1, 0.5, 0.4), 0.17, 0.036), ("fore_l", e + vec(-0.03, 0.02, 0), (-0.8, 0.5, 0.75), 0.26, 0.050),
            ("fore_l", e + d2 * 0.05 + vec(0, 0.045, 0), (-0.3, 0.9, 0.75), 0.25, 0.046), ("fore_l", e + d2 * 0.11 + vec(-0.03, 0.035, 0), (-0.8, 0.7, 0.45), 0.20, 0.040), ("fore_l", e + d2 * 0.14 + vec(0.03, 0.04, 0), (0.25, 1, 0.55), 0.17, 0.034), ("fore_l", e + d2 * 0.19 + vec(-0.01, 0.03, 0), (-0.4, 0.9, 0.35), 0.13, 0.028))):
        out.append((bone, *shard(at, way, tall, fat, (SKY, DEEP)[i % 2], 30 + i)))
    hem = tails()
    for i, (u, bone) in enumerate(((0.05, "cloth_fl"), (0.17, "cloth_fl"), (0.30, "cloth_bl"), (0.42, "cloth_bl"), (0.57, "cloth_br"), (0.69, "cloth_br"), (0.82, "cloth_fr"), (0.95, "cloth_fr"))):
        p = hem(np.array([u]), np.array([0.93]))[0]
        p[:2] = p[:2] * 1.02
        out.append((bone, *shard(p + vec(0, 0, 0.03), (0, 0, -1), 0.14 + 0.03 * (i % 3), 0.017, SKY, 45 + i, 4)))
    for name in ("l", "r"):
        y = side_of(name) * 0.135
        for i, (q, tall) in enumerate(((2.5, 0.16), (3.6, 0.13), (1.5 if name == "l" else 4.7, 0.15), (0.75 if name == "l" else 5.5, 0.11))):
            at = vec(0.05 + math.cos(q) * 0.115, y + math.sin(q) * 0.060, 0.012)
            out.append(("shin_" + name, *shard(at, (math.cos(q) * 0.7, math.sin(q) * 0.7, 1), tall, 0.026, (SKY, DEEP)[i % 2], 80 + i, 5)))
    return out


def parts():
    skin, body, steel = head(), coat(), breastplate()
    front = H.front(skin)
    shapes = [(skin, 2000, True), (scalp(), 260, True), (steel, 900, False), (body, 1100, False), (tunic(), 420, True), (boots(), 620, True), (belts(), 420, False), (glove(), 900, False), (ice_arm(), 560, False)]
    made = H.eyes([(85, 50, "#14283c", False), (50, 27, "#2f6f9c", True), (27, 11, "#a9eeff", True), (11, 0, "#ffffff", True)], spark=False)
    made += H.lashes(front, "#131c28", 1.05)
    made += H.line(front, [(0.026, 0.040, 0.016), (0.065, 0.058, 0.032), (0.140, 0.098, 0.034), (0.215, 0.122, 0.024), (0.285, 0.110, 0.003)], "#dbe7f0", 0.7, 4, 0.006)
    made += H.line(front, [(0.0, -0.254, 0.008), (0.06, -0.253, 0.008), (0.118, -0.266, 0.003)], "#16202e", 0.5, 4, -0.004)
    made += hair()
    blade, gems = glaive()
    made += blade + armour()
    leather = COAT * 1.25
    made.append(cloth("tails", tails(), 32, (0, 0.15, 0.34, 0.54, 0.74, 0.87, 1), 0.014, leather, LINING, FROST * 0.92, True, 0.014))
    made.append(cloth("tunic", tunic_tail(), 8, (0, 0.35, 0.7, 1), 0.010, rgb("#3c3a48"), LINING, rgb("#565468"), False))
    made.append(cloth("collar", collar(), 16, (0, 0.40, 0.84, 1), 0.014, leather, rgb("#3e3a48"), FROST, False, 0.02))
    for s in (1, -1):
        made.append(cloth("collar", lapel(s, body), 3, (0, 0.16, 0.30, 0.48, 0.74, 1), 0.012, leather * 1.25, LINING, WORN, s > 0))
    for i in range(3):
        made.append(cloth("rag", rag(-0.19, 0.10 - 0.11 * i, 1.03 - 0.04 * i, i * 1.7, 0.74 - 0.12 * i, 0.12 - 0.02 * i), 2, np.linspace(0, 1, 8), 0.006, rgb("#a9bccb"), rgb("#8798a8"), FROST, True))
    for s in (1, -1):  # silver buttons along the edges
        for z in (1.27, 1.20, 1.13):
            y = s * (float(np.interp(z, (1.10, 1.32), (0.100, 0.135))) + 0.026)
            x = float(body.front(y, z, start=0.4)[0])
            v, f, _ = rope([(x - 0.004, y, z, 0.013), (x + 0.007, y, z, 0.010)], 6)
            made.append(Piece("metal", v, f, SHINE))
    buckle = [hoop("metal", (0.172, 0.006, 1.078), (1, 0, 0.05), 0.034, 0.0075, 4, 4, SHINE, False, 1.0, 0.5)]
    v, f, _ = rope([(0.172, -0.026, 1.078, 0.005), (0.177, 0.030, 1.078, 0.004)], 4)
    made += buckle + [Piece("metal", v, f, SHINE)]
    v, f, _ = rope([(0.172, 0.055, 1.085, 0.020), (0.186, 0.066, 1.02, 0.021), (0.200, 0.070, 0.93, 0.020), (0.206, 0.066, 0.875, 0.010)], 4, 1, 0.28, (1, 0.2, 0), 0.5)
    made.append(Piece("strap", v, f, BROWN * 1.5))
    chest = crack(steel, 0.4, [(0.118, 1.560), (0.085, 1.500), (0.020, 1.455), (-0.045, 1.440)], 3) + crack(steel, 0.4, [(0.085, 1.500), (0.065, 1.400), (0.030, 1.330)], 5) + crack(steel, 0.4, [(0.110, 1.440), (0.055, 1.455)], 8)
    cloth_ = crack(body, 0.45, [(0.255, 1.540), (0.205, 1.470), (0.165, 1.400), (0.150, 1.310)], 9, 0.008, 0.035) + crack(body, 0.45, [(0.205, 1.470), (0.225, 1.380), (0.195, 1.300), (0.190, 1.220)], 10, 0.008, 0.035)
    veins = crack(skin, 0.4, [(0.086, 1.865), (0.080, 1.825), (0.060, 1.795)], 12, 0.003, 0.014)
    def last(near):
        return light("steel", chest, near, 0.0056, BLUE) + light("coat", cloth_, near, 0.0056, BLUE) + light("skin", veins, near, 0.0034, BLUE)
    return shapes, made, last, gems + frozen()


def colour(part, p, n):
    x, y, z = p.T
    if part == "skin":
        c = shade(SKIN, PALE, n, 0.5, 0.5, -0.5, 0.8)
        q = H.back(p)
        a = np.abs(q[1])
        on = q[0] > 0.1
        socket = on & (a > 0.045) & (a < 0.225) & (q[2] > -0.050) & (q[2] < 0.070)
        c[socket] = mix(c[socket], rgb("#1c2a40"), 0.55)
        lips = on & (a < 0.085) & (q[2] > -0.318) & (q[2] < -0.262)
        c[lips] = mix(c[lips], rgb("#4a6a88"), 0.5)
        return c
    if part == "hair":
        return shade(rgb("#8fa2b4"), rgb("#e6eef4"), n)
    if part == "ice":
        return mix(DEEP[0], SKY[1], smooth(-0.6, 0.8, n[:, 2] * 0.6 + n[:, 0] * 0.3 + n[:, 1] * 0.4)[:, None])
    if part == "steel":
        c = shade(rgb("#39404e"), rgb("#8f9bac"), n, 0.75, 0.30, -0.3, 1.1)
        low = z < 1.325
        c[low] = c[low] * (0.80 + 0.22 * (np.floor((z[low] - 1.15) / 0.060) % 2))[:, None]
        return c
    if part == "trousers":
        return shade(rgb("#25232d"), rgb("#4a4756"), n)
    if part == "arms":
        return shade(rgb("#2b2731"), rgb("#6a6068"), n)
    if part == "belts":
        return shade(BROWN, TAN, n)
    if part == "coat":
        return shade(COAT * 1.0, WORN * 0.85, n, 0.75, 0.25, -0.3, 1.1)
    c = shade(rgb("#3a271c"), rgb("#7a5a44"), n)
    c[z < 0.024] = rgb("#15110f")
    fur = z > 0.395
    c[fur] = shade(rgb("#8fa4b4"), FROST, n[fur])
    frost = (z < 0.10) & (x > 0.13) & (z > 0.03)
    c[frost] = mix(c[frost], FROST, 0.45)
    return c


def skeleton():
    joints, parents = {"body": (0, 0, 1.04), "head": (-0.01, 0, 1.72), "shards": tuple(map(float, SHARDS))}, {"head": "body", "shards": "body"}
    for name in ("l", "r"):
        a, e, w = ARMS[name]
        y = side_of(name)
        joints["arm_" + name], joints["fore_" + name] = tuple(map(float, a)), tuple(map(float, e))
        joints["leg_" + name], joints["shin_" + name] = (0.0, y * 0.100, 1.00), (0.012, y * 0.132, 0.545)
        parents["arm_" + name], parents["fore_" + name] = "body", "arm_" + name
        parents["leg_" + name], parents["shin_" + name] = "body", "leg_" + name
    for name, a in (("fl", 66), ("bl", 132), ("br", 228), ("fr", 294)):
        joints["cloth_" + name], parents["cloth_" + name] = (math.cos(math.radians(a)) * 0.16, math.sin(math.radians(a)) * 0.21, 1.05), "body"
    joints["cloth_bs"], parents["cloth_bs"] = (-0.18, 0, 1.03), "body"
    joints["cloth_f"], parents["cloth_f"] = (0.13, 0, 1.03), "body"
    for g in range(3):
        joints[f"hair_{g}"], parents[f"hair_{g}"] = H.h(-0.42, 0, 0.20 - 0.24 * g), "head"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("hair", "eyes"):
        return {"head": one}
    if part[:4] == "hair":
        at = np.array(skeleton()[0]["hair_" + part[4]], F)
        w = smooth(-0.03, 0.10, (p - at) @ unit((-0.75, -0.6, -0.25)))
        return {"hair_" + part[4]: w, "head": 1 - w}
    if part == "skin":
        w = smooth(1.68, 1.80, z)
        return {"head": w, "body": 1 - w}
    if part in ("arms", "shaft", "rope"):
        return {"fore_r": one}
    if part == "metal":  # the glaive is far to the right, buttons and buckle are not
        away = 1.0 * (y < -0.30)
        return {"fore_r": away, "body": 1 - away}
    if part == "ice":
        a, e, w = ARMS["l"]
        fore = smooth(-0.04, 0.04, (p - e) @ unit(unit(e - a) + unit(w - e)))
        return {"fore_l": fore, "arm_l": 1 - fore}
    if part == "coat":
        return limb_weights(p, ARMS, TORSO, 0.036, 0.074)
    if part == "lames":
        return {"arm_r": one}
    if part == "vambrace":
        return {"fore_r": one}
    if part == "tassets":
        return leg_weights(p, 2.0, 0.0, hard=True)
    if part == "greaves":
        return leg_weights(p, 2.0, 0.605, hard=True)
    if part in ("trousers", "boots"):
        return leg_weights(p, 0.97, 0.545, hard=part == "boots")
    if part == "tails":
        return sector_weights(p, ("cloth_fl", "cloth_bl", "cloth_br", "cloth_fr"), (100, 180, 260, 360), 1.055)
    if part in ("tunic", "strap"):
        w = smooth(0.0, 0.12, 1.03 - z)
        return {"cloth_f": w, "body": 1 - w}
    if part == "rag":
        w = smooth(0.0, 0.10, -0.19 - x)
        return {"cloth_bs": w, "body": 1 - w}
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "skin":
        q = H.back(p)
        return (q[0] < -0.17) & (q[2] > 0.10) | (q[2] > 0.44) | (z < 1.66)
    if part == "trousers":
        return (z < 0.44) | (z > 1.07)
    if part == "coat":
        return z < 1.00
    if part == "steel":
        return (x < -0.02) & (z < 1.62) | (z < 1.04) | (np.abs(y) > 0.18)
    return np.zeros(len(p), bool)
