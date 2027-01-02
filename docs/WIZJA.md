# Echa Kolosa (tytuł roboczy)

Status: autor zaakceptował kierunek i pierwszy etap prac. „Ustalone” = decyzja autora.
„Propozycja” = szczegóły do sprawdzenia w praniu.

## Gra w jednym zdaniu

Mieszkasz na grzbiecie wędrującego olbrzyma, magiczną latarnią łapiesz echa istot
z mijanych krain, a potem zmieniasz się w nie w widowiskowych walkach jak z anime.

To oryginalna gra: własny świat, nazwy, postacie, wygląd kart, interfejs i muzyka.
Cudze gry i seriale są tylko ogólną inspiracją; niczego z nich nie kopiujemy.

## Ustalone

- Godot 4.7.2 i Blender; telefon (Android) i PC. Tylko singleplayer.
- Stylizowane low-poly 3D. Obrazki kart z Gemini, z pełnych promptów.
- Menu i aktualizacje działające jak w NewHaven.
- Hub: nocny targ na grzbiecie olbrzyma.
- Walka zręcznościowa na arenie 3D z ukośną kamerą od góry. W 1v1 kamera jest blisko, w 3v3 się oddala.
- Gracz zmienia się w bohatera z karty. Bohaterowie: humanoidy, zwierzęta, potwory.
- Tryby 1v1, 2v2, 3v3: sojusznicy i rywale to inni „gracze” sterowani przez AI.
- Mecz: 3 bohaterów, do 2 wygranych, każdy bohater walczy najwyżej raz.
- Atak podstawowy i 3-4 umiejętności; umiejętności są kartami dobieranymi do żywiołu.
- Żywioły: ogień, woda, ziemia, powietrze, światło, ciemność. Karty mogą mieć 2, wyjątkowo 3.
- Bardzo rzadkie umiejętności mają dawać prawdziwe poczucie mocy.
- Skan nie ma jakości. Ponowne skany rozwijają kartę.
- Ramki kart: wspólny kształt, a każdy żywioł ma własny materiał i ozdoby (`docs/RAMKI_PROMPTY.md`).
- Każdy bohater ma własną, unikalną pasywkę, a kombinacje dwóch żywiołów mają nazwy i własne karty (`docs/BOHATEROWIE.md`).
- Na później: niektórzy bohaterowie mają unikalną kartę umiejętności lub broni.
- Kolejność: grafiki kart, ładne modele obecnych bohaterów, potem nowi bohaterowie.
- Zestaw bohatera: broń, 3 umiejętności i 1 supermoc. **Bez pojazdów**: dublowałyby umiejętności.

## Nowy świat

Plan zaakceptowany przez autora (2027-01-02). Nowi bohaterowie na razie czekają. Prompty: `docs/SWIAT_PROMPTY.md`.

Ustalone:

- **Sześć osobnych królestw**, po jednym na żywioł, zamiast jednego wielkiego świata: duży świat byłby pusty i za ciężki na telefon.
  Każde jest otwarte, kilka razy większe od Doliny Szeptów, ma własny wygląd, sekrety, mieszkańców i jedną własną zasadę.
- W królestwie łatwiej spotkać bohaterów jego żywiołu. Dwukolorowi pojawiają się w obu swoich królestwach, najczęściej na pograniczu.
- Kolos łączy krainy: gracz wybiera kierunek na mapie, a kolos tam idzie.
- **Nowy, większy i ładniejszy kolos**, a na jego grzbiecie większy hub, po którym się chodzi. Zostają szybkie przyciski do kart i areny.
- **Nowa postać gracza do wyboru: kobieta albo mężczyzna.** Ta sama latarnia i te same stroje od Igiełki.
- Złapani bohaterowie mieszkają na kolosie.
- Każde odkryte królestwo dokłada kolosowi dzielnicę w swoim stylu.
- Każde królestwo ma władcę: wielkiego bossa z własnymi zasadami i kartą, której nie da się kupić.
- Fabuła: dokąd idzie kolos i czyje echa zbiera gracz.

Kolejność:

