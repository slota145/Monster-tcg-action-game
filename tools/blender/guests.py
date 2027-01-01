"""Models of the heroes met on the market (make_heroes.py builds them): Kettlo and the giant from his kettle."""
import math, random
from mathutils import Vector
from kit import chunk, grow, hand, lit, lump, plate, sheet, skirt, solid, spike, stone, tube


def limbs(joints, parents, s, y, shoulder, elbow, hip, knee):
    joints.update({f"arm_{s}": shoulder, f"fore_{s}": elbow, f"leg_{s}": hip, f"shin_{s}": knee})
    parents.update({f"arm_{s}": "body", f"fore_{s}": f"arm_{s}", f"shin_{s}": f"leg_{s}"})


COPPER, SHINE, OLD, STEEL = "#7a3a1e", "#e08a50", "#4f2716", "#8a8a88"


def pipe(part, points, fat, sides=8):
    """Copper pipes with a collar at every bend."""
    tube(part, [(*p, fat) for p in points], COPPER, SHINE, sides, side=(0.2, 0.3, 0.9))
    for p in points:
        lump(part, p, (fat * 1.35,) * 3, OLD, SHINE, 1, 0.03)


def fist(part, at, k, big, color=COPPER, top=SHINE):
    chunk(part, at, (0.105 * big, 0.10 * big, 0.10 * big), color, top, cut=0.28, rough=0.03)
    for i in range(4):
        chunk(part, (at[0] + 0.095 * big, at[1] + (i - 1.5) * 0.050 * big, at[2] + 0.012 * big), (0.050 * big, 0.027 * big, 0.072 * big), color, top, cut=0.3, rough=0.03)
    chunk(part, (at[0] + 0.05 * big, at[1] - k * 0.105 * big, at[2] + 0.03 * big), (0.075 * big, 0.030 * big, 0.034 * big), color, top, (0, 0, k * 0.4), 0.3, rough=0.03)


def kettle(part, z=0.0, k=1.0, x=0.0, lid=None):
    """The kettle; its bottom at height z, k = size. Returns the height of the rim."""
    at = lambda points: [(x + px * k, py * k, z + pz * k) for px, py, pz in points]
    profile = [(0.0, 0.50), (0.05, 0.60), (0.10, 0.615), (0.13, 0.585), (0.30, 0.565), (0.48, 0.50), (0.60, 0.40), (0.66, 0.34)]
    tube(part, [(x, 0, z + h * k, r * k) for h, r in profile], None, sides=18, colors=["#3c1e14", "#5e2e1a", "#a85a32", "#6a341c", "#8c4626", "#b8683c", "#cf7e4a", "#e8a068"])
    tube(part, [(x, 0, z + 0.655 * k, 0.37 * k), (x, 0, z + 0.70 * k, 0.37 * k)], "#a85c34", "#f0b080", 18)
    for deg in range(0, 360, 30):  # rivets of the belt
        a = math.radians(deg + 15)
        lump(part, (x + math.cos(a) * 0.60 * k, math.sin(a) * 0.60 * k, z + 0.155 * k), (0.022 * k,) * 3, OLD, "#f0b484", 1, 0)
    # the spout goes to the left and forward
    a = math.radians(68)
    out = lambda r, h: (x + math.cos(a) * r * k, math.sin(a) * r * k, z + h * k)
    tube(part, [(*out(0.46, 0.25), 0.17 * k), (*out(0.64, 0.31), 0.125 * k), (*out(0.76, 0.47), 0.085 * k), (*out(0.85, 0.66), 0.070 * k), (*out(0.93, 0.74), 0.080 * k)], COPPER, SHINE, 10, side=(-math.sin(a), math.cos(a), 0))
    lump(part, out(0.945, 0.752), (0.055 * k,) * 3, "#1a0e0a", "#2a1610", 1, 0)
    # the arch of the handle
    arch = [(0, -0.37, 0.62), (0, -0.42, 0.86), (0, -0.33, 1.08), (0, -0.13, 1.19), (0, 0.13, 1.19), (0, 0.33, 1.08), (0, 0.42, 0.86), (0, 0.37, 0.62)]
    tube(part, [(*p, 0.032 * k) for p in at(arch)], COPPER, SHINE, 6, side=(1, 0, 0))
    tube(part, [(*p, 0.052 * k) for p in at(arch[2:6])], "#3a2016", "#8a5836", 7, side=(1, 0, 0))
    for s in (1, -1):
        lump(part, at([(0, s * 0.385, 0.64)])[0], (0.065 * k,) * 3, OLD, SHINE, 1, 0.02)
    # patches and scratches
    for deg, h, r, w, steel, turn in ((-28, 0.43, 0.535, 0.085, True, 0.3), (20, 0.20, 0.580, 0.095, True, -0.1), (150, 0.35, 0.56, 0.11, True, 0.2), (-95, 0.30, 0.575, 0.10, False, 0.5), (215, 0.46, 0.52, 0.09, False, 0.1)):
        t = math.radians(deg)
        n = (math.cos(t), math.sin(t), 0.35)
        plate(part, (x + math.cos(t) * r * k, math.sin(t) * r * k, z + h * k), n, (w * k, w * 1.15 * k), 0.018 * k, "#5c5c5a" if steel else "#8a4422", STEEL if steel else "#f0a468", 4, turn + math.pi / 4)
    return z + 0.70 * k


