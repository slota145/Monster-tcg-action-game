"""The rivals of the arena in clean planes, drawn after art/koncepty/rywale_1-3.jpg. They stand on the body of the keeper, like the
merchants. Each has a small <id>_planes.py that make_planes.py reads. SIZE makes the whole person bigger or smaller."""
import math
import numpy as np
from keeper import DARK, GOLD, LEATHER, SHINE, TAN, UP, WHITE
from merchants import PAPER, PAPER_L, Merchant
from planes_kit import Head, Piece, Rock, boot, buckle, button, cloth, coat_of, ear, feather, flame, free, gash, grin, grip, hand, hew, hoop, limb_weights, lock, plate, pouch, rope, seat, shade, stone, strand
from sculpt import F, Shape, ball, frame, loft, mix, rgb, smooth, tube, unit, vec

IVORY, CREAM = rgb("#cdbf9e"), rgb("#f4ead2")
MOSS = rgb("#5f7c3c")
FACING, CURLED = ((0.14, 0.18, 0.12), (0.20, 0.24, 0.16), (0.26, 0.30, 0.2), (0.34, 0.36, 0.3)), (1.25, 1.55, 0.9)
ON_HIP = ((0.20, 0.30, 0.2), (0.22, 0.32, 0.2), (0.26, 0.34, 0.2), (0.32, 0.36, 0.2))


class Rival(Merchant):
    HELD = {}
    SIZE = 1.0
    still = False  # crossed arms: all of them belongs to the body
    bust = None
    eye = ("#f6efe6",)

    # --- poses
    def take(self, name, c, axis, r, out, want):
        """A fist around something; want = where the wrist should be, seen from the hand. Gives the wrist."""
        c, axis = vec(*c), unit(axis)
        ways = {way: grip(Shape(""), c, axis, r, out, self.palm, way) for way in (1, -1)}
        way = max(ways, key=lambda k: float((ways[k] - c) @ vec(*want)))
        self.fist = [*self.fist, (name, c, axis, r, out, way)]
        return ways[way]

    def at(self, deg, z, more):
        """A place on the body at an angle, and the way out from there."""
        q = math.radians(deg)
        p = self.ring(np.array([q]), np.array([max(z, self.torso[0][0])]), more)[0]
        return p * vec(1, 1, 0) + UP * z, vec(math.cos(q), math.sin(q), 0)

    # --- clothes
    def jacket(self, name, more, to=0.75, r=(0.061, 0.055, 0.047), gap=None, neck=0.074, step=0.0040):
        """A body with sleeves; to = how much of the forearm they cover (below 0: they end before the elbow), gap(z) = half of the open front."""
        s, u = Shape(name, step=step), self.up
        s.add(loft(self.torso, more))
        for y in (1, -1):
            if self.bust:
                x, side, z, rx, ry, rz = self.bust
                s.add(ball((x, y * side, z), (rx + more, ry + more * 0.6, rz + more * 0.6)), 0.035)
            a, e, w = self.arms["l" if y > 0 else "r"]
            s.add(tube([(-0.008, y * self.wide * 0.36, float(a[2]) + 0.058, r[0] * 0.70), (-0.006, y * self.wide * 0.70, float(a[2]) + 0.040, r[0] * 0.86), (*a, r[0])], 4), 0.022)
            if to < 0:
                s.add(tube([(*a, r[0]), (*(a + (e - a) * (1 + to)), r[1])], 3), 0.02)
            else:
                s.add(tube([(*a, r[0]), (*(a + (e - a) * 0.5), (r[0] + r[1]) / 2), (*e, r[1]), (*(e + (w - e) * to), r[2])], 5), 0.022)
        if gap:
            def front(p):
                return np.maximum(np.abs(p[:, 1]) - gap(p[:, 2]), 0.015 - p[:, 0]) * 0.8
            s.cut((front, vec(0, -0.3, 0.7), vec(0.5, 0.3, 1.85)), 0.0)
        s.cut(tube([(-0.014, 0, 1.44 + u, neck), (-0.010, 0, 1.64 + u, neck * 1.10)], 1), 0.0)
        return s

    def shirt(self, more=0.006, deep=1.368, name="vest"):
        """What is under the jacket; deep = how low the neck is open."""
        s, u = Shape(name, step=0.0042), self.up
        s.add(loft(self.torso, more))
        for y in (1, -1):
            if self.bust:
                x, side, z, rx, ry, rz = self.bust
                s.add(ball((x, y * side, z), (rx, ry, rz)), 0.030)
        def neck(p):
            return np.maximum(deep + u + 1.3 * np.abs(p[:, 1]) - p[:, 2], 0.02 - p[:, 0]) * 0.5
        s.cut((neck, vec(0, -0.25, 1.2), vec(0.35, 0.25, 1.85)), 0.0)
        return s

    def strap(self, z_of, high, front, behind, colour, edge, n=34):
        made = super().strap(z_of, high, front, behind, colour, edge, n)
        made.c = np.where((np.abs(made.c - DARK).sum(1) < 1e-3)[:, None], colour, made.c).astype(F)
        return made

    def facing(self, solid, s, rows, looks, lift=0.010, part="belt", n=3, rim=0.0):
        """A strip that lies on the front of a coat: rows = (z, inner y, outer y) from the top."""
        q = np.array(rows, F)
        cut = np.linspace(0, 1, len(q))
        def f(u, v):
            z, a, b = (np.interp(v, cut, q[:, i]) for i in range(3))
            y = (a + (b - a) * u) * s
            x = np.array([float(solid.front(float(i), float(k), start=0.5)[0]) for i, k in zip(y, z)], F)
            return np.stack([x + lift, y, z], 1)
        return cloth(part, f, n, tuple(cut), 0.010, looks[0], looks[1], looks[2], s > 0, rim)

    def stand(self, r, high, looks, a0=34, lean=0.022, z=1.462, part="belt", dip=0.0):
        """A collar that stands around the neck, open in front."""
        u = self.up
        def f(t, v):
            a = np.radians(a0 + (360 - 2 * a0) * t)
            far = r + lean * v
            open_ = np.abs(t * 2 - 1) ** 3
            return np.stack([-0.012 + np.cos(a) * far, np.sin(a) * far * 1.12, z + u - dip * open_ * (1 - v) + high * v * (1 - 0.15 * open_)], 1)
        return cloth(part, f, 14, (0, 0.84, 1), 0.010, looks[0], looks[1], looks[2], True)

    def cuff(self, name, t0, t1, r0, r1, colour, edge, n=9, part="fore_"):
        """A wide cuff from t0 to t1 of the forearm."""
        if t0 > t1:
            t0, t1, r0, r1 = t1, t0, r1, r0
        a, e, w = self.arms[name]
        d = unit(w - e)
        p, q = e + (w - e) * t0, e + (w - e) * t1
        v, f, t = rope([(*p, r0 * 0.80), (*(p - d * 0.001), r0), (*(p + d * 0.013), r0 + 0.001), (*(q - d * 0.013), r1 + 0.001), (*q, r1), (*(q - d * 0.001), r1 * 0.72)], n)
        rim = (np.abs(t - 0.3) < 0.1) | (np.abs(t - 0.7) < 0.1)
        return Piece(part + name, v, f, np.where(rim[:, None], edge, colour))

    def boot_top(self, s, y, z0, z1, r, colour, inside, points=0.0):
        """The turned top of a boot."""
        v, f, t = rope([(-0.004, y * s, z0, r * 0.84), (-0.004, y * s, z0 + 0.004, r * 1.05), (-0.004, y * s, z1 - 0.01, r * 1.08), (-0.004, y * s, z1, r * 1.02), (-0.004, y * s, z1, r * 0.80), (-0.004, y * s, z1 - 0.04, r * 0.70)], 9)
        v = np.array(v)
        for i in range(9, 18):
            v[i, 2] += points * (1 if i % 2 else -0.7)
        return Piece("shin_" + ("l" if s > 0 else "r"), v, f, np.where((t > 0.7)[:, None], inside, colour) * np.ones((len(f), 1)))

    def lips(self, front, up, low, dark, wide=0.112, rise=0.034, z=-0.222):
        make = self.H.line
        made = make(front, [(0.0, z, 0.011), (0.024, z + 0.006, 0.013), (wide * 0.56, z + 0.006, 0.010), (wide, z + rise, 0.002)], up, 0.8, 4, 0.0)
        made += make(front, [(0.0, z - 0.034, 0.018), (wide * 0.32, z - 0.028, 0.016), (wide * 0.76, z + rise * 0.2, 0.004)], low, 0.9, 4, 0.0)
        return made + make(front, [(0.0, z - 0.015, 0.004), (wide * 0.46, z - 0.007, 0.005), (wide * 1.1, z + rise * 1.25, 0.003)], dark, 0.6, 4, 0.004)

    def eyes(self, skin):
        return self.H.eyes([(86, 44, self.eye[0], False), (44, 37, self.iris[0], False), (37, 19, self.iris[1], True), (19, 0, "#160c10", False)])

    def legs_to(self, low, r=0.0):
        """Loose or close trousers down to a height."""
        s, k = Shape("trousers", step=0.0044), 1.0 if self.woman else 1.06
        s.add(loft([(0.84, 0.092, 0.130 * k, -0.006), (0.93, 0.106, 0.150 * k, -0.006), (1.02, 0.094, 0.132 * k, 0)], r * 0.5))
        for y in (1, -1):
            s.add(tube([(-0.006, y * 0.080, 0.90, 0.090 * k + r), (0.012, y * 0.094, 0.74, 0.079 * k + r), (0.018, y * 0.102, 0.57, 0.062 * k + r), (0.002, y * 0.105, 0.47, 0.060 * k + r), (0.0, y * 0.106, low, 0.050 + r * 0.6)], 5), 0.03)
        return s

    # --- what people are born with
    def beard(self, looks, long, seed=1, rows=2, fat=0.070, narrow=0.35, out_=0.0):
        """Locks that grow from the jaw, longest at the chin."""
        jaw = np.array([(-0.03, 0.262, 0.02), (-0.02, 0.256, -0.12), (0.03, 0.232, -0.27), (0.12, 0.165, -0.375), (0.215, 0.085, -0.415), (0.270, 0.018, -0.405)], F)
        rng, out, c = np.random.default_rng(seed), [], vec(0.0, 0, -0.12)
        for row in range(rows):
            for s in (1, -1):
                n = 11 - 2 * row
                for i in range(n):
                    t = i / (n - 1)
                    root = np.array([np.interp(t * 5, range(6), jaw[:, k]) for k in range(3)], F) * (1 - 0.10 * row)
                    root = root + vec(0.03 * row, 0, 0.05 * row)
                    o = unit((root - c) * vec(1, 1, 0.35))
                    root = root + o * out_
                    far = long * (0.38 + 0.62 * t ** 1.3) * (1 + 0.14 * rng.uniform(-1, 1)) * (1 - 0.12 * row)
                    pull, sway = vec(0.05 * t, -root[1] * narrow, 0), vec(0, 0.030 * (-1) ** i, 0)
                    pts = [(*(root - o * 0.02), fat * 0.6), (*(root + o * 0.045 + sway - UP * far * 0.28), fat), (*(root + o * 0.055 + pull * 0.5 - sway - UP * far * 0.62), fat * 0.80), (*(root + o * 0.030 + pull - UP * far), 0.004)]
                    out.append(lock(self.H, c, [(p[0], p[1] * s, p[2], p[3]) for p in pts], looks, "hair", 0.88 + 0.07 * ((i + row) % 3), 0.6, tuple(o * vec(1, s, 1))))
        return out

    def patch(self, part, shape, p, r, colour, seed, high=0.35):
        """A flat lump of moss or stone on a shape."""
        q, n = seat(shape, p)
        side = unit(np.cross(n, vec(0.2, 0.3, 1)))
        return stone(part, q + n * r * high * 0.15, (r, r * 0.8, r * high), colour, seed, (side, np.cross(n, side), n), False, 0.2)

    # --- the shape of the work
    def weights(self, part, p):
        one = np.ones(len(p), F)
        if part == "tress_a":
            w = smooth(1.52, 1.60, p[:, 2])
            return {"head": w, "tress_a": 1 - w}
        if self.still and (part in ("arms", "coat", "lamp") or part[:5] in ("fore_", "arm_l", "arm_r")):
            return {"body": one}
        return super().weights(part, p)

    def colour(self, part, p, n):
        if part == "vest":
            return shade(*self.VEST, n, 0.4, 0.6, -0.3, 1.0)
        if part == "trousers":
            return shade(*self.TROUSERS, n)
        return super().colour(part, p, n)

    crop, tuck = 0.0, 0.36

    def unseen(self, part, p):
        x, y, z = p.T
        if part == "coat":
            return z < max(self.crop, self.waist - 0.05)
        if part == "vest":
            return (x < -0.02) | (z < self.waist - 0.05)
        if part == "trousers":
            return (z < self.tuck) | (z > 1.0 + self.up)
        return super().unseen(part, p)


def gull(part, foot, way, k=1.0):
    """A small white gull that stands on something."""
    d = unit(way)
    side = np.cross(UP, d)
    p = lambda x, y, z: vec(*foot) + (d * x + side * y + UP * z) * k
    r = lambda rows: [(*p(x, y, z), w * k) for x, y, z, w in rows]
    white, grey = rgb("#f8f6f2"), rgb("#8d95a8")
    out = [Piece(part, *rope(r([(-0.115, 0, 0.070, 0.006), (-0.060, 0, 0.072, 0.028), (-0.010, 0, 0.075, 0.041), (0.035, 0, 0.088, 0.038), (0.062, 0, 0.102, 0.020)]), 7)[:2], white),
           Piece(part, *rope(r([(0.028, 0, 0.090, 0.030), (0.052, 0, 0.128, 0.021), (0.060, 0, 0.152, 0.025), (0.074, 0, 0.168, 0.022), (0.092, 0, 0.170, 0.010)]), 7)[:2], white * 1.02),
           strand(part, r([(0.088, 0, 0.168, 0.0085), (0.112, 0, 0.165, 0.0075), (0.130, 0, 0.154, 0.002)]), [rgb("#ffb03a"), rgb("#f08a20")], 4, 0.8)]
    for s in (1, -1):
        out.append(strand(part, r([(0.040, s * 0.030, 0.098, 0.016), (0.0, s * 0.041, 0.090, 0.030), (-0.065, s * 0.034, 0.078, 0.022), (-0.150, s * 0.012, 0.072, 0.002)]), [grey * 1.1, grey, rgb("#3a3c4c")], 5, 0.35, tuple(side * s + UP * 0.35)))
        out.append(button(part, p(0.074, s * 0.018, 0.172), side * s + d * 0.3, 0.0052 * k, rgb("#16121a"), 0.004 * k, 5))
        out.append(Piece(part, *rope(r([(-0.005, s * 0.014, 0.045, 0.0042), (0.0, s * 0.015, 0.006, 0.0042)]), 4)[:2], rgb("#f08a20")))
        out.append(strand(part, r([(-0.006, s * 0.015, 0.004, 0.005), (0.026, s * 0.017, 0.003, 0.012)]), [rgb("#f08a20"), rgb("#ffa83a")], 4, 0.3, tuple(UP)))
    return out


