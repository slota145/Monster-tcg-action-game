class_name BattleSim
extends RefCounted
## The rules of a fight, without any graphics: moves in fixed steps on a flat arena (Vector2, meters).
## Players and AI steer with Fighter.move and cast(). What happened lands in `events` for the view.
## Ready for more than two fighters: everything goes by teams.

const STEP := 1.0 / 60.0
const HALF := Vector2(13.0, 9.0)
const BODY := 0.6
const DODGE := 5
## Passives.ROLE: the slot of the stolen skill.
const ROLE := 6
const DODGE_COOLDOWN := 2.4
const DODGE_SPEED := 17.0
## Nobody is stunned again and again.
const STEADY := 0.9
const MOST_STUN := 1.2
## For how long the second jump of Trick.AGAIN waits.
const AGAIN_TIME := 2.5
## Time between the rings of Trick.WAVES: enough to jump where it has already roared.
const RING_GAP := 0.42
## A trap needs this long before it can snap.
const ARMING := 0.45
const DODGE_TIME := 0.22
const FULL := 100.0
const BUFFER := 0.25
const TICK := 0.3
## Water hurts more when somebody stands in it.
const WET := 1.25
const MARKS := 3
## Trick.CROWN: how often it shoots and how far; Trick.PAL: how often and how far it jumps, for how long it flies.
const SPARKS := 0.75
const SPARKS_FAR := 8.0
const PAL_REST := 1.7
const PAL_FAR := 7.5
const PAL_JUMP := 0.5
## Trick.ANTLERS: so many more for a hero who has almost no health left.
const ANTLERS_MORE := 3
## Trick.FOREST: the time to run out before it shuts, how often it burns, how small it gets, how much it grows after Passives.RISE.
const FOREST_SHUTS := 0.65
const FOREST_BURNS := 0.5
const FOREST_END := 0.55
const FOREST_RISEN := 1.2
## Whoever breaks out is burnt as by so many of these at once.
const FOREST_WAY_OUT := 2.5
## Trick.THIN_ICE: how fast somebody who slides can change their way (m/s each second), and how fast its hero skates.
const ICE_GRIP := 4.0
const ICE_SKATES := 1.25
## Trick.ZERO: how long the frost spreads, how fast it slows down, how much at the end.
const ZERO_SPREADS := 0.4
const ZERO_CHILLS := 1.4
const ZERO_MOST := 0.6
## Trick.LADLE: how soon a melted rock splashes.
const MELTS := 0.22
## Trick.MASTERPIECE: when its rays begin to burn, when everything breaks, the width of a ray, seconds between its
## touches, and its part of the damage.
const RAYS_BURN := 0.45
const RAYS_END := 2.0
const RAY_WIDE := 0.35
const RAY_GAP := 0.4
const RAY_PART := 0.33
const RAYS_LEAST := 3
## Trick.DARE: what is left of a blow she waits for, how much of it goes into the answer, and how soon that comes.
const DARE_TAKES := 0.4
const DARE_GIVES := 1.1
const DARE_ANSWER := 0.14
## Trick.QUICKSAND: how fast the serpent goes under the ground (m/s), and never shorter than this.
const DIVE_SPEED := 15.0
const DIVE_LEAST := 0.28
## Trick.DANCE: the length of the chain; the one who leads gives way less. Farther than SNAP it breaks.
const CHAIN := 3.4
const CHAIN_LEADS := 0.25
const CHAIN_SNAP := 4.0
## Trick.NOTE: no note is shorter; where its ring begins; how she walks meanwhile; a hit this strong breaks it; a whole one stuns.
const NOTE_LEAST := 0.3
const NOTE_FROM := 1.9
const NOTE_PACE := 0.3
const NOTE_BREAKS := 80.0
const NOTE_STUNS := 0.7
## Trick.VERNISSAGE: half of the length of a band, time between two of them, and from the last one to the end of the show.
const BAND := 5.2
const BAND_GAP := 0.28
const BANDS_END := 0.95
const BAND_HEALS := 90.0
## Trick.CLAWS: how long he is only smoke, from where somebody sees him coming (radians), and the fear it brings.
const SMOKE := 0.4
const LOOKS := 1.15
const CLAWS_FEAR := 0.35
## Trick.NIGHT: how far one sees, time to the first flash and between them, from a flash to the leap, half of its length.
const NIGHT_SIGHT := 3.6
const NIGHT_FIRST := 0.5
const NIGHT_GAP := 0.45
const NIGHT_WARNS := 0.55
const NIGHT_LEAP := 3.6
## He leaps where the enemy will be: part of their way until then.
const NIGHT_LEADS := 0.6
## Trick.DOUBLE: its health and body, how often it attacks and how far, how many shards fly out of it, and how he slips away from it.
const DOUBLE_HEALTH := 190.0
const DOUBLE_BODY := 0.55
const DOUBLE_REST := 0.8
const DOUBLE_FAR := 8.0
const DOUBLE_SHARDS := 5
const DOUBLE_SLIPS := 1.35
const DOUBLE_SLIPS_TIME := 1.3
## Trick.ENCORE: how far from the enemy the mirrors stand, and the power of a role in each of them.
const MIRRORS := 3
const MIRRORS_FAR := 3.1
const ENCORE := 0.8
## Trick.CATCH: how fast she drifts in the air, and when she falls even if nobody comes.
const AIR_PACE := 0.9
const AIR_MOST := 1.6
## Trick.BATS: how far they still fly after the arcs have met.
const BATS_ON := 1.8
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
	## The card behind the shield, if it has something to say at the end.
	var shield_skill: Skill
	var answer_wait := 0.0
	## Faster legs for a while.
	var quick := 1.0
	var quick_left := 0.0
	## Stars of light that stick to this fighter.
	var marks := 0
	var marks_left := 0.0
	var charge := 0.0
	var waits: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	## Skill being cast, or -1.
	var casting := -1
	var cast_left := 0.0
	var aim := Vector2.RIGHT
	var rush_left := 0.0
	var rush_speed := 0.0
	var rush_skill: Skill
	var rush_hit: Array[int] = []
	var rush_from := Vector2.ZERO
	var rush_slot := -1
	## Trick.AGAIN: for how long the second use waits, and how much of the cooldown comes back when it is not used.
	var again_left := 0.0
	var again_wait := 0.0
	var again_slot := -1
	var rush_second := false
	## Trick.CARRY: who is being pushed (never somebody who dodged).
	var rush_carried: Array[int] = []
	var safe := 0.0
	var stun := 0.0
	## How long this stun has already lasted.
	var stunned := 0.0
	var slow := 0.0
	## After a stun nothing stuns again for this long.
	var steady := 0.0
	var revealed := 0.0
	var next_slot := -1
	var next_aim := Vector2.ZERO
	var next_left := 0.0
	## Fire touched them not long ago.
	var burn := 0.0
	# what passives remember (passives.gd)
	var body := BODY
	## A skill that hits many times counts once.
	var passive_wait := 0.0
	var risen := false
	## Seconds stolen since the last watch.
	var stolen := 0
	var pressure := 0.0
	## For how long the giant is still out.
	var giant := 0.0
	## Passives.RUNNING: 0-1.
	var run := 0.0
	## Passives.SHADE: where the shadow stands, and what it can do (slot -> weaker skill).
	var shade := Vector2.ZERO
	var shade_skills: Dictionary[int, Skill] = {}
	## Held by roots: for how long.
	var root := 0.0
	## Passives.FROZEN: pain that waits in the ice, and for how long.
	var frozen := 0.0
	var frozen_left := 0.0
	## How fast they go now; on thin ice it hardly changes.
	var glide := Vector2.ZERO
	var sliding := false
	## Trick.ZERO: 0-1.
	var chill := 0.0
	## Passives.CHEER: hits in a row, until when the row waits, and when the next hit can count.
	var streak := 0
	var streak_left := 0.0
	var streak_wait := 0.0
	## Sees nobody for so long.
	var blind := 0.0
	## Trick.DARE: still waits for a blow, and how hard it was.
	var dare := 0.0
	var dared := 0.0
	var dare_skill: Skill
	## Passives.CRUMBLE: is sand for so long.
	var crumble := 0.0
	## Trick.QUICKSAND: under the ground, from and to where.
	var dive := 0.0
	var dive_total := 0.0
	var dive_from := Vector2.ZERO
	var dive_to := Vector2.ZERO
	## Trick.DANCE: who holds the other end of the chain (-1 = nobody), for how long.
	var tied_to := -1
	var tied_left := 0.0
	var tied_skill: Skill
	## Passives.LEFTOVERS: skills that have not hit anybody yet.
	var throws: Array[Throw] = []
	## Trick.NOTE: is singing, and still holds it (let_go() ends it).
	var note: Zone
	var holds := true
	## Passives.COLOURS: the colour of the next skill, and the skills in each colour ("slot:colour").
	var colour := 0
	var painted: Dictionary[String, Skill] = {}
	## Passives.FEAR: 0-1, when it can grow again, runs away for so long and from whom.
	var fear := 0.0
	var brave := 0.0
	var flee := 0.0
	var flee_from := -1
	## Trick.CLAWS: is smoke for so long.
	var smoke := 0.0
	var smoke_skill: Skill
	## Behind whom he comes out (-1 = nobody), and on which side of them: where their back was at the start.
	var smoke_to := -1
	var smoke_side := Vector2.ZERO
	## Trick.NIGHT: leaps that are left, and when the eyes flash again.
	var night_skill: Skill
	var leaps := 0
	var leap_wait := 0.0
	## Passives.ROLE: the skill that waits to be played, the one played now, and the last one stolen (Trick.ENCORE).
	var role: Skill
	var playing: Skill
	var last_role: Skill
	## Trick.MOON: how long it still shines. Passives.RUBIES: when a blow can give a drop again.
	var moon := 0.0
	var ruby_wait := 0.0
	## Trick.CATCH: is in the air for so long at most, and which shot is Brumbo.
	var air := 0.0
	var air_total := 0.0
	var brumbo := -1

	func alive() -> bool:
		return health > 0.0

	func part() -> float:
		return clampf(health / hero.health, 0.0, 1.0)

	func has(passive: Passives.Kind) -> bool:
		return hero.passive == passive

	## Slot 0-4 and ROLE (null when there is nothing to play); the giant hits with his own fists.
	func skill(slot: int) -> Skill:
		if slot == ROLE:
			return playing if casting == ROLE else role
		return hero.giant if slot == 0 and giant > 0.0 else hero.skills[slot]

	## Cannot be seen or touched: only smoke, or somewhere in the night.
	func gone() -> bool:
		return smoke > 0.0 or night_skill != null

	## Distance the AI likes to keep.
	func likes() -> float:
		return 2.2 if giant > 0.0 else hero.likes


class Shot:
	extends RefCounted
	var id := 0
	var by := 0
	var skill: Skill
	var at := Vector2.ZERO
	var before := Vector2.ZERO
	var way := Vector2.RIGHT
	var left := 0.0
	var radius := 0.35
	## Part of the damage of the skill.
	var power := 1.0
	var hit: Array[int] = []
	## Flies to its hero; with a gift it only brings health.
	var back := false
	var gift := 0.0
	## Trick.SWARM: still circles around the hero; `turn` = its place in the circle.
	var wait := 0.0
	var turn := 0.0
	var homing := 0.0
	var tick := 0.0
	var age := 0.0
	## Trick.ZERO: hangs in the air for so long.
	var frozen := 0.0
	## Trick.STICK: the blasts of one throw hurt a fighter once.
	var blast_hit: Array[int] = []
	## It went through a crystal (Passives.SPLIT): only once.
	var split := false
	var slammed: Array[int] = []
	## Trick.BATS: radians a second.
	var curve := 0.0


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
	var inner := 0.0
	var power := 1.0
	## Trap: how long it still waits for somebody.
	var armed := 0.0
	## Trick.FOREST: who is shut in, and how wide it was at first.
	var caught: Array[int] = []
	var wide := 0.0
	## Trick.HALVES: only the half on this side goes off; `night` = the dark one.
	var half := Vector2.ZERO
	var night := false
	## Trick.MASTERPIECE: the crystal that breaks here.
	var gem := 0
	## Not a circle but a band: from its middle to one end; `radius` is half of its width.
	var band := Vector2.ZERO
	## Trick.NOTE: 0-1, how long it has been held.
	var held := 0.0
	## Trick.ENCORE: what this mirror will play.
	var plays: Skill
	## Leaves a rock behind, maybe a bit farther than the blast.
	var rock := false
	var rock_at := Vector2.ZERO

	## The middle of the zone; of a band: the nearest point of its axis.
	func near(spot: Vector2) -> Vector2:
		return Geometry2D.get_closest_point_to_segment(spot, at - band, at + band) if band else at


## Something that stays on the ground: fire, lava, water, warm light.
class Pool:
	extends RefCounted
	var id := 0
	var by := 0
	var skill: Skill
	var at := Vector2.ZERO
	var radius := 1.0
	var inner := 0.0
	var left := 0.0
	var total := 0.0
	var tick := 0.0
	## Who stands in it now.
	var inside: Array[int] = []
	## Trick.RING: until when crossing does not burn again.
	var burnt: Dictionary[int, float] = {}

	func holds(spot: Vector2, more := 0.0) -> bool:
		var far := spot.distance_to(at)
		return far < radius + more and far >= inner - more


## Left by a dodge of Passives.PARCELS.
class Parcel:
	extends RefCounted
	var id := 0
	var by := 0
	var at := Vector2.ZERO
	var left := 0.0


## Passives.LEFTOVERS: a skill on its way; if it ends without a hit, a bone stays at `at`.
class Throw:
	extends RefCounted
	var card: StringName
	var at := Vector2.ZERO
	var left := 0.0


class Bone:
	extends RefCounted
	var id := 0
	var by := 0
	var at := Vector2.ZERO
	var left := 0.0


## Passives.RUBIES: a drop of life; `from` = where it was knocked out.
class Ruby:
	extends RefCounted
	var id := 0
	var by := 0
	var at := Vector2.ZERO
	var before := Vector2.ZERO
	var from := Vector2.ZERO
	var age := 0.0
	var left := 0.0
	var flies := false


## Passives.SURF: a wave on the ground, from `at` along `way`.
class Wave:
	extends RefCounted
	var id := 0
	var by := 0
	var at := Vector2.ZERO
	var way := Vector2.RIGHT
	var long := 0.0
	var left := 0.0

	func holds(spot: Vector2) -> bool:
		return Geometry2D.get_closest_point_to_segment(spot, at, at + way * long).distance_to(spot) < Passives.WAVE_WIDE


## Passives.SPLIT: a crystal that waits for light.
class Crystal:
	extends RefCounted
	var id := 0
	var by := 0
	var at := Vector2.ZERO
	var left := 0.0
	## Into how many parts it splits a shot.
	var ways := 3
	## The one from the sky.
	var giant := false


## Trick.MASTERPIECE: light between the giant crystal and the end of the arena.
class Ray:
	extends RefCounted
	var id := 0
	var by := 0
	var skill: Skill
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	## Until it begins to burn.
	var wait := 0.0
	var left := 0.0
	## When it touched whom; shared by all rays of one masterpiece.
	var struck: Dictionary[int, float] = {}


## Something that stays with a hero or for them and acts by itself: Trick.CROWN, Trick.PAL and Trick.DOUBLE.
class Helper:
	extends RefCounted
	var id := 0
	var by := 0
	var skill: Skill
	var at := Vector2.ZERO
	var before := Vector2.ZERO
	var left := 0.0
	## Until it acts again.
	var tick := 0.0
	## In the air, from and to where.
	var jump := 0.0
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	## Trick.DOUBLE can be broken.
	var health := 0.0
	var facing := Vector2.RIGHT


