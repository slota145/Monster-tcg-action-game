# Umiejętności: zasady

Każdy żywioł ma jedną własną zasadę, a każda karta jeden haczyk, którego nie ma żadna inna karta.
Pilnuje tego `tests/test_skills.gd`.

| Żywioł | Zasada | Jak wygląda |
|---|---|---|
| Ogień | zostawia płonącą ziemię | płomyki i żar na ziemi, lawa po supermocy |
| Ziemia | zmienia arenę | skały, które wyrastają, pękają i latają |
| Powietrze | wraca i przesuwa | półksiężyce i wirujące smugi |
| Woda | moczy i porywa | fale z pianą, gejzery, kałuże |
| Światło | odbija się i znaczy | cienkie linie i ostre gwiazdy |
| Ciemność | kradnie i zwodzi | wszystko zapada się do środka |

## Karty

- **Ogień:** Ogniste pióra wbijają się i wybuchają. Słup żaru zostawia ogień. Skok płomienia zostawia ścieżkę.
  Krąg ognia to płonący pierścień, w środku chłodny. Upadek Słońca zostawia lawę.
- **Ziemia:** Głaz rośnie po drodze. Skorupa na koniec rozpryskuje się. Wstrząs rzuca dwiema najbliższymi skałami.
  Skalny szpic to ściana za plecami wroga (nigdy między Wami). Gniew Góry to zamknięty grzbiet, który dzieli arenę.
- **Powietrze:** Podmuch zawraca pociski (poza supermocami). Szarża po trafieniu daje drugi skok. Wir to sunąca trąba.
  Stado ostrzy wraca. Oko Cyklonu na koniec ciska wrogiem.
- **Woda:** Harpun przyciąga wroga albo Ciebie do skały. Gejzer zostawia kałużę (woda +25%, wolne nogi).
  Perłowa łuska oddaje perłą. Przypływ niesie wroga i ogłusza o ścianę. Wielka Fala zalewa drogę.
- **Światło:** Promień odbija się (+25% za każde odbicie). Odłamki krążą i same ruszają, trzy trafienia to rozbłysk.
  Ciepły blask to krąg, w którym się leczysz. Mgnienie błyska w obu miejscach. Tysiąc Świtów goni wroga.
- **Ciemność:** Szpon kradnie szybkość. Kolec odsyła życie. Studnia to pułapka (najwyżej dwie naraz).
  Krok w cień wychodzi za plecami. Zaćmienie ściąga przed uderzeniem.
- **Neutralne:** Echo leci dwa razy. Zryw taranuje i pcha. Łyk z targu daje losowy prezent. Głos Kolosa to trzy kręgi.
- **Unikalne** (tylko ich bohater): Ekspres skacze przez paczki. Burza za pobraniem dokłada piorun za każdą paczkę.
  Gwizdek to chmura, w której nie widać Kettlo. Wrzątek to pięści olbrzyma. „To chyba Twoje?” oddaje skradzione sekundy.
  Gorąca głowa to ognisko, które strzela. Kamienny kumpel to chodząca skała. Wietrzna sfora skręca za wrogiem.
  Wielkie szczypce leczą tym, co wycisną. Do światła! wabi, a potem oślepia.
  Poroże z popiołu rośnie z ranami Ashorna. Las pamięta zamyka wroga w kręgu.
  Zaorane ryje bruzdę, z której wyrastają korzenie (trzymają nogi, nie ręce; unik wyrywa). Zamiana przenosi Umbrelle do jej cienia.
  Ani dzień, ani noc to krąg z dwóch połówek: dzień, noc, dzień.
  Dokładka topi skały, a każda stopiona też wybucha lawą. Cienki lód odbiera wrogowi hamulce. Zero absolutne zawiesza pociski w powietrzu i odsyła je.
  Błyskotka zostaje na arenie i dzieli strzał na pięć. Arcydzieło puszcza światło przez wszystkie kryształy, a potem wszystko pęka naraz.
  Pokaż, co potrafisz! to czekanie na cios z otwartymi ramionami: im mocniejszy, tym mocniejsza odpowiedź. Lotne piaski to nurkowanie pod ziemią i lej, który wciąga.
  Ostatni taniec wiąże dwoje łańcuchem; zerwie go tylko unik wroga.
  Wysokie C trwa tak długo, jak trzymasz przycisk: im dłużej, tym szerszy i mocniejszy krąg. Pociągnięcie pędzla ma działanie barwy, na którą przyszła kolej.
  Wernisaż to trzy barwne pasy po kolei i wspólny finał. Szpony snu są słabsze, gdy wróg zdąży spojrzeć za siebie. Najdłuższa noc zabiera wrogowi wzrok,
  ale przed każdym z trzech skoków błyskają oczy i widać pas na ziemi. Dubler to lustrzany sobowtór, który strzela sam, a rozbity karze tego, kto go rozbił.
  Bis! gra trzema lustrami to, co Mirello ostatnio ukradł.
  Rubinowe nietoperze lecą łukami i zamykają się we wskazanym miejscu. Czerwony księżyc zamienia każdy cios w kroplę życia. Łap mnie! to skok poza zasięg, gdy Brumbo walczy sam.

## Zasady wspólne

- Ogłuszenie trwa najwyżej 1,2 s bez przerwy, a po nim przez 0,9 s nie da się ogłusić znowu. Pełna tarcza też je zatrzymuje.
- Jedno użycie karty ciska wrogiem o ścianę najwyżej raz. Krąg ognia parzy najwyżej raz na 1,2 s.
- Pułapka uzbraja się 0,45 s, więc nie złapie kogoś w chwili postawienia.
- Dotknięcie przycisku celuje tak samo jak rywal: `BattleAi.tap_aim()`. Kruchy bohater błyska wtedy z dala od wroga.
- Każdy nowy haczyk musi też umieć wykorzystać i ominąć `battle_ai.gd`, inaczej karta będzie za słaba albo za mocna.

## Gdzie to jest

- Liczby i opisy: `src/cards/cards.gd`. Haczyki: `Skill.Trick` w `src/battle/skill.gd`, działanie w `battle_sim.gd`.
- To, co zostaje na ziemi (`pool…`), i skały (`rocks_for`) można dać każdej karcie samymi liczbami.
- Obraz: `src/battle/fx/` (shadery, kształty, `skill_effects.gd`).
- Podgląd: `tools/screenshot.sh [folder] [WxH] skill_gejzer,wir` (cztery chwile każdej karty).
- Efekty są niskie albo cienkie: nie mogą zasłonić bohatera ani ostrzeżenia na ziemi. Czerwona krawędź = groźne dla gracza.
