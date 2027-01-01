"""Sirrok in clean planes: a cobra of sandstone shingles that rolls up when it rests. Used by make_planes.py.
The body lies straight along -x here; hero_body.gd bends it with the bones coil_0..9."""
import math
import numpy as np
from planes_kit import Piece, cloth, dome, kite, rope, shade, slab, strand
from sculpt import F, Shape, ball, box, mix, rgb, smooth, spline, tube, unit, vec

HELD = {}
DEEP, OCHRE, CREAM, RUST = rgb("#4a3222"), rgb("#c08a4c"), rgb("#f0d6a0"), rgb("#b85a34")
AMBER, HOT = rgb("#f08a1a"), rgb("#ffd478")
TEAL, GLARE = rgb("#22d8d0"), rgb("#c8fff4")
# the middle line (x, 0, z, radius) from the tail to the head
LINE = [(-2.86, 0, 0.030, 0.012), (-2.50, 0, 0.055, 0.055), (-2.00, 0, 0.105, 0.115), (-1.50, 0, 0.150, 0.165), (-1.00, 0, 0.185, 0.205), (-0.55, 0, 0.205, 0.228), (-0.22, 0, 0.235, 0.236), (0.00, 0, 0.370, 0.236), (0.085, 0, 0.640, 0.216), (0.060, 0, 0.940, 0.190), (-0.020, 0, 1.240, 0.164), (-0.045, 0, 1.530, 0.146), (0.020, 0, 1.800, 0.136)]
PATH = spline(LINE, 10)
LONG = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PATH[:, :3], axis=0), axis=1))])
JOINTS, GAP, FIRST = 10, 0.265, -0.150
HEAD = vec(0.085, 0, 1.900)
PITCH = 0.16  # looks a little down


def along(s):
    """Place, radius, direction to the head and the way of the back at length s."""
    at = vec(*(float(np.interp(s, LONG, PATH[:, i])) for i in range(3)))
    r = float(np.interp(s, LONG, PATH[:, 3]))
    a, b = (vec(*(float(np.interp(t, LONG, PATH[:, i])) for i in range(3))) for t in (s - 0.03, s + 0.03))
    d = unit(b - a)
    return at, r, d, vec(-d[2], 0, d[0])


def shingle(part, c, d, a, n, long, wide, thick, face, edge):
    """A stone scale with a ridge; its point looks along d and stands away from the body."""
    shape = ((-0.52, 0.0), (-0.40, 0.86), (0.22, 1.0), (0.64, 0.0), (0.22, -1.0), (-0.40, -0.86))
    low = [c + d * long * x + a * wide * y - n * thick * 0.9 for x, y in shape]
    high = [c + d * long * x * 0.86 + a * wide * y * 0.84 + n * thick * (0.45 + 0.55 * (x > 0)) for x, y in shape]
    ridge = [c - d * long * 0.20 + n * thick * 1.25, c + d * long * 0.24 + n * thick * 1.95]
    f = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
    k = [edge * 0.60, edge * 0.80, edge * 1.05, edge * 1.05, edge * 0.80, edge * 0.60]
    for t, tone in (((6, 7, 12), 1.06), ((7, 8, 13, 12), 1.06), ((8, 9, 13), 1.14), ((9, 10, 13), 0.94), ((10, 11, 12, 13), 0.88), ((11, 6, 12), 0.92)):
        f.append(t)
        k.append(face * tone)
    return Piece(part, low + high + ridge, f, np.clip(np.array(k), 0, 1))


def scales():
    out = []
    rng = np.random.default_rng(4)
    s, row = 0.10, 0
    while s < LONG[-1] - 0.05:
        at, r, d, back = along(s)
        gap = 0.045 + 0.34 * r
        count = 6 if r < 0.07 else (8 if r < 0.14 else 10)
        upright = d[2] > 0.5
        for i in range(count):
            q = (i + 0.5 * (row % 2)) / count * math.tau
            n = back * math.cos(q) + vec(0, 1, 0) * math.sin(q)
            if not upright and n[2] < -0.45:
                continue  # lies on the ground
            a = np.cross(n, d)
            belly = math.cos(q) < -0.55 and upright
            face = mix(OCHRE, CREAM, float(rng.uniform(0.05, 0.50))) * float(rng.uniform(0.92, 1.06))
            if belly:
                face = CREAM * float(rng.uniform(0.92, 1.02))
            if row % 5 == 2 or (row % 5 == 3 and math.cos(q) > 0.3):  # painted bands
                face = mix(face, RUST, 0.72)
            o = unit(n + d * 0.10)
            out.append(shingle("scales", at + n * (r + 0.004), unit(-d - o * float(-d @ o)), a, o, gap * 1.08, r * math.sin(math.pi / count) * 1.06 * (1.22 if belly else 1.0), 0.014 + 0.050 * r, face, CREAM * 0.94))
        s += gap * 0.86
        row += 1
    return out


