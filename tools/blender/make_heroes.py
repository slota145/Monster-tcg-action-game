"""Builds the models of heroes after their card pictures (art/karty): assets/models/heroes/<id>.glb.
Usage: blender -b --factory-startup -P tools/blender/make_heroes.py [-- id ...]
Names of the parts tell src/battle/hero_body.gd how to move them: body, head, arm_*, fore_*, leg_*, shin_*, cloth_*, hair_*, float_*, tail_*,
wing_*, hang_* (legs in the air), claw_*, leg_<number>_* (legs of a crab), spin, umbrella (an arm with it), frog (hops),
shards (grow with frozen wounds)."""
import math, os, random, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import chunk, grow, lean, lit, lump, plate, shade, solid, spike, stone, tube

from guests import giant, kettlo

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "models", "heroes")


def glazomir():
    dark, rock, pale = "#33323a", "#605f66", "#a19f9f"
    gold, green = "#ffa022", "#56702f"
    gap = "#211d22"

    def tone():
        return random.uniform(0.84, 1.12)

    def block(part, at, size, turn=(0, 0, 0), wide=1.0, grow=None, cut=0.34):
        """Hewn stone; grow = (x, y, radius) of a patch of moss on its top."""
        k = tone()
        chunk(part, at, size, shade(dark, k * 1.15), shade(pale, k), turn, cut, wide)
        if grow:
            x, y, big = grow
            spot = kit.Vector((x, y, size[2] * 0.97))
            spot.rotate(kit.Euler(turn))
            for i in range(4):
                a = i * 1.9 + random.random()
                far = 0.0 if i == 0 else big * 0.8
                lump(part, (at[0] + spot.x + math.cos(a) * far, at[1] + spot.y + math.sin(a) * far, at[2] + spot.z), (big * (0.75 if i == 0 else 0.4), big * (0.6 if i == 0 else 0.35), 0.05), "#48602a", random.choice(("#66802f", "#748e3c")), 1, 0.16)

    def boulder(part, at, size, turn=(0, 0, 0), detail=2):
        k = tone()
        stone(part, at, size, shade(dark, k * 1.15), shade(pale, k), 0.5, turn, None, detail)

    def tuft(part, at, n=5):
        for i in range(n):
            a = i * math.tau / n + random.random()
            spike(part, at, (math.cos(a) * 0.8, math.sin(a) * 0.8, 1), random.uniform(0.11, 0.18), 0.022, "#55752e", "#9dbb4e", 3, flat=0.5)

    # trunk: a nearly black core, big stones over it
    stone("body", (-0.02, 0, 1.25), (0.33, 0.56, 0.48), gap, gap, 0.8)
    stone("body", (0.02, 0, 0.90), (0.20, 0.27, 0.20), gap, gap, 0.8)
    block("body", (0.0, 0, 0.77), (0.22, 0.32, 0.13))
    for y in (-0.12, 0.12):
        block("body", (0.21, y, 0.93), (0.09, 0.105, 0.062))
        block("body", (0.24, y * 1.1, 1.065), (0.10, 0.12, 0.062))
    for s in (1, -1):
        block("body", (0.20, s * 0.30, 1.33), (0.25, 0.27, 0.20), (s * 0.10, -0.12, s * 0.16))
        block("body", (0.06, s * 0.35, 1.02), (0.21, 0.15, 0.13), (s * 0.2, 0, 0))
        block("body", (-0.14, s * 0.33, 1.66), (0.31, 0.28, 0.20), (s * -0.28, 0, 0), grow=(-0.12, -0.10, 0.24) if s > 0 else (0.16, 0.12, 0.17))
        block("body", (-0.32, s * 0.30, 1.27), (0.20, 0.27, 0.25))
    block("body", (-0.26, 0.0, 1.80), (0.23, 0.22, 0.13), grow=(-0.05, 0.18, 0.2))
    for at in ((-0.22, 0.22, 1.90), (-0.34, 0.06, 1.90), (-0.02, -0.24, 1.84)):
        tuft("body", at)
    # a vine hangs over the chest
    vine = [(0.10, 0.20, 1.88), (0.30, 0.27, 1.66), (0.44, 0.25, 1.48), (0.475, 0.29, 1.33), (0.45, 0.25, 1.19)]
    tube("body", [(*p, 0.018 if i < 4 else 0.006) for i, p in enumerate(vine)], "#3f5a26", green, 4)
    for i, p in enumerate(vine):
        for d in (-1, 1):
            spike("body", p, (0.35, d, -0.5), 0.12, 0.045, green, "#8dab48", 4, flat=0.4)
    # the golden diamond, sunk in the chest and looking a little up
        corners = [(0.435, 0, 1.335), (0.485, 0.150, 1.17), (0.530, 0, 1.00), (0.485, -0.150, 1.17)]
    middle = (0.482, 0, 1.168)
    face_on = [(0, 1, 2, 3)]
    for k, lift, tones in ((1.0, 0.0, [lit("#ff9a1c"), lit("#ffb52e"), lit("#f08a14"), lit("#ffb52e")]), (0.80, 0.014, [lit("#ffe98a")] * 4), (0.66, 0.022, ["#3a2014", "#55301a", "#241210", "#55301a"])):  # clean frames, one in another
        v = [tuple(middle[j] + (p[j] - middle[j]) * k + lift * (1 if j != 1 else 0) for j in range(3)) for p in corners]
        back = [(x - 0.16, y * 0.9, z) for x, y, z in v]
        solid("body", v + back, [(3, 2, 1, 0)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], None, glow=k > 0.7, jitter=0.02, colors=tones + tones)
    # head: square, a heavy brow, cheeks, and a wide jaw with a line of a mouth
    face, light = "#62606a", "#9f9c9c"
    chunk("head", (0.340, 0, 1.68), (0.165, 0.170, 0.175), face, light, cut=0.26)
    chunk("head", (0.425, 0, 1.475), (0.135, 0.175, 0.066), face, light, cut=0.3, wide=0.86)
    chunk("head", (0.420, 0, 1.560), (0.115, 0.140, 0.040), gap, None, cut=0.2)
    chunk("head", (0.455, 0, 1.578), (0.100, 0.120, 0.026), face, light, cut=0.25)
    chunk("head", (0.530, 0, 1.655), (0.035, 0.036, 0.065), face, "#bdb9b8", cut=0.3, wide=1.2)
    for s in (1, -1):
        chunk("head", (0.435, s * 0.145, 1.575), (0.075, 0.045, 0.060), face, light, (0, 0, s * 0.3))
        stone("head", (0.478, s * 0.090, 1.690), (0.045, 0.082, 0.055), gap, None, 0.6, detail=1)
        chunk("head", (0.500, s * 0.095, 1.765), (0.055, 0.085, 0.026), face, "#bdb9b8", (s * 0.26, 0, 0))
        stone("head", (0.515, s * 0.095, 1.700), (0.032, 0.060, 0.034), lit("#ffb52e"), lit("#fff0b0"), 0.7, (s * 0.22, 0, 0), detail=1, glow=True)
        chunk("head", (0.30, s * 0.185, 1.655), (0.06, 0.03, 0.065), face, light)  # ears
    grow("head", (0.30, 0, 1.56), 1.16)
    joints = {"body": (0, 0, 0.85), "head": (0.30, 0, 1.58)}
    parents = {"head": "body"}
    for name, s in (("l", 1), ("r", -1)):
        arm, fore, leg, shin = f"arm_{name}", f"fore_{name}", f"leg_{name}", f"shin_{name}"
        stone(arm, (0.0, s * 0.85, 1.32), (0.19, 0.18, 0.36), gap, gap, 0.8)
        block(arm, (0.0, s * 0.81, 1.53), (0.31, 0.25, 0.27), (s * -0.3, 0, s * 0.15), grow=(-0.14, s * 0.10, 0.20) if s > 0 else (0.10, s * 0.16, 0.24))
        tuft(arm, (-0.12, s * 0.90, 1.77) if s > 0 else (0.06, s * 0.96, 1.72))
        block(arm, (0.04, s * 0.93, 1.13), (0.17, 0.16, 0.17), (0, 0, s * 0.3))
        stone(fore, (0.10, s * 1.00, 0.66), (0.19, 0.18, 0.36), gap, gap, 0.8)
        block(fore, (0.12, s * 0.97, 0.74), (0.21, 0.17, 0.27), (0, -0.1, s * 0.1), 1.22)
        block(fore, (-0.06, s * 1.15, 0.84), (0.16, 0.09, 0.28), (s * 0.14, 0, s * -0.2), 1.1)
        block(fore, (0.16, s * 1.00, 0.36), (0.22, 0.26, 0.12), grow=(-0.1, s * 0.14, 0.15))
        for i in range(4):  # a fist: knuckles, a ring of gold on each finger, tips curled back
            y = s * 1.0 + (i - 1.5) * 0.150
            k = tone()
            chunk(fore, (0.385, y, 0.350), (0.085, 0.066, 0.078), shade(rock, k), shade(pale, k), (0, -0.25, 0), 0.3)
            chunk(fore, (0.440, y, 0.245), (0.062, 0.058, 0.030), lit(gold), lit("#ffc04a"), cut=0.2, rough=0)
            kit.parts[fore][-1].data.materials[0] = kit.bpy.data.materials["glow"]
            chunk(fore, (0.415, y, 0.145), (0.078, 0.066, 0.085), shade(dark, k), shade(pale, k * 0.95), (0, 0.2, 0), 0.3)
            chunk(fore, (0.300, y, 0.075), (0.085, 0.060, 0.055), shade(dark, k), shade(rock, k), cut=0.3)
        for at, size, glowing in (((0.26, s * 0.66, 0.42), (0.085, 0.070, 0.085), False), ((0.325, s * 0.645, 0.335), (0.060, 0.062, 0.030), True), ((0.370, s * 0.655, 0.245), (0.075, 0.066, 0.075), False)):
            chunk(fore, at, size, lit(gold) if glowing else dark, lit("#ffc04a") if glowing else pale, (0, 0.55, 0), 0.25)  # the thumb, apart
            if glowing:
                kit.parts[fore][-1].data.materials[0] = kit.bpy.data.materials["glow"]
        block(leg, (0.02, s * 0.30, 0.60), (0.18, 0.16, 0.17))
        stone(shin, (0.03, s * 0.31, 0.40), (0.11, 0.11, 0.16), gap, gap, 0.8)
        block(shin, (0.14, s * 0.31, 0.43), (0.075, 0.09, 0.08))
        block(shin, (0.0, s * 0.32, 0.25), (0.125, 0.125, 0.15), wide=1.15)
        block(shin, (0.05, s * 0.33, 0.075), (0.18, 0.145, 0.07))
        for y in (-0.10, 0, 0.10):
            chunk(shin, (0.24, s * 0.33 + y, 0.05), (0.07, 0.046, 0.048), dark, pale)
        joints.update({arm: (0, s * 0.64, 1.50), fore: (0.04, s * 0.95, 0.98), leg: (0, s * 0.28, 0.76), shin: (0.02, s * 0.31, 0.44)})
        parents.update({arm: "body", fore: arm, shin: leg})
    return joints, parents


