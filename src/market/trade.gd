class_name Trade
extends RefCounted
## Sparks, the money of the market, and what they buy: cards from the stall and looks of the keeper.
## In the save: "sparks", "stall" = ids of cards for sale, "looks" = bought looks, "coat" and "flame" = worn ones,
## "keeper" = who the player is, one of KEEPERS.

## The price of what nobody sells: it has to be found in the world.
const FOUND := -1
## Models of the player: a woman and a man in the same clothes.
const KEEPERS: Array[StringName] = [&"latarniczka", &"latarnik"]
const GIFT := 100
## By rarity of the card.
const PRICES: Array[int] = [100, 180, 300, 450]
const ON_STALL := 3
## A won match, by how good the rival was; a lost one also teaches something. Giving up pays nothing.
const WIN: Array[int] = [40, 60, 90]
const DRAW := 25
const LOSS := 15
const SCAN := 10
## More for a match when there are no cards left to choose from.
const NO_CARD := 50


class Look:
	extends RefCounted
	var id: StringName
	var title: String:
		get: return Lang.t(title)
	var color: Color
	var price: int
	## Else a flame.
	var coat: bool
	func _init(name_id: StringName, is_coat: bool, words: String, tint: Color, cost: int) -> void:
		id = name_id
		coat = is_coat
		title = words
		color = tint
		price = cost


static var _looks: Array[Look] = []


## Those for nothing belong to everybody; the first one of each kind is worn at the start.
static func looks(coats: bool) -> Array[Look]:
	if _looks.is_empty():
		_looks = [
			Look.new(&"morski", true, "Morska toń", Color("#2596a0"), 0),
			Look.new(&"sliwka", true, "Śliwkowy", Color("#7a3f5c"), 0),
			Look.new(&"granat", true, "Nocny granat", Color("#2f4a8c"), 120),
			Look.new(&"mech", true, "Leśny mech", Color("#3f7a4a"), 120),
			Look.new(&"rdza", true, "Rdzawy lis", Color("#b5502a"), 180),
			Look.new(&"snieg", true, "Pierwszy śnieg", Color("#d8e2f0"), 250),
			Look.new(&"zloto", true, "Złoty sznyt", Color("#e0a930"), 500),
			Look.new(&"bursztyn", false, "Bursztyn", Color("#ffc65a"), 0),
			Look.new(&"lod", false, "Lodowy błękit", Color("#6fd0ff"), 150),
			Look.new(&"zielen", false, "Świetlik", Color("#9bf06a"), 150),
			Look.new(&"roza", false, "Różany", Color("#ff8fb8"), 220),
			Look.new(&"fiolet", false, "Wróżebny fiolet", Color("#b98cff"), 220),
			Look.new(&"gwiazda", false, "Światło gwiazd", Color("#fff6e0"), 400),
			Look.new(&"zar", false, "Żar Cyndry", Color("#ff5a24"), FOUND),
			Look.new(&"perla", false, "Perła Nereth", Color("#ffc9f2"), FOUND),
		]
	return _looks.filter(func(l: Look) -> bool: return l.coat == coats)


static func look(id: StringName) -> Look:
	for one: Look in looks(true) + looks(false):
		if one.id == id:
			return one
	return null


## Fills in what is missing (old saves) and drops what makes no sense. Old players get something for old victories.
static func prepare(game: Dictionary) -> void:
	var now: Variant = game.get("sparks")
	if now is int or now is float:
		game["sparks"] = maxi(0, int(now))
	else:
		game["sparks"] = GIFT + mini(300, 30 * int(game.get("match_wins", 0)))
	var owned: Array[String] = []
	for id: Variant in game["looks"] if game.get("looks") is Array else []:
		if look(StringName(str(id))) and str(id) not in owned:
			owned.append(str(id))
	for one: Look in looks(true) + looks(false):
		if one.price == 0 and String(one.id) not in owned:
			owned.append(String(one.id))
	if StringName(str(game.get("keeper", ""))) not in KEEPERS:
		game["keeper"] = String(KEEPERS[0])
		if str(game.get("coat", "")) == "sliwka":  # the plain coat of the old keeper
			game.erase("coat")
	for coats: bool in [true, false]:
		var plain := String(looks(coats)[0].id)
		var key := "coat" if coats else "flame"
		var worn := look(StringName(str(game.get(key, ""))))
		if worn == null or worn.coat != coats or String(worn.id) not in owned:
			game[key] = plain
	game["looks"] = owned
	if game.get("stall") is Array:
		game["stall"] = (game["stall"] as Array).filter(func(id: Variant) -> bool: return Cards.get_card(StringName(str(id))) != null)
	else:
		restock(game)


static func sparks(game: Dictionary) -> int:
	return int(game.get("sparks", 0))


static func earn(game: Dictionary, count: int) -> void:
	game["sparks"] = sparks(game) + maxi(0, count)


static func pay(game: Dictionary, cost: int) -> bool:
	if cost < 0 or sparks(game) < cost:
		return false
	game["sparks"] = sparks(game) - cost
	return true


static func price(id: StringName) -> int:
	return PRICES[Cards.get_card(id).rarity]


## New goods after every match and trip.
static func restock(game: Dictionary, random_seed := 0) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = random_seed if random_seed else randi()
	game["stall"] = Collection.rewards(game, dice).map(func(id: StringName) -> String: return String(id))


## Cards for sale; those got elsewhere in the meantime are gone.
static func stall(game: Dictionary) -> Array[StringName]:
	var out: Array[StringName] = []
	for id: Variant in game.get("stall", []):
		if not Collection.owns(game, StringName(str(id))):
			out.append(StringName(str(id)))
	return out


static func buy_card(game: Dictionary, id: StringName) -> bool:
	if id not in stall(game) or not pay(game, price(id)):
		return false
	Collection.add(game, id)
	game["stall"].erase(String(id))
	return true


static func has_look(game: Dictionary, id: StringName) -> bool:
	return String(id) in game["looks"]


## Puts a look on; one that is not owned is bought first.
static func wear(game: Dictionary, id: StringName) -> bool:
	var wanted := look(id)
	if wanted == null:
		return false
	if not has_look(game, id):
		if not pay(game, wanted.price):
			return false
		game["looks"].append(String(id))
	game["coat" if wanted.coat else "flame"] = String(id)
	return true


static func keeper(game: Dictionary) -> StringName:
	return StringName(str(game.get("keeper", KEEPERS[0])))


static func keeper_title(who: StringName) -> String:
	return Lang.t("Latarnik") if who == &"latarnik" else Lang.t("Latarniczka")


static func coat_color(game: Dictionary) -> Color:
	return look(StringName(str(game.get("coat", "morski")))).color


static func flame_color(game: Dictionary) -> Color:
	return look(StringName(str(game.get("flame", "bursztyn")))).color
