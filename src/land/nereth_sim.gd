class_name NerethSim
extends KingdomSim
## The rules of Nereth, the kingdom of water: the sea breathes, and both of its states open something. At low tide one
## walks over the sand between the islands; at high tide the boats at the piers float and carry the keeper. The light of
## the lantern on a great conch turns the tide at once. Who stays on the sand too long is carried ashore by a wave.
## tools/blender/make_nereth.py reads the plan below.

# --- PLAN (x to the right, y towards the camera, meters)
## Half of the kingdom.
const NERETH := Vector2(58.0, 38.0)
const ARRIVE := Vector2(0.0, 32.5)
const WAY_HOME := Vector2(0.0, 30.0)
## The foot of the colossus: x, y, radius.
const FOOT := Vector3(0.0, 26.4, 2.4)
## Dry land: x, y, radius. Those that touch make one island.
const ISLANDS: Array[Vector3] = [
	Vector3(0.0, 30.5, 7.5), Vector3(-8.0, 30.5, 5.5), Vector3(9.0, 29.5, 5.5),
	Vector3(0.0, 4.0, 9.5), Vector3(-9.0, 1.0, 7.0), Vector3(9.0, 5.0, 7.5), Vector3(3.0, -4.5, 7.0),
	Vector3(-39.0, 7.0, 9.0), Vector3(-32.0, 11.0, 6.5), Vector3(-45.0, 1.5, 6.0),
	Vector3(38.0, 9.0, 11.5), Vector3(46.0, 5.0, 8.0), Vector3(33.0, 16.0, 6.5),
	Vector3(-34.0, -23.0, 9.0), Vector3(-26.0, -26.0, 6.5), Vector3(-42.5, -27.0, 6.0),
	Vector3(34.0, -25.0, 11.0), Vector3(45.0, -24.0, 6.0), Vector3(25.0, -28.0, 5.5),
	Vector3(0.0, -30.5, 6.0), Vector3(-6.0, -31.5, 4.5),
	Vector3(-48.5, 31.0, 5.5), Vector3(49.0, 30.0, 6.0),
]
## Sand that only low tide uncovers: middle lines, and half of its width.
const SANDS: Array[Array] = [
	[Vector2(-4.0, 27.0), Vector2(-6.5, 19.0), Vector2(-3.0, 10.0)],
	[Vector2(-14.0, 2.0), Vector2(-21.0, 6.5), Vector2(-29.0, 10.0)],
	[Vector2(15.0, 7.0), Vector2(22.0, 10.5), Vector2(31.0, 12.0)],
	[Vector2(-44.0, -2.0), Vector2(-46.5, -11.0), Vector2(-39.0, -18.0)],
	[Vector2(45.0, -1.0), Vector2(48.5, -10.0), Vector2(43.0, -20.0)],
	[Vector2(-8.0, -4.0), Vector2(-15.0, -12.5), Vector2(-25.0, -21.0)],
	[Vector2(8.0, -8.0), Vector2(16.0, -16.0), Vector2(25.0, -23.0)],
	[Vector2(-15.0, -12.5), Vector2(-22.0, -9.0), Vector2(-28.5, -5.5)],
	[Vector2(-45.0, 31.0), Vector2(-36.0, 33.5), Vector2(-27.5, 30.0)],
	[Vector2(42.0, 14.0), Vector2(46.0, 21.0), Vector2(49.0, 27.0)],
]
const WIDE_SAND := 2.6
## Piers: from the land to their ends, where a boat waits. Each pair belongs to one boat.
const PIERS: Array[Array] = [
	[Vector2(12.5, 27.0), Vector2(17.0, 24.0)], [Vector2(13.0, 8.5), Vector2(17.5, 14.5)],
	[Vector2(6.0, -9.0), Vector2(7.0, -14.5)], [Vector2(4.5, -27.5), Vector2(7.5, -23.0)],
	[Vector2(-37.0, 13.5), Vector2(-38.0, 19.0)], [Vector2(-47.0, 27.5), Vector2(-45.0, 23.5)],
	[Vector2(-13.5, -2.5), Vector2(-18.0, -2.0)], [Vector2(-34.0, 1.5), Vector2(-30.0, -0.5)],
	[Vector2(34.0, 0.5), Vector2(33.0, -4.5)], [Vector2(33.0, -16.0), Vector2(32.0, -11.5)],
]
const PIER_WIDE := 1.0
## The way of each boat over the sea, from the end of one pier to the other.
const BOATS: Array[Array] = [
	[Vector2(18.4, 23.2), Vector2(22.5, 21.0), Vector2(22.0, 17.5), Vector2(18.6, 15.8)],
	[Vector2(7.4, -16.2), Vector2(10.5, -18.5), Vector2(10.5, -21.0), Vector2(8.5, -21.6)],
	[Vector2(-38.4, 20.6), Vector2(-37.0, 24.5), Vector2(-40.0, 25.5), Vector2(-44.2, 22.0)],
	[Vector2(-19.6, -1.8), Vector2(-22.5, 0.5), Vector2(-26.0, 1.0), Vector2(-28.6, -1.2)],
	[Vector2(32.7, -6.1), Vector2(30.0, -7.5), Vector2(29.5, -9.0), Vector2(31.7, -9.9)],
]
## Great conches that turn the tide.
const CONCHES: Array[Vector2] = [Vector2(-7.0, 29.0), Vector2(-7.5, 6.0), Vector2(8.5, -1.0), Vector2(-35.0, 5.0), Vector2(33.0, 7.0), Vector2(-31.0, -18.5), Vector2(41.5, -27.5), Vector2(2.5, -32.0), Vector2(-50.5, 29.5), Vector2(51.0, 32.0)]
## Three old pearls: in a shell on the open sand, in the well of an island without a path, and in a shell one needs both tides for.
const PEARLS: Array[Vector2] = [Vector2(-28.0, -5.8), Vector2(-5.5, -32.0), Vector2(-27.5, 30.0)]
## The one that opens when the sea is high; the others want it low.
const HIGH_PEARL := 1
## The lighthouse: x, y, radius.
const TOWER := Vector3(2.0, -5.0, 2.6)
const NACREA := Vector2(-1.8, -1.6)
## A lake the tide does not reach: x, y, radius.
const LAKE := Vector3(34.0, -25.0, 6.0)
## Shell houses: x, y, turn in degrees.
const HOUSES: Array[Vector3] = [Vector3(-11.0, -2.0, 30.0), Vector3(10.5, 9.5, -25.0), Vector3(4.6, 10.6, 12.0), Vector3(-46.5, 4.5, 40.0), Vector3(45.5, 9.5, -35.0), Vector3(-28.0, -29.5, 15.0)]
const HOUSE := 2.4
## Solid parts of the wreck on the north-west: x, y, radius.
const WRECK: Array[Vector3] = [Vector3(-40.5, -27.5, 2.2), Vector3(-37.5, -28.8, 2.2), Vector3(-34.6, -30.0, 2.0)]
const OLD_LAMPS: Array[Vector2] = [Vector2(4.5, 29.5), Vector2(3.5, 6.5), Vector2(-33.5, 13.5), Vector2(44.0, 1.5), Vector2(-29.5, -24.5), Vector2(25.5, -27.5), Vector2(47.5, 32.5)]
const NERETH_HOMES: Dictionary[StringName, Vector2] = {
	&"perlosz": Vector2(-41.5, 9.5), &"rootusk": Vector2(-34.0, -23.0), &"tidara": Vector2(38.0, 10.0), &"benthra": Vector2(49.0, 28.0), &"rimvald": Vector2(34.0, -25.0),
}
## Ways of white sand, where nothing stands.
const WAYS: Array[Array] = [
	[Vector2(0, 33), Vector2(-4, 28), Vector2(-6.5, 19), Vector2(-3, 10), Vector2(-1, 4), Vector2(-1.8, 0)], [Vector2(-1, 4), Vector2(-9, 2), Vector2(-14, 2), Vector2(-21, 6.5), Vector2(-29, 10), Vector2(-40, 9)], [Vector2(-1, 4), Vector2(9, 5), Vector2(15, 7), Vector2(22, 10.5), Vector2(31, 12), Vector2(40, 9)],
	[Vector2(0, 33), Vector2(9, 29), Vector2(12.5, 27)], [Vector2(9, 5), Vector2(13, 8.5)], [Vector2(9, 5), Vector2(8, -8)], [Vector2(-9, 2), Vector2(-8, -4), Vector2(-15, -12.5), Vector2(-25, -21), Vector2(-33, -23)], [Vector2(8, -8), Vector2(16, -16), Vector2(25, -23), Vector2(27, -25)],
	[Vector2(-9, 2), Vector2(-13.5, -2.5)], [Vector2(-40, 9), Vector2(-34, 1.5)], [Vector2(-40, 9), Vector2(-37, 13.5)], [Vector2(-40, 9), Vector2(-44, -2), Vector2(-46.5, -11), Vector2(-39, -18), Vector2(-33, -23)], [Vector2(40, 9), Vector2(34, 0.5)], [Vector2(40, 9), Vector2(45, -1), Vector2(48.5, -10), Vector2(43, -20)],
	[Vector2(40, 9), Vector2(42, 14), Vector2(46, 21), Vector2(49, 27)], [Vector2(4.5, -27.5), Vector2(0, -30), Vector2(-3, -31)], [Vector2(-47, 27.5), Vector2(-48, 30), Vector2(-45, 31), Vector2(-36, 33.5), Vector2(-27.5, 30)],
]
## Groups of dark rocks: x, y, radius.
const ROCKS: Array[Vector3] = [Vector3(34.0, 19.4, 1.8), Vector3(48.4, 4.8, 1.0), Vector3(45.1, -27.2, 1.0), Vector3(-47.2, -26.0, 1.1), Vector3(13.5, 30.1, 1.1), Vector3(11.8, 2.0, 1.6), Vector3(-9.9, 34.7, 1.0), Vector3(45.6, 14.9, 1.1), Vector3(-40.9, -1.5, 1.2), Vector3(49.5, -0.2, 1.7), Vector3(-35.8, -15.7, 1.0), Vector3(-3.3, -27.8, 1.2), Vector3(-11.5, 4.6, 1.0), Vector3(48.3, -24.0, 1.6), Vector3(39.1, -0.7, 1.5), Vector3(-47.8, -1.4, 1.7), Vector3(-6.3, 9.4, 1.1), Vector3(32.0, -34.0, 1.5), Vector3(33.5, 13.9, 1.2), Vector3(27.3, -17.5, 1.1), Vector3(-40.1, -21.7, 1.1), Vector3(-39.1, 3.0, 1.4), Vector3(-23.9, -25.6, 1.0), Vector3(39.4, 19.3, 1.5)]
## Corals as big as trees.
const CORALS: Array[Vector2] = [Vector2(-42.9, -23.2), Vector2(42.0, -30.6), Vector2(42.3, -23.7), Vector2(-20.5, -24.3), Vector2(30.3, 9.4), Vector2(-12.4, 29.6), Vector2(21.4, -29.6), Vector2(-2.3, 36.3), Vector2(-32.0, 5.8), Vector2(10.3, 33.3), Vector2(21.6, -25.6), Vector2(44.9, 32.0), Vector2(28.5, 14.0), Vector2(-47.9, 33.9), Vector2(-1.3, 12.6), Vector2(5.7, -2.1), Vector2(-30.5, 14.0), Vector2(-2.4, -6.8), Vector2(39.5, 4.9), Vector2(-1.1, -34.4), Vector2(28.7, 17.9), Vector2(-32.5, -15.1), Vector2(5.2, 26.0), Vector2(38.6, -32.1), Vector2(2.0, 36.3), Vector2(-8.3, -29.4), Vector2(-49.2, 26.2), Vector2(3.0, 2.0), Vector2(38.9, 15.4), Vector2(27.5, -31.0), Vector2(30.1, 4.5), Vector2(50.6, 8.2), Vector2(-8.3, -34.0), Vector2(27.7, 9.0), Vector2(25.1, -30.2), Vector2(6.1, 2.7), Vector2(51.6, 5.0), Vector2(-36.8, 0.4), Vector2(-6.1, 0.2), Vector2(-6.2, 34.8), Vector2(30.3, 1.5), Vector2(47.6, -19.4), Vector2(44.7, -22.7), Vector2(8.2, 25.4), Vector2(30.5, -16.8), Vector2(39.7, -17.6), Vector2(-3.8, 6.2), Vector2(-22.7, -28.6), Vector2(-27.8, 14.0), Vector2(-28.0, -18.7), Vector2(-44.6, 33.4), Vector2(-53.3, 31.3), Vector2(-34.6, 15.9), Vector2(-6.1, -2.3), Vector2(-10.0, 26.6), Vector2(7.7, 31.7), Vector2(35.5, -33.7), Vector2(-43.4, -32.3)]
## Tall sea grass where one is not heard: x, y, radius.
const GRASS: Array[Vector3] = [Vector3(30.9, 15.8, 1.5), Vector3(5.1, 0.4, 1.4), Vector3(-4.5, 31.6, 1.5), Vector3(0.5, -26.9, 1.4), Vector3(0.4, 7.9, 1.7), Vector3(36.7, -16.4, 1.5), Vector3(-45.2, -28.7, 1.5), Vector3(-9.7, 31.2, 1.6), Vector3(36.3, 15.8, 1.4), Vector3(-51.1, 33.1, 1.6)]
# --- END OF PLAN