def szkwalia():
    dim, fur, white = "#a29fb0", "#d2ced4", "#fbf6ee"
    beak, deep, mint, ice = "#2b2a33", "#1f8f86", "#5fd6bd", "#e6fff6"
    # one long hull: a deep chest, a tucked waist, a round rump
    tube("body", [(-0.76, 0, 1.09, 0.05), (-0.69, 0, 1.07, 0.15), (-0.54, 0, 1.03, 0.225), (-0.36, 0, 1.05, 0.215), (-0.14, 0, 1.10, 0.150), (0.06, 0, 1.06, 0.185),
        (0.26, 0, 0.97, 0.265), (0.46, 0, 0.98, 0.262), (0.62, 0, 1.08, 0.18), (0.70, 0, 1.14, 0.08)], dim, white, 9, 1.22, rough=0.05)
    tube("body", [(0.36, 0, 1.08, 0.25), (0.60, 0, 1.24, 0.215), (0.80, 0, 1.39, 0.175), (0.90, 0, 1.46, 0.13)], fur, white, 8, rough=0.04)
    for k, (x, z, r, tall) in enumerate(((0.50, 1.10, 0.235, 0.34), (0.64, 1.21, 0.225, 0.32), (0.79, 1.32, 0.195, 0.27))):  # a ruff in three rows
        for i in range(8):
            a = math.radians(-128 + 256 * (i + 0.5 * (k % 2)) / 7.5)
            out = (0.35 * -math.cos(a) * -1, math.sin(a), -math.cos(a))
            root = (x - 0.05 * math.cos(a), math.sin(a) * r * 0.74, z - math.cos(a) * r * 0.74)
            spike("body", root, (-0.85, math.sin(a) * 0.42, -math.cos(a) * 0.42 - 0.35), tall, 0.115, fur, white, 4, flat=0.3, belly=0.42, side=(0, math.cos(a), math.sin(a)))
    for i in range(5):
        a = math.radians(-70 + 35 * i)
        spike("body", (-0.67, math.sin(a) * 0.09, 1.10 + math.cos(a) * 0.06), (-1, math.sin(a) * 0.8, 0.35 + math.cos(a) * 0.5), 0.30, 0.07, fur, white, 4, flat=0.5)

    def crystal(x, z, y, back, tall):
        d = kit.Vector((-back, y * 2.6, 1.0)).normalized() * tall
        fat = 0.030 + 0.062 * tall
        points = [(x, y, z, fat * 0.75), (x + d.x * 0.68, y + d.y * 0.68, z + d.z * 0.68, fat), (x + d.x, y + d.y, z + d.z, 0.004)]
        tube("body", points, None, sides=5, glow=True, facets=True, turn=random.uniform(0, 1), colors=[lit(mint), lit("#a4eedb"), lit("#ffffff")])

    # the mane: a few great crystals behind the ears, many small ones around them
    for x, z, y, back, tall in ((0.80, 1.50, 0.02, 0.35, 0.60), (0.66, 1.42, -0.06, 0.62, 0.82), (0.70, 1.44, 0.10, 0.42, 0.66), (0.50, 1.32, 0.05, 0.85, 0.70), (0.84, 1.50, -0.11, 0.25, 0.40),
            (0.84, 1.50, 0.13, 0.20, 0.32), (0.58, 1.36, -0.15, 0.75, 0.46), (0.56, 1.34, 0.17, 0.70, 0.38), (0.40, 1.24, -0.08, 1.15, 0.50), (0.36, 1.22, 0.11, 1.20, 0.34), (0.72, 1.42, -0.18, 0.35, 0.30),
            (0.26, 1.20, 0.0, 1.5, 0.36), (0.44, 1.24, -0.19, 0.95, 0.27), (0.12, 1.18, 0.05, 1.7, 0.24), (0.68, 1.42, 0.19, 0.5, 0.26), (0.0, 1.17, -0.04, 1.9, 0.18),
            (0.62, 1.40, 0.02, 0.50, 0.74), (0.58, 1.38, -0.12, 0.60, 0.60), (0.54, 1.36, 0.13, 0.62, 0.56), (0.42, 1.28, 0.02, 1.00, 0.58), (0.44, 1.27, -0.13, 0.95, 0.46), (0.40, 1.26, 0.15, 1.00, 0.44), (0.30, 1.22, -0.08, 1.3, 0.40), (0.76, 1.46, -0.10, 0.35, 0.52)):
        crystal(x, z, y, back, tall)
    # head: a wolf with the beak of a raven
    lump("head", (0.99, 0, 1.46), (0.25, 0.205, 0.195), fur, white, 2, 0.05)
    lump("head", (1.13, 0, 1.43), (0.13, 0.145, 0.120), fur, white, 1, 0.04)
    tube("head", [(1.13, 0, 1.44, 0.118), (1.25, 0, 1.425, 0.100), (1.35, 0, 1.385, 0.068), (1.415, 0, 1.320, 0.036), (1.425, 0, 1.255, 0.006)], beak, "#5d5a66", 6, 1.05)
    tube("head", [(1.10, 0, 1.33, 0.085), (1.23, 0, 1.275, 0.060), (1.325, 0, 1.235, 0.012)], "#1d1c24", beak, 6, 0.55)
    tube("head", [(1.12, 0, 1.36, 0.06), (1.26, 0, 1.325, 0.035)], "#8c3a44", None, 5, 0.5)
    for s in (1, -1):
        lump("head", (1.120, s * 0.138, 1.515), (0.085, 0.042, 0.062), "#2b2a3a", None, 1, 0)
        lump("head", (1.135, s * 0.152, 1.520), (0.070, 0.040, 0.048), lit("#14e0c4"), lit("#8ffff0"), 1, 0, glow=True)
        spike("head", (1.05, s * 0.13, 1.585), (1, s * 0.12, -0.22), 0.20, 0.030, fur, white, 4)
        ear = (0.90, s * 0.125, 1.56)
        spike("head", ear, (-0.35, s * 0.42, 1), 0.34, 0.095, fur, white, 4, flat=0.55)
        spike("head", (ear[0] + 0.035, ear[1] + s * 0.012, ear[2] + 0.03), (-0.33, s * 0.42, 1), 0.25, 0.055, "#9a7480", "#c4a0a4", 4, flat=0.5)
        for dz, tall in ((-0.01, 0.28), (-0.09, 0.27), (-0.16, 0.22)):  # cheeks of a wolf
            spike("head", (1.02, s * 0.150, 1.43 + dz), (-0.9, s * 0.60, -0.35 + dz * 2), tall, 0.085, fur, white, 4, flat=0.4)
    grow("head", (0.88, 0, 1.42), 1.22)
    joints = {"body": (0, 0, 0.95), "head": (0.84, 0, 1.38), "spin": (0, 0, 0.6)}
    parents = {"head": "body"}
    # tail: long feathers, each sways by itself
    for i, (y, up, tall) in enumerate(((0.0, 0.62, 1.0), (0.26, 0.40, 0.95), (-0.26, 0.42, 0.93), (0.50, 0.10, 0.80), (-0.50, 0.12, 0.82), (0.12, 0.05, 0.86), (-0.14, 0.85, 0.80))):
        part, points = f"tail_{i}", []
        for t, r in ((0, 0.035), (0.25, 0.085), (0.5, 0.105), (0.75, 0.075), (1.0, 0.008)):
            points.append((-0.71 - tall * t * 0.92, y * tall * t * (1 + 0.3 * t), 1.12 + tall * (up * t * 1.25 - 0.55 * t * t * (0.6 + up)), r))
        tube(part, points, None, sides=4, flat=0.22, colors=[deep, "#3fae9c", "#62c9b2", "#86e0c8", "#b8f4e0"])
        for t in (1, 2, 3):  # split edges
            x, yy, z, r = points[t]
            for s in (1, -1):
                spike(part, (x, yy + s * r * 0.5, z), (-1, s * 0.55 + y, up * 0.3), 0.24, 0.035, "#3fae9c", "#9cecd4", 4, flat=0.3)
        joints[part], parents[part] = (-0.71, 0, 1.12), "body"
    for name, s in (("l", 1), ("r", -1)):
        y = s * 0.19
        leg, shin = f"leg_front_{name}", f"shin_front_{name}"
        tube(leg, [(0.38, y * 0.45, 1.10, 0.10), (0.40, y * 0.85, 0.98, 0.150), (0.43, y * 1.05, 0.80, 0.125), (0.42, y * 1.15, 0.62, 0.088), (0.40, y * 1.15, 0.50, 0.060)], dim, white, 7, rough=0.03)
        spike(leg, (0.40, y * 1.15, 0.66), (-0.7, 0, -0.7), 0.20, 0.060, fur, None, 4)
        tube(shin, [(0.40, y * 1.15, 0.60, 0.060), (0.41, y * 1.15, 0.52, 0.083), (0.46, y * 1.15, 0.30, 0.058), (0.45, y * 1.15, 0.10, 0.048)], dim, fur, 7, rough=0.03)
        joints[leg], joints[shin], parents[shin] = (0.40, y, 0.92), (0.40, y * 1.15, 0.53), leg
        back, hock = f"leg_{name}", f"shin_{name}"
        tube(back, [(-0.47, y * 0.4, 1.13, 0.11), (-0.45, y * 0.85, 1.00, 0.190), (-0.39, y * 1.1, 0.82, 0.160), (-0.33, y * 1.2, 0.64, 0.095), (-0.29, y * 1.2, 0.52, 0.055)], dim, white, 7, rough=0.03)
        tube(hock, [(-0.27, y * 1.2, 0.62, 0.055), (-0.34, y * 1.2, 0.54, 0.084), (-0.52, y * 1.2, 0.37, 0.056), (-0.47, y * 1.2, 0.10, 0.048)], dim, fur, 7, rough=0.03)
        spike(hock, (-0.48, y * 1.2, 0.38), (-0.8, 0, 0.35), 0.15, 0.050, fur, None, 4)
        joints[back], joints[hock], parents[hock] = (-0.43, y, 0.94), (-0.31, y * 1.2, 0.56), back
        for part, x, w in ((shin, 0.51, y * 1.15), (hock, -0.40, y * 1.2)):
            lump(part, (x, w, 0.06), (0.135, 0.09, 0.062), fur, white, 1, 0.05)
            for d in (-0.055, 0, 0.055):
                spike(part, (x + 0.10, w + d, 0.045), (1, d * 3, -0.3), 0.10, 0.022, "#1d1c24", "#4b4854", 4)
    # two thin ribbons of wind go round, their ends curl up
    for turn, low in ((0.0, 0.34), (math.pi, 0.50)):
        points = []
        for i in range(23):
            t = i / 22
            a = turn + t * 2.3
            r = 0.95 + 0.08 * math.sin(t * 7)
            curl = max(0, t - 0.66) / 0.34
            w = curl * 5.6
            points.append((math.cos(a) * (r - 0.16 * curl * math.sin(w)), math.sin(a) * (r - 0.16 * curl * math.sin(w)), low + 0.36 * t + 0.05 * math.sin(t * 9) + 0.17 * min(1, curl * 2) * (1 - math.cos(w)), 0.012 + 0.066 * math.sin(t * math.pi) ** 0.8))
        tube("spin", points, None, sides=4, flat=0.14, glow=True, side=(0, 0, 1), colors=[lit("#7fd9be" if i < 5 or i > 17 else "#a8f0d8") for i in range(23)], facets=True)
    return joints, parents