def kettlo():
    joints, parents = {"body": (0, 0, 0.5), "head": (-0.20, 0, 1.17)}, {"head": "body"}
    rim = kettle("body", 0.42, 1.02)
    for i in range(7):  # fire under the bottom, seen through the holes in front
        a = math.radians(-36 + i * 12)
        tall = 0.055 - 0.006 * abs(i - 3)
        stone("body", (math.cos(a) * 0.588, math.sin(a) * 0.588, 0.66), (0.030, 0.024, tall), lit("#ff7a1c"), lit("#ffd25a"), 0.7, (0, 0, a), detail=1, rough=0, glow=True)
    # the dark inside and the eyes
    lump("body", (0.0, 0, rim - 0.01), (0.345, 0.345, 0.135), "#120a0c", "#1a0f10", 2, 0)
    for k in (1, -1):
        eye = [(0.315, k * 0.055, rim + 0.045), (0.300, k * 0.125, rim + 0.105), (0.245, k * 0.215, rim + 0.095), (0.275, k * 0.145, rim + 0.022), (0.335, k * 0.125, rim + 0.060)]
        solid("body", eye, [f if k > 0 else f[::-1] for f in ((1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4))], None, glow=True, colors=[lit("#ff7a14"), lit("#ffa028"), lit("#ff7a14"), lit("#ff8a1c"), lit("#fff0a8")])
    # the lid, open towards the front
    lean = lambda px, h: (px * math.cos(0.52) - h * math.sin(0.52) * 1.0 - 0.02, rim + 0.225 + px * math.sin(0.52) + h * math.cos(0.52))
    rows = []
    for h, r in ((0.0, 0.385), (0.03, 0.37), (0.075, 0.27), (0.105, 0.12)):
        rows.append([(*[lean(math.cos(i * math.tau / 16) * r, h)[0]], math.sin(i * math.tau / 16) * r, lean(math.cos(i * math.tau / 16) * r, h)[1]) for i in range(16)])
    verts = [p for row in rows for p in row]
    faces = [(j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i) for j in range(3) for i in range(16)]
    solid("head", verts, faces + [tuple(range(48, 64)), tuple(reversed(range(16)))], COPPER, "#f0a870")
    x, h = lean(0, 0.13)
    tube("head", [(x, 0, h - 0.03, 0.035), (x - 0.015, 0, h + 0.03, 0.03)], OLD, SHINE, 8)
    lump("head", (x - 0.025, 0, h + 0.065), (0.065, 0.065, 0.05), COPPER, "#ffc090", 2, 0)
    for s, k in (("l", 1), ("r", -1)):
        # arms of pipes, held like a boxer
        sh = (0.10 if k > 0 else 0.02, k * 0.56, 0.74) if k < 0 else (-0.12, 0.56, 0.74)
        el = (sh[0] + 0.02, k * 0.82, 0.66)
        wr = (el[0] + 0.20, k * 0.84, 0.93)
        lump(f"arm_{s}", sh, (0.09, 0.07, 0.09), STEEL, "#c8c8c4", 1, 0.03)
        pipe(f"arm_{s}", [sh, el], 0.052)
        pipe(f"fore_{s}", [el, wr], 0.052)
        fist(f"fore_{s}", (wr[0] + 0.06, wr[1], wr[2] + 0.09), k, 1.15)
        hip, knee, foot = (0.0, k * 0.27, 0.46), (0.06, k * 0.36, 0.28), (0.0, k * 0.38, 0.09)
        pipe(f"leg_{s}", [hip, knee], 0.058)
        pipe(f"shin_{s}", [knee, foot], 0.055)
        chunk(f"shin_{s}", (0.07, k * 0.385, 0.05), (0.155, 0.085, 0.055), COPPER, SHINE, cut=0.25, rough=0.02)
        limbs(joints, parents, s, k, sh, el, hip, knee)
    return joints, parents


