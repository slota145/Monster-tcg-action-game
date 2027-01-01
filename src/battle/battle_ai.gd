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
const PAUSE: Array[float] = [0.85, 0.35, 0.2]
## How fast it backs away from somebody who comes too close; people new to the game cannot catch a perfect runner.
const RETREAT: Array[float] = [0.3, 0.45, 0.85]
## Chance to use a skill when it could.
const EAGER: Array[float] = [0.22, 0.45, 0.8]
## Chance to take the double of Mirello for himself.
const FOOLED: Array[float] = [0.8, 0.55, 0.35]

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
	if me.tied_to >= 0 and _sim.ready(me, BattleSim.DODGE) and _dice.randf() < [0.004, 0.012, 0.035][_level]:
		if _sim.cast(me, BattleSim.DODGE, me.at - _sim.fighters[me.tied_to].at):
			return
	if foe and (_parcel(foe) or _ride(foe)):
		return
	if me.note:
		_hold_note(foe)
		return
	_think -= BattleSim.STEP
	_rest -= BattleSim.STEP
	if _think <= 0.0 and foe:
		_think = 0.12
		if _rest <= 0.0:
			_attack(foe)


## Trick.NOTE: lets it go when the enemy is inside the ring and about to run or to hit; waits for the whole note if nobody hurries.
func _hold_note(foe: BattleSim.Fighter) -> void:
	if foe == null:
		return
	var inside := foe.at.distance_to(me.at) < me.note.radius - 0.2
	if not inside:
		me.move = (foe.at - me.at).normalized()
	elif foe.casting > 0 or foe.rush_left > 0.0:
		if _dice.randf() < [0.02, 0.06, 0.15][_level]:
			_sim.let_go(me)
	elif _dice.randf() < [0.004, 0.01, 0.02][_level] or (_level != Level.EASY and (foe.at - foe.before).dot(foe.at - me.at) > 0.0 and foe.at.distance_to(me.at) > me.note.radius - 0.7 and me.note.held > 0.45):
		_sim.let_go(me)


## Passives.PARCELS: dodges to leave a parcel, not only out of danger.
func _parcel(foe: BattleSim.Fighter) -> bool:
	if not me.has(Passives.Kind.PARCELS) or not _sim.ready(me, BattleSim.DODGE) or me.casting >= 0 or _dice.randf() > [0.003, 0.008, 0.02][_level]:
		return false
	if _sim.my_parcels(me).size() >= Passives.PARCELS or me.at.distance_to(foe.at) > 9.0:
		return false
	var side := (foe.at - me.at).normalized().orthogonal() * _side
	return _sim.cast(me, BattleSim.DODGE, side if _sim.has_room(me.at + side * 3.5) else -side)


## Passives.SURF: a wave towards the enemy when she wants to be closer, across when she is near.
func _ride(foe: BattleSim.Fighter) -> bool:
	if not me.has(Passives.Kind.SURF) or not _sim.ready(me, BattleSim.DODGE) or me.casting >= 0 or _sim.on_wave(me) or _dice.randf() > [0.003, 0.007, 0.014][_level]:
		return false
	var to := foe.at - me.at
	if to.length() > 10.0:
		return false
	var way := to if to.length() > me.likes() + 2.5 and me.part() > 0.25 else to.orthogonal() * _side
	return _sim.cast(me, BattleSim.DODGE, way if _sim.has_room(me.at + way.normalized() * 3.5) else -way)


## Passives.RUBIES: takes a drop that is near; a rival who has understood them steps on one that is almost under their feet.
func _rubies() -> Vector2:
	var best := Vector2.ZERO
	for ruby: BattleSim.Ruby in _sim.rubies:
		var to := ruby.at - me.at
		var mine := ruby.by == me.id
		if ruby.flies or to.length() > (4.5 if mine else 2.6) or (mine and me.part() > 0.97) or not _knows(ruby.id, [0.55, 0.8, 0.95][_level] if mine else SEES_ZONE[_level] * 0.6):
			continue
		if best == Vector2.ZERO or to.length() < best.length():
			best = to
	return best.normalized() * 1.4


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
	var likes := me.likes()
	if foe.dare > 0.0 and _holds_back(foe):
		likes = maxf(likes, 4.5)
	if foe.giant > 0.0:  # nobody boxes with a giant
		likes = maxf(likes, [3.0, 5.5, 7.5][_level])
	if foe.frozen > 70.0 and foe.frozen_left < 2.0:  # soon it will hurt them: no need to give them anything to hit
		likes += [0.0, 1.0, 2.5][_level]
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
	if me.has(Passives.Kind.ROCK) and _level != Level.EASY:
		wish += _to_rock(foe)
	return (wish + _ground() + _rubies()).limit_length(1.0)


