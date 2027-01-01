"""Model of the fourth wave after her card picture: Glimra (crystal). Used by make_heroes.py."""
import math, random
import kit
from kit import chunk, grow, hand, lit, lump, sheet, skirt, spike, stone, tube
from wave3 import _crack, _ring

GREEN = [lit("#0f7a52"), lit("#25c47e"), lit("#a8ffd8")]
HONEY = [lit("#a86a10"), lit("#f0aa2e"), lit("#ffeaa0")]
CLEAR = [lit("#9ad8e8"), lit("#e4f6ff"), lit("#ffffff")]
GOLD = lit("#ffc646")


def _gem(part, root, way, tall, fat, look, sides=6):
    """A prism with a pointed end: dark at the root, light at the tip."""
    d = kit.Vector(way).normalized()
    r = kit.Vector(root)
    points = [(*r, fat * 0.55), (*(r + d * tall * 0.16), fat), (*(r + d * tall * 0.74), fat * 0.90), (*(r + d * tall), fat * 0.03)]
    side = (0, 1, 0) if abs(d.y) < 0.8 else (1, 0, 0)
    tube(part, points, None, None, sides, 1.0, True, random.uniform(0, 1), [look[0], look[0], look[1], look[2]], side=side, facets=True)


def _claws(part, at, out, fingers):
    """A stone hand that ends in emerald claws."""
    x, y, z = at
    hand(part, at, out, fingers, "#6a5f58", "#b3a596")
    for i, (dx, dy, dz) in enumerate(fingers):
        k = 0.15 if i < 3 else 0.11
        spike(part, (x + dx * k, y + dy * k, z + dz * k + out * 0.03), (dx, dy, dz + out * 0.5), 0.105, 0.021, None, None, 4, True, colors=[GREEN[1], GREEN[1], GREEN[2]])


