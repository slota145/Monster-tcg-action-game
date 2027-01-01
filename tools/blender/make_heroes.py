"""Builds the models of heroes after their card pictures (art/karty): assets/models/heroes/<id>.glb.
Usage: blender -b --factory-startup -P tools/blender/make_heroes.py [-- id ...]
Names of the parts tell src/battle/hero_body.gd how to move them: body, head, arm_*, fore_*, leg_*, shin_*, cloth_*, hair_*, float_*, tail_*,
wing_*, hang_* (legs in the air), claw_*, leg_<number>_* (legs of a crab), spin, umbrella (an arm with it), frog (hops),
shards (grow with frozen wounds)."""
import math, os, random, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import chunk, grow, hand, lean, lit, lump, plate, shade, sheet, skirt, solid, spike, stone, tube

from guests import fulmi, giant, kettlo, velmo
from wave3 import basalda, rimvald
from wave4 import glimra

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "models", "heroes")
FIRE = ["#fff0a0", "#ffd95a", "#ffb02e", "#ff7a1c", "#e8481a"]


def flame(part, root, way, tall, fat, bend=0.0, colors=FIRE):
    """A tongue of fire: thick near the root, then a sharp, bent tip."""
    x, y, z = root
    points = []
    for t, r in ((0, 0.8), (0.2, 1.0), (0.45, 0.8), (0.72, 0.42), (1.0, 0.02)):
        s = math.sin(t * math.pi * 1.5) * bend
        points.append((x + way[0] * tall * t - s, y + way[1] * tall * t + s * 0.5, z + way[2] * tall * t, fat * r))
    tube(part, points, None, sides=5, flat=0.7, glow=True, colors=colors, turn=random.uniform(0, 1))


