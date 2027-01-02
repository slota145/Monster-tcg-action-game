# Bohaterowie: pasywki, kombinacje i rzadkości

Pasywki wszystkich bohaterów, karty unikalne, nowa trójka, druga i trzecia fala, Glimra oraz cała „Siódemka” (Tarkana, Sirrok, Ossandra, Benthra, Aurelin, Morvane, Mirello) i dwie damy z siódmej fali (Carmesine, Tidara) są w grze. Reszta to plan. „Ustalone” = decyzja autora. „Propozycja” = szczegóły do sprawdzenia w praniu.

## Ustalone

- **Każdy bohater ma własną, unikalną pasywkę.** Nie należy ona do żywiołu ani do kombinacji.
  Dzięki temu jest sens zbierać bohaterów i budować pod nich zestawy kart.
- **Kombinacja dwóch żywiołów ma nazwę i spójny charakter** (tabela niżej). Nazwy są zaakceptowane.
- **Karty dwużywiołowe** może nosić tylko bohater dwukolorowy, który ma oba te żywioły.
- **Karty unikalne** (pomysł autora): karta, która wygląda jak należąca do jednego bohatera, jest tylko jego.
  Ekspres i Burza za pobraniem są Fulmiego, Gwizdek i Wrzątek są Kettlo. Zwykłe karty, także dwużywiołowe,
  mają wyglądać neutralnie: sam żywioł, bez przedmiotów i części ciała konkretnego bohatera.
- **Rzadkości są 4:** zwykła, rzadka, epicka, legendarna. Im rzadszy bohater, tym ciekawsza pasywka.
- Podział bohaterów na rzadkości (tabela niżej).
- **Bohaterowie nie są infantylni, ale mają być różni** (decyzja autora). To power fantasy, nie gra dla dzieci. Nie znaczy to jednak,
  że każdy ma być groźny, ponury albo wkurzony: może być szalony, roześmiany, czarujący, próżny czy spokojny.
  Przykład autora: Jinx z LoL-a jest szalona i uśmiechnięta, a nie jest komiczna ani dziecinna (to wzór tonu, nie postaci do kopiowania).
  Odpada wygląd maskotki i postać, która jest samym żartem. Kolejni bohaterowie mają różnić się charakterem od poprzednich.
  Wyjątki są dozwolone, ale rzadkie; Basalda jest na skraju i na razie wystarczy.

## Kombinacje

| | Ziemia | Powietrze | Woda | Światło | Ciemność |
|---|---|---|---|---|---|
| **Ogień** | Lawa | Grom | Para | Słońce | Popiół |
| **Ziemia** | | Piach | Natura | Kryształ | Kość |
| **Powietrze** | | | Lód | Zorza | Koszmar |
| **Woda** | | | | Miraż | Głębina |
| **Światło** | | | | | Zmierzch |

- Kombinacja daje wygląd, klimat i wspólną pulę kart. Karty jednej kombinacji mają wspólną zasadę,
  np. Grom przeskakuje, Natura oplata (propozycja).
- Kombinacja nie jest nowym żywiołem: Grom to w przewagach dalej ogień i powietrze (propozycja).
- Neutralne karty dwużywiołowe powstają dopiero wtedy, gdy para ma drugiego bohatera (propozycja).
  Przy jednym byłyby w praktyce jego kartami unikalnymi.

## Pasywki a rzadkość

| Rzadkość | Jaka pasywka | Przykład |
|---|---|---|
| Zwykła | liczba z warunkiem | +15% obrażeń spowolnionym wrogom |
| Rzadka | nowy efekt | nadmiar leczenia zamienia się w tarczę |
| Epicka | zmienia styl gry | po uniku zostaje kopia, która powtarza następny czar |
| Legendarna | łamie zasadę gry | supermoc można rzucić dwa razy z rzędu |

Zasady (propozycja):

- Liczba zawsze zależy od tego, co robi gracz. Samo „+10% obrażeń” odpada.
- Pasywka pasuje do kilku kart, nie do jednej. W walce widać, że działa.
- Rzadszy znaczy ciekawszy, nie dużo silniejszy: zwykły ma trochę lepsze statystyki, legendarny jakąś wadę.
  Cel: legendarny wygrywa ze zwykłym najwyżej o kilka procent częściej niż połowę walk.
