class_name Passives
extends RefCounted
## What makes each hero different from all others, whatever cards they carry. The rules are in BattleSim; here are
## the words and the numbers.

enum Kind {
	NONE,
	OIL,      ## Ignik: basic attacks hurt more somebody who burns
	ROCK,     ## Boldrum: hurt less next to a rock
	WIND,     ## Squalia: a hit with a skill brings the dodge back
	SPILL,    ## Perlok: healing above full health becomes a shield
	FAR,      ## Lumoth: the farther the enemy, the stronger the hit
	RISE,     ## Ashorn: once in a fight gets up from the ashes
	POCKET,   ## Velmo: a hit with a skill steals a second
	PARCELS,  ## Fulmi: a dodge leaves a parcel; a hit with a skill sends current from parcels to the enemy
	KETTLE,   ## Kettlo: blows raise the pressure; at the top a giant of steam comes out
	RUNNING,  ## Rootusk: the longer he runs, the harder the next blow
	CRUST,    ## Basalda: her fire cools down into a small rock
	FROZEN,   ## Rimvald: half of every blow freezes and hurts later, unless he lands a skill first
	SPLIT,    ## Glimra: a hit with a skill leaves a crystal; her shot or ray that goes through it splits
	CHEER,    ## Tarkana: three hits in a row and the sun bursts around her; only a skill of the enemy breaks the row
	CRUMBLE,  ## Sirrok: falls apart into sand with a dodge, so blows right after it hurt less
	LEFTOVERS, ## Ossandra: a skill that missed leaves a bone; the next hit calls all bones back, through the enemy
	ARIA,     ## Benthra: hurts more somebody who has little health left
	COLOURS,  ## Aurelin: skills take turns in three colours: heals, slows, hurts more
	FEAR,     ## Morvane: fear grows in those who are near; at the top his hit makes them run away for a moment
	ROLE,     ## Mirello: one more button with the last skill of the enemy; each role is played once
	RUBIES,   ## Carmesine: a hit with a skill knocks a drop of life out of the enemy; she takes it, they can trample it
	SURF,     ## Tidara: a dodge leaves a wave: she rides on it, enemies are carried along
	SHADE,    ## Umbrelle: her shadow stays where she used a skill and repeats the next one from there
}

const TITLES: Dictionary[Kind, String] = {Kind.OIL: "Dolewanie oliwy", Kind.ROCK: "Plecy z kamienia", Kind.WIND: "Drugi wiatr", Kind.SPILL: "Z górką",
	Kind.FAR: "Dalekowidz", Kind.RISE: "Jeszcze nie popiół", Kind.POCKET: "Kieszonkowiec", Kind.PARCELS: "Paczka pod drzwi", Kind.KETTLE: "Zagotowało się!",
	Kind.RUNNING: "Z rozpędu", Kind.SHADE: "Cień ma swoje zdanie", Kind.CRUST: "Stygnie!", Kind.FROZEN: "Zimna krew", Kind.SPLIT: "Rozszczepienie",
	Kind.CHEER: "Brawa!", Kind.CRUMBLE: "Rozsypka", Kind.LEFTOVERS: "Nic się nie marnuje",
	Kind.ARIA: "Ostatnia aria", Kind.COLOURS: "Trzy barwy", Kind.FEAR: "Zły sen", Kind.ROLE: "Kradziona rola",
	Kind.RUBIES: "Rubinowe krople", Kind.SURF: "Na fali"}