1. Postać gracza (gotowe: latarniczka i latarnik, do wyboru przy nowej grze i u Mistrza Igiełki).
2. Kolos i hub do chodzenia (gotowe, razem z modelami rywali; prompty: `docs/RYWALE_PROMPTY.md`).
3. Jedno królestwo na próbę, dopracowane do końca: Cyndra (gotowa; autor sprawdza na telefonie rozmiar i płynność).
   Jest w niej siedem dzwonów, które studzą lawę, gorąca para do przelotów, kowalka Brasa i trzy stare paleniska do zapalenia.
   Pierwsza wizyta stawia kuźnię na tarasie ognia na kolosie, a trzy paleniska dają płomień „Żar Cyndry”, którego nie da się kupić.
4. Pozostałe pięć, po jednym. Nereth (woda) jest gotowa: dziesięć wielkich muszli, które zawracają morze, pięć łodzi bez załogi,
   latarniczka morska Nacrea, trzy stare perły (płomień „Perła Nereth”) i dom z fontanną na tarasie wody. Zostały: Gorrmar, Avelia, Solmira, Noxmere.
5. Nowi bohaterowie jednego żywiołu, żeby krainy miały więcej życia (decyzja autora, 2027-01-02): po trzech na żywioł, a po dwóch z wody i ciemności.
   Ma wyjść po cztery podstawowe postacie na żywioł. Zaczynamy dopiero, gdy będą gotowe wszystkie królestwa. Szczegóły: `docs/BOHATEROWIE.md`.
6. Władcy i fabuła, a potem 2v2 i 3v3.

Propozycja (do sprawdzenia; nazwy trzeba jeszcze sprawdzić, czy nie są zajęte):

| Żywioł | Królestwo | Mieszkańcy | Zasada |
|---|---|---|---|
| Ogień | Cyndra | Embari | Lawa oddycha: co jakiś czas stygnie i otwiera przejścia, a potem znów płynie. |
| Woda | Nereth | Nerai | Przypływ i odpływ: woda na zmianę odsłania i zalewa ścieżki. |
| Ziemia | Gorrmar | Gorrun | Budzące się głazy: światło latarni budzi kamienne olbrzymy, a one przesuwają się i robią przejście. |
| Powietrze | Avelia | Averi | Prądy powietrza niosą Cię z wyspy na wyspę. |
| Światło | Solmira | Lumeni | Zwierciadła: promień latarni odbija się od luster i otwiera bramy. |
| Ciemność | Noxmere | Umbrin | Widać tylko to, co oświetlisz: część ścieżek i mostów istnieje jedynie w świetle latarni. |

- Pierwsze królestwo to Cyndra. Dolina Szeptów zostaje jako neutralna kraina na początek gry.
- Kupcy dostają nowe modele i rasy: Fela to Gorrun, Mistrz Igiełka to Lumeni, a Ciotka Plotka to Averi.

## Pętla gry

Targ -> wyprawa do krainy -> skan -> nowa lub mocniejsza karta -> pojedynek
-> nagrody i sojusznicy -> olbrzym rusza do kolejnej krainy.

## Walka (propozycja)

- Sterowanie: ruch, atak podstawowy, unik, 3 umiejętności, 1 supermoc.
  - Telefon: lewy kciuk rusza, prawy celuje. Przeciągnięcie umiejętności celuje ręcznie, dotknięcie celuje samo.
  - PC: WASD, celowanie myszą, umiejętności pod klawiszami.
- Areny są małe (1-1,5 ekranu), z osłonami i krzakami. Bez linii, wież i minionów.
- Widowiskowość mimo widoku z góry: zbliżenie przy przemianie, najazd kamery przy supermocy,
  odrzuty, drżenie ekranu i niszczone otoczenie.
- Runda trwa około 60-90 sekund. Po upływie czasu wygrywa strona z większym procentem zdrowia.
- W 2v2 i 3v3 każdy uczestnik ma własną trójkę bohaterów. Rundę wygrywa drużyna, która zostanie na arenie.
- Przed rundą obie strony wybierają bohatera w ciemno, znając arenę.
- Umiejętności mają czas odnowienia. Supermoc ładuje się zadawaniem i przyjmowaniem obrażeń.
- Supermoc: krótka scenka, zmiana otoczenia i wielki efekt. Atak jest zapowiadany i można go uniknąć.
  Scenkę można pominąć.
- Broń: jeden slot, zmienia atak podstawowy.

### Żywioły

- Woda > ogień > powietrze > ziemia > woda. Światło i ciemność są mocne przeciw sobie nawzajem.
- Przewaga: +12% obrażeń. Słabszy żywioł: -8%. Światło i ciemność: +12% w obie strony.
  (Pierwotne +25% / -20% dawało w pojedynkach AI aż 98% wygranych, czyli żywioł decydował za gracza.)
