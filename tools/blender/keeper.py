"""The keeper of the lantern in clean planes: one outfit on two bodies, a woman and a man. Used by latarniczka_planes.py and latarnik_planes.py.
Parts in DYED are painted in greys: the game multiplies them by the colour of the coat or of the flame."""
import math
import numpy as np
from planes_kit import Head, Piece, band, bones, boot, buckle, button, cloth, free, grip, hand, hoop, leg_weights, limb_weights, lock, plate, pouch, rope, sector_weights, shade, strand
from sculpt import F, Shape, ball, frame, loft, mix, rgb, smooth, tube, unit, vec

UP = vec(0, 0, 1)
WHITE = vec(1, 1, 1)
PLUM, MAUVE = rgb("#45203f"), rgb("#87466f")
LEATHER, TAN, DARK = rgb("#4e2c1a"), rgb("#9a6238"), rgb("#2c1a12")
BRASS, GOLD, SHINE = rgb("#8a6424"), rgb("#d8a647"), rgb("#ffdf90")
BONE, PALE = rgb("#a3937c"), rgb("#f2e8d2")
CLOTH, GREY = rgb("#2a2528"), rgb("#5d5352")
WOOD, WORN = rgb("#3f281a"), rgb("#8a6040")
SHIRT = rgb("#eadfca")
HAIR = [rgb("#2a1a14"), rgb("#54352a"), rgb("#80543c")]
STRAND = [rgb("#c8801c"), rgb("#ffc54a"), rgb("#ffe9a0")]