- Testy balansu sprawdzają różne zestawy kart, nie tylko startowe. `battle_ai.gd` musi umieć grać pasywką i przeciw niej.

## Karty unikalne

W grze (`owner` w `cards.gd`):

- Przychodzi razem z bohaterem. Nie ma jej na straganie, w dolinie ani w nagrodach. Na karcie widać, czyja jest.
- Obrazki: wspólny arkusz `art/arkusze/arkusz_unikalne.jpg` (prompt w `docs/NOWI_PROMPTY.md`).
- Zakładanie nie jest obowiązkowe. Nie jest silniejsza od innych kart, tylko lepiej pasuje do pasywki.
- Docelowo każdy bohater ma jedną unikalną umiejętność, a epicki i legendarny także unikalną supermoc.

Karty pierwszej szóstki (wszystkie są w grze):

| Bohater | Karta | Działanie |
|---|---|---|
| Ignik | Gorąca głowa | zostawia swoje ognisko: parzy wokół i samo strzela iskrami |
| Boldrum | Kamienny kumpel | mały głaz chodzi za nim (więc zawsze stoi „przy skale”) i skacze na wroga |
| Squalia | Wietrzna sfora | dwie bestie z wiatru gonią wroga i przeskakują skały, Squalia biegnie szybciej |
| Perlok | Wielkie szczypce | wodne szczypce łapią wroga i leczą |
| Lumoth | Do światła! | latarnia ze skrzydłami wabi wroga, a na koniec oślepia |
| Ashorn | Poroże z popiołu | płonące poroża wyrastają z ziemi w linii, ogłuszają i na chwilę zostają jako ściana; im mniej życia ma Ashorn, tym dalej sięgają |
| Ashorn | Las pamięta (supermoc) | spalony las zamyka wroga w kręgu, pali i się zaciska; wyrwać się można tylko unikiem i z oparzeniem; większy, jeśli Ashorn już raz wstał z popiołu |

## Kto jest kim

Podział na rzadkości i nowa trójka są ustalone. Nazwy i liczby pasywek pierwszej szóstki to propozycje, już w grze.

| Bohater | Żywioły | Rzadkość | Pasywka |
|---|---|---|---|
| Ignik | ogień | zwykła | Dolewanie oliwy: zwykły atak boli o 25% mocniej kogoś, kto się pali |
| Boldrum | ziemia | zwykła | Plecy z kamienia: przy skale obrywa o jedną czwartą słabiej |
| Squalia | powietrze | rzadka | Drugi wiatr: trafienie umiejętnością skraca czekanie na unik o 2 s |
| Perlok | woda | rzadka | Z górką: nadmiar leczenia zamienia się w tarczę |
| Lumoth | światło | rzadka | Dalekowidz: im dalej jest wróg, tym mocniej razi (do 15%) |
| Ashorn | ogień + ciemność (Popiół) | epicka | Jeszcze nie popiół: raz na walkę wstaje z resztką życia |
| **Velmo** | ciemność | rzadka | Kieszonkowiec (niżej) |
| **Fulmi** | ogień + powietrze (Grom) | epicka | Paczka pod drzwi (niżej) |
| **Kettlo** | ogień + woda (Para) | legendarna, pierwsza w grze | Zagotowało się! (niżej) |
| **Rootusk** | ziemia + woda (Natura) | zwykła | Z rozpędu (niżej) |
| **Umbrelle** | światło + ciemność (Zmierzch) | epicka | Cień ma swoje zdanie (niżej) |
| **Basalda** | ogień + ziemia (Lawa) | rzadka | Stygnie! (niżej) |
| **Rimvald** | woda + powietrze (Lód) | epicka | Zimna krew (niżej) |
| **Glimra** | światło + ziemia (Kryształ) | epicka | Rozszczepienie (niżej) |
| **Tarkana** | ogień + światło (Słońce) | rzadka | Brawa! („Siódemka”, niżej) |
| **Sirrok** | ziemia + powietrze (Piach) | zwykła | Rozsypka („Siódemka”, niżej) |
| **Ossandra** | ciemność + ziemia (Kość) | rzadka | Nic się nie marnuje („Siódemka”, niżej) |
| **Benthra** | woda + ciemność (Głębina) | zwykła | Ostatnia aria („Siódemka”, niżej) |
| **Aurelin** | powietrze + światło (Zorza) | epicka | Trzy barwy („Siódemka”, niżej) |
| **Morvane** | ciemność + powietrze (Koszmar) | epicka | Zły sen („Siódemka”, niżej) |
| **Mirello** | woda + światło (Miraż) | legendarna | Kradziona rola („Siódemka”, niżej) |
| **Carmesine** | ciemność | epicka | Rubinowe krople („Dwie damy”, niżej) |
| **Tidara** | woda | rzadka | Na fali („Dwie damy”, niżej) |

