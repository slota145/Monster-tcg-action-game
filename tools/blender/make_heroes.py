"""Builds the models of heroes after their card pictures (art/karty): assets/models/heroes/<id>.glb.
Usage: blender -b --factory-startup -P tools/blender/make_heroes.py [-- id ...]
Names of the parts tell src/battle/hero_body.gd how to move them: body, head, arm_*, fore_*, leg_*, shin_*, cloth_*, hair_*, float_*, tail_*,
wing_*, hang_* (legs in the air), claw_*, leg_<number>_* (legs of a crab), spin."""
import math, os, random, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import lump, plate, sheet, solid, spike, stone, tube

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "models", "heroes")
FIRE = ["#ffe27a", "#ffb52e", "#ff8a1c", "#f2521a", "#c9300f"]


def flame(part, root, way, tall, fat, bend=0.0, colors=FIRE):
    """A tongue of fire: thick near the root, then a sharp, bent tip."""
    x, y, z = root
    points = []
    for t, r in ((0, 0.75), (0.22, 1.0), (0.5, 0.72), (0.78, 0.34), (1.0, 0.02)):
        s = math.sin(t * math.pi * 1.25) * bend
        points.append((x + way[0] * tall * t - s, y + way[1] * tall * t + s * 0.5, z + way[2] * tall * t, fat * r))
    tube(part, points, None, sides=5, flat=0.7, glow=True, colors=colors, turn=random.uniform(0, 1))


def hand(part, at, out, fingers, skin="#2a2630", light="#4b4452"):
    """A palm with three thick fingers and a thumb; fingers = directions."""
    x, y, z = at
    lump(part, at, (0.072, 0.066, 0.06), skin, light, 1, 0.05)
    for i, (dx, dy, dz) in enumerate(fingers):
        k = 0.15 if i < 3 else 0.11
        tube(part, [(x + dx * 0.045, y + dy * 0.045, z + dz * 0.045, 0.040), (x + dx * k * 0.75, y + dy * k * 0.75, z + dz * k * 0.75 + out * 0.01, 0.036),
            (x + dx * k * 1.1, y + dy * k * 1.1, z + dz * k * 1.1 + out * 0.035, 0.018)], skin, light, 5, side=(0.3, 0.9, 0.2))


