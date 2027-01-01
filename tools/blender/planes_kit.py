"""What the heroes of clean planes are made of: flat ropes, cloth, hands, crystals, faces. Used by the <id>_planes.py files."""
import math
import numpy as np
from sculpt import F, ball, box, frame, loft, mix, rgb, sheet, smooth, spline, tube, unit, vec


class Piece:
    """Points and faces with a colour for each face; part = whose bones it follows."""
    def __init__(self, part, v, f, c, glow=False):
        self.part, self.v, self.f, self.glow = part, np.asarray(v, F), [tuple(int(i) for i in one) for one in f], glow
        self.c = np.broadcast_to(np.asarray(c, F), (len(self.f), 3))


def rope(points, sides, steps=1, flat=1.0, side=None, turn=0.0):
    """A tube with `sides` flat sides along (x, y, z, radius). Gives points, faces and where along it each face is (0-1)."""
    p = spline(points, steps) if steps > 1 and len(points) > 2 else np.array(points, F)
    at, r = p[:, :3], p[:, 3]
    way = np.gradient(at, axis=0)
    a = None
    v, f, t = [], [], []
    for i in range(len(p)):
        d = unit(way[i])
        up = vec(*side) if side is not None else (a if a is not None else (vec(0, 0, 1) if abs(d[2]) < 0.9 else vec(1, 0, 0)))
        a = unit(up - d * float(up @ d))
        b = np.cross(d, a)
        for k in range(sides):
            q = (k + turn) / sides * math.tau
            v.append(at[i] + (a * math.cos(q) * flat + b * math.sin(q)) * r[i])
    for i in range(len(p) - 1):
        for k in range(sides):
            f.append((i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k))
            t.append((i + 0.5) / (len(p) - 1))
    last = (len(p) - 1) * sides
    f += [tuple(range(sides))[::-1], tuple(range(last, last + sides))]
    return v, f, np.array(t + [0.0, 1.0], F)


def cloth(part, f, nu, rows, thick, face, inside, edge, turned=False, rim=0.0):
    """Cloth of flat panels; rows = where v is cut; the outermost strips (rim wide in u) are the hem."""
    us = np.linspace(rim, 1 - rim, nu - 1 if rim else nu + 1)
    us = np.concatenate([[0.0], us, [1.0]]) if rim else us
    rows = np.array(rows, F)
    def g(u, v):
        return f(np.interp(u * (len(us) - 1), np.arange(len(us)), us).astype(F), np.interp(v * (len(rows) - 1), np.arange(len(rows)), rows).astype(F))
    p, q, uv, back = sheet(g, len(us), len(rows), thick)
    back = 1 - back if turned else back
    middle = np.array([uv[i].mean(0) for i in q])
    column, row = np.floor(middle[:, 0] * (len(us) - 1)), np.floor(middle[:, 1] * (len(rows) - 1))
    hem = (row >= len(rows) - 2) | (bool(rim) & ((column <= 0) | (column >= len(us) - 2)))
    behind = np.array([back[i].mean() for i in q])
    c = np.where((behind > 0.9)[:, None], inside, np.where(hem[:, None] | (behind > 0.1)[:, None], edge, face))
    return Piece(part, p, q, c)


def light(part, lines, near, r, colour):
    """Cracks: thin ridges that shine, laid on the planes; near(part, point) -> the closest place there and its normal."""
    out = []
    for line in lines:
        steps = np.linalg.norm(np.diff(line, axis=0), axis=1)
        if steps.max() > 0.07:  # missed the skin
            line = line[:int(np.argmax(steps > 0.07)) + 1]
        if len(line) < 2:
            continue
        line = np.array([near(part, a + (b - a) * t) for a, b in zip(line[:-1], line[1:]) for t in (0.0, 0.5)] + [near(part, line[-1])], F)
        line, normal = line[:, 0], line[:, 1]
        line = line + normal * r * 0.25
        size = r * np.interp(np.linspace(0, 1, len(line)), [0, 0.4, 1], [0.8, 1.0, 0.35])
        v, f, t = rope([(*p, q) for p, q in zip(line, size)], 3, 1, 0.8, normal.mean(0))
        out.append(Piece(part, v, f, colour, True))
    return out


