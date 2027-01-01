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
| Iskrak | ogień | zwykła | do wymyślenia: liczba z warunkiem |
| Głazomir | ziemia | zwykła | obrywa słabiej, gdy stoi przy skale |
| Szkwalia | powietrze | rzadka | unik po trafieniu umiejętnością odnawia się dużo szybciej |
| Perłosz | woda | rzadka | nadmiar leczenia zamienia się w tarczę |
| Świtka | światło | rzadka | im dalej jest wróg, tym mocniej razi |
| Zgliszcz | ogień + ciemność (Popiół) | epicka | raz na walkę wstaje z popiołów z resztką życia |
| nowy | ziemia + woda (Natura) | rzadka | do wymyślenia |
| nowy | ogień + powietrze (Grom) | epicka | do wymyślenia |
| nowy | światło + ciemność (Zmierzch) | legendarna, pierwsza w grze | do wymyślenia |

- Wybuch po trafieniu wroga stojącego w ogniu (dawny pomysł dla Iskraka) czeka na rzadszego bohatera.
- Później przydadzą się też zwykli bohaterowie dwukolorowi, żeby karty dwużywiołowe nie były tylko dla rzadkich.
- Kolejność (propozycja): najpierw trójka nowych i pasywki obecnej szóstki, w drugiej fali Lawa, Lód i Kryształ.

## Rasy (pomysł autora, w trakcie rozmowy)

Sześć cywilizowanych ras powiązanych z podstawowymi żywiołami. Nie każdy bohater z nich pochodzi.
Mają dać „ludzi” w różnych odmianach i uspójnić świat. Nazwy, wygląd i zasady: jeszcze nieustalone.