def iskrak():
    coat, edge, lining = "#7d1c20", "#ac3226", "#3a0f1c"
    vest, cloth, coal, pale = "#4a1a1e", "#221d2a", "#1d1a22", "#57525c"
    # legs
    for s, y in (("l", 0.115), ("r", -0.115)):
        tube(f"leg_{s}", [(0, y * 0.9, 0.84, 0.115), (0.02, y * 1.05, 0.66, 0.105), (0.02, y * 1.15, 0.47, 0.08)], cloth, "#2e2735", 7)
        lump(f"shin_{s}", (0.055, y * 1.15, 0.46), (0.07, 0.075, 0.085), coal, pale, 1, 0.04)
        tube(f"shin_{s}", [(0.01, y * 1.15, 0.47, 0.082), (-0.01, y * 1.2, 0.30, 0.078), (-0.005, y * 1.2, 0.22, 0.07)], cloth, None, 7)
        tube(f"shin_{s}", [(0, y * 1.2, 0.10, 0.095), (-0.01, y * 1.2, 0.22, 0.10), (-0.02, y * 1.2, 0.315, 0.135)], "#2b2023", "#5d4844", 7)  # boot
        foot = [(-0.12, 0.085), (0.10, 0.10), (0.22, 0.085), (0.27, 0.045)]
        for low, high, inset, color, top in ((0.0, 0.04, 0.0, "#120f14", None), (0.04, 0.15, 0.012, "#33272a", "#6a524b")):
            base = [(x, w) for x, w in foot] + [(x, -w) for x, w in reversed(foot)]
            n = len(base)
            drop = lambda x: max(0.07, high - max(0, x) * 0.22) if high > 0.1 else high
            v = [(x - inset * (1 if x > 0 else -1), y * 1.2 + w * 1.02, low) for x, w in base] + [(x * 0.92, y * 1.2 + w * 0.82, drop(x)) for x, w in base]
            solid(f"shin_{s}", v, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], color, top)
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
    sheet("body", [ring(1.36, 0.13, 0.17, 38, 322, 11), ring(1.27, 0.20, 0.285, 30, 330, 11), ring(1.08, 0.225, 0.255, 27, 333, 11), ring(0.86, 0.19, 0.20, 32, 328, 11)], coat, edge, 0.03, lining)
    for s in (1, -1):
        # a broad lapel, folded outwards, with a light edge
        a = [(0.14, s * 0.075, 1.37), (0.235, s * 0.165, 1.26), (0.262, s * 0.20, 1.13), (0.235, s * 0.075, 0.93)]
        b = [(0.19, s * 0.06, 1.33), (0.262, s * 0.10, 1.2)]
        v = [a[0], a[1], a[2], a[3], b[1]]
        fan = [(4, 0, 1), (4, 1, 2), (4, 2, 3), (4, 3, 0)]
        solid("body", v, [f if s < 0 else f[::-1] for f in fan] , "#9c2a25", "#d85a38")
    lump("body", (-0.01, 0.275, 1.265), (0.125, 0.125, 0.125), coat, edge, 1, 0.04)
    lump("body", (-0.01, -0.275, 1.265), (0.125, 0.125, 0.125), coat, edge, 1, 0.04)
    sheet("body", [ring(0.935, 0.222, 0.236, 28, 332, 11), ring(0.87, 0.228, 0.242, 28, 332, 11)], "#2a1216", "#40201e", 0.03)  # belt
    # the high collar: low behind the head, two long points in front
    n = 11
    low, mid, top = [], [], []
    for i in range(n):
        a = math.radians(42 + (318 - 42) * i / (n - 1))
        front = abs(i - (n - 1) / 2) / ((n - 1) / 2)
        low.append((math.cos(a) * 0.125, math.sin(a) * 0.15, 1.345))
        mid.append((-0.015 + math.cos(a) * 0.215, math.sin(a) * 0.245, 1.45))
        reach = 0.315 + 0.06 * front ** 3
        top.append((-0.03 + math.cos(a) * reach, math.sin(a) * reach * 1.12, 1.56 + 0.09 * front ** 2 + (0.02 if i % 2 else 0)))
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
    tube("fore_l", [(0.065, 0.432, 0.865, 0.118), (0.115, 0.445, 0.775, 0.132)], "#a83029", "#dd6440", 7)
    hand("fore_l", (0.145, 0.45, 0.715), -1, [(0.35, 0.35, -0.85), (0.5, 0.0, -0.85), (0.35, -0.35, -0.85), (0.9, -0.3, -0.2)])
    tube("arm_r", [(-0.01, -0.27, 1.30, 0.095), (-0.02, -0.35, 1.14, 0.092), (-0.02, -0.41, 1.00, 0.078)], coat, "#b03428", 7)
    tube("fore_r", [(-0.03, -0.41, 1.00, 0.08), (0.13, -0.46, 1.04, 0.088), (0.22, -0.49, 1.075, 0.10)], coat, "#a32b26", 7, side=(0, 0, 1))
    tube("fore_r", [(0.15, -0.467, 1.047, 0.118), (0.255, -0.50, 1.085, 0.132)], "#a83029", "#dd6440", 7, side=(0, 0, 1))
    hand("fore_r", (0.325, -0.52, 1.10), 1, [(0.8, 0.45, 0.35), (0.95, 0.0, 0.35), (0.8, -0.45, 0.35), (0.1, 0.9, 0.5)], "#3a2a2c", "#8a5238")
    # the ember over the hand
    at = (0.37, -0.53, 1.37)
    lump("float_ember", at, (0.085, 0.085, 0.085), "#ff8a1e", "#ffe27a", 1, 0.1, glow=True)
    for i in range(5):
        a = i * math.tau / 5
        lump("float_ember", (at[0] + math.cos(a) * 0.062, at[1] + math.sin(a) * 0.062, at[2] - 0.02 + 0.045 * (i % 2)), (0.045, 0.045, 0.05), coal, "#5a3a34", 1, 0.12)
    for i, (dx, dy, t) in enumerate(((0, 0, 0.30), (-0.05, 0.05, 0.20), (-0.04, -0.06, 0.22))):
        flame("float_ember", (at[0] + dx, at[1] + dy, at[2] + 0.02), (-0.15, 0, 1), t, 0.065, 0.02)
    # head: a smooth piece of coal with narrow eyes, no mouth
    def skull(p):
        k = 1 + 0.30 * min(0, p[2] + 0.1)  # towards the chin
        return (p[0] * k + (0.10 * max(0, -p[2]) if p[0] > 0 else 0), p[1] * k, p[2])
    c = (0.03, 0, 1.60)
    lump("head", c, (0.225, 0.215, 0.235), coal, pale, 2, 0.03, shape=skull)
    for s in (1, -1):
        inner, outer = (0.264, s * 0.028, 1.585), (0.186, s * 0.172, 1.655)
        up, down = (0.242, s * 0.105, 1.668), (0.244, s * 0.11, 1.575)
        front = (0.264, s * 0.095, 1.62)
        ring4 = [inner, up, outer, down]
        solid("head", ring4 + [front], [((i + 1) % 4, i, 4) if s > 0 else (i, (i + 1) % 4, 4) for i in range(4)], None, glow=True, colors=["#ffb52e", "#ffc845", "#ff9a24", "#ffc845", "#fffbd8"])
        # a brow makes the look sharper
        tube("head", [(0.258, s * 0.015, 1.635, 0.020), (0.226, s * 0.10, 1.698, 0.030), (0.152, s * 0.165, 1.712, 0.014)], "#26222c", "#625c68", 5)
    for i in range(7):  # a broken edge of coal under the flames
        a = math.radians(-96 + i * 32)
        lump("head", (0.02 + math.cos(a) * 0.145, math.sin(a) * 0.15, 1.765 - 0.02 * (i % 2)), (0.055, 0.055, 0.06), coal, "#6a646e", 1, 0.12)
    # hair of fire, in groups that flicker by themselves
    hot, red = FIRE, ["#ffb52e", "#ff8a1c", "#f5641a", "#dc3c10", "#b0240c"]
    hair = {
        "hair_0": [((0.10, 0.0, 1.76), (0.0, 0.0, 1), 0.34, 0.085, hot), ((0.08, 0.09, 1.75), (0.0, 0.22, 1), 0.27, 0.07, hot), ((0.08, -0.09, 1.75), (0.0, -0.22, 1), 0.29, 0.07, hot)],
        "hair_1": [((-0.02, 0.03, 1.77), (-0.22, 0.03, 1), 0.60, 0.125, hot), ((-0.03, -0.08, 1.76), (-0.25, -0.2, 1), 0.46, 0.10, red)],
        "hair_2": [((-0.03, 0.13, 1.71), (-0.3, 0.38, 1), 0.44, 0.10, red), ((-0.10, 0.17, 1.60), (-0.5, 0.5, 0.9), 0.30, 0.085, red)],
        "hair_3": [((-0.03, -0.14, 1.71), (-0.3, -0.42, 1), 0.40, 0.10, red), ((-0.10, -0.17, 1.60), (-0.5, -0.5, 0.9), 0.28, 0.085, red)],
        "hair_4": [((-0.12, 0.0, 1.73), (-0.62, 0.0, 0.85), 0.50, 0.12, red), ((-0.17, 0.05, 1.60), (-0.85, 0.12, 0.6), 0.34, 0.10, red), ((-0.16, -0.06, 1.63), (-0.8, -0.2, 0.7), 0.32, 0.09, hot)],
    }
    for part, tongues in hair.items():
        for root, way, tall, fat, colors in tongues:
            flame(part, root, way, tall, fat, random.choice((-1, 1)) * 0.035, colors)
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


def skirt(z, rx, ry, a0, a1, n, x=0.0, wave=0.0, hem=(0,)):
    """One row of points around the body for sheet()."""
    row = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        k = 1 + (wave if i % 2 else -wave)
        row.append((x + math.cos(a) * rx * k, math.sin(a) * ry * k, z + hem[i % len(hem)]))
    return row


