"""The giant of steam who lives in Kettlo. Used by make_planes.py."""
import math
import numpy as np
from kettlo_planes import COPPER, OLD, SHINE, SPOUT, WARM, both, kettle
from planes_kit import Head, button, crack, dome, grip, hoop, light, shade, strand
from sculpt import F, Shape, ball, mix, rgb, smooth, tube, unit, vec

HELD = {}
DEEP, MIST, PALE, LIGHT = rgb("#4f8a8c"), rgb("#8fc4bd"), rgb("#c6ebe0"), rgb("#f2fff8")
UP = vec(0, 0, 1)
ARMS = {"l": (vec(-0.03, 0.66, 2.30), vec(0.02, 1.06, 1.84), vec(0.42, 1.04, 1.66)), "r": (vec(-0.03, -0.66, 2.30), vec(0.02, -1.06, 1.84), vec(0.42, -1.04, 1.66))}


def torso():
    s = Shape("mist", step=0.0105)
    s.add(tube([(0.00, 0, 1.06, 0.120), (0.03, 0, 1.26, 0.205), (0.04, 0, 1.48, 0.285), (0.02, 0, 1.74, 0.350)], 4))
    s.add(ball((0.02, 0, 2.06), (0.350, 0.560, 0.350)), 0.12)
    for _, y in both():
        s.add(ball((0.245, y * 0.245, 2.085), (0.185, 0.262, 0.185)), 0.035)  # chest
        s.add(ball((-0.090, y * 0.400, 1.900), (0.230, 0.210, 0.360)), 0.08)
        s.add(tube([(-0.04, y * 0.10, 2.52, 0.150), (-0.06, y * 0.36, 2.44, 0.180), (-0.04, y * 0.66, 2.34, 0.190)], 3), 0.08)
        for z, x, w in ((1.800, 0.285, 0.108), (1.620, 0.275, 0.102), (1.450, 0.245, 0.092)):
            s.add(ball((x, y * w * 0.92, z), (0.085, w, 0.088)), 0.022)
        s.add(tube([(0.17, y * 0.30, 1.84, 0.110), (0.14, y * 0.26, 1.60, 0.095), (0.10, y * 0.18, 1.38, 0.080)], 3), 0.05)
    for name, (a, e, w) in ARMS.items():
        y = 1 if name == "l" else -1
        s.add(ball((-0.030, y * 0.775, 2.300), (0.285, 0.265, 0.275)), 0.06)
        s.add(tube([(-0.02, y * 0.84, 2.20, 0.215), (0.02, y * 0.95, 2.03, 0.210), (*e, 0.165)], 4), 0.05)
        s.add(ball((0.120, y * 0.935, 2.060), (0.140, 0.140, 0.175)), 0.04)
        d = unit(w - e)
        s.add(tube([(*(e - d * 0.04), 0.160), (*(e + d * 0.13), 0.215), (*(e + d * 0.30), 0.180), (*w, 0.120)], 4), 0.04)
        r, k = 0.045, 4.0
        n = unit(vec(-0.15, y, 0.10) - d * float(vec(-0.15, y, 0.10) @ d))  # the back of the hand looks out, the thumb is on top
        grip(s, w + d * (0.078 * k + 0.02) - n * (r + 0.026 * k), np.cross(d, n) * y, r, n, k, y)
    return s


def face():
    s = Shape("head", step=0.0085)
    s.add(ball((0.170, 0, 2.700), (0.235, 0.205, 0.250)))
    s.add(ball((0.235, 0, 2.530), (0.175, 0.160, 0.170)), 0.06)
    s.add(tube([(0.00, 0, 2.34, 0.150), (0.10, 0, 2.52, 0.150)], 1), 0.05)
    s.add(tube([(0.395, 0, 2.735, 0.030), (0.425, 0, 2.640, 0.046), (0.415, 0, 2.590, 0.040)], 3), 0.025)
    for _, y in both():
        s.add(tube([(0.400, y * 0.030, 2.738, 0.042), (0.375, y * 0.120, 2.782, 0.058), (0.270, y * 0.200, 2.815, 0.050)], 4), 0.028)
        s.add(tube([(0.375, y * 0.070, 2.575, 0.050), (0.320, y * 0.150, 2.600, 0.058), (0.200, y * 0.190, 2.640, 0.055)], 4), 0.035)
        s.cut(ball((0.385, y * 0.115, 2.685), (0.070, 0.070, 0.042)), 0.015)
    return s


