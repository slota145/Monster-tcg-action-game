"""The merchants of the town in clean planes, drawn after art/koncepty/kupcy.jpg: Fela (Gorrun, cards), Master Needle (Lumeni,
clothes) and Aunt Gossip (Averi, letters). Brasa (Embari, the smith of Cyndra) after embari.jpg. They stand on the body of the keeper. Used by fela_, igielka_ and plotka_planes.py."""
import math
import numpy as np
from keeper import BRASS, DARK, GOLD, LEATHER, SHINE, TAN, UP, WHITE, Keeper
from planes_kit import Head, Piece, Rock, boot, buckle, button, cloth, ear, feather, free, gash, grin, grip, hand, hew, hoop, limb_weights, leg_weights, lock, pouch, rope, shade, strand
from sculpt import F, Shape, ball, loft, mix, rgb, smooth, tube, unit, vec

PAPER, PAPER_L = rgb("#c9ab78"), rgb("#f4e6c4")
LEAF, LEAF_L = rgb("#3f7a34"), rgb("#9cc85a")


class Merchant(Keeper):
    DYED = {}
    CLOTH = (rgb("#1d4c58"), rgb("#3f96a0"))  # the dark and the pale side of the coat
    BOOT = (LEATHER, TAN)
    HAIR = [rgb("#1e1210"), rgb("#3f2822"), rgb("#6e4a3a")]
    lashes, brows, lips = "#1e120e", "#2a1a14", ("#8a3c34", "#b45a4e")
    iris = ("#2c1408", "#9a5a20")
    fist = ()  # hands that hold something: (name, point, axis, radius, out, way)
    big = 1.0

    def gown(self, part, a0, a1, top, low, wide, more, n, rows, looks, folds=0.022, edge=None, thick=0.012, rim=0.0, seed=0.0):
        """Cloth from the waist down between two angles (degrees); wide = how far it stands away at its end, edge(u) = how much shorter it is there."""
        def f(u, v):
            a = np.radians(a0 + (a1 - a0) * u)
            end = low + (edge(u) if edge else 0.0)
            z = top - (top - end) * v
            fall = np.clip((top - z) / (top - low), 0, 1)
            fold = (np.sin(a * 9.0 + seed) * 0.6 + np.sin(a * 5.0 + 1.0 + seed) * 0.4) * smooth(0.10, 0.9, fall)
            p = self.ring(a, np.maximum(z, self.torso[0][0]), more)
            r = wide * fall ** 0.95 + folds * fold
            return np.stack([p[:, 0] + np.cos(a) * r, p[:, 1] + np.sin(a) * r, z], 1)
        return cloth(part, f, n, rows, thick, looks[0], looks[1], looks[2], a1 > a0, rim)

    def strap(self, z_of, high, front, behind, colour, edge, n=34):
        """A belt that lies higher in front, where there is more under it."""
        def f(u, v):
            a = u * math.tau
            z = z_of(a) + high * (1 - 2 * v)
            return self.ring(a, np.maximum(z, self.torso[0][0]), behind + (front - behind) * smooth(-0.1, 0.5, np.cos(a))) * vec(1, 1, 0) + np.outer(z, UP)
        return cloth("belt", f, n, (0, 0.14, 0.86, 1), 0.012, colour, DARK, edge, False)

    def limbs(self, bare=0.50, k=1.0, root=0.041):
        """Hands, and as much of the forearm as is bare."""
        s = Shape("arms", step=0.0022)
        held = {one[0]: one[1:] for one in self.fist}
        for name in ("l", "r"):
            a, e, w = self.arms[name]
            p = e + (w - e) * bare
            s.add(tube([(*p, root * k), (*(p + (w - p) * 0.35), root * k * 0.98), (*w, 0.026 * k)], 2), 0.02)
            if name in held:
                c, axis, r, out, way = held[name]
                grip(s, c, axis, r, out, self.palm, way)
            else:
                d, n, curls, spread, thumb = self.open[name]
                hand(s, w, unit(d), n, curls, spread, thumb, self.palm)
        for name, c, axis, r, _, _ in self.fist:
            free(s, c, axis, r * 1.03, 0.12)
        return s

    def smile(self, skin, front, colour, wide, z):
        made = self.H.line(front, [(0.0, z + 0.034, 0.010), (wide * 0.5, z + 0.046, 0.010), (wide * 0.98, z + 0.082, 0.004)], colour, 0.7, 4, 0.0)
        return made + self.H.line(front, [(0.0, z - 0.040, 0.014), (wide * 0.5, z - 0.018, 0.012), (wide * 0.95, z + 0.060, 0.004)], colour, 0.8, 4, 0.0)

    def eyes(self, skin):
        return self.H.eyes([(86, 44, "#f6efe6", False), (44, 37, self.iris[0], False), (37, 19, self.iris[1], True), (19, 0, "#1c0e06", False)])

    def skin_colour(self, part, p, n, blush="#e07a62", lid="#6a3428"):
        c = shade(*self.skin, n, 0.40, 0.60, -0.7, 0.75)
        if part == "skin":
            q = self.H.back(p)
            a = np.abs(q[1])
            on = (q[0] > 0.1) & (a > 0.040) & (a < 0.235) & (q[2] > 0.014) & (q[2] < 0.080)
            c[on] = mix(c[on], rgb(lid), 0.35)
            glow = np.exp(-(((a - 0.18) / 0.055) ** 2 + ((q[2] + 0.12) / 0.055) ** 2)) * (q[0] > 0.1)
            c = mix(c, rgb(blush), (0.38 * glow)[:, None])
        return c

    def colour(self, part, p, n):
        if part in ("skin", "arms"):
            return self.skin_colour(part, p, n)
        if part == "hair":
            return shade(self.HAIR[0], self.HAIR[1], n)
        if part == "coat":
            return shade(*self.CLOTH, n, 0.5, 0.5, -0.5, 0.9)
        if part == "trousers":
            return shade(rgb("#2a2528"), rgb("#55494c"), n)
        c = shade(*self.BOOT, n)
        c[p[:, 2] < 0.024] = rgb("#1a100c")
        return c

    def skeleton(self):
        from planes_kit import bones
        return bones(self.arms, 0.97, (-0.006, 0, self.H.at[2] - 0.19), (0, 0.082, 0.92), (0.016, 0.102, 0.560), self.hang())

    def hang(self):
        return {}

    def weights(self, part, p):
        x, y, z = p.T
        one = np.ones(len(p), F)
        if part in ("eyes", "hair", "teeth", "head"):
            return {"head": one}
        if part == "skin":
            w = smooth(self.H.at[2] - 0.235, self.H.at[2] - 0.145, z)
            return {"head": w, "body": 1 - w}
        if part == "arms":
            return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
        if part[:5] in ("fore_", "arm_l", "arm_r", "hang_", "shin_"):
            return {part[:6] if part[:3] != "arm" else part[:5]: one}
        if part == "coat":
            return limb_weights(p, self.arms, self.torso, 0.022, self.sleeve)
        if part in ("trousers", "boots"):
            return leg_weights(p, 0.87, 0.560, 0.045, hard=part == "boots")
        return {"body": one}

    def unseen(self, part, p):
        x, y, z = p.T
        if part == "skin":
            q = self.H.back(p)
            return (q[0] < -0.13) & (q[2] > -0.05) | (q[2] > 0.44) | (z < self.low_skin)
        if part == "trousers":
            return (z < 0.20) | (z > 0.95)
        return np.zeros(len(p), bool)

    def scroll(self, part, a, b, r, seal="#a8302c"):
        a, b = vec(*a), vec(*b)
        v, f, t = rope([(*a, r), (*(a + (b - a) * 0.5), r * 0.94), (*b, r)], 7)
        made = [Piece(part, v, f, np.where((t[:, None] > 0) & (t[:, None] < 1), PAPER_L, PAPER * 0.6))]
        return made + [hoop(part, (a + b) / 2, b - a, r + 0.001, 0.005, 7, 4, rgb(seal), False, 1.8)]


