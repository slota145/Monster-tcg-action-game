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
var _wait := 0.0
var _error := 0.0
var _floe: LandSim.Floe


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
	_old.append({"at": _target.at, "mood": _target.mood, "alert": _target.alert, "far": _target.at.distance_to(_sim.at), "busy": _target.dazzled > 0.0, "heat": _target.heat, "charging": _target.aiming > 0.0 or _target.charge != Vector2.ZERO})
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
		&"basalda":  # on below the middle of the green, off above it; the eye is late
			shine = far < 7.5 and seen["heat"] < 0.62
		&"rimvald":
			_on_ice(seen["at"])
			return true
		&"glimra":
			_lead_light()
			return true
		&"sirrok":  # after the trace, a little late
			stop = 4.0
			shine = far < 7.0 and not _target.running
		&"tarkana":
			stop = 3.0
			shine = _target.aiming > 0.0 and _target.aiming < _wait
			if _target.aiming <= 0.0:  # the word "flash!" is seen late, and not always equally
				_wait = LandSim.BLINK - _dice.randf_range(0.25, 0.95)
		&"ossandra":
			if _sim.dance.is_finite():
				_wait -= LandSim.STEP
				if _wait <= 0.0:
					_walk(_sim.dance - _sim.at)
				else:
					_sim.move = Vector2.ZERO
				if _sim.dance.distance_to(_sim.at) < LandSim.ON_STEP + 0.1:
					_wait = _dice.randf_range(0.25, 0.8)
				return true
			stop = 4.5
			shine = false
		&"benthra":  # holds the light about as long as she sang
			stop = 5.5
			shine = false
			if _target.listens:
				_wait -= LandSim.STEP
				shine = _wait <= 0.0 and _target.answer < _target.tune + _error
			else:
				_wait = _dice.randf_range(0.3, 0.7)
				_error = _dice.randf_range(-0.45, 0.45)
		&"aurelin":
			if not _sim.veils.is_empty() and _sim.tint != _target.order[_target.row]:
				_walk(_sim.veils[_target.order[_target.row]] - _sim.at)
				_sim.light(false)
				return true
			stop = 5.0
		&"mirello":  # loses sight of him now and then, the more often the faster it goes
			var stage := _sim.stage
			if stage.act != LandSim.Act.GUESS:
				_wait = _dice.randf_range(0.4, 1.0)
				_error = 0.0 if _dice.randf() < [0.85, 0.72, 0.6][mini(2, _target.row)] else float(_dice.randi_range(1, 2))
				_sim.light(false)
				if _sim.at.distance_to(stage.middle) > 6.5:
					_walk(stage.middle - _sim.at)
				else:
					_sim.move = Vector2.ZERO
				return true
			_wait -= LandSim.STEP
			var one := stage.at[int(_error)] - _sim.at
			_sim.light(_wait <= 0.0)
			if _wait > 0.0 or (one.length() < 6.5 and absf(_sim.facing.angle_to(one)) < 0.2):
				_sim.move = Vector2.ZERO
			else:
				_walk(one)
			return true
		&"carmesine":  # waits for a gap between the bats, sees it late; now and then forgets the lantern
			_sim.light(far < 7.0 and far > 5.5 and _careless > 0.4)
			if _target.running or far < 1.9:
				_sim.move = Vector2.ZERO
			elif far > LandSim.BATS_FAR + 1.6:
				_walk(to)
			else:
				var bat := INF
				for i: int in LandSim.BATS:  # where they were a moment ago, and the gap comes after one has passed
					bat = minf(bat, fposmod(_target.turn - LATE * LandSim.BATS_PACE[mini(2, _target.row)] + i * TAU / LandSim.BATS - (-to).angle(), TAU))
				_side = 1.0
				if far < LandSim.BATS_FAR - 0.6 or (bat > 0.75 and bat < 1.55) or _wait > 0.0:
					_wait = 0.9 if _wait <= 0.0 else _wait - LandSim.STEP
					_sim.move = to.normalized()
				else:
					_sim.move = Vector2.ZERO
			return true
		&"tidara":  # to where the wave was seen a moment ago
			_sim.light(false)
			if _sim.wake.is_empty():
				_wait = _dice.randf_range(0.2, 0.6)
				if far > 4.0:
					_walk(to)
				else:
					_sim.move = Vector2.ZERO
				return true
			_wait -= LandSim.STEP
			if _wait > 0.0:
				_sim.move = Vector2.ZERO
				return true
			var seen_wave := _sim.wake[maxi(0, _sim.wake.size() - 6)]
			_walk((Vector2(seen_wave.x, seen_wave.y) - _sim.at).rotated(_dice.randf_range(-0.5, 0.5)))
			return true
		&"morvane":  # turns to the eyes, a little late
			if _target.running:
				_wait = _dice.randf_range(0.3, 0.9)
				_sim.move = Vector2.ZERO
				_sim.light(false)
				return true
			_wait -= LandSim.STEP
			if _wait > 0.0:
				_sim.move = Vector2.ZERO
				return true
			stop = 4.0
			shine = far < 8.0 and absf(_sim.facing.angle_to(to)) < 1.0
			if absf(_sim.facing.angle_to(to)) > 0.8:
				stop = 0.0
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


