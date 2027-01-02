"""Pictures of the lands for the map at the dock: the upper halves of art/koncepty/krolestwo_*.jpg -> assets/lands/*.jpg.
The valley is a screenshot of the game: art/koncepty/dolina.jpg."""
import os
from PIL import Image
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.makedirs(os.path.join(HERE, "assets/lands"), exist_ok=True)
for name, source, box, width in (("cyndra", "krolestwo_ogien", (0, 0, 1, 0.49), 860), ("valley", "dolina", (0, 0, 1, 1), 860), ("water", "krolestwo_woda", (0, 0, 1, 0.49), 340),
        ("earth", "krolestwo_ziemia", (0, 0, 1, 0.49), 340), ("air", "krolestwo_powietrze", (0, 0, 1, 0.49), 340), ("light", "krolestwo_swiatlo", (0, 0, 1, 0.49), 340), ("dark", "krolestwo_ciemnosc", (0, 0, 1, 0.49), 340)):
    path = os.path.join(HERE, "art/koncepty", source + ".jpg")
    if not os.path.exists(path):
        print("no", path)
        continue
    picture = Image.open(path).convert("RGB")
    w, h = picture.size
    picture = picture.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    wide = picture.height * 430 / 186  # the shape of the big tile
    left = max(0, (picture.width - wide) / 2)
    picture = picture.crop((int(left), 0, int(picture.width - left), picture.height))
    picture.resize((width, round(width * picture.height / picture.width)), Image.LANCZOS).save(os.path.join(HERE, "assets/lands", name + ".jpg"), quality=88)