const ABOUT: Dictionary[Kind, String] = {
	Kind.OIL: "Zwykły atak boli o 25% mocniej kogoś, kto się pali.",
	Kind.ROCK: "Stojąc przy skale, obrywa o jedną czwartą słabiej.",
	Kind.WIND: "Trafienie umiejętnością skraca czekanie na unik o 2 s.",
	Kind.SPILL: "Leczenie ponad pełne zdrowie zamienia się w tarczę.",
	Kind.FAR: "Im dalej jest wróg, tym mocniej boli: nawet o 15%.",
	Kind.RISE: "Raz na walkę, zamiast paść, wstaje z resztką życia.",
	Kind.POCKET: "Trafienie umiejętnością kradnie sekundę: wróg czeka na swoją dłużej, a Velmo krócej.",
	Kind.PARCELS: "Unik zostawia paczkę (najwyżej dwie). Gdy trafisz umiejętnością, prąd biegnie z paczek do wroga.",
	Kind.KETTLE: "Ciosy, zadane i otrzymane, podnoszą ciśnienie. Przy pełnym na 6 s wychodzi olbrzym z pary, a umiejętności są od razu gotowe.",
	Kind.RUNNING: "Im dłużej biegnie bez przerwy, tym mocniej boli następny cios: nawet o 30%.",
	Kind.SHADE: "Cień zostaje tam, gdzie ostatnio użyła umiejętności, i powtarza następną, słabiej. Potem idzie w nowe miejsce.",
	Kind.CRUST: "Gdy jej ogień na ziemi gaśnie, zostaje po nim skała (najwyżej dwie naraz). Skała zasłania, a lawa umie ją stopić.",
	Kind.FROZEN: "Połowa każdego ciosu zamarza w pancerzu i boli dopiero po 4 s. Jeśli wcześniej trafi umiejętnością, lód pęka, odłamki lecą we wroga, a ten ból znika.",
	Kind.SPLIT: "Trafienie umiejętnością zostawia na arenie kryształ (najwyżej trzy). Zwykły atak albo promień, który przez niego przejdzie, dzieli się na trzy.",
	Kind.CHEER: "Trzy trafienia z rzędu i wokół niej wybucha słońce: parzy i na chwilę oślepia. Serię przerywa tylko trafienie umiejętnością.",
	Kind.CRUMBLE: "Przy uniku rozsypuje się w piasek i przez półtorej sekundy obrywa o 30% słabiej.",
	Kind.LEFTOVERS: "Umiejętność, która chybiła, zostawia kość (najwyżej trzy). Następne trafienie przyciąga wszystkie z powrotem, a po drodze tną wroga.",
	Kind.ARIA: "Gdy wrogowi zostaje mniej niż 40% zdrowia, wszystko, co śpiewa Benthra, boli go o jedną piątą mocniej.",
	Kind.COLOURS: "Każda umiejętność ma inną barwę, zawsze po kolei. Zielona po trafieniu leczy Aurelina, niebieska spowalnia wroga, fioletowa boli mocniej.",
	Kind.RUBIES: "Trafienie umiejętnością wybija z wroga rubinową kroplę życia. Zbierz ją, a Cię uleczy. Wróg może ją wcześniej rozdeptać.",
	Kind.SURF: "Unik zostawia na ziemi falę. Tidara płynie po niej szybciej, a wroga prąd znosi w tę samą stronę.",
	Kind.FEAR: "Kto stoi blisko Morvane'a, ten coraz bardziej się boi. Gdy strach jest pełny, następny cios sprawia, że wróg przez chwilę ucieka.",
	Kind.ROLE: "Gdy wróg użyje umiejętności, Mirello dostaje dodatkowy przycisk i może zagrać ją sam, ale tylko raz. Nowa umiejętność wroga podmienia rolę. Supermocy nie kradnie.",
}

