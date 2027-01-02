class_name CyndraSim
extends LandSim
## The rules of Cyndra, the kingdom of fire: the same as in the valley, and the lava breathes. Most of the time it flows
## and nobody crosses it but the creatures of fire; then it cools, and the plates at the fords carry everyone. A bell of
## the Embari makes it cool at once when the lantern shines on it. tools/blender/make_cyndra.py reads the plan below.

# --- PLAN (x to the right, y towards the camera, meters)
## Half of the kingdom.
const CYNDRA := Vector2(58.0, 38.0)
const ARRIVE := Vector2(0.0, 32.5)
const WAY_HOME := Vector2(0.0, 30.0)
## The foot of the colossus: x, y, radius.
const FOOT := Vector3(0.0, 26.4, 2.4)
## The middle lines of the lava, and half of its width.
const RIVERS: Array[Array] = [
	[Vector2(-14.0, -54.0), Vector2(-15.0, -38.0), Vector2(-17.0, -27.0), Vector2(-26.0, -17.0), Vector2(-31.0, -5.0), Vector2(-25.0, 7.0), Vector2(-30.0, 18.0), Vector2(-44.0, 24.0), Vector2(-76.0, 27.0)],
	[Vector2(20.0, -54.0), Vector2(18.0, -38.0), Vector2(16.0, -27.0), Vector2(25.0, -15.0), Vector2(23.0, -3.0), Vector2(31.0, 8.0), Vector2(28.0, 20.0), Vector2(36.0, 30.0), Vector2(39.0, 54.0)],
	[Vector2(-17.0, -27.0), Vector2(-6.0, -20.0), Vector2(6.0, -19.0), Vector2(16.0, -27.0)],
	[Vector2(52.5, -17.3), Vector2(48.7, -13.5), Vector2(43.3, -13.5), Vector2(39.5, -17.3), Vector2(39.5, -22.7), Vector2(43.3, -26.5), Vector2(48.7, -26.5), Vector2(52.5, -22.7), Vector2(52.5, -17.3)],
]
const WIDE_LAVA := 2.6
## Where plates of cooled lava carry one over, and where a bridge of stone always does.
const FORDS: Array[Vector2] = [Vector2(-28.5, -11.0), Vector2(-37.0, 21.0), Vector2(24.0, -9.0), Vector2(29.5, 14.0), Vector2(0.0, -19.5), Vector2(39.5, -20.0)]
const BRIDGES: Array[Vector2] = [Vector2(-28.0, 1.0), Vector2(27.0, 2.5)]
const FORD_LONG := 3.0
const BRIDGE_LONG := 1.9
const BELLS: Array[Vector2] = [Vector2(5.2, -13.6), Vector2(-21.6, -8.4), Vector2(18.2, -6.6), Vector2(22.6, 15.6), Vector2(-34.0, 14.2), Vector2(33.6, -16.5), Vector2(-4.6, -26.2)]
## Steam that throws one over the lava: from, to.
const VENTS: Array[Array] = [
	[Vector2(11.0, -12.0), Vector2(8.0, -29.0)], [Vector2(-9.5, -29.5), Vector2(-11.0, -11.0)],
	[Vector2(-19.0, -17.0), Vector2(-38.0, -17.5)], [Vector2(-39.0, 9.0), Vector2(-18.5, 13.5)],
	[Vector2(17.0, 9.0), Vector2(38.0, 12.5)], [Vector2(36.0, -6.0), Vector2(15.5, -2.5)],
]
## Three old hearths somebody has to light again; each in a corner nobody goes to.
const HEARTHS: Array[Vector2] = [Vector2(46.0, -20.0), Vector2(-52.5, -31.5), Vector2(52.0, 31.0)]
const FORGE := Vector2(0.0, 1.0)
const FORGE_WALL := 6.4
const BRASA := Vector2(-3.0, 4.6)
## Huts of the Embari: x, y, turn in degrees.
const HUTS: Array[Vector3] = [Vector3(-12.5, -3.0, 32.0), Vector3(12.0, 3.5, -30.0), Vector3(-10.5, 8.5, 70.0), Vector3(33.5, -30.5, -20.0), Vector3(-40.0, -25.0, 20.0)]
const HUT := 2.3
const OLD_LAMPS: Array[Vector2] = [Vector2(3.4, 6.0), Vector2(-46.0, -14.0), Vector2(47.0, 14.0), Vector2(8.0, -33.5), Vector2(-16.0, 26.0)]
const CYNDRA_HOMES: Dictionary[StringName, Vector2] = {
	&"iskrak": Vector2(-44.0, 1.0), &"zgliszcz": Vector2(-1.5, -32.0), &"basalda": Vector2(45.0, 4.0), &"tarkana": Vector2(-31.0, 30.0),
}
## Ways of pale ash, where nothing stands.
const WAYS: Array[Array] = [
	[Vector2(0, 33), Vector2(-4, 28), Vector2(-4, 22), Vector2(-3, 9), Vector2(0, 7)], [Vector2(-3, 9), Vector2(-13, 3), Vector2(-28, 1), Vector2(-44, 1)], [Vector2(0, 7), Vector2(9, 8), Vector2(20, 3), Vector2(27, 2.5), Vector2(45, 4)],
	[Vector2(9, 8), Vector2(10, -2), Vector2(6, -11), Vector2(0, -16), Vector2(0, -24), Vector2(-1, -31)], [Vector2(-13, 3), Vector2(-18, -6), Vector2(-28.5, -11), Vector2(-40, -18), Vector2(-52, -28)],
	[Vector2(-4, 22), Vector2(-18, 23), Vector2(-31, 29)], [Vector2(-31, 29), Vector2(-37, 21), Vector2(-42, 10), Vector2(-44, 1)], [Vector2(-4, 22), Vector2(14, 21), Vector2(22, 17), Vector2(29.5, 14), Vector2(41, 12), Vector2(45, 4)],
	[Vector2(20, 3), Vector2(19, -6), Vector2(24, -9), Vector2(34, -12), Vector2(39.5, -20), Vector2(44, -20)], [Vector2(41, 12), Vector2(44, 22), Vector2(51, 29)],
]
## Hexagonal columns: x, y, radius.
const COLUMNS: Array[Vector3] = [Vector3(-54.8, -9.0, 1.2), Vector3(6.5, 11.6, 1.8), Vector3(38.3, -34.7, 1.5), Vector3(25.3, 33.7, 1.0), Vector3(-28.9, -35.4, 1.4), Vector3(13.3, 34.8, 1.1), Vector3(14.2, -17.1, 1.6), Vector3(43.3, -5.7, 1.2), Vector3(-7.2, 34.5, 1.3), Vector3(-17.1, -9.5, 1.8), Vector3(-21.0, 31.2, 1.5), Vector3(-52.7, -0.9, 1.5), Vector3(41.8, 28.6, 1.5), Vector3(-44.5, 13.3, 1.8), Vector3(-28.1, -27.9, 1.0), Vector3(54.5, 19.1, 2.2), Vector3(55.7, -12.2, 1.5), Vector3(-51.2, 34.2, 1.2), Vector3(-53.7, 8.8, 1.2), Vector3(-33.2, -20.2, 1.6), Vector3(-39.4, 34.4, 1.7), Vector3(-7.3, 26.1, 1.3), Vector3(26.2, -25.9, 1.0), Vector3(46.6, -34.2, 2.0), Vector3(55.8, -28.4, 2.2), Vector3(22.0, 27.8, 1.4), Vector3(17.3, 13.8, 1.9), Vector3(-50.3, 16.9, 1.6), Vector3(-42.3, -8.4, 1.5), Vector3(-55.9, -18.7, 1.4), Vector3(-6.0, -11.2, 1.8), Vector3(-13.7, -15.8, 2.1), Vector3(54.9, -35.7, 1.0), Vector3(-19.3, 19.4, 1.2)]
const COALS: Array[Vector2] = [Vector2(-37.8, 30.5), Vector2(-55.8, 4.7), Vector2(-49.7, -4.0), Vector2(56.1, -3.6), Vector2(-37.3, -35.2), Vector2(53.7, 4.1), Vector2(1.7, 12.6), Vector2(-20.1, -0.6), Vector2(9.5, 36.8), Vector2(38.4, 1.1), Vector2(-17.1, 8.6), Vector2(-40.6, -13.8), Vector2(-56.9, -25.3), Vector2(-52.1, -14.4), Vector2(-24.2, 36.5), Vector2(-29.2, -31.7), Vector2(50.9, -34.9), Vector2(20.3, 32.7), Vector2(9.6, 33.1), Vector2(29.3, -23.7), Vector2(-38.7, -9.9), Vector2(41.9, 24.3), Vector2(12.3, 28.1), Vector2(27.6, 37.0), Vector2(-46.0, 30.5), Vector2(53.5, -1.8), Vector2(38.8, -30.4), Vector2(-22.1, -36.9), Vector2(30.8, -20.8), Vector2(-42.7, 37.0), Vector2(39.8, -3.6), Vector2(-34.3, -28.1), Vector2(-29.7, 36.6), Vector2(-26.6, 24.6), Vector2(-46.4, -7.8), Vector2(-20.4, 7.6), Vector2(-36.7, -30.4), Vector2(-45.6, -10.7), Vector2(16.7, 26.6), Vector2(18.8, 21.1), Vector2(-44.7, -28.7), Vector2(-27.2, -23.1), Vector2(23.9, -29.1), Vector2(28.6, 33.2), Vector2(33.3, -8.4), Vector2(37.5, 5.6), Vector2(-22.7, -31.9), Vector2(12.6, -6.7), Vector2(45.8, 29.0), Vector2(46.3, -7.4), Vector2(9.5, 25.5), Vector2(27.7, -36.9), Vector2(6.0, -36.9), Vector2(-0.8, 17.5), Vector2(50.3, 21.9), Vector2(-56.0, -14.0), Vector2(-23.0, 14.1), Vector2(21.8, 21.9), Vector2(-17.1, 29.6), Vector2(56.8, 25.4), Vector2(18.4, 36.6), Vector2(50.9, 8.9), Vector2(31.6, -3.9), Vector2(-12.2, 19.7), Vector2(12.7, 24.8), Vector2(53.1, -7.4), Vector2(-24.9, 17.9), Vector2(47.0, 35.9), Vector2(-33.3, 9.8), Vector2(-23.3, 20.8)]
## Ferns of ash where one is not heard: x, y, radius.
const FERNS: Array[Vector3] = [Vector3(-48.5, 7.5, 1.9), Vector3(-38.5, -6.0, 1.7), Vector3(6.5, -32.5, 1.5), Vector3(-9.0, 17.0, 1.8), Vector3(12.0, 17.5, 1.8), Vector3(49.0, -3.0, 1.8), Vector3(38.5, 22.0, 1.7), Vector3(-44.0, -33.0, 1.8)]
# --- END OF PLAN

