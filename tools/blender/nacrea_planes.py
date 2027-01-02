"""Nacrea, the keeper of the lighthouse of Nereth: a Nerai in mother-of-pearl, with kelp for hair and a spyglass that has seen
everything. Used by make_planes.py."""
import math
import numpy as np
from planes_kit import *
from rivals import Woman
from merchants import *
from tidara_planes import scallop

PEARLS = (rgb("#b0a0c0"), rgb("#f4e4f0"), rgb("#ffffff"))
WEB, WEB_L = rgb("#c8607c"), rgb("#8ff0e0")
GOLD_, SHINE_ = rgb("#b8843a"), rgb("#ffe09a")


class Nacrea(Woman):
    HELD = {"glass": ("arms",)}
    SKIN = (rgb("#3a6a94"), rgb("#8cc6e0"))
    CLOTH = (rgb("#8f86b0"), rgb("#dccfe0"))
    TROUSERS = (rgb("#123a48"), rgb("#2c7078"))
    BOOT = (rgb("#3a2a30"), rgb("#8a6a5c"))
    HAIR = [rgb("#082c38"), rgb("#0f5a62"), rgb("#2fa898")]
    iris, lashes = ("#0a8a92", "#7ffff0"), "#0a1c2c"
    eye = ("#e4fbff",)
    bust = (0.056, 0.067, 1.294, 0.075, 0.075, 0.077)

    def __init__(self):
        super().__init__()
        self.H = Head(0.324, (0.038, 0, 1.684))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.096, 0.038, 0.027, 0.026)
        self.skin, self.neck, self.wide = self.SKIN, 0.045, 0.202
        self.torso = [(0.88, 0.114, 0.166, -0.006), (0.98, 0.101, 0.146, -0.002), (1.08, 0.082, 0.112, 0.002), (1.22, 0.100, 0.142, 0.008), (1.34, 0.107, 0.177, 0.004), (1.43, 0.082, 0.157, -0.008), (1.49, 0.056, 0.088, -0.012)]
        w = self.wide
        self.axis = unit((0.80, 0.34, 0.50))
        self.hold = vec(0.300, -w - 0.045, 1.165)
        wrist = self.take("r", self.hold, self.axis, 0.0200, (-0.3, -0.9, 0.2), (-0.7, -0.3, -0.4))
        self.arms = {"l": (vec(-0.004, w, 1.400), vec(-0.055, w + 0.120, 1.175), vec(0.020, w + 0.165, 0.950)), "r": (vec(-0.004, -w, 1.400), vec(0.010, -w - 0.130, 1.165), wrist)}
        self.open = {"l": ((0.16, 0.14, -1), (0.10, -1, 0.0), ((0.12, 0.14, 0.12), (0.16, 0.20, 0.16), (0.22, 0.28, 0.2), (0.30, 0.36, 0.3)), (0.20, 0.07, 0.07, 0.24), 1)}

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = self.eyes(skin) + H.lashes(front, self.lashes, 1.35, 0.046)
        made += H.line(front, [(0.046, 0.118, 0.010), (0.094, 0.142, 0.014), (0.155, 0.154, 0.010), (0.240, 0.124, 0.002)], "#0c3444", 0.5, 4, 0.004)
        made += self.lips(front, "#7a3a68", "#c4688c", "#2c1838", 0.112, 0.036)
        for s in (1, -1):  # pale scales under the eyes
            for y, z, r in ((0.150, -0.095, 0.010), (0.180, -0.070, 0.012), (0.208, -0.042, 0.009)):
                made.append(button("eyes", vec(*H.h(float(front(s * y, z)) + 0.001, s * y, z)), (1, s * 0.6, 0), r * H.S, rgb("#c8fff6"), 0.002, 5))
        return made

    def ears(self):
        """Great fans of fin: a rosy web that turns aqua at its edge, between four ribs."""
        out = []
        for s in (1, -1):
            root = vec(*self.H.h(-0.050, s * 0.275, -0.010))
            ways = [unit((-0.40, s * 0.62, 0.92)), unit((-0.42, s * 0.95, 0.38)), unit((-0.36, s * 0.98, -0.18)), unit((-0.20, s * 0.72, -0.72))]
            longs, m = [0.230, 0.195, 0.145, 0.105], 4
            roots = np.array([root + (ways[0] - ways[-1]) * 0.024 * (0.5 - i / (m - 1)) for i in range(m)], F)
            tips = np.array([r + w * l for r, w, l in zip(roots, ways, longs)], F)
            def web(u, v, roots=roots, tips=tips):
                q = u * (m - 1)
                i = np.minimum(q.astype(int), m - 2)
                t = (q - i)[:, None]
                a, b = roots[i] * (1 - t) + roots[i + 1] * t, tips[i] * (1 - t) + tips[i + 1] * t
                return a + (b - a) * v[:, None] * (1 - 0.32 * np.sin(t * math.pi) * v[:, None])
            p = cloth("eyes", web, 12, (0, 0.35, 0.7, 1), 0.005, WEB, WEB, WEB_L)
            far = np.linalg.norm(np.array([p.v[list(f)].mean(0) for f in p.f]) - root, axis=1) / 0.17
            p.c = mix(WEB, WEB_L, np.clip(far * 1.1 - 0.1, 0, 1)[:, None])
            out.append(p)
            for i, (a, b) in enumerate(zip(roots, tips)):
                out.append(strand("eyes", [(*(a - ways[i] * 0.012), 0.012), (*(a * 0.6 + b * 0.4), 0.0085), (*b, 0.0045), (*(b + ways[i] * 0.022), 0.0005)], [self.SKIN[1] * 0.8, self.SKIN[1], WHITE], 5, 0.9))
            at = vec(*self.H.h(0.020, s * 0.285, -0.175))
            out += [orb("eyes", at, 0.0085, *PEARLS, sides=6, rows=4), orb("eyes", at - vec(0, 0, 0.027), 0.0155, *PEARLS, sides=7, rows=5)]
        return out

    def mane(self):
        """Kelp: long waves on the back, one part over the left shoulder, pearls between them, and a crest of fin on the top."""
        out, rng, c = self.crown(), np.random.default_rng(14), vec(-0.092, 0, 0.10)
        for s in (1, -1):
            for i in range(9):
                a0, far = 18 + i * 19, 96 + i * 10
                j = rng.uniform(-1, 1, 3)
                rows = [(s * a0, 0.470, 0.94, 0.060), (s * (a0 + 5), 0.490, 1.06, 0.096), (s * (a0 + (far - a0) * 0.45), 0.340, 1.10, 0.116), (s * (a0 + (far - a0) * 0.85), 0.080, 1.12, 0.118), (s * far, -0.170, 1.12, 0.108), (s * (far + 6), -0.42, 1.10, 0.100)]
                pts = [(*self.on(a, h, k), r) for a, h, k, r in rows]
                end = vec(*pts[-1][:3])
                x, y = -0.50 - 0.06 * (i % 2), s * (0.46 - 0.047 * i)
                for n, (z, r, k) in enumerate(((-0.72, 0.104, 0.75), (-1.06, 0.100, 1.0), (-1.42, 0.084, 1.06), (-1.76 - 0.14 * j[0], 0.004, 1.12))):
                    wave = 0.060 * (-1) ** (n + i)
                    pts.append((end[0] + (x - end[0]) * min(1, k * 1.1) - 0.05 * (k - 0.75) - abs(wave) * 0.4, end[1] + (y - end[1]) * k + wave, z, r))
                out.append(lock(self.H, c, pts, self.HAIR, "hair", 0.86 + 0.10 * ((i * 3) % 4), 0.46, (-1, s * 0.4, 0.1) if i > 5 else None))
                if i % 2 == 1:
                    for p in (pts[5], pts[7]):
                        o = unit(vec(-1, s * (0.6 - 0.05 * i), 0))
                        out.append(orb("hair", vec(*self.H.h(*p[:3])) + o * p[3] * self.H.S * 0.75, 0.0125 if p is pts[5] else 0.009, *PEARLS, sides=6, rows=4))
        for i in range(7):
            y = (i - 3) * 0.095
            out.append(lock(self.H, c, [(-0.22, y * 0.6, 0.545, 0.070), (-0.42, y * 0.8, 0.430, 0.110), (-0.52, y, 0.16, 0.118), (-0.53, y, -0.20, 0.110), (-0.55, y + 0.05, -0.70, 0.108), (-0.60, y * 1.1 - 0.05, -1.25, 0.092), (-0.62, y * 1.15 + 0.05, -1.82 + 0.07 * (i % 3), 0.004)], self.HAIR, "hair", 0.86 + 0.10 * (i % 3), 0.46, (-1, 0, 0.1)))
        for i in range(6):  # over the left shoulder
            y, k = 0.300 + 0.040 * i, 0.045 * (-1) ** i
            pts = [(0.17 - 0.03 * i, 0.10 + 0.02 * i, 0.455, 0.040), (0.140 - 0.03 * i, 0.240 + 0.01 * i, 0.345, 0.070), (0.08 - 0.03 * i, 0.335, 0.10, 0.074), (0.05 - 0.02 * i, 0.345, -0.20, 0.072), (0.07, y + 0.02 + k, -0.50, 0.074), (0.20 - 0.015 * i, y + 0.01 - k, -0.80, 0.074), (0.24 - 0.02 * i, y - 0.02 + k, -1.10, 0.056), (0.22 - 0.02 * i, y - 0.03 - k, -1.36 - 0.05 * (i % 3), 0.003)]
            out.append(lock(self.H, c, pts, self.HAIR, "hair", 0.92 + 0.10 * (i % 3), 0.5))
        for y in (0.33, 0.40):
            out.append(orb("hair", vec(*self.H.h(0.265, y, -0.72)), 0.012, *PEARLS, sides=6, rows=4))
        # the crest
        ribs = [((0.215, 0.440), (0.30, 1.0), 0.13), ((0.110, 0.530), (0.10, 1.0), 0.19), ((-0.030, 0.570), (-0.22, 1.0), 0.20), ((-0.170, 0.545), (-0.55, 1.0), 0.17), ((-0.300, 0.450), (-0.95, 0.9), 0.12)]
        roots = np.array([self.H.h(x, 0, z) for (x, z), _, _ in ribs], F)
        ways = np.array([unit((d[0], 0, d[1])) for _, d, _ in ribs], F)
        tips = roots + ways * np.array([l for *_, l in ribs])[:, None] * 0.62
        def web(u, v):
            q = u * 4
            i = np.minimum(q.astype(int), 3)
            t = (q - i)[:, None]
            a, b = roots[i] * (1 - t) + roots[i + 1] * t, tips[i] * (1 - t) + tips[i + 1] * t
            return a + (b - a) * v[:, None] * (1 - 0.34 * np.sin(t * math.pi) * v[:, None])
        p = cloth("hair", web, 12, (0, 0.4, 0.75, 1), 0.005, WEB, WEB, WEB_L)
        mid = np.array([p.v[list(f)].mean(0) for f in p.f])
        p.c = mix(WEB, WEB_L, np.clip((mid[:, 2] - self.H.h(0, 0, 0.56)[2]) / 0.10, 0, 1)[:, None])
        out.append(p)
        for a, w, b in zip(roots, ways, tips):
            out.append(strand("hair", [(*(a - w * 0.01), 0.011), (*(a * 0.5 + b * 0.5), 0.008), (*(b + w * 0.014), 0.0006)], [self.SKIN[1] * 0.8, self.SKIN[1], WHITE], 5, 0.9))
        # a thread of pearls over the brow
        for i, a in enumerate(np.linspace(-62, 62, 13)):
            p = vec(*self.H.h(*self.on(a, 0.375 - 0.045 * math.cos(math.radians(a)), 1.13)))
            out.append(orb("hair", p, 0.0078 if i != 6 else 0.0150, *PEARLS, sides=6, rows=4))
        return out

    def outfit(self, solid):
        pearl, sea, edge = self.CLOTH[1] * 0.92, rgb("#1f7f8c"), GOLD_
        x = lambda y, z: float(solid.front(y, z, start=0.5)[0])
        wave = lambda u: 0.34 * smooth(0.30, 0.0, np.minimum(u, 1 - u)) ** 1.3 + 0.018 * np.sin(u * 60)
        made = [self.gown("gown", 30, 330, 1.040, 0.080, 0.235, 0.022, 40, (0, 0.06, 0.2, 0.38, 0.56, 0.74, 0.90, 0.97, 1), (pearl, sea, edge), 0.034, wave, 0.012, 0.020)]
        g = made[0]  # mother-of-pearl: every fold has another colour
        mid = np.array([g.v[list(f)].mean(0) for f in g.f])
        a = np.arctan2(mid[:, 1], mid[:, 0])
        outside = np.abs(g.c - pearl).sum(1) < 0.02
        sheen = 0.5 + 0.5 * np.sin(a * 7 + mid[:, 2] * 5)
        tone = mix(mix(rgb("#d4c4dc"), rgb("#90c8d0"), sheen[:, None]), rgb("#58a8b4"), smooth(0.55, 0.06, mid[:, 2].astype(F))[:, None] * 0.75)
        g.c = np.where(outside[:, None], tone, g.c).astype(F)
        for s in (1, -1):  # shells over the hips, one on another
            for i in range(5):
                p, o = self.at(s * (34 + 30 * i), 1.020 - 0.012 * i, 0.034)
                made.append(scallop("belt", p - UP * 0.045, o, UP * -1, 0.060, mix(rgb("#e8c8c0"), rgb("#c8d8e4"), np.float32(i / 4))))
        made.append(self.strap(lambda a: 1.062 + 0.0 * a, 0.010, 0.032, 0.028, rgb("#a8824c"), rgb("#7a5a34")))
        made.append(self.strap(lambda a: 1.040 - 0.018 * np.sin(a), 0.008, 0.038, 0.034, rgb("#c09a60"), rgb("#8a683c")))
        b = vec(x(0.05, 1.05) + 0.030, 0.050, 1.045)
        made.append(Piece("belt", *rope([(*(b + vec(0, -0.022, 0.01)), 0.012), (*(b + vec(0.012, 0, 0)), 0.018), (*(b + vec(0, 0.022, -0.008)), 0.012)], 6)[:2], rgb("#c09a60")))
        for d in (-0.012, 0.016):
            q = b + vec(0.006, d, -0.015)
            made.append(Piece("belt", *rope([(*q, 0.0075), (*(q + vec(0.014, d, -0.12)), 0.007), (*(q + vec(0.010, d * 1.5, -0.25 - 2 * d)), 0.0075), (*(q + vec(0.010, d * 1.5, -0.285 - 2 * d)), 0.011)], 5)[:2], rgb("#b89058")))
        for s in (1, -1):  # the edge of the bodice and its clasps
            made.append(Piece("belt", *rope([(x(s * y, z) + 0.004, s * y, z, 0.0050) for y, z in ((0.006, 1.10), (0.006, 1.22), (0.007, 1.33), (0.022, 1.385), (0.046, 1.438))], 4)[:2], GOLD_))
        for i in range(4):
            z = 1.115 + 0.064 * i
            made.append(orb("belt", vec(x(0, z) + 0.006, 0, z), 0.0095, *PEARLS, sides=7, rows=4))
        # a collar like an open shell
        u0, n = self.up, 9
        def f(t, v):
            a = np.radians(52 + 256 * t)
            rib = 1 + 0.10 * np.sin(t * n * math.tau) * v
            far = 0.062 + 0.075 * v ** 1.2
            return np.stack([-0.014 + np.cos(a) * far * rib, np.sin(a) * far * 1.15 * rib, 1.452 + u0 + (0.085 + 0.035 * np.sin(t * math.pi)) * v * (0.75 + 0.25 * rib)], 1)
        made.append(cloth("belt", f, 36, (0, 0.45, 0.88, 1), 0.008, rgb("#ecd8dc"), rgb("#4aa8b0"), GOLD_, True))
        for k, (low, n_) in enumerate(((1.376, 11), (1.318, 15))):  # two strings of pearls
            for i in range(n_):
                t = i / (n_ - 1) * 2 - 1
                y, z = t * (0.074 + 0.022 * k), low + (1.446 - low) * abs(t) ** 1.7
                made.append(orb("belt", vec(x(y, z) + 0.007, y, z), 0.0078 if i != n_ // 2 else 0.0135, *PEARLS, sides=6, rows=4))
        for name, s in (("l", 1), ("r", -1)):
            a, e, w = self.arms[name]
            d = unit(e - a)
            for i in range(3):  # shoulders of small shells
                made.append(scallop("arm_" + name, a + d * (-0.005 + 0.040 * i) + vec(0.0, s * (0.056 - 0.002 * i), 0.030 - 0.012 * i), (0.45, s, 0.55 - 0.25 * i), d * -1, 0.056 - 0.006 * i, (rgb("#f2dcd8"), rgb("#d8c4e0"), rgb("#b8dce0"))[i]))
            d = unit(w - e)
            made.append(Piece("fore_" + name, *rope([(*(e + d * 0.01), 0.046), (*(e + (w - e) * 0.45), 0.052), (*(e + (w - e) * 0.62), 0.066), (*(e + (w - e) * 0.60), 0.048)], 10)[:2], rgb("#d8dce8")))
            made.append(hoop("fore_" + name, e + (w - e) * 0.80, d, 0.033, 0.0055, 9, 4, GOLD_, False, 1.5))
            made.append(orb("fore_" + name, e + (w - e) * 0.80 + unit(vec(0.5, s, 0.2)) * 0.036, 0.0095, *PEARLS, sides=6, rows=4))
        return made

    def glass(self):
        """A brass spyglass of three parts, a little pulled out."""
        c, u = self.hold, self.axis
        out = []
        for a, b, r, tone in ((-0.075, 0.074, 0.0185, rgb("#6a3a30")), (0.070, 0.158, 0.0215, GOLD_), (-0.150, -0.070, 0.0150, GOLD_)):
            out.append(Piece("glass", *rope([(*(c + u * a), r), (*(c + u * b), r)], 9)[:2], tone))
        for z, r in ((0.074, 0.0225), (0.158, 0.0245), (-0.072, 0.0190), (-0.150, 0.0175)):
            out.append(hoop("glass", c + u * z, u, r, 0.0045, 10, 4, SHINE_, False, 1.3))
        out.append(button("glass", c + u * 0.159, u, 0.019, rgb("#a8fff4"), 0.003, 9))
        return out

    tuck = 0.43

    def parts(self):
        skin = self.head()
        sleeve = (0.052, 0.046, 0.042)
        solid = self.jacket("solid", 0.013, 0.20, sleeve, None, 0.062)
        coat = self.jacket("coat", 0.013, 0.20, sleeve, None, 0.062)
        def neck(p):
            return np.maximum(1.376 + 1.7 * np.abs(p[:, 1]) - p[:, 2], 0.02 - p[:, 0]) * 0.5
        coat.cut((neck, vec(0, -0.2, 1.3), vec(0.3, 0.2, 1.7)), 0.0)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (coat, 1300, False), (self.legs_to(0.42, -0.004), 520, True), (self.boots_to(0.480, 0.062, 0.94), 900, True), (self.limbs(0.30, 0.95, 0.036), 2100, False)]
        made = self.face(skin) + self.ears() + self.mane() + self.outfit(solid) + self.glass()
        for s in (1, -1):
            made.append(self.boot_top(s, 0.106, 0.440, 0.500, 0.068, rgb("#c8b0a0"), rgb("#4a3438"), 0.006))
        return shapes, made, lambda near: [], []

    def weights(self, part, p):
        if part == "glass":
            return {"fore_r": np.ones(len(p), F)}
        return super().weights(part, p)

    def skin_colour(self, part, p, n, blush="#7a6ab8", lid="#2a4a8a"):
        return super().skin_colour(part, p, n, blush, lid)


ONE = Nacrea()
DYED, HELD, SIZE = ONE.DYED, ONE.HELD, ONE.SIZE
parts, colour, skeleton, weights, unseen = ONE.parts, ONE.colour, ONE.skeleton, ONE.weights, ONE.unseen
