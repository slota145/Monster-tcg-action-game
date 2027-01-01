"""Builds the models of heroes after their card pictures (art/karty): assets/models/heroes/<id>.glb.
Usage: blender -b --factory-startup -P tools/blender/make_heroes.py [-- id ...]
Names of the parts tell src/battle/hero_body.gd how to move them: body, head, arm_*, fore_*, leg_*, shin_*, cloth_*, hair_*, float_*."""
import math, os, random, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import lump, sheet, solid, tube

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


HEROES = {"iskrak": iskrak}
os.makedirs(OUT, exist_ok=True)
for hero in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else HEROES):
    kit.start()
    joints, parents = HEROES[hero]()
    kit.finish(os.path.join(OUT, hero + ".glb"), joints, parents)