## A rock that is near anyway is a good place for Passives.ROCK.
func _to_rock(foe: BattleSim.Fighter) -> Vector2:
	for rock: BattleSim.Rock in _sim.rocks:
		var to := rock.at - me.at
		if to.length() < rock.radius + 3.5 and to.length() > rock.radius + BattleSim.BODY + 0.6 and rock.at.distance_to(foe.at) < 6.0:
			return to.normalized() * 0.5
	return Vector2.ZERO


## Out of fire and water, into the own warm light.
func _ground() -> Vector2:
	var out := Vector2.ZERO
	for pool: BattleSim.Pool in _sim.pools:
		var from := me.at - pool.at
		var mine := _sim.fighters[pool.by].team == me.team
		if mine:
			if pool.by == me.id and pool.skill.pool_heal > 0.0 and me.part() < 0.9 and from.length() > pool.radius * 0.5 and from.length() < pool.radius + 3.0:
				out -= from.normalized() * 1.5
			continue
		if not pool.holds(me.at, BattleSim.BODY) or not _knows(pool.id, SEES_ZONE[_level]):
			continue
		if pool.inner > 0.0:  # a ring: stay on your side
			out += from.normalized() * (1.5 if from.length() > pool.inner + BattleSim.BODY else -1.5)
		else:
			out += (from.normalized() if from.length() > 0.2 else Vector2.RIGHT) * 1.5
	return out


## Gets out of marked circles and away from shots. True when it dodged.
func _avoid() -> bool:
	for zone: BattleSim.Zone in _sim.zones:
		if _sim.fighters[zone.by].team == me.team:
			continue
		var from := me.at - zone.near(me.at)
		if zone.half:  # only what comes next counts, and only on its side
			if from.dot(zone.half) < -BattleSim.BODY or _sim.zones.any(func(z: BattleSim.Zone) -> bool: return z.by == zone.by and z.skill == zone.skill and z.wait < zone.wait):
				continue
		if zone.armed > 0.0:  # seen from afar, so that there is time to think; only then: is it in the way?
			if from.length() > zone.radius + 3.0 or not _knows(zone.id, SEES_ZONE[_level]) or from.length() > zone.radius * 0.7 + 0.7:
				continue
		if from.length() < zone.inner - BattleSim.BODY or from.length() > zone.radius + BattleSim.BODY + (1.5 if zone.lasts > 0.0 else 0.2) or (zone.armed <= 0.0 and not _reacts(zone.id, SEES_ZONE[_level])):
			continue
		var out := from.normalized() if from.length() > 0.2 else Vector2.RIGHT.rotated(_dice.randf() * TAU)
		if zone.skill.kind == Skill.Kind.LINE and not zone.skill.across:
			var line := (zone.at - _sim.fighters[zone.by].at).normalized().orthogonal()
			out = line * (1.0 if from.dot(line) >= 0.0 else -1.0)
		if zone.armed > 0.0:  # a trap: around it, not away
			var along := from.orthogonal().normalized()
			out = (from.normalized() + along * (1.0 if along.dot(_seen - me.at) >= 0.0 else -1.0) * 1.3).normalized()
		elif zone.inner > 0.0 and not _sim.zones.any(func(z: BattleSim.Zone) -> bool: return z.by == zone.by and z.skill == zone.skill and z.radius <= zone.inner + 0.01):
			if (from.length() - zone.inner + BattleSim.BODY) / me.hero.speed < zone.wait + 0.1:
				out = -out  # where it has already roared
		var needs := (zone.radius + BattleSim.BODY - from.length()) / me.hero.speed
		if zone.half and (from.dot(zone.half) + BattleSim.BODY) / me.hero.speed < needs:  # over the line
			needs = (from.dot(zone.half) + BattleSim.BODY) / me.hero.speed
			out = -zone.half
		me.move = out
		if zone.armed > 0.0:
			continue  # other dangers come first
		if zone.skill.trick == Skill.Trick.FOREST and zone.wait < zone.total - BattleSim.FOREST_SHUTS and zone.radius - from.length() < 2.0 and _sim.ready(me, BattleSim.DODGE):
			return _sim.cast(me, BattleSim.DODGE, out)
		if (zone.lasts > 0.0 or needs > zone.wait) and _sim.ready(me, BattleSim.DODGE) and (zone.lasts > 0.0 or zone.wait < 0.3):
			return _sim.cast(me, BattleSim.DODGE, out)
		return false
	for ray: BattleSim.Ray in _sim.rays:
		if _sim.fighters[ray.by].team == me.team or not BattleSim.in_ray(ray, me.at, BattleSim.BODY * 1.6) or not _knows(ray.id, SEES_ZONE[_level]):
			continue
		var line := (ray.to - ray.from).normalized().orthogonal()
		me.move = line * (1.0 if (me.at - ray.from).dot(line) >= 0.0 else -1.0)
		return false
	for shot: BattleSim.Shot in _sim.shots:
		if _sim.fighters[shot.by].team == me.team or shot.wait > 0.0 or shot.gift > 0.0 or shot.frozen > 0.0:
			continue
		var to := me.at - shot.at
		var along := to.dot(shot.way)
		if along < 0.0 or (along > shot.left and not shot.back) or absf(to.cross(shot.way)) > shot.radius + BattleSim.BODY + 0.1 or not _reacts(shot.id, (SEES_ZONE if shot.skill.trick == Skill.Trick.TWISTER else SEES_SHOT if _strong(shot) else SEES_BASIC)[_level]):
			continue
		var side := shot.way.orthogonal()
		side *= -1.0 if to.dot(side) < 0.0 else 1.0
		me.move = side
		# the dodge is kept for what hurts
		if _strong(shot) and along / shot.skill.speed < 0.2 and _sim.ready(me, BattleSim.DODGE):
			return _sim.cast(me, BattleSim.DODGE, side)
	return false