## Seconds: how long it flows, how long it is cold, and for how long the bells warn before it flows again.
const FLOWS := 11.0
const COLD := 10.0
const WARNS := 3.0
## Light on a bell until it rings, and its rest afterwards; light on an old hearth until it burns.
const RINGS := 0.9
const BELL_REST := 8.0
const KINDLES := 2.6
## Part of the light lost by whom the lava throws out.
const BURNS := 0.25
const ON_VENT := 0.3
## What Brasa says, one thing after another.
const SAYS: Array[String] = [
	"Lawa oddycha. Gdy ciemnieje, biegnij przez płyty. Gdy biją dzwony, już nie biegnij.",
	"Nie chce Ci się czekać? Poświeć na dzwon. Lawa się go słucha, ja zresztą też.",
	"Gorąca para nosi lepiej niż schody. Stań na otworze i nie patrz w dół.",
	"Trzy stare paleniska zgasły, zanim się urodziłam. Zapal je, a dam Ci płomień, jakiego nie ma nikt.",
	"Ignik? Buszuje w rakietach na zachodzie. W moich rakietach, żeby było jasne.",
	"Młot trzymam dla żelaza. Dla gości mam herbatę. Też parzy.",
]


class Crossing:
	extends RefCounted
	var at: Vector2
	## Along the river.
	var way: Vector2
	var long := 0.0
	var ford := true