def hand(s, wrist, d, n, curls, spread, thumb, size=1.22):
    """Palm and five fingers; d = where the fingers go, n = where the palm looks. Gives the tips for the claws."""
    side = 1 if wrist[1] > 0 else -1
    d, a, n = frame(d, n)
    a = a * side * (1 if thumb > 0 else -1)
    k = size
    c = wrist + d * 0.050 * k
    s.add(tube([(*(wrist - d * 0.03), 0.026), (*(wrist + d * 0.015), 0.025 * k)], 1), 0.02)
    s.add(ball(c, (0.046 * k, 0.040 * k, 0.019 * k), (d, a, n)), 0.02)
    s.add(ball(c + d * 0.018 * k, (0.030 * k, 0.041 * k, 0.017 * k), (d, a, n)), 0.012)
    tips = []
    for i, (long, r) in enumerate(((0.070, 0.0108), (0.080, 0.0112), (0.074, 0.0106), (0.058, 0.0094))):
        t = (i - 1.5) / 1.5
        root = c + a * (-t * 0.032 * k) + d * (0.036 - 0.006 * abs(t)) * k
        w = unit(d - a * t * spread[i] )
        line = [(*(root - w * 0.02 * k), r * k)]
        at, bend = root, 0.0
        line.append((*at, r * 1.12 * k))
        for part, c1 in zip((0.44, 0.31, 0.25), curls[i]):
            bend += c1
            way = w * math.cos(bend) + n * math.sin(bend)
            at = at + way * long * part * k
            line.append((*at, r * k * (1.06 if part > 0.3 else 0.72)))
        s.add(tube(line, 4), 0.006)
        tips.append((at, way, r * k))
    w = unit(d * 0.55 + a * 0.85 + n * 0.25)
    root = c + a * 0.026 * k - d * 0.020 * k
    mid = root + w * 0.040 * k
    w2 = unit(d * 0.85 + a * 0.30 + n * 0.50)
    tip = mid + w2 * 0.042 * k
    s.add(tube([(*(root - w * 0.01), 0.016 * k), (*root, 0.0165 * k), (*mid, 0.0128 * k), (*tip, 0.0082 * k)], 4), 0.010)
    tips.append((tip, w2, 0.0095 * k))
    return tips, c, n


def ring(c, n, big, small, wide=1.0):
    """A thick ring around n; wide = its second half-axis."""
    c, n = vec(*c), unit(n)
    def f(p):
        q = p - c
        t = q @ n
        r = np.sqrt(np.maximum(((q - t[:, None] * n) ** 2).sum(1), 0)) - big
        return np.sqrt(r * r + t * t) - small
    return f, c - big - small, c + big + small


