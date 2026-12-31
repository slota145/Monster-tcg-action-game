"""Builds the colossus with the night market on its back: assets/models/colossus.glb.
Usage: blender -b --factory-startup -P tools/blender/make_colossus.py
Forward is +X, up is +Z (Godot: +X, +Y). The moving parts are separate objects with the origin at their joint;
src/world/colossus.gd turns them by name."""
import math, os, random
import bpy
from mathutils import Vector, noise

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "models", "colossus.glb")


def material(name, color, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.95
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    return m


HIDE = material("hide", (0.13, 0.12, 0.24))
BELLY = material("belly", (0.23, 0.17, 0.30))
MOSS = material("moss", (0.06, 0.24, 0.20))
GRASS = material("grass", (0.10, 0.36, 0.24))
BONE = material("bone", (0.62, 0.54, 0.44))
WOOD = material("wood", (0.20, 0.10, 0.06))
PLANK = material("plank", (0.34, 0.19, 0.10))
CREAM = material("cream", (0.75, 0.60, 0.40))
CLOTH = [material("red", (0.62, 0.08, 0.09)), material("teal", (0.03, 0.38, 0.40)),
         material("violet", (0.34, 0.10, 0.48)), material("orange", (0.75, 0.27, 0.04))]
LEAF = [material("leaf_a", (0.05, 0.26, 0.24)), material("leaf_b", (0.28, 0.10, 0.34))]
LAMP = material("lamp", (1.0, 0.50, 0.13), 4.0)
EYE = material("eye", (0.25, 0.95, 0.85), 5.0)

parts = {}


def finish(o, mats, part):
    if not isinstance(mats, (list, tuple)):
        mats = [mats]
    for m in mats:
        o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = False
    parts.setdefault(part, []).append(o)
    return o


def lump(part, at, size, mats, detail=2, rough=0.12, turn=(0, 0, 0), top=None):
    """A rough stone-like ball; faces looking up get the second material."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1, location=at, rotation=turn)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    shift = Vector((random.uniform(-50, 50), random.uniform(-50, 50), 0))
    for v in o.data.vertices:
        v.co *= 1 + rough * noise.noise(v.co * 0.45 + shift) * 1.6
    finish(o, mats, part)
    if top is not None:
        for p in o.data.polygons:
            if p.normal.z > top:
                p.material_index = 1
    return o


def limb(part, points, mats, sides=7):
    """A bent tube through [(x, y, z, radius), ...]."""
    verts, faces = [], []
    whole = Vector(points[-1][:3]) - Vector(points[0][:3])
    side = Vector((0, 1, 0)) if abs(whole.y) < 0.8 * whole.length else Vector((1, 0, 0))  # keeps the rings from twisting
    for i, (x, y, z, r) in enumerate(points):
        a = Vector(points[max(i - 1, 0)][:3])
        b = Vector(points[min(i + 1, len(points) - 1)][:3])
        d = (b - a).normalized()
        u = (side - d * side.dot(d)).normalized()
        w = d.cross(u)
        for s in range(sides):
            t = s / sides * math.tau
            k = r * random.uniform(0.93, 1.07)
            verts.append(Vector((x, y, z)) + (u * math.cos(t) + w * math.sin(t)) * k)
    for i in range(len(points) - 1):
        for s in range(sides):
            n = (s + 1) % sides
            faces.append((i * sides + s, i * sides + n, (i + 1) * sides + n, (i + 1) * sides + s))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple(range((len(points) - 1) * sides, len(points) * sides)))
    mesh = bpy.data.meshes.new(part)
    mesh.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(part, mesh)
    bpy.context.collection.objects.link(o)
    return finish(o, mats, part)


def box(part, at, size, mats, turn=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=(0, 0, turn))
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mats, part)


def cone(part, at, r1, r2, h, mats, sides=6, turn=0.0):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r1, radius2=r2, depth=h, location=at, rotation=(0, 0, turn))
    return finish(bpy.context.object, mats, part)


# --- body: a long hill of stone, flat on top
body = lump("body", (0, 0, 13), (11.5, 6.2, 4.6), [HIDE, MOSS, BELLY], 4, 0.10)
for v in body.data.vertices:
    if v.co.z > 2.7:
        v.co.z = 2.7 + (v.co.z - 2.7) * 0.18
body.data.update()
for p in body.data.polygons:
    if p.normal.z > 0.55:
        p.material_index = 1
    elif p.normal.z < -0.35:
        p.material_index = 2
TOP = 15.8
for i in range(16):  # stone plates along the sides
    a = i / 16 * math.tau
    lump("body", (math.cos(a) * 10.3, math.sin(a) * 5.4, 14.0 + random.uniform(-0.6, 0.5)),
         (random.uniform(1.3, 2.0), random.uniform(1.0, 1.4), random.uniform(1.0, 1.7)), [HIDE, GRASS], 1, 0.2, (0, 0, a), 0.6)

# --- six legs: hip and knee
for i, x in enumerate((7.0, 0.0, -7.0)):
    for side, y in (("l", 4.6), ("r", -4.6)):
        out = 1 if y > 0 else -1
        limb(f"leg_{i}{side}", [(x, y * 0.8, 13.2, 1.9), (x + 0.4, y + out * 1.3, 10.6, 2.0), (x + 0.5, y + out * 1.7, 7.4, 1.35)], [HIDE], 8)
        lump(f"leg_{i}{side}", (x + 0.7, y + out * 1.8, 7.6), (1.5, 1.4, 1.4), [HIDE, MOSS], 1, 0.15, top=0.6)
        limb(f"shin_{i}{side}", [(x + 0.5, y + out * 1.7, 7.4, 1.25), (x, y + out * 1.8, 3.6, 1.15), (x + 0.1, y + out * 1.8, 0.9, 1.7), (x + 0.2, y + out * 1.8, 0, 1.9)], [BELLY], 8)
        for t in (-0.9, 0.0, 0.9):
            lump(f"shin_{i}{side}", (x + 1.7, y + out * 1.8 + t, 0.4), (0.7, 0.45, 0.5), [BONE], 1, 0.1)

# --- neck, head, lantern antlers
limb("neck", [(9.0, 0, 13.6, 3.2), (12.0, 0, 14.6, 2.5), (14.6, 0, 16.6, 1.9), (16.4, 0, 18.6, 1.6)], [HIDE], 9)
for x, z in ((11.0, 16.6), (13.0, 17.4), (14.6, 18.6)):
    lump("neck", (x, 0, z), (1.0, 0.7, 0.8), [HIDE, MOSS], 1, 0.2, top=0.3)
lump("head", (18.2, 0, 19.0), (2.7, 1.75, 1.6), [HIDE, MOSS], 2, 0.10, (0, 0.12, 0), 0.75)
lump("head", (20.5, 0, 18.3), (1.6, 1.25, 1.0), [BELLY], 2, 0.08)
lump("head", (19.6, 0, 17.3), (1.8, 1.05, 0.5), [BONE], 1, 0.08)
for y in (1, -1):
    lump("head", (19.2, y * 1.45, 19.5), (0.42, 0.25, 0.32), [EYE], 1, 0)
    lump("head", (19.1, y * 1.4, 20.0), (0.9, 0.45, 0.3), [HIDE], 1, 0.1)
    limb("head", [(17.4, y * 1.0, 20.0, 0.5), (16.4, y * 2.6, 21.6, 0.4), (17.0, y * 3.9, 23.4, 0.3), (18.6, y * 4.3, 24.6, 0.2), (19.9, y * 3.9, 24.7, 0.1)], [BONE], 6)
    limb("head", [(16.5, y * 2.8, 21.9, 0.3), (15.0, y * 3.6, 23.2, 0.22), (14.6, y * 3.6, 24.6, 0.08)], [BONE], 5)
    limb("head", [(19.8, y * 3.9, 24.7, 0.04), (19.8, y * 3.9, 23.5, 0.04)], [WOOD], 4)
    cone("head", (19.8, y * 3.9, 23.15), 0.38, 0.28, 0.7, [LAMP], 6)
    cone("head", (19.8, y * 3.9, 23.65), 0.46, 0.08, 0.35, [WOOD], 6)

# --- tail
limb("tail", [(-9.5, 0, 13.6, 2.6), (-13.0, 0, 13.0, 1.7), (-16.5, 0, 11.4, 1.0), (-19.5, 0, 10.6, 0.4)], [HIDE], 8)
for x, z in ((-12, 14.8), (-14.4, 13.8), (-16.6, 12.4)):
    lump("tail", (x, 0, z), (0.9, 0.5, 0.7), [HIDE, MOSS], 1, 0.2, top=0.3)


# --- the market
def stall(x, y, turn, cloth, size=1.0):
    c, s = math.cos(turn), math.sin(turn)
    def at(px, py, pz):
        return (x + (px * c - py * s) * size, y + (px * s + py * c) * size, TOP + pz * size)
    box("market", at(0, 0, 0.35), (1.7 * size, 0.9 * size, 0.7 * size), [PLANK], turn)
    for px in (-0.95, 0.95):
        for py in (-0.65, 0.65):
            box("market", at(px, py, 0.95), (0.1 * size, 0.1 * size, 1.9 * size), [WOOD], turn)
    n = 6  # a striped roof
    for i in range(n):
        w = 2.4 / n
        px = -1.2 + w * (i + 0.5)
        m = cloth if i % 2 == 0 else CREAM
        v = [at(px - w / 2, -1.0, 1.75), at(px + w / 2, -1.0, 1.75), at(px + w / 2, 0, 2.35), at(px - w / 2, 0, 2.35), at(px + w / 2, 1.0, 1.75), at(px - w / 2, 1.0, 1.75)]
        mesh = bpy.data.meshes.new("roof")
        mesh.from_pydata(v, [], [(0, 1, 2, 3), (3, 2, 4, 5), (3, 2, 1, 0), (5, 4, 2, 3)])
        o = bpy.data.objects.new("roof", mesh)
        bpy.context.collection.objects.link(o)
        finish(o, m, "market")
    for px in (-0.5, 0.1, 0.55):
        lump("market", at(px, -0.1, 0.8), (0.17 * size,) * 3, [random.choice(CLOTH + [LAMP])], 1, 0)
    lump("market", at(0, -0.95, 1.5), (0.17 * size, 0.17 * size, 0.22 * size), [LAMP], 1, 0)


def tent(x, y, r, h, cloth):
    cone("market", (x, y, TOP + 0.6), r, r * 0.92, 1.3, [CREAM], 8)
    cone("market", (x, y, TOP + 1.2 + h / 2), r * 1.22, 0.06, h, [cloth], 8)
    box("market", (x, y - r * 0.93, TOP + 0.5), (0.7, 0.14, 1.0), [LAMP])
    limb("market", [(x, y, TOP + 1.1 + h, 0.05), (x, y, TOP + 1.9 + h, 0.05)], [WOOD], 4)
    box("market", (x - 0.35, y, TOP + 1.7 + h), (0.7, 0.05, 0.35), [cloth])


def tree(x, y, h, leaf):
    limb("market", [(x, y, TOP - 0.3, 0.3), (x + 0.15, y, TOP + h * 0.5, 0.2), (x, y, TOP + h, 0.12)], [WOOD], 5)
    for k in range(4):
        a = k * 2.1
        lump("market", (x + math.cos(a) * 0.8, y + math.sin(a) * 0.7, TOP + h + (k % 2) * 0.7), (1.2, 1.1, 0.8), [leaf], 1, 0.25)


tent(0.5, 1.6, 1.7, 2.8, CLOTH[2])
tent(-6.6, 0.6, 1.3, 2.0, CLOTH[0])
tent(5.9, 1.3, 1.2, 1.8, CLOTH[1])
stall(3.2, -2.3, 0.1, CLOTH[0])
stall(-0.4, -2.9, -0.05, CLOTH[1])
stall(-3.9, -2.3, -0.2, CLOTH[3])
stall(6.3, -1.6, 0.5, CLOTH[2], 0.85)
stall(-3.0, 2.4, 3.1, CLOTH[0], 0.9)
tree(-8.6, -0.8, 2.6, LEAF[1])
tree(-4.8, 3.0, 3.2, LEAF[0])
tree(3.4, 3.4, 3.0, LEAF[1])
tree(8.5, 0.2, 2.2, LEAF[0])
# strings of lamps between poles
poles = [(-7.8, -2.2), (-2.2, -3.6), (1.6, -3.7), (7.6, -2.6), (3.0, 0.2), (-3.2, 0.2)]
for x, y in poles:
    limb("market", [(x, y, TOP - 0.3, 0.09), (x, y, TOP + 3.3, 0.06)], [WOOD], 5)
for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (2, 4), (1, 5)):
    p, q = Vector((*poles[a], TOP + 3.2)), Vector((*poles[b], TOP + 3.2))
    n = max(4, round((q - p).length / 0.9))
    rope = [p.lerp(q, i / n) - Vector((0, 0, 0.75 * math.sin(i / n * math.pi))) for i in range(n + 1)]
    limb("market", [(*r, 0.02) for r in rope], [WOOD], 3)
    for r in rope[1:-1]:
        lump("market", r - Vector((0, 0, 0.14)), (0.11, 0.11, 0.14), [LAMP], 1, 0)
# hanging lamps and roots on the sides
for i in range(12):
    x = -8.5 + i * 1.55
    y = -5.9 * math.sqrt(max(0, 1 - (x / 12) ** 2))
    d = random.uniform(1.2, 3.0)
    limb("market", [(x, y, 14.6, 0.05), (x + 0.1, y - 0.25, 14.6 - d, 0.03)], [WOOD], 4)
    if i % 2:
        lump("market", (x + 0.1, y - 0.25, 14.4 - d), (0.22, 0.22, 0.28), [LAMP], 1, 0)

# --- one object per part, origin in the joint
JOINTS = {"body": (0, 0, 13), "market": (0, 0, 13), "neck": (9.0, 0, 13.6), "head": (16.4, 0, 18.4), "tail": (-9.5, 0, 13.6)}
for i, x in enumerate((7.0, 0.0, -7.0)):
    for side, out in (("l", 1), ("r", -1)):
        JOINTS[f"leg_{i}{side}"] = (x, out * 3.7, 13.0)
        JOINTS[f"shin_{i}{side}"] = (x + 0.5, out * 6.3, 7.4)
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
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.scene.cursor.location = JOINTS[name]
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    done[name] = o
bpy.context.view_layer.update()
PARENTS = {"head": "neck", "neck": "body", "tail": "body", "market": "body"}
PARENTS.update({n: n.replace("shin", "leg") for n in done if n.startswith("shin")})
for child, parent in PARENTS.items():
    done[child].parent = done[parent]
    done[child].matrix_parent_inverse = done[parent].matrix_world.inverted()
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True)
print("TRIANGLES", sum(len(p.vertices) - 2 for o in done.values() for p in o.data.polygons), {n: len(o.data.materials) for n, o in done.items()})
