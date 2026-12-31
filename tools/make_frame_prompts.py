"""Writes docs/RAMKI_PROMPTY.md (full Gemini prompts for the card frames) and the layout templates in docs/ramki/.
Usage: python3 tools/make_frame_prompts.py
The layout is in units of the card, 150 x 210, like src/cards/card_view.gd."""
import os
from PIL import Image, ImageDraw

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
SIZE = (1536, 2048)  # 3:4, a shape Gemini can make
K = 9.4
LEFT, TOP = (SIZE[0] - 150 * K) / 2, (SIZE[1] - 210 * K) / 2


def corners(x, y, w, h, cut):
    p = [(x + cut, y), (x + w - cut, y), (x + w, y + cut), (x + w, y + h - cut), (x + w - cut, y + h), (x + cut, y + h), (x, y + h - cut), (x, y + cut)]
    return [(LEFT + a * K, TOP + b * K) for a, b in p]


def template(name, key):
    s = 2
    big = Image.new("RGB", (SIZE[0] * s, SIZE[1] * s), key)
    d = ImageDraw.Draw(big)
    def shape(box, cut, color):
        d.polygon([(a * s, b * s) for a, b in corners(*box, cut)], fill=color)
    shape((0, 0, 150, 210), 16, "#4a4a4a")
    shape((2.5, 2.5, 145, 205), 15, "#8c8c8c")
    shape((10.5, 10.5, 129, 134), 13, "#4a4a4a")
    shape((13, 13, 124, 129), 12, key)  # the window
    shape((5, 145, 140, 46), 10, "#b4b4b4")
    shape((8, 148, 134, 40), 8, "#262626")  # the plate for the name
    big.resize(SIZE, Image.LANCZOS).save(os.path.join(DOCS, "ramki", name))


template("szablon_rozowy.png", "#ff00ff")
template("szablon_zielony.png", "#00ff00")

FRAME = ("Vertical 3:4 image: one empty ornamental frame for a fantasy trading card in a video game, seen perfectly straight from the front, flat, no perspective, no tilt. "
"{pictures} The outer shape is an upright rectangle with cut corners, like the window of an old lantern. "
"In the upper two thirds there is a large empty window with cut corners; below it a wide, smooth, empty, very dark plate for a name; under the plate a narrow plain strip. "
"Replace the grey surfaces with this material: {material} "
"Ornaments: {ornaments} Put the ornaments on the left and right edges, in the two lower corners and in the middle of the top edge. They may stick out over the outer edge or into the window only a little. "
"Keep both upper corners simple and calm, because round badges will be placed there later. The dark plate and the strip stay clean and empty. "
"Symmetrical composition, few large thick simple shapes that stay readable when the card is as small as a thumbnail, no thin lines, no tiny details. "
"The inside of the window and everything outside the frame are filled with one completely flat, even, pure {key} colour, without gradient, texture, shadow, glow or reflections on it, so that they can be cut out; no part of the frame has this colour. "
"Art style: stylized faceted low-poly shapes with large clean planes, finished with soft hand-painted texture; not photorealistic, not flat vector. "
"Lighting: warm lantern-like light from the upper left, soft cool violet light on the lower right edges; glowing parts are bright but their glow stays inside the frame. "
"Colours: {colours} Mood: mysterious, warm and epic, like a treasure from a night market. "
"Entirely original design, not resembling any existing card game, film, series or brand. No text, no letters, no numbers, no runes, no logo, no watermark, no character, no picture inside the window.")

LAYOUT = "attached grey picture is the exact layout: keep the same size, position and proportions of every part."
FIRST = "The " + LAYOUT
NEXT = ("The first " + LAYOUT + " The second attached picture is a finished frame from the same set: match its style, thickness of shapes and level of detail, "
"but do not copy its material, ornaments or colours; use only those described below.")

PINK, GREEN = "magenta (#FF00FF)", "green (#00FF00)"
FRAMES = [
    ("Ogień", "ramka_ogien", PINK, "cracked black coal and dark burnt iron, with glowing orange embers visible in a few wide cracks.",
     "three thick stylized flames in the middle of the top edge, chunky pieces of glowing coal in the lower corners, one ember crack running along each side.",
     "charcoal black, burning orange, ember red and a little gold."),
    ("Woda", "ramka_woda", PINK, "smooth deep-blue sea stone and polished shell with a wet shine.",
     "one thick curling wave in the middle of the top edge, large round white pearls in the lower corners, simple wave-shaped ridges along both sides.",
     "deep cobalt blue, aqua and pearl white."),
    ("Ziemia", "ramka_ziemia", PINK, "heavy weathered blocks of warm grey-brown rock.",
     "one large hollow ochre-gold diamond carved in the middle of the top edge, thick patches of moss and two small mushrooms in the lower corners, broad stone blocks with deep joints along both sides.",
     "warm grey and brown stone, ochre gold and moss green."),
    ("Powietrze", "ramka_powietrze", PINK, "pale silvery wood and frosted mint crystal, light and smooth.",
     "a fan of five broad crystal feathers in the middle of the top edge, thick swirls of wind in the lower corners, one long feather lying along each side.",
     "silver white, mint green and pale teal."),
    ("Światło", "ramka_swiatlo", PINK, "warm cream-coloured ivory with polished brass edges.",
     "a small glowing brass lantern in the middle of the top edge with two broad moth wings beside it, thick brass rays in the lower corners, smooth brass bands along both sides.",
     "warm cream, soft yellow, brass gold and a small touch of dusty orange."),
    ("Ciemność", "ramka_ciemnosc", GREEN, "charred black wood with smooth dark amethyst growing out of it.",
     "a pale bone crescent with two short branching horns in the middle of the top edge, chunky glowing violet crystals in the lower corners, twisted burnt branches along both sides.",
     "near-black purple, glowing violet and pale bone."),
    ("Neutralna", "ramka_neutralna", PINK, "dark, well-worn walnut wood with simple steel fittings.",
     "a plain round steel ring in the middle of the top edge, thick steel corner fittings with one rivet each in the lower corners, a woven dark-blue cord along both sides.",
     "dark walnut brown, cool steel grey and night blue."),
]

