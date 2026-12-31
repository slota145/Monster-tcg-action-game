class_name Collection
extends RefCounted
## The cards of one saved game: what is owned, the team of three and the set of every hero.
## In the save: "cards" = ids, "team" = 3 hero ids, "sets" = {hero: {"skills": [3], "ultimate": id, "weapon": id or ""}}.

const STARTERS: Array[StringName] = [&"iskrak", &"glazomir", &"szkwalia"]
const TEAM := 3


## Fills in what is missing or no longer allowed (old saves, cards taken out of the game).
static func prepare(game: Dictionary) -> void:
	var owned: Array[StringName] = []
	for id: Variant in game.get("cards", []) if game.get("cards") is Array else []:
		if Cards.get_card(StringName(str(id))) and StringName(str(id)) not in owned:
			owned.append(StringName(str(id)))
	for hero: StringName in STARTERS:
		_give(owned, hero)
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
	for id: StringName in owned:
		if Cards.get_card(id).type == Cards.Type.HERO:
			_repair(game, id)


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
	return Heroes.with_cards(id, all.slice(0, 4), all[4])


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
	return owned.slice(before)


## Up to three different cards to choose from after a victory: useful ones first of all.
static func rewards(game: Dictionary, dice: RandomNumberGenerator) -> Array[StringName]:
	var useful: Array[StringName] = []
	for id: StringName in Cards.all():
		var card := Cards.get_card(id)
		if owns(game, id):
			continue
		var wanted := card.type == Cards.Type.HERO
		for hero: StringName in Heroes.IDS:
			wanted = wanted or (owns(game, hero) and Cards.fits(card, hero))
		if wanted:
			useful.append(id)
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
		news.append_array(Heroes.get_hero(id).own)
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
