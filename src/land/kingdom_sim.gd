class_name KingdomSim
extends LandSim
## What all six kingdoms share: a bigger land with its own plan, three secrets the lantern wakes for good,
## somebody who lives there and talks, and flights that carry the keeper over what nobody can cross.

## Light on a secret until it wakes.
const KINDLES := 2.6


class Flight:
	extends RefCounted
	var from: Vector2
	var to: Vector2
	var part := 0.0
	var seconds := 1.0
	var high := 3.0


## Where the secrets are, and how much of each is lit; 1 = it shines for good.
var secret_spots: Array[Vector2] = []
var secrets: Array[float] = []
var flight: Flight
## Things to walk around that are neither rocks nor trees.
var solid: Array[Vector3] = []


## `found` = which secrets were woken on earlier trips.
func _init(heroes: Array[StringName], wisps: Array[StringName], random_seed := 0, found: Array = []) -> void:
	pond = Vector3(999, 999, 0)
	_plan()
	for i: int in secret_spots.size():
		secrets.append(1.0 if i in found else 0.0)
	super(heroes, wisps, random_seed)


## Sets half, start, ladder, homes and secret_spots.
func _plan() -> void:
	pass


## Can the lantern wake it now?
func secret_open(_which: int) -> bool:
	return true


func keep_in(spot: Vector2, body: float, bodies: bool) -> Vector2:
	for one: Vector3 in solid:
		var off := spot - Vector2(one.x, one.y)
		if off.length() < one.z + body:
			spot = Vector2(one.x, one.y) + (off.normalized() if off.length() > 0.01 else Vector2.DOWN) * (one.z + body)
	return super(spot, body, bodies)


func step() -> void:
	for i: int in secrets.size():
		if secrets[i] < 1.0 and secret_open(i) and shines_on(secret_spots[i]):
			secrets[i] = minf(1.0, secrets[i] + STEP / KINDLES)
			if secrets[i] >= 1.0:
				_tell("kindled", {"at": secret_spots[i], "which": i})
	super()


func _fly(to: Vector2, high: float) -> void:
	flight = Flight.new()
	flight.from = at
	flight.to = to
	flight.high = high
	flight.seconds = clampf(at.distance_to(to) / 15.0, 0.55, 1.5)


## One step of the flight; nothing else can be done until it ends.
func _step_flight() -> void:
	move = Vector2.ZERO
	push = Vector2.ZERO
	super._step_keeper()
	flight.part = minf(1.0, flight.part + STEP / flight.seconds)
	at = flight.from.lerp(flight.to, flight.part)
	air = flight.high * 4.0 * flight.part * (1.0 - flight.part)
	if flight.to != flight.from:
		facing = (flight.to - flight.from).normalized()
	noise = 0.0
	if flight.part >= 1.0:
		at = keep_in(at, BODY, true)
		air = 0.0
		flight = null
		_tell("landed", {"at": at})


## The nearest secret that can be woken now and is closer than `within`, or INF.
func _secret_to_light(within: float) -> Vector2:
	var best := Vector2.INF
	for i: int in secrets.size():
		if secrets[i] < 1.0 and secret_open(i) and at.distance_to(secret_spots[i]) < within:
			within = at.distance_to(secret_spots[i])
			best = secret_spots[i]
	return best