class Bell:
	extends RefCounted
	var at: Vector2
	var lit := 0.0
	var rest := 0.0


class Flight:
	extends RefCounted
	var from: Vector2
	var to: Vector2
	var part := 0.0
	var seconds := 1.0
	var high := 3.0


var cold := false
## Until the lava changes again.
var breath := FLOWS
var crossings: Array[Crossing] = []
var bells: Array[Bell] = []
## How much of each old hearth is lit; 1 = it burns.
var hearths: Array[float] = []
var flight: Flight
## Things to walk around that are neither rocks nor trees.
var solid: Array[Vector3] = []
var _from: Array[Vector2] = []
var _to: Array[Vector2] = []
var _box: Array[Rect2] = []
var _on_vent := 0.0
var _warned := false


## `burning` = which hearths have been lit on earlier trips.
func _init(heroes: Array[StringName], wisps: Array[StringName], random_seed := 0, burning: Array = []) -> void:
	half = CYNDRA
	start = ARRIVE
	ladder = WAY_HOME
	pond = Vector3(999, 999, 0)
	homes = CYNDRA_HOMES
	for i: int in HEARTHS.size():
		hearths.append(1.0 if i in burning else 0.0)
	super(heroes, wisps, random_seed)


func _build() -> void:
	rocks = [FOOT]
	rocks.append_array(COLUMNS)
	for i: int in 15:  # the wall around the forge, open towards the camera
		var at_wall := FORGE + Vector2.from_angle(PI + i * PI / 14.0) * FORGE_WALL
		rocks.append(Vector3(at_wall.x, at_wall.y, 0.75))
	for spot: Vector2 in COALS:
		trees.append(Vector3(spot.x, spot.y, 0.45))
	bushes = FERNS.duplicate()
	for spot: Vector2 in OLD_LAMPS:
		lamps.append(Vector3(spot.x, spot.y, 1))
	solid = [Vector3(FORGE.x, FORGE.y - 1.2, 2.3), Vector3(FORGE.x, FORGE.y - 4.0, 2.2), Vector3(FORGE.x + 1.6, FORGE.y + 3.2, 0.6), Vector3(FORGE.x + 4.6, FORGE.y + 0.2, 0.9), Vector3(FORGE.x - 4.6, FORGE.y + 0.2, 0.9), Vector3(BRASA.x, BRASA.y, 0.6)]
	for hut: Vector3 in HUTS:
		solid.append(Vector3(hut.x, hut.y, HUT))
	for spot: Vector2 in HEARTHS:
		solid.append(Vector3(spot.x, spot.y, 0.9))
	for spot: Vector2 in BELLS:
		var bell := Bell.new()
		bell.at = spot
		bells.append(bell)
		solid.append(Vector3(spot.x, spot.y, 0.7))
	for river: Array in RIVERS:
		for i: int in river.size() - 1:
			_from.append(river[i])
			_to.append(river[i + 1])
			_box.append(Rect2(river[i], Vector2.ZERO).expand(river[i + 1]).grow(WIDE_LAVA + 1.5))
	for spot: Vector2 in FORDS + BRIDGES:
		var one := Crossing.new()
		one.at = spot
		one.ford = spot in FORDS
		one.long = FORD_LONG if one.ford else BRIDGE_LONG
		var part := _part_at(spot, WIDE_LAVA)
		one.way = (_to[part] - _from[part]).normalized()
		crossings.append(one)


