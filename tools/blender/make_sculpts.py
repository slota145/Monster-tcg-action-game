"""Heroes sculpted with distance fields: blender -b --factory-startup -P tools/blender/make_sculpts.py -- glimra
Makes assets/models/heroes/<id>.glb (one skin on a skeleton, and the crystals) and its textures <id>_color, _normal, _orm
and _glow. The heavy sculpture is only used to bake them. ROUGH=2 SIZE=512 in the environment: a quick try."""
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
from sculpt import F

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/models/heroes")
SIZE = int(os.environ.get("SIZE", 2048))
START = time.time()


def say(*words):
    print("%5.0f s" % (time.time() - START), *words, flush=True)


def linear(c):
    c = np.clip(c, 0, 1)
    return np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def make(name, points, faces, layers):
    """Faces: an array of quads or a list; layers = {name: colours of the points}."""
    mesh = bpy.data.meshes.new(name)
    if isinstance(faces, list):
        mesh.from_pydata(points.tolist(), [], faces)
    else:
        mesh.vertices.add(len(points))
        mesh.vertices.foreach_set("co", points.astype(F).ravel())
        mesh.loops.add(faces.size)
        mesh.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
        mesh.polygons.add(len(faces))
        mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, faces.shape[1], dtype=np.int32))
        mesh.update(calc_edges=True)
        mesh.validate()
        mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    for layer, c in layers.items():
        made = mesh.color_attributes.new(layer, "FLOAT_COLOR", "POINT")
        made.data.foreach_set("color", np.hstack([c, np.ones((len(c), 1))]).astype(F).ravel())
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    return o


def outward(v, f):
    """Faces have to look out of the solid, or the baking finds nothing."""
    a, b, c, d = (v[f[:, i]].astype(np.float64) for i in range(4))
    size = (np.cross(b - a, c - a) * a).sum() + (np.cross(c - a, d - a) * a).sum()
    return f if size > 0 else f[:, ::-1]


def seams(mesh, sides=None):
    """Cuts a mesh of triangles into few big pieces by the way they look, for the texture."""
    n = len(mesh.polygons)
    normal = np.empty(n * 3, F)
    mesh.polygons.foreach_get("normal", normal)
    normal = normal.reshape(-1, 3)
    area = np.empty(n, F)
    mesh.polygons.foreach_get("area", area)
    edge = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("edge_index", edge)
    face = np.repeat(np.arange(n), [p.loop_total for p in mesh.polygons])
    order = np.argsort(edge, kind="stable")
    e, f = edge[order], face[order]
    same = np.flatnonzero(e[1:] == e[:-1])
    a, b, which = f[same], f[same + 1], e[same]
    soft = normal.copy()
    for _ in range(10):
        near = (soft[a] * soft[b]).sum(1) > 0.1
        more = soft * 1.0
        np.add.at(more, a[near], soft[b[near]])
        np.add.at(more, b[near], soft[a[near]])
        soft = more / (np.linalg.norm(more, axis=1, keepdims=True) + 1e-9)
    label = np.stack([soft[:, 0], -soft[:, 0], soft[:, 1], -soft[:, 1], soft[:, 2] * 0.8, -soft[:, 2] * 0.8]).argmax(0)
    if sides:
        label = sides(np.array([p.center for p in mesh.polygons], F), normal)
    facing = (soft[a] * soft[b]).sum(1) > 0.0  # the two sides of cloth never lie in one piece
    for _ in range(60):  # small pieces join the neighbour they touch most
        piece = np.arange(n)
        inside = (label[a] == label[b]) & facing
        while True:
            low = piece.copy()
            np.minimum.at(low, a[inside], piece[b[inside]])
            np.minimum.at(low, b[inside], piece[a[inside]])
            low = low[low]
            if (low == piece).all():
                break
            piece = low
        count, size = np.bincount(piece, minlength=n), np.bincount(piece, area, minlength=n)
        small = (count[piece] < 26) | (size[piece] < 0.004 * area.sum())
        votes = {}
        for x, y in np.vstack([np.stack([a, b], 1), np.stack([b, a], 1)])[np.tile(~inside & facing, 2)]:
            if small[x] and (size[piece[y]], piece[y]) > (size[piece[x]], piece[x]):
                one = votes.setdefault(piece[x], {})
                one[label[y]] = one.get(label[y], 0) + 1
        if not votes:
            break
        for old, one in votes.items():
            label[piece == old] = max(one, key=one.get)
    cut = np.zeros(len(mesh.edges), bool)
    cut[which[(label[a] != label[b]) | ~facing]] = True
    mesh.edges.foreach_set("use_seam", cut)
    return piece