## The height of the land, of the sand between the islands and of the bottom; how far a beach falls on one meter.
const SAND := -1.0
const BOTTOM := -2.6
const BEACH := 0.36
const LOW_SEA := -1.32
const HIGH_SEA := -0.28
## One can wade so deep.
const WADE := 0.34
## Seconds: how long the sand is free, how long the boats float, how long the sea moves, and for how long the conches warn.
const DRY := 13.0
const FULL := 12.0
const MOVES := 4.0
const WARNS := 3.0
## Light on a conch until it sounds, and its rest afterwards.
const SOUNDS := 0.9
const CONCH_REST := 6.0
## Part of the light lost by whom the wave carries away.
const SOAKS := 0.2
const SAILS := 6.5
## How close to the end of a pier the boat takes one in, and from how far away it comes.
const BOARDS := 1.1
const CALLS := 6.0
## The deck of a boat over the sea.
const DECK := 0.22
## What Nacrea says, one thing after another.
const SAYS: Array[String] = [
	"Morze pożycza nam piasek dwa razy na minutę. Oddaj go na czas, a będziecie w zgodzie.",
	"Nie chce Ci się czekać na przypływ? Poświeć na wielką muszlę. Morze udaje, że to był jego pomysł.",
	"Łodzie? Same pływają. Kiedyś miały załogę, ale załoga za dużo gadała.",
	"Trzy stare perły zgasły, gdy zasnęła moja babka. Obudź je, a dam Ci płomień, który pamięta całe morze.",
	"Perlok mieszka na zachodzie. Udaje kamień, gdy świecisz za długo. Kiepsko, ale nie mów mu tego.",
	"Ta latarnia prowadzi statki do domu. Te w koralach? Nie posłuchały.",
]