class Szprot(Rival):
    """Captain of something, somewhere: a Nerai with a proud belly, a prouder beard and two gulls who know everything."""
    SKIN = (rgb("#1f6468"), rgb("#74ccbe"))
    CLOTH = (rgb("#152a4a"), rgb("#33619a"))
    VEST, TROUSERS = (rgb("#23232e"), rgb("#4a4a58")), (rgb("#14203a"), rgb("#33496e"))
    BOOT = (rgb("#3a261c"), rgb("#7e5a44"))
    HAIR = [rgb("#a8a8b0"), rgb("#e6e2dc"), rgb("#fffdf6")]
    iris = ("#0c3a44", "#4ad8c8")
    lashes = "#12303a"

    def __init__(self):
        super().__init__(False)
        self.H = Head(0.338, (0.050, 0, 1.765))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.090, 0.036, 0.022, 0.006)
        self.torso = [(0.86, 0.150, 0.190, 0.004), (0.97, 0.196, 0.220, 0.030), (1.09, 0.208, 0.226, 0.040), (1.22, 0.186, 0.222, 0.028), (1.36, 0.152, 0.232, 0.008), (1.48, 0.106, 0.200, -0.008), (1.55, 0.070, 0.114, -0.014)]
        self.up, self.wide, self.skin, self.neck = 0.055, 0.268, self.SKIN, 0.068
        self.waist, self.sleeve, self.palm, self.low_skin = 1.030, 0.085, 1.26, 1.42
        w = self.wide
        self.arms = {n: (vec(-0.004, s * w, 1.445), vec(-0.085, s * (w + 0.195), 1.220), vec(0.130, s * (w + 0.010), 1.050)) for n, s in (("l", 1), ("r", -1))}
        rest = ((0.9, 1.2, 0.8), (0.95, 1.25, 0.8), (1.0, 1.3, 0.8), (1.05, 1.3, 0.8))  # half a fist, on the belt
        self.open = {"l": ((0.62, -0.70, -0.20), (-0.35, -0.80, -0.1), rest, (0.10, 0.04, 0.04, 0.12), 1), "r": ((0.62, 0.70, -0.20), (-0.35, 0.80, -0.1), rest, (0.10, 0.04, 0.04, 0.12), 1)}

    def face(self, skin):
        teeth, _ = grin(self.H, skin, 0.112, -0.212, -0.318, 0.0, 7)
        H, front = self.H, self.H.front(skin)
        made = teeth + self.eyes(skin) + H.lashes(front, self.lashes, 1.0)
        for s in (1, -1):  # brows like waves
            made.append(lock(H, vec(0, 0, 0), [(front(s * 0.040, 0.100) + 0.006, s * 0.040, 0.096, 0.018), (front(s * 0.110, 0.130) + 0.012, s * 0.110, 0.134, 0.032), (front(s * 0.190, 0.130) + 0.012, s * 0.190, 0.138, 0.026), (front(s * 0.225, 0.110) + 0.000, s * 0.262, 0.120, 0.003)], self.HAIR, "hair", 1.0, 0.6, (1, 0, 0.2)))
            for i, (drop, out_) in enumerate(((0.0, 0.0), (0.018, -0.05))):  # the moustache, its ends turned up
                made.append(lock(H, vec(0, 0, 0), [(0.395 - 0.01 * i, s * 0.012, -0.158 - drop, 0.020), (0.385, s * 0.075, -0.168 - drop, 0.034), (0.345, s * (0.150 + out_), -0.200 - drop, 0.032), (0.300, s * (0.230 + out_), -0.190 - drop, 0.024), (0.275, s * (0.300 + out_), -0.110 - drop, 0.003)], self.HAIR, "hair", 1.04 - 0.08 * i, 0.7, (1, 0, 0.3)))
        for line in ([(0.226, 0.012, 0.0035), (0.268, 0.034, 0.001)], [(0.228, -0.012, 0.0035), (0.272, -0.018, 0.001)]):
            made += H.line(front, line, "#2a7478", 0.5, 4, 0.001)
        made += H.line(front, [(0.0, -0.312, 0.016), (0.050, -0.300, 0.014), (0.095, -0.262, 0.004)], "#3f9a92", 0.9, 4, 0.0)
        return made

    def fins(self):
        out, H = [], self.H
        for s in (1, -1):
            root = vec(-0.02, s * 0.285, 0.0)
            tips = [root + vec(-0.10, s * 0.16, 0.34), root + vec(-0.17, s * 0.27, 0.17), root + vec(-0.18, s * 0.27, -0.02), root + vec(-0.12, s * 0.15, -0.17)]
            dips = [(a + b) / 2 * 0.80 + root * 0.20 for a, b in zip(tips[:-1], tips[1:])]
            edge = [tips[0], dips[0], tips[1], dips[1], tips[2], dips[2], tips[3]]
            v = [H.h(*(root + vec(0, 0, 0.10))), H.h(*(root - vec(0, 0, 0.09)))] + [H.h(*q) for q in edge]
            f = [(0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 7), (1, 7, 8)]
            tones = [rgb("#2c8a8c"), rgb("#349898"), rgb("#2c8a8c"), rgb("#3aa4a0"), rgb("#349898"), rgb("#2c8a8c"), rgb("#349898")]
            out.append(Piece("head", v, f, np.array(tones)))
            for i, q in enumerate(tips):
                a = root + vec(0, 0, 0.09 - 0.06 * i)
                out.append(strand("head", [(*H.h(*a), 0.0085), (*H.h(*((a + q) / 2 + vec(0.01, s * 0.01, 0))), 0.0065), (*H.h(*(q + (q - a) * 0.05)), 0.001)], [self.skin[1] * 0.9, self.skin[1], rgb("#b8f4e4")], 4, 0.9))
        return out

    def hat(self):
        """Three corners, a golden edge, and a nest on one side."""
        H, out = self.H, []
        navy, low = self.CLOTH[1] * 0.80, self.CLOTH[0] * 0.9
        mid_ = vec(-0.055, 0, 0.300)
        rows = [(0.00, 0.43, 0.37), (0.13, 0.42, 0.36), (0.22, 0.36, 0.31), (0.28, 0.22, 0.19), (0.30, 0.03, 0.03)]
        v, f, c, n = [], [], [], 12
        for z, rx, ry in rows:
            v += [H.h(mid_[0] - 0.12 * z + math.cos((i + 0.5) / n * math.tau) * rx, math.sin((i + 0.5) / n * math.tau) * ry, mid_[2] + z) for i in range(n)]
        for k in range(len(rows) - 1):
            for i in range(n):
                f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
                c.append(navy * (0.94 + 0.06 * (i % 2)))
        out.append(Piece("head", v, f, np.array(c)))
        def brim(u, t):
            a = u * math.tau
            corner = np.zeros_like(a)
            for deg in (-82, 82, 180):
                corner = np.maximum(corner, np.exp(-((np.degrees(np.arccos(np.clip(np.cos(a - math.radians(deg)), -1, 1))) / 34.0) ** 2)))
            far = 0.13 + 0.34 * corner
            high = 0.47 * (1 - corner) ** 1.2 + 0.05 * corner - 0.05 * np.exp(-((a - math.pi * 2 * (a > math.pi)) / 0.22) ** 2)
            x = mid_[0] + np.cos(a) * (0.425 + far * t ** 0.8)
            y = np.sin(a) * (0.365 + far * t ** 0.8)
            return np.stack([H.at[0] + H.S * x, H.at[1] + H.S * y, H.at[2] + H.S * (mid_[2] - 0.02 + high * t ** 1.3)], 1)
        out.append(cloth("head", brim, 40, (0, 0.35, 0.70, 0.91, 1), 0.012, low * 1.25, navy, GOLD * 0.95, True))
        out.append(hoop("head", H.h(mid_[0], 0, mid_[2] + 0.02), UP, 0.132, 0.010, 14, 4, LEATHER * 1.3, False, 1.6))
        rng = np.random.default_rng(3)
        nest = vec(*H.h(-0.04, -0.31, 0.600))  # rope and straw
        for i in range(7):
            out.append(hoop("head", nest + vec(*rng.uniform(-0.008, 0.008, 2), 0.011 * (i % 4)), unit(UP + vec(*rng.uniform(-0.25, 0.25, 2), 0)), 0.050 + 0.007 * (i % 3), 0.0085, 11, 4, mix(rgb("#8a6a40"), rgb("#d8b878"), rng.uniform()), False, 1.0, i * 0.3))
        for i in range(9):
            q = rng.uniform(0, math.tau)
            o = vec(math.cos(q), math.sin(q), rng.uniform(-0.5, 0.3))
            out.append(strand("head", [(*(nest + o * 0.040), 0.004), (*(nest + o * 0.092), 0.001)], [rgb("#a8824e"), rgb("#e0c488")], 4, 1.0))
        out.append(Piece("head", *rope([(*(nest + vec(0, 0, 0.0)), 0.046), (*(nest + vec(0, 0, 0.022)), 0.050)], 8)[:2], rgb("#8a6a40")))
        return out + gull("head", nest + vec(0, 0, 0.020), (0.72, 0.70, 0), 1.22)

    def outfit(self, solid, vest):
        navy, cream, gold = self.CLOTH[1] * 0.92, CREAM * 0.94, GOLD
        edge = lambda u: 0.030 * np.maximum(0, np.sin(u * 15.0))
        made = [self.gown("gown", 34, 326, 1.045, 0.300, 0.140, 0.034, 30, (0, 0.08, 0.25, 0.45, 0.65, 0.85, 0.96, 1), (navy, IVORY * 0.9, cream), 0.022, edge, 0.014, 0.035)]
        for s in (1, -1):  # cream facings with buttons, a wide collar
            rows = [(1.500, 0.078, 0.165), (1.440, 0.088, 0.172), (1.340, 0.098, 0.166), (1.220, 0.106, 0.160), (1.110, 0.112, 0.152)]
            made.append(self.facing(solid, s, rows, (cream, IVORY, cream * 1.05), 0.012))
            for z, y in ((1.400, 0.140), (1.310, 0.138), (1.220, 0.136), (1.135, 0.134)):
                x = float(solid.front(s * y, z, start=0.5)[0]) + 0.020
                made.append(button("belt", (x, s * y, z), (1, s * 0.3, 0.1), 0.0125, gold, 0.011, 6))
                made.append(strand("belt", [(x - 0.002, s * (y - 0.012), z, 0.005), (x - 0.004, s * (y - 0.036), z, 0.004)], [gold * 0.8, SHINE * 0.9], 4, 0.6, (1, 0, 0)))
            made.append(strand("belt", [(-0.050, s * 0.100, 1.560, 0.018), (0.030, s * 0.130, 1.552, 0.044), (0.095, s * 0.130, 1.505, 0.048), (0.150, s * 0.122, 1.430, 0.030), (0.172, s * 0.110, 1.390, 0.002)], [cream * 0.9, cream, cream * 1.04], 4, 0.26, (0.7, s * 0.35, 0.7)))
            p, o = self.at(s * 62, 0.800, 0.072)
            made += pouch("gown", p, o, 0.066, 0.046, 0.016, navy * 0.92, navy * 1.08, gold)
            for z, far in ((0.93, 0.056), (0.80, 0.070), (0.67, 0.090), (0.54, 0.112)):
                p, o = self.at(s * 40, z, far)
                made.append(button("gown", p, o, 0.0125, gold, 0.012, 6))
        made.append(self.stand(0.086, 0.060, (cream * 0.95, navy, cream), 60, 0.030, 1.475))
        # buttons of the vest, the strap across it
        for i in range(4):
            for s in (1, -1):
                z = 1.110 + 0.082 * i
                made.append(button("belt", (float(vest.front(s * 0.040, z, start=0.5)[0]), s * 0.040, z), (1, 0, 0), 0.0100, gold * 0.9, 0.009, 6))
        line = []
        for t in np.linspace(0, 1, 9):
            y, z = -0.110 + 0.250 * t, 1.470 - 0.400 * t
            line.append((float(vest.front(y, z, start=0.5)[0]) + 0.010, y, z, 0.030))
        made.append(strand("belt", line, [LEATHER * 1.4, TAN * 0.85, LEATHER * 1.5], 4, 0.25, (1, 0, 0.1)))
        m = vec(*line[5][:3]) + vec(0.012, 0, 0)
        made += buckle("belt", m, (1, 0, 0.1), unit((0, 0.25, -0.40)), 0.032, gold, 0.006)
        # a wide sash under the belt, its ends hang at the right
        sash = rgb("#d8cba8")
        made.append(self.strap(lambda a: 1.062 + 0.006 * np.sin(a * 3), 0.040, 0.014, 0.046, sash, sash * 0.8))
        made.append(self.strap(lambda a: 1.010 + 0.0 * a, 0.030, 0.026, 0.050, LEATHER * 1.5, LEATHER * 1.9))
        p, o = self.at(0, 1.010, 0.040)
        made += buckle("belt", p, o, UP, 0.042, gold, 0.009)
        for i, (deg, long) in enumerate(((-22, 0.36), (-31, 0.42), (-39, 0.33))):
            p, o = self.at(deg, 1.050, 0.046)
            pts = [(*p, 0.026), (*(p + o * 0.034 - UP * long * 0.35), 0.040), (*(p + o * 0.040 - UP * long * 0.75), 0.043), (*(p + o * 0.044 - UP * long), 0.040)]
            made.append(strand("belt", pts, [sash * 0.9, sash * (1.0 + 0.05 * i), sash * 0.92], 4, 0.22, tuple(o)))
            side = np.cross(UP, o)
            for k in range(5):
                q = p + o * 0.044 - UP * (long - 0.004) + side * (k - 2) * 0.015
                made.append(strand("belt", [(*q, 0.0055), (*(q - UP * 0.040), 0.003)], [sash * 0.8, sash], 4, 0.8))
            for k in (0.55, 0.85):
                q = p + o * (0.046 + 0.004 * i) - UP * long * k
                made.append(Piece("belt", [q + side * 0.028 + o * 0.006, q + UP * 0.022 + o * 0.007, q - side * 0.028 + o * 0.006, q - UP * 0.022 + o * 0.007], [(0, 1, 2, 3)], rgb("#9a8a6a")))
        return made

    def pearls(self):
        """Braids in the beard with pearls and shells."""
        out, H = [], self.H
        for y, z, long, x in ((0.0, -0.64, 0.42, 0.33), (0.150, -0.54, 0.32, 0.26), (-0.150, -0.54, 0.30, 0.26), (0.245, -0.36, 0.28, 0.14), (-0.245, -0.36, 0.30, 0.14)):
            n = 6
            for i in range(n):  # a plait: fat knots one under another
                t = i / n
                a, b = vec(x + 0.05 * t, y, z + 0.16 - long * t), vec(x + 0.05 * t + 0.01, y * 0.97, z + 0.16 - long * (t + 1.35 / n))
                out.append(lock(H, vec(0, 0, -0.2), [(*a, 0.022), (*((a + b) / 2 + vec(0.014, 0.014 * (-1) ** i, 0)), 0.046 - 0.012 * t), (*b, 0.012)], self.HAIR, "hair", 1.0 - 0.10 * (i % 2), 0.9))
            e = vec(*H.h(x + 0.060, y * 0.97, z + 0.15 - long))
            out.append(hoop("head", e, UP, 0.010, 0.006, 7, 4, GOLD, False, 1.5))
            if y:
                out.append(stone("head", e - UP * 0.018, (0.011, 0.011, 0.011), rgb("#fbf0ea"), 5, None, False, 0.02))
                continue
            for s in (-1, 0, 1):
                out.append(strand("head", [(*(e - UP * 0.006), 0.004), (*(e + vec(0.004, s * 0.011, -0.030)), 0.008), (*(e + vec(0.004, s * 0.014, -0.040)), 0.002)], [rgb("#e0a890"), rgb("#fff0e0")], 4, 0.6))
        for y, z, tone in ((0.085, -0.50, "#ffd070"), (-0.090, -0.47, "#fbf0ea"), (0.19, -0.44, "#fbf0ea"), (-0.20, -0.45, "#ffd070")):
            out.append(stone("head", H.h(0.335 - abs(y) * 0.35, y, z), (0.012, 0.012, 0.012), rgb(tone), 6, None, False, 0.02))
        return out

    def parts(self):
        gap = lambda z: 0.082 + 0.06 * np.maximum(0, 1.25 - z)
        skin, vest, coat, solid = self.head(), self.shirt(0.010, 1.44), self.jacket("coat", 0.026, 0.60, (0.082, 0.078, 0.070), gap, 0.088), self.jacket("solid", 0.026, 0.60, (0.082, 0.078, 0.070), None, 0.088)
        for s in (1, -1):  # cheeks of somebody who laughs a lot, a big nose
            skin.add(self.H.ball((0.235, s * 0.150, -0.105), (0.085, 0.080, 0.062)), 0.03)
        skin.add(self.H.ball((0.395, 0, -0.110), (0.050, 0.050, 0.044)), 0.016)
        face = self.face(skin)
        boots = Shape("boots", step=0.0036)
        for y in (1, -1):
            boot(boots, y * 0.118, 1.12, 0.400, 0.078)
        legs = self.legs_to(0.34, 0.018)
        legs.add(loft([(0.84, 0.140, 0.170, 0.0), (0.96, 0.160, 0.195, 0.010), (1.02, 0.160, 0.195, 0.015)]), 0.03)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (vest, 420, True), (coat, 1300, False), (legs, 520, True), (boots, 800, True), (self.limbs(0.50, 1.15, 0.040), 1900, False)]
        made = face + self.fins() + self.hat() + self.beard(self.HAIR, 0.60, 2, 2, 0.066, 0.08, 0.02) + self.pearls() + self.outfit(solid, vest)
        rng, front = np.random.default_rng(7), self.H.front(skin)
        for s in (1, -1):  # right under the lip, over the chin
            for i in range(4):
                y = 0.018 + 0.040 * i
                z = -0.345 + 0.018 * i
                made.append(lock(self.H, vec(0, 0, -0.1), [(front(s * y, z) - 0.006, s * y, z, 0.022), (front(s * y, z) + 0.030, s * y * 1.15, z - 0.070, 0.040), (front(s * y, z) + 0.030, s * y * 1.3, z - 0.170, 0.038), (front(s * y, z), s * y * 1.2, z - 0.290, 0.004)], self.HAIR, "hair", 0.92 + 0.07 * (i % 2), 0.6, (1, 0, 0)))
        for i in range(23):  # long hair under the hat
            a = 60 + i * 10.9
            j = rng.uniform(-1, 1, 3)
            made.append(self.falling([(a, 0.300, 0.98, 0.066), (a + 8 * j[0], 0.10 + 0.06 * j[1], 1.08 + 0.05 * (i % 2), 0.084), (a - 7 * j[2], -0.10 + 0.07 * j[0], 1.04 + 0.07 * ((i * 2) % 3) / 2, 0.078), (a + 9 * j[1], -0.27 + 0.06 * j[2], 1.10 + 0.05 * (i % 2), 0.062), (a - 9 * j[0], -0.40 + 0.06 * j[1], 1.16, 0.040), (a + 14 * j[2], -0.54 + 0.10 * j[0], 1.34, 0.003)], self.HAIR, 0.84 + 0.07 * (i % 3)))
        for name in ("l", "r"):
            made.append(self.cuff(name, 0.66, 0.16, 0.076, 0.100, CREAM * 0.93, IVORY * 0.9))
            a, e, w = self.arms[name]
            d = unit(w - e)
            s = 1 if name == "l" else -1
            _, b, n = frame(d, (0.9, s * 0.8, 0.3))
            for q in (-0.6, 0.2, 1.0):
                o = unit(n * math.cos(q) + b * math.sin(q))
                made.append(button("fore_" + name, e + (w - e) * 0.40 + o * 0.086, o, 0.0125, GOLD, 0.012, 6))
            v, f, _ = rope([(*(e + (w - e) * 0.60), 0.060), (*(e + (w - e) * 0.74), 0.056), (*(e + (w - e) * 0.79), 0.050), (*(e + (w - e) * 0.78), 0.036)], 9)
            made.append(Piece("fore_" + name, v, f, CREAM * 1.02))
        for s in (1, -1):
            made.append(self.boot_top(s, 0.118, 0.285, 0.435, 0.092, mix(*self.BOOT, 0.75), self.BOOT[0], 0.014))
        made += gull("bird", (-0.030, 0.232, 1.532), (0.94, 0.30, 0), 1.25)
        return shapes, made, lambda near: [], []

    def skin_colour(self, part, p, n, blush="#3aa898", lid="#1a5258"):
        return super().skin_colour(part, p, n, blush, lid)


