"""Builds the models of heroes after their card pictures (art/karty): assets/models/heroes/<id>.glb.
Usage: blender -b --factory-startup -P tools/blender/make_heroes.py [-- id ...]
Names of the parts tell src/battle/hero_body.gd how to move them: body, head, arm_*, fore_*, leg_*, shin_*, cloth_*, hair_*, float_*, tail_*,
wing_*, hang_* (legs in the air), claw_*, leg_<number>_* (legs of a crab), spin, umbrella (an arm with it), frog (hops),
shards (grow with frozen wounds)."""
import math, os, random, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import chunk, grow, lit, lump, shade, solid, spike, stone, tube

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


HEROES = {"glazomir": glazomir, "kettlo": kettlo, "kettlo_olbrzym": giant}
os.makedirs(OUT, exist_ok=True)
for hero in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else HEROES):
    kit.start()
    joints, parents = HEROES[hero]()
    kit.finish(os.path.join(OUT, hero + ".glb"), joints, parents)