## Which part of a river is closer to this place than `within`; -1 = none.
func _part_at(spot: Vector2, within: float) -> int:
	var best := -1
	for i: int in _box.size():
		if _box[i].has_point(spot):
			var far := Geometry2D.get_closest_point_to_segment(spot, _from[i], _to[i]).distance_to(spot)
			if far < within:
				within = far
				best = i
	return best


## Lava here, whether it is hot or not; `more` = with so much of its bank.
func in_river(spot: Vector2, more := 0.0) -> bool:
	return _part_at(spot, WIDE_LAVA + more) >= 0


## The crossing this place belongs to, or null.
func crossing_at(spot: Vector2, more := 0.0) -> Crossing:
	for one: Crossing in crossings:
		var off := spot - one.at
		if absf(off.dot(one.way)) < one.long + more and absf(off.cross(one.way)) < WIDE_LAVA + 1.0:
			return one
	return null


func keep_in(spot: Vector2, body: float, bodies: bool) -> Vector2:
	for one: Vector3 in solid:
		var off := spot - Vector2(one.x, one.y)
		if off.length() < one.z + body:
			spot = Vector2(one.x, one.y) + (off.normalized() if off.length() > 0.01 else Vector2.DOWN) * (one.z + body)
	spot = super(spot, body, bodies)
	for i: int in 4:
		var part := _part_at(spot, WIDE_LAVA + body)
		if part < 0:
			break
		var one := crossing_at(spot, 0.7)
		if one and (cold or not one.ford):
			var along := (spot - one.at).dot(one.way)
			var room := one.long - body
			if absf(along) > room and absf((spot - one.at).cross(one.way)) < WIDE_LAVA:  # not over the edge of the plates
				spot += one.way * (signf(along) * room - along)
				break
			if absf(along) <= one.long:
				break
		var on := Geometry2D.get_closest_point_to_segment(spot, _from[part], _to[part])
		var off := spot - on
		spot = on + (off.normalized() if off.length() > 0.01 else (_to[part] - _from[part]).normalized().orthogonal()) * (WIDE_LAVA + body + 0.001)
	return spot.clamp(-half, half)


