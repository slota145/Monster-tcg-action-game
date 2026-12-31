"""Draws the icon of the game (a lantern in front of the moon): assets/icon.png. Usage: python3 tools/make_icon.py"""
import os
from PIL import Image, ImageDraw, ImageFilter
S = 1024
img = Image.new("RGB", (S, S))
d = ImageDraw.Draw(img)
for y in range(S):
    k = y / S
    d.line([(0, y), (S, y)], fill=(int(22 + 70 * k), int(18 + 24 * k), int(58 + 62 * k)))
d.ellipse((212, 150, 812, 750), fill=(236, 205, 160))
d.ellipse((330, 260, 470, 400), fill=(216, 182, 140)); d.ellipse((640, 300, 720, 380), fill=(216, 182, 140))
d.polygon([(0, 800), (180, 610), (330, 760), (560, 640), (760, 790), (900, 660), (1024, 760), (1024, 1024), (0, 1024)], fill=(38, 30, 86))
d.polygon([(0, 900), (260, 800), (520, 890), (800, 810), (1024, 900), (1024, 1024), (0, 1024)], fill=(24, 20, 58))
glow = Image.new("RGB", (S, S)); ImageDraw.Draw(glow).ellipse((262, 330, 762, 830), fill=(190, 95, 20))
img = Image.composite(img, img, Image.new("L", (S, S), 255))
from PIL import ImageChops
img = ImageChops.screen(img, glow.filter(ImageFilter.GaussianBlur(90)))
d = ImageDraw.Draw(img); dark = (30, 20, 46)
d.arc((412, 170, 612, 400), 180, 360, fill=dark, width=30)
d.polygon([(512, 250), (680, 400), (344, 400)], fill=dark)
d.polygon([(372, 400), (652, 400), (690, 590), (652, 780), (372, 780), (334, 590)], fill=(255, 168, 56))
d.polygon([(512, 400), (652, 400), (690, 590), (512, 590)], fill=(255, 196, 96))
d.polygon([(372, 780), (334, 590), (512, 590), (512, 780)], fill=(238, 134, 38))
d.polygon([(512, 450), (580, 610), (512, 730), (444, 610)], fill=(255, 246, 214))
for x in (372, 652): d.line([(x, 400), (690 if x > 512 else 334, 590), (x, 780)], fill=dark, width=22)
d.rounded_rectangle((340, 770, 684, 836), 18, fill=dark); d.rounded_rectangle((330, 384, 694, 422), 14, fill=dark)
img.resize((512, 512), Image.LANCZOS).save(os.path.join(os.path.dirname(__file__), "..", "assets", "icon.png"))
