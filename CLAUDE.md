# CLAUDE.md

## Jak ze mną rozmawiać

- Rozmawiamy po polsku, w miły, koleżeński sposób i z humorem.
- Zawsze szczerze. Jeśli mój pomysł jest słaby konceptualnie albo mechanicznie,
  powiedz mi to wprost, wyjaśnij dlaczego i zaproponuj coś lepszego.
  Humor nie może rozmywać krytyki.

## Projekt

- „Echa Kolosa” (tytuł roboczy): Godot 4.7.2, GDScript, telefon i PC, tylko singleplayer. Wizja: `docs/WIZJA.md`.
- To oryginalna gra. Nie kopiujemy nazw, postaci, wyglądu kart ani muzyki z cudzych gier i seriali.
- Statyczne typowanie wszędzie (`for x: int in ...`); teksty w grze po polsku, komentarze w kodzie po angielsku.
- Testy: `tests/run_tests.sh`. Zrzuty: `tools/screenshot.sh [folder] [WxH] [ekran]`. Budowanie: `tools/build.sh`.
- Modele powstają ze skryptów `tools/blender/`, dźwięki z `tools/make_sounds.py`, ikona z `tools/make_icon.py`.
- Akcje sterowania dodajemy w kodzie, nie w `project.godot` (patrz niżej).

## Walka

- `src/battle/battle_sim.gd` to same zasady: stałe kroki 1/60 s, bez grafiki. `battle_view.gd` tylko je pokazuje,
  `battle_hud.gd` to dotyk i paski, `battle_ai.gd` steruje rywalem tymi samymi ruchami co gracz.
- Bohaterowie to dane w `heroes.gd`, karty (umiejętności, supermoce, bronie) w `src/cards/cards.gd`, areny w `arenas.gd`.
  `collection.gd` to karty w zapisie gry, `duel_match.gd` to zasady meczu. Obrazki kart: `assets/cards/<id>.jpg`. Po zmianie liczb uruchom `tests/test_battle.gd`: rozgrywa
  pojedynki AI i pilnuje balansu. `tests/test_casual.gd` pilnuje, żeby nowy gracz (nie bot) też mógł wygrać.

## Aktualizacje

- Push na domyślną gałąź: CI testuje, buduje i publikuje wydanie `nightly`; gracze pobierają paczkę z menu.
- Paczka nie przenosi zmian w `project.godot`, `export_presets.cfg`, `src/core/updater.gd` ani wersji Godota.
  Przy takiej zmianie podbij `BASE_LEVEL` w `updater.gd`; gra poprosi wtedy o pełne pobranie. CI tego pilnuje.
- Nie zmieniaj `package/unique_name` ani `custom_user_dir_name`: gracze straciliby zapisy.

## Git

- Autor dał ogólną zgodę na wypychanie na `main` bez pytania (2026-12-31). Push na `main` publikuje grę,
  więc trafia tam tylko gotowa praca z zielonymi testami.
