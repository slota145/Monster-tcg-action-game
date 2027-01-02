# CLAUDE.md

## Jak ze mną rozmawiać

- Rozmawiamy po polsku, w miły, koleżeński sposób i z humorem.
- Zawsze szczerze. Jeśli mój pomysł jest słaby konceptualnie albo mechanicznie,
  powiedz mi to wprost, wyjaśnij dlaczego i zaproponuj coś lepszego.
  Humor nie może rozmywać krytyki.

## Projekt

- „Echa Kolosa” (tytuł roboczy): Godot 4.7.2, GDScript, telefon i PC, tylko singleplayer. Wizja: `docs/WIZJA.md` (plan nowego świata: „Nowy świat”).
  Plan bohaterów (pasywki, kombinacje żywiołów, rzadkości): `docs/BOHATEROWIE.md`.
- To oryginalna gra. Nie kopiujemy nazw, postaci, wyglądu kart ani muzyki z cudzych gier i seriali.
- Ton: power fantasy, nie gra dla dzieci. Nowi bohaterowie nie są słodcy ani infantylni (wyjątki rzadko), ale nie muszą być groźni ani źli:
  mogą być szaleni, roześmiani, czarujący. Liczy się różnorodność charakterów.
- Statyczne typowanie wszędzie (`for x: int in ...`); teksty w grze po polsku, komentarze w kodzie po angielsku.
- Każdy tekst dla gracza przechodzi przez `Lang.t("...")` i ma tłumaczenie w `lang/en.po` (pilnuje `tests/test_lang.gd`).
  Tytuły i opisy kart, bohaterów, aren i rywali tłumaczą się same. Podgląd po angielsku: `GAME_LANG=en tools/screenshot.sh ...`.
- Imiona bohaterów i nazwy ras są międzynarodowe (Ignik, Boldrum, Squalia, Perlok, Lumoth, Ashorn, Velmo, Fulmi, Kettlo, Rootusk, Umbrelle, Basalda, Rimvald, Glimra, Tarkana, Sirrok, Ossandra, Benthra, Aurelin, Morvane, Mirello, Carmesine, Tidara) i nie tłumaczymy ich.
  Identyfikatory zostały stare (`iskrak`, `glazomir`, `szkwalia`, `perlosz`, `switka`, `zgliszcz`), bo są w zapisach gry.
- Testy: `tests/run_tests.sh`. Zrzuty: `tools/screenshot.sh [folder] [WxH] [ekran]`. Budowanie: `tools/build.sh`.
- Modele powstają ze skryptów `tools/blender/`, muzyka i dźwięki okien z `tools/make_sounds.py`,
  ciosy, czary i głosy z `tools/take_sounds.py` (nagrania z PixelLab w `art/dzwieki/`), ikona z `tools/make_icon.py`.
- Bohater z plikiem `assets/models/heroes/<id>.glb` (z `tools/blender/make_planes.py`) używa go w `hero_body.gd`
  (każdy bohater musi mieć model). Nazwy części mówią, jak się ruszają. Podgląd: `HERO=<id> [NEAR=1] tools/screenshot.sh [folder] [WxH] model`.