## Those of fire walk over their lava; they only do not stop there, because everything they want lies on land.
func _walk(c: Creature, next: Vector2) -> Vector2:
	if c.wisp:
		return next.clamp(-half, half)
	return super.keep_in(next, 0.6, false)


func step() -> void:
	breath -= STEP
	if cold and breath <= WARNS and not _warned:
		_warned = true
		_tell("bells", {"at": at})
	if breath <= 0.0:
		_breathe(not cold)
	for bell: Bell in bells:
		bell.rest = maxf(0.0, bell.rest - STEP)
		bell.lit = bell.lit + STEP / RINGS if bell.rest <= 0.0 and shines_on(bell.at) else maxf(0.0, bell.lit - STEP)
		if bell.lit >= 1.0:
			bell.lit = 0.0
			bell.rest = BELL_REST
			_breathe(true)
			_tell("rung", {"at": bell.at})
	for i: int in hearths.size():
		if hearths[i] < 1.0 and shines_on(HEARTHS[i]):
			hearths[i] = minf(1.0, hearths[i] + STEP / KINDLES)
			if hearths[i] >= 1.0:
				_tell("kindled", {"at": HEARTHS[i], "which": i})
	super()


func _breathe(cools: bool) -> void:
	_warned = false
	breath = COLD if cools else FLOWS
	if cools != cold:
		cold = cools
		_tell("cools" if cools else "flows", {"at": at})


## How hot the lava looks: 1 = flows, 0 = a crust one can walk on.
func heat() -> float:
	if cold:
		return maxf(smoothstep(COLD - 0.7, COLD, breath), 0.45 * smoothstep(WARNS, 0.0, breath))
	return lerpf(0.45, 1.0, smoothstep(FLOWS, FLOWS - 0.5, breath))


func _step_keeper() -> void:
	if flight:
		move = Vector2.ZERO
		push = Vector2.ZERO
		super()
		flight.part = minf(1.0, flight.part + STEP / flight.seconds)
		at = flight.from.lerp(flight.to, flight.part)
		air = flight.high * 4.0 * flight.part * (1.0 - flight.part)
		facing = (flight.to - flight.from).normalized()
		noise = 0.0
		if flight.part >= 1.0:
			at = keep_in(at, BODY, true)
			air = 0.0
			flight = null
			_tell("landed", {"at": at})
		return
	if not cold:
		var one := crossing_at(at)
		if one and one.ford and in_river(at):
			var across := one.way.orthogonal()
			var side := signf(facing.dot(across)) if absf(facing.dot(across)) > 0.3 and move != Vector2.ZERO else signf((at - one.at).dot(across))
			energy = maxf(0.0, energy - ENERGY * BURNS)
			_tell("burned", {"at": at})
			before = at
			_fly(one.at + across * (side if side else 1.0) * (WIDE_LAVA + 1.6) + one.way * (at - one.at).dot(one.way), 2.6)
			return
	super()
	var steam := vent_at(at)
	_on_vent = _on_vent + STEP if steam >= 0 else 0.0
	if _on_vent > ON_VENT:
		_on_vent = 0.0
		_tell("vent", {"at": at})
		_fly(VENTS[steam][1], 6.0)