- Bohater używa umiejętności wszystkich swoich żywiołów oraz neutralnych. Karta dwużywiołowa wymaga obu żywiołów.
- Przy kilku żywiołach celu mnożniki się mnożą.
- Arena wzmacnia swój żywioł o 10%. Jest 7 aren: po jednej na żywioł i neutralny Plac Latarni.

### Karty

- Rodzaje: bohater, umiejętność, supermoc, broń.
- Rzadkości: zwykła, rzadka, epicka, legendarna. Podział bohaterów: `docs/BOHATEROWIE.md`.

## Wyprawy i latarnia (propozycja)

- Gracz podkrada się, wabi albo uspokaja istotę, a potem utrzymuje na niej światło latarni.
  Każdy gatunek wymaga innego podejścia.
- Pierwszy skan daje kartę i zestaw bohatera. Kolejne dają poziomy: 2, 3, 4 i 5 po 3, 6, 10 i 15 skanach.
  Poziom to +2% zdrowia i +1,25% mocy oraz jeden płomyk krążący wokół bohatera (na 5. także złoty krąg).
  Rywale mają poziomy dopiero w ostatnich etapach (niżej).
- Latarnia jest magiczna: pełna daje 12 s światła, a zgaszona ładuje się sama, coraz szybciej (od zera do pełna ok. 5 s).
  Wyczerpana do zera zapala się znów od 1/4. Dwie stare latarnie ładują ją od razu i po 40 s palą się ponownie.
  Oleju nie ma (decyzja autorska: frustrował). Wyprawę kończy gracz albo brak istot do złapania.
- Sposoby: Ignik bawi się w berka, Squalia słucha i lubi przynętę, Boldrum śpi, Perlok boi się długiego
  światła, Lumoth leci do latarni, Ashorn żąda pojedynku.
- Na wyprawie są 4 istoty, najwyżej 2 nowe.
- Rozumne istoty mogą zażądać przysługi lub pojedynku, zanim zgodzą się na skan.

## Targ (propozycja)

- Waluta: iskierki. Za skan 10, za wygrany mecz 40/60/90, za remis 25, za przegrany 15, za poddany nic. Do tego zlecenia i gwiazdki.
- Fela sprzedaje 3 karty (bez bohaterów: ci są tylko do skanowania), nowe po każdej wyprawie i każdym meczu.
- Mistrz Igiełka ma płaszcze i płomienie latarni. To sam wygląd, bez mocy.
- Ciotka Plotka daje 3 zlecenia naraz, bez limitu czasu. Niewygodne można od razu zamienić.
- Siedmioro rywali: każdy ma stałą trójkę bohaterów i 4 etapy (łatwy, normalny, trudny, trudny z bohaterami na poziomie 4).
  Pierwsza wygrana w etapie daje gwiazdkę. Mistrzyni Oktawia czeka na tych, którzy pokonali wszystkich pozostałych.
- Arena zostaje na szybki mecz z kimś przypadkowym i trening.

## Pierwsza grywalna wersja (propozycja)

Mały targ, 1 kraina, 1 arena, 1v1, 8 bohaterów na 2 szkieletach (humanoid i czworonóg),
około 20 umiejętności, 2 supermoce, 3 bronie i 4 rywali.

## Kolejność prac (propozycja)

1. Szkielet projektu: menu, zapis, aktualizacje, kompilacje na Androida i PC (**zrobione**).
2. Prototyp 1v1 na prostych bryłach (**zrobione**, autor sprawdził na swoim urządzeniu).
3. Jedna supermoc w docelowej jakości, jako test widowiskowości i wydajności.
4. Karty, składanie zestawu i mecz do 2 wygranych (**gotowe do sprawdzenia**; obrazki: `docs/KARTY_PROMPTY.md`).
   Mecz daje umiejętności, supermoce i bronie. Bohaterów zdobywa się tylko skanowaniem.
5. Kraina i skanowanie (**gotowe do sprawdzenia**: Dolina Szeptów, 6 istot, 2 echa umiejętności na wyprawę).
6. Targ, kupcy i rywale (**gotowe do sprawdzenia**). Do pierwszej wersji brakuje jeszcze 2 bohaterów i obrazków kart.
7. Nowy świat: postać gracza, kolos i hub, królestwa (kolejność w „Nowy świat”), a potem 2v2 i 3v3.