def iskrak():
    coat, edge, lining = "#7d1c20", "#ac3226", "#3a0f1c"
    vest, cloth, coal, pale = "#4a1a1e", "#221d2a", "#1d1a22", "#57525c"
    # legs
    for s, y in (("l", 0.125), ("r", -0.125)):
        tube(f"leg_{s}", [(0, y * 0.9, 0.84, 0.115), (0.02, y * 1.05, 0.66, 0.105), (0.02, y * 1.15, 0.47, 0.08)], cloth, "#2e2735", 7)
        lump(f"shin_{s}", (0.055, y * 1.15, 0.46), (0.07, 0.075, 0.085), coal, pale, 1, 0.04)
        tube(f"shin_{s}", [(0.01, y * 1.15, 0.47, 0.082), (-0.01, y * 1.2, 0.30, 0.078), (-0.005, y * 1.2, 0.22, 0.07)], cloth, None, 7)
        tube(f"shin_{s}", [(0, y * 1.2, 0.08, 0.082), (-0.01, y * 1.2, 0.19, 0.08), (-0.02, y * 1.2, 0.27, 0.112)], "#1b171d", "#4a4048", 7)  # boot
        foot = [(-0.10, 0.065), (0.10, 0.076), (0.22, 0.066), (0.28, 0.03)]
        for low, high, inset, color, top in ((0.0, 0.03, 0.0, "#120f14", None), (0.03, 0.13, 0.010, "#1f1a20", "#453c44")):
            base = [(x, w) for x, w in foot] + [(x, -w) for x, w in reversed(foot)]
            n = len(base)
            drop = lambda x: max(0.07, high - max(0, x) * 0.22) if high > 0.1 else high
            v = [(x - inset * (1 if x > 0 else -1), y * 1.2 + w * 1.02, low) for x, w in base] + [(x * 0.92, y * 1.2 + w * 0.82, drop(x)) for x, w in base]
            solid(f"shin_{s}", v, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], color, top)
        stone(f"shin_{s}", (0.21, y * 1.2, 0.085), (0.055, 0.050, 0.030), "#2c2730", "#4e4852", 0.5, (0, 0.35, 0), detail=1)
    # trunk: a vest under an open coat
    def ring(z, rx, ry, a0, a1, n, x=0.0, wave=0.0, hem=None):
        row = []
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / (n - 1))
            k = 1 + (wave if i % 2 else -wave)
            row.append((x + math.cos(a) * rx * k, math.sin(a) * ry * k, z + (hem[i % len(hem)] if hem else 0)))
        return row
    tube("body", [(0, 0, 0.74, 0.165), (0, 0, 0.90, 0.175), (0.005, 0, 1.12, 0.215), (-0.005, 0, 1.28, 0.20), (0, 0, 1.37, 0.12), (0.01, 0, 1.42, 0.08)], "#3b1519", "#5c2424", 10, 0.9)
    for y in (-1, 1):  # points of the vest
        solid("body", [(0.172, y * 0.005, 0.86), (0.135, y * 0.13, 0.86), (0.175, y * 0.07, 0.70), (0.12, y * 0.02, 0.8)], [(0, 2, 1)[::y]], vest)
    sheet("body", [ring(1.36, 0.13, 0.17, 38, 322, 11), ring(1.27, 0.20, 0.30, 30, 330, 11), ring(1.08, 0.205, 0.245, 27, 333, 11), ring(0.86, 0.175, 0.185, 32, 328, 11)], coat, edge, 0.03, lining)
    for s in (1, -1):
        # a broad lapel, folded outwards, with a light edge
        a = [(0.155, s * 0.07, 1.37), (0.19, s * 0.185, 1.28), (0.205, s * 0.195, 1.16), (0.222, s * 0.105, 0.90)]
        b = [(0.19, s * 0.06, 1.33), (0.236, s * 0.10, 1.2)]
        v = [a[0], a[1], a[2], a[3], b[1]]
        fan = [(4, 0, 1), (4, 1, 2), (4, 2, 3), (4, 3, 0)]
        solid("body", v, [f if s < 0 else f[::-1] for f in fan] , "#8a2420", "#a83a2a")
    lump("body", (-0.01, 0.285, 1.275), (0.13, 0.13, 0.12), coat, edge, 1, 0.04)
    lump("body", (-0.01, -0.285, 1.275), (0.13, 0.13, 0.12), coat, edge, 1, 0.04)
    # the high collar: low behind the head, two long points in front
    n = 11
    low, mid, top = [], [], []
    for i in range(n):
        a = math.radians(50 + (310 - 50) * i / (n - 1))
        front = abs(i - (n - 1) / 2) / ((n - 1) / 2)
        low.append((math.cos(a) * 0.125, math.sin(a) * 0.15, 1.345))
        mid.append((-0.015 + math.cos(a) * 0.19, math.sin(a) * 0.225, 1.42))
        reach = 0.255 + 0.10 * front ** 2
        top.append((-0.03 + math.cos(a) * reach, math.sin(a) * reach * 1.12, 1.475 + 0.185 * front ** 2.5 + (0.015 if i % 2 else 0)))
    sheet("body", [top, mid, low], "#8d2022", "#e0603a", 0.03, "#571522")
    # four tails of the coat, pleated, with a torn hem
    for name, a0, a1, back in (("cloth_fl", 30, 104, 0), ("cloth_bl", 96, 178, 1), ("cloth_br", 182, 264, 1), ("cloth_fr", 256, 330, 0)):
        m = 6
        hem = [0.05, -0.06, 0.03, -0.09, 0.05, -0.02] if back else [0.10, 0.0, 0.05, -0.05, 0.03, -0.03]
        k = 0.012 if back else 0
        sheet(name, [ring(0.89, 0.19 + k, 0.205 + k, a0, a1, m), ring(0.66, 0.27 + k, 0.285 + k, a0, a1, m, -0.02, 0.03),
            ring(0.42, 0.37 + k, 0.36 + k, a0, a1, m, -0.05 - back * 0.03, 0.05), ring(0.22, 0.46 + k, 0.43 + k, a0, a1, m, -0.08 - back * 0.07, 0.07, hem)], "#5c141c", "#a32b26", 0.026, lining)
    # arms: l hangs, bent; r holds an ember on an open hand
    tube("arm_l", [(-0.01, 0.27, 1.30, 0.095), (-0.02, 0.345, 1.15, 0.092), (-0.03, 0.40, 1.00, 0.078)], coat, "#b03428", 7)
    tube("fore_l", [(-0.03, 0.40, 1.01, 0.08), (0.06, 0.43, 0.87, 0.088), (0.10, 0.44, 0.80, 0.10)], coat, "#a32b26", 7)
    tube("fore_l", [(0.065, 0.432, 0.865, 0.118), (0.115, 0.445, 0.775, 0.132)], "#8a2622", "#b8442e", 7)
    hand("fore_l", (0.145, 0.45, 0.715), -1, [(0.35, 0.35, -0.85), (0.5, 0.0, -0.85), (0.35, -0.35, -0.85), (0.9, -0.3, -0.2)])
    tube("arm_r", [(-0.01, -0.27, 1.30, 0.095), (-0.02, -0.35, 1.14, 0.092), (-0.02, -0.41, 1.00, 0.078)], coat, "#b03428", 7)
    tube("fore_r", [(-0.03, -0.41, 1.00, 0.08), (0.13, -0.46, 1.04, 0.088), (0.22, -0.49, 1.075, 0.10)], coat, "#a32b26", 7, side=(0, 0, 1))
    tube("fore_r", [(0.15, -0.467, 1.047, 0.118), (0.255, -0.50, 1.085, 0.132)], "#8a2622", "#b8442e", 7, side=(0, 0, 1))
    hand("fore_r", (0.325, -0.52, 1.10), 1, [(0.8, 0.45, 0.35), (0.95, 0.0, 0.35), (0.8, -0.45, 0.35), (0.1, 0.9, 0.5)], "#3a2a2c", "#8a5238")
    # the ember over the hand
    at = (0.37, -0.53, 1.37)
    lump("float_ember", at, (0.092, 0.092, 0.092), lit("#ff9a24"), lit("#ffe27a"), 1, 0.0, glow=True)
    for d in ((1, 0.2, 0.35), (-0.3, 1, 0.3), (-0.3, -1, 0.3), (0.3, 0.1, -1), (-0.1, 0.0, 1), (-1, 0, -0.1), (0.6, 0.75, -0.3), (0.6, -0.75, -0.3)):  # pieces of coal, fire in the cracks
        plate("float_ember", [at[k] + d[k] * 0.088 for k in range(3)], d, (0.072, 0.072), 0.016, coal, "#5a3a34", 5, random.random())
    for i, (dx, dy, t) in enumerate(((-0.03, 0, 0.36), (-0.06, 0.07, 0.24), (-0.05, -0.07, 0.27))):
        flame("float_ember", (at[0] + dx, at[1] + dy, at[2] + 0.02), (-0.2, 0, 1), t, 0.085, 0.03)
    # head: a smooth piece of coal with narrow eyes, no mouth
    def skull(p):
        k = 1 + 0.30 * min(0, p[2] + 0.1)  # towards the chin
        return (p[0] * k + (0.10 * max(0, -p[2]) if p[0] > 0 else 0), p[1] * k, p[2])
    c = (0.03, 0, 1.60)
    lump("head", c, (0.225, 0.215, 0.235), coal, pale, 2, 0.03, shape=skull)
    for s in (1, -1):
        inner, outer = (0.272, s * 0.026, 1.595), (0.176, s * 0.192, 1.70)
        up, down = (0.236, s * 0.105, 1.694), (0.256, s * 0.112, 1.588)
        front = (0.266, s * 0.10, 1.645)
        ring4 = [inner, up, outer, down]
        solid("head", ring4 + [front], [((i + 1) % 4, i, 4) if s > 0 else (i, (i + 1) % 4, 4) for i in range(4)], None, glow=True, colors=["#ffb52e", "#ffc845", "#ff9a24", "#ffc845", "#fffbd8"])
    for i in range(8):  # a broken edge of coal under the flames, never over the eyes
        a = math.radians(50 + i * 260 / 7)
        lump("head", (0.01 + math.cos(a) * 0.15, math.sin(a) * 0.16, 1.765 - 0.02 * (i % 2)), (0.06, 0.06, 0.06), coal, "#6a646e", 1, 0.12)
    lump("head", (-0.01, 0, 1.755), (0.185, 0.175, 0.13), lit("#ffc040"), lit("#fff2a8"), 2, 0.05, glow=True)  # all tongues grow from one glow
    # hair of fire, in groups that flicker by themselves
    hot, red = FIRE, ["#ffe27a", "#ffb52e", "#ff8a1c", "#f0581a", "#d03a10"]
    hair = {
        "hair_0": [((0.09, 0.02, 1.80), (-0.05, 0.05, 1), 0.34, 0.115, hot), ((0.06, 0.11, 1.77), (-0.05, 0.28, 1), 0.30, 0.10, hot), ((0.06, -0.11, 1.77), (-0.05, -0.28, 1), 0.27, 0.10, hot)],
        "hair_1": [((-0.03, 0.03, 1.80), (-0.25, 0.05, 1), 0.66, 0.165, hot), ((-0.04, -0.09, 1.78), (-0.28, -0.2, 1), 0.48, 0.14, hot)],
        "hair_2": [((-0.05, 0.14, 1.72), (-0.35, 0.42, 1), 0.46, 0.14, red), ((-0.10, 0.16, 1.60), (-0.5, 0.5, 0.9), 0.30, 0.11, red)],
        "hair_3": [((-0.05, -0.15, 1.72), (-0.35, -0.46, 1), 0.40, 0.14, red), ((-0.10, -0.16, 1.60), (-0.5, -0.5, 0.9), 0.28, 0.11, red)],
        "hair_4": [((-0.13, 0.0, 1.73), (-0.62, 0.0, 0.85), 0.52, 0.17, red), ((-0.16, 0.04, 1.59), (-0.85, 0.12, 0.5), 0.32, 0.14, red)],
    }
    for part, tongues in hair.items():
        for root, way, tall, fat, colors in tongues:
            flame(part, root, way, tall, fat, random.choice((-1, 1)) * 0.10 * tall, colors)
    joints = {"body": (0, 0, 0.80), "head": (0, 0, 1.42), "float_ember": at}
    parents = {"head": "body", "fore_l": "arm_l", "fore_r": "arm_r", "float_ember": "fore_r"}
    for s, y in (("l", 1), ("r", -1)):
        joints.update({f"arm_{s}": (-0.01, y * 0.27, 1.27), f"leg_{s}": (0, y * 0.11, 0.80), f"shin_{s}": (0.01, y * 0.132, 0.47)})
        parents.update({f"arm_{s}": "body", f"shin_{s}": f"leg_{s}"})
    joints["fore_l"], joints["fore_r"] = (-0.03, 0.40, 1.0), (-0.02, -0.41, 1.0)
    for name, x, y in (("cloth_fl", 0.10, 0.15), ("cloth_bl", -0.15, 0.10), ("cloth_br", -0.15, -0.10), ("cloth_fr", 0.10, -0.15)):
        joints[name], parents[name] = (x, y, 0.88), "body"
    for name, tongues in hair.items():
        joints[name], parents[name] = tongues[0][0], "head"
    return joints, parents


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


