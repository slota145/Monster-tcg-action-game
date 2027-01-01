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


# --- clothed heroes
def boot(s, y, k=1.0, top=0.17, r=0.060):
    """A foot in a boot with a flat sole, in the middle of y; top = how high the leg of the boot goes, r = how wide it is there."""
    o = (1 if y > 0 else -1) * 0.014 * k
    s.add(ball((-0.036 * k, y, 0.058 * k), (0.056 * k, 0.050 * k, 0.058 * k)))
    s.add(tube([(0.0, y, 0.125 * k, 0.058 * k), (0.064 * k, y + o * 0.5, 0.080 * k, 0.053 * k), (0.140 * k, y + o, 0.056 * k, 0.047 * k), (0.184 * k, y + o, 0.048 * k, 0.036 * k)], 4), 0.02)
    s.add(tube([(0.0, y, 0.08 * k, 0.054 * k), (-0.006, y, 0.17 * k, 0.056 * k), (-0.006, y, top, r)], 3), 0.02)
    s.cut(box((0.05, y, -0.030), (0.3, 0.1, 0.045)), 0.0)
    sole = [(-0.058 * k, y, 0.036 * k), (0.0, y, 0.034 * k), (0.080 * k, y + o * 0.6, 0.043 * k), (0.155 * k, y + o, 0.043 * k), (0.194 * k, y + o, 0.033 * k)]
    s.add((flat_sole(sole), vec(-0.12, y - 0.08, -0.002), vec(0.26, y + 0.08, 0.03)), 0.0)


def ear(part, root, tip, look, wide, colour, inner, deep=0.018):
    """A long pointed ear of flat faces; look = where its hollow side looks."""
    root, tip = vec(*root), vec(*tip)
    d, a, n = frame(tip - root, look)
    long = float(np.linalg.norm(tip - root))
    edge = ((0.0, -0.45), (0.24, -0.95), (0.58, -0.62), (1.0, 0.0), (0.60, 0.58), (0.26, 1.0), (0.0, 0.55))
    m = len(edge)
    v = [root + d * long * t + a * wide * w + n * 0.006 for t, w in edge]
    v += [root + d * long * (0.06 + 0.80 * t) + a * wide * w * 0.62 - n * deep * 0.25 for t, w in edge]
    v += [root + d * long * 0.30 - n * deep, root + d * long * 0.34 - n * (deep + 0.020)]
    f, c = [], []
    for i in range(m):
        j = (i + 1) % m
        f += [(i, j, m + j, m + i), (m + i, m + j, 2 * m), (j, i, 2 * m + 1)]
        c += [colour * (1.08 if i > 2 else 0.95), inner * (1.0 if i > 2 else 0.80), colour * 0.85]
    return Piece(part, v, f, np.array(c))


def button(part, c, n, r, colour, tall=0.010, sides=6, glow=False):
    c, n = vec(*c), unit(n)
    v, f, _ = rope([(*(c - n * 0.004), r), (*(c + n * tall * 0.5), r), (*(c + n * tall), r * 0.62)], sides)
    return Piece(part, v, f, colour, glow)


def buckle(part, c, n, up, r, colour, fat=0.006):
    """A square frame with a tongue."""
    u, a, n = frame(up, n)
    c = vec(*c)
    v, f, _ = rope([(*(c - a * r * 0.8), fat * 0.7), (*(c + a * r * 0.85 + n * 0.004), fat * 0.6)], 4)
    return [hoop(part, c, n, r, fat, 4, 4, colour, False, 1.0, 0.5), Piece(part, v, f, colour)]