class Fela(Merchant):
    """Broad, strong, laughing; a dress, an apron full of tools and three cards she is sure you need."""
    HELD = {"cards": ("arms",)}
    lips = "#a04a40"

    def __init__(self):
        super().__init__(True)
        self.H = Head(0.342, (0.040, 0, 1.690))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.092, 0.038, 0.022, 0.016)
        self.torso = [(0.80, 0.196, 0.244, -0.006), (0.92, 0.190, 0.232, 0.000), (1.06, 0.160, 0.194, 0.006), (1.20, 0.160, 0.204, 0.010), (1.33, 0.140, 0.220, 0.004), (1.43, 0.102, 0.190, -0.010), (1.49, 0.066, 0.108, -0.012)]
        self.wide, self.skin, self.neck = 0.248, (rgb("#6e3a26"), rgb("#c08058")), 0.058
        self.waist, self.sleeve, self.palm, self.low_skin = 1.050, 0.088, 1.16, 1.33
        hold, axis = vec(0.330, 0.400, 1.290), unit((-0.42, 0.02, 0.90))
        self.fist = [("l", hold, axis, 0.011, (0.05, 1, 0), 1)]
        self.axis = axis
        w = self.wide
        self.arms = {"l": (vec(-0.004, w, 1.395), vec(0.015, w + 0.125, 1.145), grip(Shape(""), hold, axis, 0.011, (0.05, 1, 0), self.palm, 1)),
                     "r": (vec(-0.004, -w, 1.395), vec(-0.100, -w - 0.190, 1.170), vec(0.050, -w - 0.055, 1.030))}
        self.open = {"r": ((0.75, 0.55, -0.35), (-0.25, 0.85, 0.35), ((0.20, 0.30, 0.2), (0.22, 0.32, 0.2), (0.26, 0.34, 0.2), (0.32, 0.36, 0.2)), (0.16, 0.06, 0.06, 0.2), 1)}

    def blouse(self):
        s = Shape("coat", step=0.0042)
        s.add(loft(self.torso, 0.020))
        for y in (1, -1):
            s.add(ball((0.092, y * 0.088, 1.270), (0.112, 0.104, 0.104)), 0.045)
            a, e, w = self.arms["l" if y > 0 else "r"]
            d = unit(e - a)
            s.add(tube([(-0.006, y * 0.10, 1.450, 0.060), (*a, 0.086), (*(a + (e - a) * 0.45), 0.086), (*(e - d * 0.010), 0.072), (*(e + unit(w - e) * 0.030), 0.064)], 5), 0.03)
        s.cut(ball((0.090, 0, 1.485), (0.120, 0.098, 0.090)), 0.010)
        s.cut(tube([(-0.012, 0, 1.44, 0.080), (-0.008, 0, 1.60, 0.088)], 1), 0.0)
        return s

    def face(self, skin):
        teeth, _ = grin(self.H, skin, 0.118, -0.196, -0.262, 0.0, 8)
        front = self.H.front(skin)
        made = teeth + self.eyes(skin) + self.H.lashes(front, self.lashes, 1.15, 0.024)
        made += self.H.line(front, [(0.040, 0.112, 0.012), (0.090, 0.134, 0.018), (0.155, 0.146, 0.015), (0.225, 0.122, 0.004)], self.brows, 0.55, 4, 0.004)
        return made + self.smile(skin, front, self.lips, 0.122, -0.229)

    def curls(self):
        """Swept up from every side into a big loose bun; some curls got away."""
        out, rng = [], np.random.default_rng(4)
        for i in range(22):
            a = i / 22 * 360 + 4
            front = math.cos(math.radians(a))
            low = 0.345 if front > 0.80 else 0.20 if front > 0.35 else 0.02 if front > -0.2 else -0.27
            j = rng.uniform(-1, 1, 3)
            rows = [(a, low, 0.98, 0.050), (a + 4 * j[0], low + 0.07, 1.04, 0.082), (a + 6 * j[1], (low + 0.50) / 2 + 0.02, 1.07, 0.094), (a + 8 * j[2], 0.475, 1.05, 0.086), (a, 0.540, 0.70, 0.050)]
            out.append(self.falling(rows, self.HAIR, 0.86 + 0.09 * (i % 3)))
        c = vec(-0.150, 0, 0.665)
        for i in range(30):  # the bun: short locks that roll around it
            q, t = i * 2.39996, 1 - 2 * (i + 0.5) / 30
            n = vec(math.cos(q) * math.sqrt(1 - t * t), math.sin(q) * math.sqrt(1 - t * t), t)
            side = unit(np.cross(n, vec(0.3, 0.2 + 0.1 * (i % 3), 1)))
            r = 0.205
            pts = [(*(c + unit(n + side * b) * r * k_), w) for b, k_, w in ((-0.75, 0.90, 0.030), (-0.35, 1.06, 0.066), (0.15, 1.14, 0.074), (0.60, 1.02, 0.056), (0.9, 0.88, 0.018))]
            out.append(lock(self.H, c, pts, self.HAIR, "hair", 0.86 + 0.08 * (i % 4), 0.62))
        out.append(Piece("hair", *rope([(*self.H.h(-0.14, 0, 0.47), 0.045), (*self.H.h(-0.15, 0, 0.56), 0.062), (*self.H.h(-0.15, 0, 0.70), 0.060), (*self.H.h(-0.15, 0, 0.80), 0.03)], 8)[:2], self.HAIR[0]))
        for s, a, high, long in ((1, 44, 0.36, 0.62), (-1, 40, 0.38, 0.66), (1, 66, 0.25, 0.56), (-1, 70, 0.24, 0.60), (1, 150, -0.12, 0.34), (-1, 160, -0.12, 0.32)):  # curls
            rows = []
            for i in range(9):
                t = i / 8
                rows.append((s * (a + 16 * t + 9 * math.sin(i * 1.75)), high - long * t, 1.10 + 0.10 * math.cos(i * 1.75) + 0.05 * t, 0.032 * (1 - 0.55 * t) if i < 8 else 0.004))
            out.append(self.falling(rows, self.HAIR, 1.05, False, "hair", 0.8))
        for i, (x, y, z, tone) in enumerate(((0.07, 0.17, 0.56, "#ff9a3c"), (0.01, 0.23, 0.585, "#8ab4ff"), (0.10, 0.09, 0.575, "#8ab4ff"), (0.10, -0.02, 0.580, "#ffd060"))):  # flowers
            o = unit((x + 0.25, y * 1.2, z - 0.42))
            m = vec(*self.H.h(x, y, z)) + o * 0.018
            side = unit(np.cross(o, UP))
            up = np.cross(side, o)
            for k in range(5):
                q = k / 5 * math.tau
                d = side * math.cos(q) + up * math.sin(q)
                out.append(strand("head", [(*m, 0.005), (*(m + d * 0.014 + o * 0.003), 0.010), (*(m + d * 0.027 + o * 0.001), 0.003)], [rgb(tone) * 0.9, rgb(tone)], 4, 0.4, tuple(o)))
            out.append(button("head", m + o * 0.003, o, 0.008, rgb("#ffe070"), 0.008))
            for q in (0.4, 2.9):
                d = side * math.cos(q) - up * abs(math.sin(q)) - o * 0.2
                out.append(feather("head", [(*(m - o * 0.006), 0.004), (*(m + d * 0.03), 0.013), (*(m + d * 0.06), 0.002)], [LEAF, LEAF_L], tuple(o), 2, 0.2, 0.8))
        return out

    def dress(self, blouse):
        teal, deep, rim = rgb("#37808c"), rgb("#15333e"), rgb("#57a8ae")
        made = [self.gown("gown", 0, 360, 0.985, 0.315, 0.120, 0.020, 44, (0, 0.15, 0.35, 0.55, 0.75, 0.93, 1), (teal, deep, rim), 0.020)]
        brown, back, hem = rgb("#8a5834"), rgb("#4a2c1c"), rgb("#a8744a")
        # the apron: long in front, a little torn
        torn = lambda u: 0.022 * np.maximum(0, np.sin(u * 23.0)) + 0.03 * np.maximum(0, np.cos(u * 9.0 + 2.5)) ** 4
        made.append(self.gown("apron", 64, -64, 1.050, 0.430, 0.112, 0.056, 16, (0, 0.10, 0.28, 0.46, 0.64, 0.82, 0.95, 1), (brown, back, hem), 0.018, torn, 0.014, 0.03))
        x = lambda y, z: blouse.front(y, z, start=0.5)
        def bib(u, v):
            z = 1.345 - (1.345 - 1.045) * v
            y = (0.5 - u) * 2 * (0.118 + 0.050 * v)
            return np.stack([np.maximum(x(y, z), 0.155 - 0.20 * np.abs(y)) + 0.016, y, z], 1)
        made.append(cloth("apron", bib, 9, (0, 0.06, 0.25, 0.45, 0.65, 0.85, 1), 0.012, brown * 1.04, back, hem, False, 0.05))
        def pocket(u, v):
            z, y = 1.262 - 0.105 * v, (0.5 - u) * 0.130
            return np.stack([np.maximum(x(y, z), 0.155) + 0.030, y, z], 1)
        made.append(cloth("apron", pocket, 4, (0, 0.2, 0.85, 1), 0.010, brown * 0.90, back, hem, False, 0.08))
        for s in (1, -1):  # straps over the shoulders
            line = [(float(x(s * 0.098, 1.340)[0]) + 0.018, s * 0.098, 1.335), (float(x(s * 0.106, 1.40)[0]) + 0.012, s * 0.106, 1.405), (0.035, s * 0.118, 1.492), (-0.030, s * 0.120, 1.508), (-0.095, s * 0.112, 1.460), (-0.150, s * 0.075, 1.330), (-0.172, 0.0, 1.170)]
            made.append(strand("apron", [(*p, 0.018) for p in line], [brown * 0.95, hem * 0.9], 4, 0.35, (1, 0, 0.9)))
            made += buckle("apron", (line[0][0] + 0.014, s * 0.100, 1.352), (1, 0, 0.5), UP, 0.019, GOLD, 0.005)
        # pockets with tools, belts
        front = lambda deg, z, more: self.ring(np.array([math.radians(deg)]), np.array([max(z, 0.80)]), more)[0] * vec(1, 1, 0) + UP * z
        for deg, tone in ((-14, 0.84), (16, 0.90)):
            o = vec(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
            p = front(deg, 0.80, 0.110)
            made += pouch("apron", p, o, 0.055, 0.062, 0.026, brown * tone, back * 1.4, GOLD)
            side = np.cross(UP, o)
            for i, (q, tone_, high) in enumerate(((-0.034, GOLD, 0.055), (0.0, rgb("#c8ccd8"), 0.070), (0.034, rgb("#a8402c"), 0.050))):
                a = p + side * q + o * 0.013 + UP * 0.045
                made.append(strand("apron", [(*a, 0.006), (*(a + UP * high * 0.7), 0.007), (*(a + UP * high), 0.011 if i else 0.004)], [WHITE * 0.35, tone_], 5, 0.6))
        made.append(self.strap(lambda a: 1.045 + 0.0 * a, 0.020, 0.072, 0.034, LEATHER * 1.35, LEATHER * 1.7))
        made.append(self.strap(lambda a: 0.985 + 0.030 * np.sin(a + 0.5), 0.016, 0.090, 0.052, TAN * 0.80, LEATHER * 1.2))
        made += buckle("belt", front(-22, 0.975, 0.102), (0.93, -0.37, 0), UP, 0.028, GOLD, 0.007)
        for deg, w, h in ((-62, 0.066, 0.064), (70, 0.046, 0.066), (-100, 0.046, 0.056)):
            o = vec(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
            made += pouch("belt", front(deg, 0.895, 0.100), o, w, h, 0.050, TAN * 0.80, mix(LEATHER, TAN, 0.25), GOLD)
        for deg in (38, 50):
            o = vec(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
            made.append(hoop("belt", front(deg, 0.945, 0.098), np.cross(o, UP), 0.020, 0.0045, 8, 4, rgb("#b8bcc8")))
        return made

    def parts(self):
        skin, blouse = self.head(), self.blouse()
        H = self.H
        for s in (1, -1):  # round cheeks, a soft chin
            skin.add(H.ball((0.170, s * 0.165, -0.150), (0.120, 0.104, 0.105)), 0.05)
        skin.add(H.ball((0.130, 0, -0.350), (0.150, 0.160, 0.075)), 0.05)
        face = self.face(skin)
        boots = Shape("boots", step=0.0036)
        for y in (1, -1):
            boot(boots, y * 0.112, 1.04, 0.265, 0.074)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (blouse, 1200, False), (self.legs(), 200, True), (boots, 760, True), (self.limbs(0.10, 1.25), 1900, False)]
        made = face + self.curls() + self.dress(blouse)
        for name, s in (("l", 1), ("r", -1)):  # rolled sleeves, moss and pebbles of her people on the shoulders
            a, e, w = self.arms[name]
            d = unit(unit(e - a) + unit(w - e))
            made.append(hoop("arm_" + name, e + unit(e - a) * 0.004, d, 0.066, 0.022, 10, 5, rgb("#6fb8b8"), False, 1.3))
            rng = np.random.default_rng(6 if s > 0 else 9)
            rocks, tufts = [], []
            for i in range(9):
                q, t = rng.uniform(-1.3, 1.3), rng.uniform(-0.03, 0.13)
                o = unit((math.sin(q), s * 0.62, math.cos(q)))
                p = a + unit(e - a) * t + o * 0.082
                side = unit(np.cross(o, vec(0.2, 1, 0.1)))
                if i < 5:
                    rocks.append(Rock("arm_" + name + "_", p, (0.030 - 0.003 * i, 0.024 - 0.002 * i, 0.013), 30 + i, 1.8, [side, np.cross(o, side), o]))
                for k in range(4):
                    b = p + side * rng.uniform(-0.04, 0.04) + np.cross(o, side) * rng.uniform(-0.04, 0.04)
                    tufts.append(strand("arm_" + name + "_", [(*(b - o * 0.01), 0.011), (*(b + o * 0.012), 0.013), (*(b + o * 0.034 + side * rng.uniform(-0.02, 0.02)), 0.001)], [LEAF * 0.8, LEAF, LEAF_L], 4, 0.6))
            made += hew(rocks, rgb("#6a6a72"), rgb("#c4c2c0"), 0.004) + tufts
        made += self.cards()
        return shapes, made, lambda near: [], []

    def legs(self):
        s = Shape("trousers", step=0.0045)
        for y in (1, -1):
            s.add(tube([(0.0, y * 0.110, 0.60, 0.085), (0.0, y * 0.112, 0.38, 0.064), (-0.004, y * 0.112, 0.22, 0.054)], 3))
        return s

    def cards(self):
        out, c = [], self.fist[0][1]
        u = self.axis
        face = unit(vec(1, -0.15, 0) - u * float(vec(1, -0.15, 0) @ u))
        side = np.cross(u, face)
        for i, (q, tone) in enumerate(((-24, "#d8642c"), (0, "#3f8fd8"), (24, "#8a5ac8"))):
            q = math.radians(q)
            a = u * math.cos(q) + side * math.sin(q)
            b = side * math.cos(q) - u * math.sin(q)
            low, lift = c + face * (0.004 * (i - 1)), face * (0.006 * (i - 1))
            def flat(w, z0, z1, dx, tone_):
                v = [low + lift + a * z + b * y + face * d for d in (dx - 0.0024, dx) for y, z in ((-w, z0), (w, z0), (w, z1), (-w, z1))]
                out.append(Piece("cards", v, [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tone_))
            z0 = 0.082
            flat(0.058, z0, z0 + 0.172, 0.0, PAPER_L)
            flat(0.046, z0 + 0.014, z0 + 0.158, 0.0022, rgb(tone))
            m = low + lift + a * (z0 + 0.086) + face * 0.0036
            out.append(Piece("cards", [m + a * 0.038, m + b * 0.026, m - a * 0.038, m - b * 0.026], [(0, 1, 2, 3)], rgb("#ffe9a0")))
        return out

    def weights(self, part, p):
        if part == "cards":
            return {"fore_l": np.ones(len(p), F)}
        return super().weights(part, p)

    def colour(self, part, p, n):
        if part == "trousers":
            return shade(*self.skin, n)
        return super().colour(part, p, n)


class Needle(Merchant):
    """Tall and cool, with the wings of a moth for a cloak; the best tailor on any back."""
    HELD = {"needle": ("arms",)}
    HAIR = [rgb("#7c7a90"), rgb("#c4c2d2"), rgb("#f4f2fa")]
    CLOTH = (rgb("#3c1c58"), rgb("#8a50b0"))
    BOOT = (rgb("#2c1a18"), rgb("#6e4a3a"))
    iris = ("#8a5a10", "#ffcf5a")

    def __init__(self):
        super().__init__(False)
        self.up = u = 0.085
        self.H = Head(0.330, (0.036, 0, 1.772))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.090, 0.034, 0.018, 0.018)
        self.torso = [(0.90, 0.102, 0.136, -0.006), (1.00, 0.096, 0.130, -0.002), (1.13, 0.092, 0.126, 0.002), (1.30, 0.116, 0.172, 0.008), (1.43, 0.112, 0.200, 0.002), (1.52, 0.084, 0.176, -0.010), (1.58, 0.060, 0.098, -0.014)]
        self.wide, self.skin, self.neck = 0.226, (rgb("#b08a4a"), rgb("#ffedb4")), 0.052
        self.waist, self.sleeve, self.palm, self.low_skin = 1.115, 0.066, 1.16, 1.36
        w = self.wide
        hold, axis = vec(0.245, -w - 0.115, 1.475), unit((0.12, -0.30, 1))
        self.fist = [("r", hold, axis, 0.0095, (-0.25, -1, -0.2), -1)]
        self.axis = axis
        self.arms = {"l": (vec(-0.004, w, 1.400 + u), vec(-0.030, w + 0.095, 1.160 + u), vec(0.035, w + 0.125, 0.920 + u)),
                     "r": (vec(-0.004, -w, 1.400 + u), vec(-0.010, -w - 0.120, 1.160 + u), grip(Shape(""), hold, axis, 0.0095, (-0.25, -1, -0.2), self.palm, -1))}
        self.open = {"l": ((0.12, 0.06, -1), (0.10, -1, 0.0), ((0.10, 0.14, 0.10), (0.14, 0.18, 0.12), (0.20, 0.22, 0.14), (0.28, 0.28, 0.2)), (0.16, 0.06, 0.06, 0.2), 1)}

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = self.eyes(skin) + H.lashes(front, "#5a4420", 1.0, 0.014)
        made += H.line(front, [(0.040, 0.092, 0.012), (0.095, 0.120, 0.016), (0.165, 0.142, 0.013), (0.240, 0.128, 0.003)], "#e8e4f0", 0.6, 4, 0.004)
        made += H.line(front, [(0.0, -0.216, 0.011), (0.050, -0.214, 0.012), (0.100, -0.222, 0.003)], "#a8763c", 0.8, 4, 0.0)
        made += H.line(front, [(0.0, -0.248, 0.015), (0.045, -0.244, 0.013), (0.085, -0.228, 0.003)], "#c8944e", 0.9, 4, 0.0)
        made += H.line(front, [(0.0, -0.230, 0.004), (0.055, -0.227, 0.005), (0.106, -0.216, 0.003)], "#5a3818", 0.6, 4, 0.005)
        light = rgb("#fff6cc")
        marks = []  # the light of his people under the skin
        for line in ([(0.0, 0.330, 0.004), (0.0, 0.250, 0.010), (0.0, 0.150, 0.003)], [(0.040, 0.320, 0.003), (0.080, 0.262, 0.009), (0.058, 0.200, 0.008), (0.100, 0.170, 0.003)], [(0.215, -0.070, 0.003), (0.205, -0.130, 0.009), (0.175, -0.180, 0.008), (0.180, -0.240, 0.003)]):
            marks += H.line(front, line, "#ffffff", 0.35, 4, 0.001)
        for one in marks:
            one.c, one.glow = np.broadcast_to(light, one.c.shape), True
        return made + marks

    def silver(self):
        """Combed back from the brow to the nape."""
        out, rng = [], np.random.default_rng(5)
        for s in (1, -1):
            for i in range(7):
                a = s * (7 + i * 15)
                j = rng.uniform(-1, 1, 3)
                low = 0.395 - 0.026 * i - (0.08 if i > 5 else 0)
                far = s * (168 - i * 7)
                rows = [(a, low - 0.02 + 0.02 * j[0], 0.97, 0.062), (a + s * 3, low + 0.075, 1.10 + 0.05 * (i < 3), 0.108), (a + (far - a) * 0.30, 0.505 - 0.030 * i, 1.12, 0.116), (a + (far - a) * 0.66, 0.330 - 0.035 * i, 1.12, 0.104), (far, 0.060 - 0.018 * i, 1.13, 0.092), (far + 5 * j[0], -0.160, 1.08, 0.066), (far + 9 * j[1], -0.300 + 0.03 * j[2], 1.20, 0.003)]
                out.append(self.falling(rows, self.HAIR, 0.88 + 0.06 * ((i * 3) % 4)))
            for i in range(5):
                j = rng.uniform(-1, 1, 3)
                a = s * (100 + i * 19)
                out.append(self.falling([(a, 0.190, 1.00, 0.070), (a + 4 * j[0], 0.020, 1.10, 0.092), (a + s * 6, -0.170, 1.07, 0.074), (a + s * 10, -0.320 + 0.03 * j[1], 1.16, 0.003)], self.HAIR, 0.82 + 0.06 * (i % 3)))
        for i, a in enumerate((180, 168, 192, 156, 204, 180)):  # from the crown down the middle of the back
            top = 0.52 if i < 5 else 0.30
            out.append(self.falling([(a, top, 0.90 if i < 5 else 1.0, 0.090), (a, top - 0.09, 1.10, 0.125), (a + 3, top - 0.27, 1.15, 0.125), (a - 3, top - 0.48, 1.13, 0.100), (a, top - 0.66, 1.10, 0.074), (a + 4, top - 0.80, 1.18, 0.003)], self.HAIR, 0.92 + 0.05 * (i % 3)))
        for s in (1, -1):  # over the top
            for i, y in enumerate((0.05, 0.14)):
                out.append(lock(self.H, vec(-0.092, 0, 0.10), [(0.17 - 0.03 * i, s * y, 0.455, 0.060), (0.06, s * y * 1.1, 0.540 - 0.02 * i, 0.105), (-0.12, s * y * 1.1, 0.555 - 0.02 * i, 0.115), (-0.30, s * y, 0.495 - 0.02 * i, 0.110), (-0.44, s * y * 0.8, 0.350, 0.080), (-0.50, s * y * 0.7, 0.20, 0.010)], self.HAIR, "hair", 0.95 + 0.06 * ((i + (s > 0)) % 2)))
        for s in (1, -1):  # ears, and the feathered horns of a moth
            out.append(ear("head", self.H.h(-0.02, s * 0.285, -0.02), self.H.h(-0.14, s * 0.56, 0.24), (1, s * 0.25, 0.1), 0.030, self.skin[1] * 0.95, self.skin[0] * 1.1))
            line = [(*self.H.h(0.12, s * 0.10, 0.44), 0.006), (*self.H.h(0.12, s * 0.16, 0.66), 0.022), (*self.H.h(0.03, s * 0.28, 0.90), 0.032), (*self.H.h(-0.02, s * 0.50, 1.06), 0.028), (*self.H.h(0.04, s * 0.72, 1.20), 0.003)]
            out.append(feather("head", line, [rgb("#6a4a34"), rgb("#a88058"), rgb("#d8b888"), rgb("#f4e0b8")], (1, s * 0.3, -0.3), 11, 0.25, 0.42))
        return out

    def skirt(self, s):
        made = super().skirt(s)
        looks = ((0.92, self.CLOTH[1] * 0.92), (0.42, rgb("#2a1440")), (0.68, GOLD * 0.85))  # from the greys of the keeper
        c = np.array(made.c)
        for grey, tone in looks:
            made_ = np.abs(c[:, 0] - grey) < 1e-3
            c[made_] = tone
        made.c = c
        return made

    def wing(self, s):
        """A moth: pale bands, and an eye on each wing."""
        u = self.up
        top, mid_, pale, gold, dark = rgb("#8a6a80"), rgb("#9a7aa0"), rgb("#cdb0c0"), rgb("#d8b060"), rgb("#4a2c54")
        def f(a, v):  # a: from the spine outwards, v: down
            wide = 0.10 + 0.40 * smooth(0.0, 0.75, v) * (1 - 0.15 * smooth(0.8, 1, v))
            y = 0.030 + a * wide
            long = 1.14 - 0.10 * (1 - a) ** 2 - 0.16 * smooth(0.75, 1.0, a)
            z = 1.505 + u - 0.05 * a - long * v + 0.016 * np.sin(a * 22.0) * smooth(0.8, 1.0, v)
            x = -0.135 - 0.095 * smooth(0, 0.5, v) - 0.050 * v + 0.085 * a * v + 0.012 * np.cos(a * 25.0) * v
            return np.stack([x, y * s, z], 1)
        made = cloth("hang_" + ("l" if s > 0 else "r"), f, 12, (0, 0.10, 0.20, 0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.86, 0.94, 1), 0.008, top, top * 0.7, gold, s < 0, 0.0)
        mid = np.array([made.v[list(k)].mean(0) for k in made.f])
        y, z = np.abs(mid[:, 1]), mid[:, 2]
        v = np.clip((1.49 + u - z) / 1.05, 0, 1)
        band_ = np.sin(v * 21.0 + 2.2 * np.cos(y * 9.0))
        c = np.where((band_ > 0.35)[:, None], pale, np.where((band_ < -0.55)[:, None], dark * 1.3, mid_))
        r = np.hypot((y - 0.30) / 0.10, (z - 0.99) / 0.12)
        c = np.where((r < 1.15)[:, None], gold, c)
        c = np.where((r < 0.72)[:, None], dark, c)
        c = np.where((v > 0.93)[:, None], gold * 0.95, c)
        made.c = (c * np.where(mid[:, 0:1] > -0.2, 0.95, 1.0)).astype(F)
        return made

    def tape(self, coat):
        """A measuring tape around the neck, down both lapels."""
        out, u = [], self.up
        x = lambda y, z: float(coat.front(y, z, start=0.45)[0])
        for s, low in ((1, 0.86), (-1, 0.93)):
            line = [(-0.080, s * 0.030, 1.560 + u), (-0.050, s * 0.085, 1.550 + u), (0.020, s * 0.112, 1.512 + u)]
            for z in (1.44 + u, 1.36 + u, 1.27 + u, 1.17 + u):
                line.append((max(x(s * 0.122, z), 0.05) + 0.010, s * 0.122, z))
            line += [(line[-1][0] + 0.022, s * 0.132, 1.06), (line[-1][0] + 0.040, s * 0.140, low + 0.05), (line[-1][0] + 0.046, s * 0.141, low)]
            out.append(strand("belt", [(*p, 0.019) for p in line], [PAPER_L * 0.9, PAPER_L, PAPER_L], 4, 0.22, (1, s * 0.3, 0.35)))
            for a, b in zip(line[3:-1], line[4:]):
                a, b = vec(*a), vec(*b)
                n = int(np.linalg.norm(b - a) / 0.032)
                for i in range(n):
                    p = a + (b - a) * (i + 0.5) / n + vec(0.0052, 0, 0)
                    w = 0.012 if i % 2 else 0.007
                    out.append(Piece("belt", [p + vec(0, 0.014 - 2 * w, -0.0025), p + vec(0, 0.014, -0.0025), p + vec(0, 0.014, 0.0025), p + vec(0, 0.014 - 2 * w, 0.0025)], [(0, 1, 2, 3)], rgb("#4a2c1c")))
        return out

    def trims(self, vest, coat):
        out, u = [], self.up
        x = lambda s, y, z: float(s.front(y, z, start=0.45)[0])
        for i in range(4):  # bars of gold
            z = 1.155 + 0.062 * i
            for s in (1, -1):
                pts = [(x(vest, y * s, z) + 0.003, y * s, z, r) for y, r in ((0.004, 0.004), (0.022, 0.0065), (0.042, 0.005), (0.052, 0.008), (0.062, 0.001))]
                out.append(strand("belt", pts, [GOLD, SHINE, GOLD], 4, 0.6, (1, 0, 0)))
        for s in (1, -1):  # lapels with a golden edge
            line = [(x(vest, s * y, z) if y < 0.05 else x(coat, s * y, z), s * y, z) for y, z in ((0.066, 1.215 + u), (0.090, 1.290 + u), (0.112, 1.370 + u), (0.108, 1.440 + u))]
            out.append(strand("belt", [(p[0] + 0.006, p[1], p[2], r) for p, r in zip(line, (0.004, 0.026, 0.034, 0.020))], [self.CLOTH[1] * 0.8, self.CLOTH[1] * 1.1], 4, 0.3, (1, 0, 0.2)))
            out.append(strand("belt", [(p[0] + 0.012, p[1] - s * r, p[2], 0.0045) for p, r in zip(line, (0.004, 0.024, 0.032, 0.018))], [GOLD, SHINE], 4, 0.8))
        def stand(t, v):  # a high collar
            a = np.radians(38 + 284 * t)
            r = 0.082 + 0.022 * v
            return np.stack([-0.012 + np.cos(a) * r, np.sin(a) * r * 1.10, 1.475 + u + (0.088 + 0.02 * np.sin(t * math.pi)) * v], 1)
        out.append(cloth("belt", stand, 12, (0, 0.82, 1), 0.010, self.CLOTH[1] * 0.95, self.CLOTH[0], GOLD, True))
        def f(a0, a1, s):
            def g(t, v):
                a = np.radians(a0 + (a1 - a0) * t) * s
                z = self.waist - 0.01 - (0.085 + 0.085 * np.sin(np.clip(t * 1.25, 0, 1) * math.pi)) * v
                return self.ring(a, np.maximum(z, self.torso[0][0]), 0.016 + 0.014 * v) * vec(1, 1, 0) + np.outer(z, UP)
            return g
        for s in (1, -1):
            out.append(cloth("belt", f(2, 42, s), 5, (0, 0.5, 0.92, 1), 0.010, self.CLOTH[1] * 0.75, self.CLOTH[0], GOLD * 0.9, s < 0))
        for name in ("l", "r"):  # wide cuffs
            a, e, w = self.arms[name]
            d = unit(w - e)
            end = w - d * 0.020
            v, k, t = rope([(*end, 0.032), (*(end + d * 0.002), 0.050), (*(end - d * 0.014), 0.058), (*(end - d * 0.085), 0.066), (*(end - d * 0.098), 0.064), (*(end - d * 0.098), 0.050)], 9)
            edge = (np.abs(t - 0.3) < 0.1) | (np.abs(t - 0.7) < 0.1)
            out.append(Piece("fore_" + name, v, k, np.where(edge[:, None], GOLD, self.CLOTH[1] * 0.82)))
        return out

    def needle(self):
        c, u = self.fist[0][1], self.axis
        v, f, _ = rope([(*(c - u * 0.060), 0.003), (*(c - u * 0.050), 0.0080), (*(c + u * 0.060), 0.0085), (*(c + u * 0.16), 0.0070), (*(c + u * 0.30), 0.0008)], 6)
        out = [Piece("needle", v, f, mix(GOLD, SHINE, 0.7))]
        # a thread of light hangs from it in a wave
        a = c - u * 0.050
        line = [(*(a + vec(0.020 * math.sin(t * 7.0) + 0.05 * t, -0.055 * math.sin(t * 5.0) - 0.02 * t, -0.58 * t)), 0.0042) for t in np.linspace(0, 1, 15)]
        v, f, _ = rope(line, 4)
        return out + [Piece("fore_r_", v, f, rgb("#ffe08a"), True)]

    def parts(self):
        skin, vest, coat = self.head(), self.vest(), self.coat()
        boots = Shape("boots", step=0.0036)
        for y in (1, -1):
            boot(boots, y * 0.106, 1.02, 0.440, 0.066)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (vest, 420, True), (coat, 1300, False), (self.trousers(), 460, True), (boots, 820, True), (self.limbs(0.60, 1.0, 0.030), 1900, False)]
        made = self.face(skin) + self.silver() + self.trims(vest, coat) + self.tape(coat) + self.needle()
        made += [self.skirt(1), self.skirt(-1), self.wing(1), self.wing(-1)]
        for s in (1, -1):  # turned tops of the boots
            v, f, t = rope([(-0.004, s * 0.106, 0.345, 0.076), (-0.004, s * 0.106, 0.350, 0.088), (-0.004, s * 0.106, 0.445, 0.090), (-0.004, s * 0.106, 0.450, 0.066)], 9)
            made.append(Piece("shin_" + ("l" if s > 0 else "r"), v, f, rgb("#8a5e48")))
        return shapes, made, lambda near: [], []

    def hang(self):
        return {"hang_l": (-0.13, 0.05, 1.56), "hang_r": (-0.13, -0.05, 1.56)}

    def weights(self, part, p):
        if part == "needle":
            return {"fore_r": np.ones(len(p), F)}
        return super().weights(part, p)

    def unseen(self, part, p):
        x, y, z = p.T
        if part == "trousers":
            return (z < 0.40) | (z > 1.02)
        if part == "vest":
            return (x < 0.0) | (z < self.waist - 0.05)
        if part == "coat":
            return z < self.waist - 0.05
        return super().unseen(part, p)

    def colour(self, part, p, n):
        if part == "vest":
            return shade(rgb("#3a2448"), rgb("#7a5490"), n, 0.4, 0.6, -0.3, 1.0)
        if part in ("skin", "arms"):
            return self.skin_colour(part, p, n, "#ffd890", "#a87a30")
        return super().colour(part, p, n)


class Gossip(Merchant):
    """Thin, quick, wild feathers; she has read your letter already."""
    HELD = {"letter": ("arms",)}
    CLOTH = (rgb("#5e2a20"), rgb("#a85a3a"))
    BOOT = (rgb("#3c2218"), rgb("#8a5c3c"))
    HAIR = [rgb("#6e1a14"), rgb("#c8402a"), rgb("#ff9a4a")]
    lips = "#a83c38"

    def __init__(self):
        super().__init__(True)
        self.H = Head(0.326, (0.046, 0, 1.636))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.092, 0.040, 0.020, 0.022)
        self.torso = [(0.84, 0.112, 0.156, -0.006), (0.94, 0.104, 0.146, -0.002), (1.05, 0.084, 0.116, 0.002), (1.18, 0.098, 0.138, 0.008), (1.30, 0.102, 0.166, 0.004), (1.39, 0.078, 0.146, -0.006), (1.45, 0.054, 0.084, -0.008)]
        self.up, self.wide, self.skin, self.neck = -0.040, 0.190, (rgb("#b0664e"), rgb("#f8c6a6")), 0.044
        self.waist, self.sleeve, self.palm, self.low_skin = 1.020, 0.056, 1.04, 1.28
        w = self.wide
        hold, axis = vec(0.290, 0.235, 1.430), unit((-0.20, -0.62, 0.66))
        self.fist = [("l", hold, axis, 0.0085, (0.30, 1, 0.55), 1)]
        self.axis = axis
        self.arms = {"l": (vec(-0.002, w, 1.350), vec(0.060, w + 0.135, 1.130), grip(Shape(""), hold, axis, 0.0085, (0.30, 1, 0.55), self.palm, 1)),
                     "r": (vec(-0.002, -w, 1.350), vec(-0.045, -w - 0.150, 1.145), vec(0.120, -w - 0.270, 1.010))}
        self.open = {"r": ((0.72, -0.62, -0.12), (0.15, 0.05, 1), ((0.06, 0.12, 0.08), (0.14, 0.18, 0.10), (0.20, 0.24, 0.12), (0.26, 0.28, 0.16)), (0.26, 0.10, 0.10, 0.30), -1)}

    def face(self, skin):
        teeth, _ = grin(self.H, skin, 0.112, -0.200, -0.256, 0.014, 7)
        front = self.H.front(skin)
        made = teeth + self.eyes(skin) + self.H.lashes(front, self.lashes, 1.15, 0.040)
        made += self.H.line(front, [(0.042, 0.108, 0.009), (0.095, 0.146, 0.014), (0.160, 0.166, 0.012), (0.240, 0.140, 0.002)], "#8a2a1c", 0.55, 4, 0.004)
        for line in ([(0.226, 0.020, 0.0035), (0.262, 0.040, 0.001)], [(0.228, -0.006, 0.0035), (0.268, -0.012, 0.001)], [(0.095, -0.118, 0.004), (0.135, -0.170, 0.005), (0.146, -0.215, 0.002)]):  # lines of laughing
            made += self.H.line(front, line, "#b06a54", 0.5, 4, 0.001)
        return made + self.smile(skin, front, self.lips, 0.116, -0.228)

    def plumes(self):
        """A mane of feathers from the brow to the back, rows over rows."""
        out, rng = [], np.random.default_rng(12)
        H = self.H
        for row, (z0, count) in enumerate(((0.36, 9), (0.22, 11), (0.05, 11), (-0.13, 9), (-0.28, 7))):
            for i in range(count):
                t = (i / (count - 1) - 0.5) * 2
                first = 14 if row == 0 else 66 if row == 1 else 88 if row == 2 else 104
                a = 180 - t * (180 - first) if row else t * 62
                j = rng.uniform(-1, 1, 4)
                root = vec(*self.on(a, z0 + (0.10 if row == 0 else 0) * (1 - abs(t)), 0.98))
                c = vec(-0.092, 0, 0.10)
                o = unit(root - c)
                back = vec(-0.9, 0.0, 0.42 - 0.20 * row)
                way = unit(back + vec(o[0] * 0.3, o[1] * (0.75 if row else 0.95), o[2] * 0.75) + vec(0, 0.10 * j[0], 0.16 * j[1]))
                long = (0.66, 0.70, 0.66, 0.60, 0.50)[row] * (1 + 0.16 * j[2]) * (0.82 if abs(t) > 0.8 else 1)
                droop = vec(-0.08, 0.02 * j[3], -0.16 - 0.03 * row)
                pts = [root, root + o * 0.05 + way * long * 0.30, root + o * 0.05 + way * long * 0.66 + droop * 0.25, root + way * long + droop]
                line = [(*H.h(*p), w * H.S) for p, w in zip(pts, (0.030, 0.082, 0.078, 0.004))]
                tone = 0.84 + 0.08 * ((i * 3 + row) % 4)
                looks = [self.HAIR[0], self.HAIR[1], mix(self.HAIR[1], self.HAIR[2], 0.55), self.HAIR[2] if (i + row) % 3 else rgb("#7a2a4a")]
                out.append(feather("hair", line, [q * tone for q in looks], tuple(unit(o + vec(0.1, 0, 0.35))), 5, 0.3, 0.60))
        for i in range(26):  # down the back of the head, close to it
            a = 180 + ((i * 47) % 130) - 65
            h = 0.46 - 0.62 * (i / 26)
            o = unit(vec(*self.on(a, h)) - vec(-0.092, 0, 0.10))
            line = [(*H.h(*self.on(a, h, 0.98)), 0.028 * H.S), (*H.h(*(self.on(a, h - 0.10, 1.06) + o * 0.06)), 0.100 * H.S), (*H.h(*(self.on(a, h - 0.27, 1.06) + o * 0.10)), 0.090 * H.S), (*H.h(*(self.on(a, h - 0.44, 1.05) + o * 0.20)), 0.005 * H.S)]
            tone = 0.80 + 0.09 * (i % 4)
            out.append(feather("hair", line, [q * tone for q in (self.HAIR[0] * 1.3, self.HAIR[1], self.HAIR[2] if i % 3 else rgb("#7a2a4a"))], tuple(o), 4, 0.3, 0.62))
        for s in (1, -1):  # short ones over the scalp, ears, ear-rings of feathers
            for i in range(7):
                a = s * (16 + 13 * i)
                root = vec(*self.on(a, 0.40 - 0.045 * i, 0.99))
                end = vec(*self.on(a + s * 30, 0.44 - 0.055 * i, 1.16))
                mid_ = (root + end) / 2 + unit(root - vec(-0.09, 0, 0.1)) * 0.05
                out.append(feather("hair", [(*H.h(*p), w * H.S) for p, w in ((root, 0.030), (mid_, 0.074), (end, 0.005))], self.HAIR, tuple(unit(root - vec(-0.09, 0, 0.1))), 3, 0.3, 0.7))
            out.append(ear("head", H.h(-0.02, s * 0.275, -0.03), H.h(-0.16, s * 0.52, 0.16), (1, s * 0.25, 0.1), 0.028, self.skin[1] * 0.95, self.skin[0]))
            p = vec(*H.h(0.0, s * 0.300, -0.13))
            out.append(feather("head", [(*p, 0.003), (*(p + vec(0, s * 0.012, -0.05)), 0.012), (*(p + vec(-0.004, s * 0.016, -0.105)), 0.002)], [GOLD, rgb("#ff8a3a"), rgb("#c8402a")], (1, s * 0.4, 0), 3, 0.2, 0.7))
        return out

    def dress(self):
        brown, red, gold = rgb("#7e6844"), rgb("#9a3c2a"), GOLD * 0.95
        made = [self.gown("gown", 0, 360, 0.975, 0.285, 0.190, 0.014, 40, (0, 0.2, 0.4, 0.6, 0.78, 0.93, 1), (brown, brown * 0.45, rgb("#b08a4c")), 0.020)]
        # two layers wrapped over it; the upper one runs across
        made.append(self.gown("gown", 24, 330, 1.000, 0.385, 0.190, 0.030, 32, (0, 0.2, 0.42, 0.62, 0.82, 0.94, 1), (red * 0.92, red * 0.4, gold), 0.022, None, 0.012, 0.018, 0.5))
        rise = lambda u: 0.34 * smooth(0.0, 1.0, u)
        made.append(self.gown("gown", -115, 75, 1.010, 0.560, 0.150, 0.046, 22, (0, 0.22, 0.48, 0.72, 0.88, 1), (rgb("#b04e34"), red * 0.4, gold), 0.018, rise, 0.012, 0.0, 1.2))
        low = self.gown("gown", -115, 75, 1.010, 0.560, 0.150, 0.046, 22, (0, 0.22, 0.48, 0.72, 0.88, 1), (red, red, gold), 0.018, rise, 0.012, 0.0, 1.2)
        rows, n = 6, 23
        top = np.asarray(low.v[: n * rows]).reshape(-1, 3)
        rim = np.array(sorted([p for p in top if True], key=lambda p: p[2]), F)
        for i in range(12):  # tassels along its edge
            u = (i + 0.5) / 12
            a = math.radians(-115 + 190 * u)
            z = 0.560 + float(rise(np.array([u], F))[0])
            near = rim[np.argmin(np.hypot(np.arctan2(rim[:, 1], rim[:, 0]) - a, (rim[:, 2] - z) * 2))]
            o = vec(math.cos(a), math.sin(a), 0)
            p = near + o * 0.006
            made.append(strand("gown", [(*p, 0.003), (*(p - UP * 0.020), 0.010), (*(p - UP * 0.046), 0.008), (*(p - UP * 0.062), 0.001)], [GOLD, SHINE, GOLD], 5, 0.9))
        # belts, a sash, scrolls
        front = lambda deg, z, more: self.ring(np.array([math.radians(deg)]), np.array([max(z, self.torso[0][0])]), more)[0] * vec(1, 1, 0) + UP * z
        made.append(self.belt_band(lambda a: 1.045 + 0.0 * a, 0.018, 0.036, rgb("#3c8a90"), rgb("#2a6268")))
        made.append(self.belt_band(lambda a: 1.005 + 0.0 * a, 0.024, 0.050, LEATHER * 1.4, LEATHER * 1.8))
        made.append(self.belt_band(lambda a: 0.945 - 0.035 * np.sin(a), 0.014, 0.078, TAN * 0.8, LEATHER * 1.3))
        made += buckle("belt", front(4, 1.005, 0.062), (1, 0.07, 0), UP, 0.030, GOLD, 0.007)
        for i, deg in enumerate((-66, -48, -30)):
            o = vec(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
            p = front(deg, 0.90, 0.120)
            lean = vec(0, 0.02 * (i - 1), 0)
            made += self.scroll("belt", p + UP * (0.085 + 0.02 * (i == 1)) + lean, p - UP * 0.085 + o * 0.012, 0.021, ("#a8302c", "#3c8a90", "#a8302c")[i])
        o = vec(math.cos(1.25), math.sin(1.25), 0)
        made += pouch("belt", front(72, 0.875, 0.095), o, 0.052, 0.062, 0.042, TAN * 0.8, mix(LEATHER, TAN, 0.3), GOLD)
        for i, (deg, long) in enumerate(((36, 0.30), (44, 0.24), (40, 0.34))):  # ends of the sash
            p = front(deg, 1.03, 0.056)
            o = vec(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
            made.append(strand("belt", [(*p, 0.012), (*(p + o * 0.055 - UP * long * 0.4), 0.018), (*(p + o * 0.105 - UP * long), 0.020)], [rgb("#2a6268"), rgb("#4aa0a4"), rgb("#3c8a90")], 4, 0.25, tuple(o)))
        return made

    def shawl(self, coat):
        """Over both shoulders, longer on her right; a scarf on top, letters on a strap across it."""
        red, dark = rgb("#a84430"), rgb("#4e1c18")
        def f(u, v):
            a = np.radians(360 * u + 8)
            side = np.abs(np.sin(a)) ** 1.3
            over = np.sin(np.clip(v / 0.55, 0, 1) * math.pi / 2)
            drop = np.clip((v - 0.35) / 0.65, 0, 1)
            long = 0.110 + 0.060 * np.maximum(0, -np.sin(a)) + 0.020 * np.sin(a * 7.0)
            y = np.sin(a) * (0.080 + (self.wide + 0.066 - 0.080) * over + 0.016 * drop)
            x = -0.006 + np.cos(a) * (0.076 + 0.058 * over + 0.020 * drop + 0.008 * np.sin(a * 9.0) * drop)
            z = 1.435 - 0.040 * over * side - 0.085 * over * (1 - side) - long * drop
            return np.stack([x, y, z], 1)
        made = [cloth("shawl", f, 34, (0, 0.2, 0.4, 0.6, 0.78, 0.92, 1), 0.012, red, dark, GOLD * 0.95, True)]
        for i in range(26):
            p = f(np.array([(i + 0.5) / 26], F), np.array([1.0], F))[0]
            made.append(strand("shawl", [(*p, 0.003), (*(p - UP * 0.016), 0.007), (*(p - UP * 0.042), 0.001)], [rgb("#ff9a4a"), GOLD], 4, 0.8))
        line = [(-0.010 + math.cos(q) * 0.078, math.sin(q) * 0.092, 1.462 - 0.026 * math.cos(q) + 0.006 * math.sin(3 * q), 0.030 + 0.005 * math.sin(5 * q)) for q in np.linspace(0.25, 0.25 + math.tau, 17)]
        v, k, t = rope(line, 6)
        rng = np.random.default_rng(2)
        made.append(Piece("shawl", v, k, rgb("#8a3020") * rng.uniform(0.80, 1.18, (len(k), 1))))
        made.append(button("shawl", (0.112, 0.075, 1.405), (1, 0.4, 0.3), 0.024, GOLD, 0.012, 8))
        made.append(button("shawl", (0.123, 0.079, 1.408), (1, 0.4, 0.3), 0.013, SHINE, 0.008, 6))
        # the strap with six small scrolls
        a, b = vec(0.120, -0.130, 1.385), vec(0.135, 0.085, 1.090)
        mid_ = vec(0.172, -0.030, 1.245)
        pts = [a, (a + mid_) / 2 + vec(0.016, 0, 0), mid_, (mid_ + b) / 2 + vec(0.010, 0, 0), b]
        made.append(strand("shawl", [(*p, 0.019) for p in pts], [LEATHER * 1.3, TAN * 0.9], 4, 0.3, (1, 0, 0.2)))
        d = unit(b - a)
        across = unit(np.cross(vec(1, 0, 0), d))
        for i in range(6):
            t = (i + 0.5) / 6 * 4
            p = pts[int(t)] + (pts[int(t) + 1] - pts[int(t)]) * (t % 1) + vec(0.018, 0, 0)
            made += self.scroll("shawl", p - across * 0.038, p + across * 0.038, 0.0135)
        return made

    def letter(self):
        c, u = self.fist[0][1], self.axis
        face = unit(vec(1, 0.1, 0.25) - u * float(vec(1, 0.1, 0.25) @ u))
        side = np.cross(u, face)
        m = c + u * 0.118
        out = []
        h, w = 0.056, 0.084  # along u it is high, across it is wide
        v = [m + u * a + side * b + face * d for d in (-0.003, 0.003) for a, b in ((-h, -w), (-h, w), (h, w), (h, -w))]
        out.append(Piece("letter", v, [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], PAPER_L))
        q = face * 0.0045
        out.append(Piece("letter", [m + u * h + side * w + q, m + u * h - side * w + q, m - u * h * 0.15 + q * 1.3], [(0, 1, 2)], PAPER * 1.15))
        out.append(button("letter", m + q - u * 0.004, face, 0.015, rgb("#b8302c"), 0.006, 8))
        return out

    def parts(self):
        skin, coat = self.head(), Shape("coat", step=0.0040)
        H = self.H
        for s in (1, -1):  # high cheekbones, a lively face
            skin.add(H.ball((0.205, s * 0.168, -0.105), (0.070, 0.062, 0.050)), 0.03)
        face = self.face(skin)
        coat.add(loft(self.torso, 0.014))
        for y in (1, -1):
            coat.add(ball((0.050, y * 0.066, 1.215), (0.072, 0.072, 0.070)), 0.035)
            a, e, w = self.arms["l" if y > 0 else "r"]
            coat.add(tube([(-0.006, y * 0.06, 1.415, 0.036), (*a, 0.052), (*(a + (e - a) * 0.7), 0.045), (*(a + (e - a) * 0.86), 0.050)], 4), 0.02)
        coat.cut(tube([(-0.010, 0, 1.40, 0.066), (-0.006, 0, 1.56, 0.072)], 1), 0.0)
        boots = Shape("boots", step=0.0036)
        for y in (1, -1):
            boot(boots, y * 0.100, 0.94, 0.270, 0.058)
        legs = Shape("trousers", step=0.0045)
        for y in (1, -1):
            legs.add(tube([(0.0, y * 0.095, 0.60, 0.068), (0.0, y * 0.100, 0.38, 0.050), (-0.004, y * 0.100, 0.22, 0.042)], 3))
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (coat, 900, False), (legs, 200, True), (boots, 760, True), (self.limbs(0.0, 0.92), 2000, False)]
        made = face + self.plumes() + self.dress() + self.shawl(coat) + self.letter()
        for name, s in (("l", 1), ("r", -1)):  # feathers along the forearms, leather at the wrists
            a, e, w = self.arms[name]
            d = unit(w - e)
            out = unit(vec(-0.35, s, -0.45) - d * float(vec(-0.35, s, -0.45) @ d))
            for i in range(7):
                t = 0.10 + 0.11 * i
                root = e + (w - e) * t + out * 0.028
                way = unit(out * 0.75 - d * (0.95 - 0.06 * i) + vec(0, 0, -0.12))
                long = 0.150 - 0.008 * i
                made.append(feather("fore_" + name, [(*root, 0.008), (*(root + way * long * 0.45 + out * 0.008), 0.022), (*(root + way * long), 0.002)], [q * (0.9 + 0.06 * (i % 3)) for q in self.HAIR], tuple(np.cross(d, out)), 3, 0.3, 0.65))
            for i in range(3):
                made.append(hoop("fore_" + name, w - d * (0.030 + 0.017 * i), unit(d + vec(0, 0, 0.12 * (i - 1))), 0.033 + 0.0012 * i, 0.008, 9, 4, LEATHER * (1.3 + 0.2 * (i % 2))))
        for s in (1, -1):
            for i in range(3):
                made.append(hoop("shin_" + ("l" if s > 0 else "r"), (-0.004, s * 0.100, 0.170 + 0.036 * i), (0.1 * (i - 1), 0, 1), 0.058, 0.007, 9, 4, rgb("#b0644a")))
        return shapes, made, lambda near: [], []

    def weights(self, part, p):
        if part == "letter":
            return {"fore_l": np.ones(len(p), F)}
        if part == "shawl":  # follows the shoulders a little
            x, y, z = p.T
            far = 0.5 * smooth(0.12, 0.24, np.abs(y)) * (z > 1.15)
            return {"body": 1 - far, "arm_l": far * (y > 0), "arm_r": far * (y <= 0)}
        return super().weights(part, p)

    def colour(self, part, p, n):
        if part == "trousers":
            return shade(rgb("#3a2c24"), rgb("#6e5844"), n)
        return super().colour(part, p, n)


class Brasa(Merchant):
    """The smith of Cyndra, an Embari: stone-grey skin with embers in its cracks, hair that burns at its ends, a wide smile for good steel."""
    HELD = {}
    CLOTH = (rgb("#5a1c20"), rgb("#b04a40"))
    BOOT = (rgb("#33221c"), rgb("#7a5640"))
    HAIR = [rgb("#1c1416"), rgb("#3a2826"), rgb("#8a3a20")]
    FIRE = [rgb("#8a2c12"), rgb("#ff6a18"), rgb("#ffc850")]
    lips, lashes, brows = "#6a3a40", "#141014", "#1c1618"
    iris = ("#c83a08", "#ffb030")

    def __init__(self):
        super().__init__(True)
        self.H = Head(0.332, (0.042, 0, 1.672))
        self.H.set_eyes((0.222, 0.128, 0.0), 0.094, 0.043, 0.032, 0.020)
        self.torso = [(0.88, 0.118, 0.172, -0.006), (0.98, 0.106, 0.154, -0.002), (1.08, 0.090, 0.124, 0.002), (1.22, 0.106, 0.154, 0.008), (1.34, 0.110, 0.188, 0.004), (1.43, 0.084, 0.166, -0.008), (1.49, 0.058, 0.092, -0.012)]
        self.skin, self.neck, self.wide = (rgb("#5a5660"), rgb("#aaa4ac")), 0.048, 0.212
        self.waist, self.sleeve, self.palm, self.low_skin = 1.055, 0.070, 1.14, 1.33
        w = self.wide
        self.arms = {"l": (vec(-0.004, w, 1.400), vec(-0.020, w + 0.130, 1.170), vec(0.075, w + 0.190, 0.965)),
                     "r": (vec(-0.004, -w, 1.400), vec(-0.105, -w - 0.175, 1.185), vec(0.050, -w - 0.030, 1.045))}
        self.open = {"l": ((0.24, 0.10, -1), (0.10, -1, 0.0), ((0.16, 0.20, 0.14), (0.22, 0.26, 0.18), (0.28, 0.32, 0.2), (0.34, 0.36, 0.3)), (0.22, 0.07, 0.07, 0.24), 1),
                     "r": ((0.75, 0.55, -0.35), (-0.25, 0.85, 0.35), ((0.20, 0.30, 0.2), (0.22, 0.32, 0.2), (0.26, 0.34, 0.2), (0.32, 0.36, 0.2)), (0.16, 0.06, 0.06, 0.2), 1)}

    def shirt(self):
        s = Shape("coat", step=0.0040)
        s.add(loft(self.torso, 0.018))
        for y in (1, -1):
            s.add(ball((0.060, y * 0.074, 1.292), (0.090, 0.086, 0.086)), 0.035)
            a, e, w = self.arms["l" if y > 0 else "r"]
            s.add(tube([(-0.006, y * 0.08, 1.460, 0.046), (*a, 0.068), (*(a + (e - a) * 0.5), 0.066), (*(a + (e - a) * 0.88), 0.060)], 5), 0.025)
        def neck(p):
            return np.maximum(1.372 + 1.5 * np.abs(p[:, 1]) - p[:, 2], 0.02 - p[:, 0]) * 0.5
        s.cut((neck, vec(0, -0.2, 1.3), vec(0.3, 0.2, 1.7)), 0.0)
        s.cut(tube([(-0.014, 0, 1.44, 0.070), (-0.010, 0, 1.60, 0.078)], 1), 0.0)
        return s

    def face(self, skin):
        teeth, _ = grin(self.H, skin, 0.074, -0.214, -0.246, 0.008, 6)
        front = self.H.front(skin)
        made = teeth + self.eyes(skin) + self.H.lashes(front, self.lashes, 1.15, 0.038)
        made += self.H.line(front, [(0.042, 0.112, 0.013), (0.095, 0.140, 0.019), (0.160, 0.158, 0.015), (0.236, 0.128, 0.003)], self.brows, 0.55, 4, 0.004)
        return made + self.smile(skin, front, self.lips, 0.082, -0.230)

    def tail(self):
        """Dark hair pulled up from every side into a high tail that burns."""
        out, rng = [], np.random.default_rng(6)
        for i in range(22):
            a = i / 22 * 360 + 4
            front = math.cos(math.radians(a))
            low = 0.335 if front > 0.80 else 0.20 if front > 0.35 else 0.02 if front > -0.2 else -0.27
            j = rng.uniform(-1, 1, 3)
            rows = [(a, low, 0.98, 0.046), (a + 4 * j[0], low + 0.07, 1.03, 0.080), (a + 6 * j[1], (low + 0.50) / 2 + 0.02, 1.05, 0.092), (a + 8 * j[2], 0.475, 1.03, 0.084), (a, 0.540, 0.66, 0.050)]
            looks = self.HAIR if i % 4 else [self.HAIR[0], rgb("#7a2c18"), rgb("#d05a1c")]
            out.append(self.falling(rows, looks, 0.88 + 0.09 * (i % 3)))
        c = vec(-0.200, 0, 0.500)
        out.append(Piece("hair", *rope([(*self.H.h(-0.13, 0, 0.43), 0.052), (*self.H.h(-0.17, 0, 0.53), 0.040), (*self.H.h(-0.22, 0, 0.61), 0.036)], 8)[:2], self.HAIR[0]))
        out.append(hoop("hair", self.H.h(-0.18, 0, 0.545), (-0.45, 0, 1), 0.040, 0.012, 9, 5, TAN, False, 1.5))
        for i in range(24):  # fans out behind, dark at its root and fire at its end
            q = (i * 0.618) % 1 * 2 - 1
            layer = i % 3
            j = rng.uniform(-1, 1, 3)
            far, high, drop = 0.30 + 0.14 * layer + 0.07 * j[0], 0.17 - 0.06 * layer + 0.10 * j[1] - 0.10 * abs(q), 0.36 + 0.16 * layer + 0.20 * j[2]
            y = q * (0.27 - 0.03 * layer) + 0.04 * j[1]
            pts = [(-0.18, y * 0.15, 0.555, 0.046), (-0.24 - far * 0.25, y * 0.55, 0.61 + high * 0.70, 0.090), (-0.25 - far * 0.66, y * 1.00, 0.60 + high * 0.85, 0.098), (-0.25 - far, y * 1.25, 0.57 - drop * 0.18, 0.090), (-0.20 - far, y * 1.30, 0.56 - drop * 0.62, 0.070), (-0.26 - far, y * 1.45, 0.54 - drop, 0.042), (-0.40 - far, y * 1.70, 0.56 - drop * 1.18, 0.003)]
            hot = i % 3 != 1
            made = lock(self.H, c, pts, self.FIRE if hot else [self.HAIR[0], rgb("#6a2414"), rgb("#ff8a24")], "hair", (0.62, 1.0, 0.80, 1.12)[i % 4], 0.8)
            made.glow = hot
            out.append(made)
        for s, a, high, long in ((1, 40, 0.38, 0.60), (-1, 36, 0.40, 0.48), (-1, 62, 0.26, 0.62)):  # some got away
            rows = [(s * (a + 14 * t + 7 * math.sin(i * 1.9)), high - long * t, 1.10 + 0.09 * math.cos(i * 1.9) + 0.06 * t, 0.022 * (1 - 0.5 * t) if i < 7 else 0.003) for i, t in enumerate(np.linspace(0, 1, 8))]
            out.append(self.falling(rows, [self.HAIR[1], rgb("#e0521a"), rgb("#ffb040")], 1.0, True, "hair", 0.7))
        return out

    def leather(self, shirt):
        dark, back, hem = rgb("#574e46"), rgb("#2c2624"), rgb("#8a7256")
        torn = lambda u: 0.018 * np.maximum(0, np.sin(u * 21.0)) + 0.045 * np.maximum(0, np.cos(u * 8.0 + 1.5)) ** 6
        made = [self.gown("apron", 66, -66, 1.060, 0.545, 0.085, 0.036, 16, (0, 0.10, 0.28, 0.46, 0.64, 0.82, 0.95, 1), (dark, back, hem), 0.014, torn, 0.014, 0.03)]
        x = lambda y, z: shirt.front(y, z, start=0.5)
        def bib(u, v):
            z = 1.352 - (1.352 - 1.050) * v
            y = (0.5 - u) * 2 * (0.108 + 0.018 * v)
            return np.stack([np.maximum(x(y, z), 0.108 - 0.20 * np.abs(y)) + 0.013, y, z], 1)
        made.append(cloth("apron", bib, 10, (0, 0.06, 0.25, 0.45, 0.65, 0.85, 1), 0.012, dark * 1.06, back, hem, False, 0.05))
        for s in (1, -1):
            line = [(float(x(s * 0.090, 1.340)[0]) + 0.018, s * 0.090, 1.335), (float(x(s * 0.100, 1.40)[0]) + 0.012, s * 0.100, 1.405), (0.030, s * 0.108, 1.486), (-0.030, s * 0.108, 1.494), (-0.104, s * 0.094, 1.440), (-0.140, s * 0.060, 1.320), (-0.136, 0.0, 1.170)]
            made.append(strand("apron", [(*p, 0.017) for p in line], [LEATHER * 1.3, TAN * 0.85], 4, 0.35, (1, 0, 0.9)))
            made += buckle("apron", (line[0][0] + 0.013, s * 0.091, 1.350), (1, 0, 0.4), UP, 0.020, GOLD, 0.005)
            # the open collar
            root = vec(0.070, s * 0.050, 1.455)
            made.append(strand("coat", [(*(root + vec(-0.065, s * 0.028, 0.030)), 0.016), (*root, 0.030), (*(root + vec(0.030, s * 0.030, -0.050)), 0.024), (*(root + vec(0.034, s * 0.052, -0.082)), 0.002)], [self.CLOTH[1] * 0.9, self.CLOTH[1] * 1.15], 4, 0.30, (0.8, s * 0.3, 0.5)))
        front = lambda deg, z, more: self.ring(np.array([math.radians(deg)]), np.array([max(z, self.torso[0][0])]), more)[0] * vec(1, 1, 0) + UP * z
        made.append(self.strap(lambda a: 1.045 + 0.0 * a, 0.027, 0.054, 0.030, LEATHER * 1.45, LEATHER * 1.9))
        made += buckle("belt", front(0, 1.045, 0.066), (1, 0, 0), UP, 0.034, GOLD, 0.008)
        o = vec(math.cos(0.45), math.sin(0.45), 0)
        p = front(26, 1.02, 0.066)
        made.append(strand("belt", [(*p, 0.016), (*(p + o * 0.030 - UP * 0.10), 0.017), (*(p + o * 0.046 - UP * 0.17), 0.016)], [TAN * 0.8, TAN], 4, 0.25, tuple(o)))
        made.append(button("belt", p + o * 0.046 - UP * 0.175, (o[0], o[1], 0.2), 0.016, GOLD, 0.012, 5))
        # a hammer in a loop on her left side
        deg = 62
        o = vec(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
        side = np.cross(UP, o)
        m = front(deg, 0.955, 0.074)
        made.append(strand("belt", [(*(m + side * 0.02 + UP * 0.10 - o * 0.020), 0.014), (*(m + o * 0.030 + UP * 0.03), 0.014), (*(m + o * 0.026 - UP * 0.03), 0.014), (*(m - o * 0.02 - UP * 0.05), 0.012)], [LEATHER * 1.5, TAN * 0.9], 4, 0.3, tuple(side)))
        made.append(Piece("belt", *rope([(*(m + UP * 0.115 + o * 0.004), 0.014), (*(m - UP * 0.17 + o * 0.022), 0.017)], 6)[:2], TAN * 0.9))
        h = m + UP * 0.115 + o * 0.004
        v, f, _ = rope([(*(h - side * 0.062), 0.027), (*(h - side * 0.052), 0.034), (*(h + side * 0.050), 0.034), (*(h + side * 0.062), 0.027)], 4, 1, 1.0, tuple(o), 0.5)
        made.append(Piece("belt", v, f, rgb("#a8aab8")))
        made.append(Piece("belt", *rope([(*(h - side * 0.012), 0.037), (*(h + side * 0.012), 0.037)], 4, 1, 1.0, tuple(o), 0.5)[:2], GOLD * 0.9))
        o = vec(math.cos(math.radians(-58)), math.sin(math.radians(-58)), 0)
        made += pouch("belt", front(-52, 0.965, 0.070), o, 0.044, 0.052, 0.040, TAN * 0.75, mix(LEATHER, TAN, 0.3), GOLD)
        return made

    def parts(self):
        skin, shirt = self.head(), self.shirt()
        face = self.face(skin)
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (shirt, 1250, False), (self.trousers(), 460, True), (self.boots(), 900, True), (self.limbs(0.0, 1.10, 0.040), 2000, False)]
        made = face + self.tail() + self.leather(shirt)
        for name in ("l", "r"):
            a, e, w = self.arms[name]
            d, up = unit(w - e), unit(e - a)
            made.append(hoop("arm_" + name, a + (e - a) * 0.90, up, 0.060, 0.019, 10, 5, self.CLOTH[1] * 1.05, False, 1.5))
            g = e + (w - e) * 0.42  # the wide edge of a glove
            made.append(Piece("fore_" + name, *rope([(*(g - d * 0.006), 0.052), (*(g + d * 0.006), 0.060), (*(g + d * 0.055), 0.048), (*(w - d * 0.01), 0.036)], 9)[:2], mix(LEATHER, TAN, 0.55)))
            made.append(hoop("fore_" + name, g + d * 0.004, d, 0.057, 0.006, 9, 4, TAN * 1.05))
        for s in (1, -1):
            made.append(hoop("shin_" + ("l" if s > 0 else "r"), (0.0, s * 0.106, 0.405), (0, 0, 1), 0.070, 0.014, 9, 4, mix(LEATHER, TAN, 0.6), False, 2.0))
            made.append(hoop("shin_" + ("l" if s > 0 else "r"), (-0.004, s * 0.106, 0.215), (0.1, 0, 1), 0.068, 0.009, 9, 4, LEATHER * 1.7, False, 1.4))

        def cracks(near):
            h = self.H.h
            lines = [("skin", [h(0.24, 0.075, 0.300), h(0.27, 0.105, 0.235), h(0.27, 0.090, 0.185)], 0.0050), ("skin", [h(0.20, 0.215, -0.075), h(0.24, 0.180, -0.125), h(0.25, 0.165, -0.190)], 0.0048),
                ("skin", [h(0.20, -0.225, -0.060), h(0.22, -0.205, -0.120)], 0.0042), ("skin", [(0.045, -0.030, 1.485), (0.065, -0.012, 1.440), (0.075, -0.020, 1.395)], 0.0055)]
            for name, s in (("l", 1), ("r", -1)):
                a, e, w = self.arms[name]
                o = unit(vec(0.8, s * 0.6, 0.2))
                lines.append(("arms", [e + (w - e) * t + o * 0.045 + vec(0, 0, 0.012 * (-1) ** i) for i, t in enumerate((0.10, 0.20, 0.32))], 0.0060))
            return [gash(part, line, near, r, [rgb("#ff5a14"), rgb("#ffc050"), rgb("#ff5a14")]) for part, line, r in lines]
        return shapes, made, cracks, []

    def weights(self, part, p):
        if part == "apron":  # below the belt it goes with the legs a little
            return {"body": np.ones(len(p), F)}
        return super().weights(part, p)

    def unseen(self, part, p):
        if part == "trousers":
            return (p[:, 2] < 0.36) | (p[:, 2] > 1.02)
        return super().unseen(part, p)

    def skin_colour(self, part, p, n, blush="#b0504a", lid="#3a2c34"):
        c = super().skin_colour(part, p, n, blush, lid)
        if part == "arms":  # gloves
            for name, s in (("l", 1), ("r", -1)):
                a, e, w = self.arms[name]
                d = w - e
                on = ((p - e) @ d / (d @ d) > 0.50) & (p[:, 1] * s > 0)
                c[on] = shade(mix(LEATHER, TAN, 0.15), TAN * 0.95, n[on])
        return c

    def colour(self, part, p, n):
        if part == "trousers":
            return shade(rgb("#3c161c"), rgb("#7c3034"), n)
        return super().colour(part, p, n)