enum Tide { LOW, RISES, HIGH, FALLS }


class Conch:
	extends RefCounted
	var at: Vector2
	var lit := 0.0
	var rest := 0.0


class Boat:
	extends RefCounted
	var route: Array[Vector2] = []
	var long := 0.0
	## The ends of its two piers, and where one stands after coming ashore.
	var ends: Array[Vector2] = []
	var shore: Array[Vector2] = []
	## By which pier it is, or from which it sails.
	var side := 0
	var sails := false
	## 0-1, always from the first pier to the second.
	var part := 0.0

	func at() -> Vector2:
		return spot(part)

	func way() -> Vector2:
		var ahead := (spot(minf(1.0, part + 0.02)) - spot(maxf(0.0, part - 0.02))).normalized()
		return ahead if side == 0 else -ahead

	func spot(where: float) -> Vector2:
		var left := where * long
		for i: int in route.size() - 1:
			var far := route[i].distance_to(route[i + 1])
			if left <= far or i == route.size() - 2:
				return route[i].lerp(route[i + 1], minf(1.0, left / far))
			left -= far
		return route[0]


var tide := Tide.LOW
## Until the sea begins to move; while it moves, `full` changes: 0 = low, 1 = high.
var wait := DRY
var full := 0.0
var sea := LOW_SEA
var conches: Array[Conch] = []
var boats: Array[Boat] = []
## The boat the keeper sits in, or null.
var aboard: Boat
## Stepping out of a boat does not put one right back in.
var _ashore := true
var _warned := false
var _shore: Array[Vector2] = []