def glazomir():
    dark, rock, pale = "#45424c", "#66636c", "#989490"
    gold, moss = "#ffa022", ("#587a34", 0.72)
    bare = ("#587a34", 2.0)

    def boulder(part, at, size, turn=(0, 0, 0), grow=bare, low=rock, high=pale, detail=2, square=0.62):
        stone(part, at, size, low, high, square, turn, grow, detail)

    def tuft(part, at, n=5):
        for i in range(n):
            a = i * math.tau / n + random.random()
            spike(part, at, (math.cos(a) * 0.8, math.sin(a) * 0.8, 1), random.uniform(0.11, 0.18), 0.022, "#55752e", "#9dbb4e", 3, flat=0.5)

    # trunk: dark core, big stones over it
    stone("body", (-0.02, 0, 1.25), (0.34, 0.56, 0.48), "#2f2c38", dark, 0.8)
    boulder("body", (0.0, 0, 0.78), (0.25, 0.36, 0.17))
    for y in (-0.11, 0.11):
        boulder("body", (0.23, y, 0.94), (0.11, 0.115, 0.075), detail=1)
        boulder("body", (0.25, y, 1.06), (0.12, 0.12, 0.075), detail=1)
    for s in (1, -1):
        boulder("body", (0.20, s * 0.30, 1.32), (0.30, 0.31, 0.23), (s * 0.12, 0, s * 0.18))
        boulder("body", (0.06, s * 0.33, 1.02), (0.25, 0.20, 0.16))
        boulder("body", (-0.14, s * 0.32, 1.66), (0.37, 0.34, 0.25), (s * -0.25, 0, 0), moss)
        boulder("body", (-0.32, s * 0.30, 1.27), (0.24, 0.32, 0.30))
    boulder("body", (-0.24, 0.0, 1.80), (0.28, 0.27, 0.17), grow=moss)
    for at in ((-0.15, 0.30, 1.88), (-0.30, -0.34, 1.86), (-0.22, 0.02, 1.95)):
        tuft("body", at)
    # the golden diamond
    corners = [(0.465, 0, 1.31), (0.47, 0.125, 1.18), (0.42, 0, 1.05), (0.47, -0.125, 1.18)]
    stone("body", (0.39, 0, 1.18), (0.07, 0.10, 0.11), "#3a2418", "#5a3a20", 0.9, detail=1)
    for i in range(4):
        tube("body", [(*corners[i], 0.03), (*corners[(i + 1) % 4], 0.03)], gold, "#ffc04a", 4, glow=True, side=(1, 0, 0))
    # head: square, a heavy brow and jaw
    stone("head", (0.340, 0, 1.66), (0.20, 0.20, 0.20), rock, "#b8b0aa", 0.42, detail=2, rough=0.03)
    stone("head", (0.410, 0, 1.50), (0.17, 0.185, 0.085), rock, pale, 0.40, detail=2, rough=0.03)
    stone("head", (0.545, 0, 1.645), (0.045, 0.045, 0.065), pale, "#c8c0b8", 0.4, detail=1)
    for s in (1, -1):
        stone("head", (0.515, s * 0.10, 1.735), (0.06, 0.095, 0.035), rock, "#c0b8b0", 0.4, (s * 0.22, 0, 0), detail=1)
        stone("head", (0.522, s * 0.10, 1.672), (0.03, 0.058, 0.026), gold, "#fff0b0", 0.7, (s * 0.2, 0, 0), detail=1, glow=True)
    joints = {"body": (0, 0, 0.85), "head": (0.30, 0, 1.58)}
    parents = {"head": "body"}
    for name, s in (("l", 1), ("r", -1)):
        arm, fore, leg, shin = f"arm_{name}", f"fore_{name}", f"leg_{name}", f"shin_{name}"
        boulder(arm, (0.0, s * 0.80, 1.52), (0.36, 0.30, 0.32), (s * -0.3, 0, 0), moss)
        tuft(arm, (-0.03, s * 0.85, 1.82))
        boulder(arm, (0.03, s * 0.92, 1.13), (0.21, 0.19, 0.22))
        stone(arm, (-0.13, s * 0.96, 1.12), (0.13, 0.15, 0.2), dark, rock)
        boulder(fore, (0.10, s * 1.00, 0.74), (0.28, 0.25, 0.32), (0, -0.12, 0))
        boulder(fore, (-0.08, s * 1.16, 0.86), (0.15, 0.11, 0.28), (s * 0.12, 0, 0), ("#587a34", 0.8))
        boulder(fore, (0.18, s * 1.00, 0.36), (0.27, 0.27, 0.17))
        for i in range(4):  # knuckles, a ring of gold, fingers
            y = s * 1.0 + (i - 1.5) * 0.135
            stone(fore, (0.38, y, 0.36), (0.085, 0.064, 0.075), rock, pale, 0.45, detail=1)
            stone(fore, (0.405, y, 0.255), (0.072, 0.056, 0.028), gold, "#ffb83c", 0.4, detail=1, glow=True, rough=0)
            stone(fore, (0.37, y, 0.13), (0.085, 0.064, 0.105), dark, pale, 0.45, detail=1)
        stone(fore, (0.30, s * 0.70, 0.33), (0.085, 0.07, 0.085), rock, pale, 0.45, detail=1)
        stone(fore, (0.33, s * 0.69, 0.245), (0.07, 0.056, 0.026), gold, "#ffb83c", 0.4, detail=1, glow=True, rough=0)
        stone(fore, (0.34, s * 0.69, 0.155), (0.08, 0.064, 0.08), dark, pale, 0.45, detail=1)
        boulder(leg, (0.02, s * 0.30, 0.60), (0.21, 0.19, 0.20))
        boulder(shin, (0.14, s * 0.31, 0.43), (0.10, 0.11, 0.10), detail=1)
        boulder(shin, (0.0, s * 0.32, 0.27), (0.165, 0.16, 0.19))
        boulder(shin, (0.04, s * 0.33, 0.085), (0.20, 0.17, 0.085))
        for y in (-0.10, 0, 0.10):
            stone(shin, (0.25, s * 0.33 + y, 0.06), (0.085, 0.052, 0.06), dark, pale, 0.45, detail=1)
        joints.update({arm: (0, s * 0.64, 1.50), fore: (0.04, s * 0.95, 0.98), leg: (0, s * 0.28, 0.76), shin: (0.02, s * 0.31, 0.44)})
        parents.update({arm: "body", fore: arm, shin: leg})
    return joints, parents