def glimra():
    """A thief of crystals, in love with the flash of breaking ones."""
    skin, light = "#6a5f58", "#b3a596"
    coat, fold, inside, edge = "#4a2a1a", "#94603c", "#2a1812", "#b88452"
    dark, grey, sash, weave = "#211c22", "#45404a", "#b07a18", "#f0c04c"
    # body: a fitted leather coat, open at the neck
    tube("body", [(0, 0, 0.99, 0.172), (0.0, 0, 1.11, 0.142), (0.015, 0, 1.25, 0.170), (0.025, 0, 1.38, 0.200), (0.0, 0, 1.51, 0.160), (0.0, 0, 1.57, 0.080)], coat, fold, 10, 0.78)
    for s in (1, -1):
        lump("body", (0.095, s * 0.075, 1.360), (0.085, 0.082, 0.080), coat, fold, 1, 0.02)
        tube("body", [(0.168, s * 0.018, 1.20, 0.012), (0.185, s * 0.055, 1.33, 0.030), (0.150, s * 0.105, 1.46, 0.046), (0.080, s * 0.125, 1.545, 0.030)], fold, edge, 5, 0.35, side=(0.5, s, 0))
        chunk("body", (0.0, s * 0.215, 1.505), (0.085, 0.072, 0.022), fold, edge, turn=(s * -0.35, 0, 0), cut=0.25)
        lump("body", (0.045, s * 0.245, 1.515), (0.014, 0.014, 0.012), "#c8ccd0", "#ffffff", 1, 0)
    tube("body", [(0.140, 0, 1.33, 0.012), (0.145, 0, 1.43, 0.052), (0.085, 0, 1.54, 0.068)], skin, light, 6, 0.5)
    _crack("body", [(0.172, 0.018, 1.47), (0.178, -0.006, 1.43), (0.172, 0.012, 1.395), (0.170, 0.0, 1.36)], 0.008, GOLD)
    sheet("body", [skirt(z, rx, ry, 58, 302, 11) for z, rx, ry in ((1.720, 0.185, 0.190), (1.62, 0.145, 0.165), (1.53, 0.115, 0.145))], coat, edge, 0.025, fold)
    for z in (1.15, 1.21, 1.27):
        lump("body", (0.158 + (z - 1.15) * 0.22, 0.012, z), (0.012, 0.014, 0.014), "#c8a050", "#fff0b0", 1, 0)
    # sash, two belts, a pouch
    tube("body", [(0, 0, 1.00, 0.190), (0, 0, 1.055, 0.180), (0, 0, 1.105, 0.168)], sash, weave, 11, 0.80)
    _ring("body", (0, 0, 1.055), 0.186, 0.021, coat, fold, 12, -0.06, 0.82)
    _ring("body", (0, 0, 0.975), 0.200, 0.023, coat, fold, 12, 0.16, 0.84)
    chunk("body", (0.192, -0.01, 1.045), (0.014, 0.038, 0.034), "#a87c20", "#ffe28a", cut=0.2)
    chunk("body", (0.06, -0.205, 0.925), (0.060, 0.038, 0.060), coat, fold, turn=(0.1, 0, 0.1), cut=0.22)
    joints, parents = {"body": (0, 0, 1.00), "head": (0.0, 0, 1.58)}, {"head": "body"}
    # the tails of the coat and the end of the sash
    for name, a0, a1 in (("fl", 44, 98), ("fr", -98, -44), ("bl", 92, 182), ("br", 178, 268)):
        part = "cloth_" + name
        sheet(part, [skirt(z, rx, ry, a0, a1, 6, wave=w) for z, rx, ry, w in ((1.01, 0.175, 0.185, 0), (0.78, 0.255, 0.265, 0.02), (0.54, 0.345, 0.345, 0.035))], coat, fold, 0.022, inside)
        sheet(part, [skirt(z, rx, ry, a0, a1, 6, wave=0.04, hem=(0.0, -0.03)) for z, rx, ry in ((0.545, 0.345, 0.345), (0.33, 0.430, 0.425))], coat, fold, 0.022, inside)
        sheet(part, [skirt(z, rx, ry, a0, a1, 6, wave=0.04, hem=(0.0, -0.03)) for z, rx, ry in ((0.345, 0.430, 0.425), (0.300, 0.446, 0.440))], edge, "#d8a870", 0.022, fold)
        mid = math.radians((a0 + a1) / 2)
        joints[part], parents[part] = (math.cos(mid) * 0.16, math.sin(mid) * 0.16, 1.00), "body"
    sheet("cloth_fs", [[(0.175 - k * 0.012 + 0.015 * math.sin(k * 1.4), 0.09 + w + k * 0.030, 1.02 - k * 0.105) for w in (0.055 + k * 0.006, 0.0, -0.055 - k * 0.006)] for k in range(6)], sash, weave, 0.014, "#8a5c10")
    joints["cloth_fs"], parents["cloth_fs"] = (0.17, 0.09, 1.02), "body"
    for name, s in (("l", 1), ("r", -1)):
        leg, shin = f"leg_{name}", f"shin_{name}"
        y = s * 0.095
        tube(leg, [(0, y, 1.00, 0.112), (0.015, y * 1.06, 0.78, 0.094), (0.015, y * 1.1, 0.53, 0.066)], dark, grey, 7)
        if s > 0:
            tube(leg, [(0.012, y * 1.05, 0.765, 0.103), (0.012, y * 1.05, 0.800, 0.105)], coat, fold, 7)
            chunk(leg, (0.108, y * 1.15, 0.782), (0.012, 0.024, 0.024), "#a87c20", "#ffe28a", cut=0.2)
        tube(shin, [(0.0, y * 1.1, 0.06, 0.066), (-0.01, y * 1.1, 0.25, 0.078), (0.0, y * 1.1, 0.44, 0.080)], coat, fold, 8)
        tube(shin, [(0.0, y * 1.1, 0.395, 0.098), (0.0, y * 1.1, 0.50, 0.108)], fold, edge, 8)
        for z in (0.13, 0.27):
            tube(shin, [(0.0, y * 1.1, z, 0.083), (0.0, y * 1.1, z + 0.028, 0.083)], inside, coat, 8)
            chunk(shin, (0.078, y * 1.1, z + 0.014), (0.012, 0.020, 0.020), "#a87c20", "#ffe28a", cut=0.2)
        lump(shin, (0.065, y * 1.1, 0.050), (0.150, 0.068, 0.056), coat, fold, 1, 0.02)
        chunk(shin, (0.055, y * 1.1, 0.010), (0.160, 0.070, 0.014), inside, coat, cut=0.3)
        joints[leg], joints[shin], parents[shin] = (0, y, 0.99), (0.015, y * 1.1, 0.52), leg
    # arms with rolled sleeves: the right one lifts a clear crystal, the left one reaches for more
    for name, s, elbow, wrist in (("l", 1, (0.06, 0.400, 1.230), (0.300, 0.440, 1.110)), ("r", -1, (0.07, -0.440, 1.300), (0.215, -0.560, 1.500))):
        arm, fore = f"arm_{name}", f"fore_{name}"
        e, w = kit.Vector(elbow), kit.Vector(wrist)
        d = (w - e).normalized()
        tube(arm, [(0.0, s * 0.190, 1.475, 0.078), (0.02, s * 0.290, 1.385, 0.076), (*e, 0.072)], coat, fold, 7)
        tube(fore, [(*(e - d * 0.03), 0.074), (*(e + d * 0.045), 0.088), (*(e + d * 0.085), 0.084)], fold, edge, 7)
        tube(fore, [(*(e + d * 0.05), 0.052), (*(e + d * 0.14), 0.056), (*w, 0.038)], skin, light, 7, rough=0.03)
        out = kit.Vector((0, 0, 1)) - d * d.z
        out = (out + kit.Vector((0.3, s * 0.9, 0))).normalized()
        side = d.cross(out)
        _crack(fore, [tuple(e + d * 0.09 + out * 0.060), tuple(e + d * 0.13 + out * 0.058 + side * 0.018), tuple(e + d * 0.17 + out * 0.054 - side * 0.010), tuple(w + out * 0.040)], 0.008, GOLD)
        joints[arm], joints[fore] = (0, s * 0.185, 1.47), elbow
        parents[arm], parents[fore] = "body", arm
    first = len(kit.parts["fore_l"])
    _claws("fore_l", (0.345, 0.445, 1.085), -1.0, ((0.9, 0.35, 0.1), (1.0, 0.0, 0.0), (0.9, -0.40, 0.05), (0.35, -0.9, -0.1)))
    grow("fore_l", (0.345, 0.445, 1.085), 1.12, first)
    first = len(kit.parts["fore_r"])
    _claws("fore_r", (0.228, -0.572, 1.550), 0.3, ((0.9, 0.35, 0.75), (0.95, -0.15, 0.75), (0.5, -0.85, 0.75), (-0.6, 0.45, 0.8)))
    grow("fore_r", (0.228, -0.572, 1.550), 1.12, first)
    tube("fore_r", [(0.285, -0.580, 1.590, 0.030), (0.285, -0.580, 1.665, 0.088), (0.285, -0.580, 1.840, 0.088), (0.285, -0.580, 1.945, 0.004)], None, None, 6, 1.0, True, 0.3, [CLEAR[0], CLEAR[1], CLEAR[1], CLEAR[2]], facets=True)
    for z, c in ((1.77, "#8affc8"), (1.84, "#ffd76a")):
        tube("fore_r", [(0.285, -0.580, z - 0.05, 0.092), (0.285, -0.580, z - 0.028, 0.092)], None, None, 6, 1.0, True, 0.3, [lit(c)] * 2)
    # the fan of stolen crystals
    random.seed(11)
    for ring, count, r0, tall, fat, back in ((0, 13, 0.16, 0.80, 0.070, -0.30), (1, 11, 0.12, 0.52, 0.058, -0.62), (2, 7, 0.06, 0.36, 0.052, -1.2)):
        for i in range(count):
            a = math.radians(-118 + 236 * (i + 0.25 * ring) / (count - 1)) if ring < 2 else i * math.tau / count
            k = 1.0 + 0.30 * math.sin(i * 2.6 + ring) + (0.18 if 0 < a < 1.5 and ring == 0 else 0)  # higher on one side, as if she kept adding
            look = HONEY if (i + ring) % 3 == 1 else GREEN
            y, z = math.sin(a), math.cos(a)
            _gem("fan", (-0.17 - 0.02 * ring, y * r0, 1.32 + z * r0), (back * 0.6, y, z), tall * k, fat * (0.85 + 0.3 * (i % 2)), look)
    stone("fan", (-0.16, 0, 1.32), (0.09, 0.17, 0.17), skin, light, 0.8, detail=1, rough=0.1)
    joints["fan"], parents["fan"] = (-0.14, 0, 1.32), "body"
    # shards that hang around her
    for i, (x, y, z, look) in enumerate(((0.28, 0.62, 1.62, HONEY), (-0.10, -0.72, 1.02, GREEN), (0.38, -0.52, 0.86, HONEY), (0.10, 0.66, 0.66, GREEN))):
        part = f"float_{i}"
        for s in (1, -1):
            spike(part, (x, y, z), (0.2, 0.1, s), 0.10, 0.036, None, None, 4, True, belly=0.05, facets=True, colors=[look[1], look[1], look[2]])
        joints[part], parents[part] = (x, y, z), "body"
    # head: a wide, delighted grin
    tube("head", [(0.0, 0, 1.52, 0.064), (0.015, 0, 1.67, 0.058)], skin, light, 7)
    _crack("head", [(0.060, 0.030, 1.555), (0.068, 0.012, 1.595), (0.062, 0.030, 1.630), (0.055, 0.036, 1.665)], 0.007, GOLD)
    def face(v):
        k = 1 - 0.34 * max(0, -v.z) ** 1.3
        return (v.x * (k + 0.05), v.y * k, v.z)
    lump("head", (0.030, 0, 1.800), (0.128, 0.112, 0.150), skin, light, 2, 0.012, shape=face)
    lump("head", (0.112, 0, 1.682), (0.030, 0.038, 0.026), skin, light, 1, 0.02)
    spike("head", (0.148, 0, 1.815), (0.34, 0, -0.9), 0.070, 0.018, light, "#cdbfae", 4)
    smile = [(-0.066, 1.752), (-0.040, 1.722), (0.0, 1.712), (0.040, 1.722), (0.066, 1.752)]
    fx = lambda y, z: 0.135 - 8.0 * y * y - 0.10 * max(0, 1.752 - z)
    tube("head", [(fx(y, z), y, z + 0.006, 0.006 + 0.020 * (1 - abs(y) / 0.07)) for y, z in smile], "#2a0e14", None, 6, 0.5, side=(0, 0, 1))
    tube("head", [(fx(y, z) + 0.006, y * 0.88, z + 0.017, 0.003 + 0.0085 * (1 - abs(y) / 0.08)) for y, z in smile], "#f4f0e6", "#ffffff", 5, 0.5, side=(0, 0, 1))
    tube("head", [(fx(y, z) + 0.004, y * 1.03, z - 0.017 * (1 - abs(y) / 0.07) + 0.002, 0.0065) for y, z in smile], "#5c2c30", "#7c4044", 4, side=(0, 0, 1))
    for s in (1, -1):
        lump("head", (0.122, s * 0.050, 1.826), (0.026, 0.035, 0.026), "#1a1216", None, 1, 0)
        lump("head", (0.131, s * 0.049, 1.825), (0.020, 0.028, 0.0205), "#fff4d8", None, 1, 0)
        lump("head", (0.147, s * 0.047, 1.825), (0.008, 0.0165, 0.0175), lit("#ffb824"), None, 1, 0, glow=True)
        lump("head", (0.1535, s * 0.046, 1.825), (0.004, 0.007, 0.008), "#1c0e08", None, 1, 0)
        tube("head", [(0.158, s * 0.018, 1.853, 0.007), (0.150, s * 0.054, 1.884, 0.012), (0.112, s * 0.092, 1.880, 0.005)], "#0e2018", "#1a3a2a", 5, side=(1, 0, 0))
        lump("head", (0.075, s * 0.070, 1.760), (0.050, 0.030, 0.036), skin, light, 1, 0.02)
        spike("head", (0.01, s * 0.108, 1.800), (-0.35, s * 0.7, 0.65), 0.11, 0.030, skin, light, 4, flat=0.5)
        _crack("head", [(0.118, s * 0.083, 1.796), (0.104, s * 0.098, 1.772), (0.092, s * 0.094, 1.742), (0.070, s * 0.092, 1.712)] if s > 0 else [(0.140, -0.045, 1.880), (0.128, -0.056, 1.905), (0.124, -0.040, 1.925)], 0.0075, GOLD)
        # two long feelers of light
        stem = [(0.095, s * 0.040, 1.915, 0.013), (0.120, s * 0.060, 2.055, 0.011), (0.070, s * 0.100, 2.180, 0.010), (-0.070, s * 0.145, 2.245, 0.009), (-0.210, s * 0.190, 2.215, 0.008)]
        tube("head", stem, None, None, 5, glow=True, colors=[lit("#e08a1c"), GOLD, GOLD, GOLD, lit("#ffe89a")])
        lump("head", (-0.240, s * 0.200, 2.200), (0.036, 0.022, 0.022), lit("#ffe06a"), lit("#fff8d0"), 1, 0, glow=True)
    hair, shine = "#0e3a28", "#2c8a5c"
    lump("head", (-0.022, 0, 1.870), (0.132, 0.122, 0.108), hair, shine, 1, 0.04)
    for k in range(7):  # combed back, crystal at the ends
        y = (k - 3) * 0.034
        high = 0.022 * (3 - abs(k - 3))
        tube("head", [(0.112 - abs(y) * 0.4, y, 1.900, 0.018), (0.050, y * 1.25, 1.955 + high * 0.5, 0.034), (-0.080, y * 1.5, 1.945 + high, 0.036), (-0.150, y * 1.7, 1.910 + high, 0.026)], hair, shine, 5, 0.7)
        _gem("head", (-0.125, y * 1.65, 1.915 + high), (-1.0, y * 3.0, 0.35 + 0.10 * (k % 2)), 0.15 + 0.03 * (k % 3), 0.028, GREEN, 5)
    for s in (1, -1):
        for k in range(3):
            _gem("head", (-0.085, s * 0.095, 1.870 - k * 0.055), (-0.9, s * 0.45, 0.05 - 0.15 * k), 0.14, 0.026, GREEN, 5)
    grow("head", (0.01, 0, 1.60), 1.20)
    return joints, parents