const _CELL := 1.0
const _MARGIN := 16.0
static var _heights: PackedFloat32Array = []
static var _wide := 0
static var _deep := 0


func _plan() -> void:
	half = NERETH
	start = ARRIVE
	ladder = WAY_HOME
	homes = NERETH_HOMES
	secret_spots = PEARLS
	pond = LAKE


func _build() -> void:
	if _heights.is_empty():
		_measure()
	rocks = [FOOT]
	rocks.append_array(ROCKS)
	rocks.append_array(WRECK)
	rocks.append(TOWER)
	for spot: Vector2 in CORALS:
		trees.append(Vector3(spot.x, spot.y, 0.5))
	bushes = GRASS.duplicate()
	for spot: Vector2 in OLD_LAMPS:
		lamps.append(Vector3(spot.x, spot.y, 1))
	solid = [Vector3(NACREA.x, NACREA.y, 0.6)]
	for house: Vector3 in HOUSES:
		solid.append(Vector3(house.x, house.y, HOUSE))
	for spot: Vector2 in PEARLS:
		solid.append(Vector3(spot.x, spot.y, 1.1))
	for spot: Vector2 in CONCHES:
		var conch := Conch.new()
		conch.at = spot
		conches.append(conch)
		solid.append(Vector3(spot.x, spot.y, 0.8))
	for i: int in BOATS.size():
		var boat := Boat.new()
		boat.route.assign(BOATS[i])
		for k: int in boat.route.size() - 1:
			boat.long += boat.route[k].distance_to(boat.route[k + 1])
		for pier: Array in [PIERS[i * 2], PIERS[i * 2 + 1]]:
			var root: Vector2 = pier[0]
			var end: Vector2 = pier[1]
			boat.ends.append(end)
			boat.shore.append(end + (root - end).normalized() * 2.6)
		boats.append(boat)
	for x: int in range(-28, 29):
		for y: int in range(-18, 19):
			var spot := Vector2(x, y) * 2.0
			if ground(spot) > -0.05 and super.keep_in(spot, BODY + 0.1, false).distance_to(spot) < 0.01:
				_shore.append(spot)