Liczby i opisy pasywek: `src/battle/passives.gd`, działanie w `battle_sim.gd`, obraz w `fx/hero_effects.gd`, testy w `tests/test_passives.gd`.

- Wybuch po trafieniu wroga stojącego w ogniu (dawny pomysł dla Ignika) czeka na rzadszego bohatera.
- Zwykli bohaterowie dwukolorowi (pierwszy: Rootusk) są po to, żeby karty dwużywiołowe nie były tylko dla rzadkich.
- Kolejność (propozycja): trójka nowych, druga fala (Natura, Zmierzch), trzecia (Lawa, Lód), Kryształ (Glimra) i „Siódemka” (niżej) już są w grze. Każda kombinacja ma swojego bohatera.

## Nowa trójka

Zaakceptowana przez autora. Już w grze. Obrazki: `docs/NOWI_PROMPTY.md`.

Spotyka się ich w dolinie, nie na targu (decyzja autora). Szczegóły to propozycja, do oceny w graniu (`src/land/strangers.gd`):

- Pojawiają się od trzeciej wyprawy, najwyżej jeden naraz. Im dłużej nikogo nie było, tym większa szansa.
- **Velmo** skrada się po ciemku i kradnie przynętę. Trzeba dać mu podejść i zaświecić z bliska, zwykle dwa, trzy razy.
- **Fulmi** pogubił trzy paczki. Od pierwszej biegnie czas (40 s); gdy masz wszystkie, przybiega i daje się zeskanować.
- **Kettlo** zostawia gorące ślady, najwyżej jeden na wyprawę. Pięć śladów prowadzi do niego (potem wystarczą trzy).
  Ma ponad dwa razy więcej zdrowia i walczy z całą drużyną po kolei, a jego rany zostają. Gdy wygra, przepadają dwa ślady.
- Ciotka Plotka podpowiada na targu, kogo szukać.

**Velmo** (`velmo`): Umbrin, handlarz sekretów w porcelanowej masce. Krąży blisko wroga i psuje mu plany.

- Pasywka „Kieszonkowiec”: trafienie umiejętnością kradnie sekundę. Wróg czeka na swoją o 1 s dłużej, Velmo o 1 s krócej.
- Umiejętność „To chyba Twoje?” (`to_chyba_twoje`): zegarek pod nogi wroga, wybucha tym mocniej, im więcej sekund ukradł.

**Fulmi** (`fulmi`): goniec, dziecko Embari i Averi, rozwozi pioruny. Ciągły ruch i ustawianie wroga na linii.

- Pasywka „Paczka pod drzwi”: po uniku zostaje iskrząca paczka (najwyżej dwie). Gdy Fulmi trafi umiejętnością,
  prąd biegnie z paczek do wroga i razi wszystko po drodze.
- Umiejętność „Ekspres” (`ekspres`): piorun przeskakuje przez paczki i może trafić zza skały.
- Supermoc „Burza za pobraniem” (`burza_za_pobraniem`): seria piorunów goni wroga, każda paczka dokłada jeden.

**Kettlo** (`kettlo`): poobijany czajnik z targu, który połknął echo; w środku siedzi olbrzym z pary.

- Pasywka „Zagotowało się!”: zadawane i otrzymywane ciosy podnoszą ciśnienie. Przy pełnym na 6 s wychodzi olbrzym
  z wielkimi pięściami, a wszystkie umiejętności są od razu gotowe. Jeden bohater, dwa ciała.