def wisp(part, root, way, tall, fat, bend=0.10, side=None, seed=0, curl=0.0):
    """A tongue of steam; curl = its end rolls in."""
    d = unit(way)
    o = unit(np.cross(d, vec(0.2, 1, 0.3) if side is None else vec(*side)))
    b = np.cross(d, o)
    line = []
    for i in range(10):
        t = i / 9
        p = vec(*root) + d * tall * t + o * math.sin(t * math.pi * 1.6 + seed) * bend * tall * t ** 0.5
        if curl:
            q = max(0.0, t - 0.5) * 2
            p = p + (o * math.sin(q * 4.4) - d * (1 - math.cos(q * 4.4))) * tall * 0.16 * curl * q
        line.append((*p, fat * max(0.003, (1 - t) ** 0.75 * (1 + 0.35 * math.sin(t * math.pi)))))
    return strand(part, line, [mix(DEEP, MIST, 0.6), MIST, PALE, LIGHT], 5, 0.62, tuple(b))


def steam():
    out = []
    # a rope of three strands out of the spout, wider and wider
    for j in range(3):
        line = []
        for i in range(17):
            t = i / 16
            turn = SPOUT + t * 4.6
            r = 0.478 * (1 - t) ** 1.15
            fat = 0.030 + 0.125 * t ** 1.3
            w = t * 9 + j * math.tau / 3
            c = vec(math.cos(turn) * r, math.sin(turn) * r, 0.405 + t * 0.80)
            line.append((*(c + vec(math.cos(w), math.sin(w), 0.25 * math.sin(w + 1)) * fat * 0.62), fat))
        out.append(strand("body", line, [LIGHT, PALE, MIST, mix(DEEP, MIST, 0.6), MIST], 6, 0.9, None, 1.0 - 0.05 * j))
    for i in range(9):  # torn edges of the waist
        a = i / 9 * math.tau
        o = vec(math.cos(a), math.sin(a), 0)
        out.append(wisp("body", o * vec(0.20, 0.21, 0) + vec(0.02, 0, 1.33 + 0.05 * (i % 2)), o * 0.55 - UP * 0.75, 0.46 + 0.09 * (i % 3), 0.110, 0.12, tuple(np.cross(o, UP)), i, 0.9 * (i % 2)))
    for _, s in both():  # from the back and the shoulders
        for root, way, tall, fat in (((-0.18, s * 0.16, 2.34), (-0.75, s * 0.12, 0.75), 1.05, 0.15), ((-0.16, s * 0.42, 2.10), (-0.85, s * 0.42, 0.55), 0.95, 0.14), ((-0.16, s * 0.20, 1.86), (-0.95, s * 0.10, 0.30), 0.85, 0.13)):
            out.append(wisp("body", root, way, tall, fat, 0.16, (0, 1, 0), s, 0.5))
    for name, (a, e, w) in ARMS.items():
        s = 1 if name == "l" else -1
        for part, root, way, tall, fat in (("arm_", (-0.08, s * 0.84, 2.38), (-0.70, s * 0.35, 0.80), 0.85, 0.145), ("arm_", (-0.08, s * 0.92, 2.16), (-0.85, s * 0.50, 0.45), 0.72, 0.13), ("fore_", (0.00, s * 1.08, 1.84), (-0.95, s * 0.30, 0.50), 0.72, 0.13)):
            out.append(wisp(part + name, root, way, tall, fat, 0.16, (0, 1, 0), s * tall * 5, 0.5))
        d = unit(w - e)  # bands of copper: he is still the kettle's
        for t, r in ((0.115, 0.222), (0.365, 0.168)):
            p = e + d * t
            out.append(strand("fore_" + name, [(*(p - d * 0.050), r * 0.97), (*(p - d * 0.040), r * 1.07), (*(p + d * 0.040), r * 1.03), (*(p + d * 0.050), r * 0.93)], [WARM, COPPER, SHINE], 14, 1.0, (0, 0, 1)))
            for i in range(7):
                q = (i + 0.5) / 7 * math.tau
                x = unit(np.cross(d, UP))
                o = x * math.cos(q) + np.cross(d, x) * math.sin(q)
                out.append(button("fore_" + name, p + o * r * 1.03, o, 0.020, SHINE, 0.016))
    return out


