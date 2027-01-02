"""Heroes of clean planes: blender -b --factory-startup -P tools/blender/make_planes.py -- glimra
The soft forms of <id>_sculpt.py cut into few big flat faces, one skin on a skeleton, colours on the faces, no textures.
Makes assets/models/heroes/<id>.glb. ROUGH=1.6 in the environment is enough for the forms."""
import importlib
import math
import multiprocessing
import os
import pickle
import sys
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculpt import F

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/models/heroes")
START = time.time()


def say(*words):
    print("%5.0f s" % (time.time() - START), *words, flush=True)


def work(i):
    return SHAPES[i][0].mesh()


def select(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]


def thing(name, v, f):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.asarray(v).tolist(), [], f if isinstance(f, list) else f.tolist())
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    return o


def turn_out(mesh):
    """Every closed piece looks outwards."""
    b = bmesh.new()
    b.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(mesh)
    b.free()


def cut_planes(shape, made, keep, mirrored, hidden, flat):
    """The heavy mesh of a shape as few flat faces: points and faces."""
    o = thing(shape.name, *made)
    turn_out(o.data)
    b = bmesh.new()
    b.from_mesh(o.data)
    if mirrored:  # one half is enough, the other one is its reflection
        bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True)
        for v in b.verts:
            if abs(v.co.y) < 1e-5:
                v.co.y = 0
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(o.data)
    count = len(b.faces)
    b.free()
    select(o)
    soft = o.modifiers.new("soft", "SMOOTH")
    soft.factor, soft.iterations = 0.5, 3
    if mirrored:  # the cut edge stays where it is
        group = o.vertex_groups.new(name="free")
        group.add([v.index for v in o.data.vertices if v.co.y > 1e-5], 1.0, "REPLACE")
        soft.vertex_group = "free"
    bpy.ops.object.modifier_apply(modifier="soft")
    d = o.modifiers.new("light", "DECIMATE")
    d.ratio = min(1, keep / (2 if mirrored else 1) / count)
    bpy.ops.object.modifier_apply(modifier="light")
    b = bmesh.new()
    b.from_mesh(o.data)
    if mirrored:
        for v in b.verts:
            if abs(v.co.y) < 0.0012:
                v.co.y = 0
        bmesh.ops.mirror(b, geom=list(b.verts) + list(b.edges) + list(b.faces), axis="Y", merge_dist=1e-5)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    gone = hidden(shape.name, np.array([f.calc_center_median() for f in b.faces], F))
    bmesh.ops.delete(b, geom=[f for f, g in zip(list(b.faces), gone) if g], context="FACES")
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(flat), verts=b.verts, edges=b.edges)
    b.verts.index_update()
    v, f = np.array([q.co for q in b.verts], F), [tuple(q.index for q in face.verts) for face in b.faces]
    f = list({tuple(sorted(one)): one for one in f}.values())  # two sides of a thin flap may have become the same face
    b.free()
    bpy.data.objects.remove(o)
    return v, f


