class_name BattleView
extends RubyWaveEffects
## Shows a BattleSim: the arena, heroes, shots and effects, and the camera above. Never changes the fight.

const TILT := deg_to_rad(56.0)
const NEAR := 15.5
const PICTURE_SECONDS := 1.35
const GIANT := &"kettlo_olbrzym"
enum Lane { HURT, HEAL, WORDS, TICK }

## The fighter of the player: the camera and bushes work for them.
var me: BattleSim.Fighter
var bodies: Array[HeroBody] = []
## The other look of those who change (the giant from the kettle).
var _others: Dictionary[int, HeroBody] = {}
## Real seconds of the picture of an ultimate that are left; the fight waits.
var picture := 0.0
var _picture_of: BattleSim.Fighter
var _shake := 0.0
## A blow pushes the camera the way it went (a spring), and a hard one brings it closer for a moment.
var _kick := Vector3.ZERO
var _kick_speed := Vector3.ZERO
var _punch := 0.0
## Time that never stands still.
var _real := 0.0
## Who trembles while the fight stands still: fighter -> Impact.Weight
var _struck: Dictionary[int, int] = {}
var _fresh := false
## Rays out of crystals take colours in turns.
var _side_turn := 0
## The last blow is being shown: the camera looks at both of them, and at the winner only after that.
var finale := false
var _look_at := Vector3.ZERO
var _fov := 42.0
var _arm := NEAR
var _shots: Dictionary[int, Node3D] = {}
var _zones: Dictionary[int, MeshInstance3D] = {}
var _pools: Dictionary[int, Node3D] = {}
## Stars over the head of somebody hit by splinters of light.
var _stars: Dictionary[int, Array] = {}
## Stars that circle over somebody stunned.
var _dizzy: Dictionary[int, Node3D] = {}
## The last number beside each fighter: {"at", "sum", "words"}
var _hits: Dictionary[int, Dictionary] = {}
## When the last text in each lane started and how many wait there: "fighter:lane" -> (time, count)
var _lanes: Dictionary[String, Vector2] = {}
## Small hurt and healing of the ground, gathered into one number.
var _sums: Dictionary[String, float] = {}
var _rocks: Dictionary[int, Node3D] = {}
var _aim := MeshInstance3D.new()
## The bounces of a ray.
var _aim_ray: Array[MeshInstance3D] = []
var _me_ring: MeshInstance3D
var _rock_rings: Array[MeshInstance3D] = []
var _bushes: Array[Node3D] = []
var _time := 0.0


func _init(battle: BattleSim, player: BattleSim.Fighter) -> void:
	sim = battle
	me = player


func _ready() -> void:
	_light()
	_ground()
	for rock: BattleSim.Rock in sim.rocks:
		_rock(rock)
	for bush: Vector3 in sim.bushes:
		_bush(bush)
	for f: BattleSim.Fighter in sim.fighters:
		var body := HeroBody.new(f.hero)
		body.position = to_3d(f.at)
		body.rotation.y = -f.facing.angle()
		add_child(body)
		bodies.append(body)
		if f.hero.giant:
			var giant := HeroBody.new(f.hero, Color.WHITE, Color.WHITE, GIANT)
			giant.visible = false
			add_child(giant)
			_steam(giant, 0.5, 14, 0.5).emitting = false
			_others[f.id] = giant
	_me_ring = _mark(0.95, Color("#8fffd0"), 0)
	_me_ring.position.y = 0.04
	add_child(_me_ring)
	_aim.visible = false
	add_child(_aim)
	_flash.light_energy = 0.0
	_flash.omni_range = 14.0
	add_child(_flash)
	add_child(camera)
	camera.fov = 42.0
	camera.current = true
	_look_at = to_3d(me.at)
	Settings.events.graphics_changed.connect(_apply_quality)
	_apply_quality()
	_move_camera(1.0)


## The spot of the arena under a point of the screen.
func ground_at(point: Vector2) -> Vector2:
	var from := camera.project_ray_origin(point)
	var way := camera.project_ray_normal(point)
	if way.y > -0.01:
		return me.at
	var hit := from + way * (-from.y / way.y)
	return Vector2(hit.x, hit.z)


## `part` = how far between the last two steps of the fight we are. `real` = seconds that went by, when the fight
## stands still or goes slowly (delta); sparks and the camera go on.
func show_state(delta: float, part: float, real := delta) -> void:
	_real += real
	_time += delta
	for f: BattleSim.Fighter in sim.fighters:
		var body := bodies[f.id]
		var seen := sim.sees(me, f) or not f.alive() or sim.over
		body.visible = (seen or _glimpse.has(f.id)) and f.dive <= 0.0 and f.smoke <= 0.0
		body.position = to_3d(f.before.lerp(f.at, part))
		if delta > 0.0:
			body.animate(delta, f, (f.at - f.before) / BattleSim.STEP if picture <= 0.0 else Vector2.ZERO)
		elif _struck.has(f.id):
			body.quiver(_real, real, _struck[f.id] as Impact.Weight)
	if delta > 0.0 and not _fresh:
		_struck.clear()
	_fresh = false
	_me_ring.position = to_3d(me.before.lerp(me.at, part), 0.04)
	_me_ring.visible = me.alive()
	_mark_rocks()
	var hidden := sim.in_steam(me)
	for bush: Vector3 in sim.bushes:
		hidden = hidden or me.at.distance_to(Vector2(bush.x, bush.y)) < bush.z
	bodies[me.id].fade(0.45 if hidden or me.night_skill != null else 0.0)
	_show_night(me.night_skill != null, sim.in_night(me), real)
	_show_shots(delta, part)
	_show_zones()
	_show_pools()
	_show_marks()
	_show_parcels(sim.parcels, _time)
	_show_helpers(sim.helpers, sim, part, delta)
	_show_crystals(sim.crystals, _time, _is_mine, delta)
	_show_rays(sim.rays, _time, _is_mine)
	_show_bones(sim.bones, _is_mine)
	_show_rubies()
	_show_waves()
	for f: BattleSim.Fighter in sim.fighters:
		var oil := sim.fighters.any(func(o: BattleSim.Fighter) -> bool: return o.team != f.team and o.has(Passives.Kind.OIL))
		_show_run(f, bodies[f.id])
		_show_shade(f, bodies[f.id], delta)
		_show_cold(f, bodies[f.id])
		_show_cheer(f, bodies[f.id])
		_show_blind(f, bodies[f.id])
		_show_sand(f, bodies[f.id])
		_show_chain(f, bodies)
		_show_song_and_fear(f, bodies[f.id])
		_show_place(f)
		_show_moon(f, bodies[f.id], delta)
		_show_jump(f, bodies[f.id])
		_show_passives(f, bodies[f.id], oil, f.has(Passives.Kind.ROCK) and sim.near_rock(f))
	_flash.light_energy = maxf(0.0, _flash.light_energy - real * 30.0)
	_shake = maxf(0.0, _shake - real * 2.6)
	picture = maxf(0.0, picture - real)
	_move_camera(real)


func _is_mine(who: int) -> bool:
	return sim.fighters[who].team == me.team


func shake(amount: float) -> void:
	_shake = minf(1.0, maxf(_shake, amount))


## A blow landed: pushes the camera the way it went.
func kick(way: Vector2, weight: Impact.Weight) -> void:
	_kick_speed = to_3d(way) * [1.2, 3.0, 5.5, 9.0][weight]
	_punch = maxf(_punch, [0.0, 0.0, 1.6, 3.2][weight])


## The last blow is over: the camera turns to the winner, light goes up from those who lie.
func end_finale() -> void:
	finale = false
	for f: BattleSim.Fighter in sim.fighters:
		if not f.alive():
			_pillar(bodies[f.id].middle(), f.hero.color(), 0.7, 10.0, 1.3)