class Mruk(Rival):
    """A mountain in a fur coat. He has said three words this year, and one of them was „Hm."."""
    SIZE = 1.12
    SKIN = (rgb("#544a40"), rgb("#b8a892"))
    FUR = [rgb("#26252a"), rgb("#46444a"), rgb("#7a767a")]
    CLOTH = (rgb("#2a282c"), rgb("#4e4b50"))
    VEST, TROUSERS = (rgb("#2c2420"), rgb("#5a4c42")), (rgb("#2e2620"), rgb("#5e5044"))
    BOOT = (rgb("#3a3028"), rgb("#80705e"))
    HAIR = [rgb("#5c5850"), rgb("#8c867c"), rgb("#b8b2a6")]
    iris = ("#2a2018", "#a88a50")
    still = True

    def __init__(self):
        super().__init__(False)
        self.H = Head(0.330, (0.060, 0, 1.715))
        self.H.set_eyes((0.222, 0.128, -0.004), 0.088, 0.018, 0.018, -0.006)
        self.torso = [(0.82, 0.190, 0.262, 0.0), (0.95, 0.196, 0.268, 0.004), (1.08, 0.198, 0.280, 0.006), (1.24, 0.214, 0.322, 0.010), (1.38, 0.196, 0.345, 0.002), (1.48, 0.140, 0.290, -0.010), (1.545, 0.090, 0.150, -0.014)]
        self.up, self.wide, self.skin, self.neck = 0.020, 0.380, self.SKIN, 0.092
        self.waist, self.sleeve, self.palm, self.low_skin = 1.020, 0.10, 1.45, 1.30
        self.arms = {"l": (vec(0.010, 0.385, 1.385), vec(0.175, 0.455, 1.120), vec(0.368, -0.035, 1.215)), "r": (vec(0.010, -0.385, 1.385), vec(0.175, -0.455, 1.120), vec(0.285, 0.090, 1.110))}

    def crossed(self):
        s = Shape("arms", step=0.0030)
        for name, (a, e, w) in self.arms.items():
            s.add(tube([(*a, 0.128), (*(a + (e - a) * 0.45), 0.134), (*(a + (e - a) * 0.8), 0.108), (*e, 0.098)], 5), 0.01)
            m = e + (w - e) * 0.30
            s.add(tube([(*e, 0.096), (*(m + vec(0.02, 0, 0)), 0.102), (*(e + (w - e) * 0.72), 0.072), (*w, 0.052)], 5), 0.02)
        curl = ((0.20, 0.34, 0.24), (0.22, 0.36, 0.24), (0.24, 0.38, 0.26), (0.28, 0.40, 0.3))
        hand(s, self.arms["l"][2], unit((-0.14, -1, 0.10)), (-1, 0.14, -0.1), curl, (0.16, 0.05, 0.05, 0.16), 1, self.palm)
        hand(s, self.arms["r"][2], unit((-0.10, 1, 0.16)), (-1, -0.1, 0.0), curl, (0.10, 0.04, 0.04, 0.10), 1, self.palm)
        return s

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = self.eyes(skin) + H.lashes(front, "#2a221e", 1.25)
        for s, lift in ((1, 0.0), (-1, 0.050)):  # one eyebrow has an opinion
            pts = [(s * y, z + lift * k, r) for y, z, r, k in ((0.030, 0.052, 0.022, 0.1), (0.085, 0.070, 0.034, 0.5), (0.165, 0.096, 0.032, 1.0), (0.240, 0.078, 0.006, 0.9))]
            made += H.line(front, pts, "#4a443e", 0.8, 5, 0.006, "eyes", False)
        made += H.line(front, [(0.0, -0.226, 0.006), (0.060, -0.230, 0.007), (0.118, -0.248, 0.003)], "#2c231e", 0.6, 4, 0.004)
        made += H.line(front, [(0.0, -0.252, 0.018), (0.050, -0.254, 0.015), (0.092, -0.254, 0.003)], "#84705f", 0.9, 4, 0.0)
        for line in ([(0.0, 0.215, 0.006), (0.10, 0.225, 0.005), (0.17, 0.205, 0.001)], [(0.0, 0.275, 0.005), (0.09, 0.286, 0.004), (0.14, 0.275, 0.001)], [(0.020, 0.060, 0.007), (0.026, 0.120, 0.002)], [(0.085, -0.105, 0.007), (0.135, -0.165, 0.006), (0.150, -0.215, 0.001)], [(0.060, -0.085, 0.006), (0.120, -0.110, 0.002)]):
            made += H.line(front, line, "#6a5c4e", 0.5, 4, 0.000)
        return made

    def furs(self, coat):
        """Fur in rows from the shoulders, pebbles and moss between it."""
        out, rng = [], np.random.default_rng(11)
        for s in (1, -1):
            for row, (q, count, long, fat) in enumerate(((28, 12, 0.150, 0.046), (52, 14, 0.160, 0.050), (78, 15, 0.170, 0.050), (100, 15, 0.170, 0.046))):
                for i in range(count):
                    a = (i + 0.5 * (row % 2)) / count * math.tau + rng.uniform(-0.1, 0.1)
                    # around an axis that leans out of the shoulder
                    ax = unit((0.05, s * 0.60, 0.80))
                    b = unit(np.cross(ax, vec(1, 0, 0)))
                    c = np.cross(ax, b)
                    e = b * math.cos(a) + c * math.sin(a)
                    o = ax * math.cos(math.radians(q)) + e * math.sin(math.radians(q))
                    p = vec(-0.005, s * 0.315, 1.425) + o * vec(0.20, 0.20, 0.15)
                    if p[1] * s < 0.13 or (p[0] > 0.06 and p[1] * s < 0.19):
                        continue
                    way = unit(e * 0.8 - UP * 0.6 + o * 0.1)
                    out.append(coat_of("coat", coat, p, way, long * rng.uniform(0.85, 1.2), fat, self.FUR, rng.uniform(0.82, 1.2), 0.30))
        for i in range(26):  # the back
            p = vec(-0.25, rng.uniform(-0.24, 0.24), 1.40 - 0.30 * (i / 26))
            out.append(coat_of("coat", coat, p, (-0.1, 0, -1), 0.17, 0.055, self.FUR, rng.uniform(0.8, 1.15), 0.22))
        for s in (1, -1):  # the collar: thick along both edges of the front
            for i in range(9):
                t = i / 8
                p = vec(0.10 + 0.14 * min(1, t * 1.6), s * (0.135 + 0.055 * t), 1.545 - 0.40 * t)
                for k in (0, 1):
                    out.append(coat_of("coat", coat, p + vec(0, s * 0.045 * k, 0), (0.25, s * (0.9 - 0.5 * t), -0.5 - 0.5 * t), 0.125, 0.044, self.FUR, rng.uniform(0.9, 1.25), 0.35))
            for i in range(6):
                p = vec(-0.02 - 0.03 * i, s * (0.125 - 0.018 * i), 1.565 - 0.004 * i)
                out.append(coat_of("coat", coat, p, (-0.5, s * 0.5, -0.55), 0.11, 0.046, self.FUR, rng.uniform(0.9, 1.2), 0.25))
            rocks = []
            for i, (x, y, z, r) in enumerate(((0.03, 0.30, 1.62, 0.052), (0.12, 0.25, 1.57, 0.030), (-0.07, 0.38, 1.60, 0.036), (0.13, 0.36, 1.54, 0.034), (0.17, 0.30, 1.47, 0.026), (0.07, 0.44, 1.52, 0.030), (-0.10, 0.27, 1.60, 0.034))):
                p, n = seat(coat, (x, s * y, z))
                side = unit(np.cross(n, vec(0.2, 1, 0.1)))
                rocks.append(Rock("coat", p + n * (0.020 + r * 0.25), (r, r * 0.82, r * 0.50), 60 + i + (20 if s > 0 else 0), 1.7, [side, np.cross(n, side), n]))
                for k in range(3):
                    q = p + side * rng.uniform(-1, 1) * r * 1.5 + np.cross(n, side) * rng.uniform(-1, 1) * r * 1.5 + n * 0.026
                    out.append(stone("coat", q, (0.030, 0.026, 0.014), MOSS * rng.uniform(0.75, 1.2), 90 + i * 3 + k, (side, np.cross(n, side), n), False, 0.25))
            out = [q for q in out if np.asarray(q.v)[:, 2].max() < 1.66]  # no tuft stands up into his cheek
            out += hew(rocks, rgb("#4e4a4a"), rgb("#9c968c"), 0.005)
        return out

    def outfit(self):
        brown, back, edge = rgb("#4e4238"), rgb("#2a221e"), rgb("#6e5e4e")
        made = [self.gown("gown", 0, 360, 1.000, 0.500, 0.030, 0.018, 34, (0, 0.2, 0.5, 0.8, 0.95, 1), (brown, back, edge), 0.018, lambda u: 0.022 * np.maximum(0, np.sin(u * 50)))]
        skirt = self.gown("gown", 30, 330, 1.010, 0.400, 0.085, 0.036, 30, (0, 0.2, 0.5, 0.8, 1), (self.FUR[1], self.FUR[0], self.FUR[1]), 0.020)
        made.append(skirt)
        rng = np.random.default_rng(5)
        for row in range(6):  # fur hangs over it in rows
            z = 0.965 - 0.098 * row
            n = 25
            for i in range(n):
                deg = 30 + 300 * (i + 0.5 * (row % 2) + 0.25) / n + rng.uniform(-2, 2)
                fall = (1.010 - z) / 0.61
                p, o = self.at(deg, z, 0.040 + 0.085 * fall)
                way = unit(-UP + o * 0.16 + np.cross(UP, o) * rng.uniform(-0.18, 0.18))
                made.append(strand("gown", [(*(p - o * 0.012), 0.034), (*(p + way * 0.060 + o * 0.012), 0.050), (*(p + way * 0.120 + o * 0.010), 0.030), (*(p + way * (0.175 + 0.03 * rng.uniform(-1, 1)) + o * 0.022), 0.001)], self.FUR, 4, 0.42, tuple(o), rng.uniform(0.82, 1.22)))
        made.append(self.strap(lambda a: 1.005 + 0.0 * a, 0.048, 0.046, 0.058, LEATHER * 1.35, LEATHER * 1.8))
        p, o = self.at(8, 1.005, 0.056)
        made += buckle("belt", p, o, UP, 0.056, GOLD * 0.95, 0.011)
        for deg in (-34, -22, 30, 42):
            p, o = self.at(deg, 1.005, 0.056)
            made.append(button("belt", p, o, 0.0085, GOLD * 0.8, 0.008, 5))
        made.append(self.strap(lambda a: 0.915 - 0.050 * np.sin(a + 0.7), 0.018, 0.064, 0.085, TAN * 0.62, LEATHER * 1.3))
        p, o = self.at(40, 0.800, 0.115)  # a bag on a string
        made.append(Piece("belt", *rope([(*(p + UP * 0.075), 0.022), (*(p + UP * 0.050), 0.013), (*(p + UP * 0.020), 0.036), (*(p - UP * 0.025), 0.047), (*(p - UP * 0.050), 0.030)], 7)[:2], rgb("#8a7252")))
        made.append(hoop("belt", p + UP * 0.050, UP, 0.016, 0.006, 7, 4, TAN))
        for s in (1, -1):  # lacing of the shirt
            for i in range(3):
                z = 1.330 + 0.045 * i
                x = lambda y: float(self.shirt_.front(y, z, start=0.5)[0]) + 0.006
                made.append(strand("belt", [(x(s * 0.045), s * 0.045, z, 0.005), (x(0), 0, z + 0.014, 0.005), (x(-s * 0.040), -s * 0.040, z + 0.028, 0.005)], [TAN, TAN * 0.8], 4, 0.8))
        return made

    def parts(self):
        H, skin = self.H, self.head()
        skin.add(H.ball((0.215, 0, 0.085), (0.120, 0.205, 0.050)), 0.03)  # a brow like a ledge
        skin.add(H.ball((0.385, 0, -0.105), (0.058, 0.070, 0.050)), 0.018)
        for s in (1, -1):
            skin.add(H.ball((0.120, s * 0.170, -0.330), (0.120, 0.090, 0.100)), 0.04)
            skin.add(H.ball((0.10, s * 0.30, -0.56), (0.2, 0.22, 0.14)), 0.05)
        skin.add(ball((0.060, 0, 1.43), (0.150, 0.170, 0.100)), 0.04)
        self.shirt_ = vest = self.shirt(0.008, 1.330)
        coat = Shape("coat", step=0.0060)
        coat.add(loft(self.torso, 0.030))
        for s in (1, -1):
            coat.add(ball((-0.005, s * 0.315, 1.425), (0.190, 0.190, 0.145)), 0.05)
            coat.add(tube([(0.085, s * 0.165, 1.520, 0.060), (0.190, s * 0.195, 1.390, 0.055), (0.235, s * 0.205, 1.200, 0.040)], 4), 0.03)
        coat.add(tube([(0.04, 0.130, 1.545, 0.055), (-0.085, 0.080, 1.560, 0.062), (-0.085, -0.080, 1.560, 0.062), (0.04, -0.130, 1.545, 0.055)], 5), 0.03)
        def front(p):
            return np.maximum(np.abs(p[:, 1]) - 0.120 - 0.10 * np.maximum(0, 1.35 - p[:, 2]), 0.02 - p[:, 0]) * 0.8
        coat.cut((front, vec(0, -0.3, 0.7), vec(0.5, 0.3, 1.85)), 0.0)
        coat.cut(tube([(-0.004, 0, 1.44, 0.095), (0.010, 0, 1.70, 0.110)], 1), 0.0)
        arms, face = self.crossed(), self.face(skin)
        boots = Shape("boots", step=0.0040)
        for y in (1, -1):
            boot(boots, y * 0.165, 1.50, 0.330, 0.104)
        legs = Shape("trousers", step=0.005)
        for y in (1, -1):
            legs.add(tube([(0.0, y * 0.145, 0.80, 0.130), (0.01, y * 0.160, 0.52, 0.118), (0.0, y * 0.165, 0.32, 0.100)], 4))
        shapes = [(skin, 2100, True), (vest, 420, True), (coat, 900, True), (legs, 300, True), (boots, 820, True), (arms, 2600, False)]
        made = face + self.furs(coat) + self.outfit() + self.beard(self.HAIR, 0.30, 3, 3, 0.066, 0.20, 0.050)
        rng = np.random.default_rng(9)
        for s in (1, -1):  # around the mouth
            for i in range(4):
                y = 0.02 + 0.036 * i
                x = H.front(skin)(s * y, -0.175) + 0.004
                made.append(lock(H, vec(0, 0, 0), [(x, s * y, -0.165 - 0.006 * i, 0.016), (x + 0.008, s * (y + 0.028), -0.196 - 0.014 * i, 0.027), (x - 0.02, s * (y + 0.050), -0.250 - 0.022 * i, 0.003)], self.HAIR, "hair", 0.9 + 0.08 * (i % 2), 0.6, (1, 0, 0)))
        for x, y, z, r in ((0.02, 0.10, 0.52, 0.030), (-0.06, 0.20, 0.47, 0.036), (0.10, 0.17, 0.43, 0.018), (-0.20, 0.14, 0.50, 0.040), (-0.12, 0.02, 0.56, 0.024), (-0.32, -0.16, 0.38, 0.036), (-0.24, -0.06, 0.50, 0.022), (0.06, -0.20, 0.42, 0.016)):
            made.append(self.patch("head", skin, H.h(x, y, z), r, MOSS * rng.uniform(0.8, 1.15), int(rng.integers(99)), 0.30))
        for i, p in enumerate(((0.15, 0.50, 1.28), (0.17, 0.52, 1.20), (0.30, 0.36, 1.25), (0.24, -0.47, 1.24), (0.12, -0.53, 1.30), (0.27, -0.50, 1.16), (0.33, -0.36, 1.03), (0.36, 0.30, 1.06))):
            for k in range(2):
                made.append(self.patch("arms", arms, vec(*p) + vec(*rng.uniform(-0.025, 0.025, 3)), 0.030 - 0.010 * k, MOSS * rng.uniform(0.75, 1.2), 40 + i * 2 + k, 0.32))
        for name in ("l", "r"):  # wraps of leather with a fur edge
            a, e, w = self.arms[name]
            d = unit(w - e)
            p = e + (w - e) * 0.56
            q = e + (w - e) * 0.93
            made.append(Piece("fore_" + name, *rope([(*(p - d * 0.002), 0.070), (*p, 0.093), (*((p + q) / 2), 0.083), (*q, 0.068), (*(q + d * 0.002), 0.05)], 10)[:2], LEATHER * 1.45))
            for i in range(3):
                m = p + (q - p) * (0.18 + 0.32 * i)
                made.append(hoop("fore_" + name, m, unit(d + vec(0, 0.0, 0.35 * (-1) ** i)), 0.088 - 0.009 * i, 0.007, 10, 4, TAN * 0.85, False, 1.6))
            for i in range(13):
                o = vec(*frame(d, (0, 0, 1))[1]) * math.cos(i / 13 * math.tau) + vec(*frame(d, (0, 0, 1))[2]) * math.sin(i / 13 * math.tau)
                made.append(strand("fore_" + name, [(*(p + d * 0.018 + o * 0.082), 0.022), (*(p - d * 0.012 + o * 0.102), 0.024), (*(p - d * 0.055 + o * 0.112), 0.001)], self.FUR, 4, 0.5, tuple(o), 1.0 + 0.15 * (i % 2)))
        for s in (1, -1):
            part = "shin_" + ("l" if s > 0 else "r")
            for i in range(18):  # fur at the top of the boots
                q = i / 18 * math.tau
                o = vec(math.cos(q), math.sin(q), 0)
                c = vec(-0.004, s * 0.165, 0.395)
                made.append(strand(part, [(*(c + o * 0.090), 0.030), (*(c + o * 0.130 - UP * 0.030), 0.034), (*(c + o * 0.142 - UP * (0.110 + 0.02 * (i % 3))), 0.001)], [rgb("#4e483e"), rgb("#857b6a"), rgb("#aaa08c")], 4, 0.5, tuple(o), 0.9 + 0.1 * (i % 3)))
            for i in range(4):
                made.append(hoop(part, (-0.004 + 0.010 * (i < 1), s * 0.165, 0.150 + 0.050 * i), unit((0.30 * (-1) ** i, 0, 1)), 0.104, 0.008, 11, 4, TAN * 0.78, False, 1.6))
            made.append(hoop(part, (0.115, s * 0.172, 0.090), unit((1, 0, 0.35)), 0.082, 0.008, 10, 4, TAN * 0.7, False, 1.6))
        return shapes, made, lambda near: [], []

    def skin_colour(self, part, p, n, blush="#8a6a58", lid="#3e342c"):
        c = super().skin_colour(part, p, n, blush, lid)
        rng = np.random.default_rng(21)  # the grain of stone
        return c * rng.uniform(0.90, 1.08, (len(p), 1)).astype(F)

    def unseen(self, part, p):
        if part == "skin":  # he has no hair to hide anything
            return p[:, 2] < self.low_skin
        if part == "arms":
            return (p[:, 2] > 1.42) | (p[:, 0] < -0.10)
        if part == "trousers":
            return (p[:, 2] < 0.28) | (p[:, 2] > 0.85)
        return super().unseen(part, p)