- Styl bohaterów to „ładne low poly”: jedna skóra na kościach z wyraźnych płaszczyzn, bez tekstur. Ma go każdy bohater i olbrzym z czajnika (`kettlo_olbrzym`; podgląd: `HERO=kettlo LOOK=kettlo_olbrzym`).
  `ROUGH=1.8 blender -b --factory-startup -P tools/blender/make_planes.py -- <id>` robi model z `<id>_planes.py` (ok. 20 s). Wspólne klocki: `planes_kit.py`
  (głowa z oczami, `grin` = uśmiech z zębami, `boot`, `ear`, `pouch`, `bolt`, `lock` = kosmyk, `bones` = szkielet, `grip` = pięść na trzonku, `flame` = język ognia, `slab` = płat kory, `gash` = szczelina żaru, `strand` = kosmyk lub pazur, `coat_of` = futro przyklejone do skóry, `feather` = pióro lub paproć, `armour` = pasujące płyty pancerza, `orb` = perła, `Rock` + `fit` + `hew` = ciosane głazy docięte do sąsiadów, `moss` = mech na głazie, `fist_rocks` = pięść z bloków, tkanina, blachy, kryształy, pęknięcia światła). Miękkie formy (ciało, twarz) rzeźbimy w `sculpt.py`,
  cienkie blachy i tkaniny od razu z płaskich ścian. Szyja ma być krótka: od brody do kołnierza najwyżej jedna trzecia wysokości głowy (sprawdzaj z boku). Kości mają nazwy dawnych części (`tress_` = włosy falujące jak w wodzie, `pinion_` = wielkie skrzydła, `aurora_` = zasłona światła). Przedmiot w dłoni nie może jej przebijać (`HELD`; skrypt wypisuje, w ilu miejscach tnie).
- Postać gracza to `latarniczka` albo `latarnik` (klucz `keeper` w zapisie, lista w `Trade.KEEPERS`): `HeroBody.keeper()`, oba modele robi `tools/blender/keeper.py`.
  Części z `DYED` malujemy szarościami, bo gra mnoży je przez kolor płaszcza i płomienia. Podgląd: `HERO=latarnik [COAT=zloto FLAME=lod] [NEAR=1 lub FACE=1] tools/screenshot.sh [folder] [WxH] model`.
- Akcje sterowania dodajemy w kodzie, nie w `project.godot` (patrz niżej).

## Walka

- `src/battle/battle_sim.gd` to same zasady: stałe kroki 1/60 s, bez grafiki. `battle_view.gd` tylko je pokazuje,
  `battle_hud.gd` to dotyk i paski, `battle_ai.gd` steruje rywalem tymi samymi ruchami co gracz.
- Bohaterowie to dane w `heroes.gd`, karty (umiejętności, supermoce, bronie) w `src/cards/cards.gd`, areny w `arenas.gd`.
  `collection.gd` to karty w zapisie gry, `duel_match.gd` to zasady meczu. Obrazki i ramki kart: oryginały z Gemini w `art/`,
  `tools/make_cards.py` robi z nich pliki w `assets/cards/` (nie poprawiaj ich ręcznie). Prompty: `docs/*_PROMPTY.md`. Po zmianie liczb uruchom `tests/test_battle.gd`: rozgrywa
  pojedynki AI i pilnuje balansu. `tests/test_casual_*.gd` pilnują, żeby nowy gracz (nie bot) też mógł wygrać.
  Wynik ma mieć zapas od progu: procesor CI liczy ułamki trochę inaczej i wynik „na styk” tam nie przejdzie.

- Umiejętności: każdy żywioł ma zasadę, a każda karta jeden własny haczyk (`docs/UMIEJETNOSCI.md`, pilnuje `tests/test_skills.gd`).
  Efekty składamy z klocków w `src/battle/fx/`. Podgląd: `tools/screenshot.sh [folder] [WxH] skill_<id>,<id>`.

- Pasywki bohaterów to `passives.gd` (nazwy, opisy, liczby), działają w `battle_sim.gd`, obraz w `fx/hero_effects.gd`.
  Atak czytaj przez `fighter.skill(slot)`, nie `hero.skills[slot]`: olbrzym z czajnika bije czymś innym.
  Slot `BattleSim.ROLE` (kradziona rola Mirella) bywa pusty: `skill()` zwraca wtedy `null`. Nowa umiejętność musi działać też jako rola i w lustrach (`BattleSim.in_mirror`).
  Karta z `owner` jest unikalna: tylko dla tego bohatera i przychodzi razem z nim.

