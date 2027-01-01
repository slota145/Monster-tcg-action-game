class_name Collection
extends RefCounted
## The cards of one saved game: what is owned, the team of three and the set of every hero.
## In the save: "cards" = ids, "team" = 3 hero ids, "sets" = {hero: {"skills": [3], "ultimate": id, "weapon": id or ""}},
## "scans" = {hero: how many times scanned}; more scans = a higher level.

const STARTERS: Array[StringName] = [&"iskrak", &"glazomir", &"szkwalia"]
const TEAM := 3
const TOP_LEVEL := 5
## Scans needed for levels 1-5.
const SCANS: Array[int] = [1, 3, 6, 10, 15]


## Fills in what is missing or no longer allowed (old saves, cards taken out of the game).
static func prepare(game: Dictionary) -> void:
	var owned: Array[StringName] = []
	for id: Variant in game.get("cards", []) if game.get("cards") is Array else []:
		if Cards.get_card(StringName(str(id))) and StringName(str(id)) not in owned:
			owned.append(StringName(str(id)))
	for hero: StringName in STARTERS:
		_give(owned, hero)
	for id: StringName in owned.duplicate():  # unique cards added to the game later come to their heroes
		if Cards.get_card(id).type == Cards.Type.HERO:
			_give(owned, id)
	game["cards"] = owned.map(func(id: StringName) -> String: return String(id))
	var team: Array[String] = []
	for id: Variant in game.get("team", []) if game.get("team") is Array else []:
		if StringName(str(id)) in owned and Cards.get_card(StringName(str(id))).type == Cards.Type.HERO and str(id) not in team and team.size() < TEAM:
			team.append(str(id))
	for id: StringName in STARTERS:
		if team.size() < TEAM and String(id) not in team:
			team.append(String(id))
	game["team"] = team
	if not game.get("sets") is Dictionary:
		game["sets"] = {}
	if not game.get("scans") is Dictionary:
		game["scans"] = {}
	for id: StringName in owned:
		if Cards.get_card(id).type == Cards.Type.HERO:
			_repair(game, id)
			var scans: Variant = game["scans"].get(String(id))
			game["scans"][String(id)] = clampi(int(scans), 1, SCANS[-1]) if scans is int or scans is float else 1


static func owns(game: Dictionary, id: StringName) -> bool:
	return String(id) in game["cards"]


static func team(game: Dictionary) -> Array[StringName]:
	var out: Array[StringName] = []
	for id: String in game["team"]:
		out.append(StringName(id))
	return out


## Cards in the slots of a hero: 0-2 skills, 3 ultimate, 4 weapon (may be &"").
static func slots(game: Dictionary, hero: StringName) -> Array[StringName]:
	var one: Dictionary = game["sets"][String(hero)]
	var out: Array[StringName] = []
	for id: String in one["skills"]:
		out.append(StringName(id))
	out.append(StringName(str(one["ultimate"])))
	out.append(StringName(str(one["weapon"])))
	return out


static func slot_type(slot: int) -> Cards.Type:
	return Cards.Type.SKILL if slot < 3 else (Cards.Type.ULTIMATE if slot == 3 else Cards.Type.WEAPON)


## Owned cards that can go into a slot of a hero.
static func choices(game: Dictionary, hero: StringName, slot: int) -> Array[StringName]:
	var out: Array[StringName] = []
	for id: StringName in Cards.all():
		var card := Cards.get_card(id)
		if owns(game, id) and card.type == slot_type(slot) and Cards.fits(card, hero):
			out.append(id)
	return out


## Puts a card into a slot; a skill that is already in another slot changes places. A weapon: &"" takes it off.
static func equip(game: Dictionary, hero: StringName, slot: int, id: StringName) -> bool:
	if not (slot == 4 and id == &"") and id not in choices(game, hero, slot):
		return false
	var one: Dictionary = game["sets"][String(hero)]
	if slot == 3:
		one["ultimate"] = String(id)
	elif slot == 4:
		one["weapon"] = String(id)
	else:
		var skills: Array = one["skills"]
		var other := skills.find(String(id))
		if other >= 0:
			skills[other] = skills[slot]
		skills[slot] = String(id)
	return true


## Puts a hero in the team; one who is in it already changes places.
static func set_hero(game: Dictionary, place: int, hero: StringName) -> bool:
	if not owns(game, hero) or Cards.get_card(hero).type != Cards.Type.HERO:
		return false
	var names: Array = game["team"]
	var other := names.find(String(hero))
	if other >= 0:
		names[other] = names[place]
	names[place] = String(hero)
	return true