class Keeper:
    DYED = {"coat": "coat", "skirt_l": "coat", "skirt_r": "coat", "cape": "coat", "hood": "coat", "flame": "flame"}
    HELD = {"staff": ("arms",)}
    HAIR, STRAND = HAIR, STRAND

    def __init__(self, woman):
        self.woman = woman
        if woman:
            self.H = Head(0.330, (0.036, 0, 1.706))
            self.H.set_eyes((0.222, 0.128, 0.0), 0.094, 0.044, 0.030, 0.022)
            self.torso = [(0.88, 0.112, 0.158, -0.006), (0.98, 0.100, 0.140, -0.002), (1.08, 0.084, 0.114, 0.002), (1.22, 0.102, 0.144, 0.008), (1.34, 0.108, 0.176, 0.004), (1.43, 0.082, 0.156, -0.008), (1.49, 0.056, 0.088, -0.012)]
            self.up, self.wide, self.skin = 0.0, 0.200, (rgb("#b0694a"), rgb("#f6c8a2"))
            self.neck = 0.045
        else:
            self.H = Head(0.338, (0.040, 0, 1.778))
            self.H.set_eyes((0.222, 0.128, 0.0), 0.090, 0.036, 0.026, 0.008)
            self.torso = [(0.90, 0.112, 0.150, -0.006), (1.00, 0.106, 0.144, -0.002), (1.11, 0.110, 0.150, 0.002), (1.27, 0.134, 0.196, 0.008), (1.40, 0.130, 0.222, 0.002), (1.495, 0.096, 0.192, -0.010), (1.555, 0.066, 0.108, -0.014)]
            self.up, self.wide, self.skin = 0.062, 0.248, (rgb("#9c5c3e"), rgb("#e6b088"))
            self.neck = 0.060
        u, w = self.up, self.wide
        self.fat = 0.021
        self.hold = vec(0.285, -w - 0.205, 1.135 + u * 0.6)
        self.grip = (self.hold, UP, self.fat, (-0.50, -0.86, 0), 1.06 if woman else 1.24, -1)
        self.arms = {"l": (vec(-0.004, w, 1.400 + u), vec(-0.030, w + 0.105, 1.165 + u), vec(0.050, w + 0.150, 0.945 + u * 0.8)),
                     "r": (vec(-0.004, -w, 1.400 + u), vec(-0.010, -w - 0.135, 1.175 + u), grip(Shape(""), *self.grip))}
        self.out = unit((0.50, -0.86, 0))  # where the antler and the lantern reach
        self.hook = self.hold * vec(1, 1, 0) + self.out * 0.370 + UP * (1.985 + u)
        self.waist = 1.055 + u * 0.7

    # --- the body
    def ring(self, a, z, more=0.0):
        """Points around the body at angles a and heights z."""
        t = np.array(self.torso, F)
        rx, ry, cx = (np.interp(z, t[:, 0], t[:, i]) for i in (1, 2, 3))
        return np.stack([cx + np.cos(a) * (rx + more), np.sin(a) * (ry + more), np.broadcast_to(z, np.shape(a))], -1).astype(F)

    def head(self):
        H, s, woman = self.H, Shape("skin", step=0.0023), self.woman
        if woman:
            s.add(H.ball((-0.075, 0, 0.150), (0.380, 0.300, 0.340)))
            s.add(H.ball((0.095, 0, -0.070), (0.262, 0.222, 0.300)), 0.10)
            for y in (1, -1):
                s.add(H.tube([(-0.05, y * 0.198, -0.11, 0.046), (0.03, y * 0.162, -0.250, 0.050), (0.16, y * 0.070, -0.355, 0.046), (0.24, 0, -0.388, 0.042)]), 0.07)
                s.add(H.ball((0.180, y * 0.142, -0.120), (0.098, 0.088, 0.085)), 0.050)
            s.add(H.ball((0.264, 0, -0.378), (0.042, 0.044, 0.038)), 0.030)
            s.add(H.ball((0.222, 0, -0.262), (0.108, 0.120, 0.106)), 0.040)
            for y in (1, -1):
                s.add(H.tube([(0.306, y * 0.03, 0.088, 0.020), (0.290, y * 0.13, 0.116, 0.022), (0.208, y * 0.218, 0.096, 0.020)]), 0.035)
                s.cut(H.ball((0.345, y * 0.130, 0.000), (0.080, 0.096, 0.060)), 0.018)
            s.add(H.tube([(0.300, 0, 0.060, 0.017), (0.334, 0, -0.030, 0.013), (0.372, 0, -0.104, 0.016)]), 0.014)
            for y in (1, -1):
                s.add(H.ball((0.340, y * 0.022, -0.118), (0.025, 0.015, 0.014)), 0.009)
        else:
            s.add(H.ball((-0.075, 0, 0.155), (0.385, 0.302, 0.335)))
            s.add(H.ball((0.085, 0, -0.085), (0.262, 0.222, 0.315)), 0.09)
            for y in (1, -1):
                s.add(H.tube([(-0.05, y * 0.226, -0.10, 0.050), (0.02, y * 0.202, -0.275, 0.054), (0.16, y * 0.112, -0.395, 0.052), (0.25, 0, -0.420, 0.054)]), 0.055)
                s.add(H.ball((0.198, y * 0.172, -0.090), (0.084, 0.076, 0.056)), 0.030)
                s.add(H.ball((0.278, y * 0.030, -0.405), (0.050, 0.050, 0.050)), 0.022)
            s.add(H.ball((0.226, 0, -0.262), (0.110, 0.140, 0.120)), 0.034)
            for y in (1, -1):
                s.add(H.tube([(0.332, y * 0.03, 0.070, 0.030), (0.314, y * 0.13, 0.092, 0.034), (0.222, y * 0.222, 0.090, 0.028)]), 0.020)
                s.cut(H.ball((0.348, y * 0.130, -0.004), (0.082, 0.096, 0.056)), 0.012)
            s.add(H.tube([(0.310, 0, 0.064, 0.026), (0.360, 0, -0.022, 0.021), (0.408, 0, -0.110, 0.024)]), 0.009)
            for y in (1, -1):
                s.add(H.ball((0.358, y * 0.034, -0.132), (0.035, 0.022, 0.020)), 0.006)
        for y in (1, -1):
            s.add(H.ball((-0.035, y * 0.300, -0.010), (0.052, 0.024, 0.086)), 0.012)
        H.add_lids(s, 0.007, 0.012)
        z, r = self.H.at[2], self.neck
        s.add(tube([(-0.020, 0, z - 0.285, r * 1.5), (-0.014, 0, z - 0.195, r * 1.05), (0.000, 0, z - 0.10, r)], 4), 0.014)
        s.add(ball((0.030, 0, 1.395 + self.up), (0.070, 0.105, 0.075)), 0.03)
        return s

    def scalp(self):
        H, s = self.H, Shape("hair", step=0.004)
        s.add(H.ball((-0.092, 0, 0.172), (0.394, 0.326, 0.350)))
        s.add(H.ball((-0.165, 0, -0.100), (0.270, 0.262, 0.300)), 0.06)
        def face(p):
            x, y, z = H.back(p)
            return np.minimum(np.maximum(z - 0.322 + 0.6 * np.maximum(0, np.abs(y) - 0.10), 0.02 - x), np.maximum(z - 0.07, -0.085 - x)) * H.S
        s.cut((face, vec(*H.h(-0.6, -0.5, -0.6)), vec(*H.h(0.6, 0.5, 0.45))), 0.004)
        return s

    def vest(self):
        s, u = Shape("vest", step=0.0042), self.up
        s.add(loft(self.torso, 0.006))
        if self.woman:
            for y in (1, -1):
                s.add(ball((0.062, y * 0.062, 1.298), (0.068, 0.070, 0.074)), 0.030)
        def neck(p):
            return np.maximum(1.368 + u + 1.7 * np.abs(p[:, 1]) - p[:, 2], 0.02 - p[:, 0]) * 0.5
        s.cut((neck, vec(0, -0.2, 1.3), vec(0.3, 0.2, 1.7)), 0.0)
        return s

    def coat(self):
        s, u, more = Shape("coat", step=0.0040), self.up, 0.022
        s.add(loft(self.torso, more))
        k = 1.0 if self.woman else 1.18
        for y in (1, -1):
            if self.woman:
                s.add(ball((0.052, y * 0.074, 1.298), (0.084, 0.082, 0.084)), 0.035)
            a, e, w = self.arms["l" if y > 0 else "r"]
            d2, far = unit(w - e), float(np.linalg.norm(w - e))
            s.add(tube([(-0.008, y * 0.07, 1.468 + u, 0.040 * k), (-0.006, y * self.wide * 0.66, 1.450 + u, 0.052 * k), (*a, 0.061 * k)], 4), 0.02)
            s.add(tube([(*a, 0.061 * k), (*(a + (e - a) * 0.5), 0.055 * k), (*e, 0.049 * k), (*(e + d2 * far * 0.75), 0.043 * k)], 5), 0.022)
        def front(p):  # open over the vest, wider at the top
            x, y, z = p.T
            gap = 0.056 + 0.20 * np.maximum(0, z - 1.24 - u) + (0.0 if self.woman else 0.012)
            return np.maximum(np.abs(y) - gap, 0.015 - x) * 0.8
        s.cut((front, vec(0, -0.2, 0.8), vec(0.35, 0.2, 1.75)), 0.0)
        s.cut(tube([(-0.014, 0, 1.43 + u, 0.072 * k), (-0.010, 0, 1.60 + u, 0.080 * k)], 1), 0.0)
        return s

    def hands(self):
        s = Shape("arms", step=0.0022)
        k = 1.0 if self.woman else 1.18
        for name in ("l", "r"):
            a, e, w = self.arms[name]
            s.add(tube([(*(e + (w - e) * 0.55), 0.034 * k), (*w, 0.025 * k)], 1), 0.02)
        a, e, w = self.arms["l"]
        hand(s, w, unit((0.20, 0.10, -1)), (0.10, -1, 0.0), ((0.14, 0.18, 0.12), (0.20, 0.24, 0.16), (0.26, 0.30, 0.2), (0.34, 0.36, 0.3)), (0.20, 0.07, 0.07, 0.24), 1 if self.left_thumb() else -1, 1.02 if self.woman else 1.22)
        grip(s, *self.grip)
        free(s, self.hold, UP, self.fat * 1.02)
        return s

    def left_thumb(self):
        return True

    def trousers(self):
        s, u = Shape("trousers", step=0.0042), self.up
        k = 1.0 if self.woman else 1.06
        s.add(loft([(0.84, 0.090, 0.128 * k, -0.006), (0.93, 0.106, 0.150 * k, -0.006), (1.02, 0.094, 0.132 * k, 0)]))
        for y in (1, -1):
            s.add(tube([(-0.006, y * 0.080, 0.90, 0.090 * k), (0.012, y * 0.094, 0.74, 0.079 * k), (0.018, y * 0.102, 0.57, 0.062 * k), (0.002, y * 0.105, 0.47, 0.060 * k), (0.0, y * 0.106, 0.38, 0.050)], 5), 0.03)
        return s

    def boots(self):
        s = Shape("boots", step=0.0036)
        for y in (1, -1):
            boot(s, y * 0.106, 0.94 if self.woman else 1.06, 0.420, 0.062 if self.woman else 0.068)
        return s

    def hooded(self):
        """The hood lies on the back, its edge goes round the neck like a thick scarf."""
        s, u = Shape("hood", step=0.0042), self.up
        k = 1.0 if self.woman else 1.16
        line = []
        for q, z, r in ((62, 1.415, 0.022), (82, 1.452, 0.030), (115, 1.478, 0.036), (150, 1.490, 0.042), (180, 1.492, 0.044), (210, 1.490, 0.042), (245, 1.478, 0.038), (280, 1.452, 0.036), (312, 1.412, 0.034), (345, 1.368, 0.028)):
            a = math.radians(q)
            line.append((-0.020 + math.cos(a) * 0.098 * k, math.sin(a) * 0.112 * k, z + u, r))
        s.add(tube(line, 4))
        s.add(ball((-0.135 * k, 0, 1.400 + u), (0.058, 0.122 * k, 0.088), None), 0.030)
        s.add(ball((-0.158 * k, 0, 1.325 + u), (0.036, 0.070 * k, 0.070), None), 0.030)
        s.cut(ball((-0.095 * k, 0, 1.505 + u), (0.036, 0.074 * k, 0.050)), 0.016)
        return s

    def skull_frame(self):
        """Middle, and (across, up, out) of the skull on the left shoulder."""
        a = self.arms["l"][0]
        out = unit((0.50, 0.84, 0.20))
        _, side, n = frame(UP, out)
        return a + vec(0.030, 0.062, 0.030) * (1.0 if self.woman else 1.12), side, unit(UP - n * float(UP @ n)), n

    def skull(self):
        s = Shape("skull", step=0.0030)
        c, x, y, n = self.skull_frame()
        k = 1.0 if self.woman else 1.14
        at = lambda a, b, d: tuple(c + (x * a + y * b + n * d) * k)
        axes = (x, y, n)
        s.add(ball(at(0, 0.040, -0.010), (0.078 * k, 0.070 * k, 0.062 * k), axes))
        s.add(ball(at(0, -0.045, 0.022), (0.046 * k, 0.066 * k, 0.040 * k), axes), 0.022)
        for e in (1, -1):
            s.add(tube([(*at(e * 0.020, 0.030, 0.050), 0.012 * k), (*at(e * 0.052, 0.034, 0.040), 0.014 * k), (*at(e * 0.074, 0.006, 0.014), 0.013 * k)], 3), 0.010)
            s.add(tube([(*at(e * 0.070, -0.006, 0.010), 0.014 * k), (*at(e * 0.046, -0.036, 0.030), 0.012 * k)], 1), 0.012)
            s.cut(ball(at(e * 0.040, 0.006, 0.056), (0.023 * k, 0.020 * k, 0.034 * k), axes), 0.003)
            s.cut(ball(at(e * 0.011, -0.066, 0.066), (0.008 * k, 0.015 * k, 0.020 * k), axes), 0.002)
        return s

    # --- what hangs, shines and is buckled
    def fangs(self):
        out = []
        c, x, y, n = self.skull_frame()
        k = 1.0 if self.woman else 1.14
        at = lambda a, b, d: c + (x * a + y * b + n * d) * k
        for e in (1, -1):
            out.append(strand("skull", [(*at(e * 0.028, -0.084, 0.044), 0.011 * k), (*at(e * 0.032, -0.112, 0.052), 0.009 * k), (*at(e * 0.028, -0.142, 0.046), 0.001)], [BONE, PALE, WHITE], 5, 0.9))
            for a in (0.009, 0.044):
                out.append(strand("skull", [(*at(e * a, -0.088, 0.050 - a * 0.3), 0.0075 * k), (*at(e * a, -0.114, 0.050 - a * 0.3), 0.003)], [BONE, PALE], 4, 0.9))
        a, e, _ = self.arms["l"]
        d = unit(e - a)
        r = 0.072 * k
        side = unit((0.45, 1, 0.1))
        for i in (0, 1):  # brass lames on the arm, under the skull
            q = a + d * (0.058 + 0.052 * i) * k
            out.append(plate("arm_plate", q, q + d * 0.062 * k, r + 0.006 - 0.004 * i, r + 0.010 - 0.004 * i, side, 78, 6, mix(BRASS, GOLD, 0.5), SHINE * 0.9, 0.010))
            for t in (-58, 0, 58):
                _, b, m = frame(d, side)
                o = m * math.cos(math.radians(t)) + b * math.sin(math.radians(t))
                out.append(button("arm_plate", q + d * 0.030 * k + o * (r + 0.012 - 0.004 * i), o, 0.0065, SHINE, 0.006, 5))
        q = a + d * 0.150 * k
        out.append(hoop("arm_plate", q, d, 0.060 * k, 0.010, 9, 4, LEATHER * 1.3, False, 1.6))
        # a brass edge behind the skull
        out.append(plate("arm_plate", a - d * 0.075 * k, a + d * 0.055 * k, 0.062 * k, 0.080 * k, unit((0.05, 1, 0.5)), 105, 8, mix(BRASS, GOLD, 0.35), SHINE * 0.85, 0.010))
        return out

    def skirt(self, s):
        """One half of the long coat: from the front edge to the split at the back."""
        w, low = self.waist - 0.010, 0.315
        wide = 1.0 if self.woman else 1.05
        def f(u, v):
            a = np.radians(30 + (150 - 14 * v) * u)  # the split opens downwards
            fall = v
            edge = smooth(0.20, 0.0, u)  # the front edge swings aside
            a = a + np.radians(10) * edge * fall
            fold = (np.sin(u * 17.0 + 0.6) * 0.5 + np.sin(u * 9.0 + 2.0) * 0.5) * smooth(0.10, 0.8, v)
            r = 0.160 * fall ** 1.15 + 0.022 * fold
            z = w - (w - low) * fall * (1 - 0.16 * np.sin(np.clip(u, 0, 1) * math.pi)) 
            p = self.ring(a, np.maximum(z, self.torso[0][0]), 0.026)
            x = p[:, 0] + np.cos(a) * r * 1.20 - 0.060 * fall ** 2
            y = p[:, 1] + np.sin(a) * r * 1.05 * wide + 0.012 * fall * smooth(0.8, 1.0, u)
            return np.stack([x, y * s, z], 1)
        return cloth("skirt_" + ("l" if s > 0 else "r"), f, 15, (0, 0.06, 0.16, 0.30, 0.46, 0.62, 0.78, 0.94, 1), 0.012, WHITE * 0.92, WHITE * 0.42, WHITE * 0.68, s > 0, 0.022)

    def cape_line(self):
        u0, k = self.up, 1.0 if self.woman else 1.10
        far = self.wide + 0.078 * k
        def f(u, v):
            a = np.radians(58 - 262 * u)  # left front, front, right, back
            side = np.maximum(0, -np.sin(a))
            long = 0.030 + 0.205 * smooth(0.05, 0.42, u) - 0.150 * smooth(0.74, 1.0, u)
            over = np.sin(np.clip(v / 0.50, 0, 1) * math.pi / 2)  # first along the shoulder, then down
            drop = np.clip((v - 0.30) / 0.70, 0, 1)
            y = np.sin(a) * (0.095 + (np.where(np.sin(a) < 0, far, 0.165 * k) - 0.095) * over + 0.030 * drop)
            x = -0.014 + np.cos(a) * (0.088 + (0.074 if not self.woman else 0.060) * over + 0.016 * drop + 0.010 * np.sin(a * 8.0) * drop)
            z = 1.470 + u0 - 0.055 * over * side - 0.075 * over * (1 - side) - long * drop
            return np.stack([x, y, z], 1)
        return f

    def cape(self):
        """Over the right shoulder only: short at the left front, long over the arm."""
        return cloth("cape", self.cape_line(), 22, (0, 0.16, 0.32, 0.50, 0.66, 0.82, 0.94, 1), 0.012, WHITE * 0.96, WHITE * 0.45, WHITE * 0.70, False, 0.018)

    def belt_band(self, z_of, high, more, colour, edge, part="belt", n=26):
        def f(u, v):
            a = u * math.tau
            z = z_of(a) + high * (1 - 2 * v)
            return self.ring(a, z, more)
        return cloth(part, f, n, (0, 0.14, 0.86, 1), 0.012, colour, DARK, edge, False)

    def belts(self, coat):
        w, out = self.waist, []
        leather = mix(LEATHER, TAN, 0.45)
        def low(a):
            return w - 0.055 - 0.045 * np.sin(a - 0.35) * -1 - 0.010
        out.append(self.belt_band(lambda a: w + 0.0 * a, 0.034, 0.040, leather, LEATHER * 1.25))
        out.append(self.belt_band(low, 0.016, 0.056, TAN * 0.78, LEATHER))
        front = self.ring(np.array([0.10]), np.array([w]), 0.054)[0]
        n = unit((1, 0.10, 0))
        out += buckle("belt", front, n, UP, 0.040, GOLD, 0.0085)
        for q in (-52, 42, 74):  # loops on the belt
            a = np.array([math.radians(q)])
            p, o = self.ring(a, np.array([w]), 0.050)[0], unit((math.cos(a[0]), math.sin(a[0]), 0))
            _, side, nn = frame(UP, o)
            v = [p + side * x + UP * z + nn * d for d in (0, 0.009) for x, z in ((-0.009, -0.040), (0.009, -0.040), (0.009, 0.040), (-0.009, 0.040))]
            out.append(Piece("belt", v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], LEATHER * 1.1))
        # the case for cards at the right hip
        a = math.radians(-76)
        o = vec(math.cos(a), math.sin(a), 0)
        p = self.ring(np.array([a]), np.array([w - 0.10]), 0.062)[0]
        out += pouch("case", p - UP * 0.050, o, 0.040, 0.072, 0.042, TAN * 0.85, mix(LEATHER, TAN, 0.25), GOLD)
        # three fangs on a cord at the left one
        for i, q in enumerate((46, 62, 78)):
            a = math.radians(q)
            p = self.ring(np.array([a]), np.array([w - 0.095]), 0.066)[0]
            o = unit((math.cos(a), math.sin(a), 0))
            long = (0.085, 0.115, 0.090)[i]
            out.append(hoop("charm", p + UP * 0.010, unit(np.cross(o, UP)), 0.011, 0.0035, 6, 4, GOLD))
            out.append(strand("charm", [(*p, 0.008), (*(p - UP * 0.022), 0.015), (*(p - UP * long * 0.55 + o * 0.006), 0.012), (*(p - UP * long + o * 0.016), 0.001)], [BONE, PALE, PALE, WHITE], 5, 0.8))
            out.append(hoop("charm", p - UP * 0.020, UP, 0.014, 0.004, 6, 4, LEATHER * 1.4))
        return out

    def trims(self, vest, coat):
        out, u = [], self.up
        x = lambda s, y, z: float(s.front(y, z, start=0.45)[0])
        for z in (1.120, 1.180, 1.240, 1.300):  # buttons of the vest
            z += u * 0.9
            out.append(button("trim", (x(vest, 0, z), 0, z), (1, 0, 0.05), 0.0105, GOLD, 0.010))
        line = [(x(vest, 0.0, z) + 0.001, 0.0, z, 0.0045) for z in np.linspace(self.waist, 1.35 + u, 6)]
        v, f, _ = rope(line, 4)
        out.append(Piece("trim", v, f, PLUM * 0.75))
        gap = 0.056 + (0 if self.woman else 0.012)
        for z in (1.135, 1.200, 1.265, 1.330):  # bars of brass on the left, buttons on the right
            z += u * 0.9
            g = gap + 0.20 * max(0, z - 1.24 - u)
            pts = [(x(coat, y, z) + 0.003, y, z, r) for y, r in ((g + 0.012, 0.0055), (g + 0.036, 0.0065), (g + 0.058, 0.0055), (g + 0.066, 0.001))]
            out.append(strand("trim", pts, [GOLD, SHINE, GOLD], 4, 0.6, (1, 0, 0)))
            if z < 1.24 + u:
                out.append(button("trim", (x(coat, -g - 0.018, z), -g - 0.018, z), (1, -0.3, 0), 0.0105, GOLD, 0.010))
        # two points of the vest under the belt
        def f(a0, a1, s):
            def g(t, v):
                a = np.radians(a0 + (a1 - a0) * t) * s
                z = self.waist - 0.02 - (0.120 + 0.085 * np.sin(np.clip(t * 1.25, 0, 1) * math.pi) ** 1.0 - 0.04 * t) * v
                return self.ring(a, np.maximum(z, self.torso[0][0]), 0.016 + 0.014 * v) * vec(1, 1, 0) + np.outer(z, UP)
            return g
        for s in (1, -1):
            out.append(cloth("points", f(2, 42, s), 5, (0, 0.5, 0.92, 1), 0.010, mix(PLUM, MAUVE, 0.55), PLUM * 0.6, PLUM * 1.1, s < 0))
        # a collar that stands a little, and the white shirt under it
        z0 = 1.440 + u
        k = 1.0 if self.woman else 1.18
        for s in (1, -1):
            def g(t, v, s=s):
                a = np.radians(24 + 120 * t) * s
                r = 0.066 * k + 0.018 * v
                z = z0 - 0.045 * (1 - t) ** 2 * (1 - v) + 0.060 * v * (1 - 0.25 * t)
                return np.stack([-0.008 + np.cos(a) * r * 1.0 + 0.022 * (1 - t) ** 2, np.sin(a) * r * 1.05, z], 1)
            out.append(cloth("collar", g, 5, (0, 0.85, 1), 0.009, mix(PLUM, MAUVE, 0.5), PLUM, MAUVE, s < 0))
            out.append(strand("collar", [(x(vest, s * y, z) + 0.002, s * y, z, r) for y, z, r in ((0.004, 1.362 + u, 0.010), (0.026, 1.402 + u, 0.014), (0.048, 1.440 + u, 0.014))], [SHIRT, SHIRT, SHIRT * 0.9], 4, 0.5, (1, 0, 0.3)))
        # the pin of the cape and a strap to the guard
        q = self.cape_line()(np.array([0.05]), np.array([0.62]))[0] + vec(0.020, 0.004, 0.004)
        out += buckle("trim", q, (1, 0.25, 0.45), (0.3, 0.6, 1), 0.026, GOLD, 0.0075)
        out.append(button("trim", q - vec(0.012, 0, 0.004), (1, 0.25, 0.45), 0.021, BRASS * 1.2, 0.010, 4))
        end = self.arms["l"][0] + vec(0.062, -0.020, 0.010)
        out.append(strand("trim", [(*q, 0.013), (*((q + end) / 2 + vec(0.020, 0, 0.004)), 0.014), (*end, 0.013)], [TAN * 0.8, LEATHER * 1.3], 4, 0.4, (1, 0, 0.3)))
        return out

    def cuffs(self):
        out = []
        k = 1.0 if self.woman else 1.17
        for name in ("l", "r"):
            a, e, w = self.arms[name]
            d = unit(w - e)
            end = w - d * 0.022
            v, f, t = rope([(*end, 0.030 * k), (*(end + d * 0.003), 0.044 * k), (*(end - d * 0.055), 0.053 * k), (*(end - d * 0.105), 0.066 * k), (*(end - d * 0.110), 0.060 * k), (*(end - d * 0.055), 0.044 * k)], 9)
            out.append(Piece("cuff_" + name, v, f, np.where(((t > 0.7) | (t < 0.15))[:, None], LEATHER * 0.8, mix(LEATHER, TAN, 0.55))))
            out.append(hoop("cuff_" + name, end - d * 0.100, d, 0.065 * k, 0.0055, 9, 4, TAN))
            _, b, n = frame(d, (0.2, 1 if name == "l" else -1, 0.4))
            for q in (-0.5, 0.5):
                o = unit(n + b * q)
                out.append(button("cuff_" + name, end - d * 0.072 + o * 0.056 * k, o, 0.0075, GOLD, 0.008, 5))
        for s in (1, -1):  # folded tops of the boots, straps over the foot
            y, part = s * 0.106, "knee_" + ("l" if s > 0 else "r")
            b = 1.0 if self.woman else 1.10
            v, f, t = rope([(-0.004, y, 0.300, 0.074 * b), (-0.004, y, 0.305, 0.090 * b), (-0.004, y, 0.395, 0.086 * b), (-0.004, y, 0.440, 0.082 * b), (-0.004, y, 0.440, 0.066 * b), (-0.004, y, 0.400, 0.056 * b)], 9)
            v = np.array(v)
            for i in range(9, 18):  # the edge is cut into points
                v[i, 2] += (0.022 if i % 2 else -0.016)
            out.append(Piece(part, v, f, np.where((t > 0.6)[:, None], LEATHER * 0.7, mix(LEATHER, TAN, 0.62)) * np.ones((len(f), 1))))
            big = 0.94 if self.woman else 1.06
            out.append(hoop(part, (0.018 * big, y, 0.122 * big), unit((0.55, 0, 1)), 0.064 * big, 0.0085, 10, 4, TAN * 0.8, False, 1.5))
            out += buckle(part, (0.020 * big, y + s * 0.066 * big, 0.122 * big), (0, s, 0.1), UP, 0.014, GOLD, 0.004)
        return out

    def staff(self):
        """Wood, a grip wrapped in strips, a piece of antler of the colossus."""
        out, u = [], self.up
        base = self.hold * vec(1, 1, 0)
        side = unit(np.cross(self.out, UP))
        at = lambda s, z, q=0.0: base + self.out * s + side * q + UP * z
        r = self.fat
        top = self.hold[2] + 0.190
        rows = [(0.018, 0.016, 0.0, 0.024), (0.0, 0.25, 0.012, 0.022), (0.014, 0.50, -0.004, 0.0235), (-0.004, 0.72, 0.006, 0.0215), (0.0, self.hold[2] - 0.20, 0, 0.022)]
        v, f, t = rope([(*at(s, z, q), w) for s, z, q, w in rows], 7)
        rng = np.random.default_rng(5)
        out.append(Piece("staff", v, f, mix(WOOD, WORN, rng.uniform(0.15, 0.75, (len(f), 1)))))
        v, f, t = rope([(*at(0, z), r - 0.002) for z in (self.hold[2] - 0.205, self.hold[2] - 0.10, self.hold[2], self.hold[2] + 0.10, top)], 8)
        out.append(Piece("staff", v, f, BONE * 0.85))
        for i in range(11):  # strips of hide, none where the hand is
            z = self.hold[2] - 0.190 + 0.036 * i
            if abs(z - self.hold[2]) > 0.062 * (1.0 if self.woman else 1.2):
                out.append(hoop("staff", at(0, z), unit(UP + self.out * (0.30 if i % 2 else -0.30)), r + 0.0020, 0.0065, 8, 4, mix(BONE, PALE, 0.45 if i % 2 else 0.1), False, 2.2))
        g = lambda z: z + u
        z0 = top - 0.01
        out.append(strand("staff", [(*at(0, z0), 0.0245), (*at(-0.004, g(1.50), 0.004), 0.027), (*at(-0.012, g(1.57)), 0.033)], [WORN * 0.9, WORN * 1.1], 7, 1.0))
        bone = [WORN * 1.1, BONE, mix(BONE, PALE, 0.6), PALE, PALE, WHITE]
        out.append(strand("staff", [(*at(s, g(z), q), w) for s, z, q, w in ((-0.012, 1.56, 0, 0.033), (0.006, 1.66, 0.003, 0.030), (0.024, 1.76, 0, 0.029), (0.072, 1.870, 0, 0.029), (0.155, 1.950, 0, 0.027), (0.260, 1.985, 0, 0.023), (0.370, 1.995, 0, 0.0185), (0.450, 2.045, 0, 0.012), (0.505, 2.130, 0, 0.0015))], bone, 7, 1.0))
        out.append(strand("staff", [(*at(s, g(z), q), w) for s, z, q, w in ((-0.016, 1.560, 0, 0.022), (-0.050, 1.612, 0, 0.020), (-0.054, 1.618, 0, 0.012))], [WORN, WORN, PALE], 6, 1.0))  # a sawn off branch
        for line in (((0.016, 1.72, 0, 0.022), (-0.045, 1.780, 0.010, 0.019), (-0.085, 1.860, 0.014, 0.013), (-0.080, 1.960, 0.010, 0.0015)),
                     ((0.080, 1.875, 0, 0.021), (0.046, 1.960, -0.012, 0.018), (0.050, 2.050, -0.018, 0.012), (0.018, 2.150, -0.016, 0.0015)),
                     ((0.215, 1.970, 0, 0.019), (0.205, 2.050, 0.012, 0.016), (0.180, 2.130, 0.018, 0.010), (0.120, 2.210, 0.016, 0.0015))):
            out.append(strand("staff", [(*at(s, g(z), q), w) for s, z, q, w in line], [mix(BONE, PALE, 0.4), PALE, WHITE], 6, 1.0))
        return out

    def lantern(self):
        """Six sides of brass and glass; the glass shines with the flame behind it."""
        out, c = [], self.hook * vec(1, 1, 0)
        top = float(self.hook[2])
        side = unit(np.cross(self.out, UP))
        out.append(hoop("lantern", self.hook - UP * 0.032, side, 0.044, 0.0065, 10, 4, GOLD))
        def turned(rows, looks):
            v, f, t = rope([(*(c + UP * (top + z)), r) for z, r in rows], 6)
            at = np.minimum((t * (len(rows) - 1)).astype(int), len(looks) - 1)
            out.append(Piece("lantern", v, f, np.array(looks)[at]))
        turned([(-0.070, 0.010), (-0.082, 0.018), (-0.095, 0.012), (-0.105, 0.030), (-0.135, 0.036), (-0.142, 0.050), (-0.150, 0.050), (-0.205, 0.112), (-0.222, 0.118), (-0.236, 0.112)], [GOLD, GOLD, BRASS, GOLD * 0.9, SHINE * 0.9, GOLD, mix(BRASS, GOLD, 0.45), SHINE * 0.9, BRASS])
        turned([(-0.452, 0.076), (-0.462, 0.090), (-0.480, 0.092), (-0.490, 0.080), (-0.525, 0.030), (-0.532, 0.016), (-0.545, 0.018), (-0.570, 0.002)], [BRASS, SHINE * 0.9, GOLD, mix(BRASS, GOLD, 0.3), BRASS, GOLD, GOLD])
        hi, lo, rh, rl = -0.236, -0.453, 0.100, 0.072
        # the corners of rope() begin along its first axis: the same axis here
        way = UP
        a = vec(0, 0, 1) if abs(way[2]) < 0.9 else vec(1, 0, 0)
        b = np.cross(-UP, a)
        corner = lambda i, r: a * math.cos(i / 6 * math.tau) * r + b * math.sin(i / 6 * math.tau) * r
        for i in range(6):
            p, q = c + corner(i, rh) + UP * (top + hi), c + corner(i, rl) + UP * (top + lo)
            p2, q2 = c + corner(i + 1, rh) + UP * (top + hi), c + corner(i + 1, rl) + UP * (top + lo)
            v, f, _ = rope([(*p, 0.0085), (*q, 0.0085)], 4)
            out.append(Piece("lantern", v, f, GOLD))
            n = unit(np.cross(p2 - p, q - p))
            if n @ (p - c - UP * (top + hi)) < 0:
                n = -n
            def pane(points, lift, colour, part="flame"):
                pts = []
                for x, z in points:  # x across from -1 to 1, z from 0 at the bottom to 1
                    l, r_ = q + (p - q) * z, q2 + (p2 - q2) * z
                    pts.append((l + r_) / 2 + (r_ - l) / 2 * x + n * lift)
                out.append(Piece(part, pts, [tuple(range(len(pts)))], colour, True))
            for j in range(5):  # brightest beside the fire
                pane([(-1, j / 5), (1, j / 5), (1, j / 5 + 0.2), (-1, j / 5 + 0.2)], -0.004, WHITE * (0.84, 0.80, 0.70, 0.59, 0.48)[j])
            pane([(0, 0.03), (0.42, 0.14), (0.50, 0.32), (0.26, 0.56), (0.20, 0.72), (-0.06, 0.92), (-0.10, 0.66), (-0.40, 0.44), (-0.48, 0.22), (-0.34, 0.08)], 0.000, WHITE * 1.0)
            pane([(0, 0.06), (0.26, 0.14), (0.26, 0.32), (0.06, 0.56), (-0.16, 0.38), (-0.28, 0.20)], 0.002, rgb("#fffbe8"), "light")
            for s in (1, -1):  # an arch of brass at the top
                v, f, _ = rope([(*(q + (p - q) * z + ((q2 + (p2 - q2) * z) - (q + (p - q) * z)) * (0.5 + 0.5 * x) + n * 0.002), 0.0042) for x, z in ((s * 0.95, 0.66), (s * 0.66, 0.84), (0, 0.97))], 4)
                out.append(Piece("lantern", v, f, GOLD * 0.9))
        return out

    # --- hair
    def on(self, az, h, k=1.0):
        c, big = vec(-0.092, 0, 0.172), vec(0.398, 0.330, 0.354)
        a = math.radians(az)
        t = (h - c[2]) / big[2]
        flat = math.sqrt(max(0.02, 1 - min(1, t) ** 2)) if t > 0 else 1.0 - 0.10 * min(1.5, -t)
        return vec(c[0] + math.cos(a) * big[0] * flat * k, math.sin(a) * big[1] * flat * k, c[2] + (h - c[2]) * (k if t > 0 else 1))

    def falling(self, rows, looks=None, k=1.0, glow=False, part="hair", flat=0.48):
        """A lock along (azimuth, height, distance, radius)."""
        H = self.H
        pts = [(*self.on(az, h, far), r) for az, h, far, r in rows]
        made = lock(H, vec(-0.092, 0, 0.10), pts, looks or self.HAIR, part, k, flat)
        made.glow = glow
        return made

    def crown(self):
        """Locks from the parting over the top and a little aside: without them the head looks cut flat."""
        out = []
        for s in (1, -1):
            for i, line in enumerate((((0.262, 0.020, 0.375, 0.030), (0.205, 0.085, 0.475, 0.070), (0.060, 0.175, 0.530, 0.092), (-0.140, 0.225, 0.490, 0.100), (-0.320, 0.210, 0.350, 0.088), (-0.440, 0.160, 0.140, 0.008)),
                                      ((0.245, 0.006, 0.395, 0.028), (0.165, 0.038, 0.520, 0.066), (0.010, 0.075, 0.590, 0.088), (-0.180, 0.095, 0.565, 0.096), (-0.370, 0.085, 0.420, 0.088), (-0.480, 0.060, 0.170, 0.008)),
                                      ((0.225, 0.075, 0.385, 0.050), (0.150, 0.165, 0.440, 0.085), (0.000, 0.225, 0.445, 0.100), (-0.180, 0.250, 0.390, 0.105), (-0.340, 0.215, 0.250, 0.090), (-0.440, 0.170, 0.060, 0.008)))):  # the last one closes the gap under the others
                lift = 0.012 * (i if s > 0 else 1 - i) if i < 2 else 0.0
                out.append(lock(self.H, vec(-0.092, 0, 0.10), [(x, s * y, z + lift, r) for x, y, z, r in line], self.HAIR, "hair", 0.92 + 0.05 * (i % 2) + 0.03 * (s > 0), 0.46))
        return out

    def mens_hair(self):
        out = self.crown()
        rng = np.random.default_rng(8)
        for s in (1, -1):
            for i in range(8):  # from the parting over the ears to the jaw
                j = rng.uniform(-1, 1, 4)
                a0, a1 = 24 + i * 21, 72 + i * 15.5
                end = -0.335 + 0.05 * j[0] - 0.05 * (i > 3)
                gold = s > 0 and i == 0
                mid_ = lambda t: s * (a0 + (a1 - a0) * t)
                swing = 9 * j[1]
                rows = [(mid_(0), 0.470, 0.94, 0.060), (mid_(0.18), 0.485, 1.06, 0.098), (mid_(0.55), 0.350, 1.10 + 0.02 * j[2], 0.116), (mid_(0.90), 0.120, 1.11, 0.112), (mid_(1.0) + swing * 0.5, -0.080, 1.13 + 0.03 * j[3], 0.098), (mid_(1.0) - swing, -0.220, 1.05, 0.078), (mid_(1.0) + swing * 0.6, end + 0.030, 1.20, 0.044), (mid_(1.0) + swing * 1.5, end + 0.010, 1.36, 0.003)]
                out.append(self.falling(rows, None, 0.90 + 0.07 * ((i * 3) % 4)))
                if gold:  # the one that shines
                    out.append(self.falling([(s * 17, 0.455, 1.02, 0.026), (s * 27, 0.465, 1.18, 0.040), (s * 45, 0.345, 1.235, 0.042), (s * 62, 0.140, 1.235, 0.038), (s * 69, -0.050, 1.25, 0.030), (s * 64, -0.190, 1.20, 0.003)], self.STRAND, 0.92, True))
            for i in range(6):  # a second layer, so that it is thick from behind
                j = rng.uniform(-1, 1, 3)
                a = s * (98 + i * 15)
                out.append(self.falling([(a, 0.220, 1.02, 0.080), (a + 4 * j[0], 0.020, 1.15, 0.108), (a - 5 * j[0], -0.180, 1.13, 0.096), (a + 6 * j[1], -0.330, 1.04, 0.064), (a + 10 * j[1], -0.450 + 0.04 * j[2], 1.16, 0.004)], None, 0.82 + 0.06 * (i % 3)))
        for i in range(5):  # over the crown to the back
            a = 130 + i * 25
            out.append(self.falling([(a, 0.520, 0.80, 0.085), (a, 0.470, 1.06, 0.120), (a + 3, 0.260, 1.10, 0.120), (a - 3, 0.020, 1.16, 0.085), (a, -0.120, 1.22, 0.005)], None, 0.96 + 0.05 * (i % 2)))
        return out

    def womens_hair(self):
        out = self.crown()
        for s in (1, -1):
            for i in range(8):  # from the parting back to the braid at the left of the nape
                a0 = 22 + i * 21
                far = 138 if s > 0 else 222
                rows = []
                for t, h, k, r in ((0, 0.470, 0.94, 0.055), (0.10, 0.492, 1.06, 0.090), (0.32, 0.385, 1.10, 0.108), (0.56, 0.170, 1.09, 0.112), (0.80, -0.060, 1.05, 0.096), (1.0, -0.270, 0.92, 0.062)):
                    rows.append((s * (a0 + (far - a0) * t ** 1.15), h - 0.05 * (i % 2) * t, k + 0.02 * ((i * 3) % 2), r))
                out.append(self.falling(rows, None, 0.90 + 0.07 * ((i * 3) % 4)))
        for i in range(5):
            a = 105 + i * 34
            out.append(self.falling([(a, 0.520, 0.80, 0.085), (a, 0.465, 1.07, 0.118), (a - 6, 0.240, 1.10, 0.122), (a + (135 - a) * 0.4, -0.020, 1.10, 0.100), (135, -0.290, 0.98, 0.050)], None, 0.94 + 0.05 * (i % 2)))
        for i, a in enumerate((168, 186, 204, 222)):  # the nape
            out.append(self.falling([(a, 0.060, 1.00, 0.080), (a - 8, -0.160, 1.03, 0.090), (a - 24, -0.310, 0.98, 0.070), (142, -0.370, 0.92, 0.030)], None, 0.84 + 0.05 * (i % 2)))
        for s in (1, -1):  # swept from the parting over the temples
            for j, (drop, far, r) in enumerate(((0.0, 1.13, 0.082), (-0.075, 1.10, 0.074))):
                out.append(self.falling([(s * 8, 0.455 + drop * 0.3, 1.00, 0.045), (s * 24, 0.445 + drop, far, r), (s * 46, 0.315 + drop, far + 0.02, r * 1.1), (s * 68, 0.120 + drop, far + 0.02, r * 1.1), (s * 92, -0.070 + drop, far - 0.01, r * 0.95), (s * 120, -0.210, 1.02, 0.035)], None, 1.02 - 0.08 * j))
        # free wisps beside the face; one of them shines
        for s, gold, rows in ((1, False, ((30, 0.425, 1.03, 0.030), (52, 0.300, 1.15, 0.044), (70, 0.080, 1.13, 0.040), (64, -0.130, 1.14, 0.030), (70, -0.270, 1.05, 0.003))),
                              (-1, False, ((26, 0.430, 1.03, 0.032), (48, 0.310, 1.16, 0.050), (68, 0.090, 1.14, 0.046), (60, -0.130, 1.16, 0.036), (66, -0.300, 1.08, 0.022), (56, -0.400, 1.18, 0.003))),
                              (1, True, ((12, 0.460, 1.06, 0.018), (25, 0.455, 1.23, 0.030), (46, 0.325, 1.26, 0.036), (68, 0.130, 1.26, 0.034), (92, -0.060, 1.22, 0.028), (120, -0.200, 1.10, 0.008)))):
            out.append(self.falling([(s * a, h, k, r) for a, h, k, r in rows], self.STRAND if gold else self.HAIR, 0.92 if gold else 1.0, gold))
        return out + self.braid()

    def braid(self):
        """Three strands that really cross; golden hair runs along one of them."""
        from sculpt import spline
        line = spline([(*self.H.h(-0.330, 0.215, -0.290), 0.030), (-0.030, 0.140, 1.560, 0.034), (0.050, 0.158, 1.500, 0.036), (0.118, 0.128, 1.415, 0.036), (0.166, 0.104, 1.315, 0.034), (0.166, 0.100, 1.210, 0.030), (0.150, 0.100, 1.125, 0.024)], 9)
        way = np.gradient(line[:, :3], axis=0)
        n = len(line)
        out, looks = [], self.HAIR
        for k in range(3):
            pts, shine = [], []
            for i in range(n):
                d = unit(way[i])
                o = unit(line[i, :3] - vec(-0.01, 0.02, line[i, 2] + 0.02))  # away from the body
                o = unit(o - d * float(o @ d))
                b = np.cross(d, o)
                q = i / n * math.tau * 2.35 + k * math.tau / 3
                r = line[i, 3]
                pts.append((*(line[i, :3] + b * math.sin(q) * r * 0.80 + o * math.sin(2 * q) * r * 0.42), r * 0.66))
                shine.append((*(vec(*pts[-1][:3]) + o * r * 0.56 + b * math.cos(q) * r * 0.1), r * 0.24))
            out.append(strand("tress_a", pts, [self.HAIR[1], self.HAIR[2] if k == 1 else self.HAIR[1], self.HAIR[1]], 6, 1.0, None, (0.94, 1.0, 0.84)[k]))
            if k == 0:
                out.append(strand("tress_a", shine[4:], self.STRAND[:2] * 2, 4, 1.0, None, 0.92, True))
        end = line[-1, :3]
        out.append(hoop("tress_a", end + UP * 0.004, UP, 0.019, 0.007, 8, 4, GOLD, False, 1.6))
        for i, (x, y, long) in enumerate(((0.010, 0.0, 0.130), (-0.004, 0.018, 0.112), (-0.004, -0.018, 0.118), (0.016, 0.012, 0.100))):
            o = vec(x, y, 0)
            out.append(strand("tress_a", [(*(end + o * 0.3), 0.012), (*(end + o * 1.5 - UP * long * 0.35), 0.019), (*(end + o * 1.8 - UP * long * 0.70), 0.013), (*(end + o * 0.8 - UP * long), 0.001)], self.STRAND if i == 3 else self.HAIR[1:], 5, 0.7, None, 0.9, i == 3))
        return out

    def face(self, skin):
        H, front = self.H, self.H.front(skin)
        made = H.eyes([(86, 44, "#f6efe6", False), (44, 37, "#4a260a", False), (37, 19, "#d98a1e", True), (19, 0, "#241006", False)])
        if self.woman:
            made += H.lashes(front, "#1e120e", 1.20, 0.034)
            made += H.line(front, [(0.046, 0.124, 0.009), (0.090, 0.140, 0.014), (0.150, 0.156, 0.012), (0.205, 0.144, 0.008), (0.250, 0.108, 0.002)], "#3a241a", 0.5, 4, 0.003)
            made += H.line(front, [(0.0, -0.222, 0.011), (0.024, -0.216, 0.013), (0.064, -0.216, 0.009), (0.114, -0.186, 0.002)], "#a84c44", 0.8, 4, 0.0)
            made += H.line(front, [(0.0, -0.256, 0.018), (0.036, -0.250, 0.016), (0.086, -0.216, 0.004)], "#cf7468", 0.9, 4, 0.0)
            made += H.line(front, [(0.0, -0.237, 0.004), (0.052, -0.229, 0.005), (0.126, -0.178, 0.003)], "#58211e", 0.6, 4, 0.004)
            for s in (1, -1):
                made.append(hoop("eyes", H.h(-0.020, s * 0.318, -0.115), (1, 0, 0), 0.0085, 0.0028, 7, 4, GOLD))
        else:
            made += H.lashes(front, "#1e120e", 1.0)
            made += H.line(front, [(0.040, 0.082, 0.014), (0.090, 0.108, 0.020), (0.160, 0.128, 0.018), (0.232, 0.100, 0.004)], "#2a1a14", 0.6, 4, 0.004)
            made += H.line(front, [(0.0, -0.186, 0.014), (0.045, -0.188, 0.020), (0.095, -0.212, 0.018), (0.132, -0.262, 0.012)], "#3a241a", 0.6, 4, 0.002)
            made += H.line(front, [(0.0, -0.250, 0.017), (0.045, -0.246, 0.014), (0.088, -0.226, 0.003)], "#b4705a", 0.9, 4, 0.0)
            made += H.line(front, [(0.0, -0.229, 0.004), (0.060, -0.226, 0.005), (0.112, -0.206, 0.003)], "#4a2018", 0.6, 4, 0.005)
            made += H.line(front, [(0.0, -0.302, 0.016), (0.032, -0.308, 0.006)], "#3a241a", 0.6, 4, 0.002)
        return made

    def parts(self):
        skin, vest, coat = self.head(), self.vest(), self.coat()
        shapes = [(skin, 1900, True), (self.scalp(), 420, True), (vest, 420, True), (coat, 1300, False), (self.trousers(), 460, True), (self.boots(), 860, True), (self.hands(), 1900, False), (self.hooded(), 520, False), (self.skull(), 900, False)]
        made = self.face(skin) + (self.womens_hair() if self.woman else self.mens_hair())
        made += self.trims(vest, coat) + self.belts(coat) + self.cuffs() + self.fangs() + self.staff() + self.lantern()
        made += [self.skirt(1), self.skirt(-1), self.cape()]
        return shapes, made, lambda near: [], []

    def colour(self, part, p, n):
        x, y, z = p.T
        if part in ("skin", "arms"):
            c = shade(*self.skin, n, 0.40, 0.60, -0.7, 0.75)
            if part == "skin":
                q = self.H.back(p)
                a = np.abs(q[1])
                lid = (q[0] > 0.1) & (a > 0.040) & (a < 0.235) & (q[2] > 0.014) & (q[2] < 0.080)
                c[lid] = mix(c[lid], rgb("#7a4434"), 0.42 if self.woman else 0.25)
                glow = np.exp(-(((a - 0.18) / 0.055) ** 2 + ((q[2] + 0.12) / 0.055) ** 2)) * (q[0] > 0.1)
                c = mix(c, rgb("#e07a62"), ((0.42 if self.woman else 0.20) * glow)[:, None])
                if not self.woman:  # a short beard
                    low = -0.150 - 0.95 * np.maximum(0, 0.205 - a) * (a > 0.10) - 0.080 * (a <= 0.10)
                    beard = (q[2] < np.where(a > 0.10, np.maximum(low, -0.235), -0.300)) & (q[2] > -0.50) & (n[:, 2] > -0.93) & (q[0] > -0.03)
                    c[beard] = shade(HAIR[0] * 1.1, HAIR[1] * 1.05, n[beard], 0.4, 0.6, -0.5, 0.8)
            return c
        if part == "hair":
            return shade(HAIR[0], HAIR[1], n)
        if part == "vest":
            c = shade(PLUM, MAUVE, n, 0.4, 0.6, -0.3, 1.0)
            return c
        if part == "coat":
            return mix(WHITE * 0.58, WHITE, smooth(-0.6, 0.8, n[:, 2] * 0.55 + n[:, 0] * 0.45)[:, None])
        if part == "hood":
            c = mix(WHITE * 0.56, WHITE, smooth(-0.5, 0.9, n[:, 2] * 0.8 + n[:, 0] * 0.2)[:, None])
            inner = (np.abs(y) < 0.085) & (x < -0.05) & (x > -0.15) & (z > 1.44 + self.up) & (n[:, 2] > 0.2)
            c[inner] *= 0.55
            return c
        if part == "trousers":
            return shade(CLOTH, GREY, n)
        if part == "skull":
            c = shade(BONE, PALE, n, 0.5, 0.35, -0.5, 0.8)
            m, a, b, o = self.skull_frame()
            k = 1.0 if self.woman else 1.14
            q = (p - m) / k
            i, j, d = q @ a, q @ b, q @ o
            hole = ((np.abs(i) - 0.040) / 0.023) ** 2 + ((j - 0.006) / 0.020) ** 2 < 1.0
            nose = ((np.abs(i) - 0.011) / 0.009) ** 2 + ((j + 0.066) / 0.016) ** 2 < 1.0
            c[(hole | nose) & (d > 0)] = rgb("#2a1c1e")
            return c
        c = shade(LEATHER, TAN, n)
        c[z < 0.024] = rgb("#1a100c")
        return c

    def skeleton(self):
        w = self.waist
        hang = {"cloth_fl": (0.07, 0.11, w), "cloth_fr": (0.07, -0.11, w), "cloth_bl": (-0.10, 0.07, w), "cloth_br": (-0.10, -0.07, w), "lantern": tuple(self.hook)}
        if self.woman:
            hang["tress_a"] = (0.050, 0.150, 1.50)
        joints, parents = bones(self.arms, 0.97, (-0.006, 0, self.H.at[2] - 0.19), (0, 0.082, 0.92), (0.016, 0.102, 0.560), hang)
        parents["lantern"] = "fore_r"
        return joints, parents

    def weights(self, part, p):
        x, y, z = p.T
        one = np.ones(len(p), F)
        if part in ("eyes", "hair"):
            return {"head": one}
        if part == "skin":
            w = smooth(self.H.at[2] - 0.235, self.H.at[2] - 0.145, z)
            return {"head": w, "body": 1 - w}
        if part == "tress_a":
            w = smooth(1.52, 1.60, z)
            return {"head": w, part: 1 - w}
        if part in ("lantern", "flame", "light"):
            return {"lantern": one}
        if part == "staff":
            return {"fore_r": one}
        if part == "arms":
            return {"fore_l": 1.0 * (y > 0), "fore_r": 1.0 * (y <= 0)}
        if part[:4] == "cuff":
            return {"fore_" + part[-1]: one}
        if part[:4] == "knee":
            return {"shin_" + part[-1]: one}
        if part in ("skull", "arm_plate"):
            return {"arm_l": one}
        if part == "coat":
            return limb_weights(p, self.arms, self.torso, 0.022, 0.060 if self.woman else 0.070)
        if part == "cape":
            out = smooth(self.wide * 0.75, self.wide + 0.09, -y) * 0.75
            return {"body": 1 - out, "arm_r": out}
        if part in ("trousers", "boots"):
            return leg_weights(p, 0.87, 0.560, 0.045, hard=part == "boots")
        if part[:6] == "skirt_":
            s = part[-1]
            hang, back = smooth(self.waist - 0.01, self.waist - 0.20, z), smooth(0.06, -0.08, x)
            return {"body": 1 - hang, "cloth_f" + s: hang * (1 - back), "cloth_b" + s: hang * back}
        return {"body": one}

    def unseen(self, part, p):
        x, y, z = p.T
        if part == "skin":
            q = self.H.back(p)
            return (q[0] < -0.13) & (q[2] > -0.05) | (q[2] > 0.44) | (z < 1.335 + self.up)
        if part == "trousers":
            return (z < 0.40) | (z > 1.00)
        if part == "vest":
            return (x < 0.0) | (z < self.waist - 0.05)
        if part == "coat":
            return z < self.waist - 0.05
        return np.zeros(len(p), bool)