class Rock:
	extends RefCounted
	var id := 0
	var at := Vector2.ZERO
	## Where its hero stood when it grew.
	var from := Vector2.ZERO
	var radius := 1.0
	var health := 320.0
	## Rocks made by a skill go away; 0 = part of the arena.
	var left := 0.0
	## The skill that made it.
	var skill: Skill
	## Passives.CRUST: the hero whose fire it was, or -1.
	var crust := -1


var arena: Arenas.Arena
var fighters: Array[Fighter] = []
var shots: Array[Shot] = []
var zones: Array[Zone] = []
var pools: Array[Pool] = []
var rocks: Array[Rock] = []
var parcels: Array[Parcel] = []
var helpers: Array[Helper] = []
var crystals: Array[Crystal] = []
var rays: Array[Ray] = []
var bones: Array[Bone] = []
var rubies: Array[Ruby] = []
var waves: Array[Wave] = []
## x, y = middle, z = radius
var bushes: Array[Vector3] = []
var events: Array[Dictionary] = []
var time := 0.0
var limit := 90.0
var over := false
## Winning team, -1 = a draw.
var winner := -1
## Things that happen in a moment: {"left": seconds, "do": Callable}. Only methods: a lambda would keep the whole fight alive.
var _later: Array[Dictionary] = []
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
	f.shade = at
	fighters.append(f)
	return f


func take_events() -> Array[Dictionary]:
	var out := events
	events = []
	return out


func rivals(f: Fighter) -> Array[Fighter]:
	return fighters.filter(func(o: Fighter) -> bool: return o.team != f.team and o.alive())


func sees(viewer: Fighter, other: Fighter) -> bool:
	if viewer.blind > 0.0 and other.team != viewer.team:
		return false
	if other.team != viewer.team:
		if other.gone():
			return false
		if viewer.at.distance_to(other.at) > NIGHT_SIGHT and in_night(viewer):
			return false
	if other.team == viewer.team or other.revealed > 0.0 or viewer.at.distance_to(other.at) < BUSH_SIGHT:
		return true
	for bush: Vector3 in bushes:
		if other.at.distance_to(Vector2(bush.x, bush.y)) < bush.z:
			return false
	return not in_steam(other)


## Somebody made it dark for them (Trick.NIGHT).
func in_night(f: Fighter) -> bool:
	return fighters.any(func(o: Fighter) -> bool: return o.team != f.team and o.night_skill != null)


## Trick.CLOUD hides the hero who made it.
func in_steam(f: Fighter) -> bool:
	return pools.any(func(pool: Pool) -> bool: return pool.skill.trick == Skill.Trick.CLOUD and pool.by == f.id and pool.holds(f.at))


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
	return f.waits[slot] <= 0.0 and (slot != 4 or f.charge >= FULL) and (slot != ROLE or f.role != null)


## Slot 0-4 = skills of the hero, DODGE, ROLE. `aim` = where to, relative to the fighter.
## Asked a moment too early, it is remembered and done when possible.
func cast(f: Fighter, slot: int, aim: Vector2) -> bool:
	if over or not f.alive():
		return false
	var busy := f.stun > 0.0 or f.rush_left > 0.0 or (f.casting >= 0 and (slot != DODGE or f.casting == 4)) or f.dive > 0.0 or (f.dare > 0.0 and slot != DODGE) or ((f.note != null or f.flee > 0.0) and slot != DODGE) or f.gone() or f.air > 0.0
	if busy or not ready(f, slot):
		if f.waits[slot] <= BUFFER and (slot != 4 or f.charge >= FULL) and (slot != ROLE or f.role != null):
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
		f.root = 0.0
		if f.has(Passives.Kind.PARCELS):
			_leave_parcel(f)
		if f.has(Passives.Kind.SURF):
			_leave_wave(f)
		if f.has(Passives.Kind.CRUMBLE):
			f.crumble = DODGE_TIME + Passives.CRUMBLE_TIME
		f.dare = 0.0
		f.flee = 0.0
		if f.note:
			_sing_out(f)
		if f.tied_to >= 0:
			_untie(f, true)
		_tell("dodge", {"who": f.id})
		return true
	var skill := f.skill(slot)
	if slot == ROLE:  # once
		f.playing = f.role
		f.role = null
		_tell("role", {"who": f.id, "skill": null})
	f.casting = slot
	f.cast_left = skill.windup
	f.aim = aim
	f.facing = aim.normalized()
	f.waits[slot] = skill.cooldown if slot != ROLE else 0.0
	f.revealed = 1.0
	if slot == 4:
		f.charge = 0.0
		f.safe = maxf(f.safe, skill.windup)  # nobody loses an ultimate halfway
	_tell("cast", {"who": f.id, "slot": slot})
	return true


## The button of Trick.NOTE is not held any more.
func let_go(f: Fighter) -> void:
	f.holds = false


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
	for pool: Pool in pools.duplicate():
		_step_pool(pool)
	for helper: Helper in helpers.duplicate():
		_step_helper(helper)
	_step_crystals()
	_step_rubies()
	_step_waves()
	for bone: Bone in bones.duplicate():
		bone.left -= STEP
		if bone.left <= 0.0 or not fighters[bone.by].alive():
			bones.erase(bone)
	for parcel: Parcel in parcels.duplicate():
		parcel.left -= STEP
		if parcel.left <= 0.0:
			parcels.erase(parcel)
	for rock: Rock in rocks.duplicate():
		if rock.left > 0.0:
			rock.left -= STEP
			if rock.left <= 0.0:
				rocks.erase(rock)
				_tell("rock", {"id": rock.id, "at": rock.at, "radius": rock.radius, "sinks": true})
	for plan: Dictionary in _later.duplicate():
		plan["left"] -= STEP
		if plan["left"] <= 0.0:
			_later.erase(plan)
			(plan["do"] as Callable).call()
	_judge()


func _step_fighter(f: Fighter) -> void:
	for i: int in f.waits.size():
		f.waits[i] = maxf(0.0, f.waits[i] - STEP)
	f.safe = maxf(0.0, f.safe - STEP)
	f.slow = maxf(0.0, f.slow - STEP)
	f.revealed = maxf(0.0, f.revealed - STEP)
	f.charge = minf(FULL, f.charge + 1.2 * STEP)
	f.shield_left = maxf(0.0, f.shield_left - STEP)
	if f.shield_left <= 0.0 or f.shield <= 0.0:
		_end_shield(f)
	f.answer_wait = maxf(0.0, f.answer_wait - STEP)
	f.quick_left = maxf(0.0, f.quick_left - STEP)
	f.marks_left = maxf(0.0, f.marks_left - STEP)
	if f.marks_left <= 0.0:
		f.marks = 0
	f.steady = maxf(0.0, f.steady - STEP)
	f.burn = maxf(0.0, f.burn - STEP)
	f.root = maxf(0.0, f.root - STEP)
	f.passive_wait = maxf(0.0, f.passive_wait - STEP)
	f.chill = maxf(0.0, f.chill - STEP * 0.7)
	f.blind = maxf(0.0, f.blind - STEP)
	f.crumble = maxf(0.0, f.crumble - STEP)
	f.streak_wait = maxf(0.0, f.streak_wait - STEP)
	f.streak_left = maxf(0.0, f.streak_left - STEP)
	if f.streak_left <= 0.0:
		f.streak = 0
	if f.dare > 0.0:
		f.dare -= STEP
		if f.dare <= 0.0:
			_answer(f)
	if f.tied_to >= 0:
		_step_chain(f)
		if not f.alive():
			return
	_step_throws(f)
	_step_fear(f)
	if f.note:
		_step_note(f)
	if f.smoke > 0.0:
		f.smoke -= STEP
		f.safe = maxf(f.safe, STEP * 2.0)
		if f.smoke <= 0.0:
			_out_of_smoke(f)
		return
	if f.night_skill:
		_step_night(f)
	f.moon = maxf(0.0, f.moon - STEP)
	f.ruby_wait = maxf(0.0, f.ruby_wait - STEP)
	if f.air > 0.0:
		_step_air(f)
		return
	if f.dive > 0.0:  # under the ground nothing stops him
		f.dive -= STEP
		f.at = f.dive_from.lerp(f.dive_to, clampf(1.0 - f.dive / f.dive_total, 0.0, 1.0))
		f.safe = maxf(f.safe, STEP * 2.0)
		if f.dive <= 0.0:
			_keep_in(f)
			_tell("surface", {"who": f.id, "at": f.at})
		return
	if f.frozen_left > 0.0:
		f.frozen_left -= STEP
		if f.frozen_left <= 0.0:
			_thaw(f)
			if not f.alive():
				return
	var ice := ice_under(f)
	f.sliding = ice > 0 and f.safe <= 0.0
	if f.giant > 0.0:
		f.giant -= STEP
		if f.giant <= 0.0:
			_cool(f)
	elif f.pressure >= FULL and f.casting < 0 and f.rush_left <= 0.0:
		_boil(f)
	if f.again_left > 0.0:
		f.again_left -= STEP
		f.again_wait -= STEP
		if f.again_left <= 0.0 and f.again_slot >= 0:  # not used in time
			f.waits[f.again_slot] = maxf(f.waits[f.again_slot], f.again_wait)
			if f.again_slot == ROLE:
				f.role = null
				_tell("role", {"who": f.id, "skill": null})
			f.again_slot = -1
	if f.stun > 0.0:
		f.stun -= STEP
		f.stunned += STEP
		if f.stun <= 0.0:
			f.steady = STEADY
			f.stunned = 0.0
		if f.sliding:
			f.at += f.glide * STEP
	elif f.rush_left > 0.0:
		_step_rush(f)
	else:
		var way := f.move.limit_length(1.0)
		if f.flee > 0.0:
			f.flee -= STEP
			way = (f.at - fighters[f.flee_from].at).normalized()
		var pace := f.hero.speed * (0.6 if f.slow > 0.0 else 1.0) * (0.45 if f.casting >= 0 else 1.0) * (f.haste if f.shield > 0.0 else 1.0) * (f.quick if f.quick_left > 0.0 else 1.0) * (Passives.WAVE_PACE if on_wave(f) else 1.0) * (Passives.GIANT_PACE if f.giant > 0.0 else 1.0) * (1.0 - ZERO_MOST * f.chill) * (ICE_SKATES if ice < 0 else 1.0) * (0.45 if f.dare > 0.0 else 1.0) * (NOTE_PACE if f.note else 1.0) * (1.25 if f.night_skill else 1.0)
		if f.root > 0.0:
			pace = 0.0
		f.glide = f.glide.move_toward(way * pace, ICE_GRIP * STEP) if f.sliding else way * pace
		f.at += f.glide * STEP
		if f.has(Passives.Kind.RUNNING) and f.casting < 0:  # an attack does not stop him
			f.run = clampf(f.run + (STEP / Passives.RUNNING_TIME if way.length() > 0.5 and f.root <= 0.0 else -STEP * 2.0), 0.0, 1.0)
		if f.casting >= 0:
			f.cast_left -= STEP
			if f.cast_left <= 0.0:
				var slot := f.casting
				f.casting = -1
				f.rush_slot = slot
				var from := f.at
				var used := f.playing if slot == ROLE else _painted(f, slot)
				_release(f, used)
				if slot in [1, 2, 3]:
					_steal(f, used)
				if f.has(Passives.Kind.SHADE) and slot in [1, 2, 3] and f.skill(slot).trick != Skill.Trick.SWAP:
					_shade(f, slot, from)
		elif way.length() > 0.1:
			f.facing = way.normalized()
		if f.next_slot >= 0:
			f.next_left -= STEP
			if f.next_left <= 0.0:
				f.next_slot = -1
			elif f.casting < 0 and ready(f, f.next_slot):
				cast(f, f.next_slot, f.next_aim)
	f.at += f.push * STEP
	f.push = f.push.move_toward(Vector2.ZERO, (14.0 if f.sliding else 40.0) * STEP)
	_keep_in(f)


func _step_rush(f: Fighter) -> void:
	f.rush_left -= STEP
	var way := f.aim.normalized()
	f.at += way * f.rush_speed * STEP
	f.run = minf(1.0, f.run + STEP / Passives.RUNNING_TIME) if f.has(Passives.Kind.RUNNING) else 0.0
	var skill := f.rush_skill
	if skill == null:
		return
	if skill.pool > 0.0 and f.at.distance_to(f.rush_from) > skill.pool_radius:
		f.rush_from = f.at
		_pool(f, skill, f.at)
	for double: Helper in doubles(f):
		if -double.id not in f.rush_hit and double.at.distance_to(f.at) < skill.radius + DOUBLE_BODY:
			f.rush_hit.append(-double.id)
			_hurt_double(double, f, skill.damage)
	for o: Fighter in rivals(f):
		if o.id not in f.rush_hit and o.at.distance_to(f.at) < skill.radius + o.body:
			f.rush_hit.append(o.id)
			var safe := o.safe > 0.0
			_hurt(o, f, skill, way)
			if safe:
				continue
			f.rush_carried.append(o.id)
			if skill.trick == Skill.Trick.AGAIN and not f.rush_second and f.again_slot < 0:
				f.again_slot = f.rush_slot
				f.again_left = AGAIN_TIME
				f.again_wait = f.waits[f.rush_slot]
				f.waits[f.rush_slot] = minf(f.waits[f.rush_slot], 0.25)
				if f.rush_slot == ROLE:
					f.role = f.playing
				_tell("again", {"who": f.id, "slot": f.rush_slot})
		if skill.trick == Skill.Trick.CARRY and o.id in f.rush_carried and o.safe <= 0.0 and o.stun <= 0.0 and o.at.distance_to(f.at) < 2.5:
			if _drag(o, f.at + way * (BODY * 2.0 + 0.1)):
				f.rush_carried.erase(o.id)  # once
				_slam(o, f, skill, way)


## Puts a fighter somewhere; true when a rock or a wall was in the way.
func _drag(o: Fighter, to: Vector2) -> bool:
	o.at = to
	o.push = Vector2.ZERO
	_keep_in(o)
	return o.at.distance_to(to) > 0.12


## A whole shield or a stun just before keep a fighter on their feet.
func _stun(o: Fighter, seconds: float) -> void:
	if o.shield > 0.0 or o.dare > 0.0 or (o.steady > 0.0 and o.stun <= 0.0):
		return
	var longest := maxf(o.stun, minf(seconds, MOST_STUN - o.stunned))
	o.stun = longest
	o.casting = -1
	_break_note(o)


func _slam(o: Fighter, by: Fighter, skill: Skill, way: Vector2) -> void:
	_stun(o, 0.8)
	_tell("slam", {"who": o.id, "at": o.at, "way": way, "skill": skill})
	if skill.extra > 0.0:
		_hurt(o, by, skill, way, skill.extra / skill.damage, true)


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
			if a.id >= b.id or not a.alive() or not b.alive() or a.rush_left > 0.0 or b.rush_left > 0.0 or a.dive > 0.0 or b.dive > 0.0 or a.gone() or b.gone() or a.air > 0.0 or b.air > 0.0:
				continue
			var away := b.at - a.at
			var over_by := BODY * 2.0 - away.length()
			if over_by > 0.0:
				var way := away.normalized() if away.length() > 0.001 else Vector2.RIGHT
				a.at -= way * over_by * 0.5
				b.at += way * over_by * 0.5
				_keep_in(a)
				_keep_in(b)