- Wyczucie ciosu (zatrzymanie, drżenie, kamera, wibracje) to `impact.gd`: tylko obraz i dźwięk, zasady o nim nie wiedzą.
  Zwykłe ataki nie zatrzymują walki. Podgląd klatka po klatce: `tools/screenshot.sh [folder] [WxH] impact_<karta>`.

## Kraina

- `src/land/land_sim.gd` to zasady wyprawy (bez grafiki, jak w walce), `land_view.gd` obraz, `land_hud.gd` dotyk,
  `land.gd` łączy całość. `expedition.gd` trzyma wyprawę także podczas pojedynku w innej scenie.
- Każda istota wymaga innego podejścia. Po zmianie liczb uruchom `tests/test_land.gd`: gra tam też gracz
  ze spóźnionym refleksem (`casual_keeper.gd`). W dolinie żyją tylko `Heroes.WILD`; reszta czasem tędy przechodzi (`strangers.gd`: Velmo kradnie, Fulmi gubi paczki, Kettlo to boss po tropach, Umbrelle chodzi z cieniem, Basalda gotuje, Rimvald zamraża staw, Glimra chce światła przez trzy kryształy, Tarkana chce błysku tuż przed ciosem, Sirrok ucieka pod piaskiem, Ossandra prowadzi taniec po kręgach, Benthra chce światła długiego jak jej nuta, Aurelin chce światła w swoim kolorze, Morvane skrada się w ciemności, Mirello zamienia się miejscami z odbiciami, Carmesine chce ciemności i pilnują jej nietoperze, Tidara ściga się, a jej fala niesie). Rośliny i skały: `tools/blender/make_land.py`.

## Królestwa (Cyndra, Nereth)

- `src/land/lands.gd` to lista krain i zapis (gdzie stoi kolos, co odkryto), `src/hub/map_window.gd` to mapa przy pomoście.
- Wspólne dla wszystkich królestw: `kingdom_sim.gd` (trzy sekrety do zapalenia, loty, przeszkody) i `kingdom_view.gd` (model w kafelkach, przylot, noga kolosa).
  Nowe królestwo: wpis w `Lands`, `Expedition.RESIDENTS`/`GUESTS`/`kingdom()`, słowa w `land.gd` (`_about`), dzielnica w `market.gd` (`DISTRICTS`), płomień w `Lands.FLAMES`.
- `cyndra_sim.gd`: **jedyne miejsce z planem Cyndry** (między `# --- PLAN` a `# --- END OF PLAN`) i zasady lawy.
  `cyndra_view.gd`: lawa (`src/world/lava.gdshader`), płyty na brodach, para, dzwony, przylot nad wulkanem.
- Model robi `tools/blender/make_cyndra.py` (ok. 15 s; przy okazji kuźnię na kolosie, `cyndra_district.glb`). Ziemia jest w kafelkach, bo telefon liczy najwyżej 8 świateł na siatkę.
  Po zmianie planu zbuduj model od nowa i uruchom `tests/test_cyndra.gd` i `tests/test_cyndra_scene.gd`.
- Podgląd: `tools/screenshot.sh [folder] [WxH] land_cyndra` (przylot; `AHEAD=3` = trzy sekundy później), `land_cyndra_<x>,<y>` (`COLD=7` = lawa ostygła, `LIGHT=1`, `BARE=1` = bez przycisków), `hub_map`, `CYNDRA=1 ... hub_24,6.5`.
- Brasa (Embari, kowalka) to model z `merchants.py`, jak kupcy.
- `nereth_sim.gd`: tak samo **jedyne miejsce z planem Nereth** i zasady morza (odpływ, przypływ, łodzie, muszle). Ziemia nie jest płaska: wysokość daje `height()`,
  a `make_nereth.py` ma jej wierną kopię. Obraz pyta o nią przez `EffectsView.terrain`, więc `to_3d()` kładzie wszystko na ziemi.
  Morze to `src/world/sea.gdshader` (głębokość w kolorze siatki). Po zmianie planu: `make_nereth.py` (ok. 25 s), `tests/test_nereth.gd`, `tests/test_nereth_scene.gd`.