def core():
    v, f, t = rope([(*p[:3], p[3] * 0.97) for p in PATH[::3]], 12, 1, 1.0, (0, 1, 0))
    return [Piece("core", v, f, DEEP)]


BIG = 1.16


def turned(p):
    """From the head lying flat to the head looking a little down."""
    c, s = math.cos(PITCH), math.sin(PITCH)
    x, y, z = p
    return vec(x * c + z * s, y, -x * s + z * c)


def at_head(x, y, z):
    return tuple(float(k) for k in HEAD + turned((x * BIG, y * BIG, z * BIG)))


TURN = np.array([turned((1, 0, 0)), (0, 1, 0), turned((0, 0, 1))], F)


def skull():
    s = Shape("skin", step=0.0042)
    b = lambda c, r: ball(at_head(*c), [k * BIG for k in r], TURN)
    s.add(b((-0.045, 0, 0.000), (0.205, 0.195, 0.130)))
    s.add(b((0.150, 0, -0.010), (0.190, 0.140, 0.092)), 0.060)
    s.add(b((0.270, 0, -0.022), (0.085, 0.098, 0.066)), 0.030)
    s.add(b((0.085, 0, -0.118), (0.225, 0.130, 0.050)), 0.020)  # the lower jaw
    for y in (1, -1):
        s.add(tube([(*at_head(-0.060, y * 0.120, 0.100), 0.034), (*at_head(0.090, y * 0.128, 0.098), 0.036), (*at_head(0.215, y * 0.085, 0.060), 0.024)], 4), 0.020)  # brows
        s.cut(b((0.118, y * 0.172, 0.036), (0.074, 0.036, 0.036)), 0.010)
        s.cut(b((0.335, y * 0.046, 0.016), (0.018, 0.012, 0.012)), 0.004)
    s.cut(box(at_head(0.220, 0, -0.084), (0.190, 0.220, 0.009), TURN, 0.004), 0.004)  # the mouth
    return s


