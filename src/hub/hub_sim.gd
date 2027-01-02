class_name HubSim
extends RefCounted
## The rules of walking in the town on the back of the colossus: where things stand, where one can go, who walks there too.
## No graphics. tools/blender/make_hub.py reads the constants between the two lines below, so the model always agrees.

const STEP := 1.0 / 60.0
const BODY := 0.45
const SPEED := 6.0
## How close one has to come to talk.
const TALK := 3.0

# --- PLAN (x to the right, y towards the camera, meters)
## Half of the plateau.
const HALF := Vector2(24.0, 16.5)
const SQUARE := 6.6
const PLACES: Dictionary[StringName, Vector2] = {
	&"fire": Vector2(0.0, 0.0), &"stall": Vector2(-7.4, -9.0), &"tent": Vector2(0.6, -11.4), &"tower": Vector2(8.8, -10.4),
	&"tree": Vector2(-14.2, -1.6), &"arena": Vector2(14.2, 0.2), &"dock": Vector2(13.4, 15.0), &"neck": Vector2(20.0, -8.6),
}
## Half-round terraces that wait for the districts of the six kingdoms, in the order of Elements.Kind.
const TERRACES: Array[Vector2] = [Vector2(23.8, 5.4), Vector2(-24.4, 2.6), Vector2(-9.6, 16.0), Vector2(5.0, -17.0), Vector2(1.6, 17.3), Vector2(-12.6, -14.9)]
const TERRACE := 3.1
## Half of the wooden deck around the place of the dock.
const DECK := Vector2(3.0, 2.7)
## Homes: x, y, turn in degrees.
const HOUSES: Array[Vector3] = [Vector3(-18.2, 7.4, 28.0), Vector3(-12.8, 9.4, 14.0), Vector3(-8.6, 11.0, -6.0), Vector3(-4.6, 11.5, 5.0), Vector3(1.9, 11.4, -4.0), Vector3(6.0, 10.5, -14.0)]
## Ways of stone; where two of them have the same point one can turn.
const PATHS: Array[Array] = [
	[Vector2(0.0, -6.4), Vector2(0.6, -8.4)],
	[Vector2(-4.5, -4.5), Vector2(-7.0, -5.6), Vector2(-12.0, -6.0), Vector2(-12.6, -12.2)],
	[Vector2(4.5, -4.5), Vector2(5.0, -7.4), Vector2(5.0, -14.4)],
	[Vector2(5.0, -7.4), Vector2(8.8, -7.6), Vector2(14.5, -7.6), Vector2(18.8, -8.0)],
	[Vector2(6.4, 0.6), Vector2(9.0, 1.4)],
	[Vector2(4.5, 4.5), Vector2(9.6, 7.8), Vector2(13.4, 12.6)],
	[Vector2(9.6, 7.8), Vector2(17.0, 7.0), Vector2(21.4, 5.4)],
	[Vector2(0.0, 6.4), Vector2(-1.4, 8.6), Vector2(-1.4, 14.2), Vector2(-7.6, 14.5)],
	[Vector2(-4.5, 4.5), Vector2(-9.6, 5.6), Vector2(-15.0, 4.2), Vector2(-21.8, 2.6)],
	[Vector2(-6.4, 0.0), Vector2(-10.6, -0.6)],
]
## Things one cannot walk through: x, y, radius.
const SOLID: Array[Vector3] = [
	Vector3(0.0, 0.0, 1.75), Vector3(-8.8, -9.3, 1.9), Vector3(-6.0, -9.3, 1.9), Vector3(0.6, -11.8, 2.7), Vector3(8.8, -10.9, 1.9),
	Vector3(-14.2, -1.6, 2.3), Vector3(14.2, 0.2, 4.5), Vector3(15.3, 13.4, 0.6), Vector3(11.2, 16.9, 0.6),
]
## Lamp posts (each one is solid too).
const LAMPS: Array[Vector2] = [Vector2(-3.3, -7.4), Vector2(3.0, -7.7), Vector2(7.5, 4.2), Vector2(-7.5, 3.9), Vector2(-10.6, 2.0), Vector2(10.8, -6.3), Vector2(10.9, 11.2), Vector2(-3.0, 9.0), Vector2(18.9, 4.9), Vector2(-15.0, -8.0), Vector2(17.6, -10.2), Vector2(-18.6, 1.0)]
# --- END OF PLAN