class Pyl(Rival):
    """A scholar of everything. His theory is right; the world made a mistake."""
    SIZE = 1.10
    HELD = {"book": ("arms",)}
    SKIN = (rgb("#665a94"), rgb("#c2b8ea"))
    CLOTH = (rgb("#281a3c"), rgb("#5e4480"))
    VEST, TROUSERS = (rgb("#4a1830"), rgb("#8c3a58")), (rgb("#1e1828"), rgb("#443a54"))
    BOOT = (rgb("#2a1a14"), rgb("#6a4632"))
    HAIR = [rgb("#77758c"), rgb("#bab8c8"), rgb("#f2f0fa")]
    iris = ("#5a1a9a", "#d070ff")

    def __init__(self):
        super().__init__(False)
        self.H = Head(0.332, (0.040, 0, 1.768))
        self.H.set_eyes((0.222, 0.128, 0.004), 0.098, 0.052, 0.042, 0.004)
        self.torso = [(0.90, 0.096, 0.126, -0.006), (1.00, 0.090, 0.120, -0.002), (1.13, 0.088, 0.120, 0.002), (1.30, 0.106, 0.158, 0.008), (1.43, 0.104, 0.182, 0.002), (1.52, 0.080, 0.162, -0.010), (1.58, 0.058, 0.094, -0.014)]
        self.up, self.wide, self.skin, self.neck = 0.080, 0.208, self.SKIN, 0.046
        self.waist, self.sleeve, self.palm, self.low_skin = 1.095, 0.060, 1.16, 1.36
        w = self.wide
        self.arms = {"l": (vec(-0.004, w, 1.480), vec(-0.020, w + 0.120, 1.235), vec(0.170, w + 0.045, 1.085)),
                     "r": (vec(-0.004, -w, 1.480), vec(0.010, -w - 0.150, 1.260), vec(0.125, -w - 0.175, 1.480))}
        self.open = {"l": ((0.35, -1, 0.02), (-0.05, 0.05, 1), ((0.05, 0.10, 0.08), (0.06, 0.10, 0.08), (0.08, 0.12, 0.08), (0.10, 0.14, 0.10)), (0.14, 0.05, 0.05, 0.16), -1),
                     "r": ((0.10, 0.05, 1), (0.85, 0.35, -0.05), ((0.03, 0.06, 0.04), CURLED, CURLED, CURLED), (0.10, 0.02, 0.02, 0.02), 1)}

    def face(self, skin):
        teeth, _ = grin(self.H, skin, 0.100, -0.212, -0.262, 0.010, 7)
        H, front = self.H, self.H.front(skin)
        made = teeth + self.eyes(skin) + H.lashes(front, "#2a1c44", 1.0)
        for s in (1, -1):
            made.append(lock(H, vec(0, 0, 0), [(front(s * 0.04, 0.12) + 0.006, s * 0.040, 0.118 + 0.02 * (s < 0), 0.014), (front(s * 0.11, 0.15) + 0.010, s * 0.110, 0.168 + 0.02 * (s < 0), 0.024), (front(s * 0.19, 0.15) + 0.010, s * 0.195, 0.182, 0.018), (0.21, s * 0.275, 0.215, 0.002)], self.HAIR, "hair", 0.95, 0.6, (1, 0, 0.2)))
        made += self.smile(skin, front, "#7a5aa0", 0.104, -0.236)
        for line in ([(0.226, 0.030, 0.0035), (0.262, 0.046, 0.001)], [(0.228, 0.004, 0.0035), (0.266, -0.002, 0.001)], [(0.0, 0.235, 0.004), (0.10, 0.245, 0.001)], [(0.095, -0.115, 0.005), (0.135, -0.175, 0.005), (0.142, -0.215, 0.001)]):
            made += H.line(front, line, "#8478b4", 0.5, 4, 0.000)
        # glasses that slid down
        for s in (1, -1):
            c = vec(*H.h(0.386, s * 0.112, -0.098))
            made.append(hoop("eyes", c, (1, s * 0.16, 0.22), 0.029, 0.0036, 12, 4, GOLD))
            a = c + vec(-0.006, s * 0.029, 0.004)
            made.append(Piece("eyes", *rope([(*a, 0.0030), (*H.h(0.16, s * 0.300, -0.02), 0.0028), (*H.h(-0.06, s * 0.335, 0.03), 0.0028)], 4)[:2], GOLD))
        made.append(Piece("eyes", *rope([(*H.h(0.395, 0.030, -0.085), 0.003), (*H.h(0.425, 0, -0.068), 0.0032), (*H.h(0.395, -0.030, -0.085), 0.003)], 4)[:2], GOLD))
        return made

    def wild(self):
        """Hair after a small explosion."""
        out, rng, c = [], np.random.default_rng(14), vec(-0.092, 0, 0.12)
        for row, (h, n, long) in enumerate(((0.50, 6, 0.34), (0.42, 11, 0.36), (0.28, 13, 0.36), (0.12, 12, 0.34), (-0.05, 11, 0.30), (-0.20, 9, 0.24))):
            for i in range(n):
                a = (i + 0.5 * (row % 2)) / n * 360
                front = math.cos(math.radians(a))
                if (row >= 2 and front > 0.42) or (row == 1 and front > 0.80):
                    continue
                j = rng.uniform(-1, 1, 4)
                root = vec(*self.on(a, h, 0.97))
                o = unit(root - c)
                far = long * (1 + 0.30 * j[0])
                way = unit(o * vec(0.9, 1, 0.8) + vec(-0.28, 0, 0.50 - 0.16 * row) + 0.20 * vec(j[1], j[2], j[3]))
                turn = unit(np.cross(way, o + vec(0.1, 0.2, 0.3)) * (1 if j[1] > 0 else -1) + UP * 0.5) * far * 0.34  # every lock bends its own way
                pts = [(*root, 0.070), (*(root + way * far * 0.26), 0.112), (*(root + way * far * 0.58 + turn * 0.25), 0.098), (*(root + way * far * 0.84 + turn * 0.75), 0.056), (*(root + way * far * 0.96 + turn * 1.45), 0.003)]
                out.append(lock(self.H, c, pts, self.HAIR, "hair", 0.86 + 0.07 * ((i * 3 + row) % 4), 0.50, tuple(o)))
        for s in (1, -1):  # combed at least once, years ago
            for i in range(4):
                y = s * (0.035 + 0.070 * i)
                j = rng.uniform(-1, 1, 2)
                out.append(lock(self.H, c, [(0.165 - 0.035 * i, y * 0.9, 0.420 - 0.022 * i, 0.050), (0.170 - 0.03 * i, y * 1.15, 0.540 - 0.02 * i, 0.088), (0.060, y * 1.45, 0.660 + 0.04 * j[1], 0.078), (-0.070 + 0.06 * j[0], y * 1.8 + 0.03, 0.735 + 0.05 * j[0], 0.045), (-0.16 + 0.08 * j[0], y * 2.1 + 0.05 * j[1], 0.72 + 0.07 * j[0], 0.003)], self.HAIR, "hair", 0.95 + 0.05 * (i % 2), 0.55))
            out.append(ear("head", self.H.h(-0.02, s * 0.285, -0.02), self.H.h(-0.14, s * 0.48, 0.20), (1, s * 0.25, 0.1), 0.030, self.skin[1] * 0.95, self.skin[0] * 1.1))
        return out

    def outfit(self, solid, vest):
        violet, inner, edge = self.CLOTH[1] * 0.92, self.CLOTH[0] * 0.8, rgb("#7a5c9c")
        torn = lambda u: 0.030 * np.maximum(0, np.sin(u * 31.0)) + 0.050 * np.maximum(0, np.sin(u * 12.0 + 2.0)) ** 5
        made = [self.gown("gown", 27, 333, 1.100, 0.285, 0.130, 0.024, 30, (0, 0.1, 0.3, 0.5, 0.7, 0.86, 0.96, 1), (violet, inner, edge), 0.020, torn, 0.012, 0.02)]
        low = made[0]
        mid_ = np.array([low.v[list(k)].mean(0) for k in low.f])
        dust = smooth(0.52, 0.30, mid_[:, 2])[:, None] * np.random.default_rng(4).uniform(0.3, 0.9, (len(low.f), 1))
        low.c = mix(np.array(low.c), rgb("#8f8272"), dust * 0.75).astype(F)
        for s in (1, -1):
            rows = [(1.520, 0.060, 0.098), (1.455, 0.064, 0.140), (1.385, 0.062, 0.118), (1.290, 0.056, 0.082), (1.215, 0.052, 0.060)]
            made.append(self.facing(solid, s, rows, (violet * 1.12, inner, edge), 0.012, "belt", 3, 0.0))
            for i in range(4):  # buttons of the coat
                p, o = self.at(s * 31, 1.06 - 0.115 * i, 0.034 + 0.022 * i)
                made.append(button("gown", p, o, 0.010, GOLD, 0.011, 6))
            # wide pockets
            p, o = self.at(s * 66, 0.770, 0.078)
            made += pouch("gown", p, o, 0.072, 0.074, 0.026, violet * 0.86, violet * 1.05, GOLD)
            side = np.cross(UP, o)
            if s > 0:  # papers
                for k in range(4):
                    b = p + o * (0.010 + 0.005 * k) + side * (-0.036 + 0.024 * k)
                    t = 0.25 * (k - 1.5)
                    up, across = UP * math.cos(t) + side * math.sin(t), side * math.cos(t) - UP * math.sin(t)
                    v = [b + up * z + across * y + o * d for d in (0, 0.003) for y, z in ((-0.020, 0.02), (0.020, 0.02), (0.020, 0.135), (-0.020, 0.135))]
                    made.append(Piece("gown", v, [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], PAPER_L * (0.92 + 0.04 * k)))
            else:  # a lens, a brass tube
                c = p + o * 0.016 + side * 0.026 + UP * 0.165
                made.append(hoop("gown", c, o, 0.030, 0.006, 12, 4, GOLD))
                made.append(Piece("gown", [c + (side * math.cos(q) + UP * math.sin(q)) * 0.027 for q in np.linspace(0, math.tau, 11)[:-1]], [tuple(range(10))], rgb("#b8d8ea")))
                made.append(Piece("gown", *rope([(*(c - UP * 0.034), 0.006), (*(c - UP * 0.110), 0.0075)], 5)[:2], LEATHER * 1.5))
                b = p + o * 0.016 - side * 0.032
                made.append(Piece("gown", *rope([(*(b + UP * 0.03), 0.011), (*(b + UP * 0.120), 0.011), (*(b + UP * 0.122), 0.015), (*(b + UP * 0.140), 0.015), (*(b + UP * 0.150), 0.008)], 7)[:2], GOLD * 0.95))
            # points of the vest
            made.append(strand("belt", [(float(vest.front(s * 0.030, 1.10, start=0.5)[0]) + 0.002, s * 0.034, 1.120, 0.034), (0.108, s * 0.038, 1.060, 0.034), (0.104, s * 0.034, 0.985, 0.002)], [self.VEST[1] * 0.92, self.VEST[1]], 4, 0.3, (1, 0, 0)))
            # the shirt
            made.append(strand("belt", [(0.030, s * 0.070, 1.600, 0.012), (0.066, s * 0.052, 1.575, 0.026), (0.098, s * 0.034, 1.525, 0.020), (0.110, s * 0.022, 1.490, 0.002)], [CREAM * 0.95, CREAM, WHITE * 0.98], 4, 0.3, (1, s * 0.4, 0.3)))
        made.append(self.stand(0.074, 0.050, (CREAM * 0.97, IVORY, CREAM), 24, 0.006, 1.482, "belt", 0.03))
        made.append(self.stand(0.086, 0.064, (violet, inner, edge), 62, 0.030, 1.470))
        for i in range(5):
            z = 1.145 + 0.068 * i
            made.append(button("belt", (float(vest.front(0, z, start=0.5)[0]), 0, z), (1, 0, 0), 0.0088, GOLD, 0.009, 6))
        x = lambda y, z: float(vest.front(y, z, start=0.5)[0]) + 0.007
        made.append(Piece("belt", *rope([(x(y, z), y, z, 0.0034) for y, z in ((0.004, 1.216), (0.018, 1.180), (0.036, 1.172), (0.050, 1.200))], 4)[:2], SHINE))
        y, z = 0.112, 1.420  # a pin with the night in it, and a ring on the other side
        made.append(button("belt", (float(solid.front(y, z, start=0.5)[0]) + 0.020, y, z), (1, 0.4, 0.1), 0.017, GOLD, 0.008, 8))
        made.append(button("belt", (float(solid.front(y, z, start=0.5)[0]) + 0.026, y, z), (1, 0.4, 0.1), 0.012, rgb("#b080ff"), 0.008, 7, True))
        made.append(hoop("belt", (float(solid.front(-y, z, start=0.5)[0]) + 0.024, -y, z), (1, -0.4, 0.1), 0.013, 0.0035, 9, 4, GOLD))
        # an hour-glass on a chain
        a, b = vec(*self.at(24, 1.085, 0.040)[0]), vec(*self.at(33, 0.760, 0.118)[0])
        for i in range(13):
            t = i / 12
            made.append(hoop("belt", a + (b - a) * t + vec(0.018 * math.sin(t * math.pi), 0, 0), unit((0.2, 1, 0.3) if i % 2 else (1, 0.2, 0.2)), 0.0085, 0.0026, 6, 3, GOLD))
        c = b - UP * 0.062
        made.append(Piece("belt", *rope([(*(c + UP * 0.038), 0.021), (*(c + UP * 0.016), 0.019), (*c, 0.005), (*(c - UP * 0.016), 0.019), (*(c - UP * 0.038), 0.021)], 7)[:2], rgb("#cfe4f0")))
        made.append(Piece("belt", *rope([(*(c - UP * 0.014), 0.008), (*(c - UP * 0.037), 0.0205)], 7)[:2], rgb("#f0b860")))
        for e in (1, -1):
            made.append(Piece("belt", *rope([(*(c + UP * e * 0.038), 0.029), (*(c + UP * e * 0.048), 0.029)], 8)[:2], GOLD * 0.95))
        for i in range(3):
            q = i / 3 * math.tau + 0.5
            o = vec(math.cos(q), math.sin(q), 0) * 0.025
            made.append(Piece("belt", *rope([(*(c + o - UP * 0.040), 0.0032), (*(c + o + UP * 0.040), 0.0032)], 4)[:2], GOLD))
        return made

    def book(self):
        """It lies on his palm and leans on him."""
        w = self.arms["l"][2]
        d = unit(self.open["l"][0])
        m = w + d * 0.115 + UP * 0.055  # above the palm
        up = unit((-0.28, 0.10, 1))
        side = unit(np.cross(up, vec(1, 0.35, 0)))
        face = unit(np.cross(side, up))
        if face[0] < 0:
            face = -face
        out = []
        def block(x0, x1, z0, z1, a, b, colour):
            v = [m + side * x + up * z + face * q for q in (a, b) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            out.append(Piece("book", v, [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], colour))
        brown = rgb("#7a5232")
        block(-0.088, 0.088, 0.0, 0.250, 0.022, 0.031, brown)
        block(-0.088, 0.088, 0.0, 0.250, -0.031, -0.022, brown)
        block(-0.080, 0.078, 0.008, 0.242, -0.021, 0.021, PAPER_L * 0.95)
        block(0.078, 0.092, 0.0, 0.250, -0.029, 0.029, brown * 0.85)
        for x, z in ((-0.072, 0.016), (-0.072, 0.234), (0.066, 0.016), (0.066, 0.234)):
            block(x - 0.016, x + 0.016, z - 0.016, z + 0.016, 0.0305, 0.0335, GOLD * 0.9)
        q = m + up * 0.125 + face * 0.0330
        out.append(Piece("book", [q + up * 0.040, q + side * 0.028, q - up * 0.040, q - side * 0.028], [(0, 1, 2, 3)], GOLD))
        return out

    def parts(self):
        gap = lambda z: 0.052 + 0.10 * np.maximum(0, z - 1.34)
        skin, vest, coat, solid = self.head(), self.shirt(0.006, 1.395), self.jacket("coat", 0.020, 0.72, (0.058, 0.050, 0.046), gap, 0.078), self.jacket("solid", 0.020, 0.72, (0.058, 0.050, 0.046), None, 0.078)
        H = self.H
        skin.add(H.tube([(0.320, 0, 0.060, 0.022), (0.385, 0, -0.040, 0.022), (0.430, 0, -0.118, 0.026)]), 0.010)  # a long nose
        face = self.face(skin)
        boots = Shape("boots", step=0.0036)
        for y in (1, -1):
            boot(boots, y * 0.100, 0.98, 0.150, 0.056)
        legs = self.legs_to(0.13, -0.006)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (vest, 420, True), (coat, 1200, False), (legs, 460, True), (boots, 700, True), (self.limbs(0.62, 0.98, 0.031), 2000, False)]
        made = face + self.wild() + self.outfit(solid, vest) + self.book()
        for name in ("l", "r"):
            made.append(self.cuff(name, 0.90, 0.58, 0.050, 0.062, self.CLOTH[1] * 1.02, rgb("#7a5c9c")))
            a, e, w = self.arms[name]
            d = unit(w - e)
            made.append(Piece("fore_" + name, *rope([(*(w - d * 0.040), 0.040), (*(w - d * 0.010), 0.040), (*(w - d * 0.008), 0.034), (*(w - d * 0.02), 0.028)], 9)[:2], CREAM))
        return shapes, made, lambda near: [], []

    tuck = 0.10

    def weights(self, part, p):
        if part == "book":
            return {"fore_l": np.ones(len(p), F)}
        return super().weights(part, p)

    def skin_colour(self, part, p, n, blush="#a078c8", lid="#54467e"):
        return super().skin_colour(part, p, n, blush, lid)


class Woman(Rival):
    """What Cesia, Jagna, Oktawia and the sister share."""
    bust = (0.056, 0.066, 1.292, 0.074, 0.074, 0.076)

    def __init__(self, big=1.0):
        super().__init__(True)
        self.up = 0.0
        self.waist, self.sleeve, self.palm, self.low_skin = 1.050, 0.056, 1.04, 1.31

    def boots_to(self, top, r=0.060, k=0.94, y=0.106):
        s = Shape("boots", step=0.0036)
        for side in (1, -1):
            boot(s, side * y, k, top, r)
        return s