def pouch(part, c, n, w, tall, deep, colour, flap, stud, up=(0, 0, 1)):
    """A pocket with a flap: w = half its width, tall = half its height; c = the middle of its back."""
    u, a, n = frame(up, n)
    c = vec(*c)
    at = lambda x, z, y: c + a * w * x + u * tall * z + n * y
    back = [at(-1, -0.92, 0), at(1, -0.92, 0), at(1.0, 1, 0), at(-1.0, 1, 0)]
    mid = [at(-1.06, -1, deep * 0.55), at(1.06, -1, deep * 0.55), at(0.98, 1, deep * 0.55), at(-0.98, 1, deep * 0.55)]
    front = [at(-0.82, -0.80, deep), at(0.82, -0.80, deep), at(0.80, 0.9, deep), at(-0.80, 0.9, deep)]
    f = [(i + 4 * r_, (i + 1) % 4 + 4 * r_, (i + 1) % 4 + 4 * r_ + 4, i + 4 * r_ + 4) for r_ in (0, 1) for i in range(4)] + [(8, 9, 10, 11), (3, 2, 1, 0)]
    out = [Piece(part, back + mid + front, f, np.array([colour * k for k in (0.7, 0.85, 1, 0.85, 0.75, 1, 1.1, 1, 1.05, 0.5)]))]
    shape = ((-1.10, 1.12), (1.10, 1.12), (1.10, 0.28), (0.45, -0.10), (-0.45, -0.10), (-1.10, 0.28))
    low, high = [at(x, z, 0.0) for x, z in shape], [at(x, z, deep + (0.012 if z < 1 else 0.002)) for x, z in shape]
    m = len(shape)
    f = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m, 2 * m)), tuple(range(m))[::-1]]
    out.append(Piece(part, low + high, f, np.array([flap * k for k in (1.15, 0.9, 0.7, 0.7, 0.7, 0.9, 1.0, 0.5)])))
    return out + [button(part, at(0, 0.08, deep + 0.012), n, w * 0.17, stud, 0.008)]


def bolt(part, a, b, r, seed, bends=4, wild=0.05, colour="#ffe27a"):
    """A small piece of lightning."""
    rng = np.random.default_rng(seed)
    a, b = vec(*a), vec(*b)
    d, x, y = frame(b - a, (0.3, 0.5, 0.8))
    points = []
    for i in range(bends + 1):
        side = (-1) ** i * rng.uniform(0.6, 1.0) if 0 < i < bends else 0.0
        points.append((*(a + (b - a) * i / bends + (x * side + y * rng.uniform(-0.5, 0.5) * (side != 0)) * wild), r * (1 - 0.8 * i / bends)))
    v, f, t = rope(points, 3)
    return Piece(part, v, f, mix(rgb("#fffbe0"), rgb(colour), t[:, None]), True)


