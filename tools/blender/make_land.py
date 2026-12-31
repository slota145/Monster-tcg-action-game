"""Builds the plants, stones and things of the Valley of Whispers: assets/models/land.glb, one object per thing.
Usage: blender -b --factory-startup -P tools/blender/make_land.py
Everything stands on z = 0 in the middle; src/land/land_view.gd takes the meshes by name."""
import math, os, random
import bpy
from mathutils import Vector, noise

random.seed(21)
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "models", "land.glb")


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


BARK = material("bark", (0.13, 0.07, 0.09)); PINE = material("pine", (0.03, 0.21, 0.20)); PINE2 = material("pine2", (0.05, 0.30, 0.25))
PLUM = material("plum", (0.27, 0.09, 0.33)); PLUM2 = material("plum2", (0.42, 0.13, 0.40))
COAL = material("coal", (0.035, 0.028, 0.045)); EMBER = material("ember", (1.0, 0.22, 0.05), 3.0)
STONE = material("stone", (0.22, 0.20, 0.33)); STONE2 = material("stone2", (0.30, 0.27, 0.42)); MOSS = material("moss", (0.07, 0.28, 0.20))
GRASS = material("grass", (0.08, 0.36, 0.27)); REED = material("reed", (0.20, 0.33, 0.16)); BROWN = material("brown", (0.24, 0.11, 0.06))
STEM = material("stem", (0.65, 0.56, 0.52)); CAP = material("cap", (0.10, 0.45, 0.52), 0.35); PETAL = material("petal", (0.95, 0.72, 0.35), 0.9)
LAMP = material("lamp", (1.0, 0.50, 0.13), 4.0); WOOD = material("wood", (0.16, 0.08, 0.06)); HIDE = material("hide", (0.13, 0.12, 0.24)); BONE = material("bone", (0.62, 0.54, 0.44))
parts = {}


def finish(o, mats, part):
    for m in mats if isinstance(mats, (list, tuple)) else [mats]:
        o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = False
    parts.setdefault(part, []).append(o)
    return o


def lump(part, at, size, mats, detail=1, rough=0.2, top=None, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1, location=at, rotation=turn)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    shift = Vector((random.uniform(-50, 50), random.uniform(-50, 50), 0))
    for v in o.data.vertices:
        v.co *= 1 + rough * noise.noise(v.co * 0.9 + shift) * 1.8
    finish(o, mats, part)
    if top is not None:
        for p in o.data.polygons:
            if p.normal.z > top:
                p.material_index = 1
    return o


def cone(part, at, r1, r2, h, mats, sides=6, turn=(0, 0, 0)):
    """`at` = middle of the bottom before turning."""
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r1, radius2=r2, depth=h, location=(0, 0, h / 2))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True)
    o.rotation_euler = turn
    o.location = at
    return finish(o, mats, part)


# pointed tree in four uneven skirts
cone("pine", (0, 0, 0), 0.28, 0.16, 1.2, BARK)
for i, (z, r, h) in enumerate(((0.8, 1.45, 1.6), (1.7, 1.2, 1.5), (2.6, 0.9, 1.35), (3.45, 0.58, 1.3))):
    cone("pine", (random.uniform(-.08, .08), random.uniform(-.08, .08), z), r, 0.06, h, PINE if i % 2 else PINE2, 7, (random.uniform(-.06, .06), random.uniform(-.06, .06), i * 0.7))
# round violet tree
cone("plum", (0, 0, 0), 0.3, 0.17, 1.9, BARK, 6, (0.05, 0.07, 0))
cone("plum", (0.1, 0, 1.2), 0.13, 0.06, 1.1, BARK, 5, (0, 0.9, 0.6))
for at, s in (((0, 0, 2.7), 1.25), ((0.8, 0.45, 2.3), 0.8), ((-0.7, 0.5, 2.4), 0.85), ((-0.1, -0.85, 2.2), 0.75), ((0.15, 0.1, 3.5), 0.75)):
    lump("plum", at, (s, s, s * 0.8), [PLUM, PLUM2], 1, 0.22, 0.35)
# burnt tree with embers
cone("burnt", (0, 0, 0), 0.34, 0.13, 2.7, COAL, 6, (0.06, -0.05, 0))
for z, a, l, up in ((1.1, 0.4, 1.3, 1.0), (1.6, 2.4, 1.5, 0.8), (2.0, 4.3, 1.1, 0.7), (2.5, 1.2, 1.2, 0.35), (2.5, 3.6, 1.0, 0.45)):
    cone("burnt", (0, 0, z), 0.11, 0.015, l, COAL, 5, (0, up, a))
for z, a in ((0.4, 0.3), (0.9, 2.2), (1.4, 4.4)):
    lump("burnt", (math.cos(a) * 0.23, math.sin(a) * 0.23, z), (0.07, 0.07, 0.2), EMBER, 1, 0)
