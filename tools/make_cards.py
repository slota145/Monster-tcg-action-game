"""Turns pictures from Gemini into the ones used by the game.
  art/ramki/<element>.jpg|png  ->  assets/cards/frames/<element>.png  (background and window cut out, put in place)
  art/karty/<card id>.jpg|png  ->  assets/cards/<card id>.jpg         (smaller)
  art/znaki/rewers|plomyk|znaki.jpg  ->  assets/cards/parts/back, flame and sign_<element>.png
Usage: python3 tools/make_cards.py   Layout: tools/make_frame_prompts.py; prompts: docs/RAMKI_PROMPTY.md."""
import os, sys
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "assets", "cards")
SIZE = (720, 960)
ART = 640
# Of the template, as parts of the width and height: edges of the window, a little inside the ideal.
W, H, K = 1536, 2048, 9.4
LEFT, TOP = (W - 150 * K) / 2, (H - 210 * K) / 2
WINDOW = [(LEFT + 13 * K) / W, (TOP + 13 * K) / H, (LEFT + 137 * K) / W, (TOP + 142 * K) / H]
# Settings of the import: small files (lossy), and smooth when drawn small (mipmaps).
IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=1
compress/lossy_quality=0.86
mipmaps/generate=true
process/fix_alpha_border=true
"""


def save(picture, path, **how):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    picture.save(path, **how)
    if not os.path.exists(path + ".import"):
        open(path + ".import", "w").write(IMPORT)


def cut(picture):
    """Alpha from the key colour (seen in the corner), and the key taken out of the soft edges."""
    c = np.asarray(picture.convert("RGB")).astype(float)
    green = c[4, 4, 1] > 128
    key = np.array([0, 255, 0] if green else [255, 0, 255], float)
    much = c[..., 1] - np.maximum(c[..., 0], c[..., 2]) if green else np.minimum(c[..., 0], c[..., 2]) - c[..., 1]
    a = 1 - np.clip(much / 255, 0, 1)
    colour = np.clip((c - (1 - a[..., None]) * key) / np.maximum(a[..., None], 0.15), 0, 255)
    a = np.clip((a - 0.3) / 0.6, 0, 1)
    return colour, a


def window(a):
    """Edges of the empty window, measured where no ornament should be."""
    h, w = a.shape
    solid = a > 0.5
    def edge(line, start, step):
        i = start
        while 0 <= i < len(line) and not line[i]:
            i += step
        return i
    rows = [int(h * t) for t in np.linspace(0.2, 0.55, 25)]
    cols = [int(w * t) for t in list(np.linspace(0.25, 0.36, 12)) + list(np.linspace(0.64, 0.75, 12))]
    my, mx = int(h * 0.4), w // 2
    return [np.median([edge(solid[y], mx, -1) for y in rows]) / w, np.median([edge(solid[:, x], my, -1) for x in cols]) / h,
            np.median([edge(solid[y], mx, 1) for y in rows]) / w, np.median([edge(solid[:, x], my, 1) for x in cols]) / h]


def frame(source, target):
    picture = Image.open(source)
    colour, a = cut(picture)
    now = window(a)
    off = max(abs(n - w) for n, w in zip(now, WINDOW))
    if off < 0.02:  # that small, it is an ornament over the edge and not a moved frame
        now = WINDOW
    # premultiplied, so that no key colour comes back while making it smaller
    layers = np.dstack([colour * a[..., None], a * 255])
    w, h = picture.size
    sx, sy = (now[2] - now[0]) / (WINDOW[2] - WINDOW[0]), (now[3] - now[1]) / (WINDOW[3] - WINDOW[1])
    x0, y0 = (now[0] - WINDOW[0] * sx) * w, (now[1] - WINDOW[1] * sy) * h
    done = []
    for i in range(4):
        big = Image.fromarray(layers[..., i].astype(np.float32), "F")
        big = big.transform((SIZE[0] * 2, SIZE[1] * 2), Image.AFFINE, (sx * w / SIZE[0] / 2, 0, x0, 0, sy * h / SIZE[1] / 2, y0), Image.BICUBIC)
        done.append(np.asarray(big.resize(SIZE, Image.BOX)))
    alpha = np.clip(done[3], 0, 255)
    rgb = [np.clip(d / np.maximum(alpha, 1) * 255, 0, 255) for d in done[:3]]
    save(Image.fromarray(np.dstack(rgb + [alpha]).round().astype(np.uint8), "RGBA"), target)
    print(f"{os.path.basename(target)}: {w}x{h}, off the template by {off * 100:.1f}%" + ("  <- look at it, the layout is different" if off > 0.03 else ""))


def fitted(colour, a, size):
    """Cropped to what is visible, made smaller without bringing the key colour back."""
    ys, xs = np.where(a > 0.5)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    if size[0] == 0:
        size = (round(size[1] * (box[2] - box[0]) / (box[3] - box[1])), size[1])
    layers = np.dstack([colour * a[..., None], a * 255]).astype(np.float32)
    done = [np.asarray(Image.fromarray(layers[..., i], "F").crop(box).resize(size, Image.BOX)) for i in range(4)]
    alpha = np.clip(done[3], 0, 255)
    return Image.fromarray(np.dstack([np.clip(d / np.maximum(alpha, 1) * 255, 0, 255) for d in done[:3]] + [alpha]).round().astype(np.uint8), "RGBA")


def parts():
    here, there = os.path.join(ROOT, "art", "znaki"), os.path.join(OUT, "parts")
    save(fitted(*cut(Image.open(os.path.join(here, "rewers.jpg"))), (480, 672)), os.path.join(there, "back.png"))
    save(fitted(*cut(Image.open(os.path.join(here, "plomyk.jpg"))), (0, 96)), os.path.join(there, "flame.png"))
    sheet = np.asarray(Image.open(os.path.join(here, "znaki.jpg")).convert("L")).astype(float) / 255
    h, w = sheet.shape
    for i, name in enumerate(["ogien", "woda", "ziemia", "powietrze", "swiatlo", "ciemnosc"]):
        a = sheet[h * (i // 3) // 2:h * (i // 3 + 1) // 2, w * (i % 3) // 3:w * (i % 3 + 1) // 3]
        a = np.clip((a - 0.2) / 0.6, 0, 1)
        if name == "swiatlo":  # the lantern alone: with its rays it would be too small to read
            ch, cw = a.shape
            alone = np.zeros_like(a)
            box = np.s_[int(ch * 0.28):int(ch * 0.675), int(cw * 0.31):int(cw * 0.69)]
            alone[box] = a[box]
            a = alone
        sign = fitted(np.full(a.shape + (3,), 255.0), a, (0, 200))
        sign.thumbnail((116, 116), Image.LANCZOS)
        whole = Image.new("RGBA", (128, 128), (255, 255, 255, 0))
        whole.paste(sign, ((128 - sign.width) // 2, (128 - sign.height) // 2))
        save(whole, os.path.join(there, f"sign_{name}.png"))


parts()
for name in sorted(os.listdir(os.path.join(ROOT, "art", "ramki"))):
    frame(os.path.join(ROOT, "art", "ramki", name), os.path.join(OUT, "frames", os.path.splitext(name)[0] + ".png"))
for name in sorted(os.listdir(os.path.join(ROOT, "art", "karty"))):
    p = Image.open(os.path.join(ROOT, "art", "karty", name)).convert("RGB")
    side = min(p.size)
    p = p.crop(((p.width - side) // 2, (p.height - side) // 2, (p.width + side) // 2, (p.height + side) // 2)).resize((ART, ART), Image.LANCZOS)
    save(p, os.path.join(OUT, os.path.splitext(name)[0] + ".jpg"), quality=93)
    print(name, "-> card")
