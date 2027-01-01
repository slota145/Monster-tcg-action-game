class_name Strangers
extends RefCounted
## Heroes who only pass through the valley: not met on every trip, and each has to be won in another way (land_sim.gd).
## All but Kettlo come by chance, and he only after enough of his hot tracks were found on earlier trips.
## In the save: "strangers" = {"waited": trips without any of them, "tracks": found, "luck": seed of the next trip}.

const IDS: Array[StringName] = [&"velmo", &"fulmi", &"kettlo", &"umbrelle", &"basalda", &"rimvald", &"glimra", &"tarkana", &"sirrok", &"ossandra", &"benthra", &"aurelin", &"morvane", &"mirello", &"carmesine", &"tidara"]
## Those who come by chance.
const BY_CHANCE: Array[StringName] = [&"velmo", &"fulmi", &"umbrelle", &"basalda", &"rimvald", &"glimra", &"tarkana", &"sirrok", &"ossandra", &"benthra", &"aurelin", &"morvane", &"mirello", &"carmesine", &"tidara"]
## The first trips belong to those who live here.
const FROM_TRIP := 2
## Chance that somebody comes, more for every trip without anybody.
const CHANCE := 0.92
const CHANCE_MORE := 0.3
## Tracks that lead to Kettlo: the first time, and for each next echo. One lies in the valley on a trip.
const TRACKS := 5
const TRACKS_NEXT := 3
## So many are lost when he wins.
const TRACKS_LOST := 2
## Kettlo in the valley has this many times more health; the whole team fights him, one after another.
const BOSS := 2.55


## The fight of a team with Kettlo: he keeps his wounds, a beaten hero does not come back.
class Boss:
	extends RefCounted
	var team: Array[StringName] = []
	var turn := 0
	var health := 0.0

	func last() -> bool:
		return turn >= team.size() - 1


static func prepare(game: Dictionary) -> void:
	game.erase("parcels")  # from the time when they stood at the market
	var old: Dictionary = game.get("strangers") if game.get("strangers") is Dictionary else {}
	var now := {}
	for key: String in ["waited", "tracks", "luck"]:
		var value: Variant = old.get(key)
		now[key] = maxi(0, int(value)) if value is int or (value is float and is_finite(value)) else 0
	now["tracks"] = mini(now["tracks"], TRACKS)
	if now["luck"] == 0:
		now["luck"] = randi_range(1, 1 << 30)
	game["strangers"] = now


## Nothing more to get from this one.
static func finished(game: Dictionary, id: StringName) -> bool:
	return Collection.owns(game, id) and Collection.level(game, id) >= Collection.TOP_LEVEL


static func tracks(game: Dictionary) -> int:
	return game["strangers"]["tracks"]


static func tracks_needed(game: Dictionary) -> int:
	return TRACKS_NEXT if Collection.owns(game, &"kettlo") else TRACKS


static func _early(game: Dictionary) -> bool:
	return int(game.get("trips", 0)) < FROM_TRIP


## Who passes through on this trip, or &"". The same answer until a trip ends with something caught.
static func who(game: Dictionary) -> StringName:
	if _early(game):
		return &""
	if not finished(game, &"kettlo") and tracks(game) >= tracks_needed(game):
		return &"kettlo"
	var dice := RandomNumberGenerator.new()
	dice.seed = game["strangers"]["luck"]
	if dice.randf() > CHANCE + CHANCE_MORE * int(game["strangers"]["waited"]):
		return &""
	var ids: Array[StringName] = []
	var weights := PackedFloat32Array()
	for id: StringName in BY_CHANCE:
		if not finished(game, id):
			ids.append(id)
			weights.append((1.0 if Collection.owns(game, id) else 14.0) * (1.5 if id == &"velmo" else 1.0))
	return ids[dice.rand_weighted(weights)] if not ids.is_empty() else &""


static func has_track(game: Dictionary) -> bool:
	return not _early(game) and not finished(game, &"kettlo") and tracks(game) < tracks_needed(game)


static func found_track(game: Dictionary) -> void:
	game["strangers"]["tracks"] = mini(tracks_needed(game), tracks(game) + 1)


## After the fight with Kettlo.
static func fought(game: Dictionary, won: bool) -> void:
	if not won:
		game["strangers"]["tracks"] = maxi(0, tracks_needed(game) - TRACKS_LOST)


static func caught(game: Dictionary, id: StringName) -> void:
	if id == &"kettlo":
		game["strangers"]["tracks"] = 0


## `met` = who was there. Going in and out again changes nothing: something has to be caught.
static func trip_over(game: Dictionary, met: StringName, something: bool) -> void:
	if not something:
		return
	game["strangers"]["luck"] = randi_range(1, 1 << 30)
	if not _early(game):
		game["strangers"]["waited"] = 0 if met in BY_CHANCE else int(game["strangers"]["waited"]) + 1