def crown():
    """Hair of steam: big tongues blown back, each on its own bone."""
    out = []
    for i, (root, way, tall, fat) in enumerate((((0.17, 0.00, 2.88), (-0.62, 0.05, 1.0), 0.78, 0.155), ((0.11, 0.13, 2.84), (-0.80, 0.42, 0.85), 0.70, 0.140), ((0.11, -0.13, 2.84), (-0.80, -0.46, 0.85), 0.66, 0.140), ((0.03, 0.08, 2.76), (-1, 0.22, 0.50), 0.78, 0.150), ((0.02, -0.09, 2.70), (-1, -0.28, 0.30), 0.66, 0.140))):
        part = f"hair_{i}"
        out.append(wisp(part, root, way, tall, fat, 0.13, (0.2, 1, 0.1), i * 1.3, 0.5))
        for j in (-1, 1):
            out.append(wisp(part, vec(*root) + vec(-0.02, j * 0.065, -0.03), unit(way) + vec(0, j * 0.34, 0.10 * j), tall * 0.66, fat * 0.72, 0.15, (0.2, 1, 0.1), i + j, 0.8))
    for _, s in both():  # whiskers and a beard
        for root, way, tall, fat in (((0.17, s * 0.19, 2.68), (-0.9, s * 0.55, 0.20), 0.34, 0.085), ((0.20, s * 0.17, 2.56), (-0.45, s * 0.50, -0.75), 0.34, 0.085), ((0.30, s * 0.10, 2.47), (0.05, s * 0.28, -1), 0.32, 0.080), ((0.10, s * 0.19, 2.78), (-1, s * 0.50, 0.45), 0.36, 0.090)):
            out.append(wisp("head", root, way, tall, fat, 0.14, (1, 0, 0.2), s, 0.5))
    out.append(wisp("head", (0.34, 0.0, 2.45), (0.10, 0.03, -1), 0.38, 0.085, 0.12, (1, 0, 0), 1, 0.4))
    return out


def eyes():
    out = []
    for _, s in both():
        c = vec(0.348, s * 0.118, 2.688)
        out.append(dome("head", c, tuple(unit((1, s * 0.42, 0.0))), tuple(unit((0, -s * 0.42, 1))), 0.084, 0.044, 0.056, [(95, rgb("#c4380c")), (74, rgb("#ff7414")), (48, rgb("#ffb43a")), (20, rgb("#fff2b0")), (0, rgb("#fffdf0"))], True, 10))
    return out


def parts():
    body, head = torso(), face()
    pot, _ = kettle("kettle", 0.0, 0.52)
    top = 0.668 * 0.52  # its lid is shut: everything that was inside is outside now
    pot.append(strand("kettle", [(0, 0, top + h, r) for h, r in ((0.0, 0.200), (0.014, 0.196), (0.050, 0.130), (0.070, 0.040), (0.088, 0.022), (0.100, 0.040), (0.120, 0.044), (0.136, 0.014))], [OLD, COPPER, WARM, COPPER, SHINE], 14, 1.0, (1, 0, 0)))
    lines = crack(body, 0.7, [(0.01, 2.25), (-0.02, 2.14), (0.015, 2.03), (-0.01, 1.90), (0.012, 1.76)], 5, 0.018, 0.10)
    return [(body, 3400, False), (head, 900, True)], steam() + crown() + eyes() + pot, lambda near: light("mist", lines, near, 0.017, rgb("#ffb040")), []


def colour(part, p, n):
    x, y, z = p.T
    c = shade(DEEP, PALE, n, 0.62, 0.38, -0.75, 0.55)
    c = mix(c, LIGHT, (0.55 * smooth(0.62, 1.0, n[:, 2]))[:, None])
    if part == "head":
        for s in (1, -1):
            d = (p - vec(0.370, s * 0.118, 2.688)) / vec(0.085, 0.105, 0.060)
            c[(d * d).sum(1) < 1] = DEEP * 0.55
        return c
    return mix(c, DEEP, (0.35 * smooth(1.7, 1.1, z))[:, None])


def skeleton():
    joints, parents = {"body": (0, 0, 1.1), "head": (0.06, 0, 2.52), "kettle": (0, 0, 0)}, {"head": "body"}
    for i, at in enumerate(((0.17, 0.0, 2.88), (0.11, 0.13, 2.84), (0.11, -0.13, 2.84), (0.03, 0.08, 2.76), (0.02, -0.09, 2.70))):
        joints[f"hair_{i}"], parents[f"hair_{i}"] = at, "head"
    for name, (a, e, _) in ARMS.items():
        joints["arm_" + name], joints["fore_" + name] = tuple(map(float, a)), tuple(map(float, e))
        parents["arm_" + name], parents["fore_" + name] = "body", "arm_" + name
    return joints, parents


def weights(part, p):
    one = np.ones(len(p), F)
    if part != "mist":
        return {part: one}
    rest, out = one.copy(), {}
    for name, (a, e, w) in ARMS.items():
        y = p[:, 1] * (1 if name == "l" else -1)
        m = smooth(0.50, 0.76, y + 0.10 * (p[:, 2] - 2.2))
        fore = smooth(-0.09, 0.09, (p - e) @ unit(unit(e - a) + unit(w - e))) * m * (y > 0.7)
        out["arm_" + name], out["fore_" + name] = m - fore, fore
        rest = rest - m
    out["body"] = rest
    return out


def unseen(part, p):
    return np.zeros(len(p), bool)