## `quiet` = not done by the hero but by the shadow.
func _release(f: Fighter, skill: Skill, quiet := false) -> void:
	var way := f.aim.normalized()
	if not quiet:
		_tell("release", {"who": f.id, "skill": skill, "way": way})
		if f.has(Passives.Kind.LEFTOVERS) and skill.card and skill.kind != Skill.Kind.SHIELD:
			_throw(f, skill)
	if skill.heal > 0.0 and skill.kind != Skill.Kind.SHIELD:
		_heal(f, skill.heal)
	match skill.trick:
		Skill.Trick.NOTE:
			_sing(f, skill)
			return
		Skill.Trick.DOUBLE:
			_leave_double(f, skill)
			return
		Skill.Trick.CATCH:
			_jump_off(f, skill, way)
			return
		Skill.Trick.MOON:
			f.moon = skill.delay + skill.lasts
			_tell("moon", {"who": f.id, "seconds": f.moon})
		Skill.Trick.ENCORE:
			_mirrors(f, skill)
			return
		Skill.Trick.VERNISSAGE:
			_vernissage(f, skill, way)
			return
		Skill.Trick.NIGHT:
			f.night_skill = skill
			f.leaps = skill.count
			f.leap_wait = NIGHT_FIRST
			_tell("night", {"who": f.id})
			return
		Skill.Trick.CLAWS:
			f.smoke = SMOKE
			f.smoke_skill = skill
			f.push = Vector2.ZERO
			var foe := nearest_seen(f)
			f.smoke_to = foe.id if foe and foe.at.distance_to(f.at) < skill.reach + 1.5 and absf(f.aim.angle_to(foe.at - f.at)) < 1.2 else -1
			f.smoke_side = -foe.facing if foe else Vector2.ZERO
			_tell("smoke", {"who": f.id, "at": f.at})
			return
	match skill.kind:
		Skill.Kind.SHOT:
			_shoot(f, skill, way)
			if skill.trick == Skill.Trick.REPEAT:
				_later.append({"left": 0.45, "do": _echo.bind(f, skill, way)})
		Skill.Kind.SLASH:
			for o: Fighter in rivals(f):
				if _in_cone(o.at, o.body, f.at, way, skill):
					if skill.trick == Skill.Trick.THIEF and o.safe <= 0.0:
						f.quick = 1.35
						f.quick_left = 2.5
						_tell("gift", {"who": f.id, "text": "Szybciej!"})
					_hurt(o, f, skill, (o.at - f.at).normalized())
			for double: Helper in doubles(f):
				if _in_cone(double.at, DOUBLE_BODY, f.at, way, skill):
					_hurt_double(double, f, skill.damage)
			for rock: Rock in rocks.duplicate():
				if _in_cone(rock.at, rock.radius, f.at, way, skill):
					_hurt_rock(rock, skill.damage)
			if skill.trick == Skill.Trick.DEFLECT:
				for shot: Shot in shots:
					if fighters[shot.by].team != f.team and not shot.skill.ultimate and shot.gift <= 0.0 and shot.at.distance_to(f.at) < skill.reach + 1.5 and absf(way.angle_to(shot.at - f.at)) < deg_to_rad(skill.spread * 0.5) + 0.2:
						_deflect(shot, f)
		Skill.Kind.RUSH:
			f.aim = way
			f.rush_left = skill.reach / skill.speed
			f.rush_speed = skill.speed
			f.rush_skill = skill
			f.rush_hit = []
			f.rush_carried = []
			f.rush_second = skill.trick == Skill.Trick.AGAIN and f.again_slot == f.rush_slot
			if f.rush_second:
				f.again_slot = -1
				f.again_left = 0.0
			f.rush_from = f.at
			f.safe = maxf(f.safe, f.rush_left)
			if skill.pool > 0.0:
				_pool(f, skill, f.at)
			if skill.trick == Skill.Trick.FURROW:  # from end to end, even if a rock stops the charge
				var hit: Array[int] = []
				var count := ceili(skill.reach / skill.radius / 1.6)
				for i: int in count:
					var root := _zone(f, skill, (f.at + way * skill.reach * (i + 0.5) / count).clamp(-HALF, HALF), f.rush_left + skill.delay + i * 0.03, hit)
					root.power = skill_part(skill)
		Skill.Kind.BLAST:
			var zone := _zone(f, skill, (f.at + f.aim.limit_length(skill.reach)).clamp(-HALF, HALF), skill.delay, [])
			if skill.pool > 0.0 and skill.element == Elements.Kind.WATER:  # the water comes first
				_pool(f, skill, zone.at)
			if skill.trick == Skill.Trick.WATCH:
				zone.power = 1.0 + f.stolen * skill_part(skill)
				f.stolen = 0
			if skill.trick == Skill.Trick.FOREST:
				zone.radius *= FOREST_RISEN if f.risen else 1.0
				zone.wide = zone.radius
				zone.tick = FOREST_BURNS
			if skill.trick == Skill.Trick.HALVES:
				_halves(f, zone, way)
			if skill.trick == Skill.Trick.TRAP:
				zone.armed = skill.lasts
				var mine := zones.filter(func(z: Zone) -> bool: return z.armed > 0.0 and z.by == f.id)
				if mine.size() > 2:
					zones.erase(mine[0])
		Skill.Kind.LINE:
			var hit: Array[int] = []
			var middle := f.at + way * clampf(f.aim.length(), 2.0, skill.reach)
			for i: int in line_count(f, skill):
				var at := f.at + way * (1.5 + (skill.reach - 1.5) * i / (skill.count - 1))
				var wait := skill.delay + i * 0.09
				if skill.across:
					var step := i - (skill.count - 1) * 0.5
					at = middle + way.orthogonal() * step * skill.rock_radius * 1.75 - way * step * step * 0.14
					wait = skill.delay + absf(step) * 0.05
				var zone := _zone(f, skill, at, wait, hit)
				zone.rock = skill.rocks_for > 0.0 and (skill.across or i > 1)  # a ridge starts a bit away, so you can still reach the enemy
				zone.rock_at = at + (way * (skill.rock_radius + BODY + 0.35) if skill.across else Vector2.ZERO)  # behind the enemy, never between you
		Skill.Kind.NOVA:
			if skill.trick == Skill.Trick.WAVES:
				var hit: Array[int] = []
				for i: int in 3:
					var zone := _zone(f, skill, f.at, skill.delay + i * RING_GAP, hit)
					zone.radius = skill.radius * (i + 1) / 3.0
					zone.inner = skill.radius * i / 3.0
			else:
				_zone(f, skill, f.at, skill.delay, [])
			if skill.trick == Skill.Trick.SHATTER:
				_shatter(f, skill)
			elif skill.trick == Skill.Trick.PAL:
				_help(f, skill, f.at - way * 1.4)
			elif skill.trick == Skill.Trick.CLOUD:
				f.revealed = minf(f.revealed, 0.25)
		Skill.Kind.RAIN:
			var middle := f.at + f.aim.limit_length(skill.reach)
			var count := skill.count + (my_parcels(f).size() if skill.trick == Skill.Trick.BILL else 0)
			for i: int in count:
				var off := Vector2.RIGHT.rotated(i * 2.4 + _dice.randf() * 0.5) * skill.spread * sqrt(float(i) / count)
				_later.append({"left": 0.02 + i * skill.gap, "do": _star.bind(f, skill, middle, off)})
		Skill.Kind.SHIELD when skill.trick == Skill.Trick.DARE:
			f.dare = skill.lasts
			f.dared = 0.0
			f.dare_skill = skill
		Skill.Kind.SHIELD:
			_end_shield(f)
			f.shield = skill.damage
			f.shield_left = skill.lasts
			f.haste = skill.haste
			f.shield_skill = skill
			if skill.trick == Skill.Trick.LUCKY:
				_lucky(f)
			if skill.heal > 0.0:
				_heal(f, skill.heal)
		Skill.Kind.STORM:
			_zone(f, skill, f.at, 0.0, []).lasts = skill.lasts
		Skill.Kind.BEAM:
			if skill.trick == Skill.Trick.EXPRESS:
				_express(f, skill, way)
			else:
				_beam(f, skill, way)
		Skill.Kind.BLINK:
			_blink(f, skill)


## The line between day and night goes along the throw; the day begins on the side of the enemy.
func _halves(f: Fighter, day: Zone, way: Vector2) -> void:
	var foe := nearest_seen(f)
	day.half = way.orthogonal()
	if foe and (foe.at - day.at).dot(day.half) < 0.0:
		day.half = -day.half
	for i: int in [1, 2]:
		var next := _zone(f, day.skill, day.at, day.skill.delay + day.skill.gap * i, [])
		next.half = day.half if i == 2 else -day.half
		next.night = i == 1


func _echo(f: Fighter, skill: Skill, way: Vector2) -> void:
	if f.alive():
		_tell("echo", {"who": f.id, "way": way, "skill": skill})
		_shoot(f, skill, way)


## The stars go after the enemy, a bit ahead of them.
func _star(f: Fighter, skill: Skill, middle: Vector2, off: Vector2) -> void:
	if not f.alive():
		return
	var foe := nearest_seen(f)
	var at := middle + off
	if foe and foe.at.distance_to(middle) < skill.spread + 5.0:
		at = foe.at + (foe.at - foe.before).limit_length(foe.hero.speed * STEP) / STEP * skill.delay * 0.7 + off * 0.5
	_zone(f, skill, at.clamp(-HALF, HALF), skill.delay, [])


func _in_cone(at: Vector2, size: float, from: Vector2, way: Vector2, skill: Skill) -> bool:
	var to := at - from
	return to.length() < skill.reach + size and (to.length() < BODY * 2.0 or absf(way.angle_to(to)) < deg_to_rad(skill.spread * 0.5) + 0.12)


func _shoot(f: Fighter, skill: Skill, way: Vector2) -> void:
	var hit: Array[int] = []
	for i: int in skill.count:
		var turn := 0.0 if skill.count == 1 else deg_to_rad(lerpf(-skill.spread, skill.spread, float(i) / (skill.count - 1)) * 0.5)
		var shot := _shot(f, skill, f.at + way.rotated(turn) * BODY, way.rotated(turn))
		match skill.trick:
			Skill.Trick.STICK:
				shot.left = clampf(f.aim.length(), 2.5, skill.reach)
				shot.blast_hit = hit
			Skill.Trick.BATS:
				var far := clampf(f.aim.length(), 3.0, skill.reach)
				if absf(turn) > 0.05:
					var round_ := far * 0.5 / sin(absf(turn))
					shot.curve = -signf(turn) * skill.speed / round_
					far = 2.0 * round_ * absf(turn)
				shot.left = far + BATS_ON
			Skill.Trick.SWARM:
				shot.wait = 0.35 + i * 0.22
				shot.turn = i * TAU / skill.count
				shot.homing = 2.4
			Skill.Trick.WOLVES:
				shot.homing = 3.2
	if skill.trick == Skill.Trick.WOLVES:
		f.quick = 1.3
		f.quick_left = 2.0


func _shot(f: Fighter, skill: Skill, at: Vector2, way: Vector2) -> Shot:
	var shot := Shot.new()
	shot.id = _id()
	shot.by = f.id
	shot.skill = skill
	shot.way = way
	shot.at = at
	shot.before = at
	shot.left = skill.reach
	shot.radius = skill.radius
	shots.append(shot)
	return shot


## A small shot that comes out of another skill.
func _bit(f: Fighter, from: Skill, at: Vector2, way: Vector2, radius: float, speed: float) -> Shot:
	return _shot(f, Skill.make({"title": from.title, "element": from.element, "card": from.card, "damage": from.extra, "radius": radius, "speed": speed, "reach": 10.0}), at, way)


func _deflect(shot: Shot, f: Fighter) -> void:
	var owner := fighters[shot.by]
	shot.way = (owner.at - shot.at).normalized() if owner.alive() else -shot.way
	shot.by = f.id
	shot.left = maxf(shot.left, 10.0)
	shot.hit = []
	shot.back = false
	shot.wait = 0.0
	_tell("deflect", {"at": shot.at, "way": shot.way, "skill": shot.skill})


func _end_shield(f: Fighter) -> void:
	var skill := f.shield_skill
	f.shield = 0.0
	f.shield_left = 0.0
	f.shield_skill = null
	if skill and skill.element == Elements.Kind.WATER:
		_tell("shell_end", {"at": f.at})
	if skill and skill.trick == Skill.Trick.SHELL:
		var zone := _zone(f, skill, f.at, 0.0, [])
		zone.power = skill.extra / skill.damage


func _lucky(f: Fighter) -> void:
	var text := "Szybkie nogi!"
	match _dice.randi() % 3:
		0:
			f.quick = 1.4
			f.quick_left = 4.0
		1:
			text = "Twarda skóra!"
			f.shield += 170.0
			f.shield_left = 4.0
		2:
			text = "Drugi oddech!"
			for i: int in range(1, 4):
				f.waits[i] = maxf(0.0, f.waits[i] - 4.0) if i != f.rush_slot else f.waits[i]
	_tell("gift", {"who": f.id, "text": text})


## The rocks that Trick.SHATTER would break.
func near_rocks(f: Fighter) -> Array[Rock]:
	var near := rocks.filter(func(rock: Rock) -> bool: return rock.at.distance_to(f.at) < 6.5)
	near.sort_custom(func(a: Rock, b: Rock) -> bool: return a.at.distance_to(f.at) < b.at.distance_to(f.at))
	return near.slice(0, 2)


## They fly at the enemy.
func _shatter(f: Fighter, skill: Skill) -> void:
	var foe := nearest_seen(f)
	for rock: Rock in near_rocks(f):
		_hurt_rock(rock, 9999.0)
		var way := ((foe.at if foe else f.at + f.facing * 9.0) - rock.at).normalized()
		for i: int in 4:
			_bit(f, skill, rock.at, way.rotated((i - 1.5) * 0.2), 0.42, 17.0)


## Corners of a ray that bounces off rocks and walls.
func beam_path(from: Vector2, way: Vector2, reach: float, bounces: int) -> PackedVector2Array:
	var out := PackedVector2Array([from])
	var at := from
	for i: int in bounces + 1:
		var near := reach
		var side := Vector2.ZERO
		for axis: int in 2:
			if absf(way[axis]) > 0.0001:
				var far := (signf(way[axis]) * HALF[axis] - at[axis]) / way[axis]
				if far < near:
					near = far
					side = Vector2.ZERO
					side[axis] = -signf(way[axis])
		for rock: Rock in rocks:
			var along := (rock.at - at).dot(way)
			var off := absf((rock.at - at).cross(way))
			if along > 0.0 and off < rock.radius:
				var far := along - sqrt(rock.radius * rock.radius - off * off)
				if far > 0.001 and far < near:
					near = far
					side = (at + way * far - rock.at).normalized()
		at += way * maxf(0.0, near)
		out.append(at)
		reach -= near
		if side == Vector2.ZERO or reach <= 0.1:
			break
		at += side * 0.01
		way = way.bounce(side)
	return out


func _beam(f: Fighter, skill: Skill, way: Vector2) -> void:
	var path := beam_path(f.at, way, skill.reach, skill.count)
	_tell("beam", {"who": f.id, "path": path, "skill": skill})
	var hit: Array[int] = []
	for i: int in path.size() - 1:
		for o: Fighter in rivals(f):
			if o.id not in hit and Geometry2D.get_closest_point_to_segment(o.at, path[i], path[i + 1]).distance_to(o.at) < skill.radius + o.body:
				hit.append(o.id)
				_hurt(o, f, skill, (path[i + 1] - path[i]).normalized(), 1.0 + 0.25 * i)
		for double: Helper in doubles(f):
			if -double.id not in hit and Geometry2D.get_closest_point_to_segment(double.at, path[i], path[i + 1]).distance_to(double.at) < skill.radius + DOUBLE_BODY:
				hit.append(-double.id)
				_hurt_double(double, f, skill.damage)
		for rock: Rock in rocks.duplicate():
			if path[i + 1].distance_to(rock.at) < rock.radius + 0.1:
				_hurt_rock(rock, skill.damage * 0.5)
	if not my_crystals(f).is_empty():
		_split_ray(f, skill, path)


