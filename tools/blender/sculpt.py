"""Sculpting with distance fields: soft solids melt into one another, so a hero has one skin and no seams.
A Shape is a list of operations; mesh() walks its surface on a fine grid (surface nets). Then finish() makes the
light model for the game out of the heavy one and bakes the details into textures. Forward is +X, left +Y, up +Z."""
import math
import os
import numpy as np
import bpy
from mathutils import Vector

F = np.float32
ROUGH = float(os.environ.get("ROUGH", 1))  # above 1: a quick look


def vec(*v):
    return np.array(v, F)


def unit(v):
    v = np.asarray(v, F)
    return v / max(1e-9, float(np.linalg.norm(v)))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)


def noise(p, size, seed=0):
    """Soft value noise from -1 to 1."""
    q = p / size + seed * 17.31
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[:, 0] + dx) * 374761393 + (i[:, 1] + dy) * 668265263 + (i[:, 2] + dz) * 2147483647 + seed * 1274126177
                h = (h ^ (h >> 13)) * 1274126177 & 0x7FFFFFFF
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * ((h ^ (h >> 16)) % 65536 / 32767.5 - 1)
    return out.astype(F)


def spline(points, steps=6):
    """Catmull-Rom through points of any size."""
    p = np.array(points, F)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.array(out + [p[-2]], F)


# --- solids: each gives (function of points, low corner, high corner)
def ball(c, r, turn=None):
    """An ellipsoid; turn = three axes as rows."""
    c, r = vec(*c), (vec(r, r, r) if isinstance(r, (int, float)) else vec(*r))
    m = None if turn is None else np.array(turn, F)
    def f(p):
        q = p - c
        if m is not None:
            q = q @ m.T
        a = np.sqrt(((q / r) ** 2).sum(1)) + 1e-9
        b = np.sqrt(((q / (r * r)) ** 2).sum(1)) + 1e-9
        return a * (a - 1) / b
    big = r if m is None else np.full(3, r.max(), F)
    return f, c - big, c + big


def tube(points, steps=6, flat=1.0, side=None):
    """Along [(x, y, z, radius)...]; flat and side make it thinner that way."""
    p = spline(points, steps) if steps > 1 and len(points) > 2 else np.array(points, F)
    n = None if side is None else unit(side)
    def f(q):
        best = np.full(len(q), 9, F)
        lo, hi = q.min(0), q.max(0)
        for a, b in zip(p[:-1], p[1:]):
            e = 0.13 + max(a[3], b[3])
            if np.any(np.maximum(a[:3], b[:3]) + e < lo) or np.any(np.minimum(a[:3], b[:3]) - e > hi):
                continue
            d = b[:3] - a[:3]
            t = np.clip((q - a[:3]) @ d / max(1e-12, float(d @ d)), 0, 1)
            v = q - a[:3] - t[:, None] * d
            r = a[3] + (b[3] - a[3]) * t
            if n is not None:
                v = v + np.outer(v @ n * (1 / flat - 1), n)
                k = np.sqrt((v * v).sum(1)) - r
                best = np.minimum(best, k * (flat if flat < 1 else 1))
            else:
                best = np.minimum(best, np.sqrt((v * v).sum(1)) - r)
        return best
    r = p[:, 3].max()
    return f, p[:, :3].min(0) - r, p[:, :3].max(0) + r


def box(c, size, turn=None, soft=0.01):
    c, s = vec(*c), vec(*size) - soft
    m = np.eye(3, dtype=F) if turn is None else np.array(turn, F)
    def f(p):
        q = np.abs((p - c) @ m.T) - s
        return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - soft
    r = np.full(3, float(np.linalg.norm(size)), F)
    return f, c - r, c + r