const OIL := 1.25
## For how long somebody burns after fire touched them.
const BURNS := 2.0
const ROCK := 0.75
## How near a rock is "next to it", from edge to edge.
const ROCK_NEAR := 1.1
const WIND := 2.0
const SPILL_MOST := 200.0
const SPILL_TIME := 6.0
const FAR := 0.15
## Meters: where it starts to grow, and how many more to the top.
const FAR_FROM := 4.0
const FAR_MORE := 5.0
const RISE_PART := 0.1
const POCKET := 1.0
const POCKET_MOST := 5
const PARCELS := 2
const PARCEL_TIME := 9.0
const PARCEL_DAMAGE := 22.0
## Pressure for each point of damage, given or taken.
const PRESSURE := 0.08
const GIANT_TIME := 6.0
const GIANT_BODY := 1.0
const GIANT_PACE := 1.4
const RUNNING := 0.3
## Seconds of running to the top.
const RUNNING_TIME := 2.2
## Part of the power of a skill that the shadow has, and how late it is.
const SHADE := 0.4
const SHADE_LATE := 0.25
const CRUSTS := 2
const CRUST_TIME := 9.0
const CRUST_RADIUS := 0.7
const CRUST_HEALTH := 160.0
## Fires that go out together leave one rock.
const CRUST_GAP := 0.7
## Part of a blow that freezes, the most of one blow and of all together.
const FROZEN := 0.5
const FROZEN_BLOW := 80.0
const FROZEN_MOST := 320.0
## All of it hurts so long after the first frozen blow.
const FROZEN_TIME := 4.0
## Less than this is not worth breaking.
const FROZEN_LEAST := 12.0
## Part of the frozen pain that the shards give to the enemy.
const SHARDS := 0.35
## Crystals on the arena, for how long, and how near a shot has to fly.
const GEMS := 3
const GEM_TIME := 7.0
const GEM_NEAR := 0.85
## Parts of the power after a split: what goes straight on and what goes aside (out of three, out of five).
const SPLIT_MIDDLE := 0.7
const SPLIT_SIDE := 0.5
const SPLIT_FIVE := 0.35
## Hits in a row, for how long the row waits for the next one, and the burst at its end.
const CHEER := 3
const CHEER_TIME := 4.5
## What hits many times at once counts once.
const CHEER_GAP := 0.25
const CHEER_DAMAGE := 50.0
const CHEER_RADIUS := 3.6
const BLIND := 1.1
const CRUMBLE := 0.7
const CRUMBLE_TIME := 1.5
const BONES := 3
const BONE_TIME := 14.0
const BONE_DAMAGE := 36.0
## On the way back from the enemy to her.
const BONE_BACK := 16.0
const ARIA := 1.2
const ARIA_UNDER := 0.4
## Green, blue, violet.
const TINTS: Array[Color] = [Color("#4dffa6"), Color("#4aa8ff"), Color("#c26bff")]
const GREEN_HEALS := 42.0
const BLUE_SLOWS := 1.5
const VIOLET := 1.3
## How near he has to be, seconds to the top there, seconds to calm down, and how long nobody can be scared again.
const FEAR_NEAR := 4.5
const FEAR_GROWS := 4.5
const FEAR_FADES := 9.0
const FEAR_REST := 5.0
const FLEE := 0.85
## Part of the power of a skill that is left in a stolen role, and seconds before it can be played.
const ROLE := 0.75
const ROLE_LATE := 0.35
## Passives.RUBIES: how much one gives back, for how long it waits, how many at once, how near she takes it and they trample it.
const RUBY_HEALS := 38.0
const RUBY_TIME := 6.0
const RUBY_MOST := 3
const RUBY_NEAR := 1.25
const RUBY_TRAMPLED := 0.75
## Until it lies on the ground, and until somebody can trample it.
const RUBY_FALLS := 0.35
const RUBY_SAFE := 0.9
## Trick.MOON: drops fly to her this fast, and no blow gives another sooner than after GAP.
const RUBY_FLIES := 11.0
const RUBY_GAP := 0.25
## Passives.SURF: length and half of the width of a wave, seconds, how many; how much faster she is there, how fast it carries others (m/s).
const WAVE_LONG := 6.0
const WAVE_WIDE := 1.2
const WAVE_TIME := 4.0
const WAVES := 2
const WAVE_PACE := 1.35
const WAVE_CARRIES := 1.5


static func title(kind: Kind) -> String:
	return Lang.t(TITLES[kind]) if kind else ""


static func about(kind: Kind) -> String:
	return Lang.t(ABOUT[kind]) if kind else ""