## The camera flies to the hero for the ultimate.
func start_picture(f: BattleSim.Fighter) -> void:
	picture = PICTURE_SECONDS
	_picture_of = f
	var color := f.hero.color()
	_pillar(to_3d(f.at), color, 1.2, 9.0, 1.2)
	_chunks(to_3d(f.at, 0.3), color, 40, 7.0, 1.2, 0.14)
	_flash_at(to_3d(f.at, 2.0), color, 9.0)


## The hero comes out of a pillar of lantern light.
func appear(f: BattleSim.Fighter) -> void:
	var body := bodies[f.id]
	body.scale = Vector3.ONE * 0.05
	var tween := create_tween()
	tween.tween_interval(0.35)
	tween.tween_property(body, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_pillar(to_3d(f.at), Color("#ffc65a"), 1.0, 8.0, 1.1)
	_chunks(to_3d(f.at, 0.5), f.hero.color(), 30, 6.0, 1.0, 0.12)


## Shows where a skill will land; null hides it.
## Shows which rocks would break and fly (Trick.SHATTER), when the skill is ready.
func _mark_rocks() -> void:
	var near: Array[BattleSim.Rock] = []
	for slot: int in [1, 2, 3, BattleSim.ROLE]:
		if me.skill(slot) and me.skill(slot).trick == Skill.Trick.SHATTER and sim.ready(me, slot) and me.alive():
			near = sim.near_rocks(me)
	while _rock_rings.size() < near.size():
		var ring := _mark(1.0, Color("#ffc63c"), 0)
		(ring.material_override as ShaderMaterial).set_shader_parameter("body", 0.0)
		add_child(ring)
		_rock_rings.append(ring)
	for i: int in _rock_rings.size():
		_rock_rings[i].visible = i < near.size()
		if i < near.size():
			_rock_rings[i].position = to_3d(near[i].at, 0.05)
			_rock_rings[i].scale = Vector3.ONE * (near[i].radius + 0.35 + sin(_time * 4.0) * 0.06)


func show_aim(skill: Skill, aim: Vector2) -> void:
	_aim.visible = skill != null and skill.kind != Skill.Kind.BEAM
	_aim_beam(skill, aim)
	if skill == null or skill.kind == Skill.Kind.BEAM:
		return
	var look := _aim.material_override as ShaderMaterial
	if look == null:
		look = _mark_look(Color("#9fe8ff"), 0)
		_aim.material_override = look
	var quad := _aim.mesh as PlaneMesh
	if quad == null:
		quad = PlaneMesh.new()
		_aim.mesh = quad
	var way := aim.normalized()
	var at := me.at
	look.set_shader_parameter("shape", 0)
	quad.size = Vector2.ONE * skill.radius * 2.0
	match skill.kind:
		Skill.Kind.BLINK when skill.trick == Skill.Trick.SWAP:
			at = me.shade
		Skill.Kind.BLINK when skill.trick == Skill.Trick.CLAWS and sim.nearest_seen(me) and sim.nearest_seen(me).at.distance_to(me.at) < skill.reach + 1.5:
			var foe := sim.nearest_seen(me)
			at = foe.at - foe.facing * BattleSim.BODY * 2.0 if absf(aim.angle_to(foe.at - me.at)) < 1.2 else me.at + aim.limit_length(skill.reach)
		Skill.Kind.BLINK:
			at += aim.limit_length(skill.reach)
			var foe := sim.nearest_seen(me)
			if skill.trick == Skill.Trick.BEHIND and foe and foe.at.distance_to(me.at) < skill.reach + 1.5:
				at = foe.at + (foe.at - me.at).normalized() * BattleSim.BODY * 2.0
		Skill.Kind.LINE when skill.across:
			look.set_shader_parameter("shape", 2)
			quad.size = Vector2(skill.radius * 2.0, skill.rock_radius * 1.75 * skill.count)
			at += way * clampf(aim.length(), 2.0, skill.reach)
		Skill.Kind.SHOT when skill.trick == Skill.Trick.SWARM:
			quad.size = Vector2.ONE * skill.reach * 2.0
		Skill.Kind.BLAST when skill.trick == Skill.Trick.VERNISSAGE:
			look.set_shader_parameter("shape", 2)
			quad.size = Vector2(skill.radius * 5.8, BattleSim.BAND * 2.0)
			at += aim.limit_length(skill.reach)
		Skill.Kind.BLAST, Skill.Kind.RAIN:
			quad.size = Vector2.ONE * (skill.radius + skill.spread) * 2.0 if skill.kind == Skill.Kind.RAIN else quad.size
			at += aim.limit_length(skill.reach)
		Skill.Kind.SLASH:
			look.set_shader_parameter("shape", 1)
			look.set_shader_parameter("half_angle", deg_to_rad(skill.spread * 0.5))
			quad.size = Vector2.ONE * skill.reach * 2.0
		Skill.Kind.SHOT when skill.trick == Skill.Trick.BATS:  # where the two arcs meet
			quad.size = Vector2.ONE * 2.6
			at += way * clampf(aim.length(), 3.0, skill.reach)
		Skill.Kind.SHOT when skill.count > 1:
			look.set_shader_parameter("shape", 1)
			look.set_shader_parameter("half_angle", deg_to_rad(skill.spread * 0.5) + 0.06)
			quad.size = Vector2.ONE * (clampf(aim.length(), 2.5, skill.reach) + 0.6 if skill.trick == Skill.Trick.STICK else skill.reach) * 2.0
		Skill.Kind.SHOT, Skill.Kind.LINE, Skill.Kind.RUSH:
			look.set_shader_parameter("shape", 2)
			var long := sim.line_reach(me, skill) if skill.kind == Skill.Kind.LINE else skill.reach
			quad.size = Vector2(long, skill.radius * 2.0)
			at += way * long * 0.5
	_aim.position = to_3d(at, 0.06)
	_aim.rotation.y = -way.angle()


func _aim_beam(skill: Skill, aim: Vector2) -> void:
	var path := PackedVector2Array()
	if skill and skill.kind == Skill.Kind.BEAM:
		path = sim.express_path(me, aim.normalized(), skill.reach) if skill.trick == Skill.Trick.EXPRESS else sim.beam_path(me.at, aim.normalized(), skill.reach, skill.count)
	while _aim_ray.size() < path.size() - 1:
		_aim_ray.append(_put(HeroBody._box(1.0, 0.02, 0.35), _veil(Color("#9fe8ff"), 1.3, 0.55), Vector3.ZERO))
	for i: int in _aim_ray.size():
		_aim_ray[i].visible = i < path.size() - 1
		if _aim_ray[i].visible:
			_aim_ray[i].position = to_3d((path[i] + path[i + 1]) * 0.5, 0.08)
			_aim_ray[i].rotation.y = -(path[i + 1] - path[i]).angle()
			_aim_ray[i].scale.x = maxf(0.01, path[i].distance_to(path[i + 1]))


func handle(event: Dictionary) -> void:
	match event["what"]:
		"cast":
			var f := sim.fighters[event["who"]]
			if event["slot"] == 4:
				start_picture(f)
		"release":
			_released(sim.fighters[event["who"]], event["skill"], event["way"])
		"heal":
			var f := sim.fighters[event["who"]]
			if event["amount"] >= 15.0 and bodies[f.id].visible:
				_number(f, "+%d" % roundi(event["amount"]), 54, Color("#7dff9a"), Lane.HEAL)
				_ring(to_3d(f.at, 0.15), Color("#7dff9a"), 1.5, 0.4)
		"dodge":
			_bits(Elements.Kind.NONE, to_3d(sim.fighters[event["who"]].at, 0.2), 8, 3.0, 0.4, 0.16)
		"hurt":
			_hurt(event)
		"shot_end" when not event["gift"]:
			var skill: Skill = event["skill"]
			_bits(skill.element, to_3d(event["at"], 0.9), 12 if event["hit"] else 5, 5.0, 0.45, 0.12 + skill.radius * 0.1)
			if skill.trick == Skill.Trick.GROW:
				_rubble(to_3d(event["at"], 0.8), 24, 8.0, 0.8, 0.34)
			elif skill.trick == Skill.Trick.CARRY:  # the wave falls apart
				_bits(WATER, to_3d(event["at"], 0.8), 34, 7.0, 0.7, 0.13)
				_wall(to_3d(event["at"], 0.05), Elements.COLORS[WATER], 0.6, 2.2, 0.7, 0.4, 0.5)
			elif skill.trick == Skill.Trick.HOOK and not event["hit"]:
				add_child(Rope.new(bodies[event["by"]], null, to_3d(event["at"], 0.9), 0.3))
			if event["hit"]:
				_ring(to_3d(event["at"], 0.9), Elements.COLORS[skill.element], 0.5 + skill.radius, 0.2)
		"blast":
			var own := _own_blast(event)
			if own >= 0.0:
				shake(own)
			elif event["half"]:
				shake(_half_blast(event["at"], event["radius"], event["half"], event["night"]))
			elif event["night"]:
				shake(_night_falls(event["at"], event["radius"]))
			else:
				shake(_blast(event["skill"], event["at"], event["radius"], event["inner"]))
		"beam":
			if event.get("side", false):
				_side_turn += 1
				_side_ray(event["path"], _side_turn)
			else:
				_beam(event["path"], event["skill"])
		"split":
			_split_light(event["at"], event["ways"])
		"gem_gone":
			_gem_gone(event["at"])
		"shatter":
			_gem_shatters(event["at"], event["giant"], event["radius"])
			shake(1.0 if event["giant"] else 0.2)
		"blink":
			_blinked(event)
		"smoke":
			_vanishes(event["at"])
		"seen":
			if bodies[event["who"]].visible:
				_number(sim.fighters[event["who"]], Lang.t("Widzę Cię!"), 46, COLD, Lane.WORDS)
		"night":
			_vanishes(sim.fighters[event["who"]].at)
		"eyes":
			_eyes(event["at"], event["way"], BattleSim.NIGHT_WARNS)
		"leap":
			_raven(event["from"], event["to"])
			_glimpse[event["who"]] = 0.22
			bodies[event["who"]].strike(0.25, 0.4)
		"dawn":
			_dawn(event["at"])
		"scared":
			var f := sim.fighters[event["who"]]
			if bodies[f.id].visible:
				_number(f, Lang.t("Strach!"), 60, NIGHT.lightened(0.35), Lane.WORDS)
			_wisps(bodies[event["by"]], bodies[f.id], NIGHT, 7)
			_wall(to_3d(f.at, 0.1), NIGHT, 0.4, 2.2, 1.8, 0.4, 0.5)
			_flare(to_3d(f.at, 1.6), COLD, 2.2, 0.35, 8)
			shake(0.35)
		"role" when event["skill"] != null:
			var f := sim.fighters[event["who"]]
			if bodies[f.id].visible:
				_role_taken(event, bodies[f.id])
				_number(f, Lang.t("Rola: %s") % (event["skill"] as Skill).title, 42, SILVER, Lane.WORDS)
		"role":
			_role_played(sim.fighters[event["who"]])
		"double":
			_double_appears(event["at"], event["way"])
		"double_strikes":
			_double_strikes(event)
		"double_hit":
			_double_hit(event)
		"double_breaks":
			_double_breaks(event)
			shake(0.35)
		"mirrors":
			_ring(to_3d(event["at"], 0.1), SILVER, BattleSim.MIRRORS_FAR, 0.5)
			shake(0.3)
		"ruby":
			_chunks(to_3d(event["from"], 1.1), RUBY, 8, 4.0, 0.4, 0.12, Vector3.ZERO, Bits.Kind.SLIVER)
		"ruby_taken":
			_ruby_taken(event["at"], bodies[event["who"]])
		"ruby_lost":
			_ruby_lost(event["at"])
		"jump_off":
			_jumps_off(sim.fighters[event["who"]].at)
		"caught":
			_caught(event["at"])
			shake(0.3)
		"wave":
			_bits(WATER, to_3d(sim.fighters[event["who"]].at, 0.3), 14, 6.0, 0.5, 0.11)
		"mirror_plays":
			_mirror_plays(event)
		"note_breaks":
			_flare(to_3d(event["at"], 1.5), SONG, 1.6, 0.25, 6)
			_bits(WATER, to_3d(event["at"], 1.2), 12, 5.0, 0.5, 0.12)
			_number(sim.fighters[event["who"]], Lang.t("Fałsz!"), 50, SONG, Lane.WORDS)
		"deflect":
			_flare(to_3d(event["at"], 0.9), Elements.COLORS[AIR], 1.5, 0.3)
			_wall(to_3d(event["at"], 0.3), Elements.COLORS[AIR], 0.3, 1.1, 1.0, 0.25, 0.3)
		"echo":
			_ring(to_3d(sim.fighters[event["who"]].at, 0.5), Color("#e8e2ff"), 1.8, 0.3)
		"launch":
			_ring(to_3d(event["at"], 0.9), Elements.COLORS[(event["skill"] as Skill).element], 0.6, 0.15)
		"slam":
			var at: Vector2 = event["at"]
			var way: Vector2 = event["way"]
			_flare(to_3d(at + way * 0.6, 1.2), Color("#fff0c0"), 2.2, 0.35, 8)
			_rubble(to_3d(at + way * 0.7, 0.7), 18, 7.0, 0.6, 0.24, to_3d(-way))
			shake(0.45)
		"star":
			_flare(to_3d(event["at"], 1.3), GOLD, 4.2, 0.55, 6)
			_bits(LIGHT, to_3d(event["at"], 1.2), 16, 9.0, 0.6, 0.24)
			_ring(to_3d(event["at"], 0.3), Elements.COLORS[LIGHT], 2.0, 0.35)
			shake(0.25)
		"cheer" when event["count"] > 0:
			if bodies[event["who"]].visible:
				_number(sim.fighters[event["who"]], "%d!" % event["count"], 48, SUN, Lane.WORDS)
		"sunburst":
			_sunburst(event["at"], event["radius"])
			_number(sim.fighters[event["who"]], Lang.t(Passives.TITLES[Passives.Kind.CHEER]), 62, SUN, Lane.WORDS)
			shake(0.6)
		"answer":
			bodies[event["who"]].strike(0.3, 0.5)
			_flare(to_3d(sim.fighters[event["who"]].at + event["way"] * 0.9, 1.1), SUN, 1.4 + 2.2 * float(event["part"]), 0.3, 10)
			shake(0.15 + 0.5 * float(event["part"]))
		"dive":
			_dived(event)
		"surface":
			bodies[event["who"]].strike(0.4, 0.2)
		"tied":
			_ring(to_3d(sim.fighters[event["who"]].at, 0.2), PLUM, 1.6, 0.35)
		"untied":
			_chain_ends(to_3d(sim.fighters[event["who"]].at), to_3d(sim.fighters[event["by"]].at), event["broken"])
		"bones_called":
			_ring(to_3d(sim.fighters[event["who"]].at, 0.4), PLUM, 2.0, 0.35)
		"finale":
			_wall(to_3d(event["at"], 0.1), Elements.COLORS[AIR], 1.0, float(event["radius"]) * 1.7, 2.6, 0.5, 0.4)
			_ring(to_3d(event["at"], 0.3), Color.WHITE, float(event["radius"]) * 1.5, 0.4)
			shake(0.8)
		"snap":
			_wall(to_3d(event["at"], 0.1), Elements.COLORS[DARK], float(event["radius"]), 0.6, 1.8, 0.35, 0.4)
		"current":
			_bolt(to_3d(event["from"], 0.4), to_3d(event["to"], 1.0), 0.42, 0.3)
			_flare(to_3d(event["from"], 0.4), BOLT, 1.2, 0.25, 6)
		"stolen":
			var o := sim.fighters[event["who"]]
			if bodies[o.id].visible:
				_number(o, Lang.t("−1 s"), 46, Color("#c89aff"), Lane.WORDS)
				_wisps(bodies[o.id], bodies[event["by"]], Color("#ffd768"), 2)
		"wind":
			_ring(to_3d(sim.fighters[event["who"]].at, 0.2), Elements.COLORS[AIR], 1.5, 0.35)
			_bits(AIR, to_3d(sim.fighters[event["who"]].at, 0.3), 8, 4.0, 0.4, 0.15)
		"spill":
			_bits(WATER, to_3d(sim.fighters[event["who"]].at, 1.4), 12, 4.0, 0.6, 0.1)
		"rise":
			var f := sim.fighters[event["who"]]
			_rose(bodies[f.id])
			_number(f, Lang.t("Jeszcze nie popiół!"), 58, EMBER, Lane.WORDS)
			shake(0.6)
		"boil":
			_change(event["who"])
			_boiled(bodies[event["who"]])
			shake(0.7)
		"cool":
			_cooled(bodies[event["who"]])
			_change(event["who"])
		"ice_breaks":
			_ice_breaks(bodies[event["who"]], event["amount"])
			shake(0.3)
		"thaw":
			var f := sim.fighters[event["who"]]
			if bodies[f.id].visible:
				_thawed(bodies[f.id])
				_number(f, str(roundi(event["amount"])), 52, Color("#7fc8ff"), Lane.HURT)
		"rock_up":
			var rock: BattleSim.Rock = event["rock"]
			_rock(rock)
			var node := _rocks[rock.id]
			node.position.y = -2.6
			create_tween().tween_property(node, "position:y", 0.0, 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		"shade":
			_shade_strikes(event)
		"rooted":
			_hold(bodies[event["who"]], sim.fighters[event["who"]].root)
		"rammed":
			_rammed(sim.fighters[event["who"]], bodies[event["by"]])
		"spark":
			_flare(to_3d(event["at"], 1.5), EMBER, 1.1, 0.2, 6)
		"shut":
			_ring(to_3d(event["at"], 0.2), EMBER, event["radius"], 0.3)
			shake(0.3)
		"helper_end":
			_helper_gone(event["at"], event["skill"])
		"gift":
			_number(sim.fighters[event["who"]], Lang.t(event["text"]), 50, Color("#ffe39a"), Lane.WORDS)
			_gift(bodies[event["who"]], event["text"])
		"again":
			if event["who"] == me.id:
				_number(me, Lang.t("Jeszcze raz!"), 50, Elements.COLORS[AIR], Lane.WORDS)
		"seep":
			_gather(event, "-", Elements.COLORS[(event["skill"] as Skill).element].lightened(0.2))
		"warm":
			_gather(event, "+", Color("#7dff9a"))
		"shell_end":
			burst_shell(to_3d(event["at"], 0.5))
		"rock":
			_broken(event)
		"down":
			var f := sim.fighters[event["who"]]
			bodies[f.id].fall()
			_struck[f.id] = Impact.Weight.HUGE
			_fresh = true
			_chunks(to_3d(f.at, 1.0), f.hero.color(), 40, 6.0, 1.6, 0.16)
			shake(0.7)


## The giant comes out of the kettle, or goes back.
func _change(who: int) -> void:
	var now := _others[who]
	var old := bodies[who]
	_others[who] = old
	bodies[who] = now
	now.position = old.position
	now.rotation = old.rotation
	now.visible = old.visible
	old.visible = false
	for look: HeroBody in [now, old]:
		for steam: Node in look.find_children("*", "CPUParticles3D", false, false):
			(steam as CPUParticles3D).emitting = look == now
	now.scale = Vector3.ONE * 0.4
	now.create_tween().tween_property(now, "scale", Vector3.ONE, 0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)


func _released(f: BattleSim.Fighter, skill: Skill, way: Vector2) -> void:
	var body := bodies[f.id]
	var color := Elements.COLORS[skill.element]
	if skill.tint >= 0:  # Passives.COLOURS: this one was green, blue or violet
		color = Passives.TINTS[skill.tint]
		_ring(to_3d(f.at, 0.15), color, 1.9, 0.4)
		_tinted(to_3d(f.at, 1.2), color, 12, 4.5, 0.5, 0.18)
	match skill.kind:
		Skill.Kind.NOVA: body.strike(0.4, 0.0)
		Skill.Kind.SLASH: body.strike(0.22, 0.45)
		Skill.Kind.SHOT, Skill.Kind.BEAM: body.strike(0.22, -0.14)
		_: body.strike(0.22)
	var hand := to_3d(f.at + way * 0.7, 1.0)
	match skill.kind:
		Skill.Kind.SLASH:
			_slash(f.at, skill, way)
		Skill.Kind.RUSH:
			_ring(to_3d(f.at, 0.2), color, 1.6, 0.3)
			var run := skill.reach / skill.speed
			if skill.element == AIR:  # a blade of wind runs before the hero
				_ribbon(body, color, 1.5, 0.22, run, Vector3.UP * 0.8)
				_bow(body, way, color, 1.5, run)
				_trail(body, TINTS[AIR], run, 0.7, Bits.Kind.SLIVER)
			elif skill.trick == Skill.Trick.FURROW:
				_plough(body, way, run)
			elif skill.element == Elements.Kind.NONE:  # a cloud of dust and a dull wall of air
				_trail(body, DUST, run + 0.05, 1.7, Bits.Kind.DUST, 40)
				_bow(body, way, Color("#f4e6c8"), 1.25, run)
				_rubble(to_3d(f.at, 0.2), 10, 5.0, 0.5, 0.2, to_3d(-way))
			else:
				_ribbon(body, color, 1.3, 0.25, run, Vector3.UP * 0.8)
				_trail(body, TINTS[skill.element], run, 1.0, BITS[skill.element])
		Skill.Kind.SHIELD:
			_ring(to_3d(f.at, 0.6), color, 2.0, 0.35)
			if skill.element == EARTH:
				_rubble(to_3d(f.at, 0.2), 16, 5.0, 0.5, 0.26)
			elif skill.element == WATER:
				_bits(WATER, to_3d(f.at, 0.3), 14, 5.0, 0.6, 0.1)
			else:
				_drink(body)
		Skill.Kind.STORM:
			shake(0.4)
		Skill.Kind.SHOT when not skill.card.is_empty():  # cards open with more than a basic attack
			_ring(hand, color, 0.9 + skill.radius, 0.2)
			_bits(skill.element, hand, 8, 5.0, 0.35, 0.14, to_3d(way))
			if skill.trick == Skill.Trick.REPEAT:  # the sound comes back after a while
				for i: int in 3:
					var tween := create_tween()
					tween.tween_interval(0.12 + i * 0.14)
					tween.tween_callback(func() -> void: _ring(body.position + Vector3.UP * 0.12, Color("#fff0cc"), 1.1 + i * 0.35, 0.3))


## The curved front of somebody who runs.
func _bow(body: Node3D, way: Vector2, color: Color, size: float, seconds: float) -> void:
	var moon := _put(Shapes.moon(1.25), _veil(color, 1.1, 0.9), Vector3.ZERO)
	moon.rotation.y = -way.angle()
	moon.scale = Vector3.ONE * size
	var tween := create_tween()
	tween.tween_method(func(part: float) -> void:
		moon.position = body.position + to_3d(way * 0.35, 0.8)
		(moon.material_override as StandardMaterial3D).albedo_color.a = 0.9 * minf(1.0, (1.0 - part) * 3.0), 0.0, 1.0, seconds + 0.12)
	tween.tween_callback(moon.queue_free)


## Claws, a gust or a stone fist.
func _slash(from: Vector2, skill: Skill, way: Vector2) -> void:
	var color := Elements.COLORS[skill.element]
	var middle := from + way * skill.reach * 0.5
	if skill.trick == Skill.Trick.DEFLECT:
		for i: int in 3:  # moons of wind that run ahead
			var moon := _put(Shapes.moon(), _veil(color if i else color.lightened(0.5), 1.15, 0.9), to_3d(from + way * 0.4, 0.5 + i * 0.35))
			moon.rotation.y = -way.angle()
			moon.scale = Vector3.ONE * 0.7
			var tween := create_tween().set_parallel()
			tween.tween_property(moon, "position", to_3d(from + way * (skill.reach - 2.6 + i * 0.5), 0.5 + i * 0.35), 0.28).set_ease(Tween.EASE_OUT).set_delay(i * 0.03)
			tween.tween_property(moon, "scale", Vector3.ONE * (2.9 - i * 0.3), 0.28).set_ease(Tween.EASE_OUT).set_delay(i * 0.03)
			tween.tween_property(moon.material_override, "albedo_color:a", 0.0, 0.16).set_delay(0.18)
			tween.chain().tween_callback(moon.queue_free)
		_bits(AIR, to_3d(from + way, 0.5), 22, 13.0, 0.45, 0.16, to_3d(way) * 2.0)
		return
	if skill.trick == Skill.Trick.THIEF:
		for i: int in 3:  # three long scratches
			_cut(to_3d(middle + way * (0.95 - i * 0.62), 1.0 + i * 0.05), way.angle() + 0.35, 1.9 - absf(i - 1) * 0.25, Color("#a04cff"), Color("#12031f"), 0.42)
		_bits(DARK, to_3d(middle, 0.8), 10, 5.0, 0.5, 0.22, to_3d(way))
		return
	var moon := _put(Shapes.moon(deg_to_rad(skill.spread * 0.45)), _veil(color, 1.15, 0.6), to_3d(from, 0.8))
	moon.scale = Vector3.ONE * (skill.reach + 0.3)
	moon.rotation.y = -way.angle() + 0.7
	var tween := create_tween().set_parallel()
	tween.tween_property(moon, "rotation:y", -way.angle() - 0.7, 0.18)
	tween.tween_property(moon.material_override, "albedo_color:a", 0.0, 0.2).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(moon.queue_free)
	if skill.element == EARTH:
		_rubble(to_3d(from + way * skill.reach * 0.6, 0.8), 8, 5.0, 0.35, 0.16, to_3d(way))
	else:
		_bits(skill.element, to_3d(from + way * skill.reach * 0.6, 0.8), 8, 5.0, 0.35, 0.15, to_3d(way))


func _blinked(event: Dictionary) -> void:
	var skill: Skill = event["skill"]
	var from: Vector2 = event["from"]
	var to: Vector2 = event["to"]
	if skill.trick == Skill.Trick.SWAP:
		_swapped(from, to)
	elif skill.element == DARK:
		_steps(from, to)
		_puff(to_3d(from), Color("#1d0c35"), 1.2)
		_puff(to_3d(to), Color("#2c1050"), 1.1)
	else:
		var last := from  # lightning
		for i: int in 5:
			var next := from.lerp(to, (i + 1) / 5.0) + (to - from).normalized().orthogonal() * (_dice.randf_range(0.35, 0.7) * (1 if i % 2 else -1) if i < 4 else 0.0)
			_streak(to_3d(last, 1.0), to_3d(next, 1.0), GOLD, 0.5, 0.42)
			last = next


func _gather(event: Dictionary, sign_of: String, color: Color) -> void:
	var f := sim.fighters[event["who"]]
	var key := "%s%d" % [sign_of, f.id]
	_sums[key] = _sums.get(key, 0.0) + float(event["amount"])
	if _sums[key] >= 18.0 and bodies[f.id].visible:
		_number(f, ("+%d" if sign_of == "+" else "%d") % roundi(_sums[key]), 42, color, Lane.HEAL if sign_of == "+" else Lane.TICK)
		_sums[key] = 0.0


func _hurt(event: Dictionary) -> void:
	var o := sim.fighters[event["who"]]
	var skill: Skill = event["skill"]
	var amount: float = event["amount"]
	var body := bodies[o.id]
	if not sim.sees(me, o) and o.alive():  # not body.visible: that was before the blow
		return
	var weight := Impact.weight(amount)
	var blocked: bool = event["shield"]
	body.flash([0.45, 0.65, 0.85, 1.0][weight] if not blocked else 0.3)
	body.take(event["way"], weight, blocked)
	if not _fresh:
		_struck.clear()
	_struck[o.id] = weight
	_fresh = true
	kick(event["way"], Impact.Weight.LIGHT if blocked else weight)
	var by := bodies[event["by"]]
	match skill.trick:
		Skill.Trick.HOOK:
			add_child(Rope.new(by, body, Vector3.ZERO, 0.5, 0.9))
			_trail(body, TINTS[WATER], 0.45, 0.8, Bits.Kind.DROP)
		Skill.Trick.THIEF:
			_wisps(body, by, Color("#9a48ff"), 5)
		Skill.Trick.SUCTION:
			_wisps(body, by, Color("#9a48ff"), 9)
		Skill.Trick.ANSWER:  # the pearl jumps off
			_flare(to_3d(o.at, 1.1), Color("#fff0fa"), 1.6, 0.3, 6)
			var pearl := _put(HeroBody._ball(0.36, 16), _glow(Color("#fffaf2"), 1.1), to_3d(o.at, 1.2))
			_ribbon(pearl, Color("#e8f8ff"), 0.6, 0.2)
			var out := to_3d((event["way"] as Vector2).rotated(1.9) * 1.7)
			var bounce := create_tween()
			bounce.tween_method(func(part: float) -> void:
				pearl.position = to_3d(o.at, 1.2) + out * part + Vector3.UP * (2.6 * part - 3.4 * part * part)
				pearl.scale = Vector3.ONE * minf(1.0, 4.0 * (1.0 - part) + 0.02), 0.0, 1.0, 0.45)
			bounce.tween_callback(pearl.queue_free)
		Skill.Trick.AGAIN:
			_cut(to_3d(o.at, 1.3), (event["way"] as Vector2).angle() + 0.9, 1.5, Color("#9affe6"), Color("#f2fffb"), 0.35)
		Skill.Trick.CARRY:
			if skill.element == Elements.Kind.NONE:  # the blow: dust bursts out, heels plough the ground
				_puff(to_3d(o.at, 0.5), DUST, 1.5)
				_flare(to_3d(o.at, 1.1), Color("#fff0c8"), 1.9, 0.25, 8)
				_rubble(to_3d(o.at, 0.3), 14, 7.0, 0.5, 0.22, to_3d(event["way"]))
				for side: float in [-0.28, 0.28]:
					_ribbon(body, Color("#3a2c34"), 0.34, 1.0, 0.5, to_3d((event["way"] as Vector2).orthogonal() * side, 0.04))
			_trail(body, DUST if skill.element == Elements.Kind.NONE else TINTS[WATER], 0.4, 1.0, BITS[skill.element], 18)
	var way: Vector2 = event["way"]
	if skill.tint >= 0:
		_tinted(to_3d(o.at, 1.1), Passives.TINTS[skill.tint], 10, 6.0, 0.5, 0.2)
	_bits(skill.element, to_3d(o.at, 1.0), clampi(int(amount / 10.0), 5, 32), 4.0 + amount * 0.012, 0.45, 0.13, to_3d(way) * 0.8)
	if weight == Impact.Weight.LIGHT and not blocked:
		_flare(to_3d(o.at - way * 0.5, 1.1), Elements.COLORS[skill.element].lightened(0.3) if skill.element else Color("#fff0c8"), 1.3, 0.2, 5)
	if weight > Impact.Weight.LIGHT:
		shake([0.0, 0.28, 0.5, 0.85][weight] * (0.5 if blocked else 1.0))
		if not blocked:  # the spot where it landed, seen while the fight stands still
			var spot := to_3d(o.at - way * 0.45, 1.15)
			_flare(spot, Elements.COLORS[skill.element] if skill.element else Color("#fff0c8"), [0.0, 1.5, 2.2, 3.1][weight], 0.2 + 0.05 * weight, 5 + weight * 2)
			if weight >= Impact.Weight.HEAVY:
				_trail(body, DUST, 0.3, 1.1, Bits.Kind.DUST, 16)
	var factor: float = event["factor"]
	if event["shield"]:
		_number(o, Lang.t("BLOK"), 50, Color.WHITE, Lane.WORDS)
		return
	# quick hits add up in one number, instead of a pile of them
	var last: Dictionary = _hits.get(o.id, {})
	if last and sim.time - float(last["at"]) < 0.4 and is_instance_valid(last["words"]):
		amount += float(last["sum"])
		(last["words"] as Label3D).queue_free()
		_lanes.erase("%d:%d" % [o.id, Lane.HURT])
	var words := _number(o, str(roundi(amount)), clampi(int(44.0 + amount * 0.14), 44, 110),
		Color("#ffd060") if factor > 1.01 else (Color("#a8a4c0") if factor < 0.99 else Color.WHITE), Lane.HURT,
		(-signf(way.x) if skill.trick != Skill.Trick.CARRY else signf(way.x)) if skill.kind == Skill.Kind.RUSH and absf(way.x) > 0.2 else 0.0)  # a runner ends up behind them
	_hits[o.id] = {"at": sim.time, "sum": amount, "words": words}


## Hurt goes up beside a fighter, on the side away from the other one, healing higher there, words above the bar:
## they never cover each other. They move with the fighter.
func _number(o: BattleSim.Fighter, text: String, big: int, color: Color, lane: Lane, side := 0.0) -> Label3D:
	var key := "%d:%d" % [o.id, lane]
	var before: Vector2 = _lanes.get(key, Vector2(-9, 0))
	var line := before.y + 1.0 if _time - before.x < 0.5 else 0.0
	_lanes[key] = Vector2(_time, line)
	var words := Label3D.new()
	words.text = text
	words.font = UiTheme.TITLE_FONT
	words.font_size = big
	words.pixel_size = 0.011
	words.outline_size = 16
	words.outline_modulate = Color("#14132b")
	words.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	words.no_depth_test = true
	words.render_priority = 5
	words.outline_render_priority = 4
	words.modulate = color
	var tall := bodies[o.id].tall
	words.position = to_3d(o.at, tall + 0.95 if lane == Lane.WORDS else tall * (0.1 if lane == Lane.TICK else 0.55))
	words.position.y += line * 0.62
	if lane != Lane.WORDS:
		var free := side == 0.0
		side = 1.0 if free else side
		for other: BattleSim.Fighter in sim.fighters:
			if free and other.team != o.team and other.alive() and other.at.x > o.at.x:
				side = -1.0
		words.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if side > 0.0 else HORIZONTAL_ALIGNMENT_RIGHT
		words.position.x += side
		words.position.y += 0.85 if lane == Lane.HEAL else (-0.75 if lane == Lane.TICK else 0.0)
	add_child(words)
	var beside := words.position.x - o.at.x
	var behind := words.position.z - o.at.y
	var tween := words.create_tween().set_parallel()
	tween.tween_property(words, "position:y", words.position.y + (0.5 if lane == Lane.WORDS else 1.1), 0.7).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(words, "modulate:a", 0.0, 0.3).set_delay(0.45)
	tween.tween_property(words, "outline_modulate:a", 0.0, 0.3).set_delay(0.45)
	tween.tween_method(func(_part: float) -> void:
		words.position.x = bodies[o.id].position.x + beside
		words.position.z = bodies[o.id].position.z + behind, 0.0, 1.0, 0.75)
	tween.chain().tween_callback(words.queue_free)
	return words


func _show_shots(delta: float, part: float) -> void:
	var here: Dictionary[int, bool] = {}
	for shot: BattleSim.Shot in sim.shots:
		here[shot.id] = true
		if not _shots.has(shot.id):
			_shots[shot.id] = _splinter_shot(shot) if shot.skill.card.is_empty() and shot.skill != BattleSim._shard and sim.fighters[shot.by].has(Passives.Kind.SPLIT) else _shot_body(shot)
			if shot.skill.trick == Skill.Trick.HOOK and shot.gift <= 0.0:
				add_child(Rope.new(bodies[shot.by], _shots[shot.id], Vector3.ZERO, INF))
		var node := _shots[shot.id]
		node.position = to_3d(shot.before.lerp(shot.at, part), 0.9)
		_freeze_shot(node, shot.frozen > 0.0)
		_move_shot(node, shot, delta if shot.frozen <= 0.0 else 0.0)
	for id: int in _shots.keys():
		if not here.has(id):
			_shots[id].queue_free()
			_shots.erase(id)


func _show_zones() -> void:
	var here: Dictionary[int, bool] = {}
	for zone: BattleSim.Zone in sim.zones:
		here[zone.id] = true
		var mine := sim.fighters[zone.by].team == me.team
		if _zones.has(zone.id) and zone.armed <= 0.0 and _zones[zone.id].has_meta("trap"):  # the trap snaps
			_zones[zone.id].queue_free()
			_zones.erase(zone.id)
		if not _zones.has(zone.id):
			_zones[zone.id] = _zone_body(zone, mine)
		var node := _zones[zone.id]
		node.position = to_3d(zone.at, 0.07)
		(node.material_override as ShaderMaterial).set_shader_parameter("fill", 1.0 - zone.wait / zone.total if zone.total > 0.0 else 1.0)
		if zone.half:  # the half that comes next is the bright one
			var next := not sim.zones.any(func(z: BattleSim.Zone) -> bool: return z.by == zone.by and z.skill == zone.skill and z.wait < zone.wait)
			node.visible = next or zone.night
			(node.material_override as ShaderMaterial).set_shader_parameter("strength", 1.0 if next else 0.25)
		_tend_mark(node, zone)
		if zone.wide > 0.0:
			node.scale = Vector3.ONE * zone.radius / zone.wide
		if zone.skill.trick == Skill.Trick.WAVES:  # the ring that comes next is the bright one
			(node.material_override as ShaderMaterial).set_shader_parameter("strength", 1.0 if zone.wait < 0.3 or zone.inner <= 0.0 else 0.3)
		elif zone.skill.trick == Skill.Trick.CHASE and mine:
			node.visible = zone.wait < 0.34
	for id: int in _zones.keys():
		if not here.has(id):
			_zones[id].queue_free()
			_zones.erase(id)


## The warning on the ground, and what stands or falls there.
func _zone_body(zone: BattleSim.Zone, mine: bool) -> MeshInstance3D:
	if zone.armed > 0.0:
		var trap := _ground_mark(zone.radius * 0.8, 4, Color("#c58aff") if mine else ENEMY)
		trap.set_meta("trap", true)
		add_child(trap)
		return trap
	var own := _own_mark(zone, mine)
	if own:
		return own
	if zone.half:
		var side := _mark(zone.radius, (Color("#a24dff") if zone.night else GOLD) if mine else (Color("#c03cff") if zone.night else ENEMY), 1)
		(side.material_override as ShaderMaterial).set_shader_parameter("half_angle", PI * 0.5)
		(side.material_override as ShaderMaterial).set_shader_parameter("body", 0.6 if mine else 1.0)
		side.rotation.y = -zone.half.angle()
		add_child(side)
		if not zone.night and not sim.zones.any(func(z: BattleSim.Zone) -> bool: return z.by == zone.by and z.skill == zone.skill and z.wait < zone.wait):
			_sky_umbrella(zone)
		return side
	if zone.night:
		var dark := _mark(zone.radius, Color("#a24dff") if mine else Color("#c03cff"), 0)
		add_child(dark)
		return dark
	var mark := _mark(zone.radius, (Elements.COLORS[zone.skill.element].lightened(0.15) if zone.skill.element else Color("#ffd88a")) if mine else ENEMY, 0)
	(mark.material_override as ShaderMaterial).set_shader_parameter("rim", (0.11 if mine else 0.2) / maxf(1.0, zone.radius))
	# own circles are only an edge in the colour of the element; the full red ones are to run away from
	(mark.material_override as ShaderMaterial).set_shader_parameter("body", (0.0 if zone.lasts > 0.0 or zone.skill.trick == Skill.Trick.CHASE else 0.4) if mine else (0.6 if zone.lasts > 0.0 else 1.0))
	(mark.material_override as ShaderMaterial).set_shader_parameter("hole", zone.inner / zone.radius)
	add_child(mark)
	if zone.lasts > 0.0:
		_storm(mark, zone.radius)
	elif zone.skill.trick == Skill.Trick.FOREST:
		_forest(zone)
	elif zone.skill.trick == Skill.Trick.ZERO:
		mark.position = to_3d(zone.at, 0.07)
		_zero(mark, zone)
	elif zone.skill.trick == Skill.Trick.LADLE:
		_pour(zone)
	elif zone.gem:
		pass  # the crystal is there already
	elif zone.skill.trick == Skill.Trick.GEM or (zone.skill.ultimate and zone.skill.kind == Skill.Kind.BLAST) or zone.skill.kind == Skill.Kind.RAIN:
		_falling(zone.at, zone.skill, zone.total)
	elif zone.skill.trick == Skill.Trick.WATCH:
		_watch(mark, 0.62, zone.total)
	elif zone.skill.trick == Skill.Trick.LURE:
		_moth_lamp(mark, zone.total)
	elif zone.skill.trick == Skill.Trick.PINCH:
		_claw(mark, zone.total, false)
	elif zone.skill.trick == Skill.Trick.STICK:
		var feather := Props.feather()
		feather.position.y = 0.75
		feather.rotation = Vector3(0, _dice.randf() * TAU, -1.0)
		mark.add_child(feather)
		feather.scale = Vector3.ONE * 2.0
		var beat := feather.create_tween().set_loops()
		beat.tween_property(feather, "scale", Vector3.ONE * 2.5, 0.1)
		beat.tween_property(feather, "scale", Vector3.ONE * 2.0, 0.1)
		_trail(feather, TINTS[FIRE], 0.0, 0.5, Bits.Kind.FLAME)
	return mark


func _show_pools() -> void:
	var here: Dictionary[int, bool] = {}
	for pool: BattleSim.Pool in sim.pools:
		here[pool.id] = true
		if not _pools.has(pool.id):
			_pools[pool.id] = _pool_body(pool, sim.fighters[pool.by].team == me.team)
			_pools[pool.id].position = to_3d(pool.at, 0.045 + (pool.id % 9) * 0.002)
		_age_pool(_pools[pool.id], pool)
	for id: int in _pools.keys():
		if not here.has(id):
			_pools[id].queue_free()
			_pools.erase(id)


## One crystal around somebody for each hit by splinters of light, stars over the stunned, wind at quick feet.
func _show_marks() -> void:
	for f: BattleSim.Fighter in sim.fighters:
		if not _stars.has(f.id):
			_stars[f.id] = []
			for i: int in BattleSim.MARKS - 1:
				var crystal := _put(Shapes.spindle(0.2, 0.15), _veil(Color("#ffe8ff"), 1.15, 1.0), Vector3.ZERO)
				crystal.scale = Vector3.ONE * 0.75
				crystal.rotation.z = PI * 0.5
				_stars[f.id].append(crystal)
			_dizzy[f.id] = Node3D.new()
			for i: int in 3:
				var look := _veil(Color("#ffe45a"), 1.15, 1.0)
				look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
				look.billboard_keep_scale = true
				var a := i * TAU / 3.0
				_put(Shapes.star(5, 0.42), look, Vector3(cos(a) * 0.75, 0, sin(a) * 0.75), _dizzy[f.id]).scale = Vector3.ONE * 0.3
			add_child(_dizzy[f.id])
		_dizzy[f.id].visible = f.stun > 0.0 and f.alive() and bodies[f.id].visible
		_dizzy[f.id].position = bodies[f.id].position + Vector3.UP * (bodies[f.id].tall - 0.45)
		_dizzy[f.id].rotation.y = _time * 6.0
		if f.quick_left > 0.0 and bodies[f.id].visible and int(_time * 60.0) % 6 == 0:  # stolen or drunk speed blows at the feet
			_bits(AIR, bodies[f.id].position + Vector3.UP * 0.2, 2, 3.0, 0.3, 0.13, to_3d(-f.facing))
		for i: int in _stars[f.id].size():
			var star := _stars[f.id][i] as Node3D
			star.visible = i < f.marks and f.alive() and bodies[f.id].visible
			star.position = bodies[f.id].position + Vector3(cos(_time * 4.0 + i * PI) * 0.8, 1.7, sin(_time * 4.0 + i * PI) * 0.8)


func _move_camera(delta: float) -> void:
	var foe := sim.nearest_seen(me)
	var middle := to_3d(me.at)
	var away := NEAR
	if foe:
		var gap := foe.at - me.at
		middle = to_3d(me.at + gap.limit_length(12.0) * 0.36)
		away += clampf(gap.length() - 6.0, 0.0, 9.0) * 0.55
	var fov := 42.0
	var speed := 5.0
	if picture > 0.0 and _picture_of:
		middle = to_3d(_picture_of.at, 1.0)
		away = 7.5
		fov = 36.0
		speed = 11.0
	elif finale:
		middle = Vector3.ZERO
		for f: BattleSim.Fighter in sim.fighters:
			middle += to_3d(f.at, 0.6) * (0.5 if f.alive() else 1.5) / sim.fighters.size()
		away = 11.5
		speed = 4.0
	elif sim.over and sim.winner >= 0:
		for f: BattleSim.Fighter in sim.fighters:
			if f.team == sim.winner and f.alive():
				middle = to_3d(f.at, 0.8)
		away = 9.0
		speed = 2.5
	var size := get_viewport().get_visible_rect().size
	away *= maxf(1.0, 1.6 / (size.x / maxf(size.y, 1.0)))
	var k := 1.0 - exp(-speed * delta)
	_look_at = _look_at.lerp(middle, k)
	_fov = lerpf(_fov, fov, k)
	_arm = lerpf(_arm, away, k) if delta < 1.0 else away
	camera.position = _look_at + Vector3(0, sin(TILT), cos(TILT)) * _arm
	camera.look_at(_look_at)
	var power := _shake * _shake * 0.55
	camera.position += Vector3(sin(_real * 61.0), sin(_real * 73.0 + 1.0), sin(_real * 67.0 + 2.0)) * power
	var left := minf(delta, 0.1)
	while left > 0.0:
		var dt := minf(left, 1.0 / 120.0)
		left -= dt
		_kick_speed += (-_kick * 260.0 - _kick_speed * 20.0) * dt
		_kick += _kick_speed * dt
	camera.position += _kick
	_punch = lerpf(_punch, 0.0, 1.0 - exp(-9.0 * delta))
	camera.fov = _fov - _punch


func _broken(event: Dictionary) -> void:
	var id: int = event["id"]
	var node: Node3D = _rocks.get(id)
	_rocks.erase(id)
	if node and event.get("sinks", false):
		var tween := node.create_tween()
		tween.tween_property(node, "position:y", -2.8, 0.5).set_ease(Tween.EASE_IN)
		tween.tween_callback(node.queue_free)
		return
	if node:
		node.queue_free()
	if event.get("melts", false):
		_melted(event["at"])
		return
	_rubble(to_3d(event["at"], 0.8), 30, 7.0, 0.9, 0.34)
	shake(0.35)


# --- the arena

func _light() -> void:
	_environment.background_mode = Environment.BG_COLOR
	_environment.background_color = Color("#120f2a")
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_color = Color("#8d88d8")
	_environment.ambient_light_energy = 0.62
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.glow_intensity = 0.65
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_sun.light_color = Color("#ffe2c0")
	_sun.light_energy = 0.95
	_sun.directional_shadow_max_distance = 45.0
	add_child(_sun)
	_sun.look_at_from_position(Vector3(-9, 17, 7), Vector3.ZERO)


## Stone tiles, a wall around them and lanterns in the corners.
func _ground() -> void:
	var half := BattleSim.HALF
	var tiles := MultiMesh.new()
	tiles.transform_format = MultiMesh.TRANSFORM_3D
	tiles.use_colors = true
	tiles.mesh = HeroBody._box(1.94, 0.4, 1.94)
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.roughness = 1.0
	(tiles.mesh as BoxMesh).material = look
	var wide := int(half.x) + 1
	var deep := int(half.y) + 1
	tiles.instance_count = wide * deep
	for i: int in wide:
		for j: int in deep:
			var at := Vector3((i - (wide - 1) * 0.5) * 2.0, -0.2 - _dice.randf() * 0.03, (j - (deep - 1) * 0.5) * 2.0)
			tiles.set_instance_transform(i * deep + j, Transform3D(Basis(), at))
			var r := Vector2(at.x, at.z).length()
			var color := sim.arena.ground if r > 5.0 else sim.arena.ground.lightened(0.10)
			tiles.set_instance_color(i * deep + j, color * _dice.randf_range(0.88, 1.08))
	var floor_tiles := MultiMeshInstance3D.new()
	floor_tiles.multimesh = tiles
	add_child(floor_tiles)
	var base := MeshInstance3D.new()
	base.mesh = HeroBody._box(half.x * 2.0 + 4.0, 0.6, half.y * 2.0 + 4.0)
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color("#262244")
	dark.roughness = 1.0
	base.material_override = dark
	base.position.y = -0.45
	add_child(base)
	var stone := StandardMaterial3D.new()
	stone.albedo_color = sim.arena.walls
	stone.roughness = 1.0
	for side: float in [-1.0, 1.0]:
		for i: int in 15:
			_block(stone, Vector3((i - 7) * 1.95, 0, side * (half.y + 0.75)))
		for i: int in 11:
			_block(stone, Vector3(side * (half.x + 0.75), 0, (i - 5) * 1.95))
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			_lantern(Vector3(x * (half.x + 0.7), 0, z * (half.y + 0.7)))


func _block(look: Material, at: Vector3) -> void:
	var block := MeshInstance3D.new()
	var tall := _dice.randf_range(0.6, 1.1)
	block.mesh = HeroBody._box(1.7, tall, 1.0)
	block.material_override = look
	block.position = at + Vector3.UP * tall * 0.5
	block.rotation.y = _dice.randf_range(-0.08, 0.08) + (PI * 0.5 if absf(at.x) > BattleSim.HALF.x + 0.5 and absf(at.z) < BattleSim.HALF.y else 0.0)
	add_child(block)


func _rock(rock: BattleSim.Rock) -> void:
	var node := Node3D.new()
	node.position = to_3d(rock.at)
	if rock.skill and rock.skill.trick == Skill.Trick.ANTLERS:
		node.rotation.y = -(rock.at - rock.from).angle() + 0.4 + _dice.randf_range(-0.15, 0.15)  # one behind another, each can be seen
		add_child(node)
		_antlers(node, 1.0 + _dice.randf_range(0.0, 0.2))
		_rocks[rock.id] = node
		return
	if rock.crust >= 0:
		_crust_rock(node, rock)
		add_child(node)
		_rocks[rock.id] = node
		return
	var look := StandardMaterial3D.new()
	look.albedo_color = sim.arena.walls.lightened(0.12) if rock.left <= 0.0 else Color("#a08a72")
	look.roughness = 1.0
	for i: int in 3:
		var part := MeshInstance3D.new()
		var size: float = rock.radius * [1.0, 0.62, 0.5][i]
		part.mesh = HeroBody._cone(size, size * 0.55, size * [1.9, 1.5, 1.1][i], 6) if rock.left <= 0.0 else HeroBody._cone(size * 1.05, 0.0, size * [3.6, 3.4, 2.8][i], 5)
		part.material_override = look
		var a := i * 2.4 + rock.at.x
		part.position = Vector3(cos(a), 0, sin(a)) * rock.radius * (0.0 if i == 0 else 0.6) + Vector3.UP * size * 0.7
		part.rotation = Vector3(_dice.randf() * 0.2, _dice.randf() * TAU, _dice.randf() * 0.2)
		node.add_child(part)
	if rock.left > 0.0:
		for i: int in 7:
			var a := i * TAU / 7.0
			var size := rock.radius * _dice.randf_range(0.32, 0.5)
			_put(HeroBody._ball(size, 5), look, Vector3(cos(a), 0.15, sin(a)) * rock.radius * 1.05, node)
		var scar := _ground_mark(rock.radius * 1.9, 5, GOLD)
		scar.position.y = 0.03
		node.add_child(scar)
		for i: int in 3:
			var seam := _put(Shapes.spindle(0.07, 0.0), _glow(GOLD, 1.15), Vector3((i - 1) * 0.45, 0.8 + 0.4 * (i % 2), 0.62) * rock.radius, node)
			seam.rotation = Vector3(0.25, 0, 1.2 + i * 0.5)
			seam.scale = Vector3.ONE * rock.radius
	add_child(node)
	_rocks[rock.id] = node


func _bush(bush: Vector3) -> void:
	var node := Node3D.new()
	node.position = Vector3(bush.x, 0, bush.y)
	for i: int in 16:
		var leaf := MeshInstance3D.new()
		var a := i * 2.4
		var r := sqrt(i / 16.0) * bush.z
		leaf.mesh = HeroBody._cone(0.5, 0.0, _dice.randf_range(1.0, 1.7), 5)
		var look := StandardMaterial3D.new()
		look.albedo_color = Color("#2f8f7a").lerp(Color("#54b86a"), _dice.randf())
		look.roughness = 1.0
		leaf.material_override = look
		leaf.position = Vector3(cos(a) * r, 0.5, sin(a) * r)
		leaf.rotation = Vector3(sin(a) * 0.3, 0, -cos(a) * 0.3)
		node.add_child(leaf)
	add_child(node)
	_bushes.append(node)