static func hero(game: Dictionary, id: StringName) -> Heroes.Hero:
	var all := slots(game, id)
	return Heroes.with_cards(id, all.slice(0, 4), all[4], level(game, id))


## Adds a card; a hero brings their own set along. Returns everything new.
static func add(game: Dictionary, id: StringName) -> Array[StringName]:
	var owned: Array[StringName] = []
	for one: String in game["cards"]:
		owned.append(StringName(one))
	var before := owned.size()
	_give(owned, id)
	game["cards"] = owned.map(func(one: StringName) -> String: return String(one))
	if Cards.get_card(id).type == Cards.Type.HERO:
		_repair(game, id)
		game["scans"][String(id)] = game["scans"].get(String(id), 1)
	return owned.slice(before)


## 0 = not owned.
static func level(game: Dictionary, id: StringName) -> int:
	return level_of(int(game["scans"].get(String(id), 0)))


static func level_of(scans: int) -> int:
	return SCANS.filter(func(needed: int) -> bool: return scans >= needed).size()


## Scans still needed for the next level; 0 at the top.
static func to_next(game: Dictionary, id: StringName) -> int:
	var now := level(game, id)
	return SCANS[now] - int(game["scans"].get(String(id), 0)) if now < TOP_LEVEL else 0


## A card caught with the lantern: a new one is added, a hero already owned grows.
static func scan(game: Dictionary, id: StringName) -> Dictionary:
	if not owns(game, id):
		return {"id": id, "news": add(game, id), "level": 1, "risen": false}
	var before := level(game, id)
	if before:
		game["scans"][String(id)] = mini(SCANS[-1], int(game["scans"][String(id)]) + 1)
	return {"id": id, "news": [] as Array[StringName], "level": level(game, id), "risen": level(game, id) > before}


## Cards of these types not owned yet that a hero in the collection can use; when there are none, any of them.
static func missing(game: Dictionary, types: Array) -> Array[StringName]:
	var useful: Array[StringName] = []
	var rest: Array[StringName] = []
	for id: StringName in Cards.all():
		var card := Cards.get_card(id)
		if owns(game, id) or card.type not in types or card.owner:
			continue
		var fit := Heroes.IDS.any(func(hero_id: StringName) -> bool: return owns(game, hero_id) and Cards.fits(card, hero_id))
		(useful if fit else rest).append(id)
	return useful if not useful.is_empty() else rest


## Up to three different cards to choose from after a victory. Heroes are not among them: they have to be scanned.
static func rewards(game: Dictionary, dice: RandomNumberGenerator) -> Array[StringName]:
	var useful := missing(game, [Cards.Type.SKILL, Cards.Type.ULTIMATE, Cards.Type.WEAPON])
	var out: Array[StringName] = []
	while out.size() < 3 and not useful.is_empty():
		var weights := PackedFloat32Array()
		for id: StringName in useful:
			weights.append([10.0, 7.0, 4.0, 2.0][Cards.get_card(id).rarity])
		var i := dice.rand_weighted(weights)
		out.append(useful[i])
		useful.remove_at(i)
	return out


static func _give(owned: Array[StringName], id: StringName) -> void:
	var news: Array[StringName] = [id]
	if Cards.get_card(id).type == Cards.Type.HERO:
		news.append_array(Heroes.get_hero(id).own + Cards.unique(id))
	for one: StringName in news:
		if one not in owned:
			owned.append(one)


static func _repair(game: Dictionary, id: StringName) -> void:
	var own := Heroes.get_hero(id).own
	var now: Dictionary = game["sets"].get(String(id), {}) if game["sets"].get(String(id)) is Dictionary else {}
	var skills: Array[String] = []
	var wanted: Array = (now.get("skills", []) as Array if now.get("skills") is Array else []) + own.slice(0, 3)
	for card: Variant in wanted:
		if skills.size() < 3 and str(card) not in skills and StringName(str(card)) in choices(game, id, 0):
			skills.append(str(card))
	var ultimate := StringName(str(now.get("ultimate", "")))
	var weapon := StringName(str(now.get("weapon", "")))
	game["sets"][String(id)] = {"skills": skills, "ultimate": String(ultimate if ultimate in choices(game, id, 3) else own[3]),
		"weapon": String(weapon) if weapon in choices(game, id, 4) else ""}