static func boss(level := 1) -> Heroes.Hero:
	var hero := Heroes.with_cards(&"kettlo", Heroes.get_hero(&"kettlo").own, &"", level)
	hero.health *= BOSS
	return hero


## What Auntie Gossip has heard; tells the player whom to look for.
static func rumour(game: Dictionary) -> String:
	if _early(game):
		return Lang.t("„Rozejrzyj się najpierw po dolinie. Obcy lubią zaglądać do tych, których już tam znają.”")
	if has_track(game):
		if tracks(game) == 0 and not Collection.owns(game, &"kettlo"):
			return Lang.t("„W dolinie ktoś zostawia gorące, parujące ślady. I gwiżdże! Idź za nimi, tylko weź całą drużynę.”")
		return Lang.t("„Znowu parujące ślady! Masz już %d z %d. Jeszcze trochę i go znajdziesz.”") % [tracks(game), tracks_needed(game)]
	if not finished(game, &"kettlo"):
		return Lang.t("„Ślady są już wszystkie. On tam siedzi i kipi ze złości. Idźcie we troje!”")
	var turn := int(game.get("trips", 0)) % 12
	if not finished(game, &"basalda") and turn == 0:
		return Lang.t("„W dolinie pachnie dymem i gorącym kamieniem. Basalda gotuje dla kolosów, tylko ogień jej gaśnie. Nie wejdź jej w szkodę.”")
	if not finished(game, &"rimvald") and turn == 1:
		return Lang.t("„Staw zamarza w środku lata. Mówią, że to Rimvald szuka swojej załogi. Sto lat już szuka.”")
	if not finished(game, &"glimra") and turn == 2:
		return Lang.t("„Ktoś obłupał kolosa z najładniejszych kryształów! Glimra, a któż by inny. Zwykłym światłem jej nie skusisz, tylko kolorowym.”")
	if not finished(game, &"tarkana") and turn == 3:
		return Lang.t("„Tarkana szuka w dolinie kogoś, kto jej odda! Czeka na cios i śmieje się na cały głos. Błyśnij jej w oczy w ostatniej chwili.”")
	if not finished(game, &"sirrok") and turn == 4:
		return Lang.t("„Piasek w dolinie sam się przesuwa. To Sirrok zmienia leżak. Ma czas, Ty lepiej biegnij za śladem.”")
	if not finished(game, &"ossandra") and turn == 5:
		return Lang.t("„Ossandra znów szuka partnera do tańca. Poprzedni? Nie pytaj. Tylko pilnuj kroku!”")
	if not finished(game, &"benthra") and turn == 6:
		return Lang.t("„Ze stawu słychać operę! Benthra szuka kogoś, kto utrzyma nutę. Odpowiadaj jej światłem, tylko nie fałszuj.”")
	if not finished(game, &"aurelin") and turn == 7:
		return Lang.t("„Ktoś rozwiesił zorzę między drzewami jak pranie. To Aurelin. Chce portretu i jest bardzo wybredny co do kolorów.”")
	if not finished(game, &"morvane") and turn == 8:
		return Lang.t("„W dolinie zrobiło się jakoś ciemniej. Jeśli poczujesz na karku czyjś wzrok, to Morvane. Odwróć się i świeć!”")
	if not finished(game, &"mirello") and turn == 9:
		return Lang.t("„W dolinie teatr! Jeden aktor, trzy role i wszystkie główne. Patrz Mirello na ręce, a najlepiej patrz, który to on.”")
	if not finished(game, &"carmesine") and turn == 10:
		return Lang.t("„Dama w czerni zaprasza na kolację w dolinie. Przyjdź bez światła. I zjedz coś przedtem, na wszelki wypadek.”")
	if not finished(game, &"tidara") and turn == 11:
		return Lang.t("„Coś wielkiego i zębatego pływa po dolinie, a na tym ktoś stoi i się śmieje! Tidara szuka kogoś do wyścigu.”")
	if not finished(game, &"umbrelle") and (Collection.owns(game, &"fulmi") or int(game.get("trips", 0)) % 2 == 1):
		return Lang.t("„Chodzi tam taka z parasolem, choć nie pada. A jej cień chodzi sobie obok i stroi miny!”")
	if not finished(game, &"fulmi"):
		return Lang.t("„Goniec znowu pogubił paczki w dolinie. W torbie ma więcej dziur niż kieszeni.”")
	if not finished(game, &"velmo"):
		return Lang.t("„Pilnuj kieszeni w dolinie. Ktoś w masce bardzo lubi cudze przynęty.”")
	return Lang.t("„Obcy? Wszyscy już są Twoi. Aż nie mam o czym plotkować.”")