func _fly(to: Vector2, high: float) -> void:
	flight = Flight.new()
	flight.from = at
	flight.to = to
	flight.high = high
	flight.seconds = clampf(at.distance_to(to) / 15.0, 0.55, 1.5)


func vent_at(spot: Vector2) -> int:
	for i: int in VENTS.size():
		if spot.distance_to(VENTS[i][0]) < 1.0:
			return i
	return -1


func _thing_to_light() -> Vector2:
	var best := Vector2.INF
	if _target and _target.progress > 0.0:
		return best
	var within := REACH - 1.0
	for i: int in hearths.size():
		if hearths[i] < 1.0 and at.distance_to(HEARTHS[i]) < within:
			within = at.distance_to(HEARTHS[i])
			best = HEARTHS[i]
	if cold:
		return best
	for bell: Bell in bells:
		if bell.rest <= 0.0 and at.distance_to(bell.at) < minf(within, 6.0):
			within = at.distance_to(bell.at)
			best = bell.at
	return best


func thing_near() -> Dictionary:
	if at.distance_to(BRASA) < 4.2:
		return {"title": "Brasa", "words": SAYS[int(time / 8.0) % SAYS.size()], "color": Color("#ff9a4a"), "far": at.distance_to(BRASA)}
	for i: int in hearths.size():
		if at.distance_to(HEARTHS[i]) < 7.0:
			return {"title": Lang.t("Stare palenisko"), "words": "Płonie jak za dawnych lat." if hearths[i] >= 1.0 else "Zgasło wieki temu. Oświetl je latarnią, aż znów zapłonie.", "color": Color("#ffb040"), "far": at.distance_to(HEARTHS[i])}
	for i: int in VENTS.size():
		if at.distance_to(VENTS[i][0]) < 2.6:
			return {"title": "Gorąca para", "words": "Stań na otworze, a przerzuci Cię nad lawą.", "color": Color("#ffd8b0"), "far": at.distance_to(VENTS[i][0])}
	for bell: Bell in bells:
		if at.distance_to(bell.at) < 5.0:
			return {"title": Lang.t("Dzwon Embari"), "words": "Lawa już stygnie. Biegnij przez płyty!" if cold else "Oświetl go latarnią, a lawa ostygnie od razu.", "color": Color("#ffc070"), "far": at.distance_to(bell.at)}
	return {}


## All three close together and on this side of the lava: the clock of Fulmi does not wait for it to cool.
func _lose_parcels() -> void:
	parcels.clear()
	carried = 0
	clock = 0.0
	var around: Vector2 = [Vector2(-12, 17), Vector2(13, 20), Vector2(5, -8)][_dice.randi() % 3]
	for i: int in 400:
		var spot := around + Vector2.from_angle(_dice.randf() * TAU) * _dice.randf_range(0.0, 11.0)
		if parcels.size() < PARCELS and not in_river(spot, 1.0) and keep_in(spot, 0.9, true).distance_to(spot) < 0.1 and parcels.all(func(other: Vector2) -> bool: return other.distance_to(spot) > 7.0):
			parcels.append(spot)


func _free_spot(from_start: float) -> Vector2:
	for i: int in 200:
		var spot := Vector2(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1)) * (half - Vector2(5, 5))
		if spot.distance_to(start) > from_start and not in_river(spot, 2.5) and spot.distance_to(HEARTHS[0]) > 10.0 \
				and keep_in(spot, 1.2, false).distance_to(spot) < 0.1 and creatures.all(func(c: Creature) -> bool: return spot.distance_to(c.home) > 9.0):
			return spot
	return Vector2(10, 12)
