"""Models of the third wave after their card pictures: Basalda (lava) and Rimvald (ice). Used by make_heroes.py."""
import math, random
import kit
from kit import chunk, grow, hand, lit, lump, sheet, skirt, spike, stone, tube

LAVA = [lit("#ffe27a"), lit("#ffb23a"), lit("#ff7a1e"), lit("#d8401a")]


def _crack(part, points, wide=0.009, color=None):
    """A thin glowing line on the skin: points a hair above the surface."""
    n = len(points)
    tube(part, [(*p, wide * (1.0 if 0 < i < n - 1 else 0.35)) for i, p in enumerate(points)], None, sides=4, glow=True, colors=[color or LAVA[1]] * n)


def _ring(part, at, r, thick, color, top=None, n=12, tilt=0.0, flat=1.0):
    """A hoop lying flat (tilt turns it around Y)."""
    x, y, z = at
    points = []
    for i in range(n + 1):
        a = i * math.tau / n
        dx, dy = math.cos(a) * r, math.sin(a) * r * flat
        points.append((x + dx * math.cos(tilt), y + dy, z + dx * math.sin(tilt), thick))
    for p, q in zip(points, points[1:]):
        tube(part, [p, q], color, top, 5, side=(0, 0, 1))


def basalda():
    """A grandmother of stone with a cauldron of lava on her back."""
    skin, light, dress, fold, apron = "#4a4854", "#8a8796", "#2c4a30", "#5a8050", "#e0cfa8"
    iron, edge, leather, strap = "#24222a", "#5c5866", "#4a2c1c", "#8a5a38"
    # body: broad as a door
    tube("body", [(0, 0, 0.60, 0.36), (0.02, 0, 0.78, 0.365), (0.03, 0, 0.98, 0.375), (0.03, 0, 1.16, 0.37), (0.0, 0, 1.30, 0.30), (0.0, 0, 1.39, 0.17)], dress, fold, 11, 0.90)
    tube("body", [(0.03, 0, 0.765, 0.385), (0.03, 0, 0.825, 0.385)], "#cbb78e", apron, 11, 0.90)
    bib = [skirt(z, rx, ry, -w, w, 7, x=0.02) for z, rx, ry, w in ((1.20, 0.355, 0.375, 34), (1.02, 0.372, 0.392, 44), (0.80, 0.378, 0.392, 54))]
    sheet("body", bib, "#cdb98f", apron, 0.02, "#a8946c")
    for s in (1, -1):
        stone("body", (0.0, s * 0.325, 1.235), (0.155, 0.135, 0.125), dress, fold, 0.9, detail=1)
        tube("body", [(0.345, s * 0.170, 1.19, 0.030), (0.235, s * 0.190, 1.325, 0.032), (0.0, s * 0.195, 1.405, 0.034), (-0.22, s * 0.20, 1.33, 0.034)], leather, strap, 5, 0.5, side=(0, 1, 0))
        tube("body", [(0.345, s * 0.175, 1.20, 0.030), (0.340, s * 0.280, 1.02, 0.030), (0.16, s * 0.385, 0.90, 0.030), (-0.18, s * 0.34, 0.86, 0.030)], leather, strap, 5, 0.5, side=(0, 1, 0))
        chunk("body", (0.352, s * 0.185, 1.175), (0.020, 0.048, 0.048), "#8c8a94", "#d2d0da", cut=0.2)
    # the cauldron
    x = -0.60
    prof = [(0.58, 0.16), (0.66, 0.33), (0.84, 0.46), (1.04, 0.49), (1.24, 0.455), (1.40, 0.375), (1.455, 0.40)]
    tube("body", [(x, 0, z, r) for z, r in prof], iron, edge, 12)
    _ring("body", (x, 0, 1.475), 0.395, 0.045, "#34313a", "#7c7886", 14)
    _ring("body", (x, 0, 1.00), 0.492, 0.030, leather, strap, 14)
    tube("body", [(x, 0, 1.43, 0.355), (x, 0, 1.475, 0.350)], None, sides=12, glow=True, colors=[LAVA[3], LAVA[2]])
    for i in range(9):
        a, r = i * 2.4, 0.07 + 0.030 * i
        k = 0.045 + 0.022 * (i % 3)
        lump("body", (x + math.cos(a) * r, math.sin(a) * r, 1.475), (k, k, k * 0.75), LAVA[3], LAVA[1], 1, 0.03, glow=True)
    for a, drop in ((0.5, 0.20), (2.2, 0.30), (3.6, 0.24), (5.2, 0.16)):
        c, d = math.cos(a), math.sin(a)
        tube("body", [(x + c * 0.36, d * 0.36, 1.49, 0.035), (x + c * 0.445, d * 0.445, 1.475, 0.042), (x + c * 0.452, d * 0.452, 1.475 - drop * 0.6, 0.026), (x + c * 0.470, d * 0.470, 1.475 - drop, 0.036)], None, sides=5, glow=True, colors=[LAVA[0], LAVA[1], LAVA[1], LAVA[2]])
    for s in (1, -1):
        lump("body", (x, s * 0.475, 1.22), (0.05, 0.045, 0.05), edge, "#8a8696", 1, 0.02)
        for i in range(8):
            a, b = i * math.tau / 8, (i + 1) * math.tau / 8
            tube("body", [(x + math.sin(a) * 0.085, s * 0.515, 1.135 + math.cos(a) * 0.085, 0.017), (x + math.sin(b) * 0.085, s * 0.515, 1.135 + math.cos(b) * 0.085, 0.017)], iron, "#8a8696", 4)
    for a in (0.9, 3.1, 5.3):
        spike("body", (x + math.cos(a) * 0.27, math.sin(a) * 0.27, 0.70), (math.cos(a) * 0.5, math.sin(a) * 0.5, -1), 0.24, 0.055, iron, edge, 5)
    joints, parents = {"body": (0, 0, 0.72), "head": (0.02, 0, 1.40)}, {"head": "body"}
    # dress with an apron burnt at the hem
    for name, a0, a1 in (("f", -84, 84), ("bl", 78, 182), ("br", 178, 282)):
        part = "cloth_" + name
        n = 9 if name == "f" else 7
        sheet(part, [skirt(z, rx, ry, a0, a1, n, wave=w) for z, rx, ry, w in ((0.80, 0.370, 0.345, 0), (0.58, 0.440, 0.430, 0.02), (0.38, 0.500, 0.490, 0.03), (0.20, 0.545, 0.540, 0.04))], dress, fold, 0.025, "#1c2e20")
        mid = math.radians((a0 + a1) / 2)
        joints[part], parents[part] = (math.cos(mid) * 0.3, math.sin(mid) * 0.3, 0.80), "body"
    sheet("cloth_f", [skirt(z, rx, ry, -w, w, 9, wave=v) for z, rx, ry, w, v in ((0.815, 0.388, 0.372, 56, 0), (0.58, 0.462, 0.452, 54, 0.02), (0.38, 0.524, 0.514, 50, 0.03))], "#cdb98f", apron, 0.02, "#a8946c")
    sheet("cloth_f", [skirt(z, rx, ry, -w, w, 9, wave=0.03, hem=(0.0, h)) for z, rx, ry, w, h in ((0.385, 0.525, 0.515, 50, 0), (0.300, 0.550, 0.540, 47, 0.05))], "#3a2418", "#8a5a34", 0.02, "#3a2418")
    for a in (-38, -12, 20, 41):
        b = math.radians(a)
        lump("cloth_f", (math.cos(b) * 0.548, math.sin(b) * 0.535, 0.312), (0.016, 0.030, 0.016), LAVA[1], None, 1, 0, glow=True)
    chunk("cloth_f", (0.475, 0.16, 0.52), (0.014, 0.075, 0.075), "#a58a5e", "#c4aa7c", turn=(0.2, -0.28, 0.3), cut=0.15)
    for name, s in (("l", 1), ("r", -1)):
        leg, shin = f"leg_{name}", f"shin_{name}"
        y = s * 0.19
        tube(leg, [(0, y, 0.68, 0.13), (0.0, y, 0.48, 0.12), (0.0, y, 0.34, 0.10)], skin, light, 7)
        tube(shin, [(0.0, y, 0.05, 0.118), (0.0, y, 0.20, 0.115), (0.0, y, 0.37, 0.135)], "#2e1f18", "#6a4836", 8)
        lump(shin, (0.10, y, 0.075), (0.215, 0.125, 0.088), "#2e1f18", "#6a4836", 2, 0.03)
        chunk(shin, (0.075, y, 0.018), (0.235, 0.128, 0.022), "#17100d", "#2e221c", cut=0.3)
        joints[leg], joints[shin], parents[shin] = (0, y, 0.68), (0, y, 0.36), leg
    # arms with rolled sleeves
    for name, s, elbow, wrist in (("l", 1, (0.10, 0.520, 0.985), (0.355, 0.400, 0.925)), ("r", -1, (0.10, -0.520, 0.985), (0.365, -0.395, 0.915))):
        arm, fore = f"arm_{name}", f"fore_{name}"
        ex, ey, ez = elbow
        wx, wy, wz = wrist
        tube(arm, [(0.0, s * 0.335, 1.255, 0.125), (0.03, s * 0.44, 1.13, 0.130), (ex, ey, ez, 0.120)], dress, fold, 8)
        tube(fore, [(ex - 0.03, ey, ez + 0.02, 0.125), (ex + 0.05, ey - s * 0.02, ez - 0.012, 0.140), (ex + 0.085, ey - s * 0.04, ez - 0.02, 0.128)], fold, "#7aa068", 8)
        tube(fore, [(ex + 0.05, ey - s * 0.02, ez - 0.01, 0.098), ((ex + wx) / 2 + 0.03, (ey + wy) / 2, (ez + wz) / 2, 0.108), (wx, wy, wz, 0.082)], skin, light, 7, rough=0.04)
        first = len(kit.parts[fore])
        hand(fore, (wx + 0.055, wy - s * 0.015, wz), 0.0, ((0.6, -s * 0.5, 0.45), (0.75, -s * 0.35, 0.1), (0.65, -s * 0.5, -0.3), (0.2, -s * 0.5, 0.7)), skin, light)
        grow(fore, (wx + 0.03, wy, wz), 1.45, first)
        _crack(fore, [(ex + 0.10, ey - s * 0.02, ez + 0.085), (ex + 0.16, ey - s * 0.07, ez + 0.090), (ex + 0.20, ey - s * 0.05, ez + 0.072), (wx - 0.01, wy + s * 0.01, wz + 0.085)], 0.013)
        _crack(fore, [(ex + 0.15, ey + s * 0.040, ez + 0.050), (ex + 0.19, ey + s * 0.030, ez + 0.015), (ex + 0.23, ey - s * 0.005, ez + 0.030)], 0.010)
        joints[arm], joints[fore] = (0, s * 0.33, 1.25), elbow
        parents[arm], parents[fore] = "body", arm
    # the ladle, as long as she is
    L = "fore_r"
    a, b = kit.Vector((-0.42, -0.62, 0.66)), kit.Vector((0.98, -0.255, 1.085))
    d = (b - a).normalized()
    tube(L, [(*a, 0.028), (*(a + d * 0.5), 0.032), (*(b - d * 0.1), 0.034), (*b, 0.05)], "#4c4954", "#a09cac", 6, 0.6)
    tube(L, [(*a, 0.030), (a.x - 0.07, a.y - 0.02, a.z + 0.01, 0.030), (a.x - 0.10, a.y - 0.02, a.z + 0.08, 0.026), (a.x - 0.05, a.y - 0.01, a.z + 0.13, 0.018)], "#4c4954", "#a09cac", 6)
    c = b + d * 0.17
    tube(L, [(c.x, c.y, c.z - 0.185, 0.07), (c.x, c.y, c.z - 0.135, 0.165), (c.x, c.y, c.z - 0.045, 0.225), (c.x, c.y, c.z + 0.03, 0.238)], iron, edge, 11)
    _ring(L, (c.x, c.y, c.z + 0.032), 0.226, 0.024, "#4c4954", "#a09cac", 11)
    tube(L, [(c.x, c.y, c.z - 0.01, 0.20), (c.x, c.y, c.z + 0.028, 0.205)], None, sides=11, glow=True, colors=[LAVA[3], LAVA[2]])
    for i in range(5):
        t, r = i * 2.4, 0.03 + 0.032 * i
        k = 0.036 + 0.014 * (i % 2)
        lump(L, (c.x + math.cos(t) * r, c.y + math.sin(t) * r, c.z + 0.03), (k, k, k * 0.8), LAVA[3], LAVA[1], 1, 0, glow=True)
    for t, drop in ((0.3, 0.32), (1.5, 0.17), (-1.2, 0.22)):
        e, f = math.cos(t), math.sin(t)
        tube(L, [(c.x + e * 0.19, c.y + f * 0.19, c.z + 0.045, 0.026), (c.x + e * 0.252, c.y + f * 0.252, c.z + 0.03, 0.034), (c.x + e * 0.258, c.y + f * 0.258, c.z - drop * 0.65, 0.018), (c.x + e * 0.260, c.y + f * 0.260, c.z - drop, 0.030)], None, sides=5, glow=True, colors=[LAVA[0], LAVA[1], LAVA[1], LAVA[2]])
    # head: a strict, kind face
    tube("head", [(0.01, 0, 1.34, 0.13), (0.03, 0, 1.46, 0.12)], skin, light, 7)
    def face(v):
        k = 1 + 0.10 * max(0, -v.z) - 0.08 * max(0, v.z)
        return (v.x * k, v.y * k, v.z)
    lump("head", (0.055, 0, 1.580), (0.185, 0.185, 0.195), skin, light, 2, 0.025, shape=face)
    lump("head", (0.190, 0, 1.452), (0.070, 0.092, 0.050), skin, light, 1, 0.04)
    lump("head", (0.245, 0, 1.560), (0.050, 0.046, 0.050), skin, "#a19dae", 1, 0.03)
    tube("head", [(0.226, 0.068, 1.506, 0.007), (0.246, 0, 1.498, 0.012), (0.226, -0.068, 1.506, 0.007)], "#1c1a22", None, 4, side=(1, 0, 0))
    for s in (1, -1):
        lump("head", (0.185, s * 0.095, 1.530), (0.055, 0.055, 0.050), skin, light, 1, 0.03)
        lump("head", (0.212, s * 0.076, 1.612), (0.030, 0.040, 0.027), "#15131a", None, 1, 0)
        lump("head", (0.228, s * 0.075, 1.611), (0.020, 0.031, 0.020), LAVA[1], LAVA[0], 1, 0, glow=True)
        lump("head", (0.245, s * 0.075, 1.611), (0.006, 0.010, 0.013), "#2a0e06", None, 1, 0)
        tube("head", [(0.240, s * 0.028, 1.640, 0.014), (0.238, s * 0.080, 1.668, 0.021), (0.198, s * 0.140, 1.655, 0.010)], "#17151c", "#3a3742", 5, side=(1, 0, 0))
        lump("head", (0.02, s * 0.195, 1.575), (0.045, 0.030, 0.062), skin, light, 1, 0.03)
        _crack("head", [(0.216, s * 0.118, 1.592), (0.200, s * 0.146, 1.552), (0.196, s * 0.140, 1.512), (0.170, s * 0.150, 1.470)], 0.010)
        _crack("head", [(0.226, s * 0.060, 1.690), (0.205, s * 0.075, 1.725), (0.190, s * 0.060, 1.750)], 0.008)
    black, ash = "#1a181e", "#4a4750"
    for i in range(13):  # cooled lava, hot inside
        t = math.radians(-78 + i * 360 / 13) + 0.2
        cx, cy = math.cos(t), math.sin(t)
        if cx > 0.80:
            continue
        stone("head", (0.02 + cx * 0.165, cy * 0.175, 1.690 - 0.06 * max(0, -cx)), (0.075, 0.075, 0.085), black, ash, 0.9, detail=1, rough=0.10)
        lump("head", (0.02 + math.cos(t + 0.24) * 0.178, math.sin(t + 0.24) * 0.186, 1.695), (0.030, 0.030, 0.070), LAVA[2], LAVA[1], 1, 0, glow=True)
    for y in (-0.10, 0.0, 0.10):
        stone("head", (0.125, y, 1.770), (0.085, 0.060, 0.062), black, ash, 0.9, detail=1, rough=0.10)
        lump("head", (0.145, y + 0.05, 1.768), (0.058, 0.016, 0.046), LAVA[2], LAVA[1], 1, 0, glow=True)
    lump("head", (0.0, 0, 1.775), (0.155, 0.160, 0.080), LAVA[3], LAVA[2], 1, 0.02, glow=True)
    for i in range(7):
        t = i * math.tau / 7
        stone("head", (-0.03 + math.cos(t) * 0.095, math.sin(t) * 0.095, 1.895), (0.068, 0.068, 0.085), black, ash, 0.9, detail=1, rough=0.10)
    lump("head", (-0.03, 0, 1.895), (0.118, 0.118, 0.110), LAVA[3], LAVA[1], 1, 0.02, glow=True)
    stone("head", (-0.03, 0, 1.985), (0.095, 0.095, 0.055), black, ash, 0.9, detail=1, rough=0.12)
    for s in (1, -1):  # wooden spoons
        p, q = kit.Vector((-0.02, -s * 0.30, 1.79)), kit.Vector((-0.05, s * 0.34, 2.02))
        tube("head", [(*p, 0.014), (*q, 0.015)], "#7a4e2c", "#c08a54", 5)
        w = (q - p).normalized()
        lump("head", tuple(q + w * 0.06), (0.026, 0.085, 0.060), "#7a4e2c", "#d09a62", 1, 0.02)
    grow("head", (0.03, 0, 1.42), 1.16)
    return joints, parents