func has_room(spot: Vector2) -> bool:
	return absf(spot.x) < HALF.x - BODY and absf(spot.y) < HALF.y - BODY and not rocks.any(func(rock: Rock) -> bool: return rock.at.distance_to(spot) < rock.radius + BODY)


func _blink(f: Fighter, skill: Skill) -> void:
	var from := f.at
	var to := f.at + f.aim.limit_length(skill.reach)
	if skill.trick == Skill.Trick.QUICKSAND:
		_dive(f, skill, to)
		return
	if skill.trick == Skill.Trick.SWAP:
		to = f.shade
		f.shade = from
	if skill.trick == Skill.Trick.BEHIND:
		var foe := nearest_seen(f)
		if foe and foe.at.distance_to(f.at) < skill.reach + 1.5 and absf(f.aim.angle_to(foe.at - f.at)) < 1.0:  # aimed elsewhere it is a way out
			to = _spot_at(foe, (foe.at - from).normalized())
			f.facing = (foe.at - to).normalized()
			f.aim = f.facing
	f.at = to
	_keep_in(f)
	f.before = f.at
	f.push = Vector2.ZERO
	f.safe = maxf(f.safe, 0.18)
	_tell("blink", {"who": f.id, "from": from, "to": f.at, "skill": skill})
	_zone(f, skill, f.at, skill.delay, [])
	if skill.extra > 0.0:
		var left := _zone(f, skill, from, skill.delay + 0.1, [])
		left.power = skill.extra / skill.damage
		left.night = skill.trick == Skill.Trick.SWAP


## Right next to somebody on this side; a wall there? then a bit around them.
func _spot_at(foe: Fighter, side: Vector2) -> Vector2:
	var to := foe.at
	for turn: float in [0.0, 0.8, -0.8, 1.5, -1.5]:
		to = foe.at + side.rotated(turn) * (BODY * 2.0 + 0.25)
		if has_room(to):
			break
	return to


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
	if shot.frozen > 0.0:
		shot.frozen -= STEP
		return
	shot.age += STEP
	var by := fighters[shot.by]
	var skill := shot.skill
	if shot.wait > 0.0:
		_circle(shot, by)
		return
	var far := skill.speed * STEP
	if shot.back:
		shot.way = (by.at - shot.at).normalized()
		if not by.alive() or by.at.distance_to(shot.at) < BODY + far:
			if shot.gift > 0.0 and by.alive():
				_heal(by, shot.gift)
			_end_shot(shot, false)
			return
	elif shot.homing > 0.0:
		var foe := nearest_seen(by)
		if foe:
			shot.way = shot.way.rotated(clampf(shot.way.angle_to(foe.at - shot.at), -shot.homing * STEP, shot.homing * STEP))
	elif shot.curve:
		shot.way = shot.way.rotated(shot.curve * STEP)
	shot.at += shot.way * far
	shot.left -= far
	if shot.gift > 0.0:
		return
	if not shot.split and skill.card.is_empty() and not crystals.is_empty():
		_split(shot, by)
	if skill.trick == Skill.Trick.GROW:
		var grown := minf(1.0, shot.age * skill.speed / skill.reach)
		shot.radius = skill.radius * lerpf(0.75, 1.5, grown)
		shot.power = lerpf(0.8, 1.7, grown)
	if skill.trick == Skill.Trick.TWISTER:
		_twist(shot, by)
	else:
		for o: Fighter in rivals(by):
			if o.id in shot.hit:
				if skill.trick == Skill.Trick.CARRY and o.safe <= 0.0 and o.alive() and o.at.distance_to(shot.at) < shot.radius + 1.2:
					_drag(o, o.at.lerp(shot.at + shot.way * 0.1, 0.2))  # into the water; only the way ahead can hurt
				if skill.trick == Skill.Trick.CARRY and o.id not in shot.slammed and o.safe <= 0.0 and o.alive() and o.stun <= 0.0 and o.at.distance_to(shot.at) < shot.radius + 1.2 and _drag(o, o.at + shot.way * far):
					shot.slammed.append(o.id)  # once
					_slam(o, by, skill, shot.way)
				continue
			if Geometry2D.get_closest_point_to_segment(o.at, shot.before, shot.at).distance_to(o.at) < shot.radius + o.body:
				if o.safe > 0.0:
					continue  # flies through
				shot.hit.append(o.id)
				_hurt(o, by, skill, shot.way, shot.power)
				if skill.trick == Skill.Trick.HOOK:  # all the way to you: push fades by 40 m/s each second
					o.push = (by.at - o.at).normalized() * sqrt(80.0 * maxf(0.0, by.at.distance_to(o.at) - BODY * 2.0 - 0.3))
				if skill.trick == Skill.Trick.DANCE:
					_tie(o, by, skill)
				if skill.trick in [Skill.Trick.LIFE_BALL, Skill.Trick.BATS]:
					var ball := _shot(by, skill, o.at, -shot.way)
					ball.back = true
					ball.gift = skill.extra
				if skill.trick not in [Skill.Trick.CARRY, Skill.Trick.RETURN, Skill.Trick.CATCH] and not skill.ultimate:
					_end_shot(shot, true)
					return
		for double: Helper in doubles(by):  # the mirror stands in the way
			if -double.id not in shot.hit and Geometry2D.get_closest_point_to_segment(double.at, shot.before, shot.at).distance_to(double.at) < shot.radius + DOUBLE_BODY:
				shot.hit.append(-double.id)
				_hurt_double(double, by, skill.damage * shot.power)
				if skill.trick not in [Skill.Trick.CARRY, Skill.Trick.RETURN, Skill.Trick.CATCH] and not skill.ultimate:
					_end_shot(shot, true)
					return
	if skill.pool > 0.0 and shot.at.distance_to(by.at) > 1.0 and shot.age - shot.tick > skill.pool_radius * 1.2 / skill.speed:
		shot.tick = shot.age  # a wave wets the ground on its way
		_pool(by, skill, shot.at)
	for rock: Rock in rocks.duplicate():
		if rock.at.distance_to(shot.at) < rock.radius + shot.radius * 0.6 and not shot.back and skill.trick not in [Skill.Trick.TWISTER, Skill.Trick.WOLVES]:
			_hurt_rock(rock, skill.damage * shot.power)
			if skill.ultimate:
				continue  # nothing stops it
			if skill.trick == Skill.Trick.HOOK and by.alive() and by.stun <= 0.0 and by.casting < 0:  # the chain pulls its hero
				by.aim = shot.way
				by.rush_skill = null
				by.rush_speed = 24.0
				by.rush_left = maxf(0.05, (rock.at.distance_to(by.at) - rock.radius - BODY) / 24.0)
				by.safe = maxf(by.safe, by.rush_left)
			if skill.trick in [Skill.Trick.RETURN, Skill.Trick.CATCH]:
				_turn_back(shot)
				return
			_end_shot(shot, true)
			return
	if shot.back:
		return
	if shot.left <= 0.0 or absf(shot.at.x) > HALF.x or absf(shot.at.y) > HALF.y:
		if skill.trick in [Skill.Trick.RETURN, Skill.Trick.CATCH]:
			_turn_back(shot)
		else:
			_end_shot(shot, false)


func _turn_back(shot: Shot) -> void:
	shot.back = true
	shot.hit = []
	shot.power = skill_part(shot.skill)


## How much of the damage the second part of a skill does.
static func skill_part(skill: Skill) -> float:
	return skill.extra / maxf(1.0, skill.damage)


## Shots that wait for their turn go around the hero.
func _circle(shot: Shot, by: Fighter) -> void:
	if not by.alive():
		_end_shot(shot, false)
		return
	shot.at = by.at + Vector2.RIGHT.rotated(shot.turn + shot.age * 5.0) * 1.15
	shot.wait -= STEP
	if shot.wait <= 0.0:
		var foe := nearest_seen(by)
		shot.way = (foe.at - shot.at).normalized() if foe else by.facing
		_tell("launch", {"id": shot.id, "at": shot.at, "skill": shot.skill})


func _twist(shot: Shot, by: Fighter) -> void:
	_pull(shot.at, shot.radius + 1.3, shot.skill, by)
	shot.tick -= STEP
	if shot.tick > 0.0:
		return
	shot.tick = TICK
	for o: Fighter in rivals(by):
		var to := shot.at - o.at
		if to.length() < shot.radius + o.body * 0.5 and o.safe <= 0.0:
			_hurt(o, by, shot.skill, -to.normalized() if to.length() > 0.5 else Vector2.ZERO)


## Draws enemies to a spot, step by step.
func _pull(to: Vector2, radius: float, skill: Skill, by: Fighter) -> void:
	for o: Fighter in rivals(by):
		var far := o.at.distance_to(to)
		if far < radius and far > 0.3 and o.safe <= 0.0:
			o.at = o.at.move_toward(to, skill.pull * STEP)
			_keep_in(o)


func _end_shot(shot: Shot, hit: bool) -> void:
	shots.erase(shot)
	if shot.skill.trick == Skill.Trick.STICK:
		var zone := _zone(fighters[shot.by], shot.skill, shot.at.clamp(-HALF, HALF), shot.skill.delay, shot.blast_hit)
		zone.radius = shot.skill.pool_radius
		zone.power = skill_part(shot.skill)
		_tell("stuck", {"at": shot.at, "way": shot.way, "skill": shot.skill})
		return
	_tell("shot_end", {"id": shot.id, "at": shot.at, "skill": shot.skill, "hit": hit, "gift": shot.gift > 0.0, "by": shot.by})


func _step_zone(zone: Zone) -> void:
	var by := fighters[zone.by]
	var skill := zone.skill
	if zone.armed > 0.0:
		zone.armed -= STEP
		if zone.armed <= 0.0:
			zones.erase(zone)
			return
		if zone.armed > skill.lasts - ARMING:
			return
		for o: Fighter in rivals(by):
			if o.at.distance_to(zone.at) < zone.radius * 0.7:
				zone.armed = 0.0
				_tell("snap", {"at": zone.at, "skill": skill, "radius": zone.radius})
		return
	if zone.lasts > 0.0:
		if not by.alive():
			zones.erase(zone)
			return
		zone.at = by.at
		if skill.pull > 0.0:
			_pull(zone.at, zone.radius + 1.0, skill, by)
		zone.lasts -= STEP
		zone.tick -= STEP
		if zone.tick <= 0.0:
			zone.tick = TICK
			_burst(zone, by)
		if zone.lasts <= 0.0:
			zones.erase(zone)
			if skill.trick == Skill.Trick.FINALE:
				_tell("finale", {"at": zone.at, "skill": skill, "radius": zone.radius})
				for o: Fighter in rivals(by):
					var to := o.at - zone.at
					if to.length() < zone.radius + BODY:
						_hurt(o, by, skill, to.normalized(), skill_part(skill), true)
						if o.safe <= 0.0:
							o.push = to.normalized() * 16.0
		return
	zone.wait -= STEP
	if zone.wait > 0.0:
		if skill.trick in [Skill.Trick.SUCTION, Skill.Trick.LURE]:
			_pull(zone.at, zone.radius + 2.0, skill, by)
		elif skill.trick == Skill.Trick.FOREST:
			_shut_in(zone, by)
		elif skill.trick == Skill.Trick.ZERO:
			_freeze_over(zone, by)
		return
	zones.erase(zone)
	if zone.plays:
		_play(zone, by)
		return
	if zone.gem:
		_shatter_gem(zone, by)
		return
	if skill.trick in [Skill.Trick.GEM, Skill.Trick.MASTERPIECE]:
		by.passive_wait = 0.5  # it leaves its own crystal
	if skill.trick == Skill.Trick.CLAWS:
		_claws(zone, by)
	_tell("blast", {"at": zone.at, "skill": skill, "radius": zone.radius, "inner": zone.inner, "half": zone.half, "night": zone.night, "band": zone.band, "power": zone.power, "by": zone.by})
	if skill.trick == Skill.Trick.LADLE:
		_melt(zone, by)
	_burst(zone, by)
	if skill.trick == Skill.Trick.ZERO:
		_send_back(zone, by)
	elif skill.trick == Skill.Trick.NIGHT:
		_leapt(zone, by)
	if zone.rock:
		_grow_rock(zone)
	if skill.trick == Skill.Trick.GEM and by.alive():
		_plant(by, zone.at, 5)
	elif skill.trick == Skill.Trick.MASTERPIECE and by.alive():
		_masterpiece(zone, by)
	if skill.trick == Skill.Trick.CROWN:
		_help(by, skill, zone.at)
	if skill.pool > 0.0 and skill.trick not in [Skill.Trick.STICK, Skill.Trick.FURROW] and not (skill.kind == Skill.Kind.BLAST and skill.element == Elements.Kind.WATER):
		_pool(by, skill, zone.at)


## How many blasts a line has.
func line_count(f: Fighter, skill: Skill) -> int:
	return skill.count + (roundi((1.0 - f.part()) * ANTLERS_MORE) if skill.trick == Skill.Trick.ANTLERS else 0)


func line_reach(f: Fighter, skill: Skill) -> float:
	return skill.reach + (skill.reach - 1.5) / (skill.count - 1) * (line_count(f, skill) - skill.count)


## The trees hold whoever was inside when they shut. A dodge, a rush or a blink leads out.
func _shut_in(zone: Zone, by: Fighter) -> void:
	var age := zone.total - zone.wait
	if age < FOREST_SHUTS:
		return
	if age - STEP < FOREST_SHUTS:
		for o: Fighter in rivals(by):
			if o.at.distance_to(zone.at) < zone.radius:
				zone.caught.append(o.id)
		_tell("shut", {"at": zone.at, "radius": zone.radius, "skill": zone.skill})
	zone.radius = zone.wide * lerpf(1.0, FOREST_END, (age - FOREST_SHUTS) / (zone.total - FOREST_SHUTS))
	zone.tick -= STEP
	var burns := zone.tick <= 0.0
	if burns:
		zone.tick = FOREST_BURNS
	for o: Fighter in rivals(by):
		if o.id not in zone.caught or o.safe > 0.0:
			continue
		var from := o.at - zone.at
		if from.length() > zone.radius + 0.5:
			zone.caught.erase(o.id)  # through the burning trees
			o.burn = Passives.BURNS
			_hurt(o, by, zone.skill, Vector2.ZERO, skill_part(zone.skill) * FOREST_WAY_OUT, true)
			continue
		if from.length() > zone.radius - BODY:
			o.at = zone.at + from.normalized() * (zone.radius - BODY)
			_keep_in(o)
		if burns:
			o.burn = Passives.BURNS
			_hurt(o, by, zone.skill, Vector2.ZERO, skill_part(zone.skill), true)


## One at a time: a new one takes the place of the old one.
func _help(f: Fighter, skill: Skill, at: Vector2) -> void:
	helpers = helpers.filter(func(old: Helper) -> bool: return old.by != f.id or old.skill.trick != skill.trick)
	var helper := Helper.new()
	helper.id = _id()
	helper.by = f.id
	helper.skill = skill
	helper.at = at.clamp(-HALF, HALF)
	helper.before = helper.at
	helper.left = skill.lasts
	helper.tick = 0.6
	helpers.append(helper)


