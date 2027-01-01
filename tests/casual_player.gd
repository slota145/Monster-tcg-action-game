extends RefCounted
## Plays like a person new to the game: walks about, taps skills (automatic aim) a moment after they are ready,
## notices only some of the dangers, and late. Used to check that people can win, not only bots.

var hits := 0
var tries := 0
var _sim: BattleSim
var _me: BattleSim.Fighter
var _dice := RandomNumberGenerator.new()
var _wait := 0.5
var _side := 1.0
var _turn := 0.0
var _seen: Dictionary[int, float] = {}


func _init(sim: BattleSim, me: BattleSim.Fighter, random_seed: int) -> void:
	_sim = sim
	_me = me
	_dice.seed = random_seed


func step() -> void:
	var foe := _sim.nearest_seen(_me)
	_turn -= BattleSim.STEP
	if _turn <= 0.0:
		_turn = _dice.randf_range(0.8, 2.0)
		_side = _dice.randf_range(-1.0, 1.0)
	var to := (foe.at if foe else Vector2.ZERO) - _me.at
	var likes := maxf(_me.likes(), 6.0 if foe and foe.giant > 0.0 and foe.giant < Passives.GIANT_TIME - 0.6 else 0.0)  # runs from a giant, after a moment
	var gap := clampf((to.length() - likes) / 1.5, -1.0, 1.0)
	_me.move = (to.normalized() * gap + to.normalized().orthogonal() * _side).limit_length(1.0)
	for zone: BattleSim.Zone in _sim.zones:
		if zone.half and (_me.at - zone.at).dot(zone.half) < -0.3:  # sees that this is the other half
			continue
		if zone.by != _me.id and zone.armed <= 0.0 and _me.at.distance_to(zone.at) < zone.radius + 0.6:
			if not _seen.has(zone.id):
				_seen[zone.id] = _sim.time + _dice.randf_range(0.4, 0.7) + (99.0 if _dice.randf() < 0.4 else 0.0)
			if _sim.time > _seen[zone.id]:
				_me.move = (_me.at - zone.at).normalized()
				if zone.skill.ultimate:
					_sim.cast(_me, BattleSim.DODGE, _me.move)
	for pool: BattleSim.Pool in _sim.pools:  # steps out of fire after a moment
		if pool.by != _me.id and pool.skill.pool_damage > 0.0 and pool.holds(_me.at, 0.3):
			if not _seen.has(pool.id):
				_seen[pool.id] = _sim.time + _dice.randf_range(0.4, 0.9)
			if _sim.time > _seen[pool.id]:
				_me.move = (_me.at - pool.at).normalized()
	if _me.has(Passives.Kind.PARCELS) and _dice.randf() < 0.004:  # has read what a dodge does
		_sim.cast(_me, BattleSim.DODGE, _me.move)
	_wait -= BattleSim.STEP
	if _wait > 0.0 or foe == null:
		return
	var moving := (foe.at - foe.before) / BattleSim.STEP
	for slot: int in [4, 1, 2, 3, 0]:
		var skill := _me.skill(slot)
		if skill.trick == Skill.Trick.SWAP and to.length() > skill.radius + 0.6 and foe.at.distance_to(_me.shade) > skill.radius + 0.3:
			continue
		if skill.trick == Skill.Trick.ZERO and to.length() > skill.radius * 0.7:
			continue
		var far := 30.0 if skill.trick == Skill.Trick.SWAP else 6.0 if skill.kind == Skill.Kind.SHIELD else (skill.radius if skill.is_around() else skill.reach)
		if skill.heal > 0.0 and skill.kind == Skill.Kind.SHIELD and _me.part() > 0.85:
			continue
		if _sim.ready(_me, slot) and to.length() < far + 0.6 and _sim.cast(_me, slot, _tap(foe, skill, moving)):
			_wait = _dice.randf_range(0.1, 0.25) if slot == 0 else _dice.randf_range(0.3, 0.6)
			return


## The same automatic aim as in the game (battle.gd, auto_aim).
func _tap(foe: BattleSim.Fighter, skill: Skill, moving: Vector2) -> Vector2:
	var aim := BattleAi.tap_aim(_sim, _me, foe, skill, moving)
	return aim if aim != Vector2.ZERO else foe.at - _me.at