class Cesia(Woman):
    """She keeps the lamps of the town, shines a little herself and says sorry when she wins."""
    SIZE = 0.97
    HELD = {"lamp": ("arms",)}
    SKIN = (rgb("#c08a58"), rgb("#ffe8c4"))
    CLOTH = (rgb("#9a6418"), rgb("#f0b840"))
    BOOT = (rgb("#4a2a1a"), rgb("#94603c"))
    TROUSERS = (rgb("#4a2a1a"), rgb("#94603c"))
    HAIR = [rgb("#b07c34"), rgb("#ecc470"), rgb("#ffe8ac")]
    STRAND = [rgb("#e0a848"), rgb("#ffe08a"), rgb("#fff6cc")]
    iris, lashes = ("#8a5a10", "#ffce50"), "#5a3a1c"
    still = True

    def __init__(self):
        super().__init__()
        self.H = Head(0.330, (0.036, 0, 1.692))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.096, 0.050, 0.032, 0.004)
        self.skin, self.wide, self.neck = self.SKIN, 0.190, 0.043
        self.torso = [(0.88, 0.108, 0.150, -0.006), (0.98, 0.096, 0.134, -0.002), (1.07, 0.080, 0.108, 0.002), (1.20, 0.098, 0.138, 0.008), (1.32, 0.106, 0.168, 0.004), (1.42, 0.080, 0.148, -0.008), (1.48, 0.055, 0.086, -0.012)]
        self.bar = vec(0.262, 0, 0.905)
        w = self.wide
        wrist = {n: self.take(n, self.bar + vec(0, s * 0.052, 0), (0, -s, 0), 0.0100, (1, 0, 0.15), (0, 0, 1)) for n, s in (("l", 1), ("r", -1))}
        self.arms = {"l": (vec(-0.002, w, 1.390), vec(-0.005, w + 0.090, 1.160), wrist["l"]), "r": (vec(-0.002, -w, 1.390), vec(-0.005, -w - 0.090, 1.160), wrist["r"])}

    def hang(self):
        return {"tress_a": (0.050, 0.150, 1.50)}

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = self.eyes(skin) + H.lashes(front, self.lashes, 1.15, 0.026)
        made += H.line(front, [(0.044, 0.146, 0.009), (0.090, 0.156, 0.013), (0.155, 0.150, 0.011), (0.235, 0.112, 0.002)], "#a87838", 0.5, 4, 0.004)
        made += self.lips(front, "#c8705c", "#e49a80", "#8a4434", 0.100, 0.030)
        marks = []
        for line in ([(0.0, 0.330, 0.004), (0.0, 0.265, 0.009), (0.0, 0.200, 0.003)], [(0.045, 0.325, 0.003), (0.085, 0.272, 0.008), (0.066, 0.222, 0.003)], [(0.125, -0.108, 0.003), (0.168, -0.096, 0.008), (0.212, -0.070, 0.003)]):
            marks += H.line(front, line, "#ffffff", 0.35, 4, 0.001)
        for one in marks:
            one.c, one.glow = np.broadcast_to(rgb("#fff8d8"), one.c.shape), True
        return made + marks

    def outfit(self, coat):
        gold, inner, cream = self.CLOTH[1] * 0.95, self.CLOTH[0], CREAM
        made = [self.gown("gown", 0, 360, 1.000, 0.375, 0.185, 0.014, 42, (0, 0.06, 0.2, 0.4, 0.6, 0.8, 0.94, 1), (gold, inner, gold * 0.86), 0.024),
                self.gown("gown", 0, 360, 1.000, 0.335, 0.186, 0.004, 42, (0, 0.5, 0.94, 1), (cream * 0.92, IVORY * 0.7, cream), 0.022)]
        x = lambda y, z: float(coat.front(y, z, start=0.5)[0])
        for s in (1, -1):  # the big collar
            made.append(self.facing(coat, s, [(1.440, 0.048, 0.080), (1.405, 0.046, 0.128), (1.355, 0.034, 0.124), (1.300, 0.018, 0.070), (1.262, 0.004, 0.020)], (cream, IVORY, WHITE * 0.98), 0.014, "belt", 3))
            made.append(strand("belt", [(-0.075, s * 0.030, 1.505, 0.022), (-0.040, s * 0.082, 1.500, 0.030), (0.028, s * 0.100, 1.470, 0.032), (x(s * 0.098, 1.415) + 0.012, s * 0.096, 1.420, 0.026)], [cream * 0.94, cream, cream], 4, 0.35, (0.5, s * 0.5, 0.8)))
        for z in (1.125, 1.190, 1.245):
            made.append(button("belt", (x(0.0, z) + 0.001, 0.0, z), (1, 0, 0), 0.0115, GOLD * 0.9, 0.011, 7))
        p, _ = self.at(0, 1.1, 0.0)
        made.append(Piece("belt", *rope([(x(0.018, z) + 0.002, 0.018, z, 0.003) for z in (1.255, 1.19, 1.12, 1.07)], 4)[:2], inner))
        for z in (0.93, 0.84):
            p, o = self.at(0, z, 0.030 + (1.0 - z) * 0.26)
            made.append(button("gown", p, o, 0.0115, GOLD * 0.9, 0.011, 7))
        made.append(self.strap(lambda a: 1.035 + 0.0 * a, 0.032, 0.030, 0.028, LEATHER * 1.5, LEATHER * 2.0))
        p, o = self.at(8, 1.035, 0.040)
        made += buckle("belt", p, o, UP, 0.034, GOLD, 0.007)
        made.append(self.strap(lambda a: 0.970 - 0.030 * np.sin(-a + 0.3), 0.013, 0.050, 0.050, TAN * 0.75, LEATHER * 1.4))
        for i, deg in enumerate((-46, -64, -82)):  # glass bulbs, one of them still warm
            p, o = self.at(deg, 0.905, 0.090)
            made.append(Piece("belt", *rope([(*(p + UP * 0.060), 0.006), (*(p + UP * 0.046), 0.016), (*(p + UP * 0.014), 0.0165), (*(p + UP * 0.010), 0.012)], 8)[:2], GOLD * 0.9))
            made.append(Piece("belt", *rope([(*(p + UP * 0.012), 0.012), (*(p - UP * 0.012), 0.024), (*(p - UP * 0.034), 0.033), (*(p - UP * 0.056), 0.028), (*(p - UP * 0.068), 0.010)], 8)[:2], rgb("#ffe8b0") if i != 1 else rgb("#ffc860"), True))
            made.append(hoop("belt", p + UP * 0.066, np.cross(o, UP), 0.010, 0.003, 7, 4, GOLD))
        p, o = self.at(74, 0.905, 0.080)
        made += pouch("belt", p, o, 0.042, 0.052, 0.040, TAN * 0.75, mix(LEATHER, TAN, 0.3), GOLD)
        return made

    def lamp(self):
        """Held with both hands by a bow of brass; it has six panes."""
        b, out = self.bar, []
        out.append(Piece("lamp", *rope([(b[0], y, b[2], 0.0092) for y in (-0.118, 0, 0.118)], 7)[:2], TAN * 0.9))
        for s in (1, -1):
            out.append(Piece("lamp", *rope([(b[0], s * 0.114, b[2], 0.0065), (b[0], s * 0.128, b[2] - 0.020, 0.006), (b[0], s * 0.100, b[2] - 0.110, 0.006), (b[0], s * 0.072, b[2] - 0.122, 0.006)], 5)[:2], GOLD))
        c = b - UP * 0.085
        def turned(rows, looks):
            v, f, t = rope([(*(c + UP * z), r) for z, r in rows], 6, 1, 1.0, (0, 1, 0))
            k = np.minimum((t * (len(rows) - 1)).astype(int), len(looks) - 1)
            out.append(Piece("lamp", v, f, np.array(looks)[k]))
        turned([(0.010, 0.006), (0.0, 0.018), (-0.014, 0.022), (-0.022, 0.050), (-0.056, 0.092), (-0.066, 0.098), (-0.074, 0.090)], [GOLD, SHINE * 0.9, GOLD, GOLD * 0.75, SHINE * 0.9, GOLD])
        turned([(-0.262, 0.090), (-0.270, 0.100), (-0.290, 0.100), (-0.300, 0.082)], [GOLD, SHINE * 0.9, GOLD * 0.8])
        v, f, t = rope([(*(c - UP * 0.072), 0.080), (*(c - UP * 0.130), 0.082), (*(c - UP * 0.200), 0.084), (*(c - UP * 0.264), 0.084)], 6, 1, 1.0, (0, 1, 0))
        out.append(Piece("lamp", v, f, np.where((np.abs(t - 0.6) < 0.25)[:, None], rgb("#ffe08a"), rgb("#ffb648")), True))
        for i in range(6):
            q = i / 6 * math.tau
            o = vec(math.sin(q), math.cos(q), 0)
            out.append(Piece("lamp", *rope([(*(c + o * 0.086 - UP * 0.070), 0.0062), (*(c + o * 0.089 - UP * 0.266), 0.0062)], 4)[:2], GOLD * 0.95))
            q += math.pi / 6  # a diamond of brass on every pane
            o = vec(math.sin(q), math.cos(q), 0)
            side = np.cross(UP, o)
            m = c + o * 0.0765 - UP * 0.168
            ring_ = [m + UP * 0.076, m + side * 0.034, m - UP * 0.076, m - side * 0.034]
            for a_, b_ in zip(ring_, ring_[1:] + ring_[:1]):
                out.append(Piece("lamp", *rope([(*a_, 0.0034), (*b_, 0.0034)], 4)[:2], GOLD * 0.9))
        return out

    def parts(self):
        H, skin, coat = self.H, self.head(), self.jacket("coat", 0.012, 0.16, (0.053, 0.047, 0.046), None, 0.066)
        def neck(p):
            return np.maximum(1.345 + 1.5 * np.abs(p[:, 1]) - p[:, 2], 0.02 - p[:, 0]) * 0.5
        coat.cut((neck, vec(0, -0.2, 1.3), vec(0.3, 0.2, 1.7)), 0.0)
        whole = self.jacket("solid", 0.012, 0.16, (0.053, 0.047, 0.046), None, 0.060)
        face = self.face(skin)
        legs = self.legs_to(0.30, -0.008)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (coat, 1100, False), (legs, 200, True), (self.boots_to(0.395, 0.060), 800, True), (self.limbs(0.0, 0.92, 0.037), 2000, False)]
        made = face + self.womens_hair() + self.outfit(whole) + self.lamp()
        for s in (1, -1):  # ears and the feathers of a moth
            made.append(ear("head", H.h(-0.02, s * 0.285, -0.03), H.h(-0.13, s * 0.56, 0.13), (1, s * 0.25, 0.1), 0.028, self.skin[1] * 0.97, self.skin[0] * 1.15))
            line = [(*H.h(0.10, s * 0.13, 0.46), 0.005), (*H.h(0.11, s * 0.18, 0.64), 0.018), (*H.h(0.04, s * 0.26, 0.84), 0.026), (*H.h(-0.02, s * 0.36, 1.00), 0.020), (*H.h(0.02, s * 0.44, 1.12), 0.002)]
            made.append(feather("head", line, [rgb("#9a7040"), rgb("#d8b070"), rgb("#f4dca0"), rgb("#fff4cc")], (1, s * 0.3, -0.3), 9, 0.25, 0.42))
        coat_ = self.CLOTH[1]
        for name in ("l", "r"):  # cream cuffs, light under the skin of the arms
            s = 1 if name == "l" else -1
            made.append(self.cuff(name, 0.30, 0.02, 0.055, 0.062, CREAM, WHITE * 0.98))
            a, e, w = self.arms[name]
            d = unit(w - e)
            _, b, n = frame(d, (0.9, s * 0.5, 0.3))
            for k, (q0, t0) in enumerate(((0.0, 0.40), (0.55, 0.50), (-0.5, 0.56))):
                pts = []
                for i in range(6):
                    q, t = q0 + 0.35 * math.sin(i * 1.5), t0 + 0.065 * i
                    o = n * math.cos(q) + b * math.sin(q)
                    pts.append((*(e + (w - e) * t + o * (0.0355 - 0.0095 * t)), 0.0042 if 0 < i < 5 else 0.0008))
                made.append(strand("fore_" + name, pts, [rgb("#fff0b8"), rgb("#fffbe8"), rgb("#fff0b8")], 4, 0.8, tuple(n), 1.0, True))
        for s in (1, -1):  # laces
            part = "shin_" + ("l" if s > 0 else "r")
            for i in range(6):
                z = 0.165 + 0.036 * i
                for q in (1, -1):
                    made.append(strand(part, [(0.060, s * 0.106 + q * 0.018, z, 0.0042), (0.066, s * 0.106, z + 0.014, 0.0042), (0.060, s * 0.106 - q * 0.018, z + 0.028, 0.0042)], [CREAM * 0.9, CREAM * 0.8], 4, 0.8))
            made.append(hoop(part, (-0.004, s * 0.106, 0.392), UP, 0.062, 0.008, 10, 4, LEATHER * 1.3, False, 1.5))
        return shapes, made, lambda near: [], []

    def unseen(self, part, p):
        if part == "trousers":
            return (p[:, 2] < 0.28) | (p[:, 2] > 0.85)
        return super().unseen(part, p)

    def skin_colour(self, part, p, n, blush="#f08868", lid="#c08048"):
        return super().skin_colour(part, p, n, blush, lid)