def szkwalia():
    shade, fur, white = "#a9a6b4", "#d6d2d4", "#fbf6ee"
    beak, deep, mint, ice = "#2b2a33", "#2f9a8c", "#74dcc2", "#dcfff2"
    lump("body", (0.36, 0, 0.98), (0.40, 0.27, 0.33), shade, white, 2, 0.06)
    lump("body", (-0.10, 0, 0.99), (0.52, 0.215, 0.235), shade, white, 2, 0.05)
    lump("body", (-0.56, 0, 1.00), (0.32, 0.245, 0.27), shade, white, 2, 0.06)
    tube("body", [(0.40, 0, 1.06, 0.27), (0.66, 0, 1.24, 0.225), (0.88, 0, 1.40, 0.16)], fur, white, 8)
    for k, (x, z, r, tall) in enumerate(((0.80, 1.33, 0.18, 0.24), (0.66, 1.22, 0.22, 0.28), (0.52, 1.08, 0.25, 0.30))):  # layers of a ruff
        for i in range(11):
            a = math.radians(-125 + 250 * i / 10 + 9 * k) + math.pi
            up, out = math.cos(a + math.pi) * -1, math.sin(a)
            root = (x - up * 0.07, out * r * 0.92, z + up * r * 0.85)
            spike("body", root, (-0.75, out * 0.55, up * 0.55 - 0.55), tall, 0.062, fur, white, 4, flat=0.5)
    for i in range(5):
        a = math.radians(-70 + 35 * i)
        spike("body", (-0.80, math.sin(a) * 0.09, 1.10 + math.cos(a) * 0.06), (-1, math.sin(a) * 0.8, 0.35 + math.cos(a) * 0.5), 0.30, 0.07, fur, white, 4, flat=0.5)
    # mane of crystals: three rows from the head to the back
    for row, (y, lean, big) in enumerate(((0.0, 0.0, 1.0), (0.10, 0.42, 0.78), (-0.10, -0.42, 0.78))):
        for i in range(7 if row == 0 else 6):
            t = (i + (0.5 if row else 0)) / 6
            x, z = 0.86 - 0.82 * t, 1.53 - 0.34 * t
            tall = (0.34 + 0.34 * math.sin(min(1, t * 1.25) * math.pi)) * big * random.uniform(0.72, 1.18)
            spike("body", (x, y * (1 + t), z - abs(y) * 0.5), (-0.55 - 0.35 * t, lean, 1.0 - 0.35 * t), tall, 0.066 * (0.75 + 0.5 * tall), mint if i % 3 else "#5cc9b0", ice, 5, glow=True, belly=0.72, facets=True)
    # head: a wolf with the beak of a raven
    lump("head", (0.99, 0, 1.46), (0.25, 0.205, 0.195), fur, white, 2, 0.05)
    lump("head", (1.13, 0, 1.43), (0.13, 0.135, 0.115), fur, white, 1, 0.04)
    tube("head", [(1.14, 0, 1.44, 0.105), (1.28, 0, 1.415, 0.085), (1.40, 0, 1.355, 0.06), (1.465, 0, 1.275, 0.032), (1.47, 0, 1.205, 0.006)], beak, "#5d5a66", 6, 0.95)
    tube("head", [(1.10, 0, 1.34, 0.08), (1.25, 0, 1.275, 0.055), (1.36, 0, 1.225, 0.012)], "#1d1c24", beak, 6, 0.55)
    tube("head", [(1.12, 0, 1.36, 0.055), (1.28, 0, 1.315, 0.03)], "#8c3a44", None, 5, 0.5)
    for s in (1, -1):
        lump("head", (1.135, s * 0.142, 1.50), (0.066, 0.034, 0.042), "#3fe0b0", "#d8fff0", 1, 0, glow=True)
        spike("head", (1.06, s * 0.13, 1.545), (1, s * 0.15, -0.28), 0.22, 0.032, fur, white, 4)
        ear = (0.90, s * 0.115, 1.55)
        spike("head", ear, (-0.35, s * 0.42, 1), 0.36, 0.085, fur, white, 4, flat=0.55)
        spike("head", (ear[0] + 0.035, ear[1] + s * 0.012, ear[2] + 0.03), (-0.33, s * 0.42, 1), 0.26, 0.05, "#9a7480", "#c4a0a4", 4, flat=0.5)
        for dz, tall in ((-0.02, 0.27), (-0.09, 0.25), (-0.15, 0.2)):
            spike("head", (0.98, s * 0.145, 1.42 + dz), (-0.9, s * 0.65, -0.35 + dz * 2), tall, 0.055, fur, white, 4, flat=0.5)
    joints = {"body": (0, 0, 0.95), "head": (0.84, 0, 1.38), "spin": (0, 0, 0.6)}
    parents = {"head": "body"}
    # tail: long feathers, each sways by itself
    for i, (y, up, tall) in enumerate(((0.0, 0.62, 1.0), (0.26, 0.40, 0.95), (-0.26, 0.42, 0.93), (0.50, 0.10, 0.80), (-0.50, 0.12, 0.82), (0.12, 0.05, 0.86), (-0.14, 0.85, 0.80))):
        part, points = f"tail_{i}", []
        for t, r in ((0, 0.035), (0.25, 0.085), (0.5, 0.105), (0.75, 0.075), (1.0, 0.008)):
            points.append((-0.84 - tall * t * 0.92, y * tall * t * (1 + 0.3 * t), 1.12 + tall * (up * t * 1.25 - 0.55 * t * t * (0.6 + up)), r))
        tube(part, points, None, sides=4, flat=0.22, colors=[deep, "#3fae9c", "#62c9b2", "#86e0c8", "#b8f4e0"])
        for t in (1, 2, 3):  # split edges
            x, yy, z, r = points[t]
            for s in (1, -1):
                spike(part, (x, yy + s * r * 0.5, z), (-1, s * 0.55 + y, up * 0.3), 0.24, 0.035, "#3fae9c", "#9cecd4", 4, flat=0.3)
        joints[part], parents[part] = (-0.84, 0, 1.12), "body"
    for name, s in (("l", 1), ("r", -1)):
        y = s * 0.19
        leg, shin = f"leg_front_{name}", f"shin_front_{name}"
        tube(leg, [(0.40, y, 1.00, 0.16), (0.42, y * 1.1, 0.78, 0.125), (0.40, y * 1.15, 0.52, 0.075)], shade, white, 7)
        spike(leg, (0.37, y * 1.15, 0.58), (-0.7, 0, -0.6), 0.16, 0.05, fur, None, 4)
        tube(shin, [(0.40, y * 1.15, 0.54, 0.078), (0.45, y * 1.15, 0.28, 0.058), (0.44, y * 1.15, 0.10, 0.062)], shade, fur, 6)
        joints[leg], joints[shin], parents[shin] = (0.40, y, 0.92), (0.40, y * 1.15, 0.53), leg
        back, hock = f"leg_{name}", f"shin_{name}"
        tube(back, [(-0.58, y, 1.02, 0.19), (-0.52, y * 1.15, 0.80, 0.165), (-0.44, y * 1.2, 0.55, 0.085)], shade, white, 7)
        tube(hock, [(-0.44, y * 1.2, 0.57, 0.082), (-0.66, y * 1.2, 0.36, 0.055), (-0.60, y * 1.2, 0.10, 0.055)], shade, fur, 6)
        spike(hock, (-0.64, y * 1.2, 0.38), (-0.8, 0, 0.35), 0.15, 0.045, fur, None, 4)
        joints[back], joints[hock], parents[hock] = (-0.56, y, 0.94), (-0.44, y * 1.2, 0.56), back
        for part, x, w in ((shin, 0.51, y * 1.15), (hock, -0.53, y * 1.2)):
            lump(part, (x, w, 0.06), (0.135, 0.09, 0.062), fur, white, 1, 0.05)
            for d in (-0.055, 0, 0.055):
                spike(part, (x + 0.10, w + d, 0.045), (1, d * 3, -0.3), 0.10, 0.022, "#1d1c24", "#4b4854", 4)
    # two ribbons of wind go round
    for turn, low in ((0.0, 0.30), (math.pi, 0.48)):
        points = []
        for i in range(13):
            t = i / 12
            a = turn + t * 2.5
            r = 0.92 + 0.10 * math.sin(t * 7)
            points.append((math.cos(a) * r, math.sin(a) * r, low + 0.42 * t + 0.06 * math.sin(t * 9), 0.012 + 0.075 * math.sin(t * math.pi) ** 0.8))
        tube("spin", points, None, sides=4, flat=0.14, glow=True, side=(0, 0, 1), colors=[["#2f9a8c", "#4fbfa8", "#8feed6"][i % 3] for i in range(13)], facets=True)
    return joints, parents