def giant():
    low, mid, high = "#5f9690", "#96c6bd", "#d4f0e6"
    joints, parents = {"body": (0, 0, 1.1), "head": (0.12, 0, 2.62)}, {"head": "body"}

    def cloud(part, at, size, turn=(0, 0, 0), dark=False, detail=2):
        stone(part, at, size, low if dark else "#7db3aa", mid if dark else high, 0.85, turn, None, detail, 0.05)

    def crack(part, points, fat=0.03):
        tube(part, [(*p, fat * (0.35 if i in (0, len(points) - 1) else 1)) for i, p in enumerate(points)], None, sides=4, glow=True,
            colors=[lit("#ff6a1c") if i in (0, len(points) - 1) else lit("#ffd25a" if i == len(points) // 2 else "#ff9a2c") for i in range(len(points))], side=(0.2, 0.9, 0.3))

    def wisp(part, root, way, tall, fat, bend=0.12):
        x, y, z = root
        points = []
        for t, r in ((0, 0.85), (0.25, 1.0), (0.5, 0.75), (0.75, 0.42), (1.0, 0.03)):
            s = math.sin(t * math.pi * 1.6) * bend * tall
            points.append((x + way[0] * tall * t - s, y + way[1] * tall * t + s * 0.6, z + way[2] * tall * t, fat * r))
        tube(part, points, mid, high, 6, 0.75, turn=random.uniform(0, 1), side=(0.3, 0.9, 0.2))

    # out of the kettle comes a rope of steam, then a waist, then a chest like a barn
    kettle("kettle", 0.0, 0.52)
    grow("kettle", (0, 0, 0), 1.0)
    a = math.radians(68)
    rope = []
    for i in range(9):
        t = i / 8
        turn = a + t * 5.2
        r = 0.44 * (1 - t) ** 1.2
        rope.append((math.cos(turn) * r - 0.10 * t, math.sin(turn) * r, 0.42 + t * 0.78, 0.055 + 0.25 * t ** 1.4))
    tube("body", rope, low, mid, 9, rough=0.04)
    for k in (1, -1):
        cloud("body", (0.12, k * 0.13, 1.30), (0.19, 0.16, 0.13))
        cloud("body", (0.17, k * 0.14, 1.52), (0.19, 0.17, 0.13))
        cloud("body", (0.20, k * 0.15, 1.72), (0.19, 0.18, 0.13))
        cloud("body", (0.02, k * 0.33, 1.58), (0.22, 0.15, 0.26), (k * -0.3, 0, 0), True)
        cloud("body", (0.22, k * 0.31, 2.02), (0.30, 0.34, 0.24), (k * 0.1, -0.15, k * 0.1))
        cloud("body", (-0.10, k * 0.52, 2.36), (0.31, 0.30, 0.24), (k * -0.45, 0, 0))
        cloud("body", (-0.26, k * 0.30, 2.02), (0.26, 0.34, 0.40), (0, 0, 0), True)
    cloud("body", (-0.12, 0, 1.45), (0.27, 0.34, 0.36), dark=True)
    cloud("body", (-0.10, 0, 2.22), (0.36, 0.42, 0.34), dark=True)
    crack("body", [(0.42, 0.0, 2.26), (0.50, 0.03, 2.13), (0.53, -0.02, 2.02), (0.50, 0.02, 1.90), (0.40, 0.0, 1.80)], 0.05)
    crack("body", [(0.385, 0.01, 1.72), (0.395, -0.03, 1.62), (0.365, 0.02, 1.50), (0.33, 0.0, 1.40)], 0.035)
    crack("body", [(0.51, 0.03, 2.10), (0.50, 0.14, 2.14), (0.44, 0.27, 2.12)], 0.028)
    crack("body", [(0.52, -0.02, 2.05), (0.50, -0.14, 2.04), (0.43, -0.28, 2.08)], 0.028)
    for i in range(7):  # torn edges of the waist
        t = i * math.tau / 7
        wisp("body", (math.cos(t) * 0.22 - 0.05, math.sin(t) * 0.26, 1.22), (math.cos(t) * 0.8, math.sin(t) * 0.8, -0.45), 0.34, 0.09)
    # the head: low between the shoulders, a heavy brow, a beard of steam
    cloud("head", (0.20, 0, 2.66), (0.25, 0.25, 0.27))
    cloud("head", (0.30, 0, 2.50), (0.18, 0.19, 0.17))
    for k in (1, -1):
        eye = [(0.462, k * 0.045, 2.615), (0.440, k * 0.115, 2.685), (0.370, k * 0.205, 2.690), (0.415, k * 0.120, 2.595), (0.475, k * 0.110, 2.640)]
        solid("head", eye, [f if k > 0 else f[::-1] for f in ((1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4))], None, glow=True, colors=[lit("#ff6a10"), lit("#ff8a1c"), lit("#ff6a10"), lit("#ff7a14"), lit("#ffeea0")])
        stone("head", (0.415, k * 0.120, 2.745), (0.095, 0.145, 0.050), mid, high, 0.7, (k * 0.42, 0.1, k * -0.35), detail=1)
        wisp("head", (0.27, k * 0.17, 2.50), (0.05, k * 0.45, -0.75), 0.30, 0.075)
    wisp("head", (0.38, 0.05, 2.44), (0.25, 0.05, -1), 0.32, 0.085)
    wisp("head", (0.37, -0.06, 2.45), (0.20, -0.1, -1), 0.26, 0.080)
    for i, (root, way, tall, fat) in enumerate((((0.20, 0.0, 2.86), (-0.55, 0.05, 1), 0.62, 0.17), ((0.12, 0.12, 2.82), (-0.75, 0.4, 0.8), 0.56, 0.15), ((0.12, -0.12, 2.82), (-0.75, -0.45, 0.8), 0.52, 0.15),
            ((0.04, 0.05, 2.74), (-1, 0.15, 0.45), 0.66, 0.16), ((0.02, -0.07, 2.66), (-1, -0.3, 0.3), 0.52, 0.14))):
        part = f"hair_{i}"
        wisp(part, root, way, tall, fat)
        joints[part], parents[part] = root, "head"
    # arms thicker than the waist, copper bands, fists like boulders
    for s, k in (("l", 1), ("r", -1)):
        arm, fore = f"arm_{s}", f"fore_{s}"
        sh, el = (-0.06, k * 0.66, 2.30), (0.06, k * 1.02, 1.80)
        cloud(arm, (-0.06, k * 0.74, 2.30), (0.27, 0.25, 0.27), (k * -0.4, 0, 0))
        cloud(arm, (0.0, k * 0.90, 2.03), (0.20, 0.19, 0.26), (k * 0.5, 0, 0))
        wisp(arm, (-0.16, k * 0.84, 2.42), (-0.6, k * 0.5, 0.7), 0.34, 0.10)
        wrist = (0.42, k * 1.04, 1.52)
        tube(fore, [(*el, 0.19), (0.20, k * 1.06, 1.68, 0.235), (0.34, k * 1.05, 1.57, 0.20), (*wrist, 0.17)], "#7db3aa", high, 9, rough=0.05)
        for t in (0.30, 0.78):
            p = [el[i] + (wrist[i] - el[i]) * t for i in range(3)]
            d = Vector(wrist) - Vector(el)
            d.normalize()
            q = [p[i] + d[i] * 0.11 for i in range(3)]
            tube(fore, [(*p, 0.255 - 0.04 * t), (*q, 0.250 - 0.04 * t)], COPPER, SHINE, 12)
        crack(fore, [(0.30, k * 1.22, 1.78), (0.36, k * 1.25, 1.66), (0.42, k * 1.20, 1.60)], 0.026)
        fist(fore, (0.60, k * 1.03, 1.36), k, 2.7, "#7db3aa", high)
        for i in range(3):
            y = k * 1.03 + (i - 1) * 0.135
            crack(fore, [(0.86, y, 1.50), (0.985, y + 0.01, 1.42), (1.0, y, 1.30)], 0.024)
        wisp(fore, (0.10, k * 1.15, 1.66), (-0.8, k * 0.5, 0.3), 0.36, 0.11)
        joints[arm], joints[fore] = sh, el
        parents[arm], parents[fore] = "body", arm
    joints["kettle"] = (0, 0, 0)
    return joints, parents
