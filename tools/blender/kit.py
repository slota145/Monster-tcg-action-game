"""Building blocks for hero models: faceted solids painted with vertex colours, one object per moving part.
Forward is +X, left is +Y, up is +Z (Godot: +X, -Z, +Y). Colours are sRGB hex, used as they are by src/battle/hero_body.gd.
Two materials: "paint" (lit by the scene) and "glow" (shines by itself)."""
import math, random
import bmesh, bpy
from mathutils import Euler, Matrix, Vector

parts = {}
WARM, COLD = Vector((0.45, 0.35, 0.82)).normalized(), Vector((-0.75, -0.3, -0.25)).normalized()


def start(seed=3):
    random.seed(seed)
    parts.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name in ("paint", "glow"):
        bpy.data.materials.new(name).use_nodes = True


def rgb(color):
    return Vector([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def lit(color):
    """The colour for a glowing part that should look like `color` in the game (hero_body.gd makes glow stronger)."""
    c = rgb(color)
    return "#" + "".join("%02x" % round(255 * min(1, c[i] / k)) for i, k in enumerate((1.146, 1.086, 1.044)))


def shade(color, k):
    return "#" + "".join("%02x" % round(255 * min(1, c * k)) for c in rgb(color))


def grow(part, around, k, first=0):
    """Makes everything in the part (from object number `first`) bigger around a point; k = number or one for each axis."""
    k = (k, k, k) if isinstance(k, (int, float)) else k
    for o in parts[part][first:]:
        for v in o.data.vertices:
            v.co = Vector([around[i] + (v.co[i] - around[i]) * k[i] for i in range(3)])


def lean(part, around, angle, first=0):
    """Turns everything in the part around the Y axis: a positive angle puts the front up."""
    m = Matrix.Rotation(-angle, 3, "Y")
    for o in parts[part][first:]:
        for v in o.data.vertices:
            v.co = m @ (v.co - Vector(around)) + Vector(around)


def solid(part, verts, faces, color, top=None, glow=False, jitter=0.07, colors=None, moss=None, facets=False):
    """Adds a mesh. `color` at the bottom goes to `top` at the top; `colors` = one for each vertex instead.
    moss = (colour, how steep[, (x, y, z), radius]): faces looking up (near a point) get this colour; facets = a glowing solid keeps a hint of its faces.
    A little warm light from the front and violet from behind is painted in, like on the cards."""
    mesh = bpy.data.meshes.new(part)
    mesh.from_pydata([Vector(v) for v in verts], [], faces)
    assert not mesh.validate(), part + ": two faces on the same points spoil the normals of the whole part"
    mesh.update()
    low, high = min(v.co.z for v in mesh.vertices), max(v.co.z for v in mesh.vertices)
    a, b = rgb(color) if color else None, rgb(top or color) if color else None
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for p in mesh.polygons:
        k = 1 + random.uniform(-jitter, jitter)
        green = moss and p.normal.z > moss[1] and (len(moss) < 4 or (p.center - Vector(moss[2])).length < moss[3] * random.uniform(0.8, 1.2))
        warm, cold = max(0, p.normal.dot(WARM)), max(0, p.normal.dot(COLD))
        for i in p.loop_indices:
            n = mesh.loops[i].vertex_index
            c = rgb(colors[n]) if colors else a.lerp(b, (mesh.vertices[n].co.z - low) / max(0.001, high - low))
            if green:
                c = rgb(moss[0])
            if glow and facets:
                c = c * (0.72 + 0.34 * max(0, p.normal.dot(WARM))) * k
            if not glow:
                c = c * (0.86 + 0.30 * warm) * k + Vector((0.030, 0.018, 0.0)) * warm + Vector((0.008, 0.006, 0.040)) * cold
            layer.data[i].color = (*[min(1, max(0, x)) for x in c], 1)
    o = bpy.data.objects.new(part, mesh)
    bpy.context.collection.objects.link(o)
    mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
    mesh.materials.append(bpy.data.materials["glow" if glow else "paint"])
    parts.setdefault(part, []).append(o)
    return o


def tube(part, points, color, top=None, sides=6, flat=1.0, glow=False, turn=0.0, colors=None, side=(0, 1, 0), facets=False, rough=0.0):
    """A bent solid through [(x, y, z, radius), ...]; flat = its thickness across, colors = one for each point."""
    verts, faces, paint = [], [], []
    for i, (x, y, z, r) in enumerate(points):
        d = (Vector(points[min(i + 1, len(points) - 1)][:3]) - Vector(points[max(i - 1, 0)][:3])).normalized()
        u = Vector(side) - d * d.dot(Vector(side))
        u.normalize()
        w = d.cross(u)
        for s in range(sides):
            t = s / sides * math.tau + turn
            verts.append(Vector((x, y, z)) + (u * math.cos(t) + w * math.sin(t) * flat) * r * (1 + random.uniform(-rough, rough)))
            paint.append(colors[i] if colors else None)
    n = len(points)
    for i in range(n - 1):
        for s in range(sides):
            e = (s + 1) % sides
            faces.append((i * sides + s, i * sides + e, (i + 1) * sides + e, (i + 1) * sides + s))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple(range((n - 1) * sides, n * sides)))
    return solid(part, verts, faces, color, top, glow, colors=paint if colors else None, facets=facets)


def lump(part, at, size, color, top=None, detail=2, rough=0.06, glow=False, shape=None):
    """A chipped ball; shape(v) may move its points (given from -1 to 1)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1)
    o = bpy.context.object
    verts = []
    for v in o.data.vertices:
        p = v.co * (1 + random.uniform(-rough, rough))
        if shape:
            p = Vector(shape(p))
        verts.append([at[i] + p[i] * size[i] for i in range(3)])
    faces = [tuple(p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
    return solid(part, verts, faces, color, top, glow)


def stone(part, at, size, color, top=None, square=0.62, turn=(0, 0, 0), moss=None, detail=2, rough=0.05, glow=False):
    """A chipped boulder: between a ball (square = 1) and a box (square = 0)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1)
    o = bpy.context.object
    own, whole = Euler([random.uniform(0, 3) for _ in range(3)]), Euler(turn)
    verts = []
    for v in o.data.vertices:
        p = v.co.copy()
        p.rotate(own)
        p = Vector([math.copysign(abs(c) ** square, c) * size[i] * (1 + random.uniform(-rough, rough)) * 0.9 for i, c in enumerate(p)])
        p.rotate(whole)
        verts.append(p + Vector(at))
    faces = [tuple(p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
    return solid(part, verts, faces, color, top, glow, moss=moss)


def chunk(part, at, size, color, top=None, turn=(0, 0, 0), cut=0.34, wide=1.0, moss=None, rough=0.07):
    """A hewn block: six big planes with broken corners; wide = how much bigger the bottom is than the top."""
    b = bmesh.new()
    whole = Euler(turn)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                for axis in range(3):
                    p = Vector((x, y, z))
                    p[axis] *= 1 - 2 * cut * random.uniform(0.6, 1.25)
                    k = wide if z < 0 else 1.0
                    p = Vector((p.x * k * size[0], p.y * k * size[1], p.z * size[2])) * (1 + random.uniform(-rough, rough))
                    p.rotate(whole)
                    b.verts.new(p + Vector(at))
    hull = bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.delete(b, geom=[v for v in hull["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.dissolve_limit(b, angle_limit=0.16, verts=b.verts, edges=b.edges)
    b.normal_update()
    b.verts.index_update()
    verts, faces = [v.co.copy() for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]
    b.free()
    return solid(part, verts, faces, color, top, moss=moss, jitter=0.05)


def plate(part, at, normal, size, high, color, top=None, sides=6, turn=0.0):
    """A bevelled tile lying on a surface."""
    n = Vector(normal).normalized()
    u = (Vector((0, 0, 1)) - n * n.z if abs(n.z) < 0.95 else Vector((1, 0, 0)) - n * n.x).normalized()
    w = n.cross(u)
    verts = []
    for k, h in ((1.0, -high), (0.98, high * 0.35), (0.7, high)):
        for i in range(sides):
            a = i / sides * math.tau + turn
            verts.append(Vector(at) + (u * math.cos(a) * size[0] + w * math.sin(a) * size[1]) * k + n * h)
    faces = [(r * sides + i, r * sides + (i + 1) % sides, (r + 1) * sides + (i + 1) % sides, (r + 1) * sides + i) for r in range(2) for i in range(sides)]
    return solid(part, verts, faces + [tuple(range(2 * sides, 3 * sides))], color, top)


def spike(part, root, way, tall, fat, color, top=None, sides=4, glow=False, flat=1.0, belly=0.3, facets=False, side=None, colors=None):
    """A sharp tip: fur, a claw or (with belly near 0.75) a crystal."""
    d = Vector(way).normalized() * tall
    points = [(*(Vector(root) + d * t), fat * r) for t, r in ((0, 0.7), (belly, 1.0), (1.0, 0.03))]
    turn = random.uniform(0, 1) if side is None else 0.0
    side = side or ((0, 1, 0) if abs(d.y) < 0.8 * tall else (1, 0, 0))
    return tube(part, points, color, top, sides, flat, glow, turn=turn, side=side, facets=facets, colors=colors)


def sheet(part, rows, color, top=None, thick=0.025, inside=None):
    """Cloth: rows of points from top to bottom, all of one length; gets a thickness towards the axis of the body."""
    m, n = len(rows), len(rows[0])
    outer = [Vector(p) for row in rows for p in row]
    middle = [sum((Vector(p) for p in row), Vector()) / n for row in rows]
    inner = []
    for i, p in enumerate(outer):
        r, c = divmod(i, n)
        across = outer[r * n + min(c + 1, n - 1)] - outer[r * n + max(c - 1, 0)]
        down = outer[min(r + 1, m - 1) * n + c] - outer[max(r - 1, 0) * n + c]
        inner.append(p - down.cross(across).normalized() * thick)
    def quads(flip):
        out = []
        for r in range(m - 1):
            for c in range(n - 1):
                q = (r * n + c, (r + 1) * n + c, (r + 1) * n + c + 1, r * n + c + 1)
                out.append(tuple(reversed(q)) if flip else q)
        return out
    solid(part, outer, quads(False), color, top)
    solid(part, inner, quads(True), inside or color, None)
    rim = [(0, c) for c in range(n)] + [(r, n - 1) for r in range(1, m)] + [(m - 1, c) for c in range(n - 2, -1, -1)] + [(r, 0) for r in range(m - 2, 0, -1)]
    loop = [r * n + c for r, c in rim]
    k = len(loop)
    solid(part, [outer[i] for i in loop] + [inner[i] for i in loop], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], top or color)


def hand(part, at, out, fingers, skin="#2a2630", light="#4b4452"):
    """A palm with three thick fingers and a thumb; fingers = directions."""
    x, y, z = at
    lump(part, at, (0.072, 0.066, 0.06), skin, light, 1, 0.05)
    for i, (dx, dy, dz) in enumerate(fingers):
        k = 0.15 if i < 3 else 0.11
        tube(part, [(x + dx * 0.045, y + dy * 0.045, z + dz * 0.045, 0.040), (x + dx * k * 0.75, y + dy * k * 0.75, z + dz * k * 0.75 + out * 0.01, 0.036),
            (x + dx * k * 1.1, y + dy * k * 1.1, z + dz * k * 1.1 + out * 0.035, 0.018)], skin, light, 5, side=(0.3, 0.9, 0.2))


def skirt(z, rx, ry, a0, a1, n, x=0.0, wave=0.0, hem=(0,)):
    """One row of points around the body for sheet()."""
    row = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        k = 1 + (wave if i % 2 else -wave)
        row.append((x + math.cos(a) * rx * k, math.sin(a) * ry * k, z + hem[i % len(hem)]))
    return row


def finish(path, joints, parents):
    """One object for each part with its origin in the joint, saved as a glb."""
    done = {}
    for name, objects in parts.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objects:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        if len(objects) > 1:
            bpy.ops.object.join()
        o = bpy.context.object
        o.name = name
        bpy.context.scene.cursor.location = joints[name]
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        done[name] = o
    bpy.context.view_layer.update()
    for child, parent in parents.items():
        done[child].parent = done[parent]
        done[child].matrix_parent_inverse = done[parent].matrix_world.inverted()
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True)
    print("TRIANGLES", sum(len(p.vertices) - 2 for o in done.values() for p in o.data.polygons), "PARTS", len(done))