- Wada: czajnik jest kruchy i powolny, a olbrzyma łatwo trafić. Olbrzym ma być groźny, nie słodki.
- Umiejętność „Gwizdek” (`gwizdek`): chmura pary ukrywa Kettlo i parzy wroga.
- Supermoc „Wrzątek” (`wrzatek`): para zalewa arenę, a z niej spadają pięści.
- Rywal AI musi umieć uciekać przed olbrzymem i grać czajnikiem na przeczekanie.

Cztery powyższe karty są unikalne, więc mogą śmiało korzystać z paczek i ciśnienia. Bez nich też mają coś robić.

## Druga fala (zaakceptowana, w grze)

Obrazki: `docs/FALA2_PROMPTY.md`. Imiona sprawdzone tylko szybkim szukaniem.

**Rootusk** (`rootusk`): Natura (ziemia + woda), zwykła. Dzik z błota i korzeni, na grzbiecie ma trzciny i żabę. Dzika istota, bez rasy.
Pierwszy zwykły bohater dwukolorowy. Taran: dużo zdrowia, walczy z bliska, źle mu się stoi w miejscu.

- Pasywka „Z rozpędu”: im dłużej biegnie bez przerwy, tym mocniej boli następny cios (do 30%). Cios zużywa rozpęd.
- Umiejętność „Zaorane” (`zaorane`): szarża ryje bruzdę, z której po chwili wyrastają korzenie. Kogo złapią, ten nie może chodzić, ale może atakować.
- W dolinie mieszka na stałe. Kto za długo świeci, na tego szarżuje. Trzeba odskoczyć tak, żeby wpadł na drzewo, i skanować, gdy kręci mu się w głowie.

**Umbrelle** (`umbrelle`): Zmierzch (światło + ciemność), epicka. Córka Lumeni i Umbrin: dla jednych za ciemna, dla drugich świeci w zasadzkach.
Nosi wielki parasol (okrągła sylwetka z góry), a jej cień ma własne zdanie. Średni dystans, atak z dwóch stron.

- Pasywka „Cień ma swoje zdanie”: cień zostaje tam, gdzie ostatnio użyła umiejętności, i powtarza następną słabiej (ok. 40%). Potem przeskakuje w nowe miejsce.
- Umiejętność „Zamiana” (`zamiana`): zamienia się miejscami z cieniem; u niej błyska światło, u cienia wybucha ciemność.
- Supermoc „Ani dzień, ani noc” (`ani_dzien_ani_noc`): wielki krąg dzieli się na pół. Najpierw uderza dzień, potem noc, więc trzeba w porę przejść przez granicę.
- W dolinie tylko przechodzi (`strangers.gd`). Skan działa, gdy w świetle stoją naraz ona i jej cień.

## Trzecia fala (zaakceptowana, w grze)

Obrazki: `docs/FALA3_PROMPTY.md`. Imiona sprawdzone tylko szybkim szukaniem.

**Basalda** (`basalda`): Lawa (ogień + ziemia), rzadka. Babcia z rasy Gorrun, kucharka. Jej zupa to lawa, a kocioł nosi na plecach.
Średni dystans, powolna i twarda. Przebudowuje arenę: z ognia robi skały, a ze skał z powrotem ogień.

- Pasywka „Stygnie!”: gdy gaśnie jej płonąca ziemia, zostaje po niej mała skała (najwyżej dwie naraz). Działa z każdą kartą, która zostawia ogień.
- Umiejętność „Dokładka” (`dokladka`): chlust lawy z chochli przed siebie, zostaje kałuża. Skała, której dotknie, topi się i też chlapie dookoła.
- W dolinie przechodzi (`strangers.gd`), bo ras się nie skanuje jak dzikich zwierząt: pozwala w zamian za pomoc. Gotuje, a ogień jej przygasa.
  Trzeba podgrzewać kocioł latarnią i utrzymać temperaturę w zielonym polu. Za mocno: kipi, lawa chlapie i zaczynamy od nowa.