class Jagna(Woman):
    """Fireworks are a language, and she shouts. Her eyebrows are on holiday."""
    HELD = {"torch": ("arms",)}
    SKIN = (rgb("#38363e"), rgb("#8c8790"))
    CLOTH = (rgb("#4e1216"), rgb("#b03a34"))
    VEST, TROUSERS = (rgb("#14141a"), rgb("#38383f")), (rgb("#1e1a1c"), rgb("#4c4442"))
    BOOT = (rgb("#241c1a"), rgb("#5e4e44"))
    HAIR = [rgb("#1a1214"), rgb("#3a2424"), rgb("#7a2c18")]
    FIRE = [rgb("#a8300e"), rgb("#ff6a18"), rgb("#ffc850")]
    iris, lashes = ("#c83a08", "#ffb030"), "#0e0a0c"
    bust = (0.056, 0.070, 1.292, 0.078, 0.078, 0.078)
    GLOVE = (rgb("#1e1a1c"), rgb("#4a4244"))

    def __init__(self):
        super().__init__()
        self.H = Head(0.330, (0.040, 0, 1.682))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.094, 0.040, 0.020, 0.020)
        self.skin, self.neck, self.wide = self.SKIN, 0.047, 0.206
        self.torso = [(0.88, 0.116, 0.168, -0.006), (0.98, 0.104, 0.150, -0.002), (1.08, 0.086, 0.116, 0.002), (1.22, 0.102, 0.146, 0.008), (1.34, 0.110, 0.180, 0.004), (1.43, 0.084, 0.160, -0.008), (1.49, 0.057, 0.090, -0.012)]
        self.sleeve, self.palm = 0.064, 1.10
        w = self.wide
        self.axis = unit((0.10, -0.26, 1))
        wrist = self.take("r", (0.200, -w - 0.205, 1.300), self.axis, 0.0140, (-0.45, -0.85, 0), (-0.5, 0, -0.6))
        self.arms = {"l": (vec(-0.004, w, 1.398), vec(-0.110, w + 0.170, 1.190), vec(0.045, w + 0.030, 1.035)), "r": (vec(-0.004, -w, 1.398), vec(-0.020, -w - 0.155, 1.175), wrist)}
        self.open = {"l": ((0.75, -0.55, -0.35), (-0.25, -0.85, 0.35), ON_HIP, (0.16, 0.06, 0.06, 0.2), 1)}

    def face(self, skin):
        teeth, _ = grin(self.H, skin, 0.100, -0.200, -0.262, 0.0, 7)
        H, front = self.H, self.H.front(skin)
        made = teeth + self.eyes(skin) + H.lashes(front, self.lashes, 1.20, 0.036)
        made += H.line(front, [(0.060, 0.120, 0.006), (0.110, 0.142, 0.010), (0.155, 0.152, 0.006), (0.185, 0.146, 0.001)], "#1a1416", 0.5, 4, 0.003)  # what is left of them
        made += self.smile(skin, front, "#7a3a40", 0.104, -0.231)
        for line in ([(-0.150, -0.070, 0.004), (-0.195, -0.095, 0.020), (-0.240, -0.120, 0.004)], [(-0.135, -0.120, 0.003), (-0.180, -0.142, 0.014), (-0.215, -0.170, 0.002)], [(0.10, 0.235, 0.003), (0.150, 0.220, 0.014), (0.195, 0.190, 0.002)]):
            made += H.line(front, line, "#1c181c", 0.25, 4, 0.000, "eyes", False)  # soot
        return made

    def embers(self):
        """Short hair of embers, thrown to her right; the left side is cut close."""
        out, rng, c = [], np.random.default_rng(3), vec(-0.092, 0, 0.12)
        for i in range(30):  # roots over the whole head, so that it is never bald
            a, h = i * 137.5 % 360, 0.47 - 0.66 * (i / 30)
            front = math.cos(math.radians(a))
            if h < 0.30 and front > 0.35:
                continue
            out.append(self.falling([(a, h + 0.04, 0.99, 0.060), (a - 14, h - 0.02, 1.05, 0.090), (a - 26, h - 0.16, 1.05, 0.070), (a - 32, h - 0.28, 1.07, 0.004)], [self.HAIR[0], self.HAIR[1], self.HAIR[1]], 0.90 + 0.10 * (i % 3)))
        for row in range(5):  # from the left of the parting over the top and down the right side
            for i in range(8):
                t = i / 7
                j = rng.uniform(-1, 1, 4)
                x = 0.235 - 0.66 * t - 0.02 * row
                up = 0.455 + 0.07 * math.sin(min(1.0, t * 1.5) * math.pi) - 0.13 * max(0, t - 0.6)
                start = 0.155 - 0.075 * row
                hot = (i + row) % 3 != 0
                long = 1.0 + 0.16 * j[0]
                pts = [(x, start, up - 0.055 + 0.01 * row, 0.044), (x + 0.03, start - 0.09, up + 0.070 + 0.02 * j[1], 0.080), (x + 0.05, start - 0.24 * long, up + 0.045 - 0.05 * row, 0.084), (x + 0.04 * j[2], -0.340 - 0.05 * j[3], up - 0.19 - 0.055 * row, 0.066), (x - 0.03, -0.360 - 0.06 * long, up - 0.36 - 0.075 * row * long, 0.040), (x + 0.05 * j[1] - 0.02, -0.46 - 0.05 * j[0], up - 0.50 - 0.085 * row, 0.003)]
                made = lock(self.H, c, pts, [self.HAIR[1], self.FIRE[1], self.FIRE[2]] if hot else self.HAIR, "hair", (0.92, 1.05, 0.80, 1.0)[(i + row) % 4], 0.6)
                made.glow = hot
                out.append(made)
        for i in range(9):  # flames that stand up
            x, y = 0.16 - 0.070 * i, 0.08 - 0.34 * rng.uniform()
            out.append(flame("hair", self.H.h(x, y, 0.52), (0.1 * rng.uniform(-1, 1) - 0.25, -0.35 + 0.5 * y, 1), 0.050 + 0.085 * rng.uniform(), 0.016 + 0.012 * rng.uniform(), self.FIRE, 0.16))
        for i in range(3):  # lines shaved over the left ear
            out.append(strand("head", [(*self.H.h(*self.on(a, 0.215 - 0.075 * i, 1.075)), 0.0050 if 0 < k < 4 else 0.001) for k, a in enumerate((48 + 6 * i, 62, 78, 94, 108 - 5 * i))], [self.FIRE[1], self.FIRE[2], self.FIRE[1]], 4, 0.7, (0.2, 1, 0.2), 1.0, True))
        for q in (-0.05, -0.085):
            out.append(hoop("head", self.H.h(-0.010, 0.325, q - 0.02), (1, 0.2, 0), 0.0085, 0.0026, 7, 4, GOLD))
        return out

    def rocket(self, p, way, long, r, tones, fuse=0.05, part="belt"):
        d, out = unit(way), []
        n = 5
        for i in range(n):
            a, b = p + d * long * i / n, p + d * long * (i + 1) / n
            out.append(Piece(part, *rope([(*a, r), (*b, r)], 7)[:2], rgb(tones[i % len(tones)])))
        e = p + d * long
        out.append(Piece(part, *rope([(*(e - d * 0.001), r * 1.12), (*(e + d * 0.008), r * 1.12), (*(e + d * 0.016), r * 0.4)], 7)[:2], rgb(tones[0]) * 0.85))
        side = unit(np.cross(d, vec(1, 0.3, 0)))
        return out + [strand(part, [(*(e + d * 0.010), 0.0035), (*(e + d * fuse * 0.6 + side * 0.012), 0.0035), (*(e + d * fuse - side * 0.004), 0.002)], [PAPER, PAPER_L], 4, 1.0)]

    def outfit(self, solid):
        red, dark, edge = self.CLOTH[1], self.CLOTH[0], self.CLOTH[1] * 1.18
        made = []
        for s in (1, -1):  # lapels, a turned collar, the zip
            made.append(self.facing(solid, s, [(1.440, 0.070, 0.098), (1.400, 0.076, 0.142), (1.340, 0.080, 0.132), (1.275, 0.080, 0.096)], (edge, dark, edge * 1.05), 0.014))
            made.append(strand("belt", [(-0.085, s * 0.035, 1.500, 0.018), (-0.050, s * 0.090, 1.505, 0.032), (0.030, s * 0.112, 1.482, 0.036), (0.090, s * 0.108, 1.425, 0.022)], [red, edge, edge], 4, 0.35, (0.4, s * 0.6, 0.7)))
            x = lambda y, z: float(solid.front(y, z, start=0.5)[0])
            made.append(Piece("belt", *rope([(x(s * 0.088, z) + 0.004, s * 0.086, z, 0.0042) for z in (1.27, 1.22, 1.17, 1.13)], 4)[:2], rgb("#c8ccd8")))
            for y, z in ((0.125, 1.385), (0.118, 1.325), (0.128, 1.150)):
                made.append(button("belt", (x(s * y, z) + 0.014, s * y, z), (1, s * 0.5, 0.1), 0.0075, rgb("#d8dce8"), 0.008, 6))
            # epaulettes
            a = self.arms["l" if s > 0 else "r"][0]
            made.append(strand("arm_" + ("l" if s > 0 else "r"), [(0.002, s * 0.095, 1.494, 0.018), (0.004, s * 0.155, 1.480, 0.021), (0.006, s * 0.208, 1.462, 0.018)], [edge, red], 4, 0.3, (0, s * 0.35, 1)))
            made.append(button("arm_" + ("l" if s > 0 else "r"), (0.004, s * 0.196, 1.470), (0, s * 0.35, 1), 0.007, rgb("#d8dce8"), 0.008, 6))
        # the bottom band of the jacket
        def hem(u, v):
            a = np.radians(44 + 272 * u)
            z = 1.142 - 0.034 * v
            return self.ring(a, np.full_like(a, z), 0.032) * vec(1, 1, 0) + np.outer(z, UP)
        made.append(cloth("belt", hem, 22, (0, 0.15, 0.85, 1), 0.012, red * 0.9, dark, edge, True))
        # two belts
        made.append(self.strap(lambda a: 1.030 + 0.0 * a, 0.022, 0.026, 0.026, LEATHER * 1.4, LEATHER * 1.9))
        made.append(self.strap(lambda a: 0.970 - 0.022 * np.sin(a - 0.3), 0.024, 0.034, 0.036, LEATHER * 1.7, LEATHER * 2.1))
        for deg, z, r in ((6, 1.030, 0.025), (10, 0.972, 0.029)):
            p, o = self.at(deg, z, 0.042)
            made += buckle("belt", p, o, UP, r, rgb("#d8dce8"), 0.006)
        looks = (("#d83a34", "#ffd23a"), ("#2a8ad0", "#ffd23a"), ("#ffb020", "#e04a3a"), ("#e04a3a", "#3aa0e0"))
        for i, (deg, t) in enumerate(((-24, 0), (-35, 1), (-46, 2), (34, 3))):
            p, o = self.at(deg, 0.925, 0.056)
            made += self.rocket(p, UP + o * 0.06, 0.118, 0.0155, looks[t])
            made.append(hoop("belt", p + UP * 0.055, UP, 0.0175, 0.005, 7, 4, LEATHER * 1.6, False, 2.0))
        p, o = self.at(62, 0.905, 0.045)
        made += pouch("belt", p, o, 0.052, 0.056, 0.044, LEATHER * 1.7, LEATHER * 1.3, GOLD)
        # a holster with the big one on her right thigh
        h = vec(0.030, -0.192, 0.700)
        made.append(Piece("leg_r_", *rope([(*(h + UP * 0.060), 0.034), (*(h - UP * 0.060), 0.030), (*(h - UP * 0.085), 0.014)], 7)[:2], LEATHER * 1.5))
        made += self.rocket(h - UP * 0.02, UP + vec(0.05, -0.08, 0), 0.165, 0.0235, ("#c8342c", "#c8342c", "#f0e0c0"), 0.075, "leg_r_")
        for z in (0.735, 0.655):
            made.append(hoop("leg_r_", (0.010, -0.098, z), (0, 0.05, 1), 0.090 - 0.12 * (0.735 - z), 0.0085, 11, 4, LEATHER * 1.7, False, 1.8))
        return made

    def torch(self):
        c, u = self.fist[0][1], self.axis
        wood, out = rgb("#7a5434"), []
        out.append(Piece("torch", *rope([(*(c - u * 0.190), 0.0125), (*(c - u * 0.05), 0.0136), (*(c + u * 0.06), 0.0136), (*(c + u * 0.150), 0.0165)], 7)[:2], wood))
        for i in range(4):
            out.append(hoop("torch", c + u * (0.150 + 0.022 * i), unit(u + vec(0.12 * (-1) ** i, 0, 0)), 0.021 + 0.004 * i, 0.0115, 9, 4, rgb("#3a2a24") * (1.0 + 0.25 * (i % 2)), False, 1.2))
        top = c + u * 0.222
        out.append(Piece("torch", *rope([(*(top - u * 0.03), 0.030), (*(top + u * 0.014), 0.034), (*(top + u * 0.022), 0.020)], 8)[:2], rgb("#ff8a24"), True))
        rng = np.random.default_rng(8)
        for i in range(8):
            q = i / 8 * math.tau
            o = vec(math.cos(q), math.sin(q), 0)
            out.append(flame("torch", top + o * 0.020, UP + o * 0.22 + vec(-0.10, 0, 0), 0.13 + 0.05 * rng.uniform(), 0.026, self.FIRE, 0.12, tuple(o)))
        out.append(flame("torch", top, UP + vec(-0.14, 0.05, 0), 0.245, 0.042, [rgb("#ff8a24"), rgb("#ffc850"), rgb("#fff0b0")], 0.10))
        return out

    crop = 1.115

    def parts(self):
        gap = lambda z: 0.076 + 0.05 * np.maximum(0, z - 1.30)
        skin, vest = self.head(), self.shirt(0.004, 1.330)
        sleeve = (0.060, 0.056, 0.055)
        coat, solid = self.jacket("coat", 0.020, 0.10, sleeve, gap, 0.072), self.jacket("solid", 0.020, 0.10, sleeve, None, 0.072)
        face = self.face(skin)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (vest, 480, True), (coat, 1200, False), (self.legs_to(0.36, 0.006), 520, True), (self.boots_to(0.400, 0.074, 1.10), 860, True), (self.limbs(0.0, 1.0, 0.038), 2000, False)]
        made = face + self.embers() + self.outfit(solid) + self.torch()
        for name in ("l", "r"):  # rolled sleeves, long gloves
            a, e, w = self.arms[name]
            d = unit(w - e)
            made.append(self.cuff(name, 0.20, -0.06, 0.060, 0.066, self.CLOTH[1] * 1.1, self.CLOTH[1] * 1.25))
            g = e + (w - e) * 0.74
            made.append(Piece("fore_" + name, *rope([(*(g - d * 0.004), 0.036), (*(g + d * 0.002), 0.047), (*(g + d * 0.030), 0.041), (*(w + d * 0.004), 0.034)], 9)[:2], mix(*self.GLOVE, 0.75)))
            made.append(hoop("fore_" + name, g + d * 0.022, d, 0.0405, 0.0055, 9, 4, LEATHER * 1.9, False, 1.6))
        for s, z, seed in ((1, 0.60, 1), (-1, 0.58, 2), (1, 0.79, 3)):  # patches with stitches
            part = ("leg_" + ("l" if s > 0 else "r") + "_")
            p, n = seat(shapes[4][0], (0.13, s * (0.100 + 0.035 * (seed == 3)), z))
            side, up = unit(np.cross(UP, n)), None
            up = np.cross(n, side)
            rng = np.random.default_rng(seed)
            k = [(x + rng.uniform(-0.006, 0.006), y + rng.uniform(-0.006, 0.006)) for x, y in ((-0.036, -0.044), (0.036, -0.046), (0.040, 0.042), (-0.034, 0.046))]
            on = [seat(shapes[4][0], p + side * x + up * y)[0] + n * 0.006 for x, y in k]
            mid_ = seat(shapes[4][0], p)[0] + n * 0.010
            made.append(Piece(part, [*on, mid_], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], rgb("#7a4c34")))
            for a, b in zip(on, on[1:] + on[:1]):
                for t in (0.25, 0.55, 0.85):
                    q = a + (b - a) * t
                    o = unit(q - mid_)
                    made.append(strand(part, [(*(q - o * 0.008), 0.0020), (*(q + n * 0.003), 0.0026), (*(q + o * 0.008), 0.0020)], [PAPER, PAPER], 4, 1.0))
        for s in (1, -1):
            made.append(self.boot_top(s, 0.106, 0.330, 0.430, 0.086, mix(*self.BOOT, 0.9), self.BOOT[0], 0.010))
            part = "shin_" + ("l" if s > 0 else "r")
            for z in (0.155, 0.235):
                made.append(hoop(part, (-0.002, s * 0.106, z), unit((0.15, 0, 1)), 0.076, 0.008, 10, 4, LEATHER * 1.4, False, 1.7))
                made += buckle(part, (0.010, s * 0.184, z), (0, s, 0.1), UP, 0.013, rgb("#d8dce8"), 0.004)

        def cracks(near):
            h, hot = self.H.h, [rgb("#ff5a14"), rgb("#ffc050"), rgb("#ff5a14")]
            lines = [("skin", [h(0.24, 0.190, 0.260), h(0.25, 0.165, 0.205), h(0.25, 0.185, 0.150)], 0.0045), ("skin", [h(0.22, 0.215, -0.085), h(0.24, 0.190, -0.135), h(0.24, 0.175, -0.200)], 0.0045), ("skin", [h(0.20, -0.215, -0.190), h(0.21, -0.170, -0.255)], 0.0040),
                ("skin", [(0.030, 0.050, 1.560), (0.048, 0.036, 1.510), (0.052, 0.046, 1.465)], 0.0050), ("skin", [(0.085, -0.050, 1.430), (0.100, -0.024, 1.400), (0.100, -0.036, 1.370), (0.105, -0.010, 1.345)], 0.0050), ("skin", [(0.085, 0.060, 1.420), (0.100, 0.036, 1.392), (0.100, 0.050, 1.365)], 0.0045)]
            for name, s in (("l", 1), ("r", -1)):
                a, e, w = self.arms[name]
                d = unit(w - e)
                _, b, n = frame(d, (0.9, s * 0.5, 0.3))
                for q, way in ((-0.3, 1), (0.9, -1)):
                    lines.append(("arms", [e + (w - e) * t + (n * math.cos(q + 0.30 * (-1) ** i) + b * math.sin(q + 0.30 * (-1) ** i)) * 0.045 for i, t in enumerate((0.26, 0.38, 0.48, 0.62, 0.72))], 0.0058))
            return [gash(part, line, near, r, hot) for part, line, r in lines]
        return shapes, made, cracks, []

    def weights(self, part, p):
        one = np.ones(len(p), F)
        if part == "torch":
            return {"fore_r": one}
        if part[:4] == "leg_":
            return {part[:5]: one}
        return super().weights(part, p)

    def skin_colour(self, part, p, n, blush="#8a4a48", lid="#201a22"):
        c = super().skin_colour(part, p, n, blush, lid)
        if part == "arms":
            for name, s in (("l", 1), ("r", -1)):
                a, e, w = self.arms[name]
                d = w - e
                on = ((p - e) @ d / (d @ d) > 0.80) & (p[:, 1] * s > 0)
                c[on] = shade(*self.GLOVE, n[on])
        return c


