# Bohaterowie: pasywki, kombinacje i rzadkości

Plan, jeszcze niewdrożony w grze. „Ustalone” = decyzja autora. „Propozycja” = szczegóły do sprawdzenia w praniu.

## Ustalone

- **Każdy bohater ma własną, unikalną pasywkę.** Nie należy ona do żywiołu ani do kombinacji.
  Dzięki temu jest sens zbierać bohaterów i budować pod nich zestawy kart.
- **Kombinacja dwóch żywiołów ma nazwę i spójny charakter** (tabela niżej). Nazwy są zaakceptowane.
- **Karty dwużywiołowe** może nosić tylko bohater dwukolorowy, który ma oba te żywioły.
- **Rzadkości są 4:** zwykła, rzadka, epicka, legendarna. Im rzadszy bohater, tym ciekawsza pasywka.
- Podział bohaterów na rzadkości (tabela niżej).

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
- Nowy bohater dwukolorowy przynosi co najmniej jedną umiejętność i jedną supermoc swojej pary,
  a kolejny bohater tej samej pary następną kartę (propozycja).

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

## Kto jest kim

Podział na rzadkości jest ustalony, pasywki to propozycje.

| Bohater | Żywioły | Rzadkość | Pasywka |
|---|---|---|---|
| Ignik | ogień | zwykła | do wymyślenia: liczba z warunkiem |
| Boldrum | ziemia | zwykła | obrywa słabiej, gdy stoi przy skale |
| Squalia | powietrze | rzadka | unik po trafieniu umiejętnością odnawia się dużo szybciej |
| Perlok | woda | rzadka | nadmiar leczenia zamienia się w tarczę |
| Lumoth | światło | rzadka | im dalej jest wróg, tym mocniej razi |
| Ashorn | ogień + ciemność (Popiół) | epicka | raz na walkę wstaje z popiołów z resztką życia |
| nowy | ziemia + woda (Natura) | rzadka | do wymyślenia |
| nowy | ogień + powietrze (Grom) | epicka | do wymyślenia |
| nowy | światło + ciemność (Zmierzch) | legendarna, pierwsza w grze | do wymyślenia |

- Wybuch po trafieniu wroga stojącego w ogniu (dawny pomysł dla Ignika) czeka na rzadszego bohatera.
- Później przydadzą się też zwykli bohaterowie dwukolorowi, żeby karty dwużywiołowe nie były tylko dla rzadkich.
- Kolejność (propozycja): najpierw trójka nowych i pasywki obecnej szóstki, w drugiej fali Lawa, Lód i Kryształ.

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

Nowa trójka: Grom to dziecko Embari i Averi (goniec, który rozwozi pioruny), Natura to dzika istota,
Zmierzch to dziecko Lumeni i Umbrin, niechciane przez żadną stronę.