BACK = ("Vertical 3:4 image: the back of a fantasy trading card for a video game, seen perfectly straight from the front, flat, no perspective. "
"The card is an upright rectangle in proportions 5:7 with cut corners, like the window of an old lantern, and fills almost the whole height of the image. "
"In the centre one large round emblem: a glowing old lantern standing on the back of a huge calm walking stone giant with six legs, seen from the side as a simple silhouette, with a big pale moon behind it. "
"Around it a deep plum night sky with six small round glowing lights in a circle: orange, blue, ochre, mint, cream and violet. A thick border of dark wood and worn brass runs around the edge. "
"Symmetrical border, few large thick simple shapes that stay readable at thumbnail size, no tiny details. "
"Everything outside the card is filled with one completely flat, even, pure green (#00FF00) colour, without gradient, shadow or glow on it; no part of the card has this colour. "
"Art style: stylized faceted low-poly shapes with large clean planes, finished with soft hand-painted texture; not photorealistic, not flat vector. "
"Lighting: warm light from the lantern in the centre, soft cool violet light at the edges. Colours: deep plum night, lantern gold, dark wood, worn brass. "
"Mood: mysterious, warm and epic, like a legend told at a night market. Entirely original design, not resembling any existing card game, film, series or brand. "
"No text, no letters, no numbers, no runes, no logo, no watermark.")

SIGNS = ("Horizontal 3:2 image: a sheet of six simple symbols for a video game, in a regular grid of three columns and two rows, all the same size, each centred in its own cell with a lot of empty space around it, nothing touching. "
"Every symbol is a solid pure white silhouette on one completely flat pure black background. No grey, no gradient, no outline, no shadow, no glow, no frames or circles around the symbols, no grid lines. "
"Top row from left to right: 1) fire: one thick flame with a smaller drop-shaped hole inside; 2) water: one drop with a wave cut through its lower part; 3) earth: a chunky mountain of two faceted stones. "
"Bottom row from left to right: 4) air: two thick curling swirls of wind; 5) light: a simple old lantern with four short thick rays; 6) darkness: a crescent moon with two short horns on top. "
"Bold, thick, slightly angular shapes that belong together and stay readable at 20 pixels. Entirely original design, not resembling the symbols of any existing game or brand. No text, no letters, no numbers, no watermark.")

FLAME = ("Square 1:1 image: one single small stylized flame, used in a video game as a sign of how rare a card is. A thick, simple, symmetrical drop-shaped flame made of a few large facets, golden orange outside and pale yellow in the middle, with a thin dark brown outline, "
"seen straight from the front, centred, filling about 80% of the height. The whole background is one completely flat, even, pure magenta (#FF00FF) colour without gradient, shadow or glow. "
"Art style: stylized faceted low-poly shapes with large clean planes and soft hand-painted texture. Must stay readable at 12 pixels. Entirely original design. No text, no letters, no numbers, no logo, no watermark, no sparks, no smoke.")

out = ["""# Prompty do ramek kart (Gemini)

Każdy prompt jest pełny: wklej go w całości. Plik powstaje ze skryptu `tools/make_frame_prompts.py`.

## Jak to zrobić

1. **Zacznij od ramki ognia.** Otwórz nową rozmowę w Gemini, dołącz wskazany szablon i wklej prompt.
2. Dobra ramka: patrzy na wprost, trzyma układ szablonu, ma puste okno i pustą ciemną tabliczkę, a tło i okno są jednym
   płaskim kolorem. Gdy coś nie wyszło, wygeneruj ją jeszcze raz.
3. Prześlij mi ramkę ognia, zanim zrobisz resztę. Włożę ją do gry i zobaczymy, jak wygląda na małej karcie.
4. **Przy następnych ramkach dołącz dwa obrazki, w tej kolejności:** najpierw szablon, potem gotową ramkę ognia.
   Prompty już o tym mówią, niczego nie dopisuj.

Nie zmieniaj rozmiaru ani nie wycinaj tła: tym zajmę się ja. Najlepiej pobieraj pełny rozmiar, w PNG, jeśli się da.
Ramka ciemności ma **zielony** szablon, bo fioletowe kryształy zlałyby się z różowym tłem.
Karta dwóch żywiołów połączy w grze dwie ramki, więc osobnych nie trzeba.
"""]
for title, name, key, material, ornaments, colours in FRAMES:
    sheet = "szablon_rozowy.png" if key == PINK else "szablon_zielony.png"
    out.append(f"## {title}: `{name}.png`\n\nDołącz: {'szablon' if name == 'ramka_ogien' else '1. szablon'} `docs/ramki/{sheet}`{'' if name == 'ramka_ogien' else ', 2. gotową ramkę ognia'}\n\n```text\n{FRAME.format(pictures=FIRST if name == 'ramka_ogien' else NEXT, material=material, ornaments=ornaments, colours=colours, key=key)}\n```\n")
out.append("## Dodatki\n\nTe możesz zrobić na końcu. Szablon nie jest potrzebny.\n")
for title, name, prompt in (("Rewers karty", "rewers", BACK), ("Znaki żywiołów", "znaki", SIGNS), ("Płomyk rzadkości", "plomyk", FLAME)):
    out.append(f"### {title}: `{name}.png`\n\n```text\n{prompt}\n```\n")
open(os.path.join(DOCS, "RAMKI_PROMPTY.md"), "w").write("\n".join(out))