class Oktawia(Woman):
    """The champion. Nobody knows where she is from, and nobody has asked twice."""
    SIZE = 1.09
    HELD = {"staff": ("arms",)}
    SKIN = (rgb("#5c3222"), rgb("#c0805a"))
    CLOTH = (rgb("#a8987c"), rgb("#fbf4e4"))
    TROUSERS, VEST = (rgb("#1c181c"), rgb("#463e40")), (rgb("#a8987c"), rgb("#fbf4e4"))
    BOOT = (rgb("#a89a84"), rgb("#f8f0de"))
    HAIR = [rgb("#120e18"), rgb("#2a2434"), rgb("#4a4258")]
    SILVER = [rgb("#a8a8bc"), rgb("#e8e8f4"), rgb("#ffffff")]
    iris, lashes = ("#8a4a08", "#ffb43a"), "#0e0a0c"
    bust = (0.056, 0.068, 1.296, 0.076, 0.076, 0.078)

    def __init__(self):
        super().__init__()
        self.H = Head(0.322, (0.036, 0, 1.698))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.094, 0.034, 0.024, 0.028)
        self.skin, self.neck, self.wide = self.SKIN, 0.045, 0.204
        self.torso = [(0.88, 0.114, 0.164, -0.006), (0.98, 0.100, 0.144, -0.002), (1.08, 0.082, 0.112, 0.002), (1.22, 0.100, 0.142, 0.008), (1.34, 0.108, 0.178, 0.004), (1.43, 0.082, 0.158, -0.008), (1.49, 0.056, 0.088, -0.012)]
        w = self.wide
        self.axis = unit((0.02, -0.02, 1))
        self.hold = vec(0.190, -w - 0.235, 1.040)
        wrist = self.take("r", self.hold, self.axis, 0.0125, (-0.40, 0.90, 0), (-0.6, 0.2, 0))
        self.arms = {"l": (vec(-0.004, w, 1.400), vec(-0.030, w + 0.095, 1.165), vec(0.030, w + 0.125, 0.935)), "r": (vec(-0.004, -w, 1.400), vec(-0.035, -w - 0.140, 1.180), wrist)}
        self.open = {"l": ((0.14, 0.06, -1), (0.10, -1, 0.0), FACING, (0.16, 0.06, 0.06, 0.2), 1)}

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = self.eyes(skin) + H.lashes(front, self.lashes, 1.35, 0.048)
        made += H.line(front, [(0.044, 0.116, 0.011), (0.092, 0.138, 0.015), (0.155, 0.152, 0.011), (0.245, 0.122, 0.002)], "#140e12", 0.5, 4, 0.004)
        made += self.lips(front, "#7c3430", "#a8564c", "#3a1414", 0.112, 0.030)
        made.append(Piece("eyes", *rope([(*H.h(front(y, z) + 0.002, y, z), r * H.S) for y, z, r in ((-0.060, 0.315, 0.002), (-0.028, 0.272, 0.008), (0, 0.235, 0.010), (0.028, 0.272, 0.008), (0.060, 0.315, 0.002))], 4, 1, 0.4, (1, 0, 0.3))[:2], GOLD))
        return made

    def mane(self):
        """Long and straight, parted in the middle; most of it lies on the back, one part over the left shoulder."""
        out, rng, c = self.crown(), np.random.default_rng(6), vec(-0.092, 0, 0.10)
        for s in (1, -1):
            for i in range(9):  # from the parting over the temples to the back
                a0, far = 18 + i * 19, 96 + i * 10
                j = rng.uniform(-1, 1, 3)
                rows = [(s * a0, 0.470, 0.94, 0.060), (s * (a0 + 5), 0.490, 1.06, 0.096), (s * (a0 + (far - a0) * 0.45), 0.340, 1.10, 0.116), (s * (a0 + (far - a0) * 0.85), 0.080, 1.12, 0.118), (s * far, -0.170, 1.12, 0.108), (s * (far + 6), -0.42, 1.10, 0.090)]
                pts = [(*self.on(a, h, k), r) for a, h, k, r in rows]
                end = vec(*pts[-1][:3])
                x = -0.50 - 0.06 * (i % 2)
                y = s * (0.42 - 0.045 * i)
                for z, r, k in ((-0.72, 0.092, 0.75), (-1.10, 0.090, 1.0), (-1.48, 0.070, 1.06), (-1.80 - 0.10 * j[0], 0.004, 1.10)):
                    pts.append((end[0] + (x - end[0]) * min(1, k * 1.1) - 0.05 * (k - 0.75), end[1] + (y - end[1]) * k + 0.02 * j[1], z, r))
                out.append(lock(self.H, c, pts, self.HAIR, "hair", 0.88 + 0.08 * ((i * 3) % 4), 0.46, (-1, s * 0.4, 0.1) if i > 5 else None))
        for i in range(7):  # the middle of the back
            y = (i - 3) * 0.095
            out.append(lock(self.H, c, [(-0.22, y * 0.6, 0.545, 0.070), (-0.42, y * 0.8, 0.430, 0.110), (-0.52, y, 0.16, 0.118), (-0.53, y, -0.20, 0.110), (-0.55, y, -0.70, 0.104), (-0.60, y * 1.1, -1.30, 0.084), (-0.62, y * 1.15, -1.86 + 0.06 * (i % 3), 0.004)], self.HAIR, "hair", 0.90 + 0.07 * (i % 3), 0.45, (-1, 0, 0.2)))
        for i in range(6):  # over the left shoulder, with the one silver strand
            silver = i == 2
            y, k = 0.300 + 0.040 * i, 0.030 * (i % 2)
            pts = [(0.17 - 0.03 * i, 0.10 + 0.02 * i, 0.455, 0.040), (0.140 - 0.03 * i, 0.240 + 0.01 * i, 0.345, 0.070), (0.08 - 0.03 * i, 0.335, 0.10, 0.074), (0.05 - 0.02 * i, 0.340, -0.20, 0.070), (0.06, y + 0.02, -0.50, 0.070), (0.17 - 0.015 * i, y + 0.04, -0.76, 0.072), (0.255 - 0.02 * i + k, y + 0.01, -1.06, 0.070), (0.255 - 0.02 * i + k, y - 0.03, -1.42, 0.052), (0.235 + k, y - 0.06, -1.70 - 0.05 * (i % 3), 0.003)]
            out.append(lock(self.H, c, [(x + (0.03 if silver else 0), y_, z, r * (0.62 if silver else 1.0)) for x, y_, z, r in pts], self.SILVER if silver else self.HAIR, "hair", 1.0 if silver else 0.92 + 0.08 * (i % 3), 0.5))
        return out

    def antlers(self):
        out, H = [], self.H
        band = [(*H.h(*(self.on(a, 0.400 + 0.030 * math.cos(math.radians(a)), 1.27 - 0.12 * math.cos(math.radians(a))))), 0.0062) for a in np.linspace(-150, 150, 25)]
        out.append(strand("head", band, [GOLD, SHINE, GOLD], 5, 0.6, (0, 0, 1)))
        m = vec(*H.h(0.345, 0, 0.440))
        out.append(strand("head", [(*(m - UP * 0.030), 0.002), (*m, 0.011), (*(m + UP * 0.046 - vec(0.006, 0, 0)), 0.001)], [GOLD, SHINE], 4, 0.6, (1, 0, 0)))
        bone = [GOLD, mix(GOLD, CREAM, 0.6), CREAM, WHITE]
        for s in (1, -1):
            g = lambda rows: [(*H.h(x, s * y, z), r) for x, y, z, r in rows]
            out.append(strand("head", g([(0.20, 0.250, 0.430, 0.012), (0.17, 0.330, 0.530, 0.0125), (0.13, 0.440, 0.640, 0.0115), (0.08, 0.500, 0.780, 0.010), (0.05, 0.470, 0.930, 0.008), (0.06, 0.400, 1.080, 0.001)]), bone, 6, 0.9))
            for rows in ([(0.15, 0.385, 0.585, 0.009), (0.18, 0.390, 0.700, 0.0075), (0.19, 0.350, 0.800, 0.001)], [(0.09, 0.495, 0.740, 0.009), (0.06, 0.590, 0.830, 0.0075), (0.05, 0.620, 0.960, 0.001)], [(0.06, 0.490, 0.880, 0.0075), (0.02, 0.570, 0.990, 0.006), (0.02, 0.580, 1.090, 0.001)], [(0.19, 0.280, 0.470, 0.0095), (0.24, 0.240, 0.580, 0.007), (0.26, 0.170, 0.660, 0.001)]):
                out.append(strand("head", g(rows), bone[1:], 5, 0.9))
            for a in (22, 52):
                p = vec(*H.h(*self.on(s * a, 0.43, 1.15)))
                out.append(strand("head", [(*(p - UP * 0.010), 0.002), (*p, 0.008), (*(p + UP * 0.030), 0.001)], [GOLD, SHINE], 4, 0.7))
        return out

    def outfit(self, solid):
        ivory, inner, edge = self.CLOTH[1] * 0.94, IVORY * 0.78, GOLD
        point = lambda u: 0.20 * smooth(0.22, 0.0, np.minimum(u, 1 - u)) ** 1.5
        made = [self.gown("gown", 40, 320, 1.030, 0.210, 0.165, 0.026, 32, (0, 0.06, 0.2, 0.4, 0.6, 0.8, 0.95, 1), (ivory, inner, edge), 0.024, point, 0.012, 0.022)]
        x = lambda y, z: float(solid.front(y, z, start=0.5)[0])
        def tip(s):  # two points of the bodice
            def f(u, v):
                a = np.radians(3 + 62 * u) * s
                z = 1.065 - (0.055 + 0.115 * np.sin(np.clip(u * 1.9, 0, 1) * math.pi * 0.5 + (u > 0.53) * (u - 0.53) * 2.6)) * v
                return self.ring(a, np.maximum(z, self.torso[0][0]), 0.026 + 0.012 * v) * vec(1, 1, 0) + np.outer(z, UP)
            return f
        for s in (1, -1):
            made.append(cloth("belt", tip(s), 8, (0, 0.5, 0.9, 1), 0.012, ivory * 1.02, inner, edge, s > 0))
            made.append(Piece("belt", *rope([(x(s * y, z) + 0.004, s * y, z, 0.0048) for y, z in ((0.014, 1.07), (0.014, 1.20), (0.014, 1.32), (0.026, 1.385), (0.046, 1.440))], 4)[:2], GOLD))
            for k, line in enumerate((((0.060, 1.420), (0.090, 1.395), (0.118, 1.405), (0.108, 1.430), (0.090, 1.420)), ((0.070, 1.110), (0.090, 1.150), (0.078, 1.190), (0.060, 1.175)), ((0.135, 1.350), (0.140, 1.300), (0.120, 1.255), (0.100, 1.270)))):
                made.append(Piece("belt", *rope([(x(s * y, z) + 0.003, s * y, z, 0.0032 if 0 < i < len(line) - 1 else 0.001) for i, (y, z) in enumerate(line)], 4)[:2], GOLD * 1.02))
            for i in range(4):  # embroidery near the corners of the train
                p, o = self.at(s * (50 + 9 * i), 0.44 - 0.03 * i, 0.148)
                side = np.cross(UP, o) * s
                made.append(strand("gown", [(*(p - side * 0.03 + o * 0.006), 0.001), (*(p + UP * 0.04 + o * 0.010), 0.006), (*(p + side * 0.035 + UP * 0.02 + o * 0.006), 0.001)], [GOLD, SHINE], 4, 0.6))
        for i in range(4):  # golden clasps
            z = 1.110 + 0.066 * i
            for s in (1, -1):
                made.append(strand("belt", [(x(s * y, z) + 0.006, s * y, z, r) for y, r in ((0.003, 0.0055), (0.022, 0.0075), (0.040, 0.0055), (0.052, 0.0095), (0.064, 0.001))], [GOLD, SHINE, GOLD], 4, 0.7, (1, 0, 0)))
        made.append(self.stand(0.068, 0.082, (ivory, inner, edge), 36, 0.018, 1.452, "belt", 0.03))
        made.append(self.strap(lambda a: 1.058 + 0.0 * a, 0.009, 0.034, 0.030, GOLD * 0.95, GOLD * 0.7))
        # a chain from shoulder to shoulder
        pts = [(x(y, z) + 0.008, y, z, 0.0042) for y, z in ((-0.135, 1.425), (-0.090, 1.372), (-0.040, 1.348), (0.0, 1.342), (0.040, 1.350), (0.075, 1.375))]
        made.append(Piece("belt", *rope(pts, 5)[:2], SHINE * 0.95))
        # the guard of the right shoulder
        a, e, w = self.arms["r"]
        d = unit(e - a)
        side = unit((0.25, -1, 0.18))
        for i in range(4):
            q = a + d * (-0.030 + 0.046 * i)
            made.append(plate("arm_r", q, q + d * 0.066, 0.078 - 0.004 * i, 0.084 - 0.005 * i, side, 84, 7, mix(GOLD, LEATHER, 0.16), SHINE * 0.95, 0.010))
        made.append(plate("arm_r", a - d * 0.095 + vec(0, 0.020, 0), a - d * 0.005, 0.044, 0.084, side, 100, 8, mix(GOLD, LEATHER, 0.10), SHINE, 0.010))
        made.append(button("arm_r", a + vec(0.078, 0.014, 0.008), (1, -0.25, 0.2), 0.022, SHINE, 0.012, 8))
        for name, s in (("l", 1), ("r", -1)):  # guards of the forearms
            a, e, w = self.arms[name]
            d = unit(w - e)
            p, q = e + (w - e) * 0.34, e + (w - e) * 0.90
            made.append(Piece("fore_" + name, *rope([(*(p - d * 0.01), 0.046), (*((p + q) / 2), 0.041), (*(q + d * 0.005), 0.035)], 9)[:2], LEATHER * 1.5))
            made.append(plate("fore_" + name, q, p - d * 0.045, 0.040, 0.056, (0.6, s * 0.8, 0.1), 112, 9, mix(GOLD, LEATHER, 0.12), SHINE, 0.010))
            made.append(hoop("fore_" + name, e + (w - e) * 0.60, d, 0.0415, 0.006, 9, 4, LEATHER * 1.9, False, 1.8))
        return made

    def staff(self):
        c, u = self.hold, self.axis
        at = lambda z: c + u * (z - c[2])
        out = [Piece("staff", *rope([(*at(z), r) for z, r in ((0.075, 0.0095), (0.50, 0.0112), (0.94, 0.0120), (1.14, 0.0120))], 8)[:2], CREAM * 0.97)]
        out.append(Piece("staff", *rope([(*at(0.002), 0.002), (*at(0.045), 0.014), (*at(0.070), 0.017), (*at(0.085), 0.012)], 8)[:2], GOLD))
        for z in (0.90, 0.955, 1.130):
            out.append(hoop("staff", at(z), u, 0.0135, 0.0055, 9, 4, GOLD, False, 1.5))
        for k in (0, math.pi):  # two roots that twist up to the ring
            out.append(strand("staff", [(*(at(z) + vec(math.cos(q + k), math.sin(q + k), 0) * r), w) for z, q, r, w in ((1.120, 0.0, 0.012, 0.006), (1.150, 1.2, 0.017, 0.008), (1.185, 2.4, 0.018, 0.008), (1.215, 3.4, 0.024, 0.006), (1.240, 3.9, 0.046, 0.001))], [GOLD, SHINE, GOLD], 5, 1.0))
        m = at(1.288)
        out.append(hoop("staff", m, (1, 0.25, 0), 0.062, 0.0095, 16, 5, SHINE * 0.92))
        for q in (-2.3, -0.84, math.pi / 2):
            s = unit(np.cross(unit((1, 0.25, 0)), UP))
            o = -s * math.cos(q) + UP * math.sin(q)
            out.append(strand("staff", [(*(m + o * 0.064), 0.009), (*(m + o * 0.100), 0.001)], [GOLD, SHINE], 4, 0.7))
        return out

    tuck = 0.43

    def parts(self):
        skin = self.head()
        sleeve = (0.053, 0.046, 0.040)
        solid = self.jacket("solid", 0.014, 0.45, sleeve, None, 0.062)
        coat = self.jacket("coat", 0.014, 0.45, sleeve, None, 0.062)
        def neck(p):
            return np.maximum(1.372 + 1.9 * np.abs(p[:, 1]) - p[:, 2], 0.02 - p[:, 0]) * 0.5
        coat.cut((neck, vec(0, -0.2, 1.3), vec(0.3, 0.2, 1.7)), 0.0)
        face = self.face(skin)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (coat, 1300, False), (self.legs_to(0.42, -0.004), 520, True), (self.boots_to(0.480, 0.064, 0.94), 900, True), (self.limbs(0.50, 0.95, 0.031), 2000, False)]
        made = face + self.mane() + self.antlers() + self.outfit(solid) + self.staff()
        for s in (1, -1):  # golden tops of the boots, higher in front
            v, f, t = rope([(-0.002, s * 0.106, 0.452, 0.066), (-0.002, s * 0.106, 0.455, 0.073), (-0.002, s * 0.106, 0.500, 0.077), (-0.002, s * 0.106, 0.512, 0.077), (-0.002, s * 0.106, 0.505, 0.062)], 10)
            v = np.array(v)
            for i, p in enumerate(v):
                p[2] += 0.050 * smooth(-0.02, 0.075, p[0]) * (1 if i >= 20 else -0.6)
            part = "shin_" + ("l" if s > 0 else "r")
            made.append(Piece(part, v, f, np.where(((t > 0.55))[:, None], SHINE * 0.9, mix(GOLD, LEATHER, 0.1))))
            made.append(hoop(part, (0.020, s * 0.106, 0.130), unit((0.55, 0, 1)), 0.061, 0.0065, 10, 4, GOLD, False, 1.5))
        return shapes, made, lambda near: [], []

    def weights(self, part, p):
        if part == "staff":
            return {"fore_r": np.ones(len(p), F)}
        return super().weights(part, p)

    def colour(self, part, p, n):
        c = super().colour(part, p, n)
        return c

    def skin_colour(self, part, p, n, blush="#b8584a", lid="#8a5a28"):
        return super().skin_colour(part, p, n, blush, lid)