func _step_helper(helper: Helper) -> void:
	var by := fighters[helper.by]
	helper.before = helper.at
	helper.left -= STEP
	if not by.alive() or (helper.left <= 0.0 and helper.jump <= 0.0):
		helpers.erase(helper)
		_tell("helper_end", {"at": helper.at, "skill": helper.skill})
		return
	if helper.skill.trick == Skill.Trick.DOUBLE:
		_step_double(helper, by)
		return
	if helper.jump > 0.0:
		helper.jump -= STEP
		helper.at = helper.from.lerp(helper.to, clampf(1.0 - helper.jump / PAL_JUMP, 0.0, 1.0))
		return
	helper.tick -= STEP
	var foe := nearest_seen(by)
	var far := foe.at.distance_to(helper.at) if foe else INF
	if helper.skill.trick == Skill.Trick.CROWN:
		if helper.tick <= 0.0 and far < SPARKS_FAR:
			helper.tick = SPARKS
			_bit(by, helper.skill, helper.at, (foe.at + (foe.at - foe.before) / STEP * 0.2 - helper.at).normalized(), 0.34, 14.0)
			_tell("spark", {"at": helper.at})
		return
	if helper.tick <= 0.0 and far < PAL_FAR:
		helper.tick = PAL_REST
		helper.jump = PAL_JUMP
		helper.from = helper.at
		helper.to = (foe.at + (foe.at - foe.before) / STEP * 0.25).clamp(-HALF, HALF)
		var zone := _zone(by, helper.skill, helper.to, PAL_JUMP, [])
		zone.radius = 1.5
		zone.power = skill_part(helper.skill)
		return
	var home := by.at - by.facing * 1.5
	if helper.at.distance_to(home) > 0.4:
		helper.at = helper.at.move_toward(home, by.hero.speed * 1.35 * STEP)


func has_pal(f: Fighter) -> bool:
	return helpers.any(func(helper: Helper) -> bool: return helper.by == f.id and helper.skill.trick == Skill.Trick.PAL)


func _burst(zone: Zone, by: Fighter) -> void:
	for o: Fighter in rivals(by):
		var to := o.at - zone.near(o.at)
		if to.length() < zone.radius + o.body * 0.6 and to.length() > zone.inner - BODY * 0.6 and (zone.skill.kind == Skill.Kind.STORM or o.id not in zone.hit) and not (zone.half and to.dot(zone.half) < -o.body * 0.3):
			zone.hit.append(o.id)
			if zone.skill.root > 0.0 and o.safe <= 0.0 and o.shield <= 0.0:
				o.root = zone.skill.root
				_tell("rooted", {"who": o.id})
			var hits := o.safe <= 0.0 and o.shield <= 0.0
			_hurt(o, by, zone.skill, to.normalized() if to.length() > 0.1 else by.facing, zone.power)
			if hits and zone.skill.trick == Skill.Trick.NOTE and zone.held >= 1.0:
				_stun(o, NOTE_STUNS)
			elif hits and zone.skill.trick == Skill.Trick.VERNISSAGE and not zone.night:
				_colour_hits(by, o, zone.skill.tint, BAND_HEALS)
	for double: Helper in doubles(by):
		if double.at.distance_to(zone.near(double.at)) < zone.radius + DOUBLE_BODY and (zone.skill.kind == Skill.Kind.STORM or -double.id not in zone.hit):
			zone.hit.append(-double.id)
			_hurt_double(double, by, zone.skill.damage * zone.power)
	for rock: Rock in rocks.duplicate():
		if rock.skill != zone.skill and rock.at.distance_to(zone.near(rock.at)) < zone.radius + rock.radius * 0.5:
			_hurt_rock(rock, zone.skill.damage * zone.power)


func _grow_rock(zone: Zone) -> void:
	if absf(zone.rock_at.x) > HALF.x or absf(zone.rock_at.y) > HALF.y:
		return
	for other: Rock in rocks:
		if other.skill == null and other.at.distance_to(zone.rock_at) < other.radius * 0.6:
			return
	var rock := Rock.new()
	rock.id = _id()
	rock.at = zone.rock_at
	rock.skill = zone.skill
	rock.from = fighters[zone.by].at
	rock.radius = zone.skill.rock_radius
	rock.health = 200.0
	rock.left = zone.skill.rocks_for
	if not zone.skill.across:  # a ridge: nobody stays inside, everybody steps out to their side
		var side := (rock.at - fighters[zone.by].at).orthogonal().normalized()
		for f: Fighter in fighters:
			var off := (f.at - rock.at).dot(side)
			if f.alive() and f.at.distance_to(rock.at) < rock.radius + BODY and f.id != zone.by:
				f.at += side * ((1.0 if off >= 0.0 else -1.0) * (rock.radius + BODY + 0.65) - off)
	rocks.append(rock)
	_tell("rock_up", {"rock": rock})


func _pool(f: Fighter, skill: Skill, at: Vector2) -> void:
	var pool := Pool.new()
	pool.id = _id()
	pool.by = f.id
	pool.skill = skill
	pool.at = at.clamp(-HALF, HALF)
	pool.radius = skill.pool_radius
	pool.inner = skill.pool_hole
	pool.left = skill.pool
	pool.total = skill.pool
	pools.append(pool)


## Pools of one skill do not add up: each fighter is hurt by one of them.
func _step_pool(pool: Pool) -> void:
	pool.left -= STEP
	if pool.left <= 0.0:
		pools.erase(pool)
		_crust(pool)
		return
	var by := fighters[pool.by]
	var skill := pool.skill
	if skill.trick == Skill.Trick.QUICKSAND:
		_pull(pool.at, pool.radius + BODY * 0.5, skill, by)
	if skill.trick == Skill.Trick.RING:
		for o: Fighter in rivals(by):
			if not pool.holds(o.at):
				pool.inside.erase(o.id)
			elif o.safe <= 0.0 and o.id not in pool.inside:  # each crossing burns
				pool.inside.append(o.id)
				if time >= pool.burnt.get(o.id, 0.0):
					pool.burnt[o.id] = time + 1.2
					_hurt(o, by, skill, Vector2.ZERO, skill_part(skill), true)
	pool.tick -= STEP
	if pool.tick > 0.0:
		return
	pool.tick = TICK
	for o: Fighter in rivals(by):
		if not pool.holds(o.at, BODY * 0.3) or o.safe > 0.0:
			continue
		if pools.any(func(other: Pool) -> bool: return other.id < pool.id and other.skill == skill and other.by == pool.by and other.holds(o.at, BODY * 0.3)):
			continue
		if skill.pool_slow:
			o.slow = maxf(o.slow, TICK + 0.1)
		if skill.pool_damage > 0.0:
			if Elements.Kind.FIRE in skill.elements():
				o.burn = Passives.BURNS
			var amount := skill.pool_damage * TICK * skill.multiplier(o.hero.elements) * _passive_power(by, o, skill)
			_press(by, amount)
			_press(o, amount)
			by.charge = minf(FULL, by.charge + amount * 0.03)
			var taken := minf(o.shield, amount)
			o.shield -= taken
			_tell("seep", {"who": o.id, "amount": amount, "skill": skill})
			_lose(o, amount - taken)
	if skill.pool_heal > 0.0 and by.alive() and pool.holds(by.at) and by.health < by.hero.health and not pools.any(func(other: Pool) -> bool: return other.id < pool.id and other.skill == skill and other.by == pool.by and other.holds(by.at)):
		by.health = minf(by.hero.health, by.health + skill.pool_heal * TICK)
		_tell("warm", {"who": by.id, "amount": skill.pool_heal * TICK})


## Stands in the water of an enemy (`own` = not counting the puddle of this skill).
func wet(f: Fighter, own: Skill = null) -> bool:
	return pools.any(func(pool: Pool) -> bool: return pool.skill != own and pool.skill.element == Elements.Kind.WATER and fighters[pool.by].team != f.team and pool.holds(f.at))


## `power` = part of the damage of the skill; `plain` = without pushing, stunning and the rest.
func _hurt(o: Fighter, by: Fighter, skill: Skill, way: Vector2, power := 1.0, plain := false) -> void:
	if o.safe > 0.0:
		_tell("missed", {"who": o.id})
		return
	var factor := skill.multiplier(o.hero.elements)
	var amount := skill.damage * power * factor
	if Elements.Kind.WATER in skill.elements() and wet(o, skill):
		amount *= WET
	if arena.element != Elements.Kind.NONE and arena.element in skill.elements():
		amount *= Arenas.BOOST
	amount *= _passive_power(by, o, skill)
	if o.dare > 0.0:
		o.dared += amount
		o.dare = minf(o.dare, DARE_ANSWER)
		amount *= DARE_TAKES
	elif skill.card and not plain:
		_lose_streak(o)
	_land(by, skill)
	var taken := minf(o.shield, amount)
	o.shield -= taken
	if not skill.ultimate and not skill.encore:  # an ultimate does not pay for the next one
		by.charge = minf(FULL, by.charge + amount * 0.055)
	o.charge = minf(FULL, o.charge + amount * 0.035)
	o.revealed = maxf(o.revealed, 0.8)
	_press(by, amount)
	_press(o, amount)
	if skill.knock and not plain and not (skill.trick == Skill.Trick.CARRY and o.stun <= 0.0):
		o.push = way * skill.knock
	if taken > 0.0 and o.shield_skill and o.shield_skill.trick == Skill.Trick.ANSWER and o.answer_wait <= 0.0 and by.alive():
		o.answer_wait = 0.3
		_bit(o, o.shield_skill, o.at, (by.at - o.at).normalized(), 0.32, 11.0).homing = 3.0
	if taken < amount and not plain:
		if skill.stun > 0.0:
			_stun(o, skill.stun)
		o.slow = maxf(o.slow, skill.slow)
	_tell("hurt", {"who": o.id, "by": by.id, "amount": amount, "factor": factor, "skill": skill, "way": way, "shield": taken >= amount})
	if skill.trick == Skill.Trick.PINCH and not plain and by.alive():
		_heal(by, skill.extra)
	if by.has(Passives.Kind.RUNNING) and not plain and by.run > 0.0:
		if by.run > 0.6:
			_tell("rammed", {"who": o.id, "by": by.id})
		by.run = 0.0
	if by.has(Passives.Kind.CHEER) and not plain:
		_cheer(by)
	if by.has(Passives.Kind.LEFTOVERS) and not plain and by.alive():
		_call_bones(by, o)
	if by.moon > 0.0 and by.has(Passives.Kind.RUBIES) and by.alive() and by.ruby_wait <= 0.0:
		by.ruby_wait = Passives.RUBY_GAP
		_bleed(by, o)
	if skill.drain > 0.0 and by.alive():
		_heal(by, (amount - taken) * skill.drain)
	_lose(o, amount - taken - _freeze(o, amount - taken))
	if o.note and skill.card and not plain and amount - taken >= NOTE_BREAKS:
		_break_note(o)
	if by.has(Passives.Kind.FEAR) and not plain and o.fear >= 1.0 and o.shield <= 0.0 and o.alive():
		_scare(o, by)
	if skill.card and Elements.Kind.FIRE in skill.elements():
		o.burn = Passives.BURNS
	if skill.card and not plain and by.passive_wait <= 0.0 and by.alive():
		_passive_hit(by, o, skill)
	if skill.trick == Skill.Trick.SWARM and not plain and o.alive():
		o.marks += 1
		o.marks_left = 4.0
		if o.marks >= MARKS:
			o.marks = 0
			_tell("star", {"who": o.id, "at": o.at, "skill": skill})
			_hurt(o, by, skill, way, skill_part(skill), true)


func _heal(f: Fighter, amount: float) -> void:
	var more := maxf(0.0, f.health + amount - f.hero.health)
	f.health = minf(f.hero.health, f.health + amount)
	_tell("heal", {"who": f.id, "amount": amount})
	if f.has(Passives.Kind.SPILL) and more > 1.0:
		if f.shield <= 0.0:
			f.haste = 1.0
		f.shield = maxf(f.shield, minf(f.shield + more, (f.shield_skill.damage if f.shield_skill else 0.0) + Passives.SPILL_MOST))
		f.shield_left = maxf(f.shield_left, Passives.SPILL_TIME)
		_tell("spill", {"who": f.id, "amount": more})


func _lose(o: Fighter, amount: float) -> void:
	if not o.alive():
		return
	o.health = maxf(0.0, o.health - amount)
	if not o.alive() and o.has(Passives.Kind.RISE) and not o.risen:
		o.risen = true
		o.health = o.hero.health * Passives.RISE_PART
		o.safe = 1.1
		o.stun = 0.0
		o.push = Vector2.ZERO
		_tell("rise", {"who": o.id})
	if not o.alive():
		_tell("down", {"who": o.id})


# --- what makes heroes different (passives.gd)

## How much more or less this blow hurts because of who gives it and who takes it.
func _passive_power(by: Fighter, o: Fighter, skill: Skill) -> float:
	var out := 1.0
	if by.has(Passives.Kind.OIL) and skill.card.is_empty() and o.burn > 0.0:
		out *= Passives.OIL
	if by.has(Passives.Kind.FAR):
		out *= 1.0 + Passives.FAR * clampf((by.at.distance_to(o.at) - Passives.FAR_FROM) / Passives.FAR_MORE, 0.0, 1.0)
	if by.has(Passives.Kind.RUNNING):
		out *= 1.0 + Passives.RUNNING * by.run
	if by.has(Passives.Kind.ARIA) and o.part() < Passives.ARIA_UNDER:
		out *= Passives.ARIA
	if skill.tint == 2:
		out *= Passives.VIOLET
	if o.has(Passives.Kind.ROCK) and near_rock(o):
		out *= Passives.ROCK
	if o.crumble > 0.0:
		out *= Passives.CRUMBLE
	return out


func near_rock(f: Fighter) -> bool:
	return has_pal(f) or rocks.any(func(rock: Rock) -> bool: return rock.at.distance_to(f.at) < rock.radius + BODY + Passives.ROCK_NEAR)


## The shadow does the same from where it stands, then goes to where the skill was used.
func _shade(f: Fighter, slot: int, from: Vector2) -> void:
	if not f.shade_skills.has(slot):
		f.shade_skills[slot] = _weaker(f.skill(slot))
	_later.append({"left": Passives.SHADE_LATE, "do": _shade_strikes.bind(f, f.shade_skills[slot], f.shade, from + f.aim)})
	f.shade = from


static func _weaker(skill: Skill) -> Skill:
	var out := skill.copy()
	for what: StringName in Skill.POWER:
		out.set(what, float(out.get(what)) * Passives.SHADE)
	out.heal = 0.0
	out.stun = 0.0
	out.knock *= 0.5
	out.pool *= 0.6
	if out.trick == Skill.Trick.REPEAT:
		out.trick = Skill.Trick.NONE
	elif out.trick == Skill.Trick.SWARM:
		out.count = 2
	if out.kind in [Skill.Kind.RUSH, Skill.Kind.BLINK, Skill.Kind.SHIELD]:  # a shadow does not run or drink: it bursts
		out.kind = Skill.Kind.NOVA
		out.trick = Skill.Trick.NONE
		out.extra = 0.0
		out.radius = 2.2
		out.delay = 0.15
	return out


func _shade_strikes(f: Fighter, skill: Skill, from: Vector2, spot: Vector2) -> void:
	if not f.alive():
		return
	var foe := nearest_seen(f)
	var at := f.at
	var aim := f.aim
	f.at = from  # only for the moment of the blow
	f.aim = (spot if skill.is_placed() or foe == null else foe.at) - from
	if f.aim.length() < 0.1:
		f.aim = f.facing
	_tell("shade", {"who": f.id, "at": from, "way": f.aim.normalized(), "skill": skill})
	_release(f, skill, true)
	f.at = at
	f.aim = aim