def perlosz():
    navy, blue, sky = "#27406f", "#2d5a9c", "#74a8e2"
    red, coral, pink, cream = "#85363a", "#c25850", "#ec958a", "#eebf94"
    c, size = (-0.20, 0, 0.72), (0.72, 0.86, 0.54)
    lump("body", c, size, "#2a4b80", "#2f5591", 2, 0.0, shape=lambda p: (p[0] * 0.97, p[1] * 0.97, p[2] * (0.97 if p[2] > 0 else 0.15)))
    for k, (up, n, big, high) in enumerate(((4, 10, 0.300, 0.05), (28, 9, 0.315, 0.06), (58, 6, 0.250, 0.055), (88, 1, 0.24, 0.045))):  # rows of uneven plates
        for i in range(n):
            a, e = (i + 0.5 * (k % 2)) / n * math.tau, math.radians(up)
            n0 = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
            flare = 1.13 if k == 0 else 1.0
            at = [c[j] + n0[j] * size[j] * (flare if j < 2 else 1) for j in range(3)]
            out = (n0[0] / size[0], n0[1] / size[1], n0[2] / size[2] + (0.75 if k == 0 else 0))
            low, top = random.choice(((blue, "#6c9fd8"), (blue, "#6296d2"), ("#28508c", "#5c8ccc"), ("#2b6296", "#62a6cc")))
            plate("body", at, out, (big * random.uniform(0.86, 1.08), big * random.uniform(0.95, 1.12)), high, low, top, 6, random.uniform(-0.16, 0.16))
            if k == 0:  # the flared rim ends in blunt points
                spike("body", (c[0] + n0[0] * size[0] * 1.22, c[1] + n0[1] * size[1] * 1.22, c[2] - 0.055), (n0[0], n0[1], -0.28), 0.24, 0.15, navy, blue, 4, flat=0.5, belly=0.25, side=(-n0[1], n0[0], 0))
    for i, r in enumerate((0.075, 0.115, 0.160, 0.125, 0.150, 0.105, 0.120, 0.085, 0.070, 0.050)):  # pearls, from over the eyes to the back
        t = i / 9
        e = math.radians(33 + 122 * t)
        x, z = math.cos(e), math.sin(e)
        lump("body", (c[0] + x * (size[0] + 0.03 + r * 0.4), 0.20 * math.sin(t * 5.2), c[2] + z * (size[2] + 0.03 + r * 0.4)), (r, r, r), "#ccb4b8", "#fbf0e0", 3, 0)
    lean("body", (-0.20, 0, 0.66), math.radians(27))  # like a visor: open in front
    first = len(kit.parts["body"])
    # a broad face under the shell, the belly below it
    lump("body", (0.28, 0, 0.58), (0.50, 0.62, 0.30), red, pink, 2, 0.04)
    lump("body", (0.24, 0, 0.40), (0.46, 0.52, 0.20), "#a86a50", cream, 2, 0.04)
    for s in (1, -1):
        plate("body", (0.765, s * 0.135, 0.665), (1, s * 0.18, 0.42), (0.175, 0.150), 0.05, coral, "#f2a296", 6)
        plate("body", (0.655, s * 0.385, 0.650), (1, s * 0.75, 0.38), (0.155, 0.160), 0.045, coral, pink, 6)
        plate("body", (0.745, s * 0.130, 0.455), (1, s * 0.15, -0.30), (0.120, 0.145), 0.04, cream, "#f8d8b0", 6)
        plate("body", (0.640, s * 0.340, 0.435), (1, s * 0.70, -0.30), (0.110, 0.130), 0.035, cream, "#f8d8b0", 6)
        # eyes on short stalks, right on the edge of the face
        tube("head", [(0.66, s * 0.22, 0.76, 0.085), (0.75, s * 0.235, 0.86, 0.060), (0.80, s * 0.245, 0.93, 0.070)], coral, pink, 6)
        lump("head", (0.825, s * 0.250, 1.040), (0.100, 0.096, 0.142), lit("#16c8d2"), lit("#b4fff6"), 2, 0, glow=True)
        lump("head", (0.805, s * 0.248, 0.950), (0.105, 0.104, 0.055), coral, pink, 1, 0.03)
    for name, start in (("body", first), ("head", 0)):  # the whole face further out and turned up to the camera
        lean(name, (0.28, 0, 0.55), math.radians(15), start)
        for o in kit.parts[name][start:]:
            for v in o.data.vertices:
                v.co.x += 0.11
                v.co.z += 0.02
    joints, parents = {"body": (0, 0, 0.5), "head": (0.68, 0, 0.72)}, {"head": "body"}

    def claw(part, s, elbow, palm, way, out, size3, turn):
        """An arm of two links, a blue claw and two white pincers. way = where it points, out = the side on which it opens."""
        tube(part, [(0.32, s * 0.52, 0.52, 0.10), (0.42, s * 0.70, 0.52, 0.135), (*elbow, 0.12)], red, pink, 7)
        tube(part, [(*elbow, 0.135), (*[elbow[i] * 0.35 + palm[i] * 0.65 for i in range(3)], 0.125)], coral, pink, 7, side=(1, 0, 0) if s < 0 else (0, 1, 0))
        stone(part, palm, size3, blue, sky, 0.72, turn)
        for d in (-0.5, 0.0, 0.45):
            spike(part, [palm[i] - out[i] * size3[1] * 0.75 + way[i] * d * 0.3 for i in range(3)], [-v for v in out], 0.10, 0.04, blue, sky, 4)
        for k, (wide, long) in ((1, (0.185, 0.50)), (-1, (0.150, 0.42))):
            base = [palm[i] + way[i] * 0.22 + out[i] * k * 0.135 for i in range(3)]
            mid = [base[i] + way[i] * long * 0.5 + out[i] * k * 0.14 for i in range(3)]
            bend = [base[i] + way[i] * long * 0.85 + out[i] * k * 0.05 for i in range(3)]
            tip = [base[i] + way[i] * long * 1.05 - out[i] * k * 0.07 for i in range(3)]
            tube(part, [(*base, wide), (*mid, wide * 0.82), (*bend, wide * 0.42), (*tip, 0.006)], "#b4bccf", "#fffaf0", 6, 0.8, side=out)
            for t in (0.35, 0.62):  # teeth
                p = [base[i] + way[i] * long * t + out[i] * k * 0.03 for i in range(3)]
                spike(part, p, [-out[i] * k + way[i] * 0.3 for i in range(3)], 0.12, 0.055, "#d4d6de", "#ffffff", 4)
        joints[part], parents[part] = (0.34, s * 0.56, 0.52), "body"

    claw("claw_l", 1, (0.80, 1.06, 0.50), (1.22, 1.02, 0.46), (0.97, -0.05, 0.08), (0.05, 0.99, 0.0), (0.36, 0.28, 0.26), (0, 0, -0.3))
    claw("claw_r", -1, (0.62, -1.02, 0.66), (0.74, -1.10, 1.06), (0.36, 0.10, 0.93), (-0.28, -0.95, 0.15), (0.27, 0.29, 0.36), (0.1, 0.3, 0))
    for i in range(3):
        for name, s in (("l", 1), ("r", -1)):
            part, x, back = f"leg_{i}_{name}", 0.12 - i * 0.30, 0.10 - i * 0.14
            links = [(x, s * 0.56, 0.50, 0.105), (x + back * 0.6, s * 1.00, 0.74, 0.092), (x + back * 1.2, s * 1.26, 0.40, 0.078), (x + back * 1.4, s * 1.34, 0.0, 0.012)]
            for a, b in zip(links, links[1:]):
                tube(part, [(*a[:3], a[3] * 0.85), (*[a[j] * 0.3 + b[j] * 0.7 for j in range(3)], (a[3] * 0.35 + b[3] * 0.65) * 1.25), b], coral, pink, 6, side=(1, 0, 0))
            joints[part] = (x, s * 0.58, 0.47)
    return joints, parents


