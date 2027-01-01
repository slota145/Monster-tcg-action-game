class_name Guests
extends RefCounted
## Heroes who live among people: nobody scans them with a lantern, they give their echo by themselves, each for
## something else. Velmo sells it, Fulmi wants his lost parcels back, Kettlo has to be beaten.
## In the save: "parcels" = found in the valley and not given back yet.

const IDS: Array[StringName] = [&"velmo", &"fulmi", &"kettlo"]
## Sparks for the first echo of Velmo and for each next one.
const PRICE := 250
const PRICE_NEXT := 60
const PARCELS := 3
## How many of them lie in the valley on every trip.
const ON_TRIP := 2
const KEEP := 9

## After a fight with Kettlo: the window opens again, with the echo that was won.
static var back := false
static var won := {}


static func prepare(game: Dictionary) -> void:
	var count: Variant = game.get("parcels", 0)
	game["parcels"] = clampi(int(count), 0, KEEP) if count is int or count is float else 0


static func parcels(game: Dictionary) -> int:
	return int(game.get("parcels", 0))


static func found(game: Dictionary) -> void:
	game["parcels"] = mini(KEEP, parcels(game) + 1)


## Nothing more to get from this one.
static func finished(game: Dictionary, id: StringName) -> bool:
	return Collection.owns(game, id) and Collection.level(game, id) >= Collection.TOP_LEVEL


## Fulmi loses parcels only for as long as they are needed.
static func lost_now(game: Dictionary) -> int:
	return 0 if finished(game, &"fulmi") or parcels(game) >= KEEP else ON_TRIP


static func price(game: Dictionary) -> int:
	return PRICE_NEXT if Collection.owns(game, &"velmo") else PRICE


## Kettlo fights harder when he knows the player.
static func level(game: Dictionary) -> BattleAi.Level:
	return BattleAi.Level.HARD if Collection.owns(game, &"kettlo") else BattleAi.Level.NORMAL


static func can(game: Dictionary, id: StringName) -> bool:
	if finished(game, id):
		return false
	match id:
		&"velmo": return Trade.sparks(game) >= price(game)
		&"fulmi": return parcels(game) >= PARCELS
	return true


## Gives the echo: a result of Collection.scan(), or {} when it is too early. Kettlo: after a won fight.
static func take(game: Dictionary, id: StringName) -> Dictionary:
	if not can(game, id):
		return {}
	match id:
		&"velmo": Trade.pay(game, price(game))
		&"fulmi": game["parcels"] = parcels(game) - PARCELS
	return Collection.scan(game, id)


static func says(game: Dictionary, id: StringName) -> String:
	if finished(game, id):
		return Lang.t({&"velmo": "Masz już wszystko, co mam. I wszystko uczciwie zapłacone. Czuję się nieswojo.",
			&"fulmi": "Wszystkie paczki doręczone! Tylko nie wiem, co teraz robić z rękami.", &"kettlo": "Dobra, dobra. Umiesz walczyć. Herbaty?"}[id])
	if Collection.owns(game, id):
		return Lang.t({&"velmo": "Jeszcze kawałek echa? Dla stałych klientów mam taniej. Zegarek gratis. To chyba Twój.",
			&"fulmi": "Nie uwierzysz. Znowu się rozsypały. Ta torba ma dno, przysięgam!", &"kettlo": "Rewanż! Ostatnio miałem za mało wody."}[id])
	return Lang.t({&"velmo": "Sprzedam Ci swoje echo. Nie, nie jest kradzione. Wyjątkowo.",
		&"fulmi": "Zgubiłem paczki w Dolinie Szeptów! Przynieś je, a dostaniesz moje echo. Tylko nimi nie potrząsaj.",
		&"kettlo": "Echo? Pfff! Najpierw pokaż, że nie pękasz od odrobiny pary."}[id])