**Rimvald** (`rimvald`): Lód (woda + powietrze), epicki. Nerai, kapitan statku, który sto lat temu zamarzł na morzu. Z lodu wyszedł tylko on.
Ramię i kolce na barku ma z lodu, walczy glewią z masztu. Z bliska i na średni dystans: kontruje i wybiera chwilę. Propozycja po odrzuceniu zaspanego yeti.

- Pasywka „Zimna krew”: połowa każdego ciosu zamarza w jego zbroi i boli dopiero po 4 s. Jeśli zdąży trafić umiejętnością,
  lód pęka, odłamki lecą we wroga, a ten ból przepada. Kolce na barku rosną, więc widać, ile się zebrało. Jeden cios ma limit.
- Umiejętność „Cienki lód” (`cienki_lod`): uderza glewią w ziemię i biegnie od niej droga z lodu. Wróg na niej nie umie zahamować ani skręcić.
- Supermoc „Zero absolutne” (`zero_absolutne`): fala mrozu zatrzymuje pociski w powietrzu i spowalnia wroga, im dłużej w niej stoi, tym mocniej.
  Po chwili jedno cięcie roztrzaskuje wszystko, a zamrożone pociski lecą do rywala.
- W dolinie przechodzi (`strangers.gd`) i idzie przez staw, a woda zamarza mu pod stopami. Trzeba wejść za nim na cienki lód.
  Latarnia go topi, więc świecisz krótko i zmieniasz krę, zanim pęknie. Szybki bieg też łamie lód.

Ryzyka do sprawdzenia: skały Basaldy nie mogą zamknąć nikogo w pułapce ani zasłonić połowy areny; Rimvald nie może być nieśmiertelny
(AI musi umieć odczekać, aż zamrożone rany zabolą); ślizgawka ma być krótka, bo utrata sterowania szybko irytuje.

## Kryształ: Glimra (w grze)

Obrazki: `docs/KRYSZTAL_PROMPTY.md`. Imię sprawdzone tylko szybkim szukaniem. Szczegóły niżej do oceny w graniu.

**Glimra** (`glimra`): Kryształ (światło + ziemia), epicka. Pół Gorrun, pół Lumeni. Kradnie najpiękniejsze kryształy świata, żeby je rozbić,
bo kocha ten jeden błysk, gdy pękają. Roześmiana i zachwycona, nigdy komiczna ani zła. Jej szaleństwo to zachwyt, nie chaos:
bez warkoczy, broni palnej i bomb, żeby nie przypominała Jinx. Na plecach ma wachlarz ze skradzionych kryształów (sylwetka z góry).
Daleki i średni dystans, krucha, gra „w bilard”.

- Pasywka „Rozszczepienie”: trafienie umiejętnością zostawia na arenie kryształ (najwyżej trzy, po kilku sekundach gasną).
  Zwykły atak lub promień, który przez niego przeleci, rozszczepia się na trzy (inne umiejętności nie, żeby nie było za mocno). Boczne lekko skręcają do wroga, żeby dało się tym trafiać na telefonie.
  Każdy z trzech jest słabszy, a jeden strzał rozszczepia się tylko raz.
- Umiejętność „Błyskotka” (`blyskotka`): rzuca wielki kryształ tam, gdzie celujesz. Uderza, błyska i zostaje. Strzał przez niego rozszczepia się na pięć.
- Supermoc „Arcydzieło” (`arcydzielo`): z nieba spada olbrzymi kryształ, a światło biegnie od niego przez wszystkie jej kryształy i tnie arenę.
  Na koniec wszystko pęka naraz. Im więcej kryształów stało, tym więcej promieni (zawsze co najmniej trzy).
- W dolinie przechodzi (`strangers.gd`). Zwykłe światło ją nudzi, chce barwnego. W pobliżu stoją trzy kryształy: dotknięty obraca się,
  a latarnia, która w niego świeci, puszcza promień dalej. Trzeba poprowadzić światło od kryształu do kryształu aż do niej.

Ryzyka do sprawdzenia: trzy promienie w jednego wroga z bliska nie mogą boleć trzy razy mocniej; dużo promieni nie może zasłonić ostrzeżeń na ziemi;
AI musi umieć strzelać przez kryształ i schodzić z linii; rywal musi mieć na nią sposób (np. podejść blisko); zagadka w dolinie ma być krótka i czytelna na telefonie.

