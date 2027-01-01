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
	SHADE,    ## Umbrelle: her shadow stays where she used a skill and repeats the next one from there
}

const TITLES: Dictionary[Kind, String] = {Kind.OIL: "Dolewanie oliwy", Kind.ROCK: "Plecy z kamienia", Kind.WIND: "Drugi wiatr", Kind.SPILL: "Z górką",
	Kind.FAR: "Dalekowidz", Kind.RISE: "Jeszcze nie popiół", Kind.POCKET: "Kieszonkowiec", Kind.PARCELS: "Paczka pod drzwi", Kind.KETTLE: "Zagotowało się!",
	Kind.RUNNING: "Z rozpędu", Kind.SHADE: "Cień ma swoje zdanie"}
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


static func title(kind: Kind) -> String:
	return Lang.t(TITLES[kind]) if kind else ""


static func about(kind: Kind) -> String:
	return Lang.t(ABOUT[kind]) if kind else ""
