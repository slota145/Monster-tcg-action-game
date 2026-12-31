class_name BattleSim
extends RefCounted
## The rules of a fight, without any graphics: moves in fixed steps on a flat arena (Vector2, meters).
## Players and AI steer with Fighter.move and cast(). What happened lands in `events` for the view.
## Ready for more than two fighters: everything goes by teams.

const STEP := 1.0 / 60.0
const HALF := Vector2(13.0, 9.0)
const BODY := 0.6
const DODGE := 5
const DODGE_COOLDOWN := 2.4
const DODGE_SPEED := 19.0
const DODGE_TIME := 0.22
const FULL := 100.0
const BUFFER := 0.25
const BURN_TIME := 3.0
const TICK := 0.3
## In a bush you are seen only from this close, or while attacking.
const BUSH_SIGHT := 2.6


class Fighter:
	extends RefCounted
	var id := 0
	var team := 0
	var hero: Heroes.Hero
	var at := Vector2.ZERO
	var before := Vector2.ZERO
	var facing := Vector2.RIGHT
	## Wanted direction, length up to 1.
	var move := Vector2.ZERO
	var push := Vector2.ZERO
	var health := 0.0
	var shield := 0.0
	var shield_left := 0.0
	var haste := 1.0
	var charge := 0.0
	var waits: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	## Skill being cast, or -1.
	var casting := -1
	var cast_left := 0.0
	var aim := Vector2.RIGHT
	var rush_left := 0.0
	var rush_speed := 0.0
	var rush_skill: Skill
	var rush_hit: Array[int] = []
	var safe := 0.0
	var stun := 0.0
	var slow := 0.0
	var burn := 0.0
	var burn_left := 0.0
	var burn_by := -1
	var revealed := 0.0
	var next_slot := -1
	var next_aim := Vector2.ZERO
	var next_left := 0.0

	func alive() -> bool:
		return health > 0.0

	func part() -> float:
		return clampf(health / hero.health, 0.0, 1.0)


class Shot:
	extends RefCounted
	var id := 0
	var by := 0
	var skill: Skill
	var at := Vector2.ZERO
	var before := Vector2.ZERO
	var way := Vector2.RIGHT
	var left := 0.0


class Zone:
	extends RefCounted
	var id := 0
	var by := 0
	var skill: Skill
	var at := Vector2.ZERO
	var radius := 1.0
	## Until it goes off.
	var wait := 0.0
	var total := 0.0
	## Storm: how long it goes on.
	var lasts := 0.0
	var tick := 0.0
	## Shared by the blasts of one line, so each hurts a fighter once.
	var hit: Array[int] = []


class Rock:
	extends RefCounted
	var id := 0
	var at := Vector2.ZERO
	var radius := 1.0
	var health := 320.0


var arena: Arenas.Arena
var fighters: Array[Fighter] = []
var shots: Array[Shot] = []
var zones: Array[Zone] = []
var rocks: Array[Rock] = []
## x, y = middle, z = radius
var bushes: Array[Vector3] = []
var events: Array[Dictionary] = []
var time := 0.0
var limit := 90.0
var over := false
## Winning team, -1 = a draw.
var winner := -1
var _next_id := 1
## Always the same, so a fight can be repeated exactly.
var _dice := RandomNumberGenerator.new()


func _init(place: StringName = &"plac") -> void:
	arena = Arenas.get_arena(place)
	for spot: Vector3 in arena.rocks:
		var rock := Rock.new()
		rock.id = _id()
		rock.at = Vector2(spot.x, spot.y)
		rock.radius = spot.z
		rocks.append(rock)
	bushes = arena.bushes.duplicate()


func add(hero: Heroes.Hero, team: int, at: Vector2) -> Fighter:
	var f := Fighter.new()
	f.id = fighters.size()
	f.team = team
	f.hero = hero
	f.at = at
	f.before = at
	f.facing = Vector2(-signf(at.x) if at.x else 1.0, 0.0)
	f.health = hero.health
	fighters.append(f)
	return f


func take_events() -> Array[Dictionary]:
	var out := events
	events = []
	return out


func rivals(f: Fighter) -> Array[Fighter]:
	return fighters.filter(func(o: Fighter) -> bool: return o.team != f.team and o.alive())


func sees(viewer: Fighter, other: Fighter) -> bool:
	if other.team == viewer.team or other.revealed > 0.0 or viewer.at.distance_to(other.at) < BUSH_SIGHT:
		return true
	for bush: Vector3 in bushes:
		if other.at.distance_to(Vector2(bush.x, bush.y)) < bush.z:
			return false
	return true


func nearest_seen(f: Fighter) -> Fighter:
	var best: Fighter
	for o: Fighter in rivals(f):
		if sees(f, o) and (best == null or f.at.distance_to(o.at) < f.at.distance_to(best.at)):
			best = o
	return best