def lay_flat(low, piece, room):
    """Every piece gets the same number of pixels for a centimetre, times `room`; what did not unwrap well is projected."""
    mesh = low.data
    k = len(mesh.polygons)
    uv = np.empty(len(mesh.loops) * 2, F)
    mesh.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(k, 3, 2)
    corner = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", corner)
    at = np.empty(len(mesh.vertices) * 3, F)
    mesh.vertices.foreach_get("co", at)
    p = at.reshape(-1, 3)[corner].reshape(k, 3, 3)
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) / 2
    area = np.linalg.norm(normal, axis=1)
    def sizes(w):
        a, b = w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]
        return (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2
    todo = [(np.flatnonzero(piece == i), True) for i in np.unique(piece)]
    done = projected = 0
    while todo:
        m, fresh = todo.pop()
        flat, real = sizes(uv[m]), area[m].sum() + 1e-12
        good = fresh and abs(flat.sum()) > 1e-9 and np.abs(flat).sum() < 1.03 * abs(flat.sum())
        if good:
            scale = np.sqrt(np.abs(flat) / np.abs(flat).sum() * real / (area[m] + 1e-12))  # no triangle blown up or squeezed away
            good = np.average(np.abs(np.log(scale + 1e-3)), weights=area[m]) < 0.5
        n = normal[m].sum(0)
        n = n / np.linalg.norm(n) if np.linalg.norm(n) > 1e-12 else np.array((1.0, 0.0, 0.0))
        if good:
            w = uv[m] * math.sqrt(real / np.abs(flat).sum())
        else:
            a = np.cross(n, (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0))
            a /= np.linalg.norm(a)
            w = np.stack([p[m] @ a, p[m] @ np.cross(n, a)], -1)
            projected += 1
        # what lies under something else goes to a piece of its own
        under = covered(w, normal[m] @ n / (area[m] + 1e-12)) if len(m) > 1 and real > 1e-8 else np.zeros(len(m), bool)
        if under.any() and not under.all():
            todo += [(m[part], False) for part in islands(corner.reshape(k, 3)[m], under)]
        keep = ~under if not under.all() else under
        uv[m[keep]] = w[keep] + (done % 97 * 3.0, done // 97 * 3.0)  # apart, so that the packing sees separate pieces
        done += 1
    mesh.uv_layers.active.data.foreach_set("uv", (uv * room).astype(F).ravel())
    return done, projected


def covered(w, facing):
    """Triangles of a flat piece that share their place with another one; of two, the one that looks away more."""
    mid = w.mean(1)
    under = np.zeros(len(w), bool)
    for j in range(len(w)):
        a, b, c = w[j]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-14:
            continue
        q = mid - a
        s = (q[:, 0] * (c[1] - a[1]) - q[:, 1] * (c[0] - a[0])) / d
        t = (q[:, 1] * (b[0] - a[0]) - q[:, 0] * (b[1] - a[1])) / d
        inside = (s > 0) & (t > 0) & (s + t < 1)
        inside[j] = False
        for i in np.flatnonzero(inside):
            if not under[i] and not under[j]:
                under[i if facing[i] <= facing[j] else j] = True
    return under


def islands(corners, chosen):
    """The chosen triangles in groups that hang together."""
    left = {int(i): set(map(int, corners[i])) for i in np.flatnonzero(chosen)}
    at = {}
    for i, points in left.items():
        for v in points:
            at.setdefault(v, []).append(i)
    while left:
        first = next(iter(left))
        group, wave = [first], [first]
        points = left.pop(first)
        while wave:
            for v in points:
                for i in at[v]:
                    if i in left:
                        wave.append(i)
            points = set()
            fresh = [i for i in dict.fromkeys(wave) if i in left]
            for i in fresh:
                points |= left.pop(i)
            group += fresh
            wave = fresh
        yield np.array(group)


def select(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]


def image(name, color):
    img = bpy.data.images.new(name, SIZE, SIZE, float_buffer=True, is_data=not color)
    img.generated_color = (0, 0, 0, 1)
    return img


def pixels(img):
    a = np.empty(SIZE * SIZE * 4, F)
    img.pixels.foreach_get(a)
    return a.reshape(SIZE, SIZE, 4)


def save(a, path, name, color):
    """Linear pixels into a png."""
    img = bpy.data.images.new(name, SIZE, SIZE, is_data=True)
    if color:
        a = np.where(a < 0.0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - 0.055)
    img.pixels.foreach_set(np.dstack([np.clip(a[:, :, :3], 0, 1), np.ones((SIZE, SIZE, 1))]).astype(F).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


def work(i):
    s = PARTS[i]
    if not s.ops:
        return None
    v, f = s.mesh()
    n, bend = s.look(v)
    return (v, f, *s.paint(v, n, bend))


def sculpt(hero):
    global PARTS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G = importlib.import_module(hero + "_sculpt")
    PARTS = G.all_parts()
    keep, old = os.environ.get("KEEP"), {}  # a file with the heavy parts; FRESH=hair,skin sculpts only those again
    if keep and os.path.exists(keep):
        with open(keep, "rb") as file:
            old = pickle.load(file)
    fresh = [i for i, s in enumerate(PARTS) if s.name not in old or s.name in os.environ.get("FRESH", "").split(",")]
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        old.update(zip([PARTS[i].name for i in fresh], pool.map(work, fresh, 1)))
    made = [old[s.name] for s in PARTS]
    if keep:
        with open(keep, "wb") as file:
            pickle.dump(old, file)
    say("sculpted")
    highs, lows, count = {}, {}, {}
    for s, one in zip(PARTS, made):
        pieces = ([one] if one else []) + s.extra
        objects = [make(s.name, v, outward(v, f), {"Col": linear(c), "Glow": linear(g), "Orm": np.stack([r * 0, r, m], 1)}) for v, f, c, r, m, g in pieces]
        select(*objects)
        if len(objects) > 1:
            bpy.ops.object.join()
        high = bpy.context.object
        low = high.copy()
        low.data = high.data.copy()
        bpy.context.collection.objects.link(low)
        select(low)
        d = low.modifiers.new("light", "DECIMATE")
        d.ratio = min(1, G.TRIANGLES[s.name] / sum(len(p.vertices) - 2 for p in high.data.polygons))
        bpy.ops.object.modifier_apply(modifier="light")
        gone = G.unseen(s.name, np.array([p.center for p in low.data.polygons], F))
        if gone.any():
            b = bmesh.new()
            b.from_mesh(low.data)
            bmesh.ops.delete(b, geom=[f for f, g in zip(list(b.faces), gone) if g], context="FACES")
            b.to_mesh(low.data)
            b.free()
        low.modifiers.new("three", "TRIANGULATE")
        bpy.ops.object.modifier_apply(modifier="three")
        low.data.validate()  # faces that fell on one another
        low.data.update()
        for layer in ("Col", "Glow", "Orm"):
            low.data.attributes.remove(low.data.attributes[layer])
        low.data.uv_layers.new(name="uv")
        piece = seams(low.data, G.SIDES.get(s.name))
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.0)
        bpy.ops.object.mode_set(mode="OBJECT")
        count[s.name] = lay_flat(low, piece, G.ROOM.get(s.name, 0.9))
        own = bpy.data.materials.new(s.name)
        own.use_nodes = True
        low.data.materials.clear()
        low.data.materials.append(own)
        highs[s.name], lows[s.name] = high, low
    say("pieces in the texture:", count)
    for high in highs.values():
        high.hide_render = True
    # pack all of them into one picture
    select(*lows.values())
    bpy.ops.object.join()
    whole = bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin=0.0035, margin_method="FRACTION", shape_method="AABB")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    lows = {o.data.materials[0].name: o for o in bpy.context.selected_objects}
    say("packed")
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 1
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 5
    pictures = {n: image(n, n in ("Col", "Glow")) for n in ("Col", "Glow", "Orm", "Normal", "Ao")}
    source = bpy.data.materials.new("source")
    source.use_nodes = True
    tree = source.node_tree
    tree.nodes.clear()
    attribute, emit, end = tree.nodes.new("ShaderNodeVertexColor"), tree.nodes.new("ShaderNodeEmission"), tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(attribute.outputs[0], emit.inputs[0])
    tree.links.new(emit.outputs[0], end.inputs[0])
    targets = []
    for low in lows.values():
        t = low.data.materials[0].node_tree
        node = t.nodes.new("ShaderNodeTexImage")
        t.nodes.active = node
        targets.append(node)
    for low in lows.values():
        low.hide_render = True
    for name, low in lows.items():
        high = highs[name]
        high.data.materials.clear()
        high.data.materials.append(source)
        high.hide_render = low.hide_render = False
        select(high, low)
        cage = 0.0027 if name in G.THIN else G.CAGE.get(name, 0.0065)
        for what in ("Col", "Glow", "Orm", "Normal"):
            for node in targets:
                node.image = pictures[what]
            attribute.layer_name = what
            bpy.ops.object.bake(type="NORMAL" if what == "Normal" else "EMIT", use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=cage * 2.6, use_clear=False, margin=5)
        high.hide_render = low.hide_render = True
        bpy.data.objects.remove(high)
    say("baked", {n: round(float(pixels(i)[:, :, :3].mean()), 3) for n, i in pictures.items()})
    for low in lows.values():
        low.hide_render = False
    select(*lows.values())
    bpy.ops.object.join()
    whole = bpy.context.object
    whole.name = "skin"
    scene.cycles.samples = 32
    dark = bpy.data.materials.new("shadows")
    dark.use_nodes = True
    tree = dark.node_tree
    tree.nodes.clear()
    near, emit, end, node = (tree.nodes.new("ShaderNode" + n) for n in ("AmbientOcclusion", "Emission", "OutputMaterial", "TexImage"))
    near.samples, near.inputs["Distance"].default_value = 4, 0.22
    tree.links.new(near.outputs["AO"], emit.inputs[0])
    tree.links.new(emit.outputs[0], end.inputs[0])
    node.image, tree.nodes.active = pictures["Ao"], node
    plain = [slot.material for slot in whole.material_slots]
    for slot in whole.material_slots:
        slot.material = dark
    bpy.ops.object.bake(type="EMIT", use_selected_to_active=False, use_clear=False, margin=5)
    for slot, old in zip(whole.material_slots, plain):
        slot.material = old
    say("shadows")
    col, glow, orm, normal, ao = (pixels(pictures[n]) for n in ("Col", "Glow", "Orm", "Normal", "Ao"))
    shade = ao[:, :, :1]
    path = os.path.join(OUT, hero)
    save(col[:, :, :3] * (0.45 + 0.55 * shade), path + "_color.png", "color", True)
    save(glow, path + "_glow.png", "glow", True)
    save(np.dstack([shade, orm[:, :, 1:3]]), path + "_orm.png", "orm", False)
    flat = normal[:, :, :3].sum(2) < 0.1
    normal[flat] = (0.5, 0.5, 1, 1)
    save(normal, path + "_normal.png", "normal", False)
    # bones and weights
    joints, parents = G.skeleton()
    bones = bpy.data.armatures.new("bones")
    rig = bpy.data.objects.new("rig", bones)
    bpy.context.collection.objects.link(rig)
    select(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, at in joints.items():
        b = bones.edit_bones.new(bone)
        b.head, b.tail = at, (at[0], at[1], at[2] + 0.1)
    for child, parent in parents.items():
        bones.edit_bones[child].parent = bones.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = {bone: whole.vertex_groups.new(name=bone) for bone in joints}
    names = [m.name for m in whole.data.materials]
    owner = {}
    for p in whole.data.polygons:
        for v in p.vertices:
            owner.setdefault(names[p.material_index], set()).add(v)
    at = np.empty(len(whole.data.vertices) * 3, F)
    whole.data.vertices.foreach_get("co", at)
    at = at.reshape(-1, 3)
    for part, ids in owner.items():
        ids = np.array(sorted(ids))
        for bone, w in G.weights(part, at[ids]).items():
            for i, k in zip(ids.tolist(), np.broadcast_to(w, len(ids)).tolist()):
                if k > 0.004:
                    groups[bone].add([i], k, "REPLACE")
    whole.data.materials.clear()
    whole.data.materials.append(bpy.data.materials.new("skin"))
    for p in whole.data.polygons:
        p.material_index = 0
    gems = []
    arms, hair = (next(s for s in PARTS if s.name == n) for n in ("arms", "hair"))
    look = bpy.data.materials.new("crystal")
    for bone, v, f, c in G.crystals(arms, hair):
        o = make("gem", v, f, {"Col": c})
        o.vertex_groups.new(name=bone).add(list(range(len(v))), 1.0, "REPLACE")
        o.data.materials.append(look)
        gems.append(o)
    select(*gems)
    bpy.ops.object.join()
    gems = bpy.context.object
    gems.name = "crystals"
    for o in (whole, gems):
        o.parent = rig
        o.modifiers.new("bones", "ARMATURE").object = rig
    select(whole, gems, rig)
    bpy.ops.export_scene.gltf(filepath=path + ".glb", export_format="GLB", use_selection=True, export_tangents=False, export_animations=False)
    say("TRIANGLES", sum(len(p.vertices) - 2 for o in (whole, gems) for p in o.data.polygons), "BONES", len(joints))


for hero in sys.argv[sys.argv.index("--") + 1:]:
    sculpt(hero)