def rootusk():
    """A wild boar of mud and roots, a marsh on its back and a frog that does not mind."""
    mud, wet, root_, pale = "#3f2a1e", "#6d4a33", "#7a5636", "#b08a5a"
    moss, leaf, reed = "#5f8a34", "#7fb444", "#b9b25a"
    water = [lit("#16a89c"), lit("#4ff0dc"), lit("#c8fff4")]
    hull = [(-1.02, 0.88, 0.06), (-0.94, 0.90, 0.24), (-0.70, 0.93, 0.38), (-0.36, 0.96, 0.42), (-0.02, 1.06, 0.52), (0.30, 1.14, 0.58), (0.55, 1.10, 0.52), (0.76, 1.02, 0.36), (0.86, 1.0, 0.16)]
    tube("body", [(x, 0, z, r) for x, z, r in hull], mud, wet, 10, 1.10, rough=0.05)

    def skin(x, a, k=1.0):
        """A point of the hide: a = degrees from the top, left is positive."""
        for (x0, z0, r0), (x1, z1, r1) in zip(hull, hull[1:]):
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0)
                z, r = z0 + (z1 - z0) * t, (r0 + (r1 - r0) * t) * k
                return (x, math.sin(math.radians(a)) * r, z + math.cos(math.radians(a)) * r * 1.10)

    for s in (1, -1):  # thick roots from the withers down the shoulders and ribs
        for way, fat in ((((0.20, 12), (0.34, 38), (0.42, 66), (0.34, 96), (0.40, 122)), 0.085), (((0.10, 16), (0.10, 46), (0.00, 74), (-0.06, 104)), 0.070),
                (((0.34, 38), (0.56, 62), (0.62, 92)), 0.055), (((0.10, 46), (-0.18, 62), (-0.42, 84), (-0.55, 112)), 0.055), (((0.0, 20), (-0.30, 36), (-0.60, 48), (-0.80, 74)), 0.055), (((0.0, 74), (0.16, 98), (0.14, 124)), 0.045)):
            n = len(way)
            tube("body", [(*skin(x, s * a, 1.02), fat * (1 - 0.6 * i / (n - 1))) for i, (x, a) in enumerate(way)], root_, pale, 6, rough=0.08)
        for way in (((0.20, 60), (0.24, 78), (0.20, 98)), ((-0.10, 56), (-0.16, 74), (-0.24, 92)), ((-0.48, 62), (-0.60, 82), (-0.60, 100)), ((0.50, 44), (0.56, 58)), ((-0.30, 50), (-0.44, 60)), ((0.08, 84), (0.02, 104))):
            n = len(way)
            tube("body", [(*skin(x, s * a, 1.01), 0.030 if 0 < i < n - 1 or n == 2 and i == 0 else 0.008) for i, (x, a) in enumerate(way)], None, sides=5, glow=True, colors=[water[i % 2 + (1 if n == 2 else 0)] for i in range(n)])
        for x, a in ((-0.86, 60), (-0.55, 130), (-0.2, 128), (0.1, 138), (0.5, 128)):  # wet tatters under the belly
            spike("body", skin(x, s * a, 0.96), (-0.3, s * 0.2, -1), 0.20, 0.055, mud, wet, 4)
    for x, a, size in ((-0.72, 8, 0.20), (-0.45, -12, 0.24), (-0.16, 14, 0.26), (0.14, -6, 0.32), (0.42, 8, 0.28), (-0.80, 40, 0.13), (0.30, -40, 0.18), (-0.4, 42, 0.16)):
        lump("body", skin(x, a, 0.97), (size * 1.2, size, size * 0.5), moss, leaf, 1, 0.12)
    joints = {"body": (0, 0, 0.9), "head": (0.70, 0, 1.06)}
    parents = {"head": "body"}
    # the marsh on the back: three tufts that sway by themselves
    for i, (x, tall) in enumerate(((-0.34, 0.62), (0.02, 0.88), (0.36, 0.92))):
        part = f"tail_{i + 1}"
        for k in range(15):
            a = k * 2.4
            far = 0.05 + 0.20 * (k / 15)
            root = (x + math.cos(a) * far, math.sin(a) * far * 1.25, skin(x, 0)[2] - 0.06)
            way = (-0.30 + math.cos(a) * 0.5, math.sin(a) * 0.62, 1)
            spike(part, root, way, tall * random.uniform(0.55, 1.0), 0.052, "#3f6a26", leaf if k % 3 else reed, 4, flat=0.3, belly=0.45)
        for k in range(2):  # bulrushes
            y = (0.10, -0.14)[k] * (1 if i % 2 else -1)
            top = (x - 0.12 - 0.05 * k, y * 1.8, skin(x, 0)[2] + tall * (0.98 - 0.14 * k))
            tube(part, [(x, y, skin(x, 0)[2] - 0.05, 0.016), (*top, 0.012)], leaf, reed, 4)
            tube(part, [(*top, 0.030), (top[0] - 0.015, top[1] * 1.03, top[2] + 0.06, 0.042), (top[0] - 0.03, top[1] * 1.06, top[2] + 0.17, 0.030)], "#6a4426", "#a8783e", 6)
        fx, fy, fz = x + 0.05, (-0.26, 0.27, -0.25)[i], skin(x, 0)[2] + 0.22
        for k in range(6):
            a = k * math.tau / 6
            spike(part, (fx, fy, fz), (math.cos(a), math.sin(a), 0.55), 0.13, 0.036, "#e8e2f4", "#ffffff", 4, flat=0.4, belly=0.55)
        lump(part, (fx, fy, fz + 0.03), (0.032, 0.032, 0.032), lit("#ffcf4a"), None, 1, 0, glow=True)
        joints[part], parents[part] = (x, 0, skin(x, 0)[2] - 0.05), "body"
    # the frog sits behind the left ear
    f = kit.Vector(skin(0.56, 24)) + kit.Vector((0, 0, 0.02))
    green, lime = "#4f9a2c", "#9ad84e"
    lump("frog", f + kit.Vector((0, 0, 0.09)), (0.15, 0.115, 0.095), green, lime, 2, 0.03)
    lump("frog", f + kit.Vector((0.10, 0, 0.15)), (0.10, 0.105, 0.068), green, lime, 2, 0.03)
    lump("frog", f + kit.Vector((0.10, 0, 0.085)), (0.085, 0.085, 0.045), "#e8e0b0", None, 1, 0)
    for s in (1, -1):
        lump("frog", f + kit.Vector((0.11, s * 0.065, 0.215)), (0.040, 0.036, 0.040), lime, None, 1, 0)
        lump("frog", f + kit.Vector((0.138, s * 0.073, 0.222)), (0.022, 0.020, 0.024), lit("#ffb52a"), None, 1, 0, glow=True)
        lump("frog", f + kit.Vector((0.156, s * 0.077, 0.222)), (0.009, 0.010, 0.016), "#1a1210", None, 1, 0)
        tube("frog", [(*(f + kit.Vector((-0.04, s * 0.09, 0.05))), 0.050), (*(f + kit.Vector((0.02, s * 0.15, 0.06))), 0.040), (*(f + kit.Vector((-0.07, s * 0.15, 0.0))), 0.022)], green, lime, 5)
        tube("frog", [(*(f + kit.Vector((0.08, s * 0.085, 0.08))), 0.026), (*(f + kit.Vector((0.14, s * 0.115, -0.01))), 0.022)], green, lime, 5)
    joints["frog"], parents["frog"] = tuple(f), "body"
    # head: low and heavy, the snout points a bit down
    lump("head", (0.98, 0, 1.00), (0.34, 0.33, 0.35), mud, wet, 2, 0.05)
    tube("head", [(0.98, 0, 0.98, 0.29), (1.20, 0, 0.90, 0.235), (1.42, 0, 0.80, 0.185), (1.54, 0, 0.745, 0.19)], mud, "#80593f", 8, 0.95, rough=0.03)
    tube("head", [(1.52, 0, 0.755, 0.205), (1.60, 0, 0.72, 0.215), (1.625, 0, 0.71, 0.17)], "#7c4c42", "#b07666", 9, 0.86)
    tube("head", [(1.02, 0, 0.78, 0.20), (1.26, 0, 0.67, 0.13), (1.44, 0, 0.61, 0.05)], mud, wet, 7, 0.7)
    for k in range(3):  # wrinkles of a bad mood
        x = 1.28 + k * 0.085
        tube("head", [(x - 0.03, 0.13, 0.985 - k * 0.055, 0.016), (x, 0, 1.055 - k * 0.055, 0.026), (x - 0.03, -0.13, 0.985 - k * 0.055, 0.016)], mud, wet, 5, side=(1, 0, 0))
    for s in (1, -1):
        lump("head", (1.637, s * 0.080, 0.725), (0.018, 0.036, 0.050), "#1c100e", None, 1, 0)
        lump("head", (1.190, s * 0.198, 1.050), (0.070, 0.050, 0.055), "#120c0a", None, 1, 0)
        lump("head", (1.222, s * 0.214, 1.046), (0.050, 0.038, 0.036), lit("#1ce8d4"), lit("#9cfff2"), 1, 0, glow=True)
        tube("head", [(1.06, s * 0.27, 1.20, 0.050), (1.20, s * 0.22, 1.135, 0.072), (1.33, s * 0.10, 1.050, 0.045)], root_, pale, 6, rough=0.05)  # brow
        ear = (0.86, s * 0.22, 1.24)
        spike("head", ear, (-0.28, s * 0.75, 1), 0.40, 0.125, mud, wet, 4, flat=0.5)
        spike("head", (ear[0] + 0.045, ear[1] + s * 0.015, ear[2] + 0.04), (-0.26, s * 0.75, 1), 0.28, 0.072, "#8a4a40", "#b0705e", 4, flat=0.4)
        for dz, tall in ((0.10, 0.26), (0.0, 0.30), (-0.10, 0.30), (-0.20, 0.26)):
            spike("head", (1.00, s * 0.28, 0.98 + dz), (-0.8, s * 0.65, -0.35 + dz), tall, 0.085, mud, wet, 4, flat=0.45)
        tusk = [(1.26, s * 0.15, 0.70, 0.095), (1.38, s * 0.33, 0.645, 0.105), (1.50, s * 0.48, 0.70, 0.096), (1.58, s * 0.55, 0.86, 0.078), (1.58, s * 0.545, 1.04, 0.050), (1.52, s * 0.50, 1.22, 0.004)]
        tube("head", tusk, None, sides=7, colors=["#8a6a42", "#b8965e", "#dcbf86", "#eed9a8", "#f8ecc8", "#fffaea"])
        tube("head", [(1.22, s * 0.18, 0.74, 0.07), (1.32, s * 0.27, 0.70, 0.115), (1.37, s * 0.34, 0.69, 0.105)], mud, wet, 6, rough=0.06)
        tube("head", [(1.20, s * 0.265, 0.93, 0.012), (1.27, s * 0.235, 0.885, 0.026), (1.33, s * 0.215, 0.85, 0.008)], None, sides=5, glow=True, colors=[water[0], water[1], water[0]])
    for k in range(7):  # the mane goes on between the ears
        spike("head", (0.90 + 0.02 * k, (k - 3) * 0.05, 1.30), (-0.25, (k - 3) * 0.14, 1), 0.30 + 0.05 * (k % 3), 0.05, "#3f6a26", leaf, 4, flat=0.3, belly=0.45)
    grow("head", (0.86, 0, 1.0), 1.10)
    tube("tail_0", [(-0.96, 0, 1.00, 0.050), (-1.16, 0, 1.02, 0.040), (-1.27, 0, 1.16, 0.032), (-1.22, 0, 1.30, 0.025)], mud, root_, 6)
    for k in range(5):
        spike("tail_0", (-1.22, 0, 1.28), (-0.2 + 0.25 * (k - 2), 0.35 * math.sin(k * 2.4), 1), 0.24, 0.045, root_, leaf, 4, flat=0.5)
    joints["tail_0"], parents["tail_0"] = (-0.95, 0, 1.0), "body"
    for name, s in (("l", 1), ("r", -1)):
        leg, shin, back, hock = f"leg_front_{name}", f"shin_front_{name}", f"leg_{name}", f"shin_{name}"
        y = s * 0.33
        tube(leg, [(0.38, y * 0.8, 1.02, 0.20), (0.42, y * 1.08, 0.84, 0.215), (0.45, y * 1.15, 0.62, 0.155), (0.45, y * 1.15, 0.46, 0.11)], mud, wet, 7, rough=0.05)
        tube(leg, [(0.36, y * 1.35, 0.98, 0.055), (0.50, y * 1.55, 0.80, 0.060), (0.56, y * 1.45, 0.60, 0.042), (0.50, y * 1.30, 0.46, 0.018)], root_, pale, 6, rough=0.06)
        tube(leg, [(0.44, y * 1.74, 0.86, 0.010), (0.47, y * 1.66, 0.74, 0.028), (0.44, y * 1.52, 0.62, 0.008)], None, sides=5, glow=True, colors=[water[0], water[1], water[0]])
        tube(shin, [(0.45, y * 1.15, 0.54, 0.115), (0.47, y * 1.15, 0.44, 0.125), (0.48, y * 1.15, 0.24, 0.100), (0.48, y * 1.15, 0.12, 0.120)], mud, wet, 7, rough=0.05)
        joints[leg], joints[shin], parents[shin] = (0.40, y, 0.90), (0.45, y * 1.15, 0.50), leg
        tube(back, [(-0.66, y * 0.7, 0.98, 0.17), (-0.66, y * 0.98, 0.84, 0.215), (-0.60, y * 1.05, 0.66, 0.160), (-0.60, y * 1.05, 0.50, 0.10)], mud, wet, 7, rough=0.05)
        tube(back, [(-0.72, y * 1.25, 0.96, 0.045), (-0.60, y * 1.58, 0.78, 0.048), (-0.58, y * 1.45, 0.58, 0.018)], root_, pale, 6, rough=0.06)
        tube(hock, [(-0.60, y * 1.05, 0.57, 0.10), (-0.66, y * 1.05, 0.44, 0.115), (-0.70, y * 1.05, 0.26, 0.085), (-0.67, y * 1.05, 0.12, 0.105)], mud, wet, 7, rough=0.05)
        joints[back], joints[hock], parents[hock] = (-0.66, y, 0.88), (-0.60, y * 1.05, 0.53), back
        for part, x, w in ((shin, 0.50, y * 1.15), (hock, -0.65, y * 1.05)):
            for k in range(5):  # a collar of mud over the hoof
                a = k * math.tau / 5
                spike(part, (x + math.cos(a) * 0.08, w + math.sin(a) * 0.08, 0.20), (math.cos(a) * 0.6, math.sin(a) * 0.6, -1), 0.15, 0.05, mud, wet, 4)
            for d in (1, -1):
                chunk(part, (x + 0.045, w + d * 0.052, 0.065), (0.115, 0.050, 0.068), "#2b3038", "#6a7280", (0, 0, d * 0.12), 0.25, 1.15)
    return joints, parents


HEROES = {"glazomir": glazomir, "szkwalia": szkwalia, "perlosz": perlosz, "kettlo": kettlo, "rootusk": rootusk, "kettlo_olbrzym": giant}
os.makedirs(OUT, exist_ok=True)
for hero in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else HEROES):
    kit.start()
    joints, parents = HEROES[hero]()
    kit.finish(os.path.join(OUT, hero + ".glb"), joints, parents)
