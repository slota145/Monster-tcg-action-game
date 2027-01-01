"""Models of the heroes met on the market (make_heroes.py builds them): Velmo, Fulmi, Kettlo and the giant from his kettle."""
import math, random
from mathutils import Vector
from kit import chunk, grow, hand, lit, lump, plate, sheet, skirt, solid, spike, stone, tube


def zigzag(part, a, b, fat=0.012, bends=4, wild=0.07, color="#ffe27a"):
    """A small piece of lightning."""
    a, b = Vector(a), Vector(b)
    points = [(*(a.lerp(b, i / bends) + (Vector([random.uniform(-wild, wild) for _ in range(3)]) if 0 < i < bends else Vector())), fat * (1 - 0.8 * i / bends)) for i in range(bends + 1)]
    tube(part, points, None, sides=4, glow=True, colors=[lit("#fffbe0" if i % 2 else color) for i in range(bends + 1)], side=(0.3, 0.9, 0.3))


def patch(part, c, size, across, up, color, top, push=0.0, n=10, m=5, edge=None):
    """A piece of a shell over a ball with the middle c: degrees to the sides and up."""
    rows = []
    for j in range(m):
        v = math.radians(up[1] + (up[0] - up[1]) * j / (m - 1))
        wide = across * (1.0 if edge is None else edge(j / (m - 1)))
        rows.append([(c[0] + math.cos(v) * math.cos(u) * (size[0] + push), c[1] + math.cos(v) * math.sin(u) * (size[1] + push), c[2] + math.sin(v) * (size[2] + push))
            for u in [math.radians(-wide + 2 * wide * i / (n - 1)) for i in range(n)]])
    sheet(part, rows, color, top, 0.018)


def limbs(joints, parents, s, y, shoulder, elbow, hip, knee):
    joints.update({f"arm_{s}": shoulder, f"fore_{s}": elbow, f"leg_{s}": hip, f"shin_{s}": knee})
    parents.update({f"arm_{s}": "body", f"fore_{s}": f"arm_{s}", f"shin_{s}": f"leg_{s}"})


def boot(part, x, y, tall, color, top, cuff, fat=0.082):
    tube(part, [(x, y, 0.07, fat), (x - 0.01, y, tall * 0.55, fat * 0.95), (x - 0.01, y, tall, fat * 1.12)], color, top, 8)
    tube(part, [(x - 0.01, y, tall - 0.045, fat * 1.32), (x - 0.01, y, tall + 0.03, fat * 1.42)], cuff, top, 8)
    stone(part, (x + 0.07, y, 0.06), (0.17, fat * 1.02, 0.07), color, top, 0.6, detail=2, rough=0.03)
    lump(part, (x + 0.20, y, 0.055), (0.075, fat * 0.85, 0.05), color, top, 1, 0.03)