class Twin(Rival):
    """Averi with feathers for hair, in the same jacket with its colours changed about."""
    SIZE = 0.97
    SKIN = (rgb("#7a4630"), rgb("#dc9e74"))
    MINT = (rgb("#2c7462"), rgb("#7cdcb8"))
    PALE = (rgb("#a89878"), rgb("#f8efd8"))
    VEST, TROUSERS = (rgb("#18161c"), rgb("#3c3840")), (rgb("#18161c"), rgb("#403c44"))
    iris = ("#0e6a52", "#5affc0")
    crop = 1.125
    tuck = 0.37

    def coloured(self, mine, other):
        self.CLOTH, self.LINING = mine, other

    def plume(self, root, way, long, wide, looks, up, droop=0.0, k=1.0):
        """A feather of a few big planes: a ridge in the middle, a sharp end."""
        H, way = self.H, unit(way)
        pts = [root, root + way * long * 0.26, root + way * long * 0.60 - UP * droop * 0.30, root + way * long * 0.86 - UP * droop * 0.75, root + way * long - UP * droop]
        line = [(*H.h(*p), w * H.S) for p, w in zip(pts, (wide * 0.55, wide, wide * 0.95, wide * 0.48, 0.003))]
        return strand("hair", line, looks, 4, 0.28, tuple(unit(up)), k, False, 1, 0.0)

    def outfit(self, solid, side):
        """side: 1 = the long tail is at the left, the ends of the sash at the right."""
        mine, dark, lining = self.CLOTH[1] * 0.95, self.LINING[0], self.LINING[1] * 0.96
        edge, made, u = self.CLOTH[1] * 1.08, [], self.up
        for s in (1, -1):
            rows = [(1.440, 0.060, 0.090), (1.395, 0.060, 0.138), (1.330, 0.062, 0.124), (1.250, 0.062, 0.088), (1.185, 0.062, 0.066)]
            made.append(self.facing(solid, s, [(z + u, a * self.fat_, b * self.fat_) for z, a, b in rows], (lining, dark, lining * 1.04), 0.014))
            for z in (1.150, 1.195):
                y = 0.090 * self.fat_
                x = float(solid.front(s * y, z + u, start=0.5)[0]) + 0.006
                made.append(strand("belt", [(x, s * (y - 0.014), z + u, 0.0045), (x, s * (y + 0.018), z + u, 0.0055), (x - 0.002, s * (y + 0.026), z + u, 0.001)], [GOLD, SHINE], 4, 0.7, (1, 0, 0)))
        made.append(self.stand(0.074 * self.fat_, 0.088, (lining, self.CLOTH[1] * 0.9, edge), 42, 0.034, 1.455, "belt", 0.035))
        def hem(t, v):
            a = np.radians(42 + 276 * t)
            z = (self.crop + 0.018) - 0.026 * v
            return self.ring(a, np.full_like(a, z), 0.030) * vec(1, 1, 0) + np.outer(z, UP)
        made.append(cloth("belt", hem, 22, (0, 0.2, 0.8, 1), 0.012, mine, dark, edge, True))
        # one long tail
        tail = lambda q: 0.62 * np.abs(q - (0.60 if side > 0 else 0.40)) ** 1.1
        a0, a1 = (38, 138) if side > 0 else (-138, -38)
        made.append(self.gown("gown", a0, a1, self.waist, 0.300, 0.150, 0.040, 13, (0, 0.06, 0.2, 0.4, 0.6, 0.8, 0.95, 1), (mine, lining * 0.85, edge), 0.018, tail, 0.012, 0.045))
        # a wide sash with a knot
        sash, shadow = self.LINING[1] * 0.95, self.LINING[0]
        for i, (z, high, tilt) in enumerate(((1.055, 0.026, 0.010), (1.020, 0.026, -0.012), (0.985, 0.022, 0.008))):
            made.append(self.strap(lambda a, z=z, tilt=tilt: z + (self.waist - 1.050) + tilt * np.sin(a * 2 + i), high, 0.042 + 0.003 * i, 0.036, sash * (1.0 - 0.06 * (i % 2)), sash * 0.82))
        p, o = self.at(-side * 52, self.waist - 0.030, 0.056)
        made.append(stone("belt", p, (0.030, 0.030, 0.034), sash * 1.02, 4, None, False, 0.18))
        for i, (deg, long) in enumerate(((-side * 46, 0.36), (-side * 62, 0.42), (-side * 78, 0.30))):
            p, o = self.at(deg, self.waist - 0.040, 0.046)
            made.append(strand("belt", [(*p, 0.016), (*(p + o * 0.030 - UP * long * 0.35), 0.036), (*(p + o * 0.060 - UP * long * 0.75), 0.046), (*(p + o * 0.072 - UP * long), 0.036)], [sash * 0.9, sash, sash * 1.04], 4, 0.20, tuple(o), (1.0, 0.92, 1.0)[i]))
        # half of a medal
        x = lambda y, z: float(self.vest_.front(y, z, start=0.5)[0])
        m = vec(x(0, 1.275 + u) + 0.010, 0, 1.275 + u)
        rim = [(math.cos(q) * 0.032, math.sin(q) * 0.032) for q in np.linspace(math.pi / 2, math.pi * 1.5, 7)] + [(0.008, -0.016), (-0.007, -0.004), (0.010, 0.010), (-0.002, 0.020)]
        v = [m + vec(d, a * -side, b) for d in (0, 0.008) for a, b in rim]
        n = len(rim)
        made.append(Piece("belt", v, [tuple(range(n, 2 * n)), tuple(range(n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], GOLD))
        for s in (1, -1):
            made.append(Piece("belt", *rope([(*(m + vec(0.002, 0, 0.030)), 0.0032), (x(s * 0.026, 1.345 + u) + 0.005, s * 0.026, 1.345 + u, 0.0032), (0.088 * self.fat_, s * 0.046, 1.415 + u, 0.0032), (0.020, s * 0.072, 1.478 + u, 0.0032)], 4)[:2], LEATHER * 1.3))
        return made

    def arm_feathers(self, looks):
        out = []
        for name, s in (("l", 1), ("r", -1)):
            a, e, w = self.arms[name]
            d = unit(w - e)
            way = vec(-0.35, s * 0.55, -0.75)
            o = unit(way - d * float(way @ d))
            for i in range(8):
                t = 0.14 + 0.095 * i
                root = e + (w - e) * t + o * 0.024
                lie = unit(o * 0.55 - d * 1.0)
                long = (0.150 - 0.011 * i) * self.fat_
                out.append(feather("fore_" + name, [(*root, 0.007), (*(root + lie * long * 0.45 + o * 0.006), 0.019), (*(root + lie * long), 0.002)], [q * (0.92 + 0.06 * (i % 3)) for q in looks], tuple(np.cross(d, o)), 3, 0.3, 0.65))
        return out

    def straps(self, tone):
        out = []
        for s in (1, -1):
            part, y = "shin_" + ("l" if s > 0 else "r"), 0.106
            out.append(self.boot_top(s, y, 0.335, 0.440, 0.078 * self.fat_, mix(*self.BOOT, 0.85), self.BOOT[0], 0.016))
            for i in range(4):
                out.append(hoop(part, (-0.003, s * y, 0.155 + 0.046 * i), unit((0.10, 0.34 * (-1) ** i, 1)), 0.0625 * self.fat_, 0.0065, 10, 4, tone, False, 1.9))
            out.append(hoop(part, (0.058, s * (y + 0.004), 0.088), unit((1, 0, 0.60)), 0.060 * self.fat_, 0.0065, 10, 4, tone, False, 1.9))
        return out

    def made_of(self, shapes_vest):
        gap = lambda z: 0.058 * self.fat_ + 0.08 * np.maximum(0, z - 1.32 - self.up)
        sleeve = tuple(r * self.fat_ for r in (0.056, 0.050, 0.049))
        return self.jacket("coat", 0.018, 0.12, sleeve, gap, 0.072 * self.fat_), self.jacket("solid", 0.018, 0.12, sleeve, None, 0.072 * self.fat_)

    def skin_colour(self, part, p, n, blush="#d8684c", lid="#3a6a58"):
        return super().skin_colour(part, p, n, blush, lid)


class Sister(Twin, Woman):
    """It is always her turn."""
    HAIR = [rgb("#16141a"), rgb("#34303a"), rgb("#4a4650")]
    PLUME = [rgb("#1c1a20"), rgb("#3a3640"), rgb("#38a486"), rgb("#6cffcc")]
    BOOT = (rgb("#231a18"), rgb("#5a4640"))
    lashes = "#140e12"
    bust = (0.056, 0.064, 1.292, 0.072, 0.072, 0.074)
    fat_ = 1.0

    def __init__(self):
        Woman.__init__(self)
        self.coloured(self.MINT, self.PALE)
        self.H = Head(0.328, (0.038, 0, 1.684))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.096, 0.046, 0.026, 0.024)
        self.skin, self.neck, self.wide = self.SKIN, 0.044, 0.192
        self.torso = [(0.88, 0.112, 0.160, -0.006), (0.98, 0.100, 0.142, -0.002), (1.08, 0.082, 0.110, 0.002), (1.22, 0.100, 0.140, 0.008), (1.34, 0.106, 0.170, 0.004), (1.43, 0.080, 0.150, -0.008), (1.49, 0.055, 0.086, -0.012)]
        w = self.wide
        self.arms = {"r": (vec(-0.002, -w, 1.392), vec(-0.110, -w - 0.155, 1.195), vec(0.040, -w - 0.022, 1.030)), "l": (vec(-0.002, w, 1.392), vec(0.030, w + 0.145, 1.170), vec(0.150, w + 0.140, 1.375))}
        fist = ((1.45, 1.5, 1.0), (1.5, 1.5, 1.0), (1.5, 1.5, 1.0), (1.55, 1.5, 1.0))
        self.open = {"r": ((0.75, 0.55, -0.35), (-0.25, 0.85, 0.35), ON_HIP, (0.16, 0.06, 0.06, 0.2), 1), "l": ((0.10, 0.25, 1), (0.55, -0.80, 0.0), fist, (0.02, 0.0, 0.0, 0.02), 0)}

    def limbs(self, bare=0.50, k=1.0, root=0.041):
        """Her thumb points at the winner: herself."""
        keep, self.open = self.open, {**self.open}
        d, n, curls, spread, _ = self.open["l"]
        self.open["l"] = (d, n, curls, spread, 1)
        s = super().limbs(bare, k, root)
        self.open = keep
        w = self.arms["l"][2]
        d, n = unit(d), unit(n)
        a = unit(np.cross(d, n))
        c = w + d * 0.046
        way = unit(vec(-0.55, -0.80, 0.25))
        s.add(tube([(*(c + n * 0.006), 0.016), (*(c + n * 0.012 + way * 0.034), 0.0135), (*(c + n * 0.014 + way * 0.066 + UP * 0.006), 0.0125), (*(c + n * 0.014 + way * 0.088 + UP * 0.012), 0.0085)], 4), 0.008)
        return s

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = self.eyes(skin) + H.lashes(front, self.lashes, 1.25, 0.042)
        made += H.line(front, [(0.042, 0.122, 0.011), (0.095, 0.146, 0.016), (0.160, 0.160, 0.012), (0.246, 0.126, 0.002)], "#1e1618", 0.55, 4, 0.004)
        return made + self.lips(front, "#a04038", "#cc6a58", "#4e1a18", 0.118, 0.052)

    def crest(self):
        """Swept back from the brow, mint at the tips."""
        out, rng = [], np.random.default_rng(5)
        for k, (y, n, long) in enumerate(((0.0, 9, 0.60), (0.080, 9, 0.56), (0.160, 9, 0.48), (0.235, 8, 0.38))):
            for s in ((1, -1) if y else (1,)):
                for i in range(n):
                    t = i / (n - 1)
                    q = math.radians(18 + 155 * t)  # over the head from the brow to the nape
                    root = vec(-0.092 + (0.385 - 0.25 * y) * math.cos(q), s * y, 0.140 + 0.345 * math.sin(q) * (1 - 0.45 * y) - 0.16 * max(0, t - 0.75))
                    o = unit(root - vec(-0.092, 0, 0.12))
                    j = rng.uniform(-1, 1, 3)
                    way = o * vec(0.5, 0.8, 0.70) + vec(-0.85, s * y * 1.5, 0.78 - 0.95 * t) + 0.12 * vec(j[0], j[1], j[2])
                    looks = self.PLUME if (i + k) % 2 == 0 else self.PLUME[:2] + [rgb("#46424e"), rgb("#2c6a58")]
                    face = vec(0.1, s * (0.35 + 3.0 * y) * (1 if y or i % 2 else -1), 0.75)
                    out.append(self.plume(root - o * 0.02, way, long * (1 + 0.14 * j[0]) * (0.80 if i == 0 else 1), 0.092, looks, face, 0.05, 0.92 + 0.05 * (i % 3)))
        for s in (1, -1):  # short feathers lie close over the sides
            for i in range(20):
                a, h = s * (34 + 7.0 * i), 0.36 - 0.030 * i + 0.10 * ((i * 3) % 4) / 4
                root = vec(*self.on(a, h, 0.985))
                end = vec(*self.on(a + s * 26, h - 0.10, 1.07))
                mid_ = (root + end) / 2 * 1.02
                out.append(feather("hair", [(*self.H.h(*p), w * self.H.S) for p, w in ((root, 0.030), (mid_, 0.066), (end, 0.004))], [q * (0.9 + 0.1 * (i % 3)) for q in self.HAIR], tuple(unit(root - vec(-0.09, 0, 0.1))), 3, 0.3, 0.7))
        return out

    def parts(self):
        skin = self.head()
        self.vest_ = vest = self.shirt(0.004, 1.335)
        coat, solid = self.made_of(vest)
        face = self.face(skin)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (vest, 480, True), (coat, 1100, False), (self.legs_to(0.36), 500, True), (self.boots_to(0.405, 0.060, 0.94), 840, True), (self.limbs(0.0, 0.94, 0.037), 2100, False)]
        made = face + self.crest() + self.outfit(solid, -1) + self.arm_feathers([self.PLUME[0], self.PLUME[1], self.PLUME[3]]) + self.straps(CREAM * 0.9)
        for name in ("l", "r"):
            made.append(self.cuff(name, 0.18, -0.10, 0.056, 0.061, self.LINING[1] * 0.97, WHITE * 0.98))
        return shapes, made, lambda near: [], []


class Brother(Twin):
    """He would have won too, if he had got up."""
    HAIR = [rgb("#a08e6c"), rgb("#e4d4b0"), rgb("#fff6e0")]
    PLUME = [rgb("#b8a684"), rgb("#f4e8cc"), rgb("#dccdb0"), rgb("#1e1a22")]
    BOOT = (rgb("#8a7c64"), rgb("#efe4cc"))
    TAN_ARM = [rgb("#4a3a34"), rgb("#2a262e"), rgb("#1c1a20")]
    fat_ = 1.14
    still = True

    def __init__(self):
        super().__init__(False)
        self.coloured(self.PALE, self.MINT)
        self.H = Head(0.332, (0.040, 0, 1.742))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.090, 0.026, 0.026, 0.000)
        self.torso = [(0.90, 0.108, 0.146, -0.006), (1.00, 0.100, 0.136, -0.002), (1.11, 0.102, 0.138, 0.002), (1.27, 0.122, 0.178, 0.008), (1.38, 0.120, 0.200, 0.002), (1.47, 0.090, 0.174, -0.010), (1.53, 0.062, 0.100, -0.014)]
        self.up, self.wide, self.skin, self.neck = 0.040, 0.226, self.SKIN, 0.054
        self.waist, self.sleeve, self.palm, self.low_skin = 1.070, 0.064, 1.16, 1.36
        w = self.wide
        self.arms = {"r": (vec(-0.002, -w, 1.430), vec(0.075, -w - 0.075, 1.200), vec(0.238, 0.070, 1.262)), "l": (vec(-0.002, w, 1.430), vec(0.075, w + 0.075, 1.200), vec(0.182, -0.085, 1.215))}
        curl = ((0.20, 0.30, 0.22), (0.22, 0.32, 0.22), (0.24, 0.34, 0.24), (0.28, 0.36, 0.26))
        self.open = {"r": ((-0.16, 1, 0.16), (-1, -0.16, -0.1), curl, (0.16, 0.05, 0.05, 0.16), 1), "l": ((-0.12, -1, 0.14), (-1, 0.12, 0.0), curl, (0.12, 0.04, 0.04, 0.12), 1)}

    def limbs(self, bare=0.50, k=1.0, root=0.041):
        s = Shape("arms", step=0.0024)
        for name, s_ in (("l", 1), ("r", -1)):
            a, e, w = self.arms[name]
            s.add(tube([(*e, root), (*(e + (w - e) * 0.35), root * 1.02), (*(e + (w - e) * 0.75), root * 0.80), (*w, 0.029)], 4), 0.004)
            d, n, curls, spread, _ = self.open[name]
            wrist = vec(w[0], s_ * 1e-3 + w[1], w[2])
            hand(s, wrist, unit(d), n, curls, spread, 1, self.palm)
        return s

    def eyes(self, skin):  # he looks at the sky: her again
        return self.H.eyes([(86, 44, self.eye[0], False), (44, 37, self.iris[0], False), (37, 19, self.iris[1], True), (19, 0, "#160c10", False)], (-0.16, 0.16))

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = self.eyes(skin) + H.lashes(front, "#2a1c16", 1.05)
        for s, lift in ((1, 0.022), (-1, 0.0)):
            made += H.line(front, [(s * y, z + lift, r) for y, z, r in ((0.040, 0.106, 0.013), (0.095, 0.122, 0.018), (0.165, 0.122, 0.015), (0.240, 0.088, 0.003))], "#2c2022", 0.6, 4, 0.004, "eyes", False)
        made += H.line(front, [(-0.100, -0.226, 0.003), (-0.045, -0.232, 0.006), (0.0, -0.230, 0.006), (0.060, -0.216, 0.006), (0.126, -0.178, 0.003)], "#5a2a20", 0.6, 4, 0.004, "eyes", False)
        made += H.line(front, [(-0.070, -0.246, 0.003), (0.0, -0.252, 0.016), (0.050, -0.240, 0.013), (0.092, -0.214, 0.003)], "#c07a5c", 0.9, 4, 0.0, "eyes", False)
        return made + H.line(front, [(0.140, -0.160, 0.004), (0.152, -0.190, 0.001)], "#9a6044", 0.5, 4, 0.000, "eyes", False)

    def crest(self):
        """Never combed; part of it falls over one eye."""
        out, rng, c = [], np.random.default_rng(9), vec(-0.092, 0, 0.12)
        for row, (h, n, long) in enumerate(((0.50, 7, 0.44), (0.40, 13, 0.44), (0.25, 15, 0.42), (0.08, 14, 0.38), (-0.08, 11, 0.32), (-0.20, 9, 0.26))):
            for i in range(n):
                a = (i + 0.5 * (row % 2)) / n * 360
                front = math.cos(math.radians(a))
                if (row >= 2 and front > 0.38) or (row == 1 and front > 0.86):
                    continue
                j = rng.uniform(-1, 1, 4)
                root = vec(*self.on(a, h, 0.97))
                o = unit(root - c)
                way = o * vec(0.75, 0.85, 0.6) + vec(-0.55, 0, 0.55 - 0.22 * row) + 0.20 * vec(j[0], j[1], j[2])
                looks = self.PLUME if (i + row) % 2 else self.PLUME[:2] + [rgb("#fbf0d8"), rgb("#fff6e0")]
                out.append(self.plume(root, way, long * (1 + 0.20 * j[3]), 0.094, looks, o + vec(0.1, 0, 0.3), 0.06 + 0.02 * row, 0.90 + 0.05 * ((i * 3 + row) % 4)))
        for i in range(26):  # close to the head, from every side
            a, h = i * 137.5 % 360, 0.44 - 0.62 * (i / 26)
            if h < 0.30 and math.cos(math.radians(a)) > 0.35:
                continue
            root, end = vec(*self.on(a, h, 0.985)), vec(*self.on(a + 8, h - 0.26, 1.08))
            out.append(feather("hair", [(*self.H.h(*p), w * self.H.S) for p, w in ((root, 0.040), ((root + end) / 2 * 1.03, 0.100), (end, 0.004))], [q * (0.88 + 0.08 * (i % 3)) for q in self.HAIR], tuple(unit(root - c)), 3, 0.3, 0.7))
        for i, (y0, y1, z1, x1, tone) in enumerate(((0.02, 0.150, -0.030, 0.385, 1), (0.06, 0.215, 0.000, 0.350, 0), (0.10, 0.270, -0.060, 0.270, 1), (-0.03, 0.075, 0.120, 0.400, 0), (-0.07, -0.110, 0.190, 0.370, 0), (-0.12, -0.205, 0.130, 0.315, 1), (-0.15, -0.270, 0.020, 0.225, 0))):  # the fringe
            pts = [(0.170, y0, 0.440, 0.045), (0.325, y0 + (y1 - y0) * 0.30, 0.440, 0.070), (x1 + 0.02, y0 + (y1 - y0) * 0.75, (0.40 + z1) / 2 + 0.05, 0.062), (x1, y1, z1, 0.003)]
            looks = [self.PLUME[0], self.PLUME[1], self.PLUME[1], self.PLUME[3] if tone else rgb("#e8d8b4")]
            out.append(strand("hair", [(*self.H.h(*p[:3]), p[3] * self.H.S) for p in pts], looks, 4, 0.35, (1, 0, 0.5), 1.0, False, 1, 0.0))
        return out

    def parts(self):
        skin = self.head()
        self.vest_ = vest = self.shirt(0.004, 1.375)
        coat, solid = self.made_of(vest)
        face = self.face(skin)
        boots = Shape("boots", step=0.0036)
        for y in (1, -1):
            boot(boots, y * 0.106, 1.04, 0.405, 0.066)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (vest, 480, True), (coat, 1100, False), (self.legs_to(0.36), 500, True), (boots, 840, True), (self.limbs(0.0, 1.06, 0.042), 2200, False)]
        made = face + self.crest() + self.outfit(solid, 1) + self.arm_feathers(self.TAN_ARM) + self.straps(rgb("#3a342e"))
        for name in ("l", "r"):
            made.append(self.cuff(name, 0.27, 0.07, 0.060, 0.066, self.CLOTH[1] * 1.0, WHITE * 0.98))
        return shapes, made, lambda near: [], []

    def unseen(self, part, p):
        if part == "trousers":
            return (p[:, 2] < self.tuck) | (p[:, 2] > 1.0)
        return super().unseen(part, p)
