"""Houses, stones, lamps and trees from flat coloured faces, and a file for the game. Used by make_hub.py and make_colossus.py.
No textures: colours lie on the faces. Up is +Z; the game turns it to +Y. Materials: "paint", "glow" (shines), "water"."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from planes_kit import Piece, Rock, fit, hew, moss, rope, stone, strand
from sculpt import F, mix, rgb, smooth, unit, vec

UP = vec(0, 0, 1)
# the night town
STONE, STONE_L = rgb("#54506a"), rgb("#9d97b0")
PAVE, PAVE_L = rgb("#5f5b7e"), rgb("#837e9e")
SAND, SAND_L = rgb("#8a7a78"), rgb("#b09c8e")
TURF, TURF_L = rgb("#1f6a66"), rgb("#3fa08c")
ROCK, ROCK_L = rgb("#3a3550"), rgb("#7f7896")
WOOD, WOOD_L = rgb("#4a2c20"), rgb("#8a5a38")
PLASTER, BEAM = rgb("#cdb890"), rgb("#4e3022")
GOLD, LIGHT, WARM = rgb("#c89038"), rgb("#ffd27a"), rgb("#ffb347")
CRACK = rgb("#ffc04a")
CREAM, RED, TEAL, VIOLET = rgb("#ecdcb8"), rgb("#b23a3a"), rgb("#2f9a98"), rgb("#7a3fae")
LEAF, LEAF_L = rgb("#1d7f86"), rgb("#62dcc8")
PLUM, PLUM_L = rgb("#5b3a92"), rgb("#b184e8")
BONE, BONE_L = rgb("#9a8b76"), rgb("#efe4cc")


class Kit:
    """Pieces of one thing, put down with a place, a turn around Z and a size."""
    def __init__(self, seed=1):
        self.pieces, self.rng = [], np.random.default_rng(seed)
        self.move()

    def move(self, at=(0, 0, 0), turn=0.0, size=1.0):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.at, self.turn, self.size = vec(*at), np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], F), size
        return self

    def put(self, v, f, c, glow=False, part="paint", sure=False, soft=1.0):
        """sure = the order of the corners already says which side is out (counter-clockwise); for sheets that close nothing.
        soft = how much of the shadow in corners it takes."""
        v = np.asarray(v, F).reshape(-1, 3) @ self.turn * self.size + self.at
        self.pieces.append(Piece("water" if part == "water" else "paint", v, f, c, glow))
        self.pieces[-1].sure, self.pieces[-1].soft = sure, soft

    def take(self, piece):
        self.put(piece.v, piece.f, piece.c, piece.glow)

    def blocks(self, rocks, dark, pale, bevel, inner=-0.30):
        """Hewn blocks without the faces that look into the colossus: nobody sees them. The first axis of each block looks out."""
        for r in rocks:
            for one in hew([r], dark, pale, bevel):
                mid, keep = one.v.mean(0), []
                for i, f in enumerate(one.f):
                    p = one.v[list(f)]
                    n = sum((np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(f) - 1)), np.zeros(3, F))
                    n = unit(n) * (1 if float(n @ (p.mean(0) - mid)) > 0 else -1)
                    if float(n @ r.turn[0]) > inner:
                        keep.append(i)
                self.put(one.v, [one.f[i] for i in keep], one.c[keep])

    def near(self, colour, by=0.08):
        return np.asarray(colour, F) * self.rng.uniform(1 - by, 1 + by)

    def box(self, at, size, colour, bevel=0.0, turn=0.0, tilt=0.0, lean=0.0, glow=False, top=None, taper=1.0):
        """`at` = the middle of its bottom; turn around Z, tilt around Y, lean around X, in degrees; worn edges are paler."""
        h = np.asarray(size, F) / 2
        colour = np.asarray(colour, F)
        v, f, c = [], [], []
        signs = [(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
        if bevel:
            at_ = {}
            for s in signs:
                for axis in range(3):
                    p = [s[i] * (h[i] - (0 if i == axis else bevel)) for i in range(3)]
                    at_[s, axis] = len(v)
                    v.append(p)
            def face(points, k):
                f.append(points)
                c.append(k)
            for axis in range(3):
                i, j = [q for q in range(3) if q != axis]
                for s in (-1, 1):
                    loop = []
                    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        q = [0, 0, 0]
                        q[axis], q[i], q[j] = s, a, b
                        loop.append(at_[tuple(q), axis])
                    face(loop, colour if not (axis == 2 and s == 1 and top is not None) else np.asarray(top, F))
            for axis in range(3):
                i, j = [q for q in range(3) if q != axis]
                for a in (-1, 1):
                    for b in (-1, 1):
                        q, w = [0, 0, 0], [0, 0, 0]
                        q[axis], q[i], q[j] = -1, a, b
                        w[axis], w[i], w[j] = 1, a, b
                        face([at_[tuple(q), i], at_[tuple(w), i], at_[tuple(w), j], at_[tuple(q), j]], np.minimum(1, colour * 1.28 + 0.03))
            for s in signs:
                face([at_[s, 0], at_[s, 1], at_[s, 2]], np.minimum(1, colour * 1.34 + 0.03))
        else:
            v = [(a * h[0], b * h[1], d * h[2]) for d in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            c = [colour] * 6
            if top is not None:
                c[1] = np.asarray(top, F)
        v = np.array(v, F)
        if taper != 1.0:
            v[:, :2] *= np.where(v[:, 2:] > 0, taper, 1.0)
        v[:, 2] += h[2]
        self.put(self.tilted(v, tilt, lean, turn) + vec(*at), f, np.array(c), glow)

    @staticmethod
    def tilted(v, tilt=0.0, lean=0.0, turn=0.0):
        a, b, t = (math.radians(q) for q in (tilt, lean, turn))
        ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]], F)
        rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]], F)
        rz = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]], F)
        return np.asarray(v, F) @ (rz @ rx @ ry).T

    def turned(self, at, rows, sides, colour, glow=False, flat=None, phase=0.5, squash=1.0, part="paint"):
        """A pot, a post, a tower: rows = (height, radius[, colour])."""
        v, f, c = [], [], []
        for row in rows:
            for k in range(sides):
                a = (k + phase) / sides * math.tau
                v.append((at[0] + math.cos(a) * row[1], at[1] + math.sin(a) * row[1] * squash, at[2] + row[0]))
        for i in range(len(rows) - 1):
            tone = rows[i][2] if len(rows[i]) > 2 else colour
            for k in range(sides):
                j = (k + 1) % sides
                f.append((i * sides + k, i * sides + j, (i + 1) * sides + j, (i + 1) * sides + k))
                c.append(np.asarray(tone, F) * self.rng.uniform(0.94, 1.06))
        last = (len(rows) - 1) * sides
        f += [tuple(range(sides))[::-1], tuple(range(last, last + sides))]
        c += [np.asarray(colour, F) * 0.7, np.asarray(rows[-1][2] if len(rows[-1]) > 2 else colour, F)]
        self.put(v, f, np.array(c), glow, part)

    def line(self, points, colour, sides=5, steps=1, glow=False, flat=1.0, tip=None):
        v, f, t = rope(points, sides, steps, flat)
        c = np.asarray(colour, F) if tip is None else mix(np.asarray(colour, F), np.asarray(tip, F), t[:, None])
        self.put(v, f, c * (self.rng.uniform(0.92, 1.08, (len(f), 1)) if not glow else 1), glow)

    def lump(self, at, size, colour, glow=False, rough=0.16):
        self.take(stone("", at, size if isinstance(size, tuple) else (size,) * 3, colour, int(self.rng.integers(1 << 30)), None, glow, rough))

    def leaves(self, at, size, low, high, n=9, r=0.55):
        """A crown of a tree or a bush: lumps, paler where the moon is."""
        for i in range(n):
            a, z = i * 2.4, (i + 0.5) / n
            k = math.sqrt(max(0.0, 1 - (2 * z - 1) ** 2)) * 0.72
            p = vec(*at) + vec(math.cos(a) * k * size[0], math.sin(a) * k * size[1], (2 * z - 1) * 0.66 * size[2])
            s = r * self.rng.uniform(0.85, 1.2)
            v = stone("", p, (size[0] * s, size[1] * s, size[2] * s * 0.9), low, int(self.rng.integers(1 << 30)), None, False, 0.22)
            n_ = np.array([unit(np.cross(v.v[b] - v.v[a_], v.v[d] - v.v[a_])) for a_, b, d in v.f], F)
            mid = np.array([v.v[list(one)].mean(0) for one in v.f], F)
            n_ = np.where((((mid - p) * n_).sum(1) < 0)[:, None], -n_, n_)
            t = smooth(-0.5, 0.95, n_[:, 2] + 0.25 * n_[:, 0] + (z - 0.5) * 0.5)[:, None]
            self.put(v.v, v.f, mix(np.asarray(low, F), np.asarray(high, F), t) * self.rng.uniform(0.9, 1.1, (len(v.f), 1)))

    def poly(self, points, low, high, colour, edge=0.05, side=None):
        """A flat stone: (x, y) points, its foot and its top; a worn rim around it."""
        p = np.array(points, F)
        mid, n = p.mean(0), len(p)
        inner = p + (mid - p) * np.minimum(0.45, edge / (np.linalg.norm(p - mid, axis=1, keepdims=True) + 1e-6)) * 1.2
        v = [(*q, low) for q in p] + [(*q, high) for q in inner]
        f = [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        side = np.asarray(colour, F) * 0.72 if side is None else side
        c = [np.asarray(colour, F)] + [side * (1.0 + 0.25 * (i % 2)) for i in range(n)]
        self.put(v, f, np.array(c))

    # --- things of the town
    def lamp(self, at, size=1.0, hang=0.0):
        """A lantern: brass, glass that shines. `at` = where it hangs."""
        x, y, z = at
        s = size
        if hang:
            self.line([(x, y, z + hang, 0.02), (x, y, z, 0.02)], WOOD, 3)
        self.turned((x, y, z - 0.52 * s), [(0.44 * s, 0.17 * s), (0.50 * s, 0.05 * s), (0.56 * s, 0.03 * s)], 6, GOLD)
        self.turned((x, y, z - 0.52 * s), [(0.08 * s, 0.10 * s), (0.42 * s, 0.14 * s)], 6, LIGHT, True)
        self.turned((x, y, z - 0.52 * s), [(0.0, 0.06 * s), (0.04 * s, 0.13 * s), (0.09 * s, 0.13 * s)], 6, GOLD * 0.8)

    def post(self, at, turn=0.0):
        """A lamp post with an arm; the lantern hangs 0.55 to its right."""
        x, y = at
        self.box((x, y, 0), (0.5, 0.5, 0.34), STONE_L * 0.8, 0.06, turn)
        self.box((x, y, 0.3), (0.17, 0.17, 2.75), WOOD_L, 0.03, turn + 4)
        a = math.radians(turn)
        end = vec(x + math.cos(a) * 0.62, y + math.sin(a) * 0.62, 2.78)
        self.line([(x - math.cos(a) * 0.12, y - math.sin(a) * 0.12, 2.72, 0.06), (*end, 0.055)], WOOD_L, 4)
        self.line([(x, y, 2.25, 0.04), (x + math.cos(a) * 0.38, y + math.sin(a) * 0.38, 2.72, 0.04)], WOOD_L, 4)
        self.lamp((end[0] - math.cos(a) * 0.08, end[1] - math.sin(a) * 0.08, 2.62), 1.05, 0.1)

    def string(self, a, b, drop=0.7, step=0.85, size=1.0, colours=(LIGHT,)):
        """Lights on a rope between two points."""
        a, b = vec(*a), vec(*b)
        n = max(3, int(round(float(np.linalg.norm(b - a)) / step)))
        points = [a + (b - a) * i / n - UP * drop * math.sin(i / n * math.pi) for i in range(n + 1)]
        self.line([(*p, 0.022) for p in points], WOOD, 3)
        for i, p in enumerate(points[1:-1]):
            self.turned((p[0], p[1], p[2] - 0.24 * size), [(0.0, 0.05 * size), (0.06 * size, 0.10 * size), (0.16 * size, 0.09 * size), (0.22 * size, 0.03 * size)], 5, colours[i % len(colours)], True)

    def roof(self, wide, deep, low, high, colour, over=0.32, rows=6, tiles=7):
        """Two slopes of shingles; the ridge goes along Y, its ends look forward and back."""
        w, d = wide / 2 + over, deep / 2 + over
        for s in (1, -1):
            for r in range(rows):
                t0, t1 = r / rows, (r + 1) / rows + 0.02
                def at(t, lift):
                    bend = 0.10 * math.sin(t * math.pi) * -1  # the slope sags a little
                    return s * w * (1 - t), low - over * (high - low) / (wide / 2) + (high - low + over * (high - low) / (wide / 2)) * t + bend + lift
                x0, z0 = at(t0, 0.10)
                x1, z1 = at(t1, 0.02)
                cut = np.linspace(-d, d, tiles + 1)
                cut[1:-1] += self.rng.uniform(-0.07, 0.07, tiles - 1) + (0.5 * (r % 2) - 0.25) * 2 * d / tiles
                v, f, c = [], [], []
                for i in range(tiles):
                    y0, y1 = cut[i] + 0.012, cut[i + 1] - 0.012
                    dip = self.rng.uniform(-0.03, 0.03)
                    k = len(v)
                    v += [(x0, y0, z0 + dip), (x0, y1, z0 + dip), (x1, y1, z1), (x1, y0, z1), (x0, y0, z0 - 0.09), (x0, y1, z0 - 0.09)]
                    tone = np.asarray(colour, F) * self.rng.uniform(0.80, 1.18)
                    f += [(k, k + 1, k + 2, k + 3), (k + 4, k + 5, k + 1, k)]
                    c += [tone, np.minimum(1, tone * 1.35)]
                self.put(v, f, np.array(c))
        e = high + 0.02
        under = np.asarray(colour, F) * 0.35
        edge = low - over * (high - low) / (wide / 2)
        for y in (-d, d):  # boards under the edge of the roof
            for s in (1, -1):
                self.line([(s * w, y, edge - 0.02, 0.10), (0, y, e - 0.06, 0.10)], BEAM * 1.25, 4)
        self.put([(w, -d, edge - 0.1), (w, d, edge - 0.1), (0, d, e - 0.14), (0, -d, e - 0.14), (-w, -d, edge - 0.1), (-w, d, edge - 0.1)], [(0, 1, 2, 3), (4, 5, 2, 3)], under)
        n = 5
        for i in range(n):
            y = -d + (i + 0.5) * 2 * d / n
            self.box((0, y, e - 0.10), (0.30, 2 * d / n - 0.03, 0.20), np.asarray(colour, F) * 0.85, 0.05, 0, 0, self.rng.uniform(-2, 2))

    def window(self, at, out, wide=0.52, high=0.66, box=False, lit=True):
        """A window that looks along `out` (an angle); at = the middle of its bottom, on the wall."""
        a = math.radians(out)
        n, s = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
        p = vec(*at)
        def quad(x0, x1, z0, z1, d, colour, glow=False):
            self.put([p + s * x0 + UP * z0 + n * d, p + s * x1 + UP * z0 + n * d, p + s * x1 + UP * z1 + n * d, p + s * x0 + UP * z1 + n * d], [(0, 1, 2, 3)], colour, glow)
        quad(-wide / 2, wide / 2, 0, high, 0.02, WARM if lit else rgb("#3a4a7a"), lit)
        for x, w_ in ((-wide / 2 - 0.05, 0.10), (wide / 2 + 0.05, 0.10), (0, 0.05)):
            self.box(p + s * x + n * 0.03, (0.09, w_, high), BEAM * 1.2, 0, out)
        for z in (-0.08, high * 0.5 - 0.025, high - 0.01):
            self.box(p + UP * z + n * 0.035, (0.11, wide + 0.26 if z != high * 0.5 - 0.025 else wide, 0.10 if z != high * 0.5 - 0.025 else 0.05), BEAM * 1.3, 0, out)
        if box:
            self.box(p - UP * 0.30 + n * 0.17, (0.26, wide + 0.2, 0.2), WOOD_L, 0.03, out)
            for i in range(5):
                q = p - UP * 0.04 + n * 0.19 + s * (i - 2) * 0.14
                self.lump(q, 0.10, self.near([TURF_L, rgb("#e88ab0"), rgb("#ffd070"), TURF_L, rgb("#c89aff")][i]))

    def house(self, wide, deep, wall, high, roof, door=-1, chimney=1, plaster=PLASTER, two=False, tiles=7):
        """Front looks along -Y. Plaster, beams, a stone foot, a roof of shingles."""
        self.box((0, 0, -0.1), (wide + 0.14, deep + 0.14, 0.55), STONE_L * 0.72, 0.07)
        self.box((0, 0, 0.4), (wide, deep, wall - 0.4), plaster)
        for y in (-deep / 2, deep / 2):  # gables
            self.put([(-wide / 2, y, wall), (wide / 2, y, wall), (0, y, high - 0.1)], [(0, 1, 2)], plaster * 0.97)
        b = 0.15
        for x in (-1, 1):
            for y in (-1, 1):
                self.box((x * wide / 2, y * deep / 2, 0.4), (b, b, wall - 0.4), BEAM * 1.25, 0.02)
        for y in (-1, 1):
            self.box((0, y * deep / 2, wall - 0.07), (wide, b * 0.9, b), BEAM * 1.25)
            self.box((0, y * deep / 2, wall), (b * 0.8, b * 0.8, high - wall - 0.25), BEAM * 1.25)
            for s in (-1, 1):
                self.line([(s * wide * 0.44, y * (deep / 2 + 0.01), 0.55, 0.06), (s * wide * 0.22, y * (deep / 2 + 0.01), wall - 0.05, 0.06)], BEAM * 1.25, 4)
        for x in (-1, 1):
            self.box((x * wide / 2, 0, wall - 0.07), (b * 0.9, deep, b), BEAM * 1.25)
        x = door * wide * 0.20
        y = -deep / 2
        self.box((x, y - 0.02, 0.0), (0.86, 0.14, 1.62), BEAM * 1.35, 0.03)
        self.box((x, y - 0.06, 0.05), (0.66, 0.12, 1.45), rgb("#6e3a34") if door < 0 else rgb("#2e5a66"), 0.02)
        self.box((x, y - 0.13, 0.75), (0.07, 0.07, 0.07), GOLD)
        self.box((x, y - 0.34, -0.05), (0.95, 0.55, 0.2), STONE_L * 0.9, 0.05)
        self.box((x, y - 0.24, 1.66), (1.05, 0.5, 0.09), np.asarray(roof, F), 0.02, 0, 0, 12)
        self.window((-x * 1.25, y, 0.85), -90, 0.56, 0.68, True)
        self.window((0, y, wall + 0.12), -90, 0.42, 0.52)
        for s in (-1, 1):
            self.window((s * wide / 2, 0.1, 0.95), 0 if s > 0 else 180, 0.55, 0.62)
        self.window((0.1, deep / 2, 0.95), 90, 0.6, 0.62)
        self.roof(wide, deep, wall, high, roof, 0.30, 6, tiles)
        if chimney:
            x = chimney * wide * 0.27
            self.box((x, deep * 0.16, wall + 0.1), (0.46, 0.46, high - wall + 0.35), STONE_L * 0.78, 0.06)
            self.box((x, deep * 0.16, high + 0.4), (0.60, 0.60, 0.16), STONE_L * 0.9, 0.04)

    def barrel(self, at, size=1.0):
        s = size
        self.turned(at, [(0, 0.26 * s), (0.12 * s, 0.31 * s, GOLD * 0.55), (0.18 * s, 0.325 * s), (0.42 * s, 0.34 * s), (0.60 * s, 0.325 * s, GOLD * 0.55), (0.66 * s, 0.31 * s), (0.80 * s, 0.27 * s, WOOD), (0.76 * s, 0.22 * s, WOOD_L * 1.1)], 9, WOOD_L)

    def crate(self, at, size=0.6, turn=0.0):
        s = size
        self.box(at, (s * 0.92, s * 0.92, s * 0.94), WOOD_L * 0.75, 0, turn)
        a = math.radians(turn)
        for x in (-1, 1):
            for y in (-1, 1):
                o = vec(math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y, 0) * s * 0.44
                self.box(vec(*at) + o, (s * 0.16, s * 0.16, s), WOOD_L * 1.1, 0.015, turn)
        for z in (0, 0.86):
            for q in range(4):
                b = a + q * math.pi / 2
                self.box(vec(*at) + vec(math.cos(b), math.sin(b), 0) * s * 0.45 + UP * z * s, (s * 0.1, s * 0.9, s * 0.14), WOOD_L * 1.05, 0, math.degrees(b))

    def bench(self, at, turn):
        keep = self.at, self.turn, self.size
        a = self.at + vec(*at) @ self.turn * self.size
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.at, self.turn = a, np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], F) @ self.turn
        for x in (-0.62, 0.62):
            self.box((x, 0, 0), (0.12, 0.42, 0.42), WOOD, 0.02)
            self.box((x, 0.20, 0.4), (0.10, 0.09, 0.50), WOOD, 0.02, 0, 0, -10)
        for y in (-0.14, 0.03, 0.18):
            self.box((0, y - 0.02, 0.42), (1.6, 0.15, 0.07), self.near(WOOD_L), 0.02)
        for z in (0.56, 0.74):
            self.box((0, 0.24 + (z - 0.5) * 0.16, z), (1.6, 0.06, 0.13), self.near(WOOD_L), 0.02)
        self.at, self.turn, self.size = keep

    def crystal(self, at, high, fat, low, top, glow=False, tilt=0.0, turn=0.0):
        v, f, t = rope([(0, 0, 0, fat * 0.7), (0, 0, high * 0.15, fat), (0, 0, high * 0.72, fat * 0.9), (0, 0, high, 0.01)], 5)
        v = self.tilted(np.array(v, F), tilt, 0, turn) + vec(*at)
        self.put(v, f, mix(np.asarray(low, F), np.asarray(top, F), t[:, None]) * self.rng.uniform(0.85, 1.15, (len(f), 1)), glow)


def cells(seeds, keep, reach=2.2, gap=0.06):
    """Stones of a pavement: each of the first `keep` seeds owns what is closest to it. Gives lists of (x, y)."""
    s = np.array(seeds, F)
    out = []
    for i in range(keep):
        poly = [s[i] + vec2 * reach for vec2 in np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], F)]
        near = np.argsort(((s - s[i]) ** 2).sum(1))[1:26]
        for j in near:
            d = s[j] - s[i]
            far = float(np.linalg.norm(d))
            if far < 1e-4 or far > 2 * reach:
                continue
            e, cut, new = d / far, far / 2 - gap / 2, []
            for k in range(len(poly)):
                p, q = poly[k], poly[(k + 1) % len(poly)]
                u, w = float((p - s[i]) @ e) - cut, float((q - s[i]) @ e) - cut
                if u <= 0:
                    new.append(p)
                if (u < 0) != (w < 0):
                    new.append(p + (q - p) * u / (u - w))
            poly = new
            if len(poly) < 3:
                break
        poly = [p for k, p in enumerate(poly) if np.linalg.norm(p - poly[k - 1]) > 0.06]
        out.append(poly if len(poly) >= 3 else None)
    return out


def antler(kit, side, size=1.0, lamps=True, leaves=True, at=(0, 0, 0), sides=6, lamp_size=None):
    """One antler of the colossus: grows up and out from `at`, its tines bend inwards. Gives where its lanterns hang."""
    o = vec(*at)
    p = lambda x, y, z: tuple(o + vec(x, y * side, z) * size)
    bone = lambda pts: kit.line([(*p(*q[:3]), q[3] * size) for q in pts], BONE, sides, 3, False, 1.0, BONE_L * 1.05)
    main = [(0, 0.0, 0, 0.42), (-0.5, 1.2, 0.9, 0.38), (-0.9, 2.9, 1.5, 0.34), (-0.7, 4.8, 2.5, 0.29), (-0.2, 6.2, 4.2, 0.22), (0.1, 6.7, 6.2, 0.14), (0.2, 6.3, 8.0, 0.03)]
    bone(main)
    tines = [[(-0.1, 0.4, 0.3, 0.24), (1.0, 0.9, 1.4, 0.18), (1.3, 0.9, 2.9, 0.03)],
             [(-0.6, 1.6, 1.1, 0.26), (0.4, 1.9, 2.4, 0.20), (0.5, 1.5, 4.2, 0.03)],
             [(-0.9, 3.1, 1.6, 0.27), (-0.9, 3.0, 3.6, 0.22), (-0.6, 2.5, 5.6, 0.15), (-0.4, 2.7, 7.3, 0.03)],
             [(-0.8, 3.0, 4.2, 0.17), (-0.4, 3.9, 5.5, 0.11), (-0.3, 4.1, 6.8, 0.02)],
             [(-0.6, 5.2, 2.9, 0.23), (-0.3, 6.9, 3.2, 0.17), (-0.1, 8.0, 4.4, 0.10), (0.0, 8.3, 5.6, 0.02)],
             [(-0.2, 6.3, 4.4, 0.18), (-0.4, 5.5, 6.0, 0.13), (-0.3, 5.2, 7.5, 0.02)]]
    for t in tines:
        bone(t)
    hang = [(-0.9, 2.3, 1.15, 1.0), (-0.75, 4.3, 2.05, 1.7), (-0.2, 7.2, 3.3, 1.2), (0.4, 1.9, 2.4, 0.7), (-0.5, 2.6, 5.2, 0.9), (-0.3, 5.4, 6.3, 0.8), (-0.05, 8.0, 4.4, 0.9)]
    out = []
    for x, y, z, drop in hang:
        q = p(x, y, z - drop)
        if lamps:
            kit.line([(*p(x, y, z), 0.03 * size), (*q, 0.03 * size)], WOOD, 3)
            kit.lamp(q, lamp_size or 1.7 * size)
        out.append(q)
    if leaves:
        for t in tines + [main]:
            for k in (-1, -2):
                x, y, z, _ = t[k]
                for i in range(3):
                    a = i * 2.1 + y * 3
                    root = vec(*p(x, y, z - 0.25 * i))
                    tip = root + vec(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.55) * size
                    kit.line([(*root, 0.02 * size), (*((root + tip) / 2 + UP * 0.06 * size), 0.16 * size), (*tip, 0.01 * size)], LEAF, 4, 1, False, 0.35, LEAF_L)
    return out


def beast_head(kit, size=1.0, at=(0, 0, 0)):
    """The head of the colossus, looks along +X: `at` = where it meets the neck. Gives where the antlers grow."""
    o = vec(*at)
    fur, pale, dark = rgb("#4b4a66"), rgb("#8f8ba6"), rgb("#2b2944")
    snout, snout_l = rgb("#6a5f6c"), rgb("#a89a94")
    #      x     wide  cheek top   low
    rows = [(-0.9, 1.15, 0.75, 1.00, -1.25), (0.2, 1.45, 0.95, 1.35, -1.45), (1.3, 1.50, 0.80, 1.42, -1.50), (2.1, 1.30, 0.70, 1.20, -1.38), (2.9, 1.00, 0.60, 0.78, -1.15),
            (3.8, 0.78, 0.50, 0.42, -0.98), (4.7, 0.70, 0.46, 0.18, -0.92), (5.35, 0.66, 0.42, 0.06, -0.86), (5.75, 0.44, 0.24, -0.12, -0.66)]
    v, f, c = [], [], []
    n = 12
    for x, w, k, top, low in rows:
        mid, half = (top + low) / 2, (top - low) / 2
        for y, z in ((0.0, 1.0), (k * 0.62, 0.90), (k * 1.0, 0.52), (w * 1.0, 0.02), (w * 0.86, -0.52), (w * 0.46, -0.92), (0, -1.0), (-w * 0.46, -0.92), (-w * 0.86, -0.52), (-w, 0.02), (-k, 0.52), (-k * 0.62, 0.90)):
            v.append((x, y, mid + z * half))
    for i in range(len(rows) - 1):
        for k in range(n):
            j = (k + 1) % n
            f.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
            t = smooth(2.2, 4.0, np.array([rows[i][0]], F))[0]
            high = (1.0, 0.95, 0.75, 0.55, 0.30, 0.10, 0.10, 0.30, 0.55, 0.75, 0.95, 1.0)[k]
            c.append(mix(mix(fur, snout, t), mix(pale, snout_l, t), np.float32(high * 0.85)) * kit.rng.uniform(0.88, 1.10))
    f += [tuple(range(n)), tuple(range((len(rows) - 1) * n, len(rows) * n))]
    c += [dark, rgb("#2c2432")]
    kit.put(np.array(v, F) * size + o, f, np.array(c))
    p = lambda x, y, z: tuple(o + vec(x, y, z) * size)
    rocks = []
    for i, (x, y, z, a, b, h, tilt) in enumerate(((1.2, 0, 1.42, 1.0, 0.55, 0.30, 10), (2.35, 0, 1.10, 0.75, 0.42, 0.24, 24), (3.35, 0, 0.66, 0.66, 0.34, 0.18, 22), (0.0, 0, 1.30, 0.8, 0.7, 0.34, -8))):
        t = math.radians(tilt)
        rocks.append(Rock("head", p(x, y, z), vec(a, b, h) * size, 20 + i, 1.4, [(math.cos(t), 0, -math.sin(t)), (0, 1, 0), (math.sin(t), 0, math.cos(t))], 1.0))
    for s in (1, -1):
        for i, (x, y, z, a, b, h, tilt) in enumerate(((2.05, 0.98, 0.84, 0.92, 0.34, 0.24, 20), (0.7, 1.28, 0.30, 0.66, 0.36, 0.66, 5), (1.75, 1.30, -0.40, 0.80, 0.30, 0.44, 12), (3.0, 0.92, -0.10, 0.68, 0.24, 0.34, 16), (0.5, 1.15, -0.85, 0.75, 0.34, 0.46, 0))):
            t = math.radians(tilt)
            rocks.append(Rock("head", p(x, s * y, z), vec(a, b, h) * size, 40 + 7 * i + (s > 0), 1.4, [(math.cos(t), 0, -math.sin(t)), (0, 1, 0), (math.sin(t), 0, math.cos(t))], 1.0))
    fit(rocks, 0.05 * size)
    for one in hew(rocks, fur * 0.9, pale * 1.05, 0.05 * size):
        kit.take(one)
    for s in (1, -1):
        # an eye under a heavy brow: old, calm, full of light
        e = vec(*p(2.28, s * 1.13, 0.50))
        kit.put([e + vec(a, s * b, z) * size for a, b, z in ((-0.42, 0.14, -0.02), (-0.10, 0.17, -0.18), (0.30, 0.06, -0.20), (0.52, -0.07, -0.04), (0.18, 0.06, 0.12), (-0.18, 0.13, 0.13))], [(0, 1, 2, 3, 4, 5)], rgb("#fff0c0"), True)
        kit.line([(*p(1.75, s * 1.30, 0.44), 0.07 * size), (*p(2.15, s * 1.30, 0.24), 0.10 * size), (*p(2.62, s * 1.16, 0.22), 0.09 * size), (*p(2.95, s * 1.00, 0.36), 0.04 * size)], dark, 4)
        kit.line([(*p(5.42, s * 0.40, -0.16), 0.16 * size), (*p(5.74, s * 0.30, -0.26), 0.11 * size)], rgb("#1d1626"), 5, 1, False, 0.6)
        kit.line([(*p(5.72, s * 0.04, -0.62), 0.05 * size), (*p(5.2, s * 0.58, -0.62), 0.055 * size), (*p(4.3, s * 0.72, -0.52), 0.05 * size), (*p(3.7, s * 0.78, -0.42), 0.02 * size)], rgb("#1d1626"), 4)
        # an ear
        root, tip = vec(*p(0.1, s * 1.25, 0.85)), vec(*p(-1.1, s * 3.3, 1.25))
        d, up = unit(tip - root), vec(0.25, 0, 1)
        a = unit(np.cross(d, up))
        long = float(np.linalg.norm(tip - root))
        edge = ((0.0, -0.28), (0.3, -0.62), (0.7, -0.44), (1.0, 0.0), (0.72, 0.40), (0.3, 0.58), (0.0, 0.3))
        front = unit(np.cross(a, d)) * 0.0 + vec(1, 0, 0.2)
        ring = [root + d * long * t + unit(np.cross(front, d)) * w * size for t, w in edge]
        mid, back = root + d * long * 0.4 - front * 0.20 * size, root + d * long * 0.4 - front * 0.42 * size
        m = len(ring)
        kit.put(ring + [mid, back], [(i, (i + 1) % m, m) for i in range(m)] + [((i + 1) % m, i, m + 1) for i in range(m)], np.array([rgb("#7d5d6c") * (1 + 0.1 * (i % 2)) for i in range(m)] + [fur * (1.1 - 0.1 * (i % 2)) for i in range(m)]))
    # a beard of moss
    green, green_l = rgb("#2c5a40"), rgb("#6fa85a")
    for i in range(34):
        x = kit.rng.uniform(-0.6, 4.1)
        y = kit.rng.uniform(-1, 1) * (1.1 - 0.13 * max(x, 0))
        long = (1.1 + 2.3 * math.exp(-((x - 1.4) / 1.5) ** 2)) * kit.rng.uniform(0.7, 1.1) * (1 - 0.35 * abs(y))
        z = -1.05 + 0.10 * max(0, x - 1) - 0.25 * (1 - abs(y))
        w = 0.24 * kit.rng.uniform(0.8, 1.25)
        kit.line([(*p(x, y, z + 0.3), w * 0.8 * size), (*p(x - 0.05, y * 1.05, z - long * 0.35), w * size), (*p(x - 0.18, y * 0.95, z - long * 0.75), w * 0.55 * size), (*p(x - 0.10, y * 0.9, z - long), 0.01)], green, 4, 1, False, 0.55, green_l)
    for i in range(10):  # moss on the crown
        x, y = kit.rng.uniform(-0.6, 2.0), kit.rng.uniform(-0.8, 0.8)
        kit.lump(p(x, y, 1.52 - 0.25 * abs(y) - 0.10 * max(0, x - 1)), (0.34 * size, 0.26 * size, 0.12 * size), kit.near(rgb("#3f8a6a"), 0.2))
    return [p(0.45, s * 0.62, 1.42) for s in (1, -1)]


def stone_limb(kit, line, along, around, seed, wide=1.0, lit=0.35, tone=1.0, cap=False, dark=ROCK, pale=ROCK_L, bevel=0.035):
    """A limb of the colossus along (x, y, z, radius): blocks that fit together, light in the gaps between some of them."""
    from sculpt import spline
    fine = spline(line, 8)
    p, r = fine[:, :3], fine[:, 3]
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    where = lambda t: (np.array([np.interp(t * far[-1], far, p[:, i]) for i in range(3)], F), float(np.interp(t * far[-1], far, r)))
    rng, rocks = np.random.default_rng(seed), []
    for i in range(along):
        t = (i + 0.5) / along
        c, w = where(t)
        d = unit(where(min(1, t + 0.05))[0] - where(max(0, t - 0.05))[0])
        s = unit(np.cross(vec(0, 0, 1) if abs(d[2]) < 0.9 else vec(1, 0, 0), d))
        u = np.cross(d, s)
        for j in range(around):
            b = (j + 0.5 * (i % 2)) / around * math.tau
            o = unit(s * math.cos(b) * wide + u * math.sin(b))
            o_ = (s * math.cos(b) * wide + u * math.sin(b)) * w
            size = (w * 0.30, far[-1] / along * 0.68 * rng.uniform(0.9, 1.15), math.tau * w / around * 0.60)
            rocks.append(Rock("x", c + o_ * 0.84 + d * rng.uniform(-0.08, 0.08) * size[1], size, seed * 100 + i * 20 + j, 1.4, [o, d, unit(np.cross(o, d))], rng.uniform(0.85, 1.12) * tone))
    if cap:
        c, w = where(1.0)
        d = unit(c - where(0.9)[0])
        rocks.append(Rock("x", c, (w * 0.75, w * 0.75, w * 0.5), seed, 1.4, None, tone))
    fit(rocks, 0.05 * float(r.mean()))
    kit.blocks(rocks, dark, pale, bevel * float(r.mean()))
    v, f, t = rope([(*where(q)[0], where(q)[1] * 0.86) for q in np.linspace(0, 1, 2 * along + 1)], max(8, around + 3))
    on = np.array([math.sin(i * 1.7 + seed) + math.sin(i * 0.61 + 1 + seed) > 2 * (0.5 - lit) for i in range(len(f))])
    for shines in (True, False):
        faces = [one for one, q in zip(f, on) if q == shines]
        if faces:
            kit.put(v, faces, CRACK if shines else rgb("#17142c"), shines)
    return rocks


def colossus_leg(k):
    """A leg of the colossus that waits in a kingdom, with the ladder up to the town."""
    stone_limb(k, [(0, 0, -0.8, 2.15), (0, 0.1, 2.0, 1.75), (0, 0.4, 7.0, 1.75), (0.2, 1.0, 13.0, 2.3), (0.3, 1.6, 20.0, 3.0)], 7, 8, 41, 1.0, 0.3)
    for i in range(5):  # toes
        a = math.radians(-90 + (i - 2) * 38)
        k.blocks([Rock("x", vec(math.cos(a) * 2.05, math.sin(a) * 2.05, 0.35), (0.85, 0.62, 0.72), 300 + i, 1.5, [vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0), UP])], ROCK, ROCK_L, 0.07)
    for s in (-0.42, 0.42):
        k.line([(s, -3.0, 0, 0.07), (s, -1.95, 5.5, 0.065), (s, -1.75, 16.0, 0.06)], WOOD_L, 5)
    for i in range(22):
        z = 0.5 + 0.5 * i
        y = -3.0 + 1.05 * min(1, z / 5.5) + 0.2 * max(0, (z - 5.5) / 10.5)
        k.line([(-0.46, y, z, 0.05), (0.46, y, z, 0.05)], WOOD_L * 1.15, 4)


def save(things, out, joints=None, parents=None, shadow=1.2, rays=18, seed=3):
    """things = {name: Kit}. Soft shadows where faces are close, then one object per name. joints = where its origin is."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    joints, parents = joints or {}, parents or {}
    looks = {n: bpy.data.materials.new(n) for n in ("paint", "glow", "water")}
    rng = np.random.default_rng(seed)
    ways = rng.normal(size=(rays, 3))
    ways /= np.linalg.norm(ways, axis=1, keepdims=True)
    done, sizes = {}, {}
    for name, kit in things.items():
        v, f, c, g, start, sure, soft = [], [], [], [], 0, [], []
        for p in kit.pieces:
            v.append(p.v)
            f += [tuple(i + start for i in one) for one in p.f]
            c.append(p.c)
            g += [1 if p.glow else 2 if p.part == "water" else 0] * len(p.f)
            sure += [p.sure] * len(p.f)
            soft += [p.soft] * len(p.f)
            start += len(p.v)
        v, c = np.vstack(v), np.vstack(c).astype(float)
        tree = BVHTree.FromPolygons(v.tolist(), f)
        origin = vec(*joints.get(name, (0, 0, 0)))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata((v - origin).tolist(), [], f)
        import bmesh
        b = bmesh.new()
        b.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        for face, one, known in zip(b.faces, f, sure):
            if known:
                p = v[list(one)]
                way = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(one) - 1))
                if float(np.dot(way, face.normal)) < 0:
                    face.normal_flip()
        b.to_mesh(mesh)
        b.free()
        assert len(mesh.polygons) == len(f), name
        for i, p in enumerate(mesh.polygons):
            if g[i]:
                continue
            n = np.array(p.normal)
            at = Vector((p.center + p.normal * 0.02) + Vector(origin.tolist()))
            hits = 0.0
            for w in ways + n * 1.02:
                w = Vector(w).normalized()
                hit = tree.ray_cast(at, w, shadow)
                if hit[0] is not None and hit[2] == i:  # a bent face in its own way
                    hit = tree.ray_cast(hit[0] + w * 0.005, w, shadow)
                if hit[0] is not None:
                    hits += 1 - 0.6 * hit[3] / shadow
            c[i] *= (1 - 0.62 * soft[i] * hits / rays) * (0.90 + 0.14 * max(-0.5, n[2])) * rng.uniform(0.97, 1.03)
        layer = mesh.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        corner = np.repeat(np.arange(len(f)), [len(one) for one in f])
        layer.data.foreach_set("color", np.hstack([np.clip(c, 0, 1)[corner], np.ones((len(corner), 1))]).astype(F).ravel())
        used = sorted(set(g))
        for k in used:
            mesh.materials.append(looks[("paint", "glow", "water")[k]])
        mesh.polygons.foreach_set("material_index", np.array([used.index(k) for k in g], np.int32))
        o = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(o)
        o.location = origin.tolist()
        done[name] = o
        sizes[name] = sum(len(one) - 2 for one in f)
    bpy.context.view_layer.update()
    for child, parent in parents.items():
        done[child].parent = done[parent]
        done[child].matrix_parent_inverse = done[parent].matrix_world.inverted()
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
    print("TRIANGLES", sum(sizes.values()), sizes)