def velmo():
    coat, light, lining = "#33232f", "#5e4453", "#17111f"
    skin, pale, leather, silver = "#6d67bd", "#a8a2ee", "#5a3c2c", "#c8ccd8"
    joints, parents = {"body": (0, 0, 0.72), "head": (0.02, 0, 1.30)}, {"head": "body"}
    for s, k in (("l", 1), ("r", -1)):
        y = k * 0.11
        tube(f"leg_{s}", [(0, y * 0.9, 0.76, 0.105), (0.01, y, 0.58, 0.092), (0.01, y, 0.42, 0.07)], "#1e1b28", "#35304a", 8)
        tube(f"shin_{s}", [(0.01, y, 0.43, 0.074), (0.0, y, 0.30, 0.07)], "#1e1b28", "#35304a", 8)
        boot(f"shin_{s}", 0.0, y, 0.30, "#1f1822", "#4c3c48", "#2c212c", 0.075)
    # shirt, belt, the open coat
    tube("body", [(0, 0, 0.64, 0.155), (0, 0, 0.84, 0.15), (0.0, 0, 1.04, 0.175), (0, 0, 1.19, 0.155), (0.01, 0, 1.28, 0.075)], "#2c2940", "#4c4868", 10, 0.88)
    tube("body", [(0, 0, 0.765, 0.172), (0, 0, 0.825, 0.170)], leather, "#8a6246", 10, 0.9)
    chunk("body", (0.165, 0.0, 0.795), (0.022, 0.045, 0.04), silver, "#f0f2fa", cut=0.25)
    chunk("body", (0.13, 0.13, 0.745), (0.05, 0.05, 0.06), leather, "#94694a", (0, 0, 0.7), 0.3)
    for z in (0.93, 1.03, 1.12):
        chunk("body", (0.172, 0, z), (0.014, 0.05, 0.014), silver, "#eef0f8", cut=0.3)
    sheet("body", [skirt(1.26, 0.13, 0.16, 40, 320, 11), skirt(1.17, 0.19, 0.255, 34, 326, 11), skirt(1.00, 0.20, 0.235, 33, 327, 11), skirt(0.80, 0.215, 0.235, 36, 324, 11)], coat, light, 0.028, lining)
    for k in (1, -1):
        lump("body", (-0.005, k * 0.235, 1.165), (0.115, 0.11, 0.095), coat, light, 2, 0.03)
        for z, y in ((1.10, 0.155), (0.97, 0.165)):  # clasps
            chunk("body", (0.185, k * y, z), (0.018, 0.038, 0.017), silver, "#f4f6ff", (0, 0, k * 0.6), 0.3)
    # a very high collar, open in front
    low, mid, top = [], [], []
    for i in range(11):
        a = math.radians(48 + 264 * i / 10)
        front = abs(i - 5) / 5
        low.append((math.cos(a) * 0.12, math.sin(a) * 0.145, 1.235))
        mid.append((-0.02 + math.cos(a) * 0.205, math.sin(a) * 0.235, 1.30))
        top.append((-0.03 + math.cos(a) * (0.27 + 0.03 * front), math.sin(a) * (0.29 + 0.03 * front), 1.415 + 0.04 * (1 - front) - 0.03 * front))
    sheet("body", [top, mid, low], coat, "#7a5a6c", 0.032, lining)
    for k in (1, -1):
        lump("body", (0.165, k * 0.215, 1.315), (0.022, 0.022, 0.022), silver, "#ffffff", 1, 0)
    # the coat gets very wide at the bottom; pockets and clasps on it
    for name, a0, a1, back in (("cloth_fl", 32, 104, 0), ("cloth_bl", 98, 181, 1), ("cloth_br", 179, 262, 1), ("cloth_fr", 256, 328, 0)):
        joints[name], parents[name] = ((0.08 if not back else -0.12), (0.14 if name.endswith("l") else -0.14) * (1 if not back else 0.7), 0.80), "body"
        hem = (0.02, -0.03, 0.03, -0.02)
        sheet(name, [skirt(0.82, 0.21, 0.23, a0, a1, 7), skirt(0.60, 0.29, 0.325, a0, a1, 7, -0.01, 0.02), skirt(0.38, 0.38, 0.415, a0, a1, 7, -0.03, 0.035), skirt(0.17, 0.455, 0.49, a0, a1, 7, -0.05, 0.05, hem)], coat, light, 0.026, lining)
        for deg, z, big in (((a0 + a1) / 2 - 12, 0.55, 1.0), ((a0 + a1) / 2 + 14, 0.34, 1.15)):
            a = math.radians(deg)
            r = 0.30 + (0.58 - z) * 0.44
            at = (math.cos(a) * r - 0.02, math.sin(a) * (r + 0.035), z)
            chunk(name, at, (0.035, 0.062 * big, 0.07 * big), leather, "#8c6448", (0, -0.35, a), 0.22)
            chunk(name, (at[0] + math.cos(a) * 0.03, at[1] + math.sin(a) * 0.03, z + 0.045 * big), (0.026, 0.068 * big, 0.026), "#45301f", "#a07850", (0, -0.35, a), 0.25)
            lump(name, (at[0] + math.cos(a) * 0.058, at[1] + math.sin(a) * 0.058, z + 0.025), (0.013,) * 3, silver, "#ffffff", 1, 0)
    for s, a0 in (("l", 34), ("r", -34)):  # hooks along the open edge
        for z, r in ((0.66, 0.265), (0.48, 0.34), (0.30, 0.41)):
            a = math.radians(a0)
            chunk(f"cloth_f{s}", (math.cos(a) * r, math.sin(a) * (r + 0.03), z), (0.018, 0.034, 0.018), silver, "#f4f6ff", (0, 0, a), 0.3)
    # little bottles inside the coat shine through the gap
    for k, z in ((1, 0.60), (-1, 0.58)):
        lump(f"cloth_f{'l' if k > 0 else 'r'}", (0.20, k * 0.19, z), (0.03, 0.03, 0.045), lit("#b45cff"), lit("#e6b8ff"), 1, 0, glow=True)
    # arms: wide sleeves, lilac hands; the right one holds a watch on a chain
    tube("arm_l", [(-0.005, 0.235, 1.18, 0.085), (0.0, 0.33, 1.05, 0.088), (0.01, 0.39, 0.92, 0.08)], coat, light, 8)
    tube("fore_l", [(0.01, 0.39, 0.93, 0.08), (0.09, 0.43, 0.82, 0.092), (0.14, 0.445, 0.745, 0.112)], coat, light, 8)
    tube("fore_l", [(0.115, 0.438, 0.785, 0.116), (0.145, 0.447, 0.735, 0.122)], "#4a3644", "#8a6a7c", 8)
    hand("fore_l", (0.175, 0.455, 0.68), -1, [(0.45, 0.4, -0.75), (0.6, 0.0, -0.75), (0.45, -0.4, -0.75), (0.9, -0.3, -0.1)], skin, pale)
    tube("arm_r", [(-0.005, -0.235, 1.18, 0.085), (0.03, -0.33, 1.06, 0.088), (0.06, -0.385, 0.97, 0.08)], coat, light, 8)
    tube("fore_r", [(0.06, -0.385, 0.97, 0.08), (0.19, -0.42, 1.03, 0.092), (0.27, -0.44, 1.07, 0.112)], coat, light, 8, side=(0, 0, 1))
    tube("fore_r", [(0.225, -0.43, 1.05, 0.116), (0.285, -0.445, 1.078, 0.122)], "#4a3644", "#8a6a7c", 8, side=(0, 0, 1))
    hand("fore_r", (0.345, -0.455, 1.10), 1, [(0.75, 0.45, -0.1), (0.9, 0.05, -0.15), (0.75, -0.4, -0.1), (0.5, 0.8, 0.1)], skin, pale)
    at = (0.43, -0.455, 0.86)
    tube("float_watch", [(at[0], at[1], 1.10, 0.009), (at[0] + 0.008, at[1], 1.03, 0.012), (at[0] - 0.006, at[1], 0.97, 0.012)], "#c88a20", "#ffe28a", 4)
    tube("float_watch", [(at[0] - 0.03, at[1], at[2], 0.095), (at[0] + 0.03, at[1], at[2], 0.095)], "#b87818", "#ffd860", 14, side=(0, 0, 1))
    for d in (-1, 1):
        tube("float_watch", [(at[0] + d * 0.026, at[1], at[2], 0.074), (at[0] + d * 0.037, at[1], at[2], 0.070)], lit("#fff4d0"), None, 14, glow=True, side=(0, 0, 1))
        chunk("float_watch", (at[0] + d * 0.041, at[1], at[2] + 0.024), (0.005, 0.008, 0.028), "#2a1c14", cut=0.2)
        chunk("float_watch", (at[0] + d * 0.041, at[1] + 0.018, at[2]), (0.005, 0.022, 0.007), "#2a1c14", cut=0.2)
    lump("float_watch", (at[0], at[1], at[2] + 0.105), (0.024,) * 3, "#c88a20", "#ffe28a", 1, 0)
    # head: big, with a porcelain half-mask, great lilac eyes and bat-like ears
    c, size = (0.045, 0, 1.515), (0.235, 0.235, 0.225)
    lump("head", c, size, skin, pale, 3, 0.012, shape=lambda p: (p[0] * (1 + 0.22 * min(0, p[2])), p[1] * (1 + 0.32 * min(0, p[2])), p[2] * (1.06 if p[2] < 0 else 1)))
    patch("head", c, size, 74, (-16, 46), "#d4cfc8", "#fffdf6", 0.020, 13, 7, lambda t: 0.86 + 0.26 * math.sin(t * math.pi) - 0.22 * max(0, t - 0.6) * 2.5)
    for k in (1, -1):
        lump("head", (0.252, k * 0.098, 1.525), (0.040, 0.060, 0.056), "#2a1540", "#3a1f58", 2, 0)
        lump("head", (0.270, k * 0.098, 1.525), (0.034, 0.048, 0.045), lit("#9a4cff"), lit("#d09cff"), 2, 0, glow=True)
        lump("head", (0.298, k * 0.092, 1.540), (0.012, 0.017, 0.017), "#ffffff", None, 1, 0, glow=True)
        # ears: to the side and a little down at the tips
        root, tip = (0.0, k * 0.215, 1.535), (-0.055, k * 0.56, 1.60)
        v = [root[:2] + (1.60,), (0.03, k * 0.36, 1.655), tip, (0.0, k * 0.36, 1.525), root[:2] + (1.465,), (0.055, k * 0.33, 1.585), (-0.045, k * 0.33, 1.585)]
        front = [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)]
        back = [(1, 0, 6), (2, 1, 6), (3, 2, 6), (4, 3, 6), (0, 4, 6)]
        solid("head", v, [f if k < 0 else f[::-1] for f in front + back], None, colors=[skin, pale, pale, skin, skin, "#c07ab0", skin])
    lump("head", (0.285, 0, 1.452), (0.030, 0.026, 0.022), skin, "#b4aef4", 1, 0)
    tube("head", [(0.235, 0.085, 1.408, 0.006), (0.262, 0.04, 1.388, 0.010), (0.268, 0, 1.383, 0.011), (0.262, -0.04, 1.388, 0.010), (0.232, -0.095, 1.418, 0.006)], "#241640", None, 4, side=(0, 0, 1))
    crack = [(0.18, -0.10, 1.70), (0.232, -0.075, 1.645), (0.272, -0.035, 1.60), (0.268, -0.045, 1.57), (0.289, -0.02, 1.54)]
    tube("head", [(x + 0.012, y, z, 0.007) for x, y, z in crack], None, sides=4, glow=True, colors=[lit("#ffb83a")] * 5)
    tube("head", [(0.245, -0.14, 1.475, 0.006), (0.232, -0.16, 1.45, 0.007), (0.226, -0.15, 1.43, 0.004)], None, sides=4, glow=True, colors=[lit("#ffb83a")] * 3)
    lump("head", (0.005, 0, 1.60), (0.235, 0.238, 0.185), "#121019", "#2c2838", 2, 0.05, shape=lambda p: (p[0] * (0.90 if p[0] > 0 else 1), p[1], max(p[2], -0.15)))
    for i in range(20):  # short, messy hair; a few locks fall on the mask
        a = math.radians(-165 + i * 330 / 19)
        front = math.cos(a) > 0.55
        root = (0.0 + math.cos(a) * 0.15, math.sin(a) * 0.165, 1.715 - 0.03 * (i % 2))
        way = (math.cos(a) * 0.9 + (0.2 if front else -0.25), math.sin(a) * 0.9, 0.15 if front else 0.45)
        spike("head", root, way, random.uniform(0.13, 0.2), 0.055, "#15121c", "#3c374c", 4, flat=0.5)
    for y in (-0.10, -0.02, 0.06, 0.13):
        spike("head", (0.15, y, 1.755), (0.75, y * 0.6, -0.55), 0.16, 0.042, "#15121c", "#3c374c", 4, flat=0.5)
    for i in range(7):
        spike("head", (-0.03 + 0.03 * (i % 3), -0.1 + i * 0.033, 1.76), (-0.35 + 0.2 * (i % 2), -0.5 + i * 0.16, 1), 0.15, 0.05, "#15121c", "#3c374c", 4, flat=0.5)
    grow("head", (0.02, 0, 1.36), 1.12)
    for s, k in (("l", 1), ("r", -1)):
        limbs(joints, parents, s, k, (-0.005, k * 0.235, 1.15), (0.01, 0.39, 0.92) if k > 0 else (0.06, -0.385, 0.97), (0, k * 0.10, 0.74), (0.01, k * 0.11, 0.42))
    joints["float_watch"], parents["float_watch"] = at, "fore_r"
    return joints, parents