def crown():
    """Plates on the head, eyes, fangs."""
    out = []
    up, fwd = TURN[2], TURN[0]
    for x, y, z, w, hi, lo, o, tone in ((0.055, 0, 0.128, 0.060, 0.080, 0.090, (0.1, 0, 1), 1.0), (-0.085, 0, 0.134, 0.076, 0.080, 0.080, (-0.15, 0, 1), 0.92), (0.180, 0, 0.092, 0.052, 0.060, 0.070, (0.35, 0, 1), 1.05), (0.275, 0, 0.050, 0.050, 0.050, 0.055, (0.6, 0, 1), 1.0)):
        out.append(kite("crown", at_head(x, y, z), turned(o), fwd, w, hi, lo, 0.020, mix(OCHRE, CREAM, 0.45) * tone, CREAM))
    for s in (1, -1):
        for x, y, z, w, hi, lo, o, tone in ((-0.020, 0.100, 0.122, 0.050, 0.070, 0.080, (0, 0.5, 1), 0.95), (-0.160, 0.095, 0.098, 0.056, 0.070, 0.070, (-0.4, 0.5, 1), 1.0), (0.120, 0.082, 0.118, 0.038, 0.060, 0.060, (0.2, 0.5, 1), 1.06), (0.222, 0.074, 0.062, 0.036, 0.050, 0.055, (0.4, 0.8, 1), 0.96), (0.020, 0.186, 0.000, 0.040, 0.050, 0.060, (0, 1, 0), 1.0), (-0.090, 0.190, 0.010, 0.056, 0.060, 0.060, (-0.2, 1, 0.1), 0.94), (0.190, 0.136, -0.030, 0.030, 0.050, 0.060, (0.35, 1, 0), 1.0)):
            out.append(kite("crown", at_head(x, s * y, z), turned((o[0], s * o[1], o[2])), fwd, w, hi, lo, 0.014, mix(OCHRE, CREAM, 0.35) * tone, CREAM * 0.96))
        # heavy lids: nothing is worth opening them wide
        c = at_head(0.118, s * 0.142, 0.034)
        out_ = turned((0.42, s, 0.42))
        out.append(dome("eyes", c, out_, turned((-0.2, 0, 1)), 0.068, 0.040, 0.030, ((86, TEAL * 0.55), (62, TEAL), (34, GLARE), (0, GLARE)), True, 8))
        out.append(dome("eyes", vec(*c) + unit(out_) * 0.012, out_, turned((-0.2, 0, 1)), 0.009, 0.032, 0.0185, ((80, rgb("#06302e")), (0, rgb("#06302e"))), True, 6))
        out.append(slab("crown", at_head(0.010, s * 0.182, 0.078), at_head(0.232, s * 0.112, 0.052), turned((0.2, s * 0.8, 0.8)), 0.034, [CREAM, CREAM * 1.02, OCHRE], 5 + s, 0.50))
        root = vec(*at_head(0.262, s * 0.066, -0.066))
        out.append(strand("fangs", [(*root, 0.021), (*(root + turned((0.020, s * 0.006, -0.070))), 0.020), (*(root + turned((0.004, s * 0.008, -0.150))), 0.012), (*(root + turned((-0.030, s * 0.004, -0.225))), 0.001)], [AMBER, AMBER * 1.05, HOT], 6, 0.8, tuple(fwd), 1.0, True))
    return out


WIDE = ((1.02, 0.02), (1.16, 0.12), (1.32, 0.27), (1.50, 0.43), (1.68, 0.53), (1.84, 0.55), (1.98, 0.46), (2.09, 0.28))


def hood_at(s, t, z, more=0.0):
    """The open hood: t = from the neck (0) to the edge (1); the edge bends forward."""
    w = float(np.interp(z, [k[0] for k in WIDE], [k[1] for k in WIDE]))
    x = float(np.interp(z, PATH[60:, 2], PATH[60:, 0])) - 0.075 - 0.02 * t + 0.150 * t ** 2.2 + more
    return vec(x, s * (0.050 + w * t), z + 0.05 * t * (z - 1.5))


def block(part, q, n, thick, front, back, edge):
    """A flat stone with cut edges on both sides; q = its four corners."""
    c = np.mean(q, 0)
    small = [c + (p - c) * 0.80 for p in q]
    mid_ = [c + (p - c) * 0.96 for p in q]
    v = [p + n * thick for p in small] + mid_ + [p - n * thick for p in small]
    f, k = [(0, 1, 2, 3), (11, 10, 9, 8)], [front, back]
    for i in range(4):
        j = (i + 1) % 4
        f += [(4 + i, 4 + j, j, i), (8 + i, 8 + j, 4 + j, 4 + i)]
        k += [edge, edge * 0.85]
    return Piece(part, v, f, np.clip(np.array(k), 0, 1))


def hood():
    out = []
    rng = np.random.default_rng(9)
    zs = (1.06, 1.22, 1.38, 1.54, 1.70, 1.85, 1.98, 2.08)
    ts = (0.0, 0.30, 0.56, 0.79, 1.0)
    for s in (1, -1):
        for j in range(len(zs) - 1):
            for i in range(len(ts) - 1):
                z0, z1 = zs[j], zs[j + 1]
                shift = 0.035 if i % 2 else 0.0
                far = 1.0 + (rng.uniform(-0.03, 0.10) if i == len(ts) - 2 else 0.0)
                q = [hood_at(s, ts[i], z0 + shift), hood_at(s, ts[i + 1] * far, z0 + shift), hood_at(s, ts[i + 1] * far, min(z1 + shift, 2.10)), hood_at(s, ts[i], min(z1 + shift, 2.10))]
                n = unit(np.cross(q[1] - q[0], q[3] - q[0]))
                if n[0] < 0:
                    n, q = -n, [q[0], q[3], q[2], q[1]]
                tone = float(rng.uniform(0.88, 1.06))
                front = mix(OCHRE, rgb("#9c6234"), 0.55) * tone
                back = mix(OCHRE, CREAM, float(rng.uniform(0.1, 0.5))) * tone
                if (i == 1 and j in (3, 4)) or (i == 2 and j == 4):  # a painted eye on both sides of the hood
                    front, back = RUST * 1.05, RUST * 1.1
                out.append(block("hood", q, n, 0.030, front, back, CREAM * 0.95))
        def dark(u, v, s=s):
            return np.array([hood_at(s, float(a) * 0.95, 1.10 + 0.94 * float(b)) for a, b in zip(u, v)], F)
        out.append(cloth("hood", dark, 5, (0, 0.25, 0.5, 0.75, 1), 0.012, DEEP, DEEP, DEEP))
    return out