- Podgląd: `land_nereth`, `land_nereth_<x>,<y>`, z `~1` na końcu = przypływ (`~0.5` = w połowie), wiele miejsc w jednym przebiegu: `land_nereth_6,15+10,9~1` (działa też w Cyndrze).
  Hub: `NERETH=1 ... hub_-22.6,3.2`, `OVER=nereth ... hub` = kolos stoi nad morzem. Nacrea (Nerai, latarniczka morska) to `nacrea_planes.py`.
- `Kit.put(..., sure=True)` w `town_kit.py`: płachty, które niczego nie zamykają (ziemia, żagiel), same mówią, gdzie mają wierzch. Bez tego bywają czarne.

## Miasto na kolosie

- `src/hub/`: `hub_sim.gd` to zasady chodzenia i **jedyne miejsce z planem miasta** (stałe między `# --- PLAN` a `# --- END OF PLAN`),
  `hub_view.gd` obraz, `hub_hud.gd` dotyk, `talk.gd` kwestie bohaterów (każdy bohater musi mieć co najmniej dwie). Scena: `src/ui/market.gd`.
- Plan czyta też `tools/blender/make_hub.py` (model `hub.glb`, ok. 15 s). Po zmianie planu zbuduj model od nowa i uruchom `tests/test_hub.gd`.
  Kolosa w menu robi `make_colossus.py`. Wspólne klocki: `town_kit.py` (domy, latarnie, skały, drzewa, poroże); materiały daje `src/world/stone_look.gd`.
- Sześć tarasów to miejsca na dzielnice królestw; taras ognia zabudowuje Brasa po pierwszej wizycie w Cyndrze, a taras wody Nacrea po wizycie w Nereth. Podgląd: `tools/screenshot.sh [folder] [WxH] hub`, `hub_<miejsce>` albo `hub_<x>,<y>` (`TOUCH=1` = z joystickiem, `QUALITY=0` = niska jakość grafiki).
- Kupcy (Fela, Igiełka, Plotka) to modele z `tools/blender/merchants.py`, rywale (`szprot`, `mruk`, `pyl`, `cesia`, `jagna`, `oktawia`, `trach`, `trach_brat`) z `rivals.py`.
  Podgląd jak u bohaterów: `HERO=fela ... model`, a przy arenie i w oknie rywali: `WHO=mruk,trach,pyl ... hub_9,1.5`, `WHO=mruk ... rivals`. `WAVE=1` = w połowie powitania.

## Targ

- `src/market/`: zasady to `trade.gd` (iskierki, stragan, stroje), `errands.gd` (zlecenia) i `rivals.gd` (rywale, gwiazdki);
  reszta to okna i `folk.gd` (kupcy i rywale: kto jak macha, bliźniaki to dwa modele). Wynik meczu rozlicza tylko `DuelMatch.settle()`.
- Nowy klucz w zapisie gry dodajemy w `prepare()` danej klasy, żeby stare zapisy działały (`Session._prepare()`).
  Po zmianie cen uruchom `tests/test_market.gd`.

## Aktualizacje

- Push na domyślną gałąź: CI testuje, buduje i publikuje wydanie `nightly`; gracze pobierają paczkę z menu.
- Paczka nie przenosi zmian w `project.godot`, `export_presets.cfg`, `src/core/updater.gd` ani wersji Godota.
  Przy takiej zmianie podbij `BASE_LEVEL` w `updater.gd`; gra poprosi wtedy o pełne pobranie. CI tego pilnuje.
- Nie zmieniaj `package/unique_name` ani `custom_user_dir_name`: gracze straciliby zapisy.

## Git

- Autor dał ogólną zgodę na wypychanie na `main` bez pytania (2026-12-31). Push na `main` publikuje grę,
  więc trafia tam tylko gotowa praca z zielonymi testami.