## Siódemka: po jednym bohaterze na kombinację (cała w grze)

Cel autora: każda kombinacja żywiołów ma bohatera. Postacie i pasywki są zaakceptowane, karty i liczby to propozycje.
Wchodzą w trzech falach, żeby było wiadomo, która pasywka psuje balans. Imiona sprawdzone tylko szybkim szukaniem
(„Tarkana” brzmi trochę jak rasa Tarkatan z Mortal Kombat).

| Fala | Bohater | Kombinacja | Rzadkość | Pasywka |
|---|---|---|---|---|
| 1 | **Tarkana** | ogień + światło (Słońce) | rzadka | Brawa!: trzy trafienia z rzędu (serię przerywa dopiero oberwanie umiejętnością; zwykłe ciosy przerywały ją za często) i wokół niej wybucha słońce, które rani i oślepia |
| 1 | **Sirrok** | ziemia + powietrze (Piach) | zwykła | Rozsypka: po uniku przez 1,5 s obrywa o 30% słabiej |
| 1 | **Ossandra** | ziemia + ciemność (Kość) | rzadka | Nic się nie marnuje: chybiona umiejętność zostawia kość; następne trafienie ściąga wszystkie kości do niej, przez wroga |
| 2 | **Benthra** | woda + ciemność (Głębina) | zwykła | Ostatnia aria: wróg poniżej 40% życia obrywa o 20% mocniej |
| 2 | **Aurelin** | powietrze + światło (Zorza) | epicka | Trzy barwy: kolejne umiejętności mają inny kolor: zielona leczy, niebieska spowalnia, fioletowa mocniej boli |
| 2 | **Morvane** | powietrze + ciemność (Koszmar) | epicka | Zły sen: jego bliskość budzi strach; gdy jest pełny, trafienie na chwilę zmusza wroga do ucieczki |
| 3 | **Mirello** | woda + światło (Miraż) | legendarna | Kradziona rola: dodatkowy przycisk z ostatnią umiejętnością wroga |

Charaktery: Tarkana to głośna, radosna mistrzyni areny. Sirrok to olbrzymi, leniwy i majestatyczny wąż z piaskowca (bez rasy). Ossandra to elegancka tancerka
w zbroi z kości kolosów. Benthra to syrena z dna i diwa operowa. Aurelin to spokojny malarz nieba, perfekcjonista. Morvane to cichy, skrzydlaty potwór z ptasią czaszką.
Mirello to próżny aktor z płynnego lustra.

W dolinie (pierwsza fala): Tarkana chce sparingu: błyśnij jej latarnią w oczy tuż przed ciosem, trzy razy z rzędu. Sirrok sunie pod piaskiem z miejsca na miejsce:
biegnij za śladem i świeć, kiedy się wygrzewa. Ossandra prosi do tańca: siedem kroków po zapalających się kręgach.

W dolinie (druga fala): Benthra śpiewa w stawie: odpowiedz światłem tak samo długim jak jej nuta, cztery razy. Aurelin prosi o kolor: przejdź przez właściwą
zasłonę zorzy i oświetl go zabarwioną latarnią, trzy razy. Morvane skrada się w ciemności: latarnia sama go nie znajdzie, trzeba odwrócić się do jego oczu i świecić, zanim podejdzie.

W dolinie (trzecia fala): Mirello gra w trzy lustra. Kłania się, a potem zamienia miejscami z dwoma odbiciami (trzy, cztery i pięć zamian, coraz szybciej).
Poświeć na prawdziwego. Trzy trafienia i karta jest Twoja, a każde pudło cofa o jedno.

Karty unikalne pierwszej fali (obrazki: `docs/FALA4_PROMPTY.md`):

- Tarkana, „Pokaż, co potrafisz!” (`pokaz_co_potrafisz`): na chwilę rozkłada ręce i czeka na cios. Oberwie słabiej i nie traci serii, a potem oddaje
  słoneczną pięścią, tym mocniej, im mocniejszy był cios. Gdy nikt nie uderzy, pięść jest słaba.