## Near him, on a floe that holds; light until it is weak, then quickly to the next one.
func _on_ice(him: Vector2) -> void:
	var under := _sim.floe_at(_sim.at)
	_sim.quiet = _sim.at.distance_to(Vector2(LandSim.POND.x, LandSim.POND.y)) < LandSim.POND.z + 1.5
	if _floe and (_floe.broken > 0.0 or _floe.strong < 0.4 or _floe.at.distance_to(him) > LandSim.ICE_NEAR - 0.4):
		_floe = null
	if _floe == null:
		for floe: LandSim.Floe in _sim.floes:
			var far := floe.at.distance_to(him)
			if floe.broken <= 0.0 and floe.strong > 0.8 and far > 1.6 and far < LandSim.ICE_NEAR - 1.0 and (_floe == null or floe.at.distance_to(_sim.at) < _floe.at.distance_to(_sim.at)):
				_floe = floe
	var way := _floe.at - _sim.at if _floe else Vector2.ZERO
	_sim.light(under != null and under == _floe and under.strong > 0.4 and _sim.at.distance_to(him) < LandSim.ICE_NEAR)
	if way.length() > 0.5:
		_walk(way)
	else:
		_sim.move = Vector2.ZERO


## Turns the crystals one after another, looks late at where they point, then shines into the first one.
func _lead_light() -> void:
	_sim.light(false)
	for i: int in _sim.prisms.size():
		var prism := _sim.prisms[i]
		if prism.turning:
			_wait = 0.5
			_sim.move = Vector2.ZERO
			return
		if prism.next == (i + 1 if i < _sim.prisms.size() - 1 else LandSim.Prism.HER):
			continue
		_wait -= LandSim.STEP
		if _wait > 0.0:
			_sim.move = Vector2.ZERO
		elif prism.touched:  # a step back, then again
			_walk(_sim.at - prism.at)
		else:
			_walk(prism.at - _sim.at)
		return
	var first := _sim.prisms[0]
	if first.at.distance_to(_sim.at) > 3.0:
		_walk(first.at - _sim.at)
	else:
		_sim.move = Vector2.ZERO
		_sim.light(true)


## Straight on; around things when it does not work.
func _walk(way: Vector2) -> void:
	var moved := _sim.at.distance_to(_sim.before) / LandSim.STEP
	if _sim.move != Vector2.ZERO and moved < 1.5:
		_stuck = 0.8
		_side = -_side if _dice.randf() < 0.02 else _side
	_stuck -= LandSim.STEP
	_sim.move = way.normalized().rotated(1.3 * _side if _stuck > 0.0 else 0.0)