def perlosz():
    navy, blue, sky = "#1f2f5c", "#2f5796", "#6ea0dc"
    red, coral, pink, cream = "#8a3a36", "#c9604e", "#f09a80", "#eebf94"
    c, size = (-0.14, 0, 0.66), (0.70, 0.86, 0.66)
    lump("body", c, size, navy, navy, 2, 0.0, shape=lambda p: (p[0] * 0.96, p[1] * 0.96, p[2] * (0.95 if p[2] > 0 else 0.15)))
    for k, (up, n, big, high) in enumerate(((6, 11, 0.235, 0.06), (31, 10, 0.225, 0.065), (57, 7, 0.215, 0.06), (88, 1, 0.24, 0.05))):  # rows of plates
        for i in range(n):
            a, e = (i + 0.5 * (k % 2)) / n * math.tau, math.radians(up)
            n0 = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
            at = [c[j] + n0[j] * size[j] for j in range(3)]
            out = (n0[0] / size[0], n0[1] / size[1], n0[2] / size[2] + (0.25 if k == 0 else 0))
            plate("body", at, out, (big * random.uniform(0.94, 1.04), big * random.uniform(0.98, 1.08)), high, blue, sky, 6, random.uniform(-0.12, 0.12))
    for i in range(10):  # pearls, from over the eyes to the back
        t = i / 9
        e = math.radians(28 + 128 * t)
        r = 0.065 + 0.075 * math.sin(min(1, 0.12 + t * 1.05) * math.pi)
        x, z = math.cos(e), math.sin(e)
        lump("body", (c[0] + x * (size[0] + 0.05 + r * 0.5), 0.22 * math.sin(t * 5.2), c[2] + z * (size[2] + 0.05 + r * 0.5)), (r, r, r), "#b9a9b8", "#fffaf0", 2, 0)
    # body under the shell
    lump("body", (0.24, 0, 0.50), (0.46, 0.64, 0.24), red, pink, 2, 0.04)
    lump("body", (0.20, 0, 0.38), (0.44, 0.50, 0.20), "#a86a50", cream, 2, 0.04)
    for s in (1, -1):
        plate("body", (0.675, s * 0.115, 0.50), (1, s * 0.15, 0.05), (0.145, 0.115), 0.045, coral, pink, 6)
        plate("body", (0.57, s * 0.35, 0.50), (1, s * 0.75, 0.1), (0.13, 0.13), 0.04, coral, pink, 6)
        plate("body", (0.59, s * 0.13, 0.335), (1, s * 0.15, -0.45), (0.10, 0.125), 0.035, cream, "#f8d8b0", 6)
        # eyes on stalks
        tube("head", [(0.60, s * 0.20, 0.64, 0.075), (0.72, s * 0.22, 0.80, 0.045), (0.76, s * 0.23, 0.95, 0.055)], coral, pink, 6)
        lump("head", (0.775, s * 0.235, 1.045), (0.078, 0.078, 0.115), "#1fbfc8", "#a8fff4", 2, 0, glow=True)
        lump("head", (0.765, s * 0.235, 0.975), (0.088, 0.088, 0.05), coral, pink, 1, 0.03)
    joints, parents = {"body": (0, 0, 0.5), "head": (0.58, 0, 0.64)}, {"head": "body"}

    def claw(part, s, elbow, palm, way, out, size3, turn):
        """An arm of two links, a blue claw and two white pincers. way = where it points, out = the side on which it opens."""
        tube(part, [(0.32, s * 0.52, 0.52, 0.10), (0.42, s * 0.70, 0.52, 0.135), (*elbow, 0.12)], red, pink, 7)
        tube(part, [(*elbow, 0.135), (*[elbow[i] * 0.35 + palm[i] * 0.65 for i in range(3)], 0.125)], coral, pink, 7, side=(1, 0, 0) if s < 0 else (0, 1, 0))
        stone(part, palm, size3, blue, sky, 0.72, turn)
        for d in (-0.5, 0.35):
            spike(part, [palm[i] - out[i] * size3[1] * 0.75 + way[i] * d * 0.3 for i in range(3)], [-v for v in out], 0.10, 0.04, blue, sky, 4)
        for k, (wide, long) in ((1, (0.13, 0.52)), (-1, (0.10, 0.40))):
            base = [palm[i] + way[i] * 0.22 + out[i] * k * 0.11 for i in range(3)]
            mid = [base[i] + way[i] * long * 0.5 + out[i] * k * 0.11 for i in range(3)]
            bend = [base[i] + way[i] * long * 0.85 + out[i] * k * 0.05 for i in range(3)]
            tip = [base[i] + way[i] * long * 1.05 - out[i] * k * 0.07 for i in range(3)]
            tube(part, [(*base, wide), (*mid, wide * 0.82), (*bend, wide * 0.42), (*tip, 0.006)], "#aab4cc", "#fbfaf6", 5, 0.75, side=out)
            for t in (0.35, 0.62):  # teeth
                p = [base[i] + way[i] * long * t + out[i] * k * 0.03 for i in range(3)]
                spike(part, p, [-out[i] * k + way[i] * 0.3 for i in range(3)], 0.10, 0.035, "#c4cbdc", "#ffffff", 4)
        joints[part], parents[part] = (0.34, s * 0.56, 0.52), "body"

    claw("claw_l", 1, (0.58, 0.86, 0.46), (0.86, 0.84, 0.40), (0.95, -0.30, 0.05), (0.30, 0.95, 0.0), (0.29, 0.21, 0.20), (0, 0, -0.3))
    claw("claw_r", -1, (0.50, -0.92, 0.66), (0.56, -0.98, 1.02), (0.30, 0.10, 0.95), (-0.28, -0.95, 0.15), (0.21, 0.23, 0.29), (0.1, 0.25, 0))
    for i in range(3):
        for name, s in (("l", 1), ("r", -1)):
            part, x, back = f"leg_{i}_{name}", 0.12 - i * 0.30, 0.10 - i * 0.14
            links = [(x, s * 0.56, 0.47, 0.095), (x + back * 0.5, s * 0.86, 0.60, 0.085), (x + back, s * 1.05, 0.34, 0.072), (x + back * 1.2, s * 1.12, 0.0, 0.012)]
            for a, b in zip(links, links[1:]):
                tube(part, [(*a[:3], a[3] * 0.85), (*[a[j] * 0.3 + b[j] * 0.7 for j in range(3)], (a[3] * 0.35 + b[3] * 0.65) * 1.25), b], coral, pink, 6, side=(1, 0, 0))
            joints[part] = (x, s * 0.58, 0.47)
    return joints, parents