## A skill of `by` landed.
func _passive_hit(by: Fighter, o: Fighter, skill: Skill) -> void:
	by.passive_wait = 0.5
	match by.hero.passive:
		Passives.Kind.WIND:
			if by.waits[DODGE] > 0.0:
				by.waits[DODGE] = maxf(0.0, by.waits[DODGE] - Passives.WIND)
				_tell("wind", {"who": by.id})
		Passives.Kind.POCKET:
			var theirs := 1
			var mine := 1
			for slot: int in [2, 3]:
				theirs = slot if o.waits[slot] < o.waits[theirs] else theirs
				mine = slot if by.waits[slot] > by.waits[mine] else mine
			o.waits[theirs] += Passives.POCKET
			by.waits[mine] = maxf(0.0, by.waits[mine] - Passives.POCKET)
			by.stolen = mini(Passives.POCKET_MOST, by.stolen + 1)
			_tell("stolen", {"who": o.id, "by": by.id})
		Passives.Kind.PARCELS:
			var wait := 0.1
			for parcel: Parcel in my_parcels(by):
				parcels.erase(parcel)
				_later.append({"left": wait, "do": _current.bind(by, o, parcel)})
				wait += 0.12
		Passives.Kind.FROZEN:
			_break_ice(by, o)
		Passives.Kind.COLOURS:
			if skill.trick != Skill.Trick.VERNISSAGE:
				_colour_hits(by, o, skill.tint, Passives.GREEN_HEALS)
		Passives.Kind.RUBIES:
			if by.moon <= 0.0:
				_bleed(by, o)
		Passives.Kind.SPLIT:  # between them, where the next shot will fly
			var to := by.at - o.at
			_plant(by, o.at + to.normalized() * minf(2.4, to.length() * 0.5), 3)


## Passives.CRUST: where a fire of hers has gone out, a small rock stays.
func _crust(pool: Pool) -> void:
	var by := fighters[pool.by]
	if not by.has(Passives.Kind.CRUST) or not by.alive() or pool.skill.pool_damage <= 0.0:
		return
	var mine := rocks.filter(func(rock: Rock) -> bool: return rock.crust == by.id)
	if not mine.is_empty() and Passives.CRUST_TIME - mine[-1].left < Passives.CRUST_GAP:
		return
	var ring := Vector2.RIGHT * (pool.inner + pool.radius) * 0.5 if pool.inner > 0.0 else Vector2.ZERO
	for i: int in 7:  # never on somebody, never into another rock
		var at := pool.at + ring + (Vector2.RIGHT.rotated(i * TAU / 6.0) * 1.3 if i else Vector2.ZERO)
		if not has_room(at) or fighters.any(func(f: Fighter) -> bool: return f.alive() and f.at.distance_to(at) < Passives.CRUST_RADIUS + BODY + 0.1):
			continue
		if mine.size() >= Passives.CRUSTS:
			_sink(mine[0])
		var rock := Rock.new()
		rock.id = _id()
		rock.at = at
		rock.from = by.at
		rock.skill = pool.skill
		rock.radius = Passives.CRUST_RADIUS
		rock.health = Passives.CRUST_HEALTH
		rock.left = Passives.CRUST_TIME
		rock.crust = by.id
		rocks.append(rock)
		_tell("rock_up", {"rock": rock})
		return


func _sink(rock: Rock) -> void:
	rocks.erase(rock)
	_tell("rock", {"id": rock.id, "at": rock.at, "radius": rock.radius, "sinks": true})


## Trick.LADLE: rocks in the lava melt, and each splashes a moment later; that lava melts the next ones.
func _melt(zone: Zone, by: Fighter) -> void:
	for rock: Rock in rocks.duplicate():
		if rock.at.distance_to(zone.at) < zone.radius + rock.radius:
			rocks.erase(rock)
			_tell("rock", {"id": rock.id, "at": rock.at, "radius": rock.radius, "melts": true})
			var next := _zone(by, zone.skill, rock.at, MELTS, [])
			next.radius = maxf(zone.skill.radius, rock.radius + 0.9)
			next.power = skill_part(zone.skill)


## On thin ice: 1 = of an enemy, -1 = their own, 0 = on the ground.
func ice_under(f: Fighter) -> int:
	var out := 0
	for pool: Pool in pools:
		if pool.skill.trick == Skill.Trick.THIN_ICE and pool.holds(f.at):
			if fighters[pool.by].team != f.team:
				return 1
			out = -1
	return out


## Trick.ZERO: how far the frost has come.
static func frost(zone: Zone) -> float:
	return zone.radius * minf(1.0, (zone.total - zone.wait) / ZERO_SPREADS)


func _freeze_over(zone: Zone, by: Fighter) -> void:
	var far := frost(zone)
	for o: Fighter in rivals(by):
		if o.at.distance_to(zone.at) < far and o.safe <= 0.0:
			o.chill = minf(1.0, o.chill + STEP * ZERO_CHILLS)
	for shot: Shot in shots:
		if fighters[shot.by].team != by.team and shot.gift <= 0.0 and shot.wait <= 0.0 and shot.at.distance_to(zone.at) < far:
			if shot.frozen <= 0.0:
				_tell("frozen", {"id": shot.id, "at": shot.at})
			shot.frozen = zone.wait + STEP * 2.0


## The cut: what hung in the air flies back; only an ultimate falls apart.
func _send_back(zone: Zone, by: Fighter) -> void:
	for shot: Shot in shots.duplicate():
		if shot.frozen > 0.0 and fighters[shot.by].team != by.team and shot.at.distance_to(zone.at) < zone.radius + 1.0:
			shot.frozen = 0.0
			if shot.skill.ultimate or not by.alive():
				_end_shot(shot, true)
			else:
				_deflect(shot, by)


## Passives.FROZEN: takes a part of the blow into the ice. Gives back how much.
func _freeze(o: Fighter, amount: float) -> float:
	if not o.has(Passives.Kind.FROZEN) or amount <= 0.0:
		return 0.0
	var more := minf(minf(amount * Passives.FROZEN, Passives.FROZEN_BLOW), Passives.FROZEN_MOST - o.frozen)
	if more <= 0.0:
		return 0.0
	if o.frozen_left <= 0.0:
		o.frozen_left = Passives.FROZEN_TIME
	o.frozen += more
	return more


## Too late: now it hurts.
func _thaw(f: Fighter) -> void:
	var pain := f.frozen
	f.frozen = 0.0
	f.frozen_left = 0.0
	_tell("thaw", {"who": f.id, "amount": pain})
	_lose(f, pain)


static var _shard := Skill.make({"title": "Zimna krew", "element": Elements.Kind.WATER, "also": Elements.Kind.AIR, "damage": 1.0, "speed": 20.0, "reach": 12.0, "radius": 0.34})


## In time: the ice breaks and flies at the enemy.
func _break_ice(by: Fighter, o: Fighter) -> void:
	if by.frozen < Passives.FROZEN_LEAST:
		return
	var count := clampi(ceili(by.frozen / 60.0), 2, 5)
	_tell("ice_breaks", {"who": by.id, "amount": by.frozen, "to": o.at})
	for i: int in count:
		var way := (o.at - by.at).normalized().rotated((i - (count - 1) * 0.5) * 0.16)
		_shot(by, _shard, by.at + way * BODY, way).power = by.frozen * Passives.SHARDS / count
	by.frozen = 0.0
	by.frozen_left = 0.0


# --- crystals of Glimra (Passives.SPLIT)

func my_crystals(f: Fighter) -> Array[Crystal]:
	return crystals.filter(func(gem: Crystal) -> bool: return gem.by == f.id)


func _plant(by: Fighter, at: Vector2, ways: int, giant := false) -> Crystal:
	at = at.clamp(-HALF, HALF)
	var mine := my_crystals(by).filter(func(gem: Crystal) -> bool: return not gem.giant)
	if not giant:
		for gem: Crystal in mine:
			if gem.at.distance_to(at) < 1.3:  # one is there already: it shines anew
				gem.left = Passives.GEM_TIME
				gem.ways = maxi(gem.ways, ways)
				return gem
		if mine.size() >= Passives.GEMS:
			crystals.erase(mine[0])
			_tell("gem_gone", {"at": mine[0].at})
	var gem := Crystal.new()
	gem.id = _id()
	gem.by = by.id
	gem.at = at
	gem.left = Passives.GEM_TIME
	gem.ways = ways
	gem.giant = giant
	crystals.append(gem)
	_tell("gem", {"at": at, "ways": ways, "giant": giant})
	return gem


func _step_crystals() -> void:
	for gem: Crystal in crystals.duplicate():
		gem.left -= STEP
		if gem.left <= 0.0 or not fighters[gem.by].alive():
			crystals.erase(gem)
			_tell("gem_gone", {"at": gem.at})
	for ray: Ray in rays.duplicate():
		var by := fighters[ray.by]
		ray.wait -= STEP
		if ray.wait > 0.0 and by.alive():
			continue
		ray.left -= STEP
		if ray.left <= 0.0 or not by.alive():
			rays.erase(ray)
			continue
		for o: Fighter in rivals(by):
			if in_ray(ray, o.at, o.body) and time - ray.struck.get(o.id, -9.0) > RAY_GAP and o.safe <= 0.0:
				ray.struck[o.id] = time
				_hurt(o, by, ray.skill, (ray.to - ray.from).normalized(), RAY_PART, true)


static func in_ray(ray: Ray, at: Vector2, body := BODY) -> bool:
	return Geometry2D.get_closest_point_to_segment(at, ray.from, ray.to).distance_to(at) < RAY_WIDE + body * 0.8


## Directions of what goes aside after a split into `ways`.
static func side_turns(ways: int) -> Array[float]:
	var few: Array[float] = [-0.38, 0.38]
	var many: Array[float] = [-0.6, -0.3, 0.3, 0.6]
	return few if ways < 5 else many


static func side_part(ways: int) -> float:
	return Passives.SPLIT_SIDE if ways < 5 else Passives.SPLIT_FIVE


func _split(shot: Shot, by: Fighter) -> void:
	for gem: Crystal in my_crystals(by):
		if Geometry2D.get_closest_point_to_segment(gem.at, shot.before, shot.at).distance_to(gem.at) > Passives.GEM_NEAR:
			continue
		shot.split = true
		shot.left = maxf(shot.left, 5.0)
		for turn: float in side_turns(gem.ways):
			var side := _shot(by, shot.skill, shot.at, shot.way.rotated(turn))
			side.split = true
			side.power = shot.power * side_part(gem.ways)
			side.left = shot.left
			side.homing = 2.6
		shot.power *= Passives.SPLIT_MIDDLE
		_tell("split", {"at": gem.at, "way": shot.way, "ways": gem.ways})
		return


## A ray goes on, and new ones come out of the first crystal on its way; one of them finds the enemy by itself.
func _split_ray(f: Fighter, skill: Skill, path: PackedVector2Array) -> void:
	for i: int in path.size() - 1:
		for gem: Crystal in my_crystals(f):
			if Geometry2D.get_closest_point_to_segment(gem.at, path[i], path[i + 1]).distance_to(gem.at) > Passives.GEM_NEAR:
				continue
			_tell("split", {"at": gem.at, "way": (path[i + 1] - path[i]).normalized(), "ways": gem.ways})
			var foe := nearest_seen(f)
			var turns := side_turns(gem.ways)
			var along := (path[i + 1] - path[i]).normalized()
			if foe:
				var off := along.angle_to(foe.at - gem.at)
				if absf(off) < 0.9:
					turns[0 if off < 0.0 else -1] = off
			for turn: float in turns:
				var side := beam_path(gem.at, along.rotated(turn), skill.reach * 0.6, 0)
				_tell("beam", {"who": f.id, "path": side, "skill": skill, "side": true})
				for o: Fighter in rivals(f):
					if Geometry2D.get_closest_point_to_segment(o.at, side[0], side[1]).distance_to(o.at) < skill.radius + o.body:
						_hurt(o, f, skill, along.rotated(turn), side_part(gem.ways), true)
			return


## Where to shoot so that a crystal sends the light to the enemy: for a tap and for the AI. ZERO = straight at them.
func gem_aim(f: Fighter, foe: Fighter, beam: bool) -> Vector2:
	if my_crystals(f).is_empty():
		return Vector2.ZERO
	var hidden := blocked(f.at, foe.at, 0.1)
	var best := 0.75 if hidden else (0.16 if beam else 0.3)
	var out := Vector2.ZERO
	for gem: Crystal in my_crystals(f):
		var to := gem.at - f.at
		var on := foe.at - gem.at
		if to.length() < 1.0 or to.length() > 9.0 or on.length() > 7.0 or blocked(f.at, gem.at, 0.1) or blocked(gem.at, foe.at, 0.1):
			continue
		var turn := maxf(absf(to.angle_to(foe.at - f.at)), absf(to.angle_to(on)) * 0.5)
		if turn < best:
			best = turn
			out = to
	return out


## The giant crystal stands. Light runs from it through every crystal of its hero, and at the enemy.
func _masterpiece(zone: Zone, by: Fighter) -> void:
	_plant(by, zone.at, 5, true).left = RAYS_END + 0.1
	var ways: Array[Vector2] = []
	var struck: Dictionary[int, float] = {}
	var hit: Array[int] = []
	var foe := nearest_seen(by)
	for gem: Crystal in my_crystals(by):
		gem.left = maxf(gem.left, RAYS_END + 0.1)
		var last := _zone(by, zone.skill, gem.at, RAYS_END, hit)
		last.gem = gem.id
		last.power = skill_part(zone.skill) * (1.0 if gem.giant else 0.6)
		last.radius = zone.radius if gem.giant else 1.7
		if gem.at.distance_to(zone.at) > 0.8:
			ways.append((gem.at - zone.at).normalized())
	if foe and foe.at.distance_to(zone.at) > 0.3:
		ways.append((foe.at - zone.at).normalized())
	if ways.is_empty():
		ways.append(by.facing)
	for i: int in range(1, RAYS_LEAST):  # never a lonely ray
		ways.append(ways[0].rotated(i * TAU / RAYS_LEAST))
	var kept: Array[Vector2] = []
	for i: int in ways.size():
		var way := ways[i]
		if (i >= ways.size() - RAYS_LEAST + 1 and kept.size() >= RAYS_LEAST) or kept.any(func(other: Vector2) -> bool: return absf(other.angle_to(way)) < 0.14):
			continue
		kept.append(way)
		var ray := Ray.new()
		ray.id = _id()
		ray.by = by.id
		ray.skill = zone.skill
		ray.from = zone.at
		ray.to = beam_path(zone.at, way, 30.0, 0)[1]
		ray.wait = RAYS_BURN
		ray.left = RAYS_END - RAYS_BURN
		ray.struck = struck
		rays.append(ray)
	_tell("rays", {"at": zone.at, "count": kept.size()})


func _shatter_gem(zone: Zone, by: Fighter) -> void:
	for gem: Crystal in crystals.duplicate():
		if gem.id == zone.gem:
			crystals.erase(gem)
			_tell("shatter", {"at": gem.at, "giant": gem.giant, "radius": zone.radius})
			by.passive_wait = 0.5
			_burst(zone, by)


# --- Tarkana: the row of hits (Passives.CHEER) and Trick.DARE

static var _sun := Skill.make({"title": "Brawa!", "element": Elements.Kind.FIRE, "also": Elements.Kind.LIGHT, "damage": Passives.CHEER_DAMAGE})


