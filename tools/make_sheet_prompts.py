"""Writes docs/ARKUSZE_PROMPTY.md: Gemini prompts for sheets of six card pictures, and their template in docs/ramki/.
What each card shows comes from docs/KARTY_PROMPTY.md. tools/make_cards.py cuts the finished sheets.
Usage: python3 tools/make_sheet_prompts.py"""
import os
import re
from PIL import Image, ImageDraw

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
# File name of the sheet: title, cards in the order of the panels. The last one is a card for every hero
# (arkusz_unikalne: six cards of six heroes, each in its own colours).
SHEETS = {
    "arkusz_ogien": ("Ogień", ["ogniste_piora", "slup_zaru", "skok_plomienia", "krag_ognia", "upadek_slonca", "mlot_dzwonnika"]),
    "arkusz_ziemia": ("Ziemia", ["toczacy_glaz", "skorupa", "wstrzas", "skalny_szpic", "gniew_gory", "zryw"]),
    "arkusz_powietrze": ("Powietrze", ["podmuch", "szarza_wichru", "wir", "stado_ostrzy", "oko_cyklonu", "igly_swierszcza"]),
    "arkusz_woda": ("Woda", ["harpun_fali", "gejzer", "perlowa_luska", "przyplyw", "wielka_fala", "widly_mgiel"]),
    "arkusz_swiatlo": ("Światło", ["promien_switu", "odlamki_blasku", "cieply_blask", "mgnienie", "tysiac_switow", "lyk_z_targu"]),
    "arkusz_ciemnosc": ("Ciemność", ["szpon_cienia", "kolec_nocy", "studnia_mroku", "krok_w_cien", "zacmienie", "echo"]),
    "arkusz_unikalne": ("Karty unikalne", ["goraca_glowa", "kamienny_kumpel", "wietrzna_sfora", "wielkie_szczypce", "do_swiatla", "to_chyba_twoje"]),
}
ALONE = "glos_kolosa"
PLACES = ["Top left", "Top centre", "Top right", "Bottom left", "Bottom centre", "Bottom right"]
SIZE, LINE = (1536, 1024), 28

PROMPT = ("Horizontal 3:2 image: a sheet of six separate square illustrations for a video game, in a regular grid of three columns and two rows. "
"The attached picture is the exact layout: replace each grey square with one illustration and keep the size and position of all squares. "
"The straight bands between the squares and around them stay one completely flat, even, pure magenta (#FF00FF) colour; no glow, light, shadow or object crosses them, and magenta is not used inside the illustrations. "
"Every square is its own finished picture with its own background, cut off sharply at the edge of the square. The six pictures are not connected and do not form one scene.\n\n"
"{panels}\n\n"
"In every square: one large clear subject in the centre filling most of the square, readable even at a very small size, simple dark background with little detail, no people and no characters unless described above. Nothing important in the upper corners. "
"{colours} High contrast between the subject and the background. "
"All six share one art style: stylized faceted low-poly shapes with large clean planes, finished with soft hand-painted texture and thick, simple forms; not photorealistic, not flat vector. "
"Lighting: night scene, one strong warm lantern-like light from the upper left and a cool violet rim light from behind, glowing parts really emit light. "
"Mood: mysterious, warm and epic, like a legend told at a night market. Entirely original design, not resembling any existing game, film, series or brand. "
"No text, no letters, no numbers, no logo, no watermark, no card frame, no interface.")


def main():
    known = {}
    for title, card, text in re.findall(r"### (.+?): `(\w+)\.jpg`\n\n```text\n(.+?)\n```", open(os.path.join(DOCS, "KARTY_PROMPTY.md")).read(), re.S):
        what = re.search(r"for a video game: (.+?)\. (?:One clear|Full char)", text)
        known[card] = (title, what.group(1), re.search(r"Colours: (.+?), high contrast", text).group(1), text)
    picture = Image.new("RGB", SIZE, "#ff00ff")
    side = min((SIZE[0] - 4 * LINE) // 3, (SIZE[1] - 3 * LINE) // 2)
    left, top = (SIZE[0] - 3 * side - 2 * LINE) // 2, (SIZE[1] - 2 * side - LINE) // 2
    for i in range(6):
        x, y = left + (i % 3) * (side + LINE), top + (i // 3) * (side + LINE)
        ImageDraw.Draw(picture).rectangle((x, y, x + side - 1, y + side - 1), fill="#6a6a6a")
    picture.save(os.path.join(DOCS, "ramki", "szablon_arkusz.png"))
    out = ["""# Arkusze: sześć obrazków kart naraz (Gemini)

Osiem generowań zamiast czterdziestu trzech. Plik powstaje ze skryptu `tools/make_sheet_prompts.py`.

1. Nowa rozmowa w Gemini, dołącz `docs/ramki/szablon_arkusz.png`, wklej cały prompt. Najlepiej pobierz pełny rozmiar.
2. Dobry arkusz: sześć osobnych kwadratów, między nimi proste, płaskie, różowe paski, przez które nic nie przechodzi.
3. Zacznij od ognia i prześlij go, zanim zrobisz resztę.
4. Jeśli nie udał się tylko jeden obrazek, nie powtarzaj arkusza: weź jego osobny prompt z `KARTY_PROMPTY.md`.

Nie tnij arkuszy: robi to `tools/make_cards.py`. Pliki trafiają do `art/arkusze/`.
"""]
    for name, (title, cards) in SHEETS.items():
        panels = "\n".join(f"{i + 1}) {PLACES[i]}: {known[c][1]}." for i, c in enumerate(cards))
        order = ", ".join(known[c][0] for c in cards)
        tones = [known[c][2].replace("magenta glow", "deep purple glow") for c in cards]
        if len(set(tones[:5])) == 1:
            colours = f"Colours of squares 1 to 5: {tones[0]}. Colours of square 6: {tones[5]}."
        else:
            colours = " ".join(f"Colours of square {i + 1}: {tone}." for i, tone in enumerate(tones))
        out.append(f"## {title}: `{name}.png`\n\nKarty: {order}.\nDołącz: `docs/ramki/szablon_arkusz.png`\n\n```text\n"
            + PROMPT.format(panels=panels, colours=colours) + "\n```\n")
    out.append(f"## Osobno: `{ALONE}.jpg`\n\nJedyna legendarna karta, więc dostaje cały obrazek. Bez szablonu.\n\n```text\n{known[ALONE][3]}\n```\n")
    used = [c for _, cards in SHEETS.values() for c in cards] + [ALONE]
    heroes = {"iskrak", "glazomir", "szkwalia", "perlosz", "switka", "zgliszcz"}
    assert sorted(used) == sorted(set(known) - heroes), "every card has to be on exactly one sheet"
    open(os.path.join(DOCS, "ARKUSZE_PROMPTY.md"), "w").write("\n".join(out))


if __name__ == "__main__":
    main()