def switka():
    shade, fur, white = "#b39a7c", "#e6d4b2", "#fff6e0"
    joint, vein = "#7a5a48", "#b08a58"
    lump("body", (0, 0, 1.00), (0.135, 0.175, 0.14), shade, white, 2, 0.05)
    tube("body", [(0, 0, 1.02, 0.14), (0.01, 0, 1.14, 0.105), (0.02, 0, 1.28, 0.145), (0, 0, 1.42, 0.13)], fur, white, 8, 0.85)
    lump("body", (0.0, 0, 1.43), (0.19, 0.225, 0.12), fur, white, 2, 0.05)
    for k, (z, r, tall, n) in enumerate(((1.49, 0.13, 0.20, 11), (1.45, 0.18, 0.21, 13), (1.38, 0.17, 0.19, 12))):  # a thick collar of fur
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau
            spike("body", (math.cos(a) * r, math.sin(a) * r * 1.15, z), (math.cos(a), math.sin(a), (0.35, -0.5, -1.3)[k]), tall, 0.066, fur, white, 4, flat=0.6)
    # head: a pale heart with great eyes
    lump("head", (0.03, 0, 1.68), (0.165, 0.18, 0.175), fur, white, 2, 0.04, shape=lambda p: (p[0], p[1] * (1 + 0.32 * min(0, p[2] + 0.2)), p[2]))
    spike("head", (0.16, 0, 1.63), (0.45, 0, -1), 0.13, 0.05, white, "#d8c09a", 4)
    for s in (1, -1):
        lump("head", (0.135, s * 0.092, 1.69), (0.062, 0.068, 0.08), "#b8405f", "#f29ab0", 2, 0, glow=True)
        lump("head", (0.190, s * 0.080, 1.722), (0.014, 0.018, 0.02), "#ffffff", None, 1, 0, glow=True)
        for i in range(3):
            spike("head", (-0.02, s * 0.15, 1.72 - i * 0.07), (-0.6, s * 0.8, -0.2), 0.12, 0.05, fur, white, 4, flat=0.6)
        # feathered antennae
        line = [(0.06, s * 0.07, 1.83, 0.018), (0.07, s * 0.13, 1.95, 0.016), (0.06, s * 0.23, 2.05, 0.014), (0.05, s * 0.33, 2.16, 0.012), (0.05, s * 0.37, 2.32, 0.005)]
        tube("head", line, joint, vein, 4)
        for i in range(1, 4):
            for half in (0, 0.5):
                p = [line[i][j] + (line[i + 1][j] - line[i][j]) * half for j in range(3)]
                for side in (1, -1):
                    spike("head", p, (0.1, s * side * 0.9, 0.75 if side < 0 else 0.15), 0.19 - 0.03 * i, 0.022, vein, "#ecd6a4", 3)
    joints, parents = {"body": (0, 0, 1.05), "head": (0, 0, 1.52)}, {"head": "body"}
    # the lantern in the belly
    bands = [(-0.08, 1.02, 0.09), (-0.17, 0.93, 0.155), (-0.26, 0.82, 0.19), (-0.33, 0.70, 0.19), (-0.39, 0.58, 0.155), (-0.43, 0.47, 0.085), (-0.455, 0.39, 0.01)]
    tube("tail_0", [(x, 0, z, r) for x, z, r in bands], None, sides=8, glow=True, colors=["#b06a24", "#e8973a", "#ffc458", "#ffe27a", "#ffd25a", "#ffb03c", "#e8862a"])
    for i in (1, 2, 3, 4):
        x, z, r = bands[i]
        tube("tail_0", [(x + 0.008, 0, z + 0.014, r * 1.03), (x - 0.008, 0, z - 0.014, r * 1.03)], "#8a5a2c", "#b07a3c", 8)
    joints["tail_0"], parents["tail_0"] = (-0.06, 0, 1.02), "body"
    # wings: three rings of colour from the root to a ragged edge
    upper = [(0.30, 1.70), (0.62, 1.98), (1.00, 2.20), (1.30, 2.28), (1.44, 2.16), (1.40, 1.88), (1.26, 1.62), (1.10, 1.42), (0.86, 1.28), (0.48, 1.30)]
    lower = [(0.45, 1.27), (0.80, 1.24), (1.06, 1.12), (1.14, 0.92), (1.04, 0.74), (0.90, 0.66), (0.76, 0.52), (0.58, 0.55), (0.40, 0.66), (0.22, 0.92)]
    for name, s in (("l", 1), ("r", -1)):
        for part, root, edge, back in ((f"wing_t_{name}", (0.11, 1.42), upper, 0.34), (f"wing_b_{name}", (0.10, 1.24), lower, 0.30)):
            def at(p, lift=0.0):
                far = math.hypot(p[0] - root[0], p[1] - root[1])
                return (-0.10 - back * far + lift + (0.02 if part.startswith("wing_b") else 0.05) * (1 - far), s * p[0], p[1])
            verts, paint = [at(root)], ["#a67c40"]
            for k, tone in ((0.45, "#d2c294"), (0.80, "#dcd2aa"), (0.84, "#b08e50"), (1.0, "#cdb47a")):
                for i, p in enumerate(edge):
                    q = [root[j] + (p[j] - root[j]) * k for j in (0, 1)]
                    verts.append(at(q, 0.02 * (1 if i % 2 else -1) * k))
                    paint.append(tone)
            n = len(edge)
            faces = [(0, 1 + i, 2 + i) for i in range(n - 1)]
            for r in range(3):
                faces += [(1 + r * n + i, 1 + (r + 1) * n + i, 2 + (r + 1) * n + i, 2 + r * n + i) for i in range(n - 1)]
            solid(part, verts, faces if s < 0 else [f[::-1] for f in faces], None, colors=paint, jitter=0.03, glow=True, facets=True)
            for i in range(0, n, 1 if part.startswith("wing_t") else 2):  # veins
                far = [root[j] + (edge[i][j] - root[j]) * 0.95 for j in (0, 1)]
                thick = 0.03 if i == 0 or (part.startswith("wing_t") and i < 3) else 0.012
                tube(part, [(*at(root), thick), (*at(far), thick * 0.4)], vein, "#cfa868", 4, side=(1, 0, 0))
            if part.startswith("wing_t"):  # the eye of the wing, seen from both sides
                lump(part, at((0.92, 1.80)), (0.045, 0.15, 0.15), "#ffd24a", "#ffe89a", 2, 0)
                lump(part, at((0.92, 1.80)), (0.065, 0.11, 0.11), "#c04f72", "#ee8fa8", 2, 0)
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
        lump(leg, (0.075, y * 1.1, 0.645), (0.05, 0.05, 0.055), joint, "#c9a98c", 1, 0.03)
        tube(leg, [(0.06, y * 1.1, 0.64, 0.052), (0.01, y * 1.1, 0.52, 0.062), (-0.05, y * 1.1, 0.36, 0.032)], fur, white, 6)
        lump(leg, (-0.05, y * 1.1, 0.35), (0.036,) * 3, joint, "#a5806a", 1, 0.03)
        for d in (-0.3, 0.3):
            spike(leg, (-0.05, y * 1.1, 0.34), (0.5, d, -1), 0.17, 0.03, white, joint, 4)
        joints[leg], parents[leg] = (0, y, 0.96), "body"
    return joints, parents


