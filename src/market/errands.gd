class_name Errands
extends RefCounted
## Small jobs from the market: always three, of different kinds, without any time limit. One that does not suit
## can be changed for another at once. In the save: "errands" = [{"kind", "what", "need", "have", "pay"}].

const COUNT := 3
## Kinds: scan = any heroes, hero = this hero, wisp = skill wisps, match = won matches,
## round = rounds won by a hero of an element, rival = a finished match against somebody, whatever the result.
const KINDS: Array[String] = ["scan", "hero", "wisp", "match", "round", "rival"]


static func prepare(game: Dictionary) -> void:
	var good: Array[Dictionary] = []
	for one: Variant in game["errands"] if game.get("errands") is Array else []:
		if one is Dictionary and _makes_sense(one) and good.size() < COUNT:
			good.append(one)
	game["errands"] = good
	while good.size() < COUNT:
		good.append(_make(game, ""))


static func _makes_sense(one: Dictionary) -> bool:
	if str(one.get("kind")) not in KINDS:
		return false
	for key: String in ["need", "have", "pay"]:
		if not (one.get(key) is int or one.get(key) is float):
			return false
		one[key] = maxi(0, int(one[key]))
	var what := str(one.get("what", ""))
	match str(one["kind"]):
		"hero": return StringName(what) in Heroes.WILD
		"round": return what.is_valid_int() and int(what) >= 0 and int(what) < Elements.NAMES.size()
		"rival": return Rivals.get_rival(StringName(what)) != null
	return true


static func words(one: Dictionary) -> String:
	var what := str(one["what"])
	match str(one["kind"]):
		"scan": return Lang.t("Zeskanuj %d istoty") % one["need"]
		"hero": return Lang.t("Zeskanuj konkretną istotę: %s") % Heroes.get_hero(StringName(what)).title
		"wisp": return Lang.t("Złap w dolinie echo umiejętności")
		"match": return Lang.t("Wygraj mecz z kimkolwiek")
		"round": return Lang.t("Wygraj %d rundy meczu bohaterem żywiołu: %s") % [one["need"], Elements.title(int(what) as Elements.Kind).to_lower()]
		_: return Lang.t("Zagraj cały mecz, nieważne z jakim wynikiem. Czeka: %s") % Rivals.get_rival(StringName(what)).title


static func done(one: Dictionary) -> bool:
	return int(one["have"]) >= int(one["need"])


static func done_count(game: Dictionary) -> int:
	return (game.get("errands", []) as Array).filter(func(one: Dictionary) -> bool: return done(one)).size()


## Something happened; `what` = the hero, the element or the rival.
static func note(game: Dictionary, kind: String, what := "") -> void:
	for one: Dictionary in game.get("errands", []):
		if one["kind"] == kind and (str(one["what"]) == "" or str(one["what"]) == what):
			one["have"] = mini(int(one["need"]), int(one["have"]) + 1)


## Pays for a finished one and puts a new one in its place. Returns the pay, 0 = not finished.
static func collect(game: Dictionary, i: int) -> int:
	var one: Dictionary = game["errands"][i]
	if not done(one):
		return 0
	Trade.earn(game, one["pay"])
	game["errands"][i] = _make(game, str(one["kind"]))
	return one["pay"]


static func change(game: Dictionary, i: int) -> void:
	if not done(game["errands"][i]):
		game["errands"][i] = _make(game, str(game["errands"][i]["kind"]))


## Only what the player can do now; never of a kind that is already there, nor `not_kind`.
static func _make(game: Dictionary, not_kind: String) -> Dictionary:
	var kinds := KINDS.duplicate()
	kinds.erase(not_kind)
	for one: Dictionary in game["errands"]:
		kinds.erase(str(one["kind"]))
	if Collection.missing(game, [Cards.Type.SKILL]).is_empty():
		kinds.erase("wisp")
	var kind: String = kinds.pick_random()
	match kind:
		"scan": return _errand(kind, "", 3, 40)
		"hero": return _errand(kind, String(Heroes.WILD.pick_random()), 1, 40)
		"wisp": return _errand(kind, "", 1, 30)
		"match": return _errand(kind, "", 1, 40)
		"round":
			var elements := {}
			for id: StringName in Collection.team(game):
				for element: Elements.Kind in Heroes.get_hero(id).elements:
					elements[element] = true
			return _errand(kind, str(elements.keys().pick_random()), 2, 60)
		_: return _errand(kind, String(Rivals.open_ones(game).pick_random().id), 1, 40)


static func _errand(kind: String, what: String, need: int, pay: int) -> Dictionary:
	return {"kind": kind, "what": what, "need": need, "have": 0, "pay": pay}