static func _strong(shot: BattleSim.Shot) -> bool:
	return shot.skill.damage + shot.skill.extra > 60.0 or shot.skill.trick == Skill.Trick.TWISTER


## Has it seen this danger, and had the time to think?
func _knows(id: int, chance: float) -> bool:
	if not _noticed.has(id):
		if _noticed.size() > 200:
			_noticed.clear()
		_noticed[id] = [_sim.time + REACTION[_level] * _dice.randf_range(0.8, 1.3), _dice.randf() < chance]
	return _noticed[id][1] and _sim.time >= _noticed[id][0]


func _reacts(id: int, chance: float) -> bool:
	if not _knows(id, chance):
		return false
	if id != _busy_with:
		if _sim.time < _fresh_at:
			return false
		_busy_with = id
	_fresh_at = _sim.time + TIRED[_level]
	return true


## Trick.DARE: she only waits for a blow. Has this one understood that?
func _holds_back(foe: BattleSim.Fighter) -> bool:
	return _knows(-1000 - roundi((_sim.time + foe.dare) * 2.0), SEES_ZONE[_level])


func _attack(foe: BattleSim.Fighter) -> void:
	if foe.dare > 0.0 and foe.dared <= 0.0 and _holds_back(foe):
		return
	var to := foe.at - me.at
	var far := to.length()
	if _hits_double(foe):
		return
	for slot: int in [4, BattleSim.ROLE, 3, 2, 1]:
		var skill := me.skill(slot)
		if skill == null or not _sim.ready(me, slot):
			continue
		if skill.trick == Skill.Trick.HOOK and me.part() < 0.35 and far < 4.0 and _escape(slot, foe):
			return
		var eager := EAGER[_level] if skill.element != Elements.Kind.WATER or not _sim.wet(foe) else maxf(0.6, EAGER[_level])
		if me.frozen > 60.0:  # break the ice before it hurts
			eager = minf(1.0, eager * 1.5)
		if _dice.randf() < eager and _worth(skill, foe, far):
			if _use(slot, skill, foe):
				return
	var basic := me.skill(0)
	if _sim.ready(me, 0) and far < basic.reach + BattleSim.BODY and (basic.kind != Skill.Kind.SHOT or not _sim.blocked(me.at, foe.at) or _sim.gem_aim(me, foe, false)):
		_use(0, basic, foe)