## The heights of the whole kingdom on a grid, once; what follows only reads them.
static func _measure() -> void:
	_wide = int((NERETH.x + _MARGIN) * 2.0 / _CELL) + 1
	_deep = int((NERETH.y + _MARGIN) * 2.0 / _CELL) + 1
	_heights.resize(_wide * _deep)
	for j: int in _deep:
		for i: int in _wide:
			_heights[j * _wide + i] = height(Vector2(i, j) * _CELL - NERETH - Vector2.ONE * _MARGIN)


## The land without piers, straight from the plan. make_nereth.py counts the same.
static func height(spot: Vector2) -> float:
	var off := 99.0
	for one: Vector3 in ISLANDS:
		off = minf(off, Vector2(one.x, one.y).distance_to(spot) - one.z)
	var high := clampf(-off * BEACH, BOTTOM, 0.0)
	if high < SAND:
		for line: Array in SANDS:
			for i: int in line.size() - 1:
				var far := Geometry2D.get_closest_point_to_segment(spot, line[i], line[i + 1]).distance_to(spot) - WIDE_SAND
				if far < 3.0:
					high = maxf(high, lerpf(SAND, BOTTOM, smoothstep(0.0, 3.0, far)))
	elif high >= 0.0:
		high = -0.35 * smoothstep(LAKE.z, LAKE.z - 2.0, Vector2(LAKE.x, LAKE.y).distance_to(spot))
	return high


## The height of the ground here, piers too.
func ground(spot: Vector2) -> float:
	return 0.0 if pier_at(spot) >= 0 else bed(spot)


## The same without the piers.
func bed(spot: Vector2) -> float:
	var x := clampf((spot.x + NERETH.x + _MARGIN) / _CELL, 0.0, _wide - 1.001)
	var y := clampf((spot.y + NERETH.y + _MARGIN) / _CELL, 0.0, _deep - 1.001)
	var i := int(y) * _wide + int(x)
	return lerpf(lerpf(_heights[i], _heights[i + 1], x - int(x)), lerpf(_heights[i + _wide], _heights[i + _wide + 1], x - int(x)), y - int(y))


func pier_at(spot: Vector2, more := 0.0) -> int:
	for i: int in PIERS.size():
		if Geometry2D.get_closest_point_to_segment(spot, PIERS[i][0], PIERS[i][1]).distance_to(spot) < PIER_WIDE + more:
			return i
	return -1


## Too deep to stand here?
func deep(spot: Vector2, more := 0.0) -> bool:
	return sea - ground(spot) > WADE + more


## Where the feet are: on the ground, or in the water of those who swim.
func floor_at(spot: Vector2) -> float:
	if not floes.is_empty() and spot.distance_to(Vector2(LAKE.x, LAKE.y)) < LAKE.z:
		return 0.0  # on the ice
	return maxf(ground(spot), sea - WADE)