## The square has a low wall with eight gates.
const GATES := 8
const GATE_WIDE := 1.5
const LOOKOUT := Vector2(20.4, -9.2)


## Somebody who lives here and goes for walks.
class Walker:
	extends RefCounted
	var id: StringName
	var at := Vector2.ZERO
	var before := Vector2.ZERO
	var facing := Vector2.DOWN
	var goal := Vector2.ZERO
	var from := Vector2.INF
	var rest := 0.0
	## Keeps to this side of the way, so that two of them can pass.
	var aside := Vector2.ZERO


## Somewhere one can stop and do something.
class Spot:
	extends RefCounted
	var id: StringName
	var at := Vector2.ZERO
	var reach := TALK


var at := Vector2(0.0, 3.6)
var before := at
var facing := Vector2.DOWN
var move := Vector2.ZERO
var time := 0.0
var walkers: Array[Walker] = []
var spots: Array[Spot] = []
var _solid: Array[Vector3] = []
var _ways: Dictionary[Vector2, Array] = {}
var _dice := RandomNumberGenerator.new()


func _init(people: Array[StringName], luck := 0) -> void:
	_dice.seed = luck if luck else randi()
	_solid = solids()
	for path: Array in PATHS:
		for i: int in path.size() - 1:
			_join(path[i], path[i + 1])
	# around the fire, from gate to gate
	for i: int in GATES:
		var a := _gate(i)
		_join(a * 0.68, _gate(i + 1) * 0.68)
		for path: Array in PATHS:
			if (path[0] as Vector2).distance_to(a * 6.4 / SQUARE) < 1.2:
				_join(a * 0.68, path[0])
	for id: StringName in people:
		var one := Walker.new()
		one.id = id
		one.goal = _free_corner()
		one.at = one.goal
		one.before = one.at
		one.rest = _dice.randf_range(0.5, 6.0)
		one.facing = Vector2.from_angle(_dice.randf_range(0.3, 2.8))
		walkers.append(one)


static func _gate(i: int) -> Vector2:
	return Vector2.from_angle(i * TAU / GATES) * SQUARE


## Everything that stands in the way, the low walls too.
static func solids() -> Array[Vector3]:
	var all: Array[Vector3] = SOLID.duplicate()
	for house: Vector3 in HOUSES:
		var along := Vector2.from_angle(deg_to_rad(house.z))
		for side: float in [-0.75, 0.75]:
			all.append(Vector3(house.x + along.x * side, house.y + along.y * side, 1.5))
	for lamp: Vector2 in LAMPS:
		all.append(Vector3(lamp.x, lamp.y, 0.25))
	for i: int in 96:
		var way := Vector2.from_angle(i * TAU / 96.0)
		var spot := way * (SQUARE + 0.25)
		var open := false
		for g: int in GATES:
			open = open or spot.distance_to(_gate(g)) < GATE_WIDE
		if not open:
			all.append(Vector3(spot.x, spot.y, 0.3))
	return all


func _join(a: Vector2, b: Vector2) -> void:
	for pair: Array in [[a, b], [b, a]]:
		if not _ways.has(pair[0]):
			_ways[pair[0]] = []
		_ways[pair[0]].append(pair[1])


func _free_corner() -> Vector2:
	var all: Array[Vector2] = _ways.keys()
	for i: int in 40:
		var spot := all[_dice.randi() % all.size()]
		var ok := spot.distance_to(at) > 2.5
		for one: Walker in walkers:
			ok = ok and spot.distance_to(one.goal) > 3.0
		if ok:
			return spot
	return all[0]