## Is a rock in the way?
func blocked(from: Vector2, to: Vector2, wide := 0.3) -> bool:
	for rock: Rock in rocks:
		if Geometry2D.get_closest_point_to_segment(rock.at, from, to).distance_to(rock.at) < rock.radius + wide:
			return true
	return false


func ready(f: Fighter, slot: int) -> bool:
	return f.waits[slot] <= 0.0 and (slot != 4 or f.charge >= FULL)


## Slot 0-4 = skills of the hero, DODGE. `aim` = where to, relative to the fighter.
## Asked a moment too early, it is remembered and done when possible.
func cast(f: Fighter, slot: int, aim: Vector2) -> bool:
	if over or not f.alive():
		return false
	var busy := f.stun > 0.0 or f.rush_left > 0.0 or (f.casting >= 0 and (slot != DODGE or f.casting == 4))
	if busy or not ready(f, slot):
		if f.waits[slot] <= BUFFER and (slot != 4 or f.charge >= FULL):
			f.next_slot = slot
			f.next_aim = aim
			f.next_left = BUFFER
		return false
	f.next_slot = -1
	if aim.length() < 0.05:
		aim = f.facing
	if slot == DODGE:
		f.casting = -1
		f.waits[DODGE] = DODGE_COOLDOWN
		f.aim = aim.normalized()
		f.facing = f.aim
		f.rush_left = DODGE_TIME
		f.rush_speed = DODGE_SPEED
		f.rush_skill = null
		f.safe = DODGE_TIME + 0.05
		_tell("dodge", {"who": f.id})
		return true
	var skill := f.hero.skills[slot]
	f.casting = slot
	f.cast_left = skill.windup
	f.aim = aim
	f.facing = aim.normalized()
	f.waits[slot] = skill.cooldown
	f.revealed = 1.0
	if slot == 4:
		f.charge = 0.0
		f.safe = maxf(f.safe, skill.windup)  # nobody loses an ultimate halfway
	_tell("cast", {"who": f.id, "slot": slot})
	return true


func step() -> void:
	if over:
		return
	time += STEP
	for f: Fighter in fighters:
		f.before = f.at
		if f.alive():
			_step_fighter(f)
	_part_bodies()
	for shot: Shot in shots.duplicate():
		_step_shot(shot)
	for zone: Zone in zones.duplicate():
		_step_zone(zone)
	_judge()


func _step_fighter(f: Fighter) -> void:
	for i: int in f.waits.size():
		f.waits[i] = maxf(0.0, f.waits[i] - STEP)
	f.safe = maxf(0.0, f.safe - STEP)
	f.slow = maxf(0.0, f.slow - STEP)
	f.revealed = maxf(0.0, f.revealed - STEP)
	f.charge = minf(FULL, f.charge + 1.2 * STEP)
	f.shield_left = maxf(0.0, f.shield_left - STEP)
	if f.shield_left <= 0.0:
		f.shield = 0.0
	if f.burn_left > 0.0:
		f.burn_left -= STEP
		_lose(f, f.burn * STEP)
	if f.stun > 0.0:
		f.stun -= STEP
	elif f.rush_left > 0.0:
		_step_rush(f)
	else:
		var way := f.move.limit_length(1.0)
		var pace := f.hero.speed * (0.6 if f.slow > 0.0 else 1.0) * (0.45 if f.casting >= 0 else 1.0) * (f.haste if f.shield > 0.0 else 1.0)
		f.at += way * pace * STEP
		if f.casting >= 0:
			f.cast_left -= STEP
			if f.cast_left <= 0.0:
				var slot := f.casting
				f.casting = -1
				_release(f, f.hero.skills[slot])
		elif way.length() > 0.1:
			f.facing = way.normalized()
		if f.next_slot >= 0:
			f.next_left -= STEP
			if f.next_left <= 0.0:
				f.next_slot = -1
			elif f.casting < 0 and ready(f, f.next_slot):
				cast(f, f.next_slot, f.next_aim)
	f.at += f.push * STEP
	f.push = f.push.move_toward(Vector2.ZERO, 40.0 * STEP)
	_keep_in(f)


func _step_rush(f: Fighter) -> void:
	f.rush_left -= STEP
	f.at += f.aim.normalized() * f.rush_speed * STEP
	if f.rush_skill == null:
		return
	for o: Fighter in rivals(f):
		if o.id not in f.rush_hit and o.at.distance_to(f.at) < f.rush_skill.radius + BODY:
			f.rush_hit.append(o.id)
			_hurt(o, f, f.rush_skill, f.aim.normalized())