func keep_in(spot: Vector2, body: float, bodies: bool) -> Vector2:
	spot = super(spot, body, bodies)
	for i: int in 4:
		if not deep(spot):
			break
		var pier := pier_at(spot, 0.6)
		if pier >= 0:  # over its edge
			var on := Geometry2D.get_closest_point_to_segment(spot, PIERS[pier][0], PIERS[pier][1])
			spot = on + (spot - on).limit_length(PIER_WIDE - 0.02)
			break
		var up := Vector2(bed(spot + Vector2(0.5, 0)) - bed(spot - Vector2(0.5, 0)), bed(spot + Vector2(0, 0.5)) - bed(spot - Vector2(0, 0.5)))
		if up.length() < 0.06:
			break
		spot += (up.normalized() * ((sea - WADE - bed(spot)) / up.length() + 0.002)).limit_length(1.0)
	return spot.clamp(-half, half)


## Light may come from the water; the others stay where one can stand.
func _walk(c: Creature, next: Vector2) -> Vector2:
	return next.clamp(-half, half) if c.wisp else keep_in(next, 0.6, false)


## She races around her island, not out to the sea.
func _tidara(c: Creature) -> void:
	super(c)
	if c.running and deep(c.at + c.goal_way * 3.5):
		c.goal_way = Vector2.from_angle(rotate_toward(c.goal_way.angle(), (c.home - c.at).angle(), 5.0 * STEP))
		c.goal = c.at + c.goal_way


func step() -> void:
	_step_tide()
	for conch: Conch in conches:
		conch.rest = maxf(0.0, conch.rest - STEP)
		conch.lit = conch.lit + STEP / SOUNDS if conch.rest <= 0.0 and shines_on(conch.at) else maxf(0.0, conch.lit - STEP)
		if conch.lit >= 1.0:
			conch.lit = 0.0
			for other: Conch in conches:
				other.rest = CONCH_REST
			turn_tide()
			_tell("conch", {"at": conch.at, "rises": tide == Tide.RISES})
	for boat: Boat in boats:
		_step_boat(boat)
	super()


func _step_tide() -> void:
	if tide == Tide.RISES or tide == Tide.FALLS:
		full = move_toward(full, 1.0 if tide == Tide.RISES else 0.0, STEP / MOVES)
		if full == (1.0 if tide == Tide.RISES else 0.0):
			tide = Tide.HIGH if tide == Tide.RISES else Tide.LOW
			wait = FULL if tide == Tide.HIGH else DRY
			_warned = false
	else:
		wait -= STEP
		if tide == Tide.LOW and wait <= WARNS and not _warned:
			_warned = true
			_tell("warns", {"at": at})
		if wait <= 0.0:
			turn_tide()
	sea = lerpf(LOW_SEA, HIGH_SEA, smoothstep(0.0, 1.0, full))


## The sea begins to go the other way.
func turn_tide() -> void:
	tide = Tide.RISES if tide in [Tide.LOW, Tide.FALLS] else Tide.FALLS
	_tell("rises" if tide == Tide.RISES else "falls", {"at": at})


## Do the boats float high enough to step in?
func afloat() -> bool:
	return full > 0.8


func _step_boat(boat: Boat) -> void:
	if boat.sails:
		boat.part = clampf(boat.part + (STEP if boat.side == 0 else -STEP) * SAILS / boat.long, 0.0, 1.0)
		if boat.part == (1.0 if boat.side == 0 else 0.0):
			boat.sails = false
			boat.side = 1 - boat.side
			if aboard == boat:
				aboard = null
				_ashore = false
				at = boat.at()
				_fly(boat.shore[boat.side], 0.7)
		return
	if not afloat() or flight or aboard:
		return
	if at.distance_to(boat.ends[boat.side]) < BOARDS:
		if _ashore:
			boat.sails = true
			aboard = boat
			_tell("boards", {"at": boat.at()})
	elif at.distance_to(boat.ends[1 - boat.side]) < CALLS:
		boat.sails = true
		_tell("sails", {"at": boat.at()})