def planes(hero):
    global SHAPES
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G = importlib.import_module(hero + "_planes")
    SHAPES, made, last, gems = G.parts()
    keep_at, old = os.environ.get("KEEP"), {}  # a file with the heavy forms; FRESH=skin,coat sculpts only those again
    if keep_at and os.path.exists(keep_at):
        with open(keep_at, "rb") as file:
            old = pickle.load(file)
    fresh = [i for i, s in enumerate(SHAPES) if s[0].name not in old or s[0].name in os.environ.get("FRESH", "").split(",")]
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        old.update(zip([SHAPES[i][0].name for i in fresh], pool.map(work, fresh, 1)))
    heavy = [old[s[0].name] for s in SHAPES]
    if keep_at:
        with open(keep_at, "wb") as file:
            pickle.dump(old, file)
    say("sculpted")
    pieces = []
    for (shape, keep, mirrored), one in zip(SHAPES, heavy):
        v, f = cut_planes(shape, one, keep, mirrored, G.unseen, float(os.environ.get("FLAT", 9)))
        pieces.append((shape.name, v, f, None, False))
        say(shape.name, len(f), "faces")
    trees = {part: (BVHTree.FromPolygons(v.tolist(), f)) for part, v, f, _, _ in pieces}
    def near(part, p):
        place, normal, _, _ = trees[part].find_nearest(Vector(p.tolist()))
        return tuple(place), tuple(normal)
    for p in made + last(near):
        pieces.append((p.part, p.v, p.f, p.c, p.glow))
    solids = {}
    for part, v, f, _, _ in pieces:
        solids.setdefault(part, []).append((v, f))
    for one in gems:
        solids.setdefault("gem " + str(one[0]), []).append((one[1], one[2]))
    def cuts(held, hands):
        trees = [[BVHTree.FromPolygons(np.asarray(v).tolist(), [tuple(k) for k in f]) for part in names for v, f in solids[part]] for names in ((held,), hands)]
        return sum(len(a.overlap(b)) for a in trees[0] for b in trees[1])
    for held, hands in G.HELD.items():
        say("HELD:", held, "cuts into the hand in", cuts(held, hands), "places")
    for part, v, f, _, _ in [p for p in pieces if p[0] in getattr(G, "ICE", ())]:  # forms that are crystals too
        o = thing(part, v, f)
        n = np.array([p.normal for p in o.data.vertices], F)
        gems.append((G.weights(part, v), v, f, G.colour(part, v, n)))
        bpy.data.objects.remove(o)
    pieces = [p for p in pieces if p[0] not in getattr(G, "ICE", ())]
    # all in one mesh
    points, faces, colours, parts, glows, depth = [], [], [], [], [], []
    start = 0
    for part, v, f, c, glow in pieces:
        o = thing(part, v, f)
        if c is not None:
            turn_out(o.data)
        f = [tuple(p.vertices) for p in o.data.polygons]
        mid, n = np.array([p.center for p in o.data.polygons], F), np.array([p.normal for p in o.data.polygons], F)
        c = G.colour(part, mid, n).copy() if c is None else c * (1 if glow else (0.94 + 0.16 * np.clip(n[:, 2:3], -0.5, 1)))
        points.append(v)
        faces += [tuple(i + start for i in one) for one in f]
        colours.append(c)
        parts.append((part, start, start + len(v)))
        glows += [glow] * len(f)
        depth += [0.15 if part == "teeth" else 0.50] * len(f)
        start += len(v)
        bpy.data.objects.remove(o)
    points, colours, glows = np.vstack(points), np.vstack(colours), np.array(glows)
    whole = thing("skin", points, faces)
    mesh = whole.data
    assert len(mesh.polygons) == len(faces)
    for part, a, b in parts:  # one bad face would shift the normals of all others
        mine = [f for f in faces if a <= f[0] < b]
        seen = [tuple(sorted(f)) for f in mine]
        if len(set(seen)) < len(seen) or any(len(set(f)) < len(f) for f in mine):
            say("BROKEN:", part, "has the same face twice")
    # soft shadows where faces are close to each other, and every plane a little different
    tree = BVHTree.FromPolygons(points.tolist(), faces)
    rng = np.random.default_rng(3)
    ways = rng.normal(size=(28, 3))
    ways /= np.linalg.norm(ways, axis=1, keepdims=True)
    for i, p in enumerate(mesh.polygons):
        if glows[i]:
            continue
        n = np.array(p.normal)
        at = p.center + p.normal * 0.007  # bent panels lie a little over their middle
        hits = 0.0
        for w in ways + n * 1.02:
            hit = tree.ray_cast(at, Vector(w).normalized(), 0.16)
            if hit[0] is not None and hit[1].dot(Vector(w)) < 0:  # the front of something, not the panel itself
                hits += 1
        colours[i] *= (1 - depth[i] * hits / len(ways)) * rng.uniform(0.965, 1.035)
    say("shadows")
    layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    corner = np.repeat(np.arange(len(faces)), [len(f) for f in faces])
    layer.data.foreach_set("color", np.hstack([np.clip(colours, 0, 1)[corner], np.ones((len(corner), 1))]).astype(F).ravel())
    look = glows.astype(np.int32)
    names, dyed = ["paint", "glow"], getattr(G, "DYED", {})  # {part: material} of what the game paints in a colour of its own
    for part, a, b in parts:
        if part in dyed:
            if dyed[part] not in names:
                names.append(dyed[part])
            look[[i for i, f in enumerate(faces) if a <= f[0] < b]] = names.index(dyed[part])
    for name in names:
        mesh.materials.append(bpy.data.materials.new(name))
    mesh.polygons.foreach_set("material_index", look)
    # bones and weights
    joints, parents = G.skeleton()
    size = getattr(G, "SIZE", 1.0)  # the whole hero a little bigger or smaller
    bones = bpy.data.armatures.new("bones")
    rig = bpy.data.objects.new("rig", bones)
    bpy.context.collection.objects.link(rig)
    select(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, at in joints.items():
        b = bones.edit_bones.new(bone)
        at = [q * size for q in at]
        b.head, b.tail = at, (at[0], at[1], at[2] + 0.1)
    for child, parent in parents.items():
        bones.edit_bones[child].parent = bones.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = {bone: whole.vertex_groups.new(name=bone) for bone in joints}
    for part, a, b in parts:
        for bone, w in G.weights(part, points[a:b]).items():
            for i, k in enumerate(np.broadcast_to(w, b - a).tolist()):
                if k > 0.004:
                    groups[bone].add([a + i], k, "REPLACE")
    look, made = bpy.data.materials.new("crystal"), []
    for bone, v, f, c in gems:
        o = thing("gem", v, f)
        turn_out(o.data)
        o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.hstack([c, np.ones((len(c), 1))]).astype(F).ravel())
        for name, w in (bone if isinstance(bone, dict) else {bone: 1.0}).items():
            group = o.vertex_groups.new(name=name)
            for i, k in enumerate(np.broadcast_to(w, len(v)).tolist()):
                if k > 0.004:
                    group.add([i], k, "REPLACE")
        o.data.materials.append(look)
        made.append(o)
    meshes = [whole]
    if made:
        select(*made)
        bpy.ops.object.join()
        meshes.append(bpy.context.object)
        meshes[1].name = "crystals"
    for o in meshes:
        for v in o.data.vertices if size != 1.0 else ():
            v.co *= size
        o.parent = rig
        o.modifiers.new("bones", "ARMATURE").object = rig
    select(*meshes, rig)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, hero + ".glb"), export_format="GLB", use_selection=True, export_animations=False)
    say("TRIANGLES", [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes], "BONES", len(joints))


for hero in sys.argv[sys.argv.index("--") + 1:]:
    planes(hero)