func _keep_in(f: Fighter) -> void:
	for rock: Rock in rocks:
		var away := f.at - rock.at
		var room := rock.radius + BODY
		if away.length() < room:
			f.at = rock.at + (away.normalized() if away.length() > 0.001 else Vector2.RIGHT) * room
	f.at = f.at.clamp(-HALF + Vector2.ONE * BODY, HALF - Vector2.ONE * BODY)


func _part_bodies() -> void:
	for a: Fighter in fighters:
		for b: Fighter in fighters:
			if a.id >= b.id or not a.alive() or not b.alive() or a.rush_left > 0.0 or b.rush_left > 0.0:
				continue
			var away := b.at - a.at
			var over_by := BODY * 2.0 - away.length()
			if over_by > 0.0:
				var way := away.normalized() if away.length() > 0.001 else Vector2.RIGHT
				a.at -= way * over_by * 0.5
				b.at += way * over_by * 0.5
				_keep_in(a)
				_keep_in(b)


func _release(f: Fighter, skill: Skill) -> void:
	var way := f.aim.normalized()
	_tell("release", {"who": f.id, "skill": skill, "way": way})
	if skill.heal > 0.0:
		_heal(f, skill.heal)
	match skill.kind:
		Skill.Kind.SHOT:
			for i: int in skill.count:
				var turn := 0.0 if skill.count == 1 else deg_to_rad(lerpf(-skill.spread, skill.spread, float(i) / (skill.count - 1)) * 0.5)
				var shot := Shot.new()
				shot.id = _id()
				shot.by = f.id
				shot.skill = skill
				shot.way = way.rotated(turn)
				shot.at = f.at + shot.way * BODY
				shot.before = shot.at
				shot.left = skill.reach
				shots.append(shot)
		Skill.Kind.SLASH:
			for o: Fighter in rivals(f):
				var to := o.at - f.at
				if to.length() < skill.reach + BODY and (to.length() < BODY * 2.0 or absf(way.angle_to(to)) < deg_to_rad(skill.spread * 0.5) + 0.12):
					_hurt(o, f, skill, to.normalized())
			for rock: Rock in rocks.duplicate():
				var to := rock.at - f.at
				if to.length() < skill.reach + rock.radius and absf(way.angle_to(to)) < deg_to_rad(skill.spread * 0.5):
					_hurt_rock(rock, skill.damage)
		Skill.Kind.RUSH:
			f.aim = way
			f.rush_left = skill.reach / skill.speed
			f.rush_speed = skill.speed
			f.rush_skill = skill
			f.rush_hit = []
			f.safe = maxf(f.safe, f.rush_left)
		Skill.Kind.BLAST:
			_zone(f, skill, (f.at + f.aim.limit_length(skill.reach)).clamp(-HALF, HALF), skill.delay, [])
		Skill.Kind.LINE:
			var hit: Array[int] = []
			for i: int in skill.count:
				_zone(f, skill, f.at + way * (1.5 + (skill.reach - 1.5) * i / (skill.count - 1)), skill.delay + i * 0.09, hit)
		Skill.Kind.NOVA:
			_zone(f, skill, f.at, skill.delay, [])
		Skill.Kind.RAIN:
			var middle := f.at + f.aim.limit_length(skill.reach)
			for i: int in skill.count:
				var off := Vector2.RIGHT.rotated(i * 2.4 + _dice.randf() * 0.5) * skill.spread * sqrt(float(i) / skill.count)
				_zone(f, skill, (middle + off).clamp(-HALF, HALF), skill.delay + i * 0.11, [])
		Skill.Kind.SHIELD:
			f.shield = skill.damage
			f.shield_left = skill.lasts
			f.haste = skill.haste
		Skill.Kind.STORM:
			_zone(f, skill, f.at, 0.0, []).lasts = skill.lasts


func _zone(f: Fighter, skill: Skill, at: Vector2, wait: float, hit: Array[int]) -> Zone:
	var zone := Zone.new()
	zone.id = _id()
	zone.by = f.id
	zone.skill = skill
	zone.at = at
	zone.radius = skill.radius
	zone.wait = wait
	zone.total = wait
	zone.hit = hit
	zones.append(zone)
	return zone


func _step_shot(shot: Shot) -> void:
	shot.before = shot.at
	var far := shot.skill.speed * STEP
	shot.at += shot.way * far
	shot.left -= far
	var by := fighters[shot.by]
	for o: Fighter in rivals(by):
		if Geometry2D.get_closest_point_to_segment(o.at, shot.before, shot.at).distance_to(o.at) < shot.skill.radius + BODY:
			if o.safe > 0.0:
				continue  # flies through
			_hurt(o, by, shot.skill, shot.way)
			_end_shot(shot, true)
			return
	for rock: Rock in rocks.duplicate():
		if rock.at.distance_to(shot.at) < rock.radius + shot.skill.radius * 0.6:
			_hurt_rock(rock, shot.skill.damage)
			if shot.skill.ultimate:
				continue  # nothing stops it
			_end_shot(shot, true)
			return
	if shot.left <= 0.0 or absf(shot.at.x) > HALF.x or absf(shot.at.y) > HALF.y:
		_end_shot(shot, false)