def switka():
    dim, fur, white = "#b39a7c", "#e6d4b2", "#fff6e0"
    joint, vein = "#7a5a48", "#cfae74"
    tube("body", [(0, 0, 0.84, 0.06), (0, 0, 0.92, 0.145), (0, 0, 1.02, 0.155), (0.01, 0, 1.14, 0.105), (0.02, 0, 1.28, 0.145), (0, 0, 1.42, 0.13)], fur, white, 8, 0.85)
    lump("body", (0.0, 0, 1.43), (0.19, 0.225, 0.12), fur, white, 2, 0.05)
    for k, (z, r, tall, n) in enumerate(((1.475, 0.14, 0.17, 10), (1.43, 0.17, 0.22, 11), (1.36, 0.15, 0.22, 10))):  # a thick, soft collar
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau
            if k == 0 and math.cos(a) > 0.1:
                continue  # nothing in front of the face
            spike("body", (math.cos(a) * r, math.sin(a) * r * 1.2, z), (math.cos(a) * 0.9, math.sin(a) * 0.9, (0.10, -0.75, -1.5)[k]), tall, 0.105, "#cbb188", white, 5, flat=0.5, belly=0.5)
    for k, (z, r, tall, n) in enumerate(((1.04, 0.115, 0.17, 9), (0.95, 0.125, 0.16, 9))):  # fur on the hips
        for i in range(n):
            a = (i + 0.5 * k) / n * math.tau
            spike("body", (math.cos(a) * r, math.sin(a) * r * 1.1, z), (math.cos(a) * 0.45, math.sin(a) * 0.45, -1), tall * 0.75, 0.060, "#dcc8a2", white, 4, flat=0.4, belly=0.45)
    # head: a pale heart with great eyes
    lump("head", (0.03, 0, 1.68), (0.165, 0.18, 0.175), fur, white, 2, 0.04, shape=lambda p: (p[0], p[1] * (1 + 0.32 * min(0, p[2] + 0.2)), p[2]))
    tube("head", [(0.07, 0, 1.63, 0.135), (0.11, 0, 1.565, 0.085), (0.135, 0, 1.51, 0.012)], fur, white, 7)  # the face narrows to the chin
    for a, z, tall in ((-50, 1.74, 0.19), (0, 1.76, 0.20), (50, 1.74, 0.19), (-28, 1.66, 0.19), (28, 1.66, 0.19), (0, 1.60, 0.18)):  # tufts on the back of the head
        a = math.radians(180 + a)
        spike("head", (0.03 + math.cos(a) * 0.125, math.sin(a) * 0.135, z), (math.cos(a) * 0.38, math.sin(a) * 0.38, -1), tall, 0.085, "#e2d0ac", white, 5, flat=0.25, belly=0.4, side=(-math.sin(a), math.cos(a), 0))
    for s in (1, -1):
        lump("head", (0.120, s * 0.092, 1.700), (0.068, 0.078, 0.092), "#8a4456", None, 2, 0)
        lump("head", (0.136, s * 0.094, 1.702), (0.064, 0.066, 0.080), lit("#b8486a"), lit("#f49ab4"), 2, 0, glow=True)
        lump("head", (0.192, s * 0.078, 1.738), (0.014, 0.020, 0.022), "#ffffff", None, 1, 0, glow=True)
        # feathered antennae
        line = []
        for i in range(10):
            t = i / 9
            line.append((0.06 - 0.02 * t, s * (0.07 + 0.34 * t ** 0.8 - 0.05 * t ** 3), 1.82 + 0.20 * t + 0.26 * t ** 2.2, 0.018 - 0.013 * t))
        tube("head", line, joint, vein, 4)
        for i in range(1, 10):  # a dense comb, shorter to the tip
            x, y, z, _ = line[i]
            for side in (1, -1):
                spike("head", (x, y, z), (0.0, s * side * (0.95 if side > 0 else 0.75), 0.15 if side > 0 else 0.85), 0.185 - 0.013 * i, 0.022, vein, "#f2dfb0", 3, belly=0.4)
    grow("head", (0, 0, 1.54), 1.18)
    joints, parents = {"body": (0, 0, 1.05), "head": (0, 0, 1.52)}, {"head": "body"}
    # the lantern in the belly
    bands = [(-0.08, 1.02, 0.09), (-0.17, 0.93, 0.155), (-0.26, 0.82, 0.19), (-0.33, 0.70, 0.19), (-0.39, 0.58, 0.165), (-0.43, 0.48, 0.115), (-0.445, 0.43, 0.05)]
    tube("tail_0", [(x, 0, z, r) for x, z, r in bands], None, sides=8, glow=True, colors=[lit(x) for x in ("#b87434", "#e09a48", "#f2b864", "#ffd98a", "#ffe9a8", "#fff2c0", "#fff6d2")])
    for i in (1, 2, 3, 4):
        x, z, r = bands[i]
        tube("tail_0", [(x + 0.005, 0, z + 0.009, r * 1.025), (x - 0.005, 0, z - 0.009, r * 1.025)], None, sides=8, glow=True, colors=[lit("#d08a3c")] * 2)
    joints["tail_0"], parents["tail_0"] = (-0.06, 0, 1.02), "body"
    # wings: three rings of colour from the root to a ragged edge
    upper = [(0.30, 1.70), (0.62, 1.98), (1.00, 2.20), (1.30, 2.28), (1.44, 2.16), (1.40, 1.88), (1.26, 1.62), (1.10, 1.42), (0.86, 1.28), (0.48, 1.30)]
    lower = [(0.45, 1.27), (0.80, 1.24), (1.06, 1.12), (1.14, 0.92), (1.04, 0.74), (0.90, 0.66), (0.76, 0.52), (0.58, 0.55), (0.40, 0.66), (0.22, 0.92)]
    for name, s in (("l", 1), ("r", -1)):
        for part, root, edge, back in ((f"wing_t_{name}", (0.11, 1.42), upper, 0.34), (f"wing_b_{name}", (0.10, 1.24), lower, 0.30)):
            def at(p, lift=0.0):
                far = math.hypot(p[0] - root[0], p[1] - root[1])
                return (-0.10 - back * far + lift + (0.02 if part.startswith("wing_b") else 0.05) * (1 - far), s * p[0], p[1])
            verts, paint = [at(root)], [lit("#d9b878")]
            for k, tone in ((0.45, "#f3e7bd"), (0.72, "#fdf5d6"), (0.86, None), (1.0, "#f2e0a6")):
                for i, p in enumerate(edge):
                    q = [root[j] + (p[j] - root[j]) * k for j in (0, 1)]
                    verts.append(at(q, 0.02 * (1 if i % 2 else -1) * k))
                    paint.append(lit(tone or ("#e9c374" if i % 4 in (1, 2) else "#faefc6")))  # amber only in patches
            n = len(edge)
            faces = [(0, 1 + i, 2 + i) for i in range(n - 1)]
            for r in range(3):
                faces += [(1 + r * n + i, 1 + (r + 1) * n + i, 2 + (r + 1) * n + i, 2 + r * n + i) for i in range(n - 1)]
            solid(part, verts, faces if s < 0 else [f[::-1] for f in faces], None, colors=paint, jitter=0.03, glow=True, facets=True)
            for i in range(0, n, 1 if part.startswith("wing_t") else 2):  # veins
                far = [root[j] + (edge[i][j] - root[j]) * 0.95 for j in (0, 1)]
                thick = 0.03 if i == 0 or (part.startswith("wing_t") and i < 3) else 0.012
                tube(part, [(*at(root), thick), (*at(far), thick * 0.4)], vein, "#e6cc94", 4, side=(1, 0, 0))
            if part.startswith("wing_t"):  # the eye of the wing, seen from both sides
                lump(part, at((0.92, 1.80)), (0.045, 0.135, 0.135), "#d8b050", "#f0d488", 2, 0)
                lump(part, at((0.92, 1.80)), (0.065, 0.11, 0.11), "#b8466a", "#ee8fa8", 2, 0)
            joints[part], parents[part] = at(root), "body"
        for part, y, z, big in ((f"arm_{name}", 0.19, 1.36, 1.0), (f"arm_low_{name}", 0.14, 1.20, 0.82)):
            fore = part.replace("arm", "fore")
            elbow, wrist = (0.04, s * (y + 0.15 * big), z - 0.24 * big), (0.24 * big, s * (y + 0.24 * big), z - 0.36 * big)
            tube(part, [(0, s * y, z, 0.062 * big), (*[(a + b) / 2 for a, b in zip((0, s * y, z), elbow)], 0.055 * big), (*elbow, 0.036 * big)], fur, white, 6)
            lump(part, elbow, (0.04 * big,) * 3, joint, "#a5806a", 1, 0.03)
            tube(fore, [(*elbow, 0.036 * big), (*[(a + b) / 2 for a, b in zip(elbow, wrist)], 0.05 * big), (*wrist, 0.028 * big)], fur, white, 6)
            lump(fore, wrist, (0.032 * big,) * 3, joint, "#a5806a", 1, 0.03)
            for d in (-0.4, 0, 0.4):
                spike(fore, wrist, (1, s * 0.25 + d, -0.35), 0.16 * big, 0.022, fur, joint, 4)
            joints[part], joints[fore] = (0, s * y, z), elbow
            parents[part], parents[fore] = "body", part
        leg = f"hang_{name}"
        y = s * 0.095
        tube(leg, [(0, y, 1.00, 0.10), (0.03, y * 1.1, 0.84, 0.105), (0.06, y * 1.1, 0.66, 0.055)], fur, white, 7)
        for i in range(5):
            a = i * math.tau / 5 + 0.3
            spike(leg, (0.02 + math.cos(a) * 0.075, y * 1.1 + math.sin(a) * 0.075, 0.90 - 0.05 * (i % 2)), (math.cos(a) * 0.35, math.sin(a) * 0.35, -1), 0.17, 0.055, "#cbb188", fur, 4, flat=0.5, belly=0.45)
        lump(leg, (0.075, y * 1.1, 0.645), (0.05, 0.05, 0.055), joint, "#c9a98c", 1, 0.03)
        tube(leg, [(0.06, y * 1.1, 0.64, 0.052), (0.01, y * 1.1, 0.52, 0.062), (-0.05, y * 1.1, 0.36, 0.032)], fur, white, 6)
        lump(leg, (-0.05, y * 1.1, 0.35), (0.036,) * 3, joint, "#a5806a", 1, 0.03)
        for d in (-0.3, 0.3):
            spike(leg, (-0.05, y * 1.1, 0.34), (0.5, d, -1), 0.17, 0.03, white, joint, 4)
        joints[leg], parents[leg] = (0, y, 0.96), "body"
    return joints, parents