## Trick.DOUBLE: a mirror fools those who do not look closely; the better the rival, the less often. The double has to be closer than the real one.
func _hits_double(foe: BattleSim.Fighter) -> bool:
	for double: BattleSim.Helper in _sim.doubles(me):
		var to := double.at - me.at
		if not _noticed.has(double.id):
			_noticed[double.id] = [0.0, _dice.randf() < FOOLED[_level]]
		if not _noticed[double.id][1] or to.length() > foe.at.distance_to(me.at) + 0.5 or _sim.blocked(me.at, double.at):
			continue
		for slot: int in [0, 1, 2, 3]:
			var skill := me.skill(slot)
			if _sim.ready(me, slot) and to.length() < skill.reach and (slot == 0 or (skill.kind in [Skill.Kind.SHOT, Skill.Kind.SLASH] and _dice.randf() < EAGER[_level] * 0.5)):
				if _sim.cast(me, slot, to.rotated(_dice.randfn(0.0, MISS[_level]))):
					_rest = PAUSE[_level] * _dice.randf_range(0.6, 1.4)
					return true
	return false


func _use(slot: int, skill: Skill, foe: BattleSim.Fighter) -> bool:
	var aim := tap_aim(_sim, me, foe, skill, _seen_moving)
	if aim == Vector2.ZERO:
		return false
	if not _sim.cast(me, slot, aim.rotated(_dice.randfn(0.0, MISS[_level]))):
		return false
	_rest = PAUSE[_level] * _dice.randf_range(0.6, 1.4)
	return true


## Where a tap goes, for people and for the AI: ahead of the enemy, around a rock for a ray, away for a fragile hero who blinks.
## ZERO = there is no good way.
static func tap_aim(sim: BattleSim, from: BattleSim.Fighter, foe: BattleSim.Fighter, skill: Skill, moving: Vector2) -> Vector2:
	var aim := lead(from, foe, skill, moving)
	if skill.trick == Skill.Trick.EXPRESS and sim.express_path(from, aim.normalized(), skill.reach).size() > 2:
		return aim
	if not sim.my_crystals(from).is_empty() and (skill.kind == Skill.Kind.BEAM or (skill.kind == Skill.Kind.SHOT and skill.card.is_empty())):
		var through := sim.gem_aim(from, foe, skill.kind == Skill.Kind.BEAM)
		if through:
			return through
	if skill.kind == Skill.Kind.BEAM and sim.blocked(from.at, foe.at, 0.1):
		return _bank(sim, from, skill, foe)
	if skill.kind == Skill.Kind.BLINK and skill.trick not in [Skill.Trick.BEHIND, Skill.Trick.SWAP, Skill.Trick.QUICKSAND] and from.likes() > 5.0 and from.at.distance_to(foe.at) < 8.5:
		var away := (from.at - foe.at).normalized()
		var side := away.orthogonal() * (1.0 if away.orthogonal().dot(-from.at) >= 0.0 else -1.0)
		var ways: Array[Vector2] = [side, away, -side, -away]
		if from.at.distance_to(foe.at) < 4.2:  # the flash stays with the enemy
			ways = [away, (away + side).normalized(), side, (away - side).normalized(), -side, -away]
		for way: Vector2 in ways:  # never next to them, never into a wall
			if sim.has_room(from.at + way * skill.reach):
				return way * skill.reach
		return ways[0] * skill.reach
	return aim


## A way for a ray that reaches the enemy after bouncing.
static func _bank(sim: BattleSim, from: BattleSim.Fighter, skill: Skill, foe: BattleSim.Fighter) -> Vector2:
	for i: int in 60:
		var way := Vector2.RIGHT.rotated(i * TAU / 60.0)
		var path := sim.beam_path(from.at, way, skill.reach, skill.count)
		for j: int in range(1, path.size() - 1):
			if Geometry2D.get_closest_point_to_segment(foe.at, path[j], path[j + 1]).distance_to(foe.at) < 0.6:
				return way
	return Vector2.ZERO


## Pulls itself to a rock that is far from the enemy.
func _escape(slot: int, foe: BattleSim.Fighter) -> bool:
	for rock: BattleSim.Rock in _sim.rocks:
		var to := rock.at - me.at
		if to.length() > 3.0 and to.length() < me.skill(slot).reach and to.dot(foe.at - me.at) < 0.0:
			return _sim.cast(me, slot, to)
	return false


