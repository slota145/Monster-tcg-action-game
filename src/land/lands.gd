class_name Lands
extends RefCounted
## Where the colossus can go: the neutral valley and the kingdoms of the six elements. In the save: "land" = where it
## stands now, "lands" = {id: {"hearths": which secrets were found}} of the kingdoms that have been visited.

const VALLEY: StringName = &"valley"
const CYNDRA: StringName = &"cyndra"
const NERETH: StringName = &"nereth"
## What a secret is worth, in sparks.
const SECRET := 60
## The flame of the lantern for all three secrets of a kingdom.
const FLAMES: Dictionary[StringName, StringName] = {CYNDRA: &"zar", NERETH: &"perla"}


class Land:
	extends RefCounted
	var id: StringName
	var element: Elements.Kind
	var title: String:
		get: return Lang.t(title)
	var about: String:
		get: return Lang.t(about)
	## Can one go there yet?
	var ready: bool
	func _init(name_id: StringName, kind: Elements.Kind, words: String, more: String, done: bool) -> void:
		id = name_id
		element = kind
		title = words
		about = more
		ready = done

	func picture() -> Texture2D:
		return load("res://assets/lands/%s.jpg" % id)


static var _all: Array[Land] = []


static func all() -> Array[Land]:
	if _all.is_empty():
		var e := Elements.Kind
		_all = [
			Land.new(VALLEY, e.NONE, "Dolina Szeptów", "Spokojna kraina u stóp kolosa. Zagląda tu każdy, kto akurat przechodzi.", true),
			Land.new(CYNDRA, e.FIRE, "Cyndra", "Królestwo ognia. Lawa oddycha: gdy stygnie, otwiera przejścia. Żyją tu bohaterowie ognia.", true),
			Land.new(NERETH, e.WATER, "Nereth", "Królestwo wody. Odpływ odsłania dno, przypływ unosi łodzie. Żyją tu bohaterowie wody.", true),
			Land.new(&"earth", e.EARTH, "", "", false),
			Land.new(&"air", e.AIR, "", "", false),
			Land.new(&"light", e.LIGHT, "", "", false),
			Land.new(&"dark", e.DARK, "", "", false),
		]
	return _all


static func get_land(id: StringName) -> Land:
	for one: Land in all():
		if one.id == id:
			return one
	return null


static func prepare(game: Dictionary) -> void:
	var here := get_land(StringName(str(game.get("land", ""))))
	game["land"] = String(here.id if here and here.ready else VALLEY)
	var old: Dictionary = game["lands"] if game.get("lands") is Dictionary else {}
	var now := {}
	for one: Land in all():
		if old.get(String(one.id)) is Dictionary and one.ready:
			var found: Array[int] = []
			var list: Variant = (old[String(one.id)] as Dictionary).get("hearths", [])
			for i: Variant in list if list is Array else []:
				if (i is int or i is float) and int(i) in range(3) and int(i) not in found:
					found.append(int(i))
			now[String(one.id)] = {"hearths": found}
	game["lands"] = now


## Which terrace of the town belongs to a kingdom.
static func terrace(id: StringName) -> int:
	return get_land(id).element - Elements.Kind.FIRE


## The first trip belongs to the valley, where the lantern is explained.
static func open(game: Dictionary) -> bool:
	return int(game.get("trips", 0)) > 0


static func here(game: Dictionary) -> StringName:
	return StringName(str(game.get("land", VALLEY)))


static func visited(game: Dictionary, id: StringName) -> bool:
	return (game.get("lands", {}) as Dictionary).has(String(id))


static func visit(game: Dictionary, id: StringName) -> void:
	game["land"] = String(id)
	if not visited(game, id):
		game["lands"][String(id)] = {"hearths": []}


static func secrets(game: Dictionary, id: StringName) -> Array:
	return game["lands"][String(id)]["hearths"] if visited(game, id) else []


## A secret of a kingdom shines again. Returns true when it was the last one.
static func kindle(game: Dictionary, id: StringName, which: int) -> bool:
	var found := secrets(game, id)
	if which in found:
		return false
	found.append(which)
	Trade.earn(game, SECRET)
	if found.size() < 3:
		return false
	if not Trade.has_look(game, FLAMES[id]):
		game["looks"].append(String(FLAMES[id]))
	return true