func _step_keeper() -> void:
	if flight:
		var base := lerpf(maxf(floor_at(flight.from), sea), floor_at(flight.to), flight.part)
		_step_flight()
		if flight:
			air += base - floor_at(at)
		return
	if aboard:
		move = Vector2.ZERO
		push = Vector2.ZERO
		super()
		at = aboard.at()
		facing = aboard.way()
		noise = 0.0
		air = sea + DECK - floor_at(at)
		return
	super()
	air = 0.0
	if not _ashore and boats.all(func(b: Boat) -> bool: return b.ends.all(func(end: Vector2) -> bool: return end.distance_to(at) > BOARDS + 0.8)):
		_ashore = true
	if deep(at, 0.03):
		if not deep(before, 0.03):
			at = before
			return
		energy = maxf(0.0, energy - ENERGY * SOAKS)
		_tell("swept", {"at": at})
		_ashore = false  # a pier is a shore too; the boat there waits until one comes back to it
		_fly(_nearest_shore(at), 1.0)


func _nearest_shore(from: Vector2) -> Vector2:
	var best := _shore[0]
	for spot: Vector2 in _shore:
		if spot.distance_squared_to(from) < best.distance_squared_to(from):
			best = spot
	return best


func secret_open(which: int) -> bool:
	return full > 0.75 if which == HIGH_PEARL else full < 0.3


func _thing_to_light() -> Vector2:
	if _target and _target.progress > 0.0:
		return Vector2.INF
	var best := _secret_to_light(REACH - 1.0)
	var within := at.distance_to(best) if best.is_finite() else 6.0
	for conch: Conch in conches:
		if conch.rest <= 0.0 and at.distance_to(conch.at) < within:
			within = at.distance_to(conch.at)
			best = conch.at
	return best


func thing_near() -> Dictionary:
	if at.distance_to(NACREA) < 4.2:
		return {"title": "Nacrea", "words": SAYS[int(time / 8.0) % SAYS.size()], "color": Color("#9af0e4"), "far": at.distance_to(NACREA)}
	for i: int in secrets.size():
		if at.distance_to(PEARLS[i]) < 7.0:
			return {"title": "Stara perła", "words": "Świeci jak za czasów babki Nacrei." if secrets[i] >= 1.0 else "Oświetl ją latarnią, aż się obudzi." if secret_open(i) else "Muszla otwiera się przy wysokiej wodzie." if i == HIGH_PEARL else "Muszla otwiera się, gdy morze odejdzie.", "color": Color("#ffd8f0"), "far": at.distance_to(PEARLS[i])}
	for boat: Boat in boats:
		for end: Vector2 in boat.ends:
			if at.distance_to(end) < 3.5 and aboard == null:
				return {"title": "Łódź bez załogi", "words": "Stań na końcu pomostu, a łódź Cię zabierze." if afloat() else "Woda jest za nisko. Poczekaj na przypływ albo poświeć na wielką muszlę.", "color": Color("#ffd9a0"), "far": at.distance_to(end)}
	for conch: Conch in conches:
		if at.distance_to(conch.at) < 5.0:
			return {"title": Lang.t("Wielka muszla"), "words": "Jeszcze szumi. Daj jej chwilę." if conch.rest > 0.0 else "Oświetl ją latarnią, a morze ruszy do brzegu." if tide in [Tide.LOW, Tide.FALLS] else "Oświetl ją latarnią, a morze zacznie odchodzić.", "color": Color("#ffc8b0"), "far": at.distance_to(conch.at)}
	return {}


## All three on the big island in the middle: the clock of Fulmi does not wait for the sea.
func _lose_parcels() -> void:
	parcels.clear()
	carried = 0
	clock = 0.0
	for i: int in 400:
		var spot := Vector2.from_angle(_dice.randf() * TAU) * _dice.randf_range(3.0, 14.0) + Vector2(0, 3)
		if parcels.size() < PARCELS and bed(spot) >= -0.02 and keep_in(spot, 0.9, true).distance_to(spot) < 0.1 and parcels.all(func(other: Vector2) -> bool: return other.distance_to(spot) > 6.0):
			parcels.append(spot)


func _free_spot(from_start: float) -> Vector2:
	for i: int in 400:
		var spot := Vector2(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1)) * (half - Vector2(5, 5))
		if spot.distance_to(start) > from_start and bed(spot) >= -0.02 and absf(spot.y + 30.5) > 6.5 and keep_in(spot, 1.2, false).distance_to(spot) < 0.1 \
				and creatures.all(func(c: Creature) -> bool: return spot.distance_to(c.home) > 9.0):
			return spot
	return Vector2(6, 6)