def rimvald():
    """The captain who walked out of the ice: half steel, half winter."""
    skin, light, steel, shine = "#3c5068", "#86a4bc", "#3a3e48", "#9aa2b0"
    coat, fold, frost, brown = "#17161d", "#3e3c48", "#c8dce8", "#3e2c22"
    ice = [lit("#2f86c8"), lit("#57b8ec"), lit("#9be4ff"), lit("#e6fbff")]
    def crystal(part, root, way, tall, fat, belly=0.5, sides=5):
        spike(part, root, way, tall, fat, None, None, sides, True, 1.0, belly, True, None, [ice[0], ice[1], ice[3]])
    # body: a breastplate under an open coat
    tube("body", [(0, 0, 1.00, 0.190), (0.01, 0, 1.14, 0.178), (0.03, 0, 1.34, 0.235), (0.03, 0, 1.52, 0.262), (0.0, 0, 1.66, 0.19), (0.0, 0, 1.72, 0.10)], steel, shine, 10, 0.74)
    chunk("body", (0.150, 0, 1.44), (0.085, 0.165, 0.155), steel, "#b4bcc8", turn=(0, -0.15, 0), cut=0.35)
    chunk("body", (0.140, 0, 1.21), (0.055, 0.135, 0.075), steel, shine, cut=0.3)
    tube("body", [(0.01, 0, 1.055, 0.205), (0.01, 0, 1.115, 0.203)], brown, "#7a5638", 10, 0.80)
    chunk("body", (0.178, 0.0, 1.085), (0.022, 0.042, 0.040), "#8c8a94", "#dcdce4", cut=0.25)
    for s in (1, -1):  # lapels and a high collar
        sheet("body", [skirt(z, rx, ry, *((a, 178) if s > 0 else (-178, -a)), 6) for z, rx, ry, a in ((1.70, 0.150, 0.190, 58), (1.56, 0.232, 0.300, 48), (1.34, 0.215, 0.268, 46), (1.08, 0.188, 0.232, 44))], coat, fold, 0.03, "#26242e")
        tube("body", [(0.225, s * 0.085, 1.33, 0.016), (0.215, s * 0.150, 1.52, 0.046), (0.130, s * 0.165, 1.68, 0.055), (0.05, s * 0.145, 1.81, 0.022)], fold, frost, 5, 0.4, side=(0.5, s, 0))
    sheet("body", [skirt(z, rx, ry, 62, 298, 9) for z, rx, ry in ((1.84, 0.205, 0.205), (1.64, 0.150, 0.180))], frost, coat, 0.025, "#26242e")
    stone("body", (0.0, -0.285, 1.600), (0.125, 0.115, 0.085), steel, "#c2cad4", 0.75, detail=1)
    chunk("body", (0.0, -0.325, 1.535), (0.115, 0.075, 0.045), steel, shine, turn=(0.5, 0, 0), cut=0.3)
    for points in (((0.110, 0.230, 1.58), (0.215, 0.165, 1.52), (0.240, 0.100, 1.47), (0.243, 0.050, 1.50), (0.236, -0.01, 1.46)),
            ((0.232, 0.115, 1.475), (0.236, 0.085, 1.39), (0.215, 0.040, 1.33)), ((0.215, 0.165, 1.52), (0.225, 0.125, 1.57), (0.205, 0.075, 1.60))):
        _crack("body", points, 0.011, ice[2])
    joints, parents = {"body": (0, 0, 1.04), "head": (0.0, 0, 1.72)}, {"head": "body"}
    for name, a0, a1 in (("fl", 26, 96), ("fr", -96, -26), ("bl", 90, 182), ("br", 178, 270)):  # frozen tails of the coat
        part = "cloth_" + name
        sheet(part, [skirt(z, rx, ry, a0, a1, 6, wave=w) for z, rx, ry, w in ((1.10, 0.190, 0.220, 0), (0.84, 0.270, 0.285, 0.02), (0.56, 0.350, 0.355, 0.04))], coat, fold, 0.025, "#26242e")
        sheet(part, [skirt(z, rx, ry, a0, a1, 6, wave=0.04, hem=(0.0, h)) for z, rx, ry, h in ((0.570, 0.348, 0.353, 0), (0.34, 0.415, 0.420, 0.09))], frost, fold, 0.025, "#4a5868")
        for k in range(3):
            a = math.radians(a0 + (a1 - a0) * (0.15 + 0.35 * k))
            crystal(part, (math.cos(a) * 0.405, math.sin(a) * 0.410, 0.42), (math.cos(a) * 0.12, math.sin(a) * 0.12, -1), 0.20, 0.026, 0.2, 4)
        mid = math.radians((a0 + a1) / 2)
        joints[part], parents[part] = (math.cos(mid) * 0.17, math.sin(mid) * 0.17, 1.10), "body"
    sheet("cloth_bs", [[(-0.20 - k * 0.20, 0.13 + w - k * 0.02 + 0.05 * math.sin(k * 1.3), 1.06 - k * 0.15 + (0.04 if i else 0)) for i, w in enumerate((0.10 - k * 0.012, 0.0, -0.10 + k * 0.012))] for k in range(6)], "#8ea4b4", "#dce8f0", 0.015, "#7a8c9a")
    joints["cloth_bs"], parents["cloth_bs"] = (-0.18, 0.12, 1.06), "body"
    for name, s in (("l", 1), ("r", -1)):
        leg, shin = f"leg_{name}", f"shin_{name}"
        y = s * 0.125
        tube(leg, [(0, y, 1.06, 0.120), (0.015, y * 1.08, 0.80, 0.108), (0.015, y * 1.15, 0.54, 0.080)], "#1e1c24", "#3c3a46", 7)
        for k in range(2):
            chunk(leg, (0.055, y * 1.45, 0.955 - k * 0.115), (0.090, 0.085, 0.060), steel, shine, turn=(s * 0.15, 0, 0), cut=0.25)
        tube(shin, [(0.0, y * 1.2, 0.08, 0.082), (-0.005, y * 1.2, 0.30, 0.090), (0.005, y * 1.18, 0.52, 0.095)], steel, shine, 7)
        chunk(shin, (0.085, y * 1.18, 0.545), (0.050, 0.075, 0.090), steel, "#c8d0da", cut=0.38)
        tube(shin, [(-0.005, y * 1.2, 0.40, 0.108), (0.0, y * 1.2, 0.465, 0.120)], brown, "#7a5a44", 7)
        lump(shin, (0.085, y * 1.2, 0.060), (0.190, 0.088, 0.068), brown, "#6a5448", 1, 0.03)
        for k in range(4):
            a = k * 1.7 + 0.4
            crystal(shin, (0.05 + math.cos(a) * 0.12, y * 1.2 + math.sin(a) * 0.075, 0.03), (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.9), 0.13 + 0.03 * (k % 2), 0.024, 0.25, 4)
        joints[leg], joints[shin], parents[shin] = (0, y, 1.04), (0.015, y * 1.15, 0.53), leg
    # right arm: plate, and a glaive made of a broken mast
    tube("arm_r", [(0.0, -0.290, 1.57, 0.088), (0.0, -0.360, 1.40, 0.088), (0.03, -0.400, 1.245, 0.070)], coat, fold, 7)
    for k in range(3):
        chunk("arm_r", (0.0, -0.345 - k * 0.022, 1.490 - k * 0.075), (0.098, 0.072, 0.040), steel, shine, turn=(0.35, 0, 0), cut=0.28)
    tube("fore_r", [(0.03, -0.400, 1.265, 0.072), (0.10, -0.420, 1.175, 0.082), (0.17, -0.425, 1.095, 0.070)], brown, "#7a5638", 7)
    tube("fore_r", [(0.06, -0.410, 1.235, 0.088), (0.11, -0.420, 1.165, 0.092)], steel, shine, 7)
    tube("fore_r", [(0.145, -0.424, 1.125, 0.094), (0.180, -0.425, 1.080, 0.100)], frost, "#f4fbff", 7)
    first = len(kit.parts["fore_r"])
    hand("fore_r", (0.215, -0.425, 1.030), 0.0, ((0.3, 0.55, -0.5), (0.55, 0.5, -0.4), (0.0, 0.5, -0.65), (0.5, 0.4, 0.3)), "#22222c", "#4a4a58")
    grow("fore_r", (0.215, -0.425, 1.03), 1.15, first)
    a, b = kit.Vector((-0.78, -0.300, 1.36)), kit.Vector((1.06, -0.520, 0.745))
    d = (b - a).normalized()
    tube("fore_r", [(*a, 0.034), (*(a + d * 0.9), 0.038), (*b, 0.044)], "#4a3222", "#94683e", 6, rough=0.06)
    for t in (0.10, 0.14, 0.18, 0.62, 0.66, 0.70, 0.80, 0.84):
        p = a.lerp(b, t)
        tube("fore_r", [(*(p - d * 0.020), 0.052), (*(p + d * 0.020), 0.052)], "#9a7c50", "#d8bc88", 7)
    tube("fore_r", [(*(b - d * 0.14), 0.056), (*(b - d * 0.02), 0.064)], steel, shine, 6)
    up = kit.Vector((0, 0, 1)) - d * d.z
    up.normalize()
    tube("fore_r", [(*(b + up * 0.15), 0.022), (*b, 0.042), (*(b - up * 0.15), 0.022)], steel, "#c2cad4", 5)
    blade = [(0.0, 0.0, 0.070), (0.18, -0.015, 0.120), (0.40, -0.010, 0.140), (0.62, 0.050, 0.110), (0.80, 0.145, 0.055), (0.90, 0.230, 0.004)]
    tube("fore_r", [(*(b + d * x + up * z), r) for x, z, r in blade], None, None, 4, 0.20, True, colors=[ice[0], ice[1], ice[1], ice[2], ice[3], ice[3]], side=tuple(up), facets=True)
    for x in (0.16, 0.34, 0.52):
        crystal("fore_r", tuple(b + d * x - up * 0.11), tuple(d * 0.5 - up), 0.12, 0.028, 0.2, 4)
    joints.update({"arm_r": (0, -0.28, 1.58), "fore_r": (0.03, -0.400, 1.25)})
    parents.update({"arm_r": "body", "fore_r": "arm_r"})
    # left arm: nothing but ice, and a crest that grows with frozen wounds (hero_body.gd, "shards")
    def frozen(part, points):
        for p, q in zip(points, points[1:]):
            tube(part, [p, q], None, None, 5, 1.0, True, random.uniform(0, 1), [ice[0], ice[1]], facets=True, rough=0.14)
    frozen("arm_l", [(0.0, 0.300, 1.62, 0.135), (0.0, 0.385, 1.47, 0.120), (0.02, 0.440, 1.28, 0.088)])
    frozen("fore_l", [(0.02, 0.440, 1.30, 0.088), (0.06, 0.470, 1.15, 0.108), (0.12, 0.470, 0.985, 0.070)])
    for root, way, tall in (((0.03, 0.52, 1.20), (-0.2, 0.7, 0.9), 0.20), ((0.02, 0.53, 1.09), (-0.2, 0.9, 0.6), 0.17), ((-0.03, 0.47, 1.25), (-0.9, 0.3, 0.6), 0.20)):
        crystal("fore_l", root, way, tall, 0.045, 0.3)
    for way in ((0.35, 0.30, -1), (0.45, 0.0, -1), (0.35, -0.30, -1), (0.9, -0.35, -0.5), (0.1, 0.1, -1)):
        crystal("fore_l", (0.135 + way[0] * 0.03, 0.470 + way[1] * 0.06, 0.985), way, 0.22, 0.032, 0.35, 4)
    for root, way, tall, fat in (((0.0, 0.33, 1.66), (-0.10, 0.45, 1.0), 0.62, 0.095), ((0.07, 0.24, 1.68), (0.25, 0.05, 1.0), 0.36, 0.070), ((-0.10, 0.27, 1.67), (-0.65, 0.15, 1.0), 0.48, 0.080),
            ((0.02, 0.42, 1.61), (0.15, 1.0, 0.75), 0.42, 0.080), ((-0.08, 0.41, 1.60), (-0.75, 0.9, 0.6), 0.38, 0.070), ((0.12, 0.35, 1.62), (0.85, 0.55, 0.75), 0.30, 0.065), ((0.0, 0.45, 1.53), (0.0, 1.0, 0.15), 0.28, 0.065), ((-0.13, 0.33, 1.58), (-1.0, 0.3, 0.3), 0.32, 0.065)):
        crystal("shards", root, way, tall, fat, 0.45)
    stone("shards", (0.0, 0.33, 1.61), (0.16, 0.15, 0.11), ice[0], ice[2], 0.8, detail=1, rough=0.12, glow=True)
    joints.update({"arm_l": (0, 0.28, 1.58), "fore_l": (0.02, 0.440, 1.29), "shards": (0.0, 0.31, 1.58)})
    parents.update({"arm_l": "body", "fore_l": "arm_l", "shards": "body"})
    # head
    tube("head", [(0.0, 0, 1.66, 0.085), (0.02, 0, 1.82, 0.080)], skin, light, 7)
    def face(v):
        k = 1 - 0.26 * max(0, -v.z) ** 1.4
        return (v.x * (k + 0.06), v.y * k, v.z)
    lump("head", (0.045, 0, 1.935), (0.140, 0.120, 0.170), skin, light, 2, 0.015, shape=face)
    chunk("head", (0.130, 0, 1.822), (0.048, 0.068, 0.045), skin, light, cut=0.35)
    spike("head", (0.168, 0, 1.965), (0.42, 0, -0.9), 0.100, 0.026, light, "#a8c2d4", 4)
    tube("head", [(0.164, 0.042, 1.850, 0.007), (0.178, 0, 1.856, 0.011), (0.164, -0.042, 1.850, 0.007)], "#18202c", None, 4, side=(1, 0, 0))
    for s in (1, -1):
        lump("head", (0.148, s * 0.052, 1.950), (0.028, 0.034, 0.018), "#101620", None, 1, 0)
        lump("head", (0.166, s * 0.052, 1.948), (0.014, 0.028, 0.012), ice[3], None, 1, 0, glow=True)
        tube("head", [(0.182, s * 0.018, 1.958, 0.013), (0.172, s * 0.060, 1.984, 0.017), (0.130, s * 0.104, 1.985, 0.008)], skin, "#c4d6e2", 5, side=(1, 0, 0))
        spike("head", (0.120, s * 0.085, 1.890), (0.2, s * 0.15, -1), 0.09, 0.022, skin, light, 4)
        for k, (up_, back) in enumerate(((0.75, -0.55), (0.25, -0.8), (-0.25, -0.75))):  # fins instead of ears
            spike("head", (0.0, s * 0.115, 1.940 - k * 0.032), (back, s * 0.9, up_), 0.17 - 0.03 * k, 0.030, skin, "#9fd0e8", 4, flat=0.35)
    white, grey = "#f2f8fc", "#9fb2c4"
    lump("head", (-0.010, 0, 2.040), (0.145, 0.128, 0.095), grey, white, 1, 0.05)
    for k in range(5):  # combed back from the forehead
        y = (k - 2) * 0.046
        tube("head", [(0.140, y * 0.8, 2.030, 0.022), (0.090, y, 2.105, 0.042), (-0.05, y * 1.3, 2.110, 0.050), (-0.155, y * 1.5, 1.990, 0.040)], grey, white, 5, 0.7)
    grow("head", (0.02, 0, 1.76), 1.08)
    joints["head"] = (0.0, 0, 1.72)
    for i in range(3):  # blown aside by a wind that never stops
        part = f"hair_{i}"
        for k in range(3):
            y = -0.05 + 0.05 * k - 0.03 * i
            z = 2.05 - 0.065 * i - 0.02 * k
            out = 0.30 + 0.07 * ((i + k) % 3)
            tube(part, [(-0.07, y, z, 0.046), (-0.19, y - 0.06, z - 0.02, 0.050), (-0.19 - out * 0.5, y - 0.15, z - 0.05 + 0.03 * k, 0.036), (-0.17 - out, y - 0.25, z - 0.04 + 0.05 * k, 0.005)], grey, white, 5, 0.7)
        joints[part], parents[part] = (-0.07, -0.02, 2.05 - 0.065 * i), "head"
    return joints, parents