func _cheer(f: Fighter) -> void:
	if f.streak_wait > 0.0 or not f.alive():
		return
	f.streak += 1
	f.streak_left = Passives.CHEER_TIME
	f.streak_wait = Passives.CHEER_GAP
	if f.streak < Passives.CHEER:
		_tell("cheer", {"who": f.id, "count": f.streak})
		return
	f.streak = 0
	_tell("sunburst", {"who": f.id, "at": f.at, "radius": Passives.CHEER_RADIUS})
	_later.append({"left": 0.08, "do": _sunburst.bind(f)})


func _sunburst(f: Fighter) -> void:
	for o: Fighter in rivals(f):
		if o.at.distance_to(f.at) < Passives.CHEER_RADIUS + o.body and o.safe <= 0.0:
			_hurt(o, f, _sun, (o.at - f.at).normalized(), 1.0 + Heroes.LEVEL_POWER * (f.hero.level - 1), true)
			o.blind = Passives.BLIND
			o.casting = -1 if o.casting != 4 else 4
			_tell("blinded", {"who": o.id})


func _lose_streak(f: Fighter) -> void:
	if f.streak > 0:
		f.streak = 0
		_tell("cheer", {"who": f.id, "count": 0})


## The fist of sunlight: with everything that the blow gave.
func _answer(f: Fighter) -> void:
	var skill := f.dare_skill
	var foe := nearest_seen(f)
	var way := (foe.at - f.at).normalized() if foe else f.facing
	f.facing = way
	f.aim = way
	var fist := skill.copy()
	fist.kind = Skill.Kind.SHOT
	fist.cooldown = 0.0
	var shot := _shot(f, fist, f.at + way * BODY, way)
	shot.power = 1.0 + minf(f.dared * DARE_GIVES, skill.extra) / skill.damage
	if f.dared <= 0.0:
		shot.power = 0.6
	shot.radius = skill.radius * lerpf(0.7, 1.25, dared_part(f))
	_tell("answer", {"who": f.id, "way": way, "part": dared_part(f), "skill": fist})


## How much of the strongest answer waits in her fist: 0-1.
static func dared_part(f: Fighter) -> float:
	return clampf(f.dared * DARE_GIVES / f.dare_skill.extra, 0.0, 1.0) if f.dare_skill else 0.0


# --- Sirrok: Trick.QUICKSAND

func _dive(f: Fighter, skill: Skill, to: Vector2) -> void:
	to = to.clamp(-HALF + Vector2.ONE * BODY, HALF - Vector2.ONE * BODY)
	for rock: Rock in rocks:  # he comes out next to a rock, not in it
		var away := to - rock.at
		if away.length() < rock.radius + BODY:
			to = rock.at + (away.normalized() if away.length() > 0.01 else (f.at - rock.at).normalized()) * (rock.radius + BODY + 0.05)
	f.dive_from = f.at
	f.dive_to = to
	f.dive_total = maxf(DIVE_LEAST, f.at.distance_to(to) / DIVE_SPEED)
	f.dive = f.dive_total
	f.push = Vector2.ZERO
	f.safe = maxf(f.safe, f.dive_total)
	_tell("dive", {"who": f.id, "from": f.at, "to": to, "seconds": f.dive_total})
	_zone(f, skill, to, f.dive_total, [])


# --- Ossandra: the chain (Trick.DANCE) and the bones (Passives.LEFTOVERS)

func _tie(o: Fighter, by: Fighter, skill: Skill) -> void:
	if not o.alive():
		return
	o.tied_to = by.id
	o.tied_left = skill.lasts
	o.tied_skill = skill
	_tell("tied", {"who": o.id, "by": by.id, "seconds": skill.lasts})


func _untie(o: Fighter, broken: bool) -> void:
	_tell("untied", {"who": o.id, "by": o.tied_to, "broken": broken})
	o.tied_to = -1
	o.tied_left = 0.0


func _step_chain(o: Fighter) -> void:
	var by := fighters[o.tied_to]
	o.tied_left -= STEP
	var away := o.at - by.at
	var far := away.length()
	if not by.alive() or far > CHAIN + CHAIN_SNAP:
		_untie(o, true)
	elif o.tied_left <= 0.0:
		_untie(o, false)
		_hurt(o, by, o.tied_skill, -away.normalized(), skill_part(o.tied_skill), true)
	elif far > CHAIN and o.safe <= 0.0:
		o.at -= away / far * (far - CHAIN) * (1.0 - CHAIN_LEADS)
		by.at += away / far * (far - CHAIN) * CHAIN_LEADS
		_keep_in(o)
		_keep_in(by)


## When it will be known that a skill hit nobody.
static func settles(skill: Skill) -> float:
	match skill.kind:
		Skill.Kind.SHOT:
			return skill.reach / skill.speed * (2.0 if skill.trick == Skill.Trick.RETURN else 1.0) + skill.delay + skill.count * 0.2 + 0.15
		Skill.Kind.RUSH:
			return skill.reach / skill.speed + skill.delay + 0.15
		Skill.Kind.LINE:
			return skill.delay + skill.count * 0.09 + 0.15
		Skill.Kind.RAIN:
			return skill.delay + skill.count * skill.gap + 0.15
		Skill.Kind.STORM:
			return skill.lasts + 0.15
	return skill.delay + skill.lasts + 0.25


func _throw(f: Fighter, skill: Skill) -> void:
	var one := Throw.new()
	one.card = skill.card
	one.left = settles(skill)
	var reach := 0.0 if skill.is_around() else (f.aim.limit_length(skill.reach).length() if skill.is_placed() else minf(skill.reach, 6.5))
	one.at = (f.at + f.aim.normalized() * reach).clamp(-HALF + Vector2.ONE * BODY, HALF - Vector2.ONE * BODY)
	f.throws.append(one)


func _step_throws(f: Fighter) -> void:
	for one: Throw in f.throws.duplicate():
		one.left -= STEP
		if one.left > 0.0:
			continue
		f.throws.erase(one)
		var mine := my_bones(f)
		if mine.size() >= Passives.BONES:
			bones.erase(mine[0])
		var bone := Bone.new()
		bone.id = _id()
		bone.by = f.id
		bone.at = one.at
		bone.left = Passives.BONE_TIME
		bones.append(bone)
		_tell("bone", {"who": f.id, "at": one.at})


## It did hit: nothing stays.
func _land(by: Fighter, skill: Skill) -> void:
	if not by.throws.is_empty() and skill.card:
		by.throws = by.throws.filter(func(one: Throw) -> bool: return one.card != skill.card)


func my_bones(f: Fighter) -> Array[Bone]:
	return bones.filter(func(bone: Bone) -> bool: return bone.by == f.id)


static var _rib := Skill.make({"title": "Nic się nie marnuje", "element": Elements.Kind.DARK, "also": Elements.Kind.EARTH, "trick": Skill.Trick.RETURN, "damage": Passives.BONE_DAMAGE, "extra": Passives.BONE_BACK,
	"speed": 19.0, "reach": 12.0, "radius": 0.45})


## Every bone flies to the enemy, and from there home to her.
func _call_bones(by: Fighter, o: Fighter) -> void:
	var mine := my_bones(by)
	if mine.is_empty():
		return
	_tell("bones_called", {"who": by.id, "count": mine.size()})
	for bone: Bone in mine:
		bones.erase(bone)
		var to := o.at - bone.at
		var shot := _shot(by, _rib, bone.at, to.normalized() if to.length() > 0.1 else Vector2.RIGHT)
		shot.left = to.length() + 0.6
		shot.homing = 5.0
		shot.power = 1.0 + Heroes.LEVEL_POWER * (by.hero.level - 1)


# --- Benthra: a note as long as the button is held (Trick.NOTE)

func _sing(f: Fighter, skill: Skill) -> void:
	f.note = _zone(f, skill, f.at, skill.lasts, [])
	f.note.radius = NOTE_FROM
	f.note.power = skill_part(skill)
	_tell("note", {"who": f.id, "skill": skill})


func _step_note(f: Fighter) -> void:
	var zone := f.note
	var skill := zone.skill
	zone.at = f.at
	zone.held = clampf((skill.lasts - zone.wait) / (skill.lasts - 0.1), 0.0, 1.0)
	zone.radius = lerpf(NOTE_FROM, skill.radius, zone.held)
	zone.power = lerpf(skill_part(skill), 1.0, zone.held)
	if zone.held >= 1.0 or (not f.holds and skill.lasts - zone.wait >= NOTE_LEAST):
		_sing_out(f)


## The ring goes off now.
func _sing_out(f: Fighter) -> void:
	f.note.wait = 0.0
	_tell("sung", {"who": f.id, "held": f.note.held})
	f.note = null
	f.holds = true


func _break_note(f: Fighter) -> void:
	if f.note:
		zones.erase(f.note)
		f.note = null
		f.holds = true
		_tell("note_breaks", {"who": f.id, "at": f.at})


# --- Aurelin: three colours (Passives.COLOURS) and the show of them all (Trick.VERNISSAGE)

## A skill in the colour whose turn it is.
func _painted(f: Fighter, slot: int) -> Skill:
	var skill := f.skill(slot)
	if not f.has(Passives.Kind.COLOURS) or slot not in [1, 2, 3]:
		return skill
	var tint := f.colour
	f.colour = (f.colour + 1) % 3
	_tell("colour", {"who": f.id, "colour": f.colour})
	return in_colour(f, skill, tint)


static func in_colour(f: Fighter, skill: Skill, tint: int) -> Skill:
	var key := "%s:%d" % [skill.card, tint]
	if not f.painted.has(key):
		var out := skill.copy()
		out.tint = tint
		if skill.trick == Skill.Trick.STROKE:
			out.pool_heal = skill.pool_heal if tint == 0 else 0.0
			out.pool_slow = tint == 1
			out.pool_damage = skill.pool_damage if tint == 2 else 0.0
		f.painted[key] = out
	return f.painted[key]


func _colour_hits(by: Fighter, o: Fighter, tint: int, heals: float) -> void:
	if tint == 0 and by.alive():
		_heal(by, heals)
	elif tint == 1:
		o.slow = maxf(o.slow, Passives.BLUE_SLOWS)


## The bands hang across the throw, side by side; the end hurts everybody once.
func _vernissage(f: Fighter, skill: Skill, way: Vector2) -> void:
	var middle := (f.at + f.aim.limit_length(skill.reach)).clamp(-HALF, HALF)
	var end: Array[int] = []
	for i: int in 3:
		for last: bool in [false, true]:
			var own: Array[int] = []
			var band := _zone(f, in_colour(f, skill, i), middle + way * (i - 1) * skill.radius * 1.9, skill.delay + (BAND_GAP * 2.0 + BANDS_END if last else i * BAND_GAP), end if last else own)
			band.band = way.orthogonal() * BAND
			band.night = last
			if last:
				band.power = skill_part(skill)


# --- Morvane: fear (Passives.FEAR), claws out of smoke (Trick.CLAWS) and the night (Trick.NIGHT)

func _step_fear(f: Fighter) -> void:
	f.brave = maxf(0.0, f.brave - STEP)
	var near := false
	for o: Fighter in rivals(f):
		near = near or (o.has(Passives.Kind.FEAR) and o.at.distance_to(f.at) < Passives.FEAR_NEAR)
	if near and f.brave <= 0.0:
		f.fear = minf(1.0, f.fear + STEP / Passives.FEAR_GROWS)
	elif f.fear < 1.0 or not near:
		f.fear = maxf(0.0, f.fear - STEP / Passives.FEAR_FADES)


func _scare(o: Fighter, by: Fighter) -> void:
	o.fear = 0.0
	o.brave = Passives.FEAR_REST
	o.flee = Passives.FLEE
	o.flee_from = by.id
	o.casting = -1
	_break_note(o)
	_tell("scared", {"who": o.id, "by": by.id})


## Behind the back of the enemy (whoever turned around meanwhile looks at him now), or where he aimed.
func _out_of_smoke(f: Fighter) -> void:
	var skill := f.smoke_skill
	var from := f.at
	f.at += f.aim.limit_length(skill.reach)
	if f.smoke_to >= 0 and fighters[f.smoke_to].alive():
		var foe := fighters[f.smoke_to]
		f.at = _spot_at(foe, f.smoke_side)
		f.facing = (foe.at - f.at).normalized()
		f.aim = f.facing
	_keep_in(f)
	f.before = f.at
	f.revealed = 1.0
	_tell("blink", {"who": f.id, "from": from, "to": f.at, "skill": skill})
	_zone(f, skill, f.at, skill.delay, [])


## Does somebody look towards a spot?
static func looks_at(f: Fighter, spot: Vector2) -> bool:
	return absf(f.facing.angle_to(spot - f.at)) < LOOKS


func _claws(zone: Zone, by: Fighter) -> void:
	for o: Fighter in rivals(by):
		if o.at.distance_to(zone.at) < zone.radius + o.body:
			if looks_at(o, by.at):
				zone.power = skill_part(zone.skill)
				_tell("seen", {"who": o.id})
			elif o.brave <= 0.0 and o.safe <= 0.0:
				o.fear = minf(1.0, o.fear + CLAWS_FEAR)


## He walks unseen; every now and then his eyes flash on his side of the enemy, and then he leaps through them.
func _step_night(f: Fighter) -> void:
	f.safe = maxf(f.safe, STEP * 2.0)
	f.leap_wait -= STEP
	if f.leap_wait > 0.0:
		return
	var foe: Fighter
	for o: Fighter in rivals(f):
		if foe == null or o.at.distance_to(f.at) < foe.at.distance_to(f.at):
			foe = o
	if f.leaps <= 0 or foe == null:
		f.night_skill = null
		_tell("dawn", {"who": f.id, "at": f.at})
		return
	f.leaps -= 1
	f.leap_wait = NIGHT_WARNS + NIGHT_GAP if f.leaps else NIGHT_WARNS + STEP * 2.0
	var spot := foe.at + (foe.at - foe.before).limit_length(foe.hero.speed * STEP) / STEP * NIGHT_WARNS * NIGHT_LEADS
	var way := (spot - f.at).normalized() if spot.distance_to(f.at) > 0.3 else f.facing
	var leap := _zone(f, f.night_skill, spot + way * 0.5, NIGHT_WARNS, [])
	leap.band = way * NIGHT_LEAP
	_tell("eyes", {"who": f.id, "at": leap.at - leap.band, "way": way})


func _leapt(zone: Zone, by: Fighter) -> void:
	by.at = zone.at + zone.band
	_keep_in(by)
	by.before = by.at
	by.facing = zone.band.normalized()
	_tell("leap", {"who": by.id, "from": zone.at - zone.band, "to": by.at})


# --- Mirello: stolen roles (Passives.ROLE), the double (Trick.DOUBLE) and three mirrors (Trick.ENCORE)

## Somebody used a skill: whoever plays roles learns it. Ultimates, basic attacks and roles are not stolen.
func _steal(from: Fighter, skill: Skill) -> void:
	for f: Fighter in rivals(from):
		if not f.has(Passives.Kind.ROLE):
			continue
		f.role = _with_power(skill, Passives.ROLE)
		f.last_role = f.role
		f.waits[ROLE] = Passives.ROLE_LATE
		if f.again_slot == ROLE:  # the second jump of the old role is gone with it
			f.again_slot = -1
			f.again_left = 0.0
		if skill.trick == Skill.Trick.SWAP:  # he has no shadow: the mirror remembers where he stands now
			f.shade = f.at
		_tell("role", {"who": f.id, "skill": f.role, "from": from.at})


static func _with_power(skill: Skill, power: float) -> Skill:
	var out := skill.copy()
	for what: StringName in Skill.POWER:
		out.set(what, float(out.get(what)) * power)
	return out


