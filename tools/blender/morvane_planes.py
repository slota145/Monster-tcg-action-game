"""Morvane in clean planes: the nightmare, the skull of a great raven, ragged wings and a body that ends in smoke. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import coat_of, dome, feather, hand, shade, slab, strand
from sculpt import F, Shape, ball, box, loft, mix, rgb, smooth, tube, unit, vec

HELD = {}
BONE, PALE, HOLLOW = rgb("#a8987c"), rgb("#fff2d6"), rgb("#140e1c")
INK, SLATE, DUSK, EDGE = rgb("#1a1820"), rgb("#3a3644"), rgb("#565064"), rgb("#7a6c98")
FLESH, WAN = rgb("#3c3238"), rgb("#a08c80")
SMOKE = [rgb("#1e1b28"), rgb("#3c3650"), rgb("#6a5f8c")]
VIOLET, LIGHT = rgb("#8a4cf4"), rgb("#e6dcff")
PLUME = [INK, SLATE, DUSK * 0.9]
LONGPLUME = [INK, SLATE * 0.9, SLATE * 1.1, EDGE * 0.85]
UP = vec(0, 0, 1)
TORSO = [(0.92, 0.100, 0.132, -0.020), (1.06, 0.080, 0.106, -0.008), (1.18, 0.084, 0.112, 0.004), (1.32, 0.108, 0.158, 0.014), (1.48, 0.118, 0.202, 0.016), (1.60, 0.104, 0.190, 0.016), (1.68, 0.080, 0.116, 0.032), (1.75, 0.066, 0.078, 0.055)]
ARMS = {"l": (vec(0.016, 0.262, 1.560), vec(0.000, 0.440, 1.200), vec(0.150, 0.480, 0.880)),
        "r": (vec(0.016, -0.262, 1.560), vec(0.120, -0.480, 1.300), vec(0.420, -0.440, 1.375))}
WAY = {"l": unit((0.38, 0.02, -1)), "r": unit((0.98, 0.10, -0.06))}
TIPS = {}


def both():
    return (("l", 1), ("r", -1))


def skull():
    """The skull of a raven, bigger than any raven: a dome, deep holes, a beak like a scythe."""
    s = Shape("skull", step=0.0030)
    s.add(ball((0.110, 0, 1.895), (0.205, 0.172, 0.160)))
    s.add(ball((0.215, 0, 1.840), (0.130, 0.120, 0.095)), 0.03)
    s.add(tube([(0.245, 0, 1.850, 0.098), (0.360, 0, 1.815, 0.078), (0.470, 0, 1.735, 0.058), (0.545, 0, 1.620, 0.037), (0.580, 0, 1.505, 0.017), (0.578, 0, 1.440, 0.004)], 6), 0.025)
    for y in (1, -1):
        s.add(tube([(0.185, y * 0.085, 1.985, 0.030), (0.262, y * 0.140, 1.955, 0.030), (0.255, y * 0.162, 1.875, 0.026), (0.230, y * 0.140, 1.810, 0.028), (0.290, y * 0.086, 1.800, 0.024)], 5), 0.012)  # the rim of the eye
        s.add(tube([(0.240, y * 0.130, 1.800, 0.024), (0.120, y * 0.150, 1.780, 0.022), (0.020, y * 0.130, 1.820, 0.024)], 3), 0.010)  # the cheek bone
        s.cut(ball((0.290, y * 0.122, 1.883), (0.082, 0.074, 0.064)), 0.004)
        s.cut(ball((0.085, y * 0.185, 1.855), (0.070, 0.040, 0.034)), 0.008)
        s.cut(tube([(0.335, y * 0.074, 1.833, 0.016), (0.400, y * 0.066, 1.790, 0.019), (0.440, y * 0.052, 1.755, 0.010)], 3), 0.003)  # the nose
        s.cut(tube([(0.240, y * 0.120, 1.753, 0.008), (0.360, y * 0.085, 1.733, 0.008), (0.460, y * 0.058, 1.665, 0.007), (0.530, y * 0.036, 1.555, 0.005)], 3), 0.002)  # the line of the beak
    s.cut(tube([(-0.02, 0, 2.061, 0.006), (0.150, 0, 2.057, 0.007), (0.270, 0, 1.955, 0.006), (0.350, 0, 1.895, 0.005)], 3), 0.002)  # the seam
    return s


def torso():
    s = Shape("torso", step=0.0042)
    s.add(loft(TORSO))
    for y in (1, -1):
        for i in range(5):  # ribs
            z = 1.400 - 0.058 * i
            r = 0.112 - 0.007 * i
            s.add(tube([(0.030 + r, y * 0.016, z + 0.016, 0.012), (0.020 + r * 0.86, y * 0.090, z, 0.015), (0.020, y * (0.150 - 0.008 * i), z + 0.022, 0.014), (-0.060, y * 0.120, z + 0.040, 0.012)], 4), 0.004)
        s.add(tube([(0.010, y * 0.05, 1.700, 0.055), (0.012, y * 0.150, 1.640, 0.058), (0.016, y * 0.240, 1.575, 0.058)], 4), 0.015)
    s.add(tube([(0.030, 0, 1.64, 0.080), (0.070, 0, 1.73, 0.074), (0.090, 0, 1.82, 0.072)], 4), 0.02)
    return s


def arms():
    s = Shape("arms", step=0.0030)
    for name, y in both():
        a, e, w = ARMS[name]
        d, d2 = unit(e - a), unit(w - e)
        s.add(ball(a, (0.066, 0.064, 0.068)))
        s.add(tube([(*a, 0.056), (*(a + d * 0.14), 0.052), (*(e - d * 0.06), 0.038), (*e, 0.040)], 4), 0.02)
        s.add(tube([(*e, 0.041), (*(e + d2 * 0.10), 0.049), (*(e + d2 * 0.22), 0.037), (*w, 0.030)], 4), 0.012)
        curl = ((0.30, 0.45, 0.40), (0.38, 0.55, 0.42), (0.45, 0.60, 0.45), (0.52, 0.62, 0.48)) if name == "l" else ((0.30, 0.42, 0.40), (0.45, 0.62, 0.50), (0.55, 0.70, 0.55), (0.62, 0.74, 0.55))
        TIPS[name] = hand(s, w, WAY[name], (-0.25, -y, 0.0) if name == "l" else (0.05, 0, -1), curl, (0.46, 0.17, 0.20, 0.60), 1, 1.80)[0]
    return s


def claws():
    out = []
    for name, y in both():
        in_ = unit(vec(-0.25, -y, 0.0)) if name == "l" else vec(0, 0, -1)
        for i, (at, way, r) in enumerate(TIPS[name]):
            long = 0.120 if i < 4 else 0.095
            at = at - way * 0.010
            tip = at + way * long + in_ * 0.035
            out.append(strand("fore_" + name, [(*at, r * 1.15), (*(at + way * long * 0.35 + in_ * 0.002), r * 1.15), (*(at + way * long * 0.72 + in_ * 0.012), r * 0.68), (*tip, 0.001)], [INK * 1.2, rgb("#241c34"), EDGE], 5, 0.8, tuple(in_)))
            if name == "r":  # threads of a puppeteer
                j = (i * 0.7) % 1
                drop = 0.42 + 0.16 * j
                line = [(*(tip + vec(0.03 * math.sin(q * 5 + i * 1.7) * q - 0.05 * q * q, (0.05 - 0.02 * i) * math.sin(q * 4 + i) * q, -drop * q)), 0.0042 * (1 - q * 0.75)) for q in np.linspace(0, 1, 8)]
                out.append(strand("fore_r", line, [LIGHT, VIOLET * 1.1, VIOLET * 0.8], 4, 1.0, None, 1.0, True))
        a, e, w = ARMS[name]
        d2 = unit(w - e)
        for k in range(5):  # torn feathers at the elbow
            q = k * 1.26
            side = unit(vec(-0.5, y * math.cos(q), math.sin(q) * 0.6 - 0.3))
            out.append(strand("fore_" + name, [(*(e + d2 * 0.03 * k + side * 0.020), 0.020), (*(e + d2 * 0.03 * k + side * 0.07 - UP * 0.03), 0.018), (*(e + side * (0.13 + 0.02 * k) - UP * (0.09 + 0.02 * k)), 0.001)], PLUME, 4, 0.4, (1, 0, 0.3)))
    return out


def ruff(body):
    """Thick feathers from under the skull down over the shoulders and the chest."""
    out = []
    rng = np.random.default_rng(3)
    for row, (z, rx, ry, count, long, fat, down) in enumerate(((1.440, 0.13, 0.20, 13, 0.25, 0.048, 1.5), (1.530, 0.14, 0.23, 18, 0.25, 0.050, 1.2), (1.620, 0.13, 0.21, 18, 0.24, 0.050, 0.95), (1.685, 0.12, 0.16, 17, 0.25, 0.050, 0.70), (1.740, 0.11, 0.13, 16, 0.25, 0.050, 0.45), (1.790, 0.10, 0.11, 14, 0.23, 0.046, 0.22))):
        for i in range(count):
            a = (i + 0.5 * (row % 2)) / count * math.tau
            j = rng.uniform(-1, 1, 3)
            cx = float(np.interp(z, [1.44, 1.62, 1.80, 1.92], [0.016, 0.020, 0.060, 0.080]))
            if row == 0 and abs(math.cos(a)) < 0.35:
                continue
            o = vec(math.cos(a), math.sin(a), 0)
            way = unit(o * 0.8 - UP * (down + 0.2 * j[0]))
            k = 0.80 + 0.11 * ((i * 3 + row * 2) % 5)
            out.append(coat_of("ruff" if z < 1.76 else "nape", body, (cx + math.cos(a) * rx, math.sin(a) * ry, z), tuple(way), long * (1 + 0.20 * j[1]), fat, [INK, SLATE, mix(DUSK, EDGE, 0.35 + 0.3 * j[2])], k, 0.34))
    for _, y in both():  # epaulettes of feathers on the arms
        name = "l" if y > 0 else "r"
        a, e, w = ARMS[name]
        d = unit(e - a)
        for r_, (t, n, long) in enumerate(((-0.02, 7, 0.20), (0.05, 7, 0.19))):
            for i in range(n):
                q = i / n * math.tau + r_ * 0.4
                x1 = unit(np.cross(d, UP))
                side = x1 * math.cos(q) + np.cross(d, x1) * math.sin(q)
                p = a + d * t + side * 0.050
                out.append(strand("arm_" + name, [(*p, 0.030), (*(p + d * long * 0.4 + side * 0.035), 0.040), (*(p + d * long * 0.75 + side * 0.040), 0.024), (*(p + d * long + side * 0.055), 0.001)], [INK, SLATE, DUSK], 4, 0.42, tuple(side), 0.85 + 0.1 * (i % 3)))
    return out


def wings():
    """Half open, like a cloak on a cold night."""
    out = []
    rng = np.random.default_rng(17)
    for name, s in both():
        part = "pinion_" + name
        root, elbow, wrist, tip = vec(-0.110, s * 0.110, 1.600), vec(-0.300, s * 0.400, 1.800), vec(-0.240, s * 0.760, 2.210), vec(-0.190, s * 0.900, 2.170)
        bone = [(*root, 0.055), (*elbow, 0.060), (*(elbow * 0.45 + wrist * 0.55 + vec(-0.02, 0, 0)), 0.052), (*wrist, 0.044), (*tip, 0.020)]
        out.append(strand(part, bone, [INK, SLATE, SLATE], 6, 0.8, (1, 0, 0), 0.9, False, 2))
        line = np.array([b[:3] for b in bone], F)
        along = lambda t: vec(*[float(np.interp(t * 4, np.arange(5), line[:, i])) for i in range(3)])
        back = unit((-1, s * 0.25, 0.1))
        n = 16
        for i in range(n):  # the long ones: short near the body, longest from the wrist
            t = 0.10 + 0.90 * i / (n - 1)
            p = along(t)
            j = rng.uniform(-1, 1, 4)
            long = float(np.interp(t, [0, 0.35, 0.7, 0.9, 1.0], [0.62, 0.85, 1.35, 1.70, 1.55])) * (1 + 0.06 * j[0])
            aim = unit((-0.10 - 0.10 * (1 - t) + 0.03 * j[1], s * float(np.interp(t, [0, 0.5, 0.8, 1.0], [0.06, 0.10, 0.10, 0.20])), -1))
            bow = vec(-0.06, s * 0.10, 0) * (0.5 + t)
            w = 0.060 + 0.010 * j[2]
            out.append(feather(part, [(*p, 0.022), (*(p + aim * long * 0.25 + bow * 0.8), w), (*(p + aim * long * 0.62 + bow), w * 0.95), (*(p + aim * long - bow * 0.15), 0.003)], [c * (0.85 + 0.10 * (i % 3)) for c in LONGPLUME], tuple(-back + vec(0, 0.12 * j[3], 0)), 5, 0.25, 0.55))
        for row, (off, long, fat, n) in enumerate(((0.045, 0.52, 0.056, 13), (0.020, 0.34, 0.050, 13), (-0.015, 0.21, 0.042, 12))):
            for side in (1, -1):  # both faces of the wing
                for i in range(n):
                    t = 0.04 + 0.95 * (i + 0.5 * (row % 2)) / n
                    j = rng.uniform(-1, 1, 2)
                    p = along(t) - UP * off + back * side * (0.030 + 0.010 * row)
                    way = unit((-0.05 + side * back[0] * 0.12, s * (0.10 + 0.20 * t), -1))
                    l = long * (1 + 0.15 * j[0]) * (0.75 + 0.45 * t)
                    out.append(strand(part, [(*p, fat * 0.6), (*(p + way * l * 0.35 + back * side * 0.014), fat), (*(p + way * l * 0.72 + back * side * 0.012), fat * 0.62), (*(p + way * l + back * side * 0.020), 0.001)], [INK, SLATE * 1.05, mix(DUSK, EDGE, 0.3 + 0.2 * j[1])], 4, 0.30, tuple(back * side), 0.84 + 0.08 * ((i + row) % 4)))
        for i in range(7):  # ragged tuft on the wrist
            a = -0.9 + 0.3 * i
            way = unit((-0.15 + 0.06 * (i % 3), s * math.cos(a) * 0.9, 0.55 + math.sin(a) * 0.7))
            p = wrist + vec(0.02 * (i % 3 - 1), 0, 0)
            l = 0.17 + 0.03 * (i % 3)
            out.append(strand(part, [(*p, 0.030), (*(p + way * l * 0.45), 0.030), (*(p + way * l), 0.001)], [INK, SLATE, DUSK], 4, 0.4, (1, 0, 0.1), 0.9 + 0.05 * (i % 3)))
    return out


def sector(a):
    a = math.degrees(a) % 360
    return "gown_l" if 50 < a < 130 else "gown_b" if 130 <= a <= 230 else "gown_r" if 230 < a < 310 else "gown_f"


def skirt():
    """Layers of feathers from the hips to the ground; the lowest ones are more smoke than feather."""
    out = []
    rng = np.random.default_rng(9)
    for row, (z, r, count, long, wide, flare) in enumerate(((0.560, 0.165, 14, 0.56, 0.074, 0.22), (0.720, 0.155, 15, 0.56, 0.072, 0.28), (0.880, 0.135, 14, 0.56, 0.070, 0.30), (1.010, 0.105, 13, 0.50, 0.062, 0.30), (1.110, 0.080, 11, 0.34, 0.050, 0.26))):
        for i in range(count):
            a = (i + 0.5 * (row % 2)) / count * math.tau
            j = rng.uniform(-1, 1, 4)
            o = vec(math.cos(a), math.sin(a), 0)
            p = vec(-0.014, 0, z) + o * vec(r, r * 1.22, 0)
            l = long * (1 + 0.13 * j[0])
            side = vec(-o[1], o[0], 0) * 0.06 * j[1]
            tail = o * flare * 0.9 + side
            looks = [INK * 1.1, SLATE, DUSK * 0.95, mix(DUSK, SMOKE[1], 0.6)] if row else [INK, SLATE * 0.9, SMOKE[0] * 1.4, SMOKE[1]]
            line = [(*(p - o * 0.02), wide * 0.5), (*(p - UP * l * 0.35 + o * flare * 0.50), wide), (*(p - UP * l * 0.70 + o * flare * 0.80 + side * 0.5), wide * 0.85), (*(p - UP * l + tail), 0.003)]
            line = [(x, y, max(0.02, q), w) for x, y, q, w in line]
            out.append(strand(sector(a), line, looks, 4, 0.26, tuple(o + UP * 0.25), 0.84 + 0.10 * ((i * 2 + row) % 4), False, 2))
    return out


def sash():
    out = []
    for i in range(3):  # feathers wound around the waist
        line = []
        for q in np.linspace(0, 1, 15):
            a = q * math.tau * 1.02 + i * 2.1
            line.append((-0.012 + math.cos(a) * (0.100 + 0.006 * i), math.sin(a) * (0.130 + 0.006 * i), 1.075 - 0.030 * i + 0.035 * math.sin(a + i), 0.028 * (1 - 0.6 * abs(q * 2 - 1) ** 4)))
        out.append(strand("torso", line, [SLATE, DUSK, SLATE], 4, 0.5, (0, 0, 1), 0.9 + 0.1 * i))
    return out


def smoke():
    """Curls of smoke that carry him."""
    out = []
    rng = np.random.default_rng(5)
    for i in range(16):
        a = i / 16 * math.tau + 0.3
        j = rng.uniform(-1, 1, 3)
        turn = 1 if i % 2 else -1
        line = []
        for q in np.linspace(0, 1, 11):
            b = a + turn * (q * 1.1 + 1.7 * max(0, q - 0.45) ** 1.5)
            r = 0.18 + (0.40 * math.sin(min(1, q * 1.25) * math.pi * 0.5) - 0.34 * max(0, q - 0.6)) * (1 + 0.22 * j[0])
            lift = 0.050 + 0.030 * math.sin(q * 6 + i) + (0.34 + 0.22 * j[1]) * max(0, q - 0.55) ** 1.2
            line.append((math.cos(b) * r - 0.02, math.sin(b) * r, lift, 0.004 + 0.046 * math.sin(math.pi * min(1, 0.12 + q * 0.88)) ** 0.8))
        out.append(strand(f"tress_{i % 4}", line, SMOKE, 5, 0.55, (0, 0, 1), 0.85 + 0.07 * (i % 3)))
    return out


def parts():
    body, face, limbs = torso(), skull(), arms()
    shapes = [(body, 1000, True), (face, 1700, True), (limbs, 2000, False)]
    made = claws() + ruff(body) + wings() + skirt() + sash() + smoke()
    for s in (1, -1):
        eye, out_ = vec(0.232, s * 0.104, 1.881), unit((0.90, s * 0.48, 0.10))
        made.append(dome("eyes", eye, tuple(out_), (0, 0, 1), 0.040, 0.038, 0.030, [(90, rgb("#2a1450")), (72, rgb("#5c2cc0")), (50, VIOLET * 1.1), (28, LIGHT), (0, rgb("#ffffff"))], True, 9))
    return shapes, made, lambda near: [], []


def colour(part, p, n):
    x, y, z = p.T
    if part == "skull":
        c = shade(BONE, PALE, n, 0.6, 0.4, -0.5, 0.8)
        for s in (1, -1):
            d = np.linalg.norm((p - vec(0.290, s * 0.122, 1.883)) / vec(0.082, 0.074, 0.064), axis=1)
            c[(d < 1.06) & (y * s > 0.02)] = HOLLOW
            d = np.linalg.norm((p - vec(0.085, s * 0.185, 1.855)) / vec(0.070, 0.040, 0.034), axis=1)
            c[d < 1.06] = BONE * 0.45
            nose = np.linalg.norm((p - vec(0.392, s * 0.066, 1.793)) / vec(0.062, 0.026, 0.040), axis=1) < 0.85
            c[nose] = rgb("#33262c")
        tip = (smooth(1.78, 1.60, z) * smooth(0.36, 0.46, x))[:, None]
        return mix(c, shade(rgb("#241f26"), rgb("#6a6068"), n), tip * 0.92)
    if part == "arms":
        c = shade(FLESH, WAN * 0.75, n, 0.5, 0.5, -0.4, 0.95)
        for name, _ in both():
            w = ARMS[name][2]
            near = smooth(0.14, 0.02, np.linalg.norm(p - w, axis=1)) + 1.0 * ((p - w) @ WAY[name] > 0) * (np.linalg.norm(p - w, axis=1) < 0.5)
            c = mix(c, shade(WAN * 0.75, PALE * 0.92, n), np.clip(near, 0, 1)[:, None] * (((y > 0) == (w[1] > 0))[:, None]))
        return c
    c = shade(INK * 1.1, DUSK, n, 0.5, 0.5, -0.45, 0.95)
    ribs = (z > 1.13) & (z < 1.44) & (x > -0.02)
    c[ribs] = shade(INK * 1.2, WAN * 0.72, n[ribs], 0.45, 0.55, 0.05, 0.95)
    return c


def skeleton():
    joints, parents = {"body": (0, 0, 1.00), "head": (0.060, 0, 1.72)}, {"head": "body"}
    for name, (a, e, _w) in ARMS.items():
        joints["arm_" + name], joints["fore_" + name] = tuple(map(float, a)), tuple(map(float, e))
        parents["arm_" + name], parents["fore_" + name] = "body", "arm_" + name
    for name, at in {"pinion_l": (-0.110, 0.110, 1.600), "pinion_r": (-0.110, -0.110, 1.600), "gown_f": (0.10, 0, 1.00), "gown_b": (-0.12, 0, 1.00), "gown_l": (-0.01, 0.13, 1.00), "gown_r": (-0.01, -0.13, 1.00)}.items():
        joints[name], parents[name] = at, "body"
    for i in range(4):
        joints[f"tress_{i}"], parents[f"tress_{i}"] = (-0.02, 0, 0.10), "body"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("skull", "eyes", "nape"):
        return {"head": one}
    if part[:4] in ("arm_", "fore", "pini", "gown", "tres"):
        return {part: one}
    if part == "torso":
        w = smooth(1.70, 1.79, z)
        return {"head": w, "body": 1 - w}
    if part == "arms":
        out = {}
        for name, s in both():
            a, e, w = ARMS[name]
            m = 1.0 * ((y > 0) == (s > 0))
            fore = smooth(-0.035, 0.035, (p - e) @ unit(unit(e - a) + unit(w - e))) * m
            out["arm_" + name], out["fore_" + name] = m - fore, fore
        return out
    return {"body": one}


def unseen(part, p):
    x, y, z = p.T
    if part == "torso":
        return (z < 0.97) | (z > 1.80)
    return np.zeros(len(p), bool)
