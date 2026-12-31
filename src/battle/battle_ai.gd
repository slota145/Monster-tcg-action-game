class_name BattleAi
extends RefCounted
## Steers one fighter with the same moves a player has. Levels differ in how fast it reacts, how well it aims
## and how often it uses a chance, never in health or damage.

enum Level { EASY, NORMAL, HARD }

const REACTION: Array[float] = [0.65, 0.42, 0.24]
## Aiming error in radians.
const MISS: Array[float] = [0.32, 0.22, 0.12]
## Chance to notice a marked circle, a strong shot and a basic one.
const SEES_ZONE: Array[float] = [0.25, 0.5, 0.8]
const SEES_SHOT: Array[float] = [0.08, 0.25, 0.45]
const SEES_BASIC: Array[float] = [0.0, 0.05, 0.2]
## After getting out of the way it needs this long before it can do it again.
const TIRED: Array[float] = [3.5, 2.0, 0.9]
const PAUSE: Array[float] = [0.85, 0.42, 0.2]
## How fast it backs away from somebody who comes too close; people new to the game cannot catch a perfect runner.
const RETREAT: Array[float] = [0.3, 0.45, 0.85]
## Chance to use a skill when it could.
const EAGER: Array[float] = [0.22, 0.35, 0.8]

var me: BattleSim.Fighter
var _sim: BattleSim
var _level: Level
var _dice := RandomNumberGenerator.new()
var _side := 1.0
var _side_left := 0.0
var _think := 0.0
var _rest := 0.0
## The danger being avoided, and since when no other can be.
var _busy_with := -1
var _fresh_at := 0.0
var _seen := Vector2.ZERO
var _seen_moving := Vector2.ZERO
## Dangers already noticed: id -> [time to react, will it dodge]
var _noticed: Dictionary[int, Array] = {}


func _init(sim: BattleSim, fighter: BattleSim.Fighter, level: Level, random_seed := 0) -> void:
	_sim = sim
	me = fighter
	_level = level
	_dice.seed = random_seed if random_seed else randi()
	_side = 1.0 if _dice.randf() < 0.5 else -1.0


func step() -> void:
	if not me.alive():
		return
	var foe := _sim.nearest_seen(me)
	if foe:
		_seen = foe.at
		_seen_moving = (foe.at - foe.before) / BattleSim.STEP
	me.move = _walk(foe)
	if _avoid():
		return
	_think -= BattleSim.STEP
	_rest -= BattleSim.STEP
	if _think <= 0.0 and foe:
		_think = 0.12
		if _rest <= 0.0:
			_attack(foe)


func _walk(foe: BattleSim.Fighter) -> Vector2:
	_side_left -= BattleSim.STEP
	if _side_left <= 0.0:
		_side_left = _dice.randf_range(0.7, 1.9)
		if _dice.randf() < 0.6:
			_side = -_side
	var to := _seen - me.at
	var far := to.length()
	if foe == null:  # look for it where it was last seen, then in the bushes
		if far < 1.0:
			var bush := _sim.bushes[_dice.randi() % _sim.bushes.size()]
			_seen = Vector2(bush.x, bush.y)
		return to.normalized()
	var way := to.normalized()
	var likes := me.hero.likes
	if me.part() < 0.3 and foe.part() > 0.35:
		likes += 1.5
	var ahead := clampf((far - likes) / 1.5, -RETREAT[_level], 1.0)
	if _sim.blocked(me.at, foe.at):
		ahead = maxf(ahead, 0.3)
		return (way * ahead + way.orthogonal() * _side).normalized()
	var wish := way * ahead + way.orthogonal() * _side * (0.8 if absf(ahead) < 0.8 else 0.35)
	# not into a corner
	var edge := (me.at / BattleSim.HALF).abs()
	if maxf(edge.x, edge.y) > 0.82:
		wish -= me.at.normalized() * 0.7
	return wish.limit_length(1.0)