## Doubles that this fighter can break.
func doubles(by: Fighter) -> Array[Helper]:
	var out: Array[Helper] = []
	for helper: Helper in helpers:
		if helper.skill.trick == Skill.Trick.DOUBLE and fighters[helper.by].team != by.team:
			out.append(helper)
	return out


func _leave_double(f: Fighter, skill: Skill) -> void:
	_help(f, skill, f.at)
	var double: Helper = helpers[-1]
	double.health = DOUBLE_HEALTH
	double.facing = f.facing
	f.quick = DOUBLE_SLIPS
	f.quick_left = DOUBLE_SLIPS_TIME
	_tell("double", {"who": f.id, "at": f.at, "way": f.facing})


## It does what he does: the same basic attack, only weaker.
func _step_double(double: Helper, by: Fighter) -> void:
	double.tick -= STEP
	var foe := nearest_seen(by)
	if foe == null:
		return
	double.facing = double.facing.slerp((foe.at - double.at).normalized(), 0.15) if foe.at.distance_to(double.at) > 0.1 else double.facing
	if double.tick > 0.0 or foe.at.distance_to(double.at) > DOUBLE_FAR or blocked(double.at, foe.at, 0.2):
		return
	double.tick = DOUBLE_REST
	var basic := by.hero.skills[0]
	var way := (foe.at + (foe.at - foe.before) / STEP * 0.25 - double.at).normalized()
	var copy := Skill.make({"title": double.skill.title, "element": double.skill.element, "also": double.skill.also, "damage": double.skill.damage, "radius": basic.radius, "speed": maxf(basic.speed, 15.0), "reach": DOUBLE_FAR + 1.0})
	_shot(by, copy, double.at + way * BODY, way)
	_tell("double_strikes", {"id": double.id, "at": double.at, "way": way})


func _hurt_double(double: Helper, by: Fighter, amount: float) -> void:
	if double not in helpers:
		return
	double.health -= amount
	_tell("double_hit", {"id": double.id, "at": double.at})
	if double.health > 0.0:
		return
	helpers.erase(double)
	var owner := fighters[double.by]
	_tell("double_breaks", {"id": double.id, "at": double.at, "to": by.at})
	for i: int in DOUBLE_SHARDS:
		var way := (by.at - double.at).normalized().rotated((i - (DOUBLE_SHARDS - 1) * 0.5) * 0.22)
		_bit(owner, double.skill, double.at, way, 0.34, 13.0).homing = 1.6


## Around the enemy near the chosen spot, turned so that no mirror stands in a rock or a wall.
func _mirrors(f: Fighter, skill: Skill) -> void:
	var middle := (f.at + f.aim.limit_length(skill.reach)).clamp(-HALF, HALF)
	var foe := nearest_seen(f)
	if foe and foe.at.distance_to(middle) < skill.radius:
		middle = foe.at
	var turn := (f.at - middle).angle() + PI / MIRRORS
	var most := -1
	for i: int in 8:
		var free := 0
		var tried := (f.at - middle).angle() + PI / MIRRORS + i * TAU / MIRRORS / 8.0
		for j: int in MIRRORS:
			var spot := middle + Vector2.from_angle(tried + j * TAU / MIRRORS) * MIRRORS_FAR
			free += int(has_room(spot) and not blocked(spot, middle, 0.1))
		if free > most:
			most = free
			turn = tried
	var plays := in_mirror(f.last_role, skill)
	if f.last_role and f.last_role.kind == Skill.Kind.SHIELD and f.last_role.trick not in [Skill.Trick.DARE, Skill.Trick.LUCKY]:  # a shield is for him, once
		_release(f, _with_power(f.last_role, ENCORE), true)
	for j: int in MIRRORS:
		var at := (middle + Vector2.from_angle(turn + j * TAU / MIRRORS) * MIRRORS_FAR).clamp(-HALF, HALF)
		var zone := _zone(f, skill, at, skill.delay, [])
		zone.radius = 0.6  # a mirror hurts nobody by itself
		zone.plays = plays
	_tell("mirrors", {"who": f.id, "at": middle, "role": f.last_role, "seconds": skill.delay})


## A role as a mirror plays it: what moves or covers the actor himself has to come out of the glass in another way.
static func in_mirror(role: Skill, encore: Skill) -> Skill:
	if role == null or role.kind == Skill.Kind.SHIELD or role.trick == Skill.Trick.DOUBLE:
		var light := Skill.make({"card": encore.card, "title": encore.title, "element": encore.element, "also": encore.also, "damage": encore.damage, "radius": 0.5, "speed": 19.0, "reach": 10.0})
		light.encore = true
		return light
	var out := _with_power(role, ENCORE)
	out.encore = true
	out.rocks_for = 0.0  # never a cage
	out.across = false
	out.delay = minf(role.delay, 0.8)  # the show does not wait
	if out.trick in [Skill.Trick.SWARM, Skill.Trick.REPEAT, Skill.Trick.CARRY, Skill.Trick.AGAIN, Skill.Trick.PAL]:
		out.trick = Skill.Trick.NONE
	match role.kind:
		Skill.Kind.RUSH:  # his reflection runs out of the mirror
			out.kind = Skill.Kind.SHOT
			out.trick = Skill.Trick.NONE
			out.radius = minf(role.radius, 0.9)
			out.pool = 0.0
		Skill.Kind.BLINK:  # comes out where the enemy stands
			out.kind = Skill.Kind.BLAST
			out.trick = Skill.Trick.NONE
			out.reach = 20.0
			out.delay = maxf(role.delay, 0.2)
		Skill.Kind.NOVA, Skill.Kind.STORM:  # wide enough to reach the one in the middle
			out.kind = Skill.Kind.NOVA
			out.radius = maxf(role.radius, MIRRORS_FAR + 0.3)
			if role.trick == Skill.Trick.NOTE:
				out.trick = Skill.Trick.NONE
				out.delay = 0.3
		Skill.Kind.SLASH:
			out.reach = maxf(role.reach, MIRRORS_FAR + 0.6)
		Skill.Kind.SHOT:
			out.reach = maxf(role.reach, 8.0)
		Skill.Kind.LINE:
			out.reach = maxf(role.reach, 6.0)
			if role.across:
				out.count = 3
		Skill.Kind.BLAST:
			if role.trick == Skill.Trick.TRAP:  # no time to wait
				out.trick = Skill.Trick.NONE
	return out


## One mirror does its part: at the enemy, wherever they are now.
func _play(zone: Zone, by: Fighter) -> void:
	if not by.alive():
		return
	var foe := nearest_seen(by)
	var at := by.at
	var aim := by.aim
	var facing := by.facing
	by.at = zone.at  # only for the moment of the blow
	by.aim = foe.at - zone.at if foe else facing * 3.0
	if by.aim.length() < 0.1:
		by.aim = facing
	_tell("mirror_plays", {"who": by.id, "at": zone.at, "way": by.aim.normalized(), "skill": zone.plays})
	_release(by, zone.plays, true)
	by.at = at
	by.aim = aim
	by.facing = facing


func my_parcels(f: Fighter) -> Array[Parcel]:
	return parcels.filter(func(parcel: Parcel) -> bool: return parcel.by == f.id)


func _leave_parcel(f: Fighter) -> void:
	var mine := my_parcels(f)
	if mine.size() >= Passives.PARCELS:
		parcels.erase(mine[0])
	var parcel := Parcel.new()
	parcel.id = _id()
	parcel.by = f.id
	parcel.at = f.at
	parcel.left = Passives.PARCEL_TIME
	parcels.append(parcel)


static var _spark := Skill.make({"title": "Paczka pod drzwi", "element": Elements.Kind.AIR, "also": Elements.Kind.FIRE, "damage": Passives.PARCEL_DAMAGE})


## From a parcel to the enemy, through everybody on the way.
func _current(by: Fighter, o: Fighter, parcel: Parcel) -> void:
	if not o.alive():
		return
	_tell("current", {"from": parcel.at, "to": o.at})
	for other: Fighter in rivals(by):
		if Geometry2D.get_closest_point_to_segment(other.at, parcel.at, o.at).distance_to(other.at) < 0.3 + other.body:
			_hurt(other, by, _spark, (other.at - parcel.at).normalized(), 1.0 + Heroes.LEVEL_POWER * (by.hero.level - 1), true)


## The way of Trick.EXPRESS: through the parcels to an enemy near the last one, else straight on until a rock.
func express_path(f: Fighter, way: Vector2, reach: float) -> PackedVector2Array:
	var foe := nearest_seen(f)
	var stops := my_parcels(f)
	if foe and not stops.is_empty():
		stops.sort_custom(func(a: Parcel, b: Parcel) -> bool: return a.at.distance_to(foe.at) > b.at.distance_to(foe.at))
		if stops[-1].at.distance_to(foe.at) < reach:
			var out := PackedVector2Array([f.at])
			for parcel: Parcel in stops:
				out.append(parcel.at)
			out.append(foe.at)
			return out
	return beam_path(f.at, way, reach, 0)


func _express(f: Fighter, skill: Skill, way: Vector2) -> void:
	var path := express_path(f, way, skill.reach)
	_tell("beam", {"who": f.id, "path": path, "skill": skill})
	for o: Fighter in rivals(f):
		for i: int in range(path.size() - 2, -1, -1):  # the strongest part counts
			if Geometry2D.get_closest_point_to_segment(o.at, path[i], path[i + 1]).distance_to(o.at) < skill.radius + o.body:
				_hurt(o, f, skill, (path[i + 1] - path[i]).normalized(), 1.0 + i * skill_part(skill))
				break
	if path.size() == 2:
		for rock: Rock in rocks.duplicate():
			if path[1].distance_to(rock.at) < rock.radius + 0.1:
				_hurt_rock(rock, skill.damage * 0.5)


func _press(f: Fighter, amount: float) -> void:
	if f.has(Passives.Kind.KETTLE) and f.giant <= 0.0:
		f.pressure = minf(FULL, f.pressure + amount * Passives.PRESSURE)


func _boil(f: Fighter) -> void:
	f.pressure = 0.0
	f.giant = Passives.GIANT_TIME
	f.body = Passives.GIANT_BODY
	f.safe = maxf(f.safe, 0.35)
	f.stun = 0.0
	f.slow = 0.0
	for slot: int in 4:
		f.waits[slot] = 0.0
	_tell("boil", {"who": f.id})
	for o: Fighter in rivals(f):
		var to := o.at - f.at
		if to.length() < 3.0 and o.safe <= 0.0:
			o.push = to.normalized() * 12.0


func _cool(f: Fighter) -> void:
	f.giant = 0.0
	f.body = BODY
	if f.casting == 0:
		f.casting = -1
	_tell("cool", {"who": f.id})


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
	_later.clear()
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


# --- Carmesine: drops of life (Passives.RUBIES); the bats and the moon are in _shoot() and _release()

func my_rubies(f: Fighter) -> Array[Ruby]:
	return rubies.filter(func(ruby: Ruby) -> bool: return ruby.by == f.id)


## A drop falls beside the enemy, where both can reach it.
func _bleed(by: Fighter, o: Fighter) -> void:
	var mine := my_rubies(by)
	if mine.size() >= Passives.RUBY_MOST and by.moon <= 0.0:
		rubies.erase(mine[0])
	var ruby := Ruby.new()
	ruby.id = _id()
	ruby.by = by.id
	ruby.from = o.at
	var back := (by.at - o.at).normalized() if by.at.distance_to(o.at) > 0.1 else Vector2.RIGHT
	var side := 1.0 if _dice.randf() < 0.5 else -1.0
	ruby.at = o.at + back * 1.6
	for turn: float in [0.9, -0.9, 1.5, -1.5, 0.3]:
		var spot := o.at + back.rotated(turn * side + _dice.randf_range(-0.25, 0.25)) * 2.1
		if has_room(spot):
			ruby.at = spot
			break
	ruby.before = ruby.at
	ruby.left = Passives.RUBY_TIME
	rubies.append(ruby)
	_tell("ruby", {"at": ruby.at, "from": o.at})


func _step_rubies() -> void:
	for ruby: Ruby in rubies.duplicate():
		var by := fighters[ruby.by]
		ruby.before = ruby.at
		ruby.age += STEP
		ruby.left -= STEP
		if ruby.left <= 0.0 or not by.alive():
			rubies.erase(ruby)
			continue
		if ruby.age < Passives.RUBY_FALLS:
			continue
		ruby.flies = ruby.flies or by.moon > 0.0
		if ruby.flies:
			ruby.left = maxf(ruby.left, 0.5)
			ruby.at = ruby.at.move_toward(by.at, Passives.RUBY_FLIES * STEP)
		if ruby.at.distance_to(by.at) < Passives.RUBY_NEAR and not by.gone():
			rubies.erase(ruby)
			_tell("ruby_taken", {"who": by.id, "at": ruby.at})
			_heal(by, Passives.RUBY_HEALS * (1.0 + Heroes.LEVEL_POWER * (by.hero.level - 1)))
			continue
		if ruby.flies or ruby.age < Passives.RUBY_SAFE:
			continue
		if rivals(by).any(func(o: Fighter) -> bool: return o.at.distance_to(ruby.at) < Passives.RUBY_TRAMPLED and o.dive <= 0.0 and o.air <= 0.0):
			rubies.erase(ruby)
			_tell("ruby_lost", {"at": ruby.at})


# --- Tidara: waves (Passives.SURF) and the jump (Trick.CATCH)

func on_wave(f: Fighter) -> bool:
	return f.has(Passives.Kind.SURF) and waves.any(func(wave: Wave) -> bool: return wave.by == f.id and wave.holds(f.at))


func _leave_wave(f: Fighter) -> void:
	var mine := waves.filter(func(wave: Wave) -> bool: return wave.by == f.id)
	if mine.size() >= Passives.WAVES:
		waves.erase(mine[0])
	var wave := Wave.new()
	wave.id = _id()
	wave.by = f.id
	wave.at = f.at
	wave.way = f.aim.normalized()
	wave.long = Passives.WAVE_LONG
	wave.left = Passives.WAVE_TIME
	waves.append(wave)
	_tell("wave", {"who": f.id})


func _step_waves() -> void:
	for wave: Wave in waves.duplicate():
		wave.left -= STEP
		if wave.left <= 0.0 or not fighters[wave.by].alive():
			waves.erase(wave)
			continue
		for o: Fighter in rivals(fighters[wave.by]):
			if wave.holds(o.at) and o.safe <= 0.0 and o.dive <= 0.0:
				o.at += wave.way * Passives.WAVE_CARRIES * STEP
				_keep_in(o)


func _jump_off(f: Fighter, skill: Skill, way: Vector2) -> void:
	f.air = AIR_MOST
	f.air_total = skill.reach / skill.speed * 2.0
	f.brumbo = _shot(f, skill, f.at + way * BODY, way).id
	f.push = Vector2.ZERO
	f.root = 0.0
	f.safe = maxf(f.safe, STEP * 2.0)
	_tell("jump_off", {"who": f.id})


## Nobody reaches her there; she drifts where she wants and comes down on his back.
func _step_air(f: Fighter) -> void:
	f.air -= STEP
	f.safe = maxf(f.safe, STEP * 2.0)
	f.at += f.move.limit_length(1.0) * f.hero.speed * AIR_PACE * STEP
	if f.move.length() > 0.1:
		f.facing = f.move.normalized()
	_keep_in(f)
	if f.air <= 0.0 or not shots.any(func(shot: Shot) -> bool: return shot.id == f.brumbo):
		f.air = 0.0
		f.brumbo = -1
		_tell("caught", {"who": f.id, "at": f.at})