func _end_shot(shot: Shot, hit: bool) -> void:
	shots.erase(shot)
	_tell("shot_end", {"id": shot.id, "at": shot.at, "skill": shot.skill, "hit": hit})


func _step_zone(zone: Zone) -> void:
	var by := fighters[zone.by]
	if zone.lasts > 0.0:
		if not by.alive():
			zones.erase(zone)
			return
		zone.at = by.at
		zone.lasts -= STEP
		zone.tick -= STEP
		if zone.tick <= 0.0:
			zone.tick = TICK
			_burst(zone, by)
		if zone.lasts <= 0.0:
			zones.erase(zone)
		return
	zone.wait -= STEP
	if zone.wait > 0.0:
		return
	zones.erase(zone)
	_tell("blast", {"at": zone.at, "skill": zone.skill, "radius": zone.radius})
	_burst(zone, by)


func _burst(zone: Zone, by: Fighter) -> void:
	for o: Fighter in rivals(by):
		var to := o.at - zone.at
		if to.length() < zone.radius + BODY * 0.6 and (zone.skill.kind == Skill.Kind.STORM or o.id not in zone.hit):
			zone.hit.append(o.id)
			_hurt(o, by, zone.skill, to.normalized() if to.length() > 0.1 else by.facing)
	for rock: Rock in rocks.duplicate():
		if rock.at.distance_to(zone.at) < zone.radius + rock.radius * 0.5:
			_hurt_rock(rock, zone.skill.damage)


func _hurt(o: Fighter, by: Fighter, skill: Skill, way: Vector2) -> void:
	if o.safe > 0.0:
		_tell("missed", {"who": o.id})
		return
	var factor := Elements.multiplier(skill.element, o.hero.elements)
	var amount := skill.damage * factor
	if arena.element != Elements.Kind.NONE and arena.element == skill.element:
		amount *= Arenas.BOOST
	var taken := minf(o.shield, amount)
	o.shield -= taken
	if not skill.ultimate:  # an ultimate does not pay for the next one
		by.charge = minf(FULL, by.charge + amount * 0.055)
	o.charge = minf(FULL, o.charge + amount * 0.035)
	o.revealed = maxf(o.revealed, 0.8)
	if skill.knock:
		o.push = way * skill.knock
	if taken < amount:
		if skill.stun > 0.0:
			o.stun = maxf(o.stun, skill.stun)
			o.casting = -1
		o.slow = maxf(o.slow, skill.slow)
		if skill.burn > 0.0:
			o.burn = skill.burn * factor
			o.burn_left = BURN_TIME
			o.burn_by = by.id
	_tell("hurt", {"who": o.id, "by": by.id, "amount": amount, "factor": factor, "skill": skill, "way": way, "shield": taken >= amount})
	if skill.drain > 0.0 and by.alive():
		_heal(by, (amount - taken) * skill.drain)
	_lose(o, amount - taken)


func _heal(f: Fighter, amount: float) -> void:
	f.health = minf(f.hero.health, f.health + amount)
	_tell("heal", {"who": f.id, "amount": amount})


func _lose(o: Fighter, amount: float) -> void:
	if not o.alive():
		return
	o.health = maxf(0.0, o.health - amount)
	if not o.alive():
		_tell("down", {"who": o.id})


func _hurt_rock(rock: Rock, amount: float) -> void:
	rock.health -= amount
	if rock.health <= 0.0 and rock in rocks:
		rocks.erase(rock)
		_tell("rock", {"id": rock.id, "at": rock.at, "radius": rock.radius})


## A team wins when only it stands; when the time is up, by the part of health left.
func _judge() -> void:
	var left: Dictionary[int, float] = {}
	var standing: Dictionary[int, bool] = {}
	for f: Fighter in fighters:
		left[f.team] = left.get(f.team, 0.0) + f.part()
		if f.alive():
			standing[f.team] = true
	if standing.size() > 1 and time < limit:
		return
	over = true
	var best := -1.0
	for team: int in left:
		if is_equal_approx(left[team], best):
			winner = -1
		elif left[team] > best:
			best = left[team]
			winner = team
	_tell("over", {"winner": winner})


func _tell(what: String, data: Dictionary) -> void:
	data["what"] = what
	events.append(data)


func _id() -> int:
	_next_id += 1
	return _next_id