def loft(rows, more=0.0):
    """Ellipses stacked along z: (z, rx, ry, middle x). Open at both ends."""
    t = spline(rows, 8)
    t = t[np.argsort(t[:, 0])]
    def f(p):
        rx, ry, cx = (np.interp(p[:, 2], t[:, 0], t[:, i]).astype(F) + e for i, e in ((1, more), (2, more), (3, 0)))
        x, y = p[:, 0] - cx, p[:, 1]
        a = np.sqrt((x / rx) ** 2 + (y / ry) ** 2) + 1e-9
        b = np.sqrt((x / rx ** 2) ** 2 + (y / ry ** 2) ** 2) + 1e-9
        return np.maximum(a * (a - 1) / b, np.maximum(t[0, 0] - p[:, 2], p[:, 2] - t[-1, 0]))
    return f, vec(-t[:, 1].max() - 0.1, -t[:, 2].max() - more, t[0, 0]), vec(t[:, 1].max() + 0.1, t[:, 2].max() + more, t[-1, 0])


def frame(d, n):
    """Axes (along, across, normal) as rows."""
    d = unit(d)
    n = np.asarray(n, F)
    n = unit(n - d * float(n @ d))
    return np.array([d, np.cross(n, d), n], F)


class Shape:
    def __init__(self, name, paint=None, bones=None, step=0.005, light=0.1):
        """paint(points, normals, bend) -> colour, roughness, metal, glow; bones(points) -> {bone: weight};
        light = part of the triangles that stays in the game."""
        self.name, self.paint, self.bones, self.step, self.light = name, paint, bones, step * ROUGH, light
        self.ops = []
        self.extra = []

    def add(self, solid, k=0.0):
        self.ops.append(("add", *solid, k))
        return self

    def cut(self, solid, k=0.0):
        self.ops.append(("cut", *solid, k))
        return self

    def push(self, f, low, high):
        """Moves the surface in by f(points) inside a box."""
        self.ops.append(("push", f, vec(*low), vec(*high), 0.0))
        return self

    def __call__(self, p, pad=0.0):
        if len(p) > 9000:  # neighbours together: far solids are skipped
            key = np.floor(p / 0.05).astype(np.int64) @ np.array([1000003, 1009, 1])
            order = np.argsort(key, kind="stable")
            out = np.empty(len(p), F)
            for i in range(0, len(p), 4096):
                j = order[i:i + 4096]
                out[j] = self(p[j], pad)
            return out
        box_low, box_high = p.min(0), p.max(0)
        d = np.full(len(p), 1, F)
        reach = max(o[4] for o in self.ops)  # a later soft join still feels the earlier solids
        for what, f, low, high, k in self.ops:
            e = pad + reach + 0.02
            if np.any(box_high < low - e) or np.any(box_low > high + e):
                continue
            m = np.all((p > low - e) & (p < high + e), axis=1)
            if not m.any():
                continue
            o = d[m]
            v = f(p[m]).astype(F)
            if what == "push":
                o = o + np.where(np.abs(o) < 0.08, v, 0)
            else:
                if what == "cut":
                    o, v = -o, v
                h = np.maximum(k - np.abs(o - v), 0) / k if k else 0
                o = np.minimum(o, v) - h * h * k / 4
                if what == "cut":  # max(a, -b) = -min(-a, b)
                    o = -o
            d[m] = o
        return d

    def front(self, y, z, way=(1, 0, 0), start=0.5, far=0.6):
        """Where a ray from the front meets the surface, for lists of y and z."""
        y, z = np.broadcast_arrays(np.atleast_1d(np.asarray(y, F)), np.atleast_1d(np.asarray(z, F)))
        x = np.full(len(y), start, F)
        for _ in range(60):
            d = self(np.stack([x, y, z], 1), 0.6)
            x = x - np.clip(d, -0.02, 0.05) * 0.8
            x = np.maximum(x, start - far)
        return x

    def mesh(self):
        if self.extra and not self.ops:
            return None
        s = self.step
        low = np.min([o[1 + 1] for o in self.ops if o[0] == "add"], 0) - 4 * s - 0.01
        high = np.max([o[1 + 2] for o in self.ops if o[0] == "add"], 0) + 4 * s + 0.01
        n = np.ceil((high - low) / s).astype(int) + 1
        size = 16
        big = s * size * math.sqrt(3) / 2
        D = np.full(n, 1, F)
        b = [np.arange(0, n[i], size) for i in range(3)]
        blocks = np.stack(np.meshgrid(*b, indexing="ij"), -1).reshape(-1, 3)
        mid = self((low + (blocks + size / 2) * s).astype(F), big)
        for (i, j, k), v in zip(blocks, mid):
            view = D[i:i + size, j:j + size, k:k + size]
            if abs(v) > big * 2.2:
                view[:] = np.sign(v)
                continue
            g = np.stack(np.meshgrid(*[np.arange(a, a + l) for a, l in zip((i, j, k), view.shape)], indexing="ij"), -1).reshape(-1, 3)
            view[:] = self((low + g * s).astype(F)).reshape(view.shape)
        v, q = nets(D)
        v = (low + v * s).astype(F)
        g, _ = self.look(v)
        v = v - g * np.clip(self(v), -s, s)[:, None]
        return v, q

    def look(self, p, h=0.004):
        """Normals, and how much the surface bends: above 0 an edge, below 0 a crease."""
        e = np.eye(3, dtype=F) * h
        here = self(p)
        g, lap = np.zeros_like(p), -6 * here
        for i in range(3):
            a, b = self(p + e[i]), self(p - e[i])
            g[:, i] = a - b
            lap += a + b
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9), lap / h