- Sirrok, „Lotne piaski” (`lotne_piaski`): nurkuje pod ziemię i wynurza się tam, gdzie celujesz. Zostaje lej, który ściąga do środka. Ślad na piachu zdradza, dokąd płynie.
- Ossandra, „Ostatni taniec” (`ostatni_taniec`): łańcuch kręgów wiąże ją z wrogiem na kilka sekund. Żadne nie odejdzie dalej niż na długość łańcucha; unik wroga go zrywa.

Karty unikalne drugiej fali (obrazki: `docs/FALA5_PROMPTY.md`). Aurelin i Morvane są epiccy, więc mają też własną supermoc:

- Benthra, „Wysokie C” (`wysokie_c`): trzyma nutę tak długo, jak trzymasz przycisk. Im dłużej, tym szerszy i mocniejszy krąg, ale w tym czasie ledwo się rusza, a mocny cios jej przerywa.
- Aurelin, „Pociągnięcie pędzla” (`pociagniecie_pedzla`): maluje smugę w kolorze, który teraz ma. Zielona leczy, gdy po niej idziesz, niebieska spowalnia wroga, fioletowa go rani.
- Aurelin, „Wernisaż” (`wernisaz`, supermoc): zorza opada na arenę trzema pasami, każdy w innym kolorze i z innym skutkiem, a na koniec wszystkie wybuchają.
- Morvane, „Szpony snu” (`szpony_snu`): znika i wychodzi z dymu za plecami wroga. Gdy wróg patrzy w jego stronę, boli słabiej.
- Morvane, „Najdłuższa noc” (`najdluzsza_noc`, supermoc): arena ciemnieje, a wróg widzi tylko kawałek wokół siebie. Morvane uderza z mroku trzy razy, a przed każdym ciosem błyskają jego oczy.

Trzecia fala, Mirello (w grze, obrazki: `docs/FALA6_PROMPTY.md`):

- Kradziona rola (pasywka): przycisk pojawia się dopiero, gdy jest co zagrać. Rola działa raz, a nowa umiejętność wroga ją podmienia. Supermocy nie kradnie, bo sama rola wygrywałaby walki. Rola ma 60% siły oryginału.
- „Dubler” (`dubler`): zostawia lustrzanego sobowtóra, który wygląda i atakuje jak on, tylko słabiej. Kto go rozbije, oberwie odłamkami.
- „Bis!” (`bis`, supermoc): trzy lustra wokół wroga grają naraz ostatnią skradzioną rolę. Gdy Mirello nic nie ukradł, lustra strzelają zwykłym światłem, słabiej.
  Gdy rola to zryw, skok albo tarcza, z lustra wychodzi jej odbicie (pocisk, wybuch, światło), a tarczę Mirello zakłada sam.

Ryzyka: Morvane odbiera sterowanie najwyżej na sekundę i nie kilka razy z rzędu; kolory Aurelina muszą być widoczne na przyciskach; Sirrok potrzebuje animacji pełzania;
Mirello musi działać z każdą kartą w grze, także unikalną: każda nowa umiejętność przechodzi przez `_every_role()` w `tests/test_passives.gd`.

## Rasy

Ustalone:

- Sześć cywilizowanych ras, po jednej na podstawowy żywioł. Nie każdy bohater z nich pochodzi.
- Rasy same dają graczowi swoje echo (przysługa, pojedynek, przyjaźń). Skanuje się tylko dzikie istoty.
- Rasa to wygląd, kultura i fabuła, bez bonusów w walce. Zwykle pasuje do żywiołu, ale są wyjątki.
- Rasę widać po sylwetce z góry (głowa i barki). Rasy wchodzą po kolei, razem z bohaterami.
- **Nazwy ras i bohaterów mają być międzynarodowe**: bez polskich liter, łatwe do wymówienia, takie same w każdym języku.
  Obecni bohaterowie już je mają. `id` w kodzie zostały stare, inaczej zepsułyby się zapisy.
  Przed prawdziwym wydaniem trzeba dokładnie sprawdzić, czy nazwy nie są zajęte (na razie tylko szybkie szukanie).
- Nazwy ras są zaakceptowane (tabela).