def lock(H, c, points, looks, part="hair", k=1.0, flat=0.5, up=None, sides=5):
    """A strand of hair from flat faces; points in units of the head around c, looks = colours of root, middle, tip."""
    middle = np.array(points[len(points) // 2][:3]) - c
    v, f, t = rope([(*H.h(*p[:3]), p[3] * H.S) for p in points], sides, 1, flat, tuple(unit(middle)) if up is None else up, 0.5)
    low, mid_, tip = looks
    return Piece(part, v, f, np.where((t < 0.45)[:, None], mix(low, mid_, smooth(0.0, 0.45, t)[:, None]), mix(mid_, tip, smooth(0.45, 1.0, t)[:, None])) * k)


def grin(H, s, wide, top, low, skew=0.0, teeth=7):
    """Opens a smile in shape s and gives the teeth: top and low = heights of its edges in the middle; the corners go up by skew and 0.5 of the width."""
    def edges(y):
        t = np.clip(np.abs(y) / wide, 0, 1)
        rise = 0.50 * wide * t ** 2 + skew * y / wide
        meet = (1 - t ** 2.2)
        mid_ = (top + low) / 2 + 0.25 * (top - low)
        return mid_ + (top - mid_) * meet + rise, mid_ + (low - mid_) * meet + rise
    front = H.front(s)
    ys = np.linspace(-wide, wide, 13)
    skin = np.array([front(float(y), float(sum(edges(y)) / 2)) for y in ys])
    def f(p):
        x, y, z = H.back(p)
        up, lo = edges(y)
        return np.maximum(np.maximum(z - up, lo - z), np.maximum(np.abs(y) - wide, np.interp(y, ys, skin) - 0.070 - x)) * H.S * 0.8
    s.cut((f, vec(*H.h(0.1, -wide, low - 0.05)), vec(*H.h(0.5, wide, top + 0.15))), 0.003)
    out = []
    for z0, z1, n, dim in ((1.02, 0.42, teeth, 1.0), (0.38, -0.02, teeth - 1, 0.86)):  # the upper row and the lower one
        cut = np.linspace(-0.93, 0.93, n + 1) * wide
        v, faces, c = [], [], []
        for i in range(n):
            for k, (y, t) in enumerate(((cut[i], z0), (cut[i + 1], z0), (cut[i + 1], z1), (cut[i], z1))):
                up, lo = edges(y)
                y_ = y + (0.0025 if k in (0, 3) else -0.0025)
                v.append(H.h(float(np.interp(y, ys, skin)) - 0.024 - (0.006 if dim < 1 else 0), y_, float(lo + (up - lo) * t)))
            faces.append((4 * i, 4 * i + 3, 4 * i + 2, 4 * i + 1))
            c.append(rgb("#fffaf0") * 1.12 * dim * (1.0 - 0.04 * (i % 2)))
        out.append(Piece("teeth", v, faces, np.array(c)))
    return out, edges


def bones(arms, body, head, hip, knee, hang):
    """Joints and parents of a hero on two legs: hip and knee = (x, y, z) of the left ones, hang = {name: place} of what hangs on the body."""
    joints, parents = {"body": (0, 0, body), "head": head}, {"head": "body"}
    for name, (a, e, _w) in arms.items():
        joints["arm_" + name], joints["fore_" + name] = tuple(map(float, a)), tuple(map(float, e))
        parents["arm_" + name], parents["fore_" + name] = "body", "arm_" + name
    for name, s in (("l", 1), ("r", -1)):
        joints["leg_" + name], joints["shin_" + name] = (hip[0], s * hip[1], hip[2]), (knee[0], s * knee[1], knee[2])
        parents["leg_" + name], parents["shin_" + name] = "body", "leg_" + name
    for name, at in hang.items():
        joints[name], parents[name] = tuple(map(float, at)), "body"
    return joints, parents


def around(degrees, rx, ry, z):
    return math.cos(math.radians(degrees)) * rx, math.sin(math.radians(degrees)) * ry, z


# --- fire, fur, bark
def strand(part, points, looks, sides=5, flat=0.6, side=None, k=1.0, glow=False, steps=1, turn=0.5):
    """A flat-sided tongue along (x, y, z, radius), thin along `side`; looks = colours from its root to its tip."""
    v, f, t = rope(points, sides, steps, flat, side, turn)
    looks = np.array(looks, F)
    at = t * (len(looks) - 1)
    low = np.minimum(at.astype(int), len(looks) - 2)
    return Piece(part, v, f, mix(looks[low], looks[low + 1], (at - low)[:, None]) * k, glow)


def flame(part, root, way, tall, fat, looks, bend=0.10, side=None, k=1.0):
    """A tongue of fire: widest near the root, twice bent, sharp at the end."""
    d = unit(way)
    out = unit(vec(*side) - d * float(vec(*side) @ d)) if side is not None else unit(np.cross(d, vec(0.3, 1, 0.2)))
    a = np.cross(d, out)
    points = [(*(vec(*root) + d * tall * t + a * math.sin(t * math.pi * 1.7) * bend * tall), fat * r) for t, r in ((0, 0.70), (0.16, 1.0), (0.38, 0.86), (0.62, 0.52), (0.82, 0.24), (1.0, 0.012))]
    return strand(part, points, looks, 5, 0.62, out, k, True)


def dome(part, c, out, up, rx, ry, deep, rows, glow=True, n=10, turn=0.5):
    """A bulging lens of flat faces; rows = (angle from its middle, colour) from the edge inwards, the last angle is 0."""
    u, a, d = frame(up, out)
    v, f, k = [], [], []
    for q, _ in rows[:-1]:
        q = math.radians(q)
        v += [vec(*c) + d * math.cos(q) * deep + (a * rx * math.cos((i + turn) / n * math.tau) + u * ry * math.sin((i + turn) / n * math.tau)) * math.sin(q) for i in range(n)]
    v.append(vec(*c) + d * deep)
    m = len(rows) - 1
    for r_ in range(m):
        for i in range(n):
            j = (i + 1) % n
            f.append((r_ * n + i, r_ * n + j, (r_ + 1) * n + j, (r_ + 1) * n + i) if r_ < m - 1 else (r_ * n + i, r_ * n + j, m * n))
            k.append(rows[r_][1] * (1.0 + 0.05 * (-1) ** (i + r_)))
    return Piece(part, v, f, np.array(k), glow)


def slab(part, a, b, out, wide, looks, seed, thick=0.45, split=False, k=1.0):
    """A slab of bark or coal from a to b that looks out; split = it ends in a splinter."""
    rng = np.random.default_rng(seed)
    a, b = vec(*a), vec(*b)
    d, x, n = frame(b - a, out)
    long = float(np.linalg.norm(b - a))
    rows = ((0.0, 0.52), (0.14, 0.92), (0.58, 1.0), (0.88, 0.66), (1.0, 0.05 if split else 0.36))
    points = [(*(a + d * long * (t + rng.uniform(-0.03, 0.03) * (0 < t < 1)) + x * wide * rng.uniform(-0.14, 0.14) + n * wide * 0.12 * math.sin(t * math.pi)), wide * r * rng.uniform(0.9, 1.08)) for t, r in rows]
    return strand(part, points, looks, 6, thick, tuple(n), k)


def gash(part, line, near, r, looks):
    """A wedge of embers on the planes of a part: widest and brightest in the middle, sharp at both ends."""
    line = np.array(line, F)
    fine = np.array([near(part, a + (b - a) * t) for a, b in zip(line[:-1], line[1:]) for t in (0.0, 0.5)] + [near(part, line[-1])], F)
    at, normal = fine[:, 0], fine[:, 1]
    t = np.linspace(0, 1, len(at))
    size = r * np.maximum(0.05, np.sin(t * math.pi) ** 0.8)
    return strand(part, [(*p, q) for p, q in zip(at + normal * r * 0.10, size)], looks, 4, 0.45, tuple(normal.mean(0)), 1, True, 1, 0.0)


# --- beasts
def tuft(part, root, way, long, fat, out, looks, k=1.0, foot=0.60):
    """A lock of thick fur: lies on the body, its tip stands away."""
    root, way, o = vec(*root), unit(way), vec(*out)
    return strand(part, [(*root, fat * foot), (*(root + way * long * 0.36 + o * fat * 0.30), fat), (*(root + way * long * 0.72 + o * fat * 0.25), fat * 0.58), (*(root + way * long + o * fat * 0.55), 0.001)], looks, 4, 0.48, tuple(o), k)


def seat(s, p):
    """The place on shape s closest to p, and its normal."""
    p, e = vec(*p)[None, :], np.eye(3, dtype=F) * 0.004
    def way():
        g = np.stack([s(p + e[i], 9.0) - s(p - e[i], 9.0) for i in range(3)], 1)  # 9: also from far away
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
    for _ in range(12):
        p = (p - way() * s(p, 9.0)[:, None] * 0.9).astype(F)
    return p[0], way()[0]


def coat_of(part, s, at, way, long, fat, looks, k=1.0, lift=0.18):
    """A tuft that grows from shape s near `at` and lies along it."""
    p, n = seat(s, at)
    w = unit(way)
    w = unit(w - n * float(w @ n) + n * lift)
    return tuft(part, p - n * fat * 0.45 - w * 0.01, w, long, fat, n, looks, k, 1.0)


def feather(part, line, looks, up, cuts=6, bend=0.25, notch_=0.60):
    """A long feather with a split edge along (x, y, z, half width); up = where its flat side looks."""
    p = spline(line, 8)
    t = np.linspace(0, 1, len(p))
    rows = [0.0, 0.06]
    for i in range(cuts):  # wide, then a notch
        a = 0.10 + 0.84 * i / cuts
        rows += [a + 0.84 / cuts * 0.80, a + 0.84 / cuts * 0.98]
    rows += [1.0]
    at = np.stack([np.interp(rows, t, p[:, i]) for i in range(4)], 1).astype(F)
    way = np.gradient(at[:, :3], axis=0)
    v, f, c = [], [], []
    looks = np.array(looks, F)
    for i, (q, d) in enumerate(zip(at, way)):
        d = unit(d)
        n = unit(vec(*up) - d * float(vec(*up) @ d))
        a = np.cross(n, d)
        notch = notch_ if i >= 3 and i % 2 == 1 and i < len(rows) - 1 else 1.0
        w = max(0.002, float(q[3])) * notch
        back = d * w * ((0.35 if notch_ < 0.7 else 0.80) if notch == 1.0 else 0.0)
        v += [q[:3] + n * w * bend * 0.5, q[:3] + a * w + back, q[:3] - n * w * bend * 0.15, q[:3] - a * w + back]
    for i in range(len(rows) - 1):
        m = (rows[i] + rows[i + 1]) / 2 * (len(looks) - 1)
        tone = mix(looks[int(m)], looks[min(int(m) + 1, len(looks) - 1)], m % 1)
        for k in range(4):
            j = (k + 1) % 4
            f.append((4 * i + k, 4 * i + j, 4 * i + 4 + j, 4 * i + 4 + k))
            c.append(tone * (1.08, 0.86, 0.80, 1.0)[k] * (1.04 if i % 2 else 0.96))
    last = 4 * (len(rows) - 1)
    f += [(3, 2, 1, 0), (last, last + 1, last + 2, last + 3)]
    c += [looks[0], looks[-1]]
    return Piece(part, v, f, np.array(c))


def armour(part, c, size, seeds, high, tones, inset=0.955, turn=None, skip=0, reach=0.62):
    """Plates that fit together on an ellipsoid: each seed (a direction) owns what is closest to it. The last `skip` seeds
    only mark the border; tones[i] = colour of plate i; turn = a 3 x 3 matrix for all of it, around c."""
    c, size = vec(*c), vec(*size)
    s = np.array([unit(q) for q in seeds], F)
    at = s * size
    out = []
    for i in range(len(s) - skip):
        n = unit(s[i] / size)
        a = unit(np.cross(vec(0.03, 0.02, 1) if abs(n[2]) < 0.95 else vec(1, 0, 0), n))
        b = np.cross(n, a)
        poly = [np.array(q, float) * reach for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j in range(len(s)):
            if j == i:
                continue
            d = at[j] - at[i]
            e = np.array([float(d @ a), float(d @ b)])
            far = float(np.linalg.norm(d))
            if far > 2.4 * reach or np.linalg.norm(e) < 1e-4:
                continue
            e = e / np.linalg.norm(e)
            cut, new = far / 2, []
            for k in range(len(poly)):
                p, q = poly[k], poly[(k + 1) % len(poly)]
                u, w = p @ e - cut, q @ e - cut
                if u <= 0:
                    new.append(p)
                if (u < 0) != (w < 0):
                    new.append(p + (q - p) * u / (u - w))
            poly = new
            if not poly:
                break
        clean = [p for k, p in enumerate(poly) if np.linalg.norm(p - poly[k - 1]) > 0.018]
        m = len(clean)
        if m < 3:
            continue
        mid = sum(clean) / m
        rim = []
        for p in clean:  # back on the ellipsoid
            q = at[i] + a * (mid[0] + (p[0] - mid[0]) * inset) + b * (mid[1] + (p[1] - mid[1]) * inset)
            rim.append(q / math.sqrt(float(((q / size) ** 2).sum())))
        top = at[i] + a * mid[0] + b * mid[1]
        top = top / math.sqrt(float(((top / size) ** 2).sum()))
        v = [q - n * high * 0.6 for q in rim] + [q + unit(q / size ** 2) * high * 0.55 for q in rim] + [q + (top - q) * 0.26 + unit(q / size ** 2) * high for q in rim] + [top + n * high * 1.25]
        f, k = [tuple(range(m))[::-1]], [tones[i] * 0.4]
        for g in range(m):
            h = (g + 1) % m
            f += [(g, h, m + h, m + g), (m + g, m + h, 2 * m + h, 2 * m + g), (2 * m + g, 2 * m + h, 3 * m)]
            k += [tones[i] * 0.55, tones[i] * 1.22, tones[i] * (1.0 + 0.05 * math.sin(g * 2.1 + i))]
        v = np.array(v, F)
        out.append(Piece(part, (v if turn is None else v @ np.array(turn, F).T) + c, f, np.array(k)))
    return out


def orb(part, c, r, low, mid_, top, sides=12, rows=7, toward=(0.45, 0.1, 1)):
    """A pearl: its colour goes from the shade to the light."""
    v, f = [(0, 0, -1)], []
    for i in range(1, rows):
        q = math.pi * i / rows
        v += [(math.sin(q) * math.cos(k * math.tau / sides), math.sin(q) * math.sin(k * math.tau / sides), -math.cos(q)) for k in range(sides)]
    v.append((0, 0, 1))
    end = len(v) - 1
    for k in range(sides):
        j = (k + 1) % sides
        f += [(0, 1 + j, 1 + k), (end, end - sides + k, end - sides + j)]
        f += [(1 + i * sides + k, 1 + i * sides + j, 1 + (i + 1) * sides + j, 1 + (i + 1) * sides + k) for i in range(rows - 2)]
    v = np.array(v, F)
    t = np.array([unit(v[list(one)].mean(0)) @ unit(toward) for one in f], F)
    return Piece(part, v * r + vec(*c), f, np.where((t < 0.1)[:, None], mix(low, mid_, smooth(-0.9, 0.1, t)[:, None]), mix(mid_, top, smooth(0.1, 0.85, t)[:, None])))


def pieces_near(made, part):
    """The closest place on the flat pieces of a part."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    v, f = [], []
    for p in made:
        if p.part == part and not p.glow:
            f += [tuple(i + len(v) for i in one) for one in p.f]
            v += p.v.tolist()
    tree = BVHTree.FromPolygons(v, f)
    return lambda _part, p: [tuple(q) for q in tree.find_nearest(Vector([float(x) for x in p]))[:2]]


# --- hewn stone and beaten metal
class Rock:
    """A block cut from flat planes: an ellipsoid with half-axes `size` (square 1 = a box, 2 = round), turn = its axes as rows.
    group: only rocks of the same group are fitted to each other."""
    def __init__(self, part, c, size, seed, square=1.35, turn=None, tone=1.0, group="", look=None, glow=False, cuts=6):
        self.part, self.c, self.size, self.q = part, vec(*c), vec(*size), square
        self.turn = np.eye(3, dtype=F) if turn is None else np.array(turn, F)
        self.tone, self.group, self.look, self.glow, self.seed = tone, group, look, glow, seed
        rng = np.random.default_rng(seed)
        ways = [vec(*w) for w in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        ways += [vec(a, b, c_) * vec(*rng.uniform(0.75, 1.3, 3)) for a in (1, -1) for b in (1, -1) for c_ in (1, -1)]
        edges = [vec(a, b, 0) for a in (1, -1) for b in (1, -1)] + [vec(a, 0, b) for a in (1, -1) for b in (1, -1)] + [vec(0, a, b) for a in (1, -1) for b in (1, -1)]
        ways += [edges[i] * vec(*rng.uniform(0.7, 1.4, 3)) for i in rng.permutation(12)[:cuts]]
        self.planes = []
        for w in ways:
            n = unit(w / self.size + rng.uniform(-0.10, 0.10, 3).astype(F) / self.size.max())
            self.planes.append((n @ self.turn, self.reach(n @ self.turn) * rng.uniform(0.93, 1.0)))

    def reach(self, n):
        """How far the block goes along n."""
        return float((np.abs(self.turn @ n * self.size) ** self.q).sum() ** (1 / self.q))


def polytope(c, planes, big, weld=0.01, bevel=0.0):
    """What is left of a cube after cuts (normal, distance from c). Gives points, faces and which faces are bevels."""
    import bmesh
    from mathutils import Vector
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=2 * big)
    for n, far in planes:
        n = Vector([float(x) for x in n])
        cut = bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), dist=1e-6, plane_co=n * far, plane_no=n, clear_outer=True)
        edges = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if len(edges) > 2:
            bmesh.ops.edgeloop_fill(b, edges=edges)
        if not b.faces:
            break
    if b.faces:
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=weld)
        points = [p.co.copy() for p in b.verts]
        b.clear()
        for p in points:
            b.verts.new(p)
        hull = bmesh.ops.convex_hull(b, input=list(b.verts))
        loose = {g for k in ("geom_interior", "geom_unused") for g in hull[k] if isinstance(g, bmesh.types.BMVert)}
        bmesh.ops.delete(b, geom=list(loose), context="VERTS")
        bmesh.ops.dissolve_limit(b, angle_limit=math.radians(7), verts=b.verts, edges=b.edges)
    worn = set()
    if bevel and len(b.faces) > 3:
        mark = b.faces.layers.int.new("worn")
        made = bmesh.ops.bevel(b, geom=list(b.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        for one in made["faces"]:
            one[mark] = 1
        bmesh.ops.dissolve_degenerate(b, dist=0.0015, edges=list(b.edges))
        b.faces.index_update()
        worn = {one.index for one in b.faces if one[mark]}
    b.verts.index_update()
    v = np.array([p.co for p in b.verts], F).reshape(-1, 3) + c
    f = [tuple(p.index for p in one.verts) for one in b.faces]
    b.free()
    return v, f, np.array([i in worn for i in range(len(f))], bool)


def fit(rocks, gap=0.016):
    """Neighbours lean on each other: where two blocks would overlap, a plane with a narrow gap divides them."""
    for a in rocks:
        for b in rocks:
            if a is b or a.group != b.group:
                continue
            d = b.c - a.c
            m = (a.turn.T * a.size ** 2) @ a.turn + (b.turn.T * b.size ** 2) @ b.turn
            n = unit(np.linalg.solve(m, d))
            ra, rb, far = a.reach(n), b.reach(n), float(d @ n)
            if ra + rb > far - gap:
                a.planes.append((n, far * ra / (ra + rb) - gap / 2))


def hew(rocks, dark, pale, bevel=0.012, edge=1.22):
    """The blocks as pieces: planes that look up are pale, worn edges the palest."""
    out = []
    for r in rocks:
        v, f, worn = polytope(r.c, r.planes, float(r.size.max()) * 1.8, min(0.02, float(r.size.min()) * 0.22), min(bevel, float(r.size.min()) * 0.16))
        if len(f) < 4:
            print("LOST: a block of", r.part, r.seed)
            continue
        rng = np.random.default_rng(r.seed + 50)
        mid = np.array([v[list(one)].mean(0) for one in f], F)
        n = np.array([unit(np.cross(v[one[1]] - v[one[0]], v[one[2]] - v[one[0]])) for one in f], F)
        n = np.where((((mid - v.mean(0)) * n).sum(1) < 0)[:, None], -n, n)
        low, high = r.look if r.look else (dark, pale)
        c = shade(low, high, n, 0.66, 0.34, -0.75, 0.95) * r.tone * rng.uniform(0.91, 1.07, (len(f), 1))
        c = np.where(worn[:, None], mix(c, high * r.tone, 0.45) * edge, c)
        out.append(Piece(r.part, v, f, c, r.glow))
    return out


def moss(rock, at, wide, colour, seed, high=0.022, deep=0.10):
    """A cushion of moss that lies over the top of a block; at = (x, y) from its middle."""
    rng = np.random.default_rng(seed)
    planes = [(n, far + high * rng.uniform(0.6, 1.1)) for n, far in rock.planes]
    o = vec(at[0], at[1], 0)
    for i in range(8):
        a = (i + rng.uniform(-0.25, 0.25)) / 8 * math.tau
        n = unit((math.cos(a), math.sin(a), 0.25))
        planes.append((n, float(o @ n) + wide * rng.uniform(0.7, 1.15) + 0.25 * float(rock.reach(vec(0, 0, 1)))))
    planes.append((vec(0, 0, -1), -(rock.reach(vec(0, 0, 1)) - deep)))
    v, f, worn = polytope(rock.c, planes, float(rock.size.max()) * 2.0, 0.018, 0.014)
    if len(f) < 4:
        return []
    return [Piece(rock.part, v, f, colour * rng.uniform(0.82, 1.15, (len(f), 1)) * np.where(worn, 1.16, 1.0)[:, None])]


def fist_rocks(part, c, d, up, thumb, k, seed, look=None, group=""):
    """A clenched hand of blocks: d = where the knuckles go, up = the back of the hand, thumb = 1 when it is on the left of d."""
    d, a, u = frame(d, up)
    a = a if float(np.cross(u, d) @ a) > 0 else -a
    turn = np.array([d, a, u], F)
    at = lambda x, y, z: vec(*c) + (d * x + a * y + u * z) * k
    out = [Rock(part, at(0, 0, 0), vec(0.105, 0.118, 0.088) * k, seed, 1.25, turn, 0.96, group, look)]
    for i in range(4):
        y, s = (i - 1.5) * 0.058, 1 - 0.07 * abs(i - 1.4)
        out.append(Rock(part, at(0.118, y, 0.036), vec(0.052 * s, 0.0285, 0.052), seed + 3 * i + 1, 1.3, turn, 1.05, group, look, cuts=3))
        out.append(Rock(part, at(0.140 * s, y, -0.045), vec(0.040, 0.0275, 0.048), seed + 3 * i + 2, 1.3, turn, 1.0, group, look, cuts=3))
        out.append(Rock(part, at(0.070, y, -0.092), vec(0.050, 0.0265, 0.030), seed + 3 * i + 3, 1.3, turn, 0.86, group, look, cuts=3))
    w = unit(d * 0.75 - a * thumb * 0.55)
    out.append(Rock(part, at(0.010, thumb * 0.135, -0.010), vec(0.070, 0.036, 0.042) * k, seed + 20, 1.3, turn, 1.0, group, look, cuts=3))
    out.append(Rock(part, at(0.105, thumb * 0.112, -0.050) + d * 0.045 * k, vec(0.056, 0.032, 0.034) * k, seed + 21, 1.3, frame(w, u), 1.08, group, look, cuts=3))
    for r in out[1:13]:
        r.__init__(part, r.c, r.size * k, r.seed, 1.3, turn, r.tone, group, look, cuts=3)
    return out