def nets(D):
    """Surface nets: one point in every cell the surface goes through."""
    s = D < 0
    c = [slice(None, -1), slice(1, None)]
    count = sum(s[c[i], :, :][:, c[j], :][:, :, c[k]].astype(np.int8) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    cells = np.argwhere((count > 0) & (count < 8))
    number = np.full(count.shape, -1, np.int64)
    number[tuple(cells.T)] = np.arange(len(cells))
    total, hits = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for axis in range(3):
        for a in (0, 1):
            for b in (0, 1):
                o = np.array([a, b])
                p = np.insert(o, axis, 0)
                q = np.insert(o, axis, 1)
                u, v = D[tuple((cells + p).T)], D[tuple((cells + q).T)]
                m = (u < 0) != (v < 0)
                t = np.where(m, u / np.where(m, u - v, 1), 0)
                at = np.tile(p.astype(float), (len(cells), 1))
                at[:, axis] = t
                total[m] += at[m]
                hits[m] += 1
    points = cells + total / hits[:, None]
    quads = []
    for axis in range(3):
        a, b = [x for x in range(3) if x != axis]
        lo = [slice(None)] * 3
        hi = [slice(None)] * 3
        lo[axis], hi[axis] = slice(None, -1), slice(1, None)
        flip = s[tuple(lo)] != s[tuple(hi)]
        for side in (0, 1):
            e = np.argwhere(flip & (s[tuple(lo)] == bool(side)))
            e = e[(e[:, a] > 0) & (e[:, b] > 0) & (e[:, a] < D.shape[a] - 1) & (e[:, b] < D.shape[b] - 1)]
            ring = []
            for da, db in ((1, 1), (0, 1), (0, 0), (1, 0)):
                o = e.copy()
                o[:, a] -= da
                o[:, b] -= db
                ring.append(number[tuple(o.T)])
            r = np.stack(ring, 1)
            quads.append(r if (side == 1) == (axis != 1) else r[:, ::-1])
    return points, np.vstack(quads)


def sheet(f, nu, nv, thick):
    """Cloth f(u, v) -> points, both from 0 to 1. Gives points, faces, the (u, v) of each point and which side it is on."""
    v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(0, 1, nu), indexing="ij")
    u, v = u.ravel().astype(F), v.ravel().astype(F)
    p = f(u, v).astype(F)
    g = p.reshape(nv, nu, 3)
    n = np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0)).reshape(-1, 3)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    k = nu * nv
    points = np.vstack([p + n * thick / 2, p - n * thick / 2])
    i = np.arange(k).reshape(nv, nu)
    top = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    rim = np.concatenate([i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]])
    nxt = np.roll(rim, -1)
    faces = np.vstack([top, top[:, ::-1] + k, np.stack([rim, rim + k, nxt + k, nxt], 1)])
    return points, faces, np.stack([np.tile(u, 2), np.tile(v, 2)], 1), np.repeat([0, 1], k)


def line_distance(p, line):
    best = np.full(len(p), 9, F)
    line = np.array(line, F)
    for a, b in zip(line[:-1], line[1:]):
        d = b - a
        t = np.clip((p - a) @ d / max(1e-12, float(d @ d)), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - a - t[:, None] * d, axis=1))
    return best