| Żywioł | Rasa | Wygląd | Charakter |
|---|---|---|---|
| Ogień | **Embari** | grafitowa skóra z żarzącymi się pęknięciami, włosy jak żar | kowale i pirotechnicy, wybuchowi |
| Ziemia | **Gorrun** | krępi, mech i kamyki na barkach | budowniczowie, pamiętają każdą urazę |
| Powietrze | **Averi** | pióra zamiast włosów, smukli | posłańcy i plotkarze |
| Woda | **Nerai** | płetwy zamiast uszu, muszle, perły | żeglarze i poławiacze |
| Światło | **Lumeni** | czułki i świecące znaki na skórze | uczeni, trochę przemądrzali |
| Ciemność | **Umbrin** | wielkie oczy, maski, długie płaszcze | handlarze sekretów, mili, tylko nikt im nie wierzy |

Velmo to Umbrin, Fulmi to dziecko Embari i Averi, Kettlo nie należy do żadnej rasy.

## Dwie damy: Carmesine i Tidara (w grze)

Dwie bohaterki jednego żywiołu, wybrane przez autora. Obrazki: `docs/FALA7_PROMPTY.md`. Fan service jak w LoL-u: urok, styl i eleganckie stroje, bez erotyki.

Carmesine: wampirza arystokratka, która nudzi się od trzystu lat.
- Rubinowe krople (pasywka): trafienie umiejętnością wybija z wroga kroplę życia. Carmesine ją zbiera i się leczy, a wróg może ją wcześniej rozdeptać. Najwyżej trzy naraz.
- „Rubinowe nietoperze” (`rubinowe_nietoperze`): sześć nietoperzy leci dwoma łukami i spotyka się tam, gdzie celujesz. Każdy, który ugryzie, wraca ze zdrowiem. Odległość ma znaczenie: za blisko lub za daleko trafi tylko część.
- „Czerwony księżyc” (`czerwony_ksiezyc`, supermoc): wybuch, a potem przez 7 s każdy cios daje kroplę i wszystkie same lecą do niej.
- W dolinie: zaprasza na kolację po ciemku. Trzeba zgasić latarnię, wejść w lukę między krążącymi nietoperzami i przy niej zostać. Trzy dania, każde przy innym stole. Jedyna, którą światło przegania.

Tidara: roześmiana Nerai, która pływa na Brumbo, stworze z płetwami manty i uśmiechem rekina.
- Na fali (pasywka): unik zostawia na ziemi falę. Tidara płynie po niej o 35% szybciej, a wroga prąd znosi w tę samą stronę. Najwyżej dwie fale.
- „Łap mnie!” (`lap_mnie`): wyskakuje w górę (nikt jej nie dosięgnie, ale też nie atakuje), Brumbo taranuje sam, zawraca, trafia drugi raz i ją łapie.
- Supermoc to zwykła Wielka Fala, bo Tidara jest rzadka, a nie epicka.
- W dolinie: wyścig. Kto trzyma się fali za Brumbo, płynie tak szybko jak on.

## Następna fala: po cztery podstawowe postacie na żywioł (decyzja autora, 2027-01-02)

Zaczynamy **dopiero, gdy będą gotowe wszystkie królestwa**. Cel: każda kraina ma mieć własnych mieszkańców i więcej życia.

| Żywioł | Są już | Dojdzie |
|---|---|---|
| Ogień | Ignik | 3 |
| Ziemia | Boldrum | 3 |
| Powietrze | Squalia | 3 |
| Światło | Lumoth | 3 |
| Woda | Perlok, Tidara | 2 |
| Ciemność | Velmo, Carmesine | 2 |

Razem 16 bohaterów jednego żywiołu. Propozycje do tej fali:

- Dużo zwykłych i rzadkich: dziś wśród 23 bohaterów jest więcej epickich niż zwykłych, a krainy potrzebują kogoś, kogo spotyka się często.
- Każdy mieszka w królestwie swojego żywiołu, pasuje do jego zasady (na przykład ktoś z wody, kogo można złapać tylko w czasie odpływu) i wymaga innego podejścia.
- Robimy je falami po trzy lub cztery postacie, z różnych żywiołów, żeby każda była dopracowana i żeby charaktery się nie powtarzały.