func _worth(skill: Skill, foe: BattleSim.Fighter, far: float) -> bool:
	match skill.kind:
		Skill.Kind.SHOT:
			if skill.trick == Skill.Trick.WOLVES:
				return far < skill.reach * 0.7
			return far < skill.reach * 0.9 and not _sim.blocked(me.at, foe.at, skill.radius)
		Skill.Kind.SLASH:
			if skill.trick == Skill.Trick.DEFLECT and _level != Level.EASY:
				for shot: BattleSim.Shot in _sim.shots:
					if _sim.fighters[shot.by].team != me.team and _strong(shot) and shot.at.distance_to(me.at) < skill.reach and shot.way.dot(me.at - shot.at) > 0.0:
						return true
			return far < skill.reach
		Skill.Kind.BEAM:
			return far < skill.reach * 0.7 or (skill.trick == Skill.Trick.EXPRESS and (far < skill.reach or _sim.express_path(me, me.facing, skill.reach).size() > 2))
		Skill.Kind.BLINK:
			if skill.trick == Skill.Trick.SWAP:  # darkness where I stand, light at the shadow
				return far < skill.radius + 0.4 or foe.at.distance_to(me.shade) < skill.radius
			if me.likes() > 5.0 and skill.trick not in [Skill.Trick.BEHIND, Skill.Trick.QUICKSAND]:
				return far < 4.2  # a shooter runs away with it
			return far < skill.reach + 0.5
		Skill.Kind.RUSH:
			return far < skill.reach and far > 1.2 and not _sim.blocked(me.at, foe.at)
		Skill.Kind.BLAST when skill.trick == Skill.Trick.ENCORE:  # with a role it is worth much more
			return far < skill.reach and (me.last_role != null or _dice.randf() < 0.03)
		Skill.Kind.BLAST, Skill.Kind.RAIN:
			return far < skill.reach + skill.radius * 0.4
		Skill.Kind.LINE:
			return far < _sim.line_reach(me, skill) * 0.75
		Skill.Kind.NOVA:
			if skill.pool_heal > 0.0 and me.part() < 0.7 and far > 3.0:
				return true
			if skill.trick == Skill.Trick.PAL:
				return far < 7.0
			if skill.trick == Skill.Trick.DOUBLE:
				return far < 7.5
			if skill.trick == Skill.Trick.SHATTER and far < 8.0 and _sim.near_rocks(me).size() == 2 and _dice.randf() < 0.04:
				return true
			if skill.trick == Skill.Trick.NIGHT:
				return far < 9.0
			if skill.trick == Skill.Trick.MOON:  # when there is something to heal, or the first blast hits
				return far < 7.0 and (me.part() < 0.7 or far < skill.radius * 0.7)
			if skill.trick == Skill.Trick.NOTE:
				return far < skill.radius * (0.6 if foe.stun <= 0.0 and foe.slow <= 0.0 else 0.85)
			if skill.trick == Skill.Trick.ZERO:
				return far < skill.radius * 0.62
			return far < skill.radius * (0.7 if skill.delay > 0.0 else 1.0)
		Skill.Kind.STORM:
			return far < skill.radius
		Skill.Kind.SHIELD:
			if skill.trick == Skill.Trick.DARE:  # somebody is about to hit
				return far < 6.5 and (foe.casting >= 0 or far < 3.5)
			if skill.heal > 0.0:
				return me.health < me.hero.health - skill.heal or (me.has(Passives.Kind.SPILL) and far < 6.0)
			return far < 6.0 and me.shield <= 0.0
	return false


## Where to aim so the skill meets a moving target. Also used for the automatic aim of the player.
static func lead(from: BattleSim.Fighter, foe: BattleSim.Fighter, skill: Skill, moving: Vector2) -> Vector2:
	var to := foe.at - from.at
	if skill.trick == Skill.Trick.LURE:  # behind them: it draws the enemy away from the hero
		return to + to.normalized() * 1.2
	var wait := skill.windup
	match skill.kind:
		Skill.Kind.SHOT:
			wait += minf(to.length() / skill.speed, 0.4 if skill.trick == Skill.Trick.TWISTER else 0.8)
		Skill.Kind.BLAST, Skill.Kind.LINE, Skill.Kind.RAIN, Skill.Kind.BLINK:
			wait += (skill.delay if skill.trick != Skill.Trick.FOREST else BattleSim.FOREST_SHUTS) * 0.6
			if skill.trick == Skill.Trick.TRAP:  # on their way
				if moving.length() < 1.0:
					return to * 0.6
				wait += BattleSim.ARMING + 0.4
	return to + moving.limit_length(foe.hero.speed) * wait * 0.8
