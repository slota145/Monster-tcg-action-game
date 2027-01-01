extends RefCounted
## Goes on an expedition like a person who read the hints: sees everything late, aims by the button alone
## (automatic aim), stops too late, sometimes forgets to sneak. Used to check that people can catch things.

const LATE := 0.35

var gave_up: Array[StringName] = []
var _sim: LandSim
var _dice := RandomNumberGenerator.new()
var _target: LandSim.Creature
var _since := 0.0
var _old: Array[Dictionary] = []
var _careless := 0.0
var _stuck := 0.0
var _side := 1.0
var _baited := -99.0


func _init(sim: LandSim, random_seed: int) -> void:
	_sim = sim
	_dice.seed = random_seed


## False when there is nobody left to try.
func step() -> bool:
	_since += LandSim.STEP
	if _target == null or not _target.here() or _since > 60.0:
		if _target and _target.here():
			gave_up.append(_target.card)
		_target = null
		for c: LandSim.Creature in _sim.creatures:
			if c.here() and c.card not in gave_up and (_target == null or c.at.distance_to(_sim.at) < _target.at.distance_to(_sim.at)):
				_target = c
		_since = 0.0
		_old.clear()
		if _target == null:
			return false
	_old.append({"at": _target.at, "mood": _target.mood, "alert": _target.alert, "far": _target.at.distance_to(_sim.at), "busy": _target.dazzled > 0.0, "charging": _target.aiming > 0.0 or _target.charge != Vector2.ZERO})
	if _old.size() > roundi(LATE / LandSim.STEP):
		_old.pop_front()
	var seen := _old[0]
	var to: Vector2 = seen["at"] - _sim.at
	var far := to.length()
	_careless -= LandSim.STEP
	if _careless < -4.0:
		_careless = _dice.randf_range(0.0, 0.5)
	var stop := 6.0
	var shine := far < 7.5
	_sim.quiet = false
	match _target.card:
		_ when _target.wisp:
			stop = 4.0
		&"iskrak":
			shine = shine and _sim.move == Vector2.ZERO
			if far < 12.0 and far > 6.5:
				_walk(-to)
				_sim.light(false)
				return true
		&"szkwalia":
			_sim.quiet = far < 17.0 and _careless < 0.0
			shine = shine and seen["mood"] == LandSim.Mood.EAT
			if far < 14.0 and seen["mood"] == LandSim.Mood.CALM:
				stop = 14.0
				if _sim.time - _baited > 12.0:
					_baited = _sim.time
					_sim.throw_bait()
		&"glazomir":
			_sim.quiet = far < 13.0 and _careless < 0.0
			shine = shine and seen["mood"] == LandSim.Mood.CALM
		&"perlosz":
			_sim.quiet = far < 11.0
			stop = 7.0
			shine = far < 8.3 and seen["mood"] == LandSim.Mood.CALM and seen["alert"] < (0.55 if _sim.light_on else 0.15)
		&"switka":
			stop = 9.0
			shine = far < 13.0
		&"velmo":
			stop = 99.0  # waits for him in the dark
			shine = seen["far"] < 4.2 or (_sim.light_on and far < 7.0)
			if far > 18.0:
				stop = 12.0
		&"fulmi":
			shine = far < 7.5 and not _target.running
			stop = 99.0
			if not _sim.parcels.is_empty():
				var near := _sim.parcels[0]
				for spot: Vector2 in _sim.parcels:
					near = spot if spot.distance_to(_sim.at) < near.distance_to(_sim.at) else near
				_walk(near - _sim.at)
				_sim.light(false)
				return true
		&"rootusk":
			stop = 5.5
			shine = far < 7.5 and (seen["busy"] or not seen["charging"])
			if seen["charging"]:  # aside, and so that something stands behind
				_walk(to.orthogonal() * (1.0 if _sim.rocks.any(func(r: Vector3) -> bool: return Vector2(r.x, r.y).distance_to(_sim.at - to.normalized() * 3.0) < 4.0) else _side))
				_sim.light(false)
				return true
		&"umbrelle":
			var line := (_target.at - _target.shade).normalized()
			var near := _target.at + line * 3.6
			var other := _target.shade - line * 3.6
			if other.distance_to(_sim.at) < near.distance_to(_sim.at):
				near = other
			shine = near.distance_to(_sim.at) < 2.0
			_sim.light(shine)
			if near.distance_to(_sim.at) > 1.2:
				_walk(near - _sim.at)
			else:
				_sim.move = Vector2.ZERO
			return true
		&"kettlo":
			stop = 3.5
			if _target.asked and not _target.willing:
				_sim.duel_result(true, &"kettlo")
		&"zgliszcz":
			stop = 3.5
			if _target.asked and not _target.willing:
				_sim.duel_result(_dice.randf() < 0.75)  # as often as tests/casual_player.gd wins
	_sim.light(shine)
	if far > stop:
		_walk(to)
	else:
		_sim.move = Vector2.ZERO
	return true


## Straight on; around things when it does not work.
func _walk(way: Vector2) -> void:
	var moved := _sim.at.distance_to(_sim.before) / LandSim.STEP
	if _sim.move != Vector2.ZERO and moved < 1.5:
		_stuck = 0.8
		_side = -_side if _dice.randf() < 0.02 else _side
	_stuck -= LandSim.STEP
	_sim.move = way.normalized().rotated(1.3 * _side if _stuck > 0.0 else 0.0)