func step() -> void:
	time += STEP
	before = at
	if move.length() > 0.05:
		facing = move.normalized()
		var next := at + move.limit_length(1.0) * SPEED * STEP
		for one: Walker in walkers:  # nobody walks through a hero, one slides past them
			var off := next - one.at
			if off.length() < 0.8 and off.dot(move) < 0.0:
				next = one.at + (off.normalized() + off.orthogonal().normalized() * 0.12).normalized() * 0.8
		at = settle(next)
	for one: Walker in walkers:
		_stroll(one)


func _stroll(one: Walker) -> void:
	one.before = one.at
	if one.at.distance_to(at) < 2.4:  # stops to look at the keeper
		one.facing = one.facing.slerp((at - one.at).normalized(), 0.08) if one.at != at else one.facing
		one.rest = maxf(one.rest, 0.8)
		return
	if one.rest > 0.0:
		one.rest -= STEP
		return
	var to := one.goal + one.aside - one.at
	if to.length() < 0.12:
		var next: Array = _ways[one.goal].filter(func(spot: Vector2) -> bool: return spot != one.from)
		if next.is_empty() or _dice.randf() < 0.3:
			one.rest = _dice.randf_range(2.0, 8.0)
		if next.is_empty():
			next = _ways[one.goal]
		one.from = one.goal
		one.goal = next[_dice.randi() % next.size()]
		one.aside = (one.goal - one.from).normalized().orthogonal() * 0.55
		return
	one.facing = one.facing.slerp(to.normalized(), 0.14)
	one.at += to.normalized() * minf(1.7 * STEP, to.length())


## The closest place where one can stand.
func settle(spot: Vector2) -> Vector2:
	for turn: int in 3:
		for s: Vector3 in _solid:
			var off := spot - Vector2(s.x, s.y)
			var near := s.z + BODY
			if off.length_squared() < near * near:
				spot = Vector2(s.x, s.y) + (off.normalized() if off != Vector2.ZERO else Vector2.DOWN) * near
		spot = _inside(spot)
	return spot


## The plateau, its terraces and the deck.
static func _inside(spot: Vector2) -> Vector2:
	var half := HALF - Vector2.ONE * (BODY + 0.55)
	var far := Vector2(spot.x / half.x, spot.y / half.y).length()
	if far <= 1.0:
		return spot
	var best := spot / far
	var dock: Vector2 = PLACES[&"dock"]
	var deck := DECK - Vector2.ONE * (BODY + 0.1)
	var tries: Array[Vector2] = [spot.clamp(dock - deck, dock + deck)]
	for t: Vector2 in TERRACES:
		tries.append(t + (spot - t).limit_length(TERRACE - BODY - 0.45))
	for one: Vector2 in tries:
		if one.distance_squared_to(spot) < best.distance_squared_to(spot):
			best = one
	return best


static func is_free(spot: Vector2) -> bool:
	for s: Vector3 in solids():
		if spot.distance_to(Vector2(s.x, s.y)) < s.z:
			return false
	return _inside(spot).distance_to(spot) < 0.01


## Somebody stands here.
func add_solid(place: Vector2, wide := 0.4) -> void:
	_solid.append(Vector3(place.x, place.y, wide))


func add_spot(id: StringName, place: Vector2, reach := TALK) -> void:
	var spot := Spot.new()
	spot.id = id
	spot.at = place
	spot.reach = reach
	spots.append(spot)


## What can be done here: the id of a spot or of somebody who walks by, or "".
func near() -> StringName:
	var best := &""
	var closest := INF
	for spot: Spot in spots:
		var far := at.distance_to(spot.at) / spot.reach
		if far < 1.0 and far < closest:
			closest = far
			best = spot.id
	for one: Walker in walkers:
		var far := at.distance_to(one.at) / 2.4
		if far < 1.0 and far * 1.4 < closest:  # a merchant at the counter goes first
			closest = far * 1.4
			best = one.id
	return best