def zgliszcz():
    char, bark, ash = "#1f1c22", "#35303a", "#6b6068"
    bone, pale, hot, violet = "#a89878", "#f4ead0", ["#ffd25a", "#ff8a24", "#f2521a"], "#8a3cf0"

    def crack(part, points, fat=0.022):
        tube(part, [(*p, fat * (0.35 if i in (0, len(points) - 1) else 1)) for i, p in enumerate(points)], None, sides=4, glow=True, colors=["#c8340c" if i in (0, len(points) - 1) else "#ff7a1c" for i in range(len(points))], side=(0.2, 0.9, 0.3))

    # trunk: bundles of burnt wood, leaning forward
    tube("body", [(-0.02, 0, 0.98, 0.19), (0.0, 0, 1.18, 0.175), (0.05, 0, 1.46, 0.31), (0.05, 0, 1.68, 0.33), (0.09, 0, 1.84, 0.15), (0.15, 0, 1.94, 0.11)], char, bark, 9, 0.72)
    for s in (1, -1):
        for i, (z, y, big) in enumerate(((1.66, 0.15, 1.0), (1.55, 0.16, 1.0), (1.43, 0.13, 0.85))):  # ribs of bark
            stone("body", (0.215 - i * 0.02, s * y, z), (0.095, 0.15 * big, 0.055), bark, ash, 0.5, (s * 0.35, 0, s * 0.35), detail=2)
        for i in range(3):
            stone("body", (0.125 - i * 0.012, s * 0.065, 1.30 - i * 0.085), (0.05, 0.06, 0.038), bark, ash, 0.5, detail=1)
        tube("body", [(-0.16, s * 0.10, 1.10, 0.06), (-0.17, s * 0.17, 1.42, 0.10), (-0.12, s * 0.22, 1.74, 0.07)], char, ash, 5)
        crack("body", [(0.30, s * 0.015, 1.52), (0.315, s * 0.10, 1.585), (0.27, s * 0.22, 1.625)])
        crack("body", [(0.29, s * 0.01, 1.41), (0.275, s * 0.12, 1.475), (0.22, s * 0.22, 1.50)], 0.018)
        crack("body", [(0.26, s * 0.01, 1.35), (0.22, s * 0.12, 1.34)], 0.016)
    crack("body", [(0.27, 0.01, 1.74), (0.325, -0.015, 1.62), (0.325, 0.02, 1.50), (0.28, -0.01, 1.38), (0.19, 0.0, 1.29)], 0.027)
    # a mantle of ash feathers on the back and shoulders
    for k, (z, r, tall, n) in enumerate(((1.84, 0.20, 0.34, 9), (1.74, 0.30, 0.40, 11), (1.58, 0.29, 0.36, 9))):
        for i in range(n):
            a = math.radians(90 + 180 * (i + 0.5 * (k % 2)) / (n - 0.5))
            spike("body", (0.02 + math.cos(a) * r * 0.75, math.sin(a) * r * 1.15, z), (math.cos(a) - 0.25, math.sin(a) * 0.95, (0.95, 0.35, -0.45)[k]), tall * random.uniform(0.75, 1.15), 0.065, "#4a444e", "#a49ca4", 4, flat=0.55)
    # cloth around the hips
    cloth, rag = "#3a2d28", "#75604e"
    sheet("body", [skirt(1.10, 0.185, 0.225, 0, 330, 12), skirt(1.00, 0.215, 0.255, 0, 330, 12)], rag, "#8a745e", 0.03, cloth)
    sheet("body", [skirt(1.05, 0.215, 0.25, 20, 350, 12), skirt(0.95, 0.235, 0.27, 20, 350, 12)], cloth, rag, 0.03, cloth)
    joints, parents = {"body": (0, 0, 1.0), "head": (0.12, 0, 1.90)}, {"head": "body"}
    for name, a0, a1, x, y in (("cloth_fl", 22, 92, 0.12, 0.14), ("cloth_bl", 86, 182, -0.14, 0.10), ("cloth_br", 178, 274, -0.14, -0.10), ("cloth_fr", 268, 338, 0.12, -0.14)):
        sheet(name, [skirt(0.99, 0.215, 0.25, a0, a1, 6), skirt(0.82, 0.265, 0.30, a0, a1, 6, -0.01, 0.03), skirt(0.64, 0.30, 0.335, a0, a1, 6, -0.02, 0.06, (0.05, -0.08, 0.02, -0.10, 0.04, -0.05))], cloth, rag, 0.022, "#241c1c")
        joints[name], parents[name] = (x, y, 1.0), "body"
    sheet("cloth_f", [[(0.235, -0.13, 1.02), (0.265, 0, 1.03), (0.235, 0.13, 1.02)], [(0.28, -0.12, 0.80), (0.315, 0, 0.79), (0.28, 0.12, 0.80)], [(0.29, -0.09, 0.58), (0.33, 0.01, 0.55), (0.29, 0.09, 0.60)], [(0.29, -0.05, 0.50), (0.32, 0.0, 0.38), (0.29, 0.04, 0.47)]], "#4a3a32", "#8a745e", 0.02, cloth)
    joints["cloth_f"], parents["cloth_f"] = (0.22, 0, 1.0), "body"
    # the skull of a deer
    lump("head", (0.25, 0, 2.06), (0.185, 0.155, 0.15), bone, pale, 2, 0.03)
    tube("head", [(0.30, 0, 2.05, 0.135), (0.41, 0, 1.96, 0.105), (0.495, 0, 1.83, 0.08), (0.545, 0, 1.71, 0.058)], bone, pale, 8, 0.75)
    tube("head", [(0.24, 0, 1.95, 0.09), (0.36, 0, 1.83, 0.065), (0.475, 0, 1.69, 0.035)], "#6b5c48", bone, 6, 0.6)
    for s in (1, -1):
        stone("head", (0.335, s * 0.105, 2.055), (0.062, 0.052, 0.058), "#1a1220", None, 0.8, detail=2)
        lump("head", (0.380, s * 0.122, 2.055), (0.030, 0.030, 0.034), "#a04cff", "#e6c8ff", 1, 0, glow=True)
        spike("head", (0.28, s * 0.10, 2.135), (1, s * 0.25, -0.35), 0.20, 0.035, bone, pale, 4)  # brow
        spike("head", (0.30, s * 0.115, 1.985), (0.8, -s * 0.2, -0.75), 0.24, 0.032, bone, pale, 4)  # cheek
        tube("head", [(0.540, s * 0.024, 1.80, 0.010), (0.578, s * 0.024, 1.725, 0.018)], "#1a1220", None, 4)
        for d in (0.0, 0.035):
            spike("head", (0.545 - d, s * 0.03, 1.71 + d), (0.12, 0, -1), 0.085, 0.014, pale, None, 4)
        horn = [(0.19, s * 0.09, 2.15, 0.058), (0.13, s * 0.25, 2.24, 0.052), (0.09, s * 0.43, 2.30, 0.048), (0.09, s * 0.57, 2.42, 0.040), (0.13, s * 0.63, 2.58, 0.030)]
        tube("head", horn, "#4a342c", "#7a5a48", 6)
        tube("head", [(0.13, s * 0.63, 2.57, 0.030), (0.17, s * 0.645, 2.68, 0.024), (0.22, s * 0.62, 2.80, 0.003)], None, sides=5, glow=True, colors=[hot[2], hot[1], hot[0]])
        for root, tip, ember in (((0.10, s * 0.38, 2.28), (0.16, s * 0.38, 2.54), False), ((0.09, s * 0.52, 2.37), (0.10, s * 0.78, 2.50), True), ((0.14, s * 0.22, 2.22), (0.24, s * 0.26, 2.40), False), ((0.09, s * 0.47, 2.33), (-0.08, s * 0.60, 2.44), True)):
            mid = [root[i] * 0.45 + tip[i] * 0.55 - (0.03 if i == 2 else 0) for i in range(3)]
            tube("head", [(*root, 0.036), (*mid, 0.027)] + ([] if ember else [(*tip, 0.004)]), "#4a342c", "#7a5a48", 5, side=(1, 0, 0.2))
            if ember:
                tube("head", [(*mid, 0.027), (*tip, 0.003)], None, sides=5, glow=True, colors=[hot[2], hot[0]], side=(1, 0, 0.2))
    for name, s in (("l", 1), ("r", -1)):
        arm, fore, leg, shin = f"arm_{name}", f"fore_{name}", f"leg_{name}", f"shin_{name}"
        stone(arm, (0.03, s * 0.43, 1.68), (0.17, 0.15, 0.16), bark, ash, 0.6, (s * -0.5, 0, 0))
        stone(arm, (0.02, s * 0.52, 1.55), (0.13, 0.09, 0.16), char, ash, 0.6, (s * 0.2, 0, 0))
        crack(arm, [(0.13, s * 0.38, 1.80), (0.19, s * 0.45, 1.72), (0.165, s * 0.53, 1.66)], 0.02)
        tube(arm, [(0.02, s * 0.46, 1.60, 0.10), (0.02, s * 0.55, 1.42, 0.105), (0.02, s * 0.60, 1.22, 0.07)], char, bark, 6)
        tube(fore, [(0.02, s * 0.60, 1.24, 0.075), (0.10, s * 0.645, 1.08, 0.10), (0.18, s * 0.68, 0.88, 0.06)], char, ash, 6)
        spike(fore, (0.00, s * 0.63, 1.10), (-0.30, s * 0.12, 1), 0.30, 0.05, bark, ash, 4)
        spike(fore, (0.06, s * 0.71, 1.06), (-0.10, s * 0.25, 1), 0.24, 0.045, bark, ash, 4)
        crack(fore, [(0.125, s * 0.715, 1.16), (0.17, s * 0.735, 1.06), (0.18, s * 0.725, 0.97)], 0.02)
        stone(fore, (0.20, s * 0.69, 0.82), (0.075, 0.085, 0.07), bark, ash, 0.6, detail=1)
        for dx, dy in ((0.35, 0.55), (0.55, 0.15), (0.50, -0.25), (0.05, -0.75)):
            a = (0.20 + dx * 0.11, s * (0.69 + dy * 0.11), 0.79)
            b = (0.22 + dx * 0.26, s * (0.69 + dy * 0.22), 0.68)
            tube(fore, [(*a, 0.033), (*b, 0.027)], bark, ash, 5)
            tip = (b[0] + 0.05, b[1] - s * dy * 0.06, b[2] - 0.17)
            tube(fore, [(*b, 0.032), (*[(b[i] + tip[i]) / 2 + (0.025 if i == 0 else 0) for i in range(3)], 0.027), (*tip, 0.003)], None, sides=4, glow=True, colors=["#6a2ad0", "#9a50ff", "#d8a8ff"])
        y = s * 0.17
        tube(leg, [(0, y * 0.8, 1.02, 0.13), (0.05, y * 1.05, 0.78, 0.125), (0.07, y * 1.15, 0.56, 0.08)], char, bark, 7)
        stone(leg, (0.12, y * 1.1, 0.76), (0.06, 0.09, 0.17), bark, ash, 0.5, (0, -0.1, 0))
        stone(shin, (0.12, y * 1.15, 0.55), (0.07, 0.085, 0.085), bark, ash, 0.5, detail=1)
        tube(shin, [(0.07, y * 1.15, 0.57, 0.08), (0.02, y * 1.2, 0.38, 0.105), (-0.01, y * 1.2, 0.14, 0.07)], char, bark, 7)
        stone(shin, (0.09, y * 1.2, 0.34), (0.05, 0.075, 0.17), bark, ash, 0.5, (0, 0.12, 0))
        stone(shin, (0.04, y * 1.2, 0.08), (0.13, 0.095, 0.08), char, ash, 0.6, detail=1)
        for d in (-0.5, -0.17, 0.17, 0.5):  # feet like roots
            tube(shin, [(0.06, y * 1.2 + d * 0.11, 0.09, 0.042), (0.19, y * 1.2 + d * 0.22, 0.055, 0.036), (0.30, y * 1.2 + d * 0.28, 0.01, 0.006)], bark, ash, 5)
        joints.update({arm: (0.02, s * 0.40, 1.68), fore: (0.02, s * 0.60, 1.23), leg: (0, y, 0.98), shin: (0.07, y * 1.15, 0.56)})
        parents.update({arm: "body", fore: arm, shin: leg})
    return joints, parents


HEROES = {"iskrak": iskrak, "glazomir": glazomir, "szkwalia": szkwalia, "perlosz": perlosz, "switka": switka, "zgliszcz": zgliszcz}
os.makedirs(OUT, exist_ok=True)
for hero in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else HEROES):
    kit.start()
    joints, parents = HEROES[hero]()
    kit.finish(os.path.join(OUT, hero + ".glb"), joints, parents)