def band(rows, thick, z_of, high):
    """A strap around the body: rows = the loft under it, z_of(angle) = its middle, high = half its width."""
    f0, low, top = loft(rows)
    def f(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        return np.maximum(np.maximum(f0(p) - thick, -(f0(p) + 0.012)), np.abs(p[:, 2] - z_of(a)) - high)
    z = z_of(np.linspace(-3.2, 3.2, 40))
    return f, vec(low[0] - thick, low[1] - thick, z.min() - high), vec(top[0] + thick, top[1] + thick, z.max() + high)


def flat_sole(line):
    def f(p):
        best = np.full(len(p), 9, F)
        for a, b in zip(line[:-1], line[1:]):
            d = vec(b[0] - a[0], b[1] - a[1])
            q = p[:, :2] - vec(*a[:2])
            t = np.clip(q @ d / float(d @ d), 0, 1)
            best = np.minimum(best, np.linalg.norm(q - t[:, None] * d, axis=1) - (a[2] + (b[2] - a[2]) * t) - 0.007)
        heel = np.where((p[:, 0] > 0.008) & (p[:, 0] < 0.055), 0.009, 0.0)  # an arch behind the heel
        return np.maximum(np.maximum(best, p[:, 2] - 0.021), heel - p[:, 2])
    return f


def prism(root, way, tall, fat, look, seed, foot=0.62):
    """A cut crystal: six bevelled sides, a slanted point. Gives points, faces and colours; the game adds the shine."""
    rng = np.random.default_rng(seed)
    d = unit(way)
    a = unit(np.cross(d, vec(0.31, 0.52, 0.79)))
    b = np.cross(d, a)
    n = 6
    turn = rng.uniform(0, 1)
    wide = [fat * rng.uniform(0.82, 1.12) for _ in range(n)]
    tip = a * fat * rng.uniform(-0.3, 0.3) + b * fat * rng.uniform(-0.3, 0.3)
    points, colours = [], []
    for t, k, c in ((0.0, foot, 0), (0.10, max(foot, 0.95), 0), (0.70, 1.0, 1), (0.74, 0.93, 1)):
        for i in range(n):
            for e in (-0.11, 0.11):  # two points at each edge: a narrow bevel that catches light
                q = (i + 0.5 + e + turn) / n * math.tau
                h_ = t + (0.05 * math.sin(i * 2.1 + seed) if t > 0.5 else 0)
                points.append(root + d * tall * h_ + (a * math.cos(q) + b * math.sin(q)) * wide[i] * k)
                colours.append(look[c])
    m = 2 * n
    for i in range(n):
        for e in (-0.11, 0.11):
            q = (i + 0.5 + e + turn) / n * math.tau
            points.append(root + d * tall * 0.985 + tip + (a * math.cos(q) + b * math.sin(q)) * fat * 0.07)
            colours.append(look[2])
    points.append(root + d * tall + tip)
    colours.append(look[2])
    faces = []
    if foot == 1.0:
        m = 2 * n
        points.append(root - d * tall * 0.24 - tip)
        colours.append(look[2])
        for i in range(m):
            faces.append((i, 5 * m + 1, (i + 1) % m))
    for r_ in range(4):
        for i in range(m):
            faces.append((r_ * m + i, r_ * m + (i + 1) % m, (r_ + 1) * m + (i + 1) % m, (r_ + 1) * m + i))
    for i in range(m):
        faces.append((4 * m + i, 4 * m + (i + 1) % m, 5 * m))
    return np.array(points, F), faces, np.array(colours, F)


# --- what other heroes need too
def grip(s, c, axis, r, out, size=1.22, way=1):
    """A fist around a shaft: c = a point on it, axis = along it (the thumb is at that end), r = its radius, out = from
    the shaft to the palm. Gives the place of the wrist. Cut the shaft out of the whole shape at the end: see free()."""
    u, d, n = frame(axis, out)
    d = d * way
    k = size
    at = vec(*c)
    wrist = at + n * (r + 0.026 * k) - d * 0.078 * k
    s.add(ball(at + n * (r + 0.020 * k) - d * 0.014 * k, (0.050 * k, 0.046 * k, 0.021 * k), (d, u, n)), 0.0)
    s.add(tube([(*wrist, 0.027 * k), (*(at + n * (r + 0.024 * k) - d * 0.035 * k), 0.026 * k)], 1), 0.02)
    for i, f in enumerate((0.0118, 0.0124, 0.0118, 0.0106)):
        f = f * k
        t = (1.5 - i) * 0.0225 * k
        line = []
        for a, more in ((-8, 0.009), (38, 0.008), (80, 0.002), (125, 0.0), (170, 0.0), (212, 0.001)):
            q, big = math.radians(a), r + f + 0.002 + more * k
            line.append((*(at + u * t * (1 - 0.06 * abs(a) / 90) + (n * math.cos(q) + d * math.sin(q)) * big), f * (1.05 if a < 100 else 0.92)))
        s.add(tube(line, 3), 0.004)
    f = 0.0135 * k
    line = []
    for a, t, m in ((-60, 0.010, 1.25), (-85, 0.030, 1.15), (-125, 0.044, 1.0), (-175, 0.046, 0.85)):
        q = math.radians(a)
        line.append((*(at + u * t * k + (n * math.cos(q) + d * math.sin(q)) * (r + f + 0.003)), f * m))
    s.add(tube(line, 3), 0.010)
    return wrist


def free(s, c, axis, r, far=0.2):
    """Room for the shaft in the fist."""
    a = unit(axis)
    s.cut(tube([(*(vec(*c) - a * far), r), (*(vec(*c) + a * far), r)], 1), 0.0)


class Head:
    """A face in its own units: 1 = from chin to crown, (0, 0, 0) = between the eyes."""
    def __init__(self, size, at):
        self.S, self.at = size, vec(*at)

    def h(self, x, y, z):
        return tuple(float(a + self.S * b) for a, b in zip(self.at, (x, y, z)))

    def back(self, p):
        return ((p - self.at) / self.S).T

    def ball(self, c, r, turn=None):
        return ball(self.h(*c), [a * self.S for a in r], turn)

    def tube(self, points, steps=6, **more):
        return tube([(*self.h(*p[:3]), p[3] * self.S) for p in points], steps, **more)

    def front(self, s):
        def f(y, z):
            return float((s.front(y * self.S, self.at[2] + z * self.S, start=self.at[0] + 0.8 * self.S, far=1.1 * self.S)[0] - self.at[0]) / self.S)
        return f

    def set_eyes(self, place, ball_, high, low, slant, wide=(0.086, 0.094)):
        """place = (x, y, z) of the left one; high and low = how far the lids open; slant = the outer corner goes up."""
        self.eye, self.r, self.high, self.low, self.slant, self.wide = place, ball_, high, low, slant, wide

    def lid(self, t):
        return self.high * np.abs(np.sin(math.pi * np.clip(t, 0, 1) ** 0.85)) ** 0.75 + self.slant * t, -self.low * np.abs(np.sin(math.pi * np.clip(t, 0, 1) ** 1.2)) ** 0.8 + self.slant * t

    def add_lids(self, s, k=0.007, thick=0.012):
        for side in (1, -1):
            x, y, z = self.eye
            c = vec(*self.h(x, side * y, z))
            def f(p, c=c, side=side):
                q = (p - c) / self.S
                shell = np.sqrt((q * q).sum(1)) - (self.r + thick)
                a = q[:, 1] * side
                up, lo = self.lid((a + self.wide[0]) / sum(self.wide))
                gap = np.maximum(q[:, 2] - up, lo - q[:, 2])
                gap = np.where((a < -self.wide[0]) | (a > self.wide[1]), 0.02, gap)
                return np.maximum(np.maximum(shell, -(shell + 0.030)), -gap * 0.9) * self.S
            e = self.r + 0.04
            s.add((f, vec(*self.h(x - 0.06, side * y - e, z - e)), vec(*self.h(x + e, side * y + e, z + e))), k)

    def eyes(self, rings, look=(0, 0), spark=True):
        """rings = [(outer angle, inner angle, colour, glows)], the last one reaches the middle; look = where they look."""
        out = []
        n = 10
        for s in (1, -1):
            c = vec(*self.h(self.eye[0], s * self.eye[1], self.eye[2]))
            d, a, b = frame(unit((1, -s * 0.06 + look[0], 0.06 + look[1])), (0, 0, 1))
            def circle(angle, lift=1.0, at=(0.0, 0.0), n=n):
                q = math.radians(angle)
                return [c + (d * math.cos(q) + a * (at[0] + math.sin(q) * math.cos((k + 0.5) / n * math.tau)) + b * (at[1] + math.sin(q) * math.sin((k + 0.5) / n * math.tau))) * self.r * self.S * lift for k in range(n)]
            for big, small, colour, glow in rings:
                if small:
                    out.append(Piece("eyes", circle(big) + circle(small), [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], rgb(colour), glow))
                else:
                    out.append(Piece("eyes", circle(big), [tuple(range(n))], rgb(colour), glow))
            if spark:
                out.append(Piece("eyes", circle(5.5, 1.03, (0.14, 0.16), 6), [tuple(range(6))], rgb("#ffffff"), True))
        return out

    def lashes(self, front, colour, size=1.0, tail=0.0):
        """The dark edge of the upper lid."""
        out = []
        for s in (1, -1):
            t = np.linspace(0, 1, 7)
            a = -self.wide[0] + sum(self.wide) * t
            line = [(y, self.eye[2] + z, r) for y, z, r in zip(a, self.lid(t)[0], (0.006, 0.010, 0.013, 0.014, 0.013, 0.012, 0.010))]
            if tail:
                line.append((self.wide[1] + 0.034, self.eye[2] + self.slant + tail, 0.002))
            points = []
            for y, z, r in line:
                over = self.eye[0] + math.sqrt(max(0.0, (self.r + 0.014) ** 2 - y ** 2 - (z - self.eye[2]) ** 2))
                y = (self.eye[1] + y) * s
                points.append((*self.h(max(over, front(y, z)) + 0.001, y, z + 0.003), r * self.S * size))
            v, f, _ = rope(points, 4, 1, 1.0, (1, 0, 0), 0.5)
            out.append(Piece("eyes", v, f, rgb(colour)))
        return out

    def line(self, front, points, colour, flat=0.62, sides=4, lift=0.004, part="eyes", both=True):
        """A form that lies on the face: brows, lips, a moustache. points = (y, z, radius)."""
        out = []
        for s in (1, -1) if both else (1,):
            v, f, _ = rope([(*self.h(front(y * s, z) + lift, y * s, z), r * self.S) for y, z, r in points], sides, 1, flat, (1, 0, 0.3), 0.5)
            out.append(Piece(part, v, f, rgb(colour)))
        return out


def crack(s, start, points, seed, wander=0.006, twig=0.022, way=(1, 0, 0)):
    """A jagged line of light with side twigs on shape s, seen from the front: points = (y, z); start = x before the shape."""
    rng = np.random.default_rng(seed)
    lines, main = [], []
    for a, b in zip(points[:-1], points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        for i in range(3):
            main.append(a + (b - a) * i / 3 + (rng.uniform(-wander, wander, 2) if i else 0))
    main.append(np.array(points[-1], float))
    lines.append(main)
    for i in range(1, len(main) - 1, 2):
        d = rng.uniform(-1, 1, 2)
        d = d / np.linalg.norm(d)
        lines.append([main[i], main[i] + d * twig * 0.5 + rng.uniform(-wander, wander, 2) * 0.6, main[i] + d * twig])
    out = []
    for one in lines:
        one = np.array(one)
        out.append(np.stack([s.front(one[:, 0], one[:, 1], start=start, far=0.5), one[:, 0], one[:, 1]], 1))
    return out


def wrap(s, a, b, r, turns, seed, twigs=3):
    """Cracks of light along a limb of shape s from a to b."""
    rng = np.random.default_rng(seed)
    d = unit(b - a)
    x = unit(np.cross(d, vec(0.2, 0.3, 1)))
    y = np.cross(d, x)
    def down(p):
        for _ in range(8):
            g, _b = s.look(p[None, :].astype(F))
            p = p - g[0] * s(p[None, :].astype(F))[0]
        return p
    out = []
    for turn in turns:
        line = []
        for i, t in enumerate(np.linspace(0, 1, 8)):
            q = turn + rng.uniform(-0.32, 0.32) + t * 0.5
            p = down(a + (b - a) * t + (x * math.cos(q) + y * math.sin(q)) * r)
            line.append(p)
            if i in (2, 4, 6)[:twigs]:
                out.append(np.array([p, down(p + (x * rng.uniform(-1, 1) + d * 0.6) * 0.03), down(p + (x * rng.uniform(-1, 1) + d) * 0.05)]))
        out.append(np.array(line))
    return out


def shard(root, way, tall, fat, look, seed, sides=5, foot=0.55, belly=0.35):
    """A small plain crystal: few sides and a slanted point."""
    rng = np.random.default_rng(seed)
    d = unit(way)
    a = unit(np.cross(d, vec(0.31, 0.52, 0.79)))
    b = np.cross(d, a)
    root = vec(*root)
    wide = [fat * rng.uniform(0.8, 1.15) for _ in range(sides)]
    points, colours = [], []
    for t, k, c in ((0.0, foot, 0), (belly, 1.0, 1)):
        for i in range(sides):
            q = (i + rng.uniform(-0.12, 0.12)) / sides * math.tau
            points.append(root + d * tall * (t + (rng.uniform(-0.07, 0.07) if t else 0)) + (a * math.cos(q) + b * math.sin(q)) * wide[i] * k)
            colours.append(look[c])
    points.append(root + d * tall + a * fat * rng.uniform(-0.3, 0.3))
    colours.append(look[2])
    n = sides
    faces = [tuple(range(n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
    return np.array(points, F), faces, np.array(colours, F)


def hoop(part, c, n, big, small, sides, round_, colour, glow=False, squash=1.0, turn=0.0):
    """A ring of flat faces around n."""
    n, a, b = frame(n, (1, 0.01, 0.02) if abs(unit(n)[0]) < 0.9 else (0, 0, 1))
    v, f = [], []
    for i in range(sides):
        q = (i + turn) / sides * math.tau
        out = a * math.cos(q) + b * math.sin(q)
        for k in range(round_):
            w = (k + 0.5) / round_ * math.tau
            v.append(vec(*c) + out * (big + math.cos(w) * small) + n * math.sin(w) * small * squash)
    for i in range(sides):
        for k in range(round_):
            j, m = (i + 1) % sides, (k + 1) % round_
            f.append((i * round_ + k, j * round_ + k, j * round_ + m, i * round_ + m))
    return Piece(part, v, f, colour, glow)


def stone(part, c, r, colour, seed, turn=None, glow=False, rough=0.14):
    """A lump of twenty rough faces, r = its three half-axes."""
    g = (1 + math.sqrt(5)) / 2
    v = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], F) / math.sqrt(1 + g * g)
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    rng = np.random.default_rng(seed)
    v = v * rng.uniform(1 - rough, 1 + rough, (12, 1)) * vec(*r)
    if turn is not None:
        v = v @ np.array(turn, F)
    return Piece(part, v + vec(*c), f, colour, glow)


def shade(dark, light, n, up=0.5, front=0.5, a=-0.4, b=0.9):
    return mix(dark, light, smooth(a, b, n[:, 2] * up + n[:, 0] * front)[:, None])


def limb_weights(p, arms, torso, more, r=0.058, soft=0.032):
    """A coat or a dress with sleeves: {bone: weight}. arms = {name: (shoulder, elbow, wrist)}; torso = rows of loft()."""
    body = loft(torso, more)[0](p)
    rest, out = np.ones(len(p), F), {}
    for name, (a, e, w) in arms.items():
        left = p[:, 1] > 0 if a[1] > 0 else p[:, 1] <= 0
        limb = tube([(*(a + unit(e - a) * 0.03), r), (*e, r * 0.95), (*w, r * 0.9)], 1)[0](p)
        m = smooth(-soft, soft, np.maximum(body, -0.05) - limb) * left * smooth(abs(a[1]) * 0.55, abs(a[1]) * 0.95, np.abs(p[:, 1]))
        fore = smooth(-0.045, 0.045, (p - e) @ unit(unit(e - a) + unit(w - e))) * m
        out["arm_" + name], out["fore_" + name] = m - fore, fore
        rest = rest - m
    out["body"] = rest
    return out


def leg_weights(p, hip, knee, soft=0.05, hard=False):
    """Trousers bend softly at the hip and the knee; hard = plates and straps that follow one bone."""
    z, y = p[:, 2], p[:, 1]
    h = 1.0 * (z < hip) if hard else smooth(hip + soft, hip - soft * 1.6, z)
    k = 1.0 * (z < knee) if hard else smooth(knee + soft * 0.8, knee - soft * 0.8, z)
    l = smooth(-0.025, 0.025, y)
    out = {"body": 1 - h}
    for name, m in (("l", l), ("r", 1 - l)):
        out["leg_" + name], out["shin_" + name] = h * (1 - k) * m, h * k * m
    return out


def sector_weights(p, names, bounds, top, drop=0.16, soft=15, middle=0.0):
    """A skirt cut into moving parts by angle: names[i] up to bounds[i] degrees; held by the body at z = top."""
    a = np.degrees(np.arctan2(p[:, 1], p[:, 0] - middle)) % 360
    hang = smooth(0.0, drop, top - p[:, 2])
    out, before = {"body": 1 - hang}, np.ones(len(p), F)
    for name, b in zip(names, bounds):
        over = smooth(b - soft, b + soft, a) if b < 360 else np.zeros(len(p), F)
        out[name] = out.get(name, 0) + before * (1 - over) * hang
        before = before * over
    return out


def plate(part, a, b, ra, rb, toward, half, n, colour, rim, thick=0.012, flat=1.0):
    """A bent sheet of steel: a part of a cone from a to b that faces `toward`, `half` degrees to both sides."""
    a, b = vec(*a), vec(*b)
    d, _, x = frame(b - a, toward)
    y = np.cross(d, x)
    def f(u, v):
        q = np.radians((u * 2 - 1) * half)
        r = ra + (rb - ra) * v
        return a + np.outer(v, b - a) + np.outer(np.cos(q) * r * flat, x) + np.outer(np.sin(q) * r, y)
    return cloth(part, f, n, (0, 0.72, 1), thick, colour, colour * 0.5, rim, False)


def kite(part, c, out, up, wide, high, low, bulge, colour, rim):
    """A pointed plate with a ridge: six corners around two points that stick out."""
    up, a, n = frame(up, out)
    c = vec(*c)
    ring_ = [(0, high), (0.85, high * 0.55), (1.0, -low * 0.25), (0, -low), (-1.0, -low * 0.25), (-0.85, high * 0.55)]
    v = [c + a * wide * x + up * z for x, z in ring_] + [c + a * wide * x * 0.80 + up * z * 0.84 + n * bulge * 0.55 for x, z in ring_]
    v += [c + up * high * 0.30 + n * bulge, c - up * low * 0.25 + n * bulge * 0.95]
    f, k = [], []
    for i in range(6):
        j = (i + 1) % 6
        f.append((i, j, 6 + j, 6 + i))
        k.append(rim)
    for t in ((6, 7, 12), (7, 8, 13, 12), (8, 9, 13), (9, 10, 13), (10, 11, 12, 13), (11, 6, 12)):
        f.append(t)
        k.append(colour)
    f.append(tuple(range(6))[::-1])
    k.append(colour * 0.5)
    return Piece(part, v, f, np.array(k))