def wisps():
    """The desert wind that holds him together."""
    out = []
    for k, (z, r, start, turn) in enumerate(((0.62, 0.46, 0.0, 3.6), (0.95, 0.38, 2.6, 3.2), (0.40, 0.54, 4.4, 2.6))):
        points = []
        for t in np.linspace(0, 1, 13):
            q = start + turn * t
            points.append((math.cos(q) * r * (1 + 0.15 * t), math.sin(q) * r * (1 + 0.15 * t), z + 0.16 * math.sin(t * 5 + k) + 0.12 * t, 0.002 + 0.014 * math.sin(t * math.pi)))
        out.append(strand("wisps", points, [TEAL, GLARE, TEAL], 4, 0.5, (0, 0, 1), 1.0, True))
    return out


def parts():
    return [(skull(), 900, True)], core() + scales() + crown() + hood() + wisps(), lambda near: [], []


def colour(part, p, n):
    c = shade(OCHRE * 0.72, mix(OCHRE, CREAM, 0.55), n, 0.7, 0.3, -0.5, 0.9)
    q = (p - HEAD) @ TURN.T / BIG
    c[q[:, 2] < -0.095] = CREAM * 0.86
    c[(np.abs(q[:, 2] + 0.084) < 0.014) & (q[:, 0] > 0.03)] = DEEP * 0.8
    return c


def neck(z):
    return float(np.interp(z, PATH[60:, 2], PATH[60:, 0]))


NECK = (0.44, 0.84, 1.18, 1.50)


def skeleton():
    joints, parents = {"body": (0, 0, 0.30)}, {}
    up = "body"
    for i in range(JOINTS):
        x = FIRST - GAP * i
        joints[f"coil_{i}"] = (x, 0, float(np.interp(x, PATH[:70, 0], PATH[:70, 2])))
        parents[f"coil_{i}"] = up
        up = f"coil_{i}"
    up = "body"
    for i, z in enumerate(NECK):
        joints[f"neck_{i}"] = (neck(z), 0, z)
        parents[f"neck_{i}"] = up
        up = f"neck_{i}"
    joints["head"], parents["head"] = (neck(1.74), 0, 1.76), "neck_3"
    joints["hood"], parents["hood"] = (neck(1.50) - 0.06, 0, 1.52), "neck_3"
    joints["spin"], parents["spin"] = (0.02, 0, 0.70), "body"
    return joints, parents


def weights(part, p):
    x, y, z = p.T
    one = np.ones(len(p), F)
    if part in ("skin", "crown", "eyes", "fangs"):
        return {"head": one}
    if part == "hood":
        return {"hood": one}
    if part == "wisps":
        return {"spin": one}
    out = {"body": one}
    def over(name, before, w):  # takes w of what the bone before it had
        out[name] = out[before] * w
        out[before] = out[before] * (1 - w)
    before = "body"
    low = z < 0.48 + 0.6 * np.maximum(0, -x - 0.3)
    for i in range(JOINTS):
        at = FIRST - GAP * i
        over(f"coil_{i}", before, smooth(at + (0.085 if i else 0.17), at - (0.085 if i else 0.13), x) * low)
        before = f"coil_{i}"
    before = "body"
    for i, h in enumerate(NECK):
        over(f"neck_{i}", before, smooth(h - 0.09, h + 0.09, z) * (x > -0.3))
        before = f"neck_{i}"
    over("head", before, smooth(1.68, 1.80, z))
    return out


def unseen(part, p):
    return np.zeros(len(p), bool)
