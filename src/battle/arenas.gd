class_name Arenas
extends RefCounted
## Places to fight. Each helps one element a little and has its own rocks and bushes.

const BOOST := 1.1


class Arena:
	extends RefCounted
	var id: StringName
	var title: String:
		get: return Lang.t(title)
	var element: Elements.Kind
	var ground: Color
	var walls: Color
	## x, y = middle, z = radius
	var rocks: Array[Vector3]
	var bushes: Array[Vector3]


const IDS: Array[StringName] = [&"plac", &"kuznia", &"rafa", &"urwisko", &"kamienny_sad", &"zegar", &"dziupla"]

static var _made: Dictionary[StringName, Arena] = {}


static func get_arena(id: StringName) -> Arena:
	if _made.is_empty():
		var a: Array[Vector3] = [Vector3(-4.2, -4.4, 1.2), Vector3(4.2, 4.4, 1.2), Vector3(0, 0, 1.0), Vector3(-7.4, 3.0, 0.9), Vector3(7.4, -3.0, 0.9)]
		var b: Array[Vector3] = [Vector3(-3.6, 0, 1.1), Vector3(3.6, 0, 1.1), Vector3(0, -5.2, 1.0), Vector3(0, 5.2, 1.0)]
		var c: Array[Vector3] = [Vector3(-6.0, -3.4, 1.0), Vector3(-6.0, 3.4, 1.0), Vector3(6.0, -3.4, 1.0), Vector3(6.0, 3.4, 1.0), Vector3(0, -2.6, 0.8), Vector3(0, 2.6, 0.8)]
		var leaves_a: Array[Vector3] = [Vector3(-3.4, 5.2, 1.9), Vector3(3.4, -5.2, 1.9), Vector3(10.6, 5.6, 1.7), Vector3(-10.6, -5.6, 1.7)]
		var leaves_b: Array[Vector3] = [Vector3(-8.6, 5.4, 1.9), Vector3(8.6, -5.4, 1.9)]
		var leaves_c: Array[Vector3] = [Vector3(0, -7.0, 1.8), Vector3(0, 7.0, 1.8), Vector3(-10.8, 0, 1.5), Vector3(10.8, 0, 1.5)]
		var e := Elements.Kind
		_add(&"plac", "Plac Latarni", e.NONE, Color("#5a5284"), Color("#6b5f94"), a, leaves_a)
		_add(&"kuznia", "Stygnąca Kuźnia", e.FIRE, Color("#6e4450"), Color("#8a4a48"), b, leaves_b)
		_add(&"rafa", "Sucha Rafa", e.WATER, Color("#3d6284"), Color("#4a86a0"), c, leaves_c)
		_add(&"urwisko", "Śpiewające Urwisko", e.AIR, Color("#4c7280"), Color("#6aa39c"), b, leaves_c)
		_add(&"kamienny_sad", "Kamienny Sad", e.EARTH, Color("#66604f"), Color("#8c7a58"), c, leaves_a)
		_add(&"zegar", "Słoneczny Zegar", e.LIGHT, Color("#7c6f68"), Color("#b09a6c"), a, leaves_c)
		_add(&"dziupla", "Bezdenna Dziupla", e.DARK, Color("#42355f"), Color("#5a3f80"), c, leaves_b)
	return _made[id]


static func _add(id: StringName, title: String, element: Elements.Kind, ground: Color, walls: Color, rocks: Array[Vector3], bushes: Array[Vector3]) -> void:
	var arena := Arena.new()
	arena.id = id
	arena.title = title
	arena.element = element
	arena.ground = ground
	arena.walls = walls
	arena.rocks = rocks
	arena.bushes = bushes
	_made[id] = arena