def zgliszcz():
    char, bark, ash = "#1c1719", "#38302f", "#766a68"
    bone, pale, hot, violet = "#a89878", "#f4ead0", ["#ffd25a", "#ff8a24", "#f2521a"], "#8a3cf0"

    def crack(part, points, fat=0.022):
        """Embers between the plates: yellow inside, dark red at the ends."""
        tube(part, [(*p, fat * (0.35 if i in (0, len(points) - 1) else 1)) for i, p in enumerate(points)], None, sides=4, glow=True, colors=[lit("#b82c0c") if i in (0, len(points) - 1) else lit("#ffb83a" if i == len(points) // 2 else "#ff7420") for i in range(len(points))], side=(0.2, 0.9, 0.3))

    # trunk: bundles of burnt wood, leaning forward
    tube("body", [(-0.02, 0, 0.98, 0.19), (0.0, 0, 1.18, 0.175), (0.05, 0, 1.46, 0.31), (0.05, 0, 1.68, 0.33), (0.09, 0, 1.84, 0.15), (0.15, 0, 1.94, 0.11)], char, bark, 9, 0.72)
    for s in (1, -1):
        for i, (z, y, big) in enumerate(((1.66, 0.15, 1.0), (1.55, 0.16, 1.0), (1.43, 0.13, 0.85))):  # ribs of bark
            stone("body", (0.215 - i * 0.02, s * y, z), (0.095, 0.15 * big, 0.055), bark, ash, 0.5, (s * 0.35, 0, s * 0.35), detail=2)
        for i in range(3):
            stone("body", (0.125 - i * 0.012, s * 0.065, 1.30 - i * 0.085), (0.05, 0.06, 0.038), bark, ash, 0.5, detail=1)
        tube("body", [(-0.16, s * 0.10, 1.10, 0.06), (-0.17, s * 0.17, 1.42, 0.10), (-0.12, s * 0.22, 1.74, 0.07)], char, ash, 5)
    for points, fat in (([(0.285, 0.01, 1.60), (0.290, 0.09, 1.605), (0.272, 0.16, 1.615), (0.20, 0.27, 1.66)], 0.024), ([(0.285, -0.01, 1.50), (0.280, -0.10, 1.490), (0.255, -0.17, 1.50), (0.19, -0.25, 1.54)], 0.022),
            ([(0.265, 0.0, 1.49), (0.262, 0.10, 1.485), (0.20, 0.20, 1.49)], 0.016), ([(0.280, 0.0, 1.61), (0.278, -0.10, 1.605), (0.22, -0.18, 1.61)], 0.015), ([(0.22, 0.01, 1.36), (0.205, 0.09, 1.355), (0.16, 0.16, 1.37)], 0.014)):
        crack("body", points, fat)
    crack("body", [(0.255, 0.01, 1.75), (0.292, -0.015, 1.64), (0.298, 0.02, 1.53), (0.262, -0.012, 1.41), (0.175, 0.0, 1.30)], 0.030)
    # a mantle of ash feathers on the back and shoulders
    for k, (z, r, tall, n) in enumerate(((1.84, 0.20, 0.34, 6), (1.72, 0.31, 0.42, 8), (1.56, 0.28, 0.32, 5))):
        for i in range(n):
            a = math.radians(84 + 192 * (i + 0.5 * (k % 2)) / (n - 0.5)) + random.uniform(-0.12, 0.12)
            on_shoulder = abs(math.sin(a))
            spike("body", (0.02 + math.cos(a) * r * 0.75, math.sin(a) * r * 1.2, z), (math.cos(a) - 0.25, math.sin(a) * 0.95, (1.0, 0.45, -0.45)[k] + random.uniform(-0.25, 0.25)), tall * random.uniform(0.55, 1.0) * (0.8 + 0.5 * on_shoulder), random.uniform(0.06, 0.10), "#35303a", random.choice(("#7a7078", "#8d848a", "#655c66")), 4, flat=0.5, belly=random.uniform(0.25, 0.55))
    # cloth around the hips
    cloth, rag = "#3a2d28", "#75604e"
    sheet("body", [skirt(1.10, 0.185, 0.225, 0, 330, 12), skirt(1.00, 0.215, 0.255, 0, 330, 12)], rag, "#8a745e", 0.03, cloth)
    sheet("body", [skirt(1.05, 0.215, 0.25, 20, 350, 12), skirt(0.95, 0.235, 0.27, 20, 350, 12)], cloth, rag, 0.03, cloth)
    wrap = lambda drop: [(math.cos(math.radians(a)) * (0.235 + drop * 0.25), math.sin(math.radians(a)) * (0.272 + drop * 0.25), 1.09 - 0.16 * (a + 70) / 200 - drop) for a in range(-70, 131, 20)]
    sheet("body", [wrap(0.0), wrap(0.13)], "#5a4638", "#9a8266", 0.03, cloth)  # one end thrown across
    joints, parents = {"body": (0, 0, 1.0), "head": (0.12, 0, 1.90)}, {"head": "body"}
    for name, a0, a1, x, y in (("cloth_fl", 22, 92, 0.12, 0.14), ("cloth_bl", 86, 182, -0.14, 0.10), ("cloth_br", 178, 274, -0.14, -0.10), ("cloth_fr", 268, 338, 0.12, -0.14)):
        sheet(name, [skirt(0.99, 0.215, 0.25, a0, a1, 6), skirt(0.82, 0.265, 0.30, a0, a1, 6, -0.01, 0.03), skirt(0.64, 0.30, 0.335, a0, a1, 6, -0.02, 0.06, (0.05, -0.08, 0.02, -0.10, 0.04, -0.05))], cloth, rag, 0.022, "#241c1c")
        joints[name], parents[name] = (x, y, 1.0), "body"
    sheet("cloth_f", [[(0.235, -0.13, 1.02), (0.265, 0, 1.03), (0.235, 0.13, 1.02)], [(0.28, -0.12, 0.80), (0.315, 0, 0.79), (0.28, 0.12, 0.80)], [(0.29, -0.09, 0.58), (0.33, 0.01, 0.55), (0.29, 0.09, 0.60)], [(0.29, -0.05, 0.50), (0.32, 0.0, 0.38), (0.29, 0.04, 0.47)]], "#2e2422", "#6a5646", 0.02, cloth)
    joints["cloth_f"], parents["cloth_f"] = (0.22, 0, 1.0), "body"
    # the skull of a deer: short and broad, great empty eyes, a hole for the nose
    lump("head", (0.25, 0, 2.06), (0.195, 0.175, 0.16), bone, pale, 2, 0.03)
    tube("head", [(0.30, 0, 2.06, 0.150), (0.40, 0, 1.99, 0.135), (0.485, 0, 1.91, 0.104), (0.545, 0, 1.835, 0.075), (0.560, 0, 1.800, 0.050)], bone, pale, 8, 0.80)
    tube("head", [(0.25, 0, 1.94, 0.105), (0.36, 0, 1.86, 0.090), (0.465, 0, 1.775, 0.055)], "#6b5c48", bone, 6, 0.55)
    for s in (1, -1):  # two narrow slits of a nose
        stone("head", (0.545, s * 0.032, 1.905), (0.045, 0.019, 0.070), "#1a1220", None, 0.8, (s * -0.16, -0.75, 0), detail=1)
    for s in (1, -1):
        stone("head", (0.370, s * 0.100, 2.070), (0.070, 0.070, 0.074), "#140c1c", None, 0.9, detail=2)
        lump("head", (0.396, s * 0.110, 2.066), (0.042, 0.044, 0.042), lit("#8a2cff"), lit("#b468ff"), 2, 0, glow=True)
        lump("head", (0.438, s * 0.114, 2.078), (0.012, 0.019, 0.019), "#f0d8ff", None, 1, 0, glow=True)
        spike("head", (0.30, s * 0.135, 1.985), (0.8, -s * 0.15, -0.55), 0.24, 0.038, bone, pale, 4)  # cheek
        for d in (0.0, 0.034, 0.068):
            spike("head", (0.545 - d, s * 0.042, 1.790 + d * 0.5), (0.12, 0, -1), 0.075, 0.016, pale, None, 4)
        horn = [(0.19, s * 0.09, 2.15, 0.058), (0.13, s * 0.25, 2.24, 0.052), (0.09, s * 0.43, 2.30, 0.048), (0.09, s * 0.57, 2.42, 0.040), (0.13, s * 0.63, 2.58, 0.030)]
        tube("head", horn, "#4a342c", "#7a5a48", 6)
        tube("head", [(0.13, s * 0.63, 2.57, 0.030), (0.17, s * 0.645, 2.68, 0.024), (0.22, s * 0.62, 2.80, 0.003)], None, sides=5, glow=True, colors=[hot[2], hot[1], hot[0]])
        for root, tip, ember in (((0.10, s * 0.38, 2.28), (0.16, s * 0.38, 2.54), False), ((0.09, s * 0.52, 2.37), (0.10, s * 0.78, 2.50), True), ((0.14, s * 0.22, 2.22), (0.24, s * 0.26, 2.40), False), ((0.09, s * 0.47, 2.33), (-0.08, s * 0.60, 2.44), True)):
            mid = [root[i] * 0.45 + tip[i] * 0.55 - (0.03 if i == 2 else 0) for i in range(3)]
            tube("head", [(*root, 0.036), (*mid, 0.027)] + ([] if ember else [(*tip, 0.004)]), "#4a342c", "#7a5a48", 5, side=(1, 0, 0.2))
            if ember:
                tube("head", [(*mid, 0.027), (*tip, 0.003)], None, sides=5, glow=True, colors=[hot[2], hot[0]], side=(1, 0, 0.2))
    grow("head", (0.14, 0, 1.96), 1.10)
    for name, s in (("l", 1), ("r", -1)):
        arm, fore, leg, shin = f"arm_{name}", f"fore_{name}", f"leg_{name}", f"shin_{name}"
        stone(arm, (0.03, s * 0.43, 1.68), (0.17, 0.15, 0.16), bark, ash, 0.6, (s * -0.5, 0, 0))
        stone(arm, (0.02, s * 0.52, 1.55), (0.13, 0.09, 0.16), char, ash, 0.6, (s * 0.2, 0, 0))
        crack(arm, [(0.13, s * 0.38, 1.80), (0.19, s * 0.45, 1.72), (0.165, s * 0.53, 1.66)], 0.02)
        tube(arm, [(0.02, s * 0.46, 1.60, 0.10), (0.02, s * 0.55, 1.42, 0.105), (0.02, s * 0.60, 1.22, 0.07)], char, bark, 6)
        tube(fore, [(0.02, s * 0.60, 1.24, 0.075), (0.10, s * 0.645, 1.08, 0.10), (0.18, s * 0.68, 0.88, 0.06)], char, ash, 6)
        chunk(arm, (0.09, s * 0.57, 1.42), (0.045, 0.075, 0.13), bark, ash, (0, -0.1, s * 0.3), 0.4)  # plates of bark
        chunk(arm, (-0.05, s * 0.60, 1.36), (0.05, 0.07, 0.15), char, ash, (0, 0.1, s * -0.3), 0.4)
        chunk(fore, (0.185, s * 0.66, 1.03), (0.040, 0.075, 0.13), bark, ash, (0, -0.35, s * 0.2), 0.4)
        spike(fore, (-0.03, s * 0.60, 1.22), (-1, s * 0.15, 0.45), 0.20, 0.050, bark, ash, 4)  # splinters of the elbow
        spike(fore, (0.00, s * 0.63, 1.10), (-0.30, s * 0.12, 1), 0.30, 0.05, bark, ash, 4)
        spike(fore, (0.06, s * 0.71, 1.06), (-0.10, s * 0.25, 1), 0.24, 0.045, bark, ash, 4)
        crack(fore, [(0.125, s * 0.715, 1.16), (0.17, s * 0.735, 1.06), (0.18, s * 0.725, 0.97)], 0.02)
        stone(fore, (0.20, s * 0.69, 0.82), (0.075, 0.085, 0.07), bark, ash, 0.6, detail=1)
        for dx, dy in ((0.35, 0.55), (0.55, 0.15), (0.50, -0.25), (0.05, -0.75)):
            a = (0.20 + dx * 0.11, s * (0.69 + dy * 0.11), 0.79)
            b = (0.22 + dx * 0.26, s * (0.69 + dy * 0.22), 0.68)
            tube(fore, [(*a, 0.033), (*b, 0.027)], bark, ash, 5)
            tip = (b[0] + 0.02, b[1] - s * dy * 0.08, b[2] - 0.23)
            tube(fore, [(*b, 0.036), (b[0] + 0.050, b[1] - s * dy * 0.01, b[2] - 0.08, 0.030), (b[0] + 0.055, b[1] - s * dy * 0.04, b[2] - 0.16, 0.017), (*tip, 0.001)], None, sides=5, glow=True, side=(0, 1, 0), colors=[lit(x) for x in ("#5a1cc4", "#8a3cf4", "#a860ff", "#dcb4ff")])
        y = s * 0.17
        tube(leg, [(0, y * 0.8, 1.02, 0.13), (0.05, y * 1.05, 0.78, 0.125), (0.07, y * 1.15, 0.56, 0.08)], char, bark, 7)
        stone(leg, (0.12, y * 1.1, 0.76), (0.06, 0.09, 0.17), bark, ash, 0.5, (0, -0.1, 0))
        stone(shin, (0.12, y * 1.15, 0.55), (0.07, 0.085, 0.085), bark, ash, 0.5, detail=1)
        tube(shin, [(0.07, y * 1.15, 0.57, 0.08), (0.02, y * 1.2, 0.38, 0.105), (-0.01, y * 1.2, 0.14, 0.07)], char, bark, 7)
        stone(shin, (0.09, y * 1.2, 0.34), (0.05, 0.075, 0.17), bark, ash, 0.5, (0, 0.12, 0))
        chunk(shin, (-0.07, y * 1.25, 0.34), (0.05, 0.07, 0.14), char, ash, cut=0.4)
        chunk(leg, (0.02, y * 1.1 + s * 0.10, 0.80), (0.07, 0.04, 0.14), bark, ash, cut=0.4)
        spike(shin, (0.14, y * 1.15, 0.58), (0.35, 0, 1), 0.17, 0.045, bark, ash, 4)
        stone(shin, (0.04, y * 1.2, 0.08), (0.13, 0.095, 0.08), char, ash, 0.6, detail=1)
        for d in (-0.5, -0.17, 0.17, 0.5):  # feet like roots
            tube(shin, [(0.06, y * 1.2 + d * 0.11, 0.09, 0.042), (0.19, y * 1.2 + d * 0.22, 0.055, 0.036), (0.30, y * 1.2 + d * 0.28, 0.01, 0.006)], bark, ash, 5)
        joints.update({arm: (0.02, s * 0.40, 1.68), fore: (0.02, s * 0.60, 1.23), leg: (0, y, 0.98), shin: (0.07, y * 1.15, 0.56)})
        parents.update({arm: "body", fore: arm, shin: leg})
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


def umbrelle():
    """Child of Lumeni and Umbrin: half light, half dark, under an umbrella with a sunset inside."""
    skin, light, coat, fold, cream = "#7a6aa4", "#b4a2dc", "#6a2c58", "#b0587e", "#fff0c8"
    dark, sun = "#1b1a24", [lit("#ffd873"), lit("#ffb04a"), lit("#e88a6a"), lit("#a86aa0")]
    gold = lit("#ffcf5a")
    # body: a closed coat with a high collar
    tube("body", [(0, 0, 0.98, 0.20), (0.01, 0, 1.12, 0.165), (0.02, 0, 1.30, 0.190), (0.02, 0, 1.46, 0.215), (0.01, 0, 1.56, 0.175), (0.01, 0, 1.63, 0.095)], coat, fold, 9, 0.74)
    tube("body", [(0.01, 0, 1.56, 0.115), (0.015, 0, 1.64, 0.105), (0.03, 0, 1.715, 0.118)], coat, fold, 9, 0.95)
    tube("body", [(0.03, 0, 1.70, 0.121), (0.032, 0, 1.722, 0.123)], cream, None, 9, 0.95)
    tube("body", [(0.0, 0, 1.06, 0.182), (0.0, 0, 1.11, 0.176)], "#2c1428", coat, 9, 0.78)
    for i in range(5):
        lump("body", (0.150 + (0.012 if i in (2, 3) else -0.01 if i == 0 else 0), 0.035, 1.14 + i * 0.095), (0.016, 0.019, 0.019), "#f4ead0", None, 1, 0)
    for s in (1, -1):
        lump("body", (0.0, s * 0.205, 1.50), (0.095, 0.085, 0.080), coat, fold, 1, 0.04)
    joints = {"body": (0, 0, 1.0), "head": (0.01, 0, 1.70)}
    parents = {"head": "body"}
    for name, a0, a1 in (("fl", 14, 92), ("fr", -92, -14), ("bl", 88, 182), ("br", 178, 272)):  # long tails of the coat with a cream lining
        part = "cloth_" + name
        rows = [skirt(z, rx, ry, a0 - o, a1 + o, 6, wave=w) for z, rx, ry, o, w in ((1.10, 0.172, 0.168, 4, 0), (0.86, 0.245, 0.250, 3, 0.02), (0.60, 0.325, 0.325, 1, 0.03), (0.36, 0.400, 0.395, -2, 0.04))]
        sheet(part, rows, coat, fold, 0.022, cream)
        sheet(part, [skirt(z, rx, ry, a0 + 2, a1 - 2, 6, wave=0.04) for z, rx, ry in ((0.375, 0.398, 0.393), (0.325, 0.418, 0.412))], cream, None, 0.02, cream)
        mid = math.radians((a0 + a1) / 2)
        joints[part], parents[part] = (math.cos(mid) * 0.15, math.sin(mid) * 0.15, 1.08), "body"
    for name, s in (("l", 1), ("r", -1)):
        leg, shin = f"leg_{name}", f"shin_{name}"
        y = s * 0.105
        tube(leg, [(0, y, 1.02, 0.105), (0.01, y * 1.05, 0.76, 0.092), (0.015, y * 1.1, 0.50, 0.068)], "#221a26", "#3c3040", 6)
        tube(shin, [(0.015, y * 1.1, 0.54, 0.070), (0.0, y * 1.15, 0.36, 0.076), (-0.005, y * 1.15, 0.24, 0.062)], "#221a26", "#3c3040", 6)
        tube(shin, [(-0.005, y * 1.15, 0.06, 0.070), (-0.005, y * 1.15, 0.20, 0.076), (-0.005, y * 1.15, 0.345, 0.092)], "#33241f", "#6a4c3c", 7)
        lump(shin, (0.065, y * 1.15, 0.058), (0.155, 0.078, 0.062), "#33241f", "#6a4c3c", 1, 0.03)
        joints[leg], joints[shin], parents[shin] = (0, y, 0.98), (0.015, y * 1.1, 0.53), leg
    # the free arm
    tube("arm_l", [(0.0, 0.225, 1.52, 0.072), (0.0, 0.285, 1.36, 0.072), (0.02, 0.325, 1.20, 0.060)], coat, fold, 7)
    tube("fore_l", [(0.02, 0.325, 1.23, 0.060), (0.06, 0.345, 1.10, 0.066), (0.10, 0.355, 0.99, 0.078)], coat, fold, 7)
    tube("fore_l", [(0.097, 0.354, 1.00, 0.082), (0.108, 0.356, 0.965, 0.084)], cream, None, 7)
    hand("fore_l", (0.125, 0.360, 0.915), 0, ((0.25, 0.25, -1), (0.35, 0.0, -1), (0.3, -0.25, -1), (0.8, -0.35, -0.4)), skin, light)
    tube("fore_l", [(0.155, 0.405, 0.975, 0.006), (0.180, 0.405, 0.930, 0.013), (0.195, 0.400, 0.880, 0.006)], None, sides=4, glow=True, colors=[gold] * 3)
    joints.update({"arm_l": (0, 0.215, 1.52), "fore_l": (0.02, 0.325, 1.215)})
    parents.update({"arm_l": "body", "fore_l": "arm_l"})
    # the other one holds the umbrella and moves with it
    u = "umbrella"
    tube(u, [(0.0, -0.225, 1.52, 0.072), (0.04, -0.320, 1.38, 0.072), (0.09, -0.345, 1.25, 0.064)], coat, fold, 7)
    tube(u, [(0.08, -0.345, 1.24, 0.064), (0.19, -0.320, 1.27, 0.068), (0.28, -0.285, 1.33, 0.076)], coat, fold, 7)
    tube(u, [(0.275, -0.287, 1.327, 0.080), (0.302, -0.277, 1.345, 0.082)], cream, None, 7)
    grip = kit.Vector((0.34, -0.262, 1.37))
    top = kit.Vector((-0.86, -0.06, 2.30))
    d = (top - grip).normalized()
    hand(u, tuple(grip), 0, ((0.2, 0.5, 0.35), (0.35, 0.45, 0.05), (0.35, 0.4, -0.25), (-0.1, 0.6, 0.6)), skin, light)
    low = grip - d * 0.26
    tube(u, [(*low, 0.022), (*(grip + d * 0.1), 0.022), (*(top + d * 0.12), 0.018)], "#4a3324", "#7a5a3a", 6)
    tube(u, [(*(low + d * 0.02), 0.030), (low.x + 0.045, low.y, low.z - 0.055, 0.032), (low.x + 0.105, low.y, low.z - 0.050, 0.032), (low.x + 0.125, low.y, low.z + 0.02, 0.026)], "#3a281e", "#6a4a34", 6)
    spike(u, tuple(top + d * 0.02), tuple(d), 0.17, 0.028, "#3a281e", "#8a6a4a", 5)
    a_, b_ = d.cross(kit.Vector((0, 1, 0))).normalized(), None
    b_ = d.cross(a_)
    ribs, steps = 8, ((0.02, 0.0), (0.34, 0.055), (0.64, 0.19), (0.86, 0.38))
    def canopy(r, drop, i, k=1.0, more=0.0):
        t = i * math.tau / (ribs * 2)
        valley = 0.93 if i % 2 else 1.0  # cloth hangs in between the ribs
        return top + (a_ * math.cos(t) + b_ * math.sin(t)) * r * k * valley - d * (drop + more - (0.05 * r if i % 2 else 0))
    n = ribs * 2
    for inside in (False, True):
        verts, faces, paint = [], [], []
        for j, (r, drop) in enumerate(steps):
            for i in range(n):
                verts.append(canopy(r, drop, i, 0.985 if inside else 1.0, 0.018 if inside else 0.0))
                paint.append(sun[j] if inside else ("#20202a", "#262632", "#2f2f3e", "#3d3c50")[j])
        for j in range(len(steps) - 1):
            for i in range(n):
                q = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
                faces.append(q if inside else tuple(reversed(q)))
        solid(u, verts, faces, None, colors=paint, glow=inside, facets=False, jitter=0.10)
    for i in range(0, n, 2):
        line = [(*canopy(r, drop, i, 1.0, -0.006), 0.013) for r, drop in steps]
        tube(u, line, "#101016", "#4a485c", 4)
        tip = canopy(*steps[-1], i)
        lump(u, tip, (0.028, 0.028, 0.028), gold, None, 1, 0, glow=True)
        mid = canopy(*steps[2], i, 0.9, 0.03)
        tube(u, [(*(top - d * 0.52), 0.009), (*mid, 0.007)], "#4a3324", None, 4)
    for i in range(n):  # the sunset shines through at the hem
        p, q = canopy(*steps[-1], i), canopy(*steps[-1], (i + 1) % n)
        tube(u, [(*p, 0.014), (*q, 0.014)], None, sides=4, glow=True, colors=[sun[1], sun[1]], side=tuple(d))
    for i, (r, t) in enumerate(((0.3, 0.6), (0.5, 2.0), (0.62, 3.4), (0.42, 4.6), (0.7, 5.4), (0.75, 1.1), (0.22, 3.0), (0.78, 2.7), (0.6, 0.1))):
        drop = 0.055 + (r - 0.36) * 0.42 if r > 0.36 else 0.05
        at = top + (a_ * math.cos(t) + b_ * math.sin(t)) * r - d * (max(0.05, drop) + 0.11)
        for way in (a_, -a_, b_, -b_):
            spike(u, tuple(at), tuple(way), 0.045 + 0.02 * (i % 3), 0.010, lit("#fff6d0"), None, 4, glow=True, belly=0.1)
    joints[u], parents[u] = (0.02, -0.235, 1.50), "body"
    # head: long drooping ears, antennae with lights, hair in two colours
    tube("head", [(0.01, 0, 1.62, 0.060), (0.015, 0, 1.78, 0.058)], skin, None, 6)
    def face(v):
        k = 1 - 0.36 * max(0, -v.z) ** 1.3
        return (v.x * (k + 0.05), v.y * k, v.z)
    lump("head", (0.035, 0, 1.905), (0.150, 0.138, 0.172), skin, light, 2, 0.01, shape=face)
    spike("head", (0.172, 0, 1.895), (0.55, 0, -0.75), 0.055, 0.020, light, None, 4)
    tube("head", [(0.158, 0.028, 1.820, 0.006), (0.168, 0, 1.816, 0.010), (0.158, -0.028, 1.824, 0.006)], "#5a3a6a", None, 4, side=(1, 0, 0))
    for s, eye, hair, shine in ((1, "#b25cff", "#15131c", "#4a4660"), (-1, "#ffc62e", "#d8cba8", "#fff6dc")):
        lump("head", (0.148, s * 0.062, 1.912), (0.030, 0.040, 0.036), "#fbf6ff", None, 1, 0)
        lump("head", (0.166, s * 0.062, 1.910), (0.017, 0.026, 0.029), lit(eye), None, 1, 0, glow=True)
        lump("head", (0.180, s * 0.062, 1.910), (0.006, 0.010, 0.016), "#181020", None, 1, 0)
        tube("head", [(0.160, s * 0.024, 1.950, 0.007), (0.160, s * 0.066, 1.963, 0.012), (0.132, s * 0.108, 1.945, 0.006)], hair, None, 4, side=(1, 0, 0))
        tube("head", [(0.140, s * 0.078, 1.868, 0.005), (0.132, s * 0.082, 1.835, 0.008), (0.112, s * 0.080, 1.800, 0.004)], None, sides=4, glow=True, colors=[gold] * 3)
        ear = (0.0, s * 0.125, 1.915)
        spike("head", ear, (-0.12, s * 1, -0.30), 0.40, 0.066, skin, light, 4, flat=0.45, belly=0.32)
        spike("head", (0.022, s * 0.150, 1.912), (-0.10, s * 1, -0.30), 0.30, 0.040, "#a8607e", "#d89aa8", 4, flat=0.4, belly=0.32)
        for k in range(6):  # a straight bob to the chin
            a = math.radians(52 + k * 25)
            x, y = math.cos(a), math.sin(a) * s
            tube("head", [(0.015 + x * 0.085, y * 0.080, 2.065, 0.050), (0.012 + x * 0.150, y * 0.142, 1.965, 0.058), (0.008 + x * 0.165, y * 0.158, 1.840, 0.052), (0.02 + x * 0.158, y * 0.150, 1.735 + 0.012 * (k % 2), 0.018)], hair, shine, 5, 0.75, side=(-math.sin(a), math.cos(a) * s, 0))
        tube("head", [(0.03, s * 0.030, 2.085, 0.050), (0.120, s * 0.055, 2.040, 0.045), (0.160, s * 0.090, 1.975, 0.016)], hair, shine, 5, 0.6)  # fringe
        stem = [(0.095, s * 0.050, 2.045, 0.014), (0.125, s * 0.075, 2.170, 0.012), (0.165, s * 0.125, 2.265, 0.011), (0.235, s * 0.175, 2.280, 0.010)]
        tube("head", stem, skin, light, 5)
        lump("head", (0.258, s * 0.190, 2.262), (0.036, 0.036, 0.044), lit("#ffc845"), lit("#fff0b0"), 1, 0, glow=True)
    lump("head", (-0.005, 0.045, 2.045), (0.125, 0.088, 0.062), "#15131c", "#4a4660", 1, 0.02)
    lump("head", (-0.005, -0.045, 2.045), (0.125, 0.088, 0.062), "#d8cba8", "#fff6dc", 1, 0.02)
    grow("head", (0.02, 0, 1.72), 1.22)
    return joints, parents


HEROES = {"iskrak": iskrak, "glazomir": glazomir, "szkwalia": szkwalia, "perlosz": perlosz, "switka": switka, "zgliszcz": zgliszcz,
    "velmo": velmo, "fulmi": fulmi, "kettlo": kettlo, "rootusk": rootusk, "umbrelle": umbrelle, "basalda": basalda, "rimvald": rimvald, "glimra": glimra, "kettlo_olbrzym": giant}
os.makedirs(OUT, exist_ok=True)
for hero in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else HEROES):
    kit.start()
    joints, parents = HEROES[hero]()
    kit.finish(os.path.join(OUT, hero + ".glb"), joints, parents)