## Gets out of marked circles and away from shots. True when it dodged.
func _avoid() -> bool:
	for zone: BattleSim.Zone in _sim.zones:
		if _sim.fighters[zone.by].team == me.team:
			continue
		var from := me.at - zone.at
		if from.length() > zone.radius + BattleSim.BODY + (1.5 if zone.lasts > 0.0 else 0.2) or not _reacts(zone.id, SEES_ZONE[_level]):
			continue
		var out := from.normalized() if from.length() > 0.2 else Vector2.RIGHT.rotated(_dice.randf() * TAU)
		if zone.skill.kind == Skill.Kind.LINE:
			var line := (zone.at - _sim.fighters[zone.by].at).normalized().orthogonal()
			out = line * (1.0 if from.dot(line) >= 0.0 else -1.0)
		me.move = out
		var needs := (zone.radius + BattleSim.BODY - from.length()) / me.hero.speed
		if (zone.lasts > 0.0 or needs > zone.wait) and _sim.ready(me, BattleSim.DODGE) and (zone.lasts > 0.0 or zone.wait < 0.3):
			return _sim.cast(me, BattleSim.DODGE, out)
		return false
	for shot: BattleSim.Shot in _sim.shots:
		if _sim.fighters[shot.by].team == me.team:
			continue
		var to := me.at - shot.at
		var along := to.dot(shot.way)
		if along < 0.0 or along > shot.left or absf(to.cross(shot.way)) > shot.skill.radius + BattleSim.BODY + 0.1 or not _reacts(shot.id, (SEES_SHOT if shot.skill.damage > 60.0 else SEES_BASIC)[_level]):
			continue
		var side := shot.way.orthogonal()
		side *= -1.0 if to.dot(side) < 0.0 else 1.0
		me.move = side
		# the dodge is kept for what hurts
		if shot.skill.damage > 60.0 and along / shot.skill.speed < 0.2 and _sim.ready(me, BattleSim.DODGE):
			return _sim.cast(me, BattleSim.DODGE, side)
	return false


func _reacts(id: int, chance: float) -> bool:
	if not _noticed.has(id):
		if _noticed.size() > 200:
			_noticed.clear()
		_noticed[id] = [_sim.time + REACTION[_level] * _dice.randf_range(0.8, 1.3), _dice.randf() < chance]
	if not _noticed[id][1] or _sim.time < _noticed[id][0]:
		return false
	if id != _busy_with:
		if _sim.time < _fresh_at:
			return false
		_busy_with = id
	_fresh_at = _sim.time + TIRED[_level]
	return true


func _attack(foe: BattleSim.Fighter) -> void:
	var to := foe.at - me.at
	var far := to.length()
	for slot: int in [4, 3, 2, 1]:
		var skill := me.hero.skills[slot]
		if _sim.ready(me, slot) and _dice.randf() < EAGER[_level] and _worth(skill, foe, far):
			if _use(slot, skill, foe):
				return
	var basic := me.hero.skills[0]
	if _sim.ready(me, 0) and far < basic.reach + BattleSim.BODY and (basic.kind != Skill.Kind.SHOT or not _sim.blocked(me.at, foe.at)):
		_use(0, basic, foe)


func _use(slot: int, skill: Skill, foe: BattleSim.Fighter) -> bool:
	if not _sim.cast(me, slot, lead(me, foe, skill, _seen_moving).rotated(_dice.randfn(0.0, MISS[_level]))):
		return false
	_rest = PAUSE[_level] * _dice.randf_range(0.6, 1.4)
	return true


func _worth(skill: Skill, foe: BattleSim.Fighter, far: float) -> bool:
	match skill.kind:
		Skill.Kind.SHOT:
			return far < skill.reach * 0.9 and not _sim.blocked(me.at, foe.at, skill.radius)
		Skill.Kind.SLASH:
			return far < skill.reach
		Skill.Kind.RUSH:
			return far < skill.reach and far > 1.2 and not _sim.blocked(me.at, foe.at)
		Skill.Kind.BLAST, Skill.Kind.RAIN:
			return far < skill.reach + skill.radius * 0.4
		Skill.Kind.LINE:
			return far < skill.reach * 0.75
		Skill.Kind.NOVA:
			return far < skill.radius * (0.7 if skill.delay > 0.0 else 1.0)
		Skill.Kind.STORM:
			return far < skill.radius
		Skill.Kind.SHIELD:
			if skill.heal > 0.0:
				return me.health < me.hero.health - skill.heal
			return far < 6.0 and me.shield <= 0.0
	return false


## Where to aim so the skill meets a moving target. Also used for the automatic aim of the player.
static func lead(from: BattleSim.Fighter, foe: BattleSim.Fighter, skill: Skill, moving: Vector2) -> Vector2:
	var to := foe.at - from.at
	var wait := skill.windup
	match skill.kind:
		Skill.Kind.SHOT:
			wait += to.length() / skill.speed
		Skill.Kind.BLAST, Skill.Kind.LINE, Skill.Kind.RAIN:
			wait += skill.delay * 0.6
	return to + moving.limit_length(foe.hero.speed) * wait * 0.8