def fulmi():
    skin, pale, hot = "#55535f", "#9a98a6", "#ff8a24"
    orange, bright, leather = "#a8441a", "#e87a34", "#5e3a24"
    scarf, mint = "#1f7a66", "#54c8a4"
    joints, parents = {"body": (0, 0, 0.92), "head": (0.03, 0, 1.52)}, {"head": "body"}

    def seam(part, points, fat=0.009):
        tube(part, [(*p, fat) for p in points], None, sides=4, glow=True, colors=[lit("#e85a1a" if i in (0, len(points) - 1) else "#ffb040") for i in range(len(points))], side=(0.3, 0.8, 0.5))

    for s, k in (("l", 1), ("r", -1)):
        y = k * 0.105
        tube(f"leg_{s}", [(0, y * 0.85, 0.94, 0.115), (0.015, y, 0.72, 0.10), (0.02, y * 1.05, 0.50, 0.072)], "#1f1c24", "#3c3742", 8)
        seam(f"leg_{s}", [(0.10, y + 0.03, 0.80), (0.118, y, 0.74), (0.112, y - 0.03, 0.70), (0.115, y, 0.64)])
        tube(f"shin_{s}", [(0.02, y * 1.05, 0.51, 0.075), (0.0, y * 1.1, 0.36, 0.078)], "#1f1c24", "#3c3742", 8)
        boot(f"shin_{s}", -0.005, y * 1.1, 0.38, leather, "#8a5c3c", "#6e4830", 0.078)
        for i in range(4):  # wraps around the boots
            z = 0.12 + i * 0.065
            tube(f"shin_{s}", [(-0.005, y * 1.1 - 0.0, z, 0.086), (0.0, y * 1.1, z + 0.03, 0.090)], "#8a684a", "#c09a70", 8)
        zigzag(f"shin_{s}", (0.20, y * 1.1 + k * 0.06, 0.05), (0.02, y * 1.1 + k * 0.17, 0.22), 0.010)
    tube("body", [(0, 0, 0.84, 0.15), (0, 0, 0.96, 0.145), (0.01, 0, 1.18, 0.185), (0.0, 0, 1.36, 0.165), (0.02, 0, 1.47, 0.07)], "#a89c8a", "#e0d6c4", 10, 0.82)
    tube("body", [(0, 0, 0.90, 0.165), (0, 0, 0.955, 0.163)], "#4a2e1e", "#8a5e3e", 10, 0.86)
    chunk("body", (0.148, 0, 0.928), (0.018, 0.045, 0.036), "#c08a3a", "#ffe08a", cut=0.25)
    sheet("body", [skirt(1.43, 0.12, 0.15, 42, 318, 11), skirt(1.34, 0.19, 0.265, 32, 328, 11), skirt(1.18, 0.205, 0.245, 30, 330, 11), skirt(1.02, 0.195, 0.22, 36, 324, 11, 0, 0.02)], orange, bright, 0.03, "#5a2412")
    for k in (1, -1):
        lump("body", (-0.005, k * 0.245, 1.33), (0.115, 0.11, 0.10), orange, bright, 2, 0.03)
        solid("body", [(0.10, k * 0.07, 1.43), (0.185, k * 0.17, 1.34), (0.20, k * 0.15, 1.20), (0.21, k * 0.085, 1.30)], [f if k < 0 else f[::-1] for f in ((0, 1, 3), (1, 2, 3))], "#c05a24", "#ffa050")
        for z in (1.24, 1.14):
            chunk("body", (0.187, k * 0.135, z), (0.014, 0.036, 0.014), "#6a3a1c", "#d8a060", (0, 0, k * 0.5), 0.3)
    # the strap and the satchel full of bolts
    strap = [(0.10, -0.16, 1.40), (0.20, -0.06, 1.27), (0.205, 0.05, 1.10), (0.14, 0.17, 0.96), (0.02, 0.23, 0.90)]
    tube("body", [(*p, 0.026) for p in strap], "#4e3020", "#8e6442", 4, 0.45)
    tube("body", [(0.10, -0.16, 1.40, 0.026), (-0.08, -0.15, 1.38, 0.026), (-0.20, 0.0, 1.20, 0.026), (-0.16, 0.18, 0.98, 0.026)], "#4e3020", "#8e6442", 4, 0.45)
    chunk("body", (-0.02, 0.285, 0.83), (0.135, 0.075, 0.105), leather, "#9a6a46", (0.08, 0, 0), 0.16)
    chunk("body", (-0.02, 0.325, 0.885), (0.14, 0.048, 0.060), "#4a2c1a", "#a87650", (0.2, 0, 0), 0.16)
    chunk("body", (-0.02, 0.375, 0.845), (0.022, 0.012, 0.026), "#c08a3a", "#ffe08a", cut=0.25)
    for x, tilt in ((-0.09, -0.25), (0.0, 0.1), (0.06, 0.35)):
        tube("body", [(x, 0.28, 0.90, 0.026), (x + tilt * 0.14, 0.29, 1.05, 0.026)], lit("#ffe9a0"), lit("#fff8d8"), 7, glow=True)
    zigzag("body", (0.0, 0.29, 1.0), (0.16, 0.36, 1.15), 0.010)
    zigzag("body", (-0.06, 0.29, 1.0), (-0.20, 0.35, 1.16), 0.010)
    # a green scarf; its end flies behind
    for z, r, fat in ((1.415, 0.125, 0.062), (1.475, 0.115, 0.055)):
        ring = [(0.02 + math.cos(i * math.tau / 12) * r, math.sin(i * math.tau / 12) * r * 1.1, z + 0.02 * math.sin(i * 2.1), fat) for i in range(13)]
        tube("body", ring, scarf, mint, 6, 0.8, side=(0, 0, 1))
    solid("body", [(0.16, -0.06, 1.44), (0.19, 0.06, 1.43), (0.20, 0.01, 1.22)], [(0, 2, 1), (0, 1, 2)][:1], scarf, mint)
    sheet("cloth_bs", [[(-0.11, 0.05, 1.50), (-0.12, 0.10, 1.46), (-0.11, 0.13, 1.40)], [(-0.27, 0.06, 1.55), (-0.29, 0.12, 1.49), (-0.27, 0.15, 1.41)], [(-0.44, 0.0, 1.50), (-0.46, 0.07, 1.44), (-0.44, 0.11, 1.36)],
        [(-0.62, 0.04, 1.55), (-0.63, 0.10, 1.49), (-0.60, 0.13, 1.42)], [(-0.82, 0.0, 1.50), (-0.76, 0.05, 1.46), (-0.79, 0.08, 1.38)]], scarf, "#7ae0bc", 0.02, scarf)
    joints["cloth_bs"], parents["cloth_bs"] = (-0.10, 0.08, 1.46), "body"
    # arms: sleeves rolled up, grey forearms with small feathers; a parcel over the right hand
    for s, k in (("l", 1), ("r", -1)):
        el = (0.03, k * 0.40, 1.08)
        tube(f"arm_{s}", [(-0.005, k * 0.245, 1.34, 0.088), (0.01, k * 0.34, 1.20, 0.085), (*el, 0.078)], orange, bright, 8)
        tube(f"arm_{s}", [(0.024, k * 0.375, 1.125, 0.100), (0.033, k * 0.412, 1.055, 0.102)], "#c05a24", "#ffb070", 8)
        wrist = (0.13, 0.455, 0.90) if k > 0 else (0.26, -0.47, 1.14)
        tube(f"fore_{s}", [(*el, 0.060), (el[0] * 0.5 + wrist[0] * 0.5, el[1] * 0.5 + wrist[1] * 0.5, el[2] * 0.5 + wrist[2] * 0.5 + 0.01, 0.064), (*wrist, 0.048)], skin, pale, 7, side=(0.1, 0.3, 0.95) if k < 0 else (0, 1, 0))
        for i in range(4):  # feathers of the forearm
            t = 0.3 + i * 0.2
            root = [el[j] + (wrist[j] - el[j]) * t for j in range(3)]
            spike(f"fore_{s}", (root[0] - 0.02, root[1] + k * 0.04, root[2]), (-0.75, k * 0.7, 0.35), 0.16 - i * 0.015, 0.034, "#d8d4dc", "#ffffff" if i % 2 else hot, 4, flat=0.35)
        seam(f"fore_{s}", [(el[0] + 0.05, el[1] + k * 0.02, el[2] - 0.02), ((el[0] + wrist[0]) / 2 + 0.05, (el[1] + wrist[1]) / 2 + k * 0.025, (el[2] + wrist[2]) / 2 + 0.01), (wrist[0] + 0.02, wrist[1] + k * 0.03, wrist[2] + 0.03)], 0.008)
    hand("fore_l", (0.155, 0.46, 0.855), -1, [(0.35, 0.35, -0.85), (0.5, 0.0, -0.85), (0.35, -0.35, -0.85), (0.9, -0.3, -0.2)], skin, pale)
    hand("fore_r", (0.315, -0.48, 1.165), 1, [(0.8, 0.45, 0.3), (0.95, 0.0, 0.3), (0.8, -0.45, 0.3), (0.1, 0.9, 0.5)], skin, pale)
    at = (0.37, -0.49, 1.43)
    chunk("float_parcel", at, (0.125, 0.125, 0.10), "#a87c4a", "#ecca90", cut=0.07, rough=0.02)
    for size in ((0.129, 0.016, 0.104), (0.016, 0.129, 0.104)):
        chunk("float_parcel", at, size, "#5a3820", "#8a5c34", cut=0.05, rough=0.0)
    for k in (1, -1):
        lump("float_parcel", (at[0], at[1] + k * 0.035, at[2] + 0.118), (0.014, 0.034, 0.018), "#6a4426", "#a87444", 1, 0)
    for a, b in (((0.11, 0.1, 0.08), (0.24, 0.16, 0.2)), ((-0.1, 0.1, 0.05), (-0.22, 0.2, 0.16)), ((0.1, -0.1, -0.06), (0.22, -0.2, -0.14)), ((-0.1, -0.1, 0.08), (-0.16, -0.22, 0.22)), ((0.0, 0.12, -0.1), (-0.06, 0.24, -0.2))):
        zigzag("float_parcel", [at[i] + a[i] for i in range(3)], [at[i] + b[i] for i in range(3)], 0.014, 3, 0.05)
    # head: narrow, mint eyes, a wide grin, a crest of feathers under high voltage
    c = (0.055, 0, 1.685)
    lump("head", c, (0.185, 0.165, 0.205), skin, pale, 3, 0.012, shape=lambda p: (p[0] * (1 + 0.15 * min(0, p[2])) + 0.08 * max(0, -p[2]), p[1] * (1 + 0.34 * min(0, p[2])), p[2]))
    for k in (1, -1):
        front = [(0.226, k * 0.028, 1.692), (0.205, k * 0.085, 1.728), (0.160, k * 0.128, 1.732), (0.196, k * 0.085, 1.682)]
        solid("head", [(x + 0.012, y, z) for x, y, z in front], [(0, 1, 2, 3)[::-1] if k > 0 else (0, 1, 2, 3)], None, glow=True, colors=[lit("#2fe0b0"), lit("#7affe0"), lit("#2fe0b0"), lit("#c8fff0")])
        tube("head", [(0.243, k * 0.022, 1.722, 0.012), (0.212, k * 0.09, 1.762, 0.015), (0.165, k * 0.132, 1.768, 0.007)], "#e8e4ea", "#ffffff", 4)
        spike("head", (0.05, k * 0.155, 1.69), (-0.35, k * 0.7, 0.35), 0.10, 0.032, skin, pale, 4, flat=0.5)
    spike("head", (0.215, 0, 1.70), (0.55, 0, -1), 0.085, 0.024, skin, pale, 4)
    mouth = [(0.205, 0.072, 1.625), (0.243, 0.0, 1.595), (0.205, -0.072, 1.625), (0.228, 0.03, 1.575), (0.228, -0.03, 1.575)]
    solid("head", [(x + 0.012, y, z) for x, y, z in mouth], [(0, 3, 1), (1, 3, 4), (1, 4, 2)], "#fffdf4", glow=True)
    seam("head", [(0.17, 0.105, 1.66), (0.155, 0.115, 1.615), (0.175, 0.09, 1.58)], 0.006)
    lump("head", (-0.01, 0, 1.79), (0.165, 0.155, 0.11), "#c8c2cc", "#ffffff", 2, 0.05)
    groups = {f"hair_{i}": [] for i in range(5)}
    for i in range(30):
        a = math.radians(-150 + (i * 137.5) % 300)
        row = i % 3
        root = (-0.02 + math.cos(a) * (0.05 + row * 0.045), math.sin(a) * (0.05 + row * 0.04), 1.86 - row * 0.035)
        way = (math.cos(a) * (0.35 + 0.3 * row) - 0.42, math.sin(a) * (0.4 + 0.32 * row), 1.0 - 0.18 * row)
        groups[f"hair_{i % 5}"].append((root, way, random.uniform(0.30, 0.44) * (1 - 0.13 * row), i))
    for part, feathers in groups.items():
        for root, way, tall, i in feathers:
            d = Vector(way).normalized() * tall
            points = [(*(Vector(root) + d * t), 0.048 * r) for t, r in ((0, 0.6), (0.35, 1.0), (0.7, 0.72), (1.0, 0.04))]
            tube(part, points, None, sides=4, flat=0.4, colors=["#b8b0bc", "#ffffff", "#ffffff" if i % 2 else "#ffb070", "#ffffff" if i % 2 else "#ff5a1c"], turn=random.uniform(0, 1))
        joints[part], parents[part] = (-0.03, 0, 1.80), "head"
    for i, (a, b) in enumerate((((0.02, 0.10, 2.02), (0.06, 0.34, 2.22)), ((-0.1, -0.12, 2.0), (-0.16, -0.38, 2.16)), ((0.08, -0.03, 2.05), (0.22, -0.16, 2.32)), ((-0.16, 0.06, 2.04), (-0.42, 0.14, 2.26)), ((0.12, 0.08, 1.95), (0.32, 0.20, 2.06)))):
        zigzag(f"hair_{i}", a, b, 0.014, 4, 0.06)
    grow("head", (0.03, 0, 1.55), 1.10)
    for i in range(5):
        grow(f"hair_{i}", (0.03, 0, 1.55), 1.10)
    for s, k in (("l", 1), ("r", -1)):
        limbs(joints, parents, s, k, (-0.005, k * 0.245, 1.32), (0.03, k * 0.40, 1.08), (0, k * 0.095, 0.92), (0.02, k * 0.11, 0.50))
    joints["float_parcel"], parents["float_parcel"] = at, "fore_r"
    return joints, parents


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