# stones; radius 1, land_view scales them
lump("rock_a", (0, 0, 0.55), (1.0, 0.95, 1.15), [STONE, MOSS], 2, 0.26, 0.62)
lump("rock_a", (0.72, 0.42, 0.2), (0.45, 0.42, 0.5), [STONE2, MOSS], 1, 0.25, 0.7)
lump("rock_a", (-0.6, 0.6, 0.15), (0.38, 0.4, 0.4), [STONE2, MOSS], 1, 0.25, 0.7)
for x, y, r, h, t in ((0, 0, 0.62, 2.5, 0.1), (0.55, 0.3, 0.45, 1.6, -0.2), (-0.5, 0.35, 0.42, 1.9, 0.25), (0.05, -0.6, 0.4, 1.2, 0.15)):
    cone("rock_b", (x, y, 0), r, r * 0.45, h, STONE if x else STONE2, 5, (t, -t * 0.7, x * 5))
# mushrooms, grass, reeds, flowers
for x, y, s in ((0, 0, 1), (0.35, 0.2, 0.6), (-0.25, 0.3, 0.45)):
    cone("mushroom", (x, y, 0), 0.08 * s, 0.06 * s, 0.6 * s, STEM, 5)
    cone("mushroom", (x, y, 0.5 * s), 0.34 * s, 0.05 * s, 0.26 * s, CAP, 8)
for i in range(6):
    a = i * 1.1
    cone("grass", (math.cos(a) * 0.14, math.sin(a) * 0.14, 0), 0.055, 0.0, random.uniform(0.35, 0.65), GRASS, 3, (math.sin(a) * -0.35, math.cos(a) * 0.35, a))
for i in range(5):
    a = i * 2.4; r = 0.09 * i; h = random.uniform(1.0, 1.7)
    cone("reed", (math.cos(a) * r, math.sin(a) * r, 0), 0.035, 0.02, h, REED, 4, (0.05 * i - 0.1, 0.06, 0))
    if i % 2 == 0:
        cone("reed", (math.cos(a) * r + 0.06 * h, math.sin(a) * r - (0.05 * i - 0.1) * h, h - 0.1), 0.06, 0.05, 0.32, BROWN, 5)
cone("flower", (0, 0, 0), 0.025, 0.02, 0.45, GRASS, 4)
for i in range(5):
    lump("flower", (math.cos(i * 1.257) * 0.1, math.sin(i * 1.257) * 0.1, 0.46), (0.09, 0.09, 0.04), PETAL, 1, 0)
# old lamp post, bent
cone("lamp", (0, 0, 0), 0.42, 0.34, 0.35, STONE2, 7)
cone("lamp", (0, 0, 0.3), 0.13, 0.08, 2.6, WOOD, 6, (0.05, 0.03, 0))
cone("lamp", (0.05, -0.1, 2.75), 0.06, 0.04, 0.9, WOOD, 5, (0, 1.35, 0))
cone("lamp", (0.8, -0.1, 2.3), 0.25, 0.25, 0.08, WOOD, 6)
cone("lamp", (0.8, -0.1, 2.78), 0.32, 0.02, 0.25, WOOD, 6)
cone("lamp_light", (0.8, -0.1, 2.36), 0.17, 0.21, 0.42, LAMP, 6)
# the foot of the colossus with a rope ladder (radius 2.4); the leg goes up out of the picture
for (x0, z0, r0), (x1, z1, r1) in zip(((0, 0, 2.45), (0, 1.2, 1.9), (-0.25, 4.0, 1.55)), ((0, 1.2, 1.9), (-0.25, 4.0, 1.55), (-0.5, 9.0, 1.7))):
    cone("foot", (x0, 0, z0), r0, r1, z1 - z0, HIDE, 9)
for a in (-0.75, 0, 0.75):
    lump("foot", (math.sin(a) * 2.1, -math.cos(a) * 2.0, 0.45), (0.62, 0.72, 0.6), BONE, 1, 0.12)
for a in range(9):
    lump("foot", (math.cos(a * 0.7) * 1.7, math.sin(a * 0.7) * 1.7, 1.3 + (a % 3) * 0.9), (0.5, 0.5, 0.4), [HIDE, MOSS], 1, 0.25, 0.3)
for x in (-0.35, 0.35):
    cone("foot", (x, -2.35, 0.1), 0.05, 0.05, 8, WOOD, 5, (-0.09, 0, 0))
for i in range(16):
    cone("foot", (-0.42, -2.36 + i * 0.045, 0.4 + i * 0.48), 0.055, 0.055, 0.84, BROWN, 5, (0, math.pi / 2, 0))

for name, objects in parts.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objects) > 1:
        bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True)
print("TRIANGLES", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects})
