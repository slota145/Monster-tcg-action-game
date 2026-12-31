class_name BattleView
extends Node3D
## Shows a BattleSim: the arena, heroes, shots and effects, and the camera above. Never changes the fight.

const TILT := deg_to_rad(56.0)
const NEAR := 15.5
const PICTURE_SECONDS := 1.35

var sim: BattleSim
## The fighter of the player: the camera and bushes work for them.
var me: BattleSim.Fighter
var camera := Camera3D.new()
var bodies: Array[HeroBody] = []
## Real seconds of the picture of an ultimate that are left; the fight waits.
var picture := 0.0
var _picture_of: BattleSim.Fighter
var _shake := 0.0
var _look_at := Vector3.ZERO
var _shots: Dictionary[int, Node3D] = {}
var _zones: Dictionary[int, MeshInstance3D] = {}
var _rocks: Dictionary[int, Node3D] = {}
var _sun := DirectionalLight3D.new()
var _environment := Environment.new()
var _flash := OmniLight3D.new()
var _aim := MeshInstance3D.new()
var _me_ring := MeshInstance3D.new()
var _bushes: Array[Node3D] = []
var _time := 0.0
var _dice := RandomNumberGenerator.new()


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


static func to_3d(at: Vector2, up := 0.0) -> Vector3:
	return Vector3(at.x, up, at.y)


## The spot of the arena under a point of the screen.
func ground_at(point: Vector2) -> Vector2:
	var from := camera.project_ray_origin(point)
	var way := camera.project_ray_normal(point)
	if way.y > -0.01:
		return me.at
	var hit := from + way * (-from.y / way.y)
	return Vector2(hit.x, hit.z)


## `part` = how far between the last two steps of the fight we are.
func show_state(delta: float, part: float) -> void:
	_time += delta
	for f: BattleSim.Fighter in sim.fighters:
		var body := bodies[f.id]
		var seen := sim.sees(me, f) or not f.alive() or sim.over
		body.visible = seen
		body.position = to_3d(f.before.lerp(f.at, part))
		body.animate(delta, f, (f.at - f.before) / BattleSim.STEP if picture <= 0.0 else Vector2.ZERO)
	_me_ring.position = to_3d(me.before.lerp(me.at, part), 0.04)
	_me_ring.visible = me.alive()
	var hidden := false
	for bush: Vector3 in sim.bushes:
		hidden = hidden or me.at.distance_to(Vector2(bush.x, bush.y)) < bush.z
	bodies[me.id].fade(0.45 if hidden else 0.0)
	_show_shots(part)
	_show_zones()
	_flash.light_energy = maxf(0.0, _flash.light_energy - delta * 30.0)
	_shake = maxf(0.0, _shake - delta * 2.2)
	picture = maxf(0.0, picture - delta)
	_move_camera(delta)


func shake(amount: float) -> void:
	_shake = minf(1.0, maxf(_shake, amount))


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
func show_aim(skill: Skill, aim: Vector2) -> void:
	_aim.visible = skill != null
	if skill == null:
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
		Skill.Kind.BLAST, Skill.Kind.RAIN:
			quad.size = Vector2.ONE * (skill.radius + skill.spread) * 2.0 if skill.kind == Skill.Kind.RAIN else quad.size
			at += aim.limit_length(skill.reach)
		Skill.Kind.SLASH:
			look.set_shader_parameter("shape", 1)
			look.set_shader_parameter("half_angle", deg_to_rad(skill.spread * 0.5))
			quad.size = Vector2.ONE * skill.reach * 2.0
		Skill.Kind.SHOT when skill.count > 1:
			look.set_shader_parameter("shape", 1)
			look.set_shader_parameter("half_angle", deg_to_rad(skill.spread * 0.5) + 0.06)
			quad.size = Vector2.ONE * skill.reach * 2.0
		Skill.Kind.SHOT, Skill.Kind.LINE, Skill.Kind.RUSH:
			look.set_shader_parameter("shape", 2)
			quad.size = Vector2(skill.reach, skill.radius * 2.0)
			at += way * skill.reach * 0.5
	_aim.position = to_3d(at, 0.06)
	_aim.rotation.y = -way.angle()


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
				_number(f, "+%d" % roundi(event["amount"]), 54, Color("#7dff9a"))
				_ring(to_3d(f.at, 0.15), Color("#7dff9a"), 1.5, 0.4)
		"dodge":
			_chunks(to_3d(sim.fighters[event["who"]].at, 0.2), Color("#cfc8ff"), 10, 3.0, 0.4, 0.1)
		"hurt":
			_hurt(event)
		"shot_end":
			var skill: Skill = event["skill"]
			_chunks(to_3d(event["at"], 0.9), Elements.COLORS[skill.element], 14 if event["hit"] else 5, 5.0, 0.4, 0.09 + skill.radius * 0.08)
			if event["hit"]:
				_ring(to_3d(event["at"], 0.9), Elements.COLORS[skill.element], 0.5 + skill.radius, 0.2)
		"blast":
			_blast(event["skill"], event["at"], event["radius"])
		"rock":
			_broken(event)
		"down":
			var f := sim.fighters[event["who"]]
			_pillar(to_3d(f.at), f.hero.color(), 0.9, 10.0, 1.3)
			_chunks(to_3d(f.at, 1.0), f.hero.color(), 60, 9.0, 1.3, 0.16)
			shake(0.7)


func _released(f: BattleSim.Fighter, skill: Skill, way: Vector2) -> void:
	var body := bodies[f.id]
	var color := Elements.COLORS[skill.element]
	body.strike(0.22 if skill.kind != Skill.Kind.NOVA else 0.4)
	match skill.kind:
		Skill.Kind.SLASH:
			var sweep := _mark(skill.reach + 0.4, color, 1)
			(sweep.material_override as ShaderMaterial).set_shader_parameter("half_angle", deg_to_rad(skill.spread * 0.5))
			(sweep.material_override as ShaderMaterial).set_shader_parameter("fill", 1.0)
			sweep.position = to_3d(f.at, 0.5)
			sweep.rotation.y = -way.angle()
			add_child(sweep)
			_fade_mark(sweep, 0.22)
			_chunks(to_3d(f.at + way * skill.reach * 0.6, 0.8), color, 12, 5.0, 0.35, 0.1, to_3d(way))
		Skill.Kind.RUSH:
			_ring(to_3d(f.at, 0.2), color, 1.6, 0.3)
			_trail(body, color, skill.reach / skill.speed + 0.1)
		Skill.Kind.SHIELD:
			_ring(to_3d(f.at, 0.6), Color("#ffd070"), 2.0, 0.35)
			_chunks(to_3d(f.at, 0.8), Color("#b8a888"), 16, 4.0, 0.5, 0.14)
		Skill.Kind.STORM:
			shake(0.4)


func _hurt(event: Dictionary) -> void:
	var o := sim.fighters[event["who"]]
	var skill: Skill = event["skill"]
	var amount: float = event["amount"]
	var body := bodies[o.id]
	if not body.visible:
		return
	body.flash()
	var way: Vector2 = event["way"]
	_chunks(to_3d(o.at, 1.0), Elements.COLORS[skill.element], clampi(int(amount / 8.0), 6, 40), 4.0 + amount * 0.012, 0.45, 0.10, to_3d(way) * 0.8)
	if amount > 60.0:
		shake(clampf(amount / 600.0, 0.12, 0.9))
	var factor: float = event["factor"]
	_number(o, "BLOK" if event["shield"] else str(roundi(amount)), clampi(int(44.0 + amount * 0.14), 44, 110),
		Color("#ffd060") if factor > 1.01 else (Color("#a8a4c0") if factor < 0.99 else Color.WHITE))


func _number(o: BattleSim.Fighter, text: String, big: int, color: Color) -> void:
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
	words.position = to_3d(o.at, 2.3) + Vector3(_dice.randf_range(-0.5, 0.5), 0, 0)
	add_child(words)
	var tween := create_tween().set_parallel()
	tween.tween_property(words, "position:y", words.position.y + 1.3, 0.7).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(words, "modulate:a", 0.0, 0.3).set_delay(0.45)
	tween.tween_property(words, "outline_modulate:a", 0.0, 0.3).set_delay(0.45)
	tween.chain().tween_callback(words.queue_free)


func _blast(skill: Skill, at: Vector2, radius: float) -> void:
	var color := Elements.COLORS[skill.element]
	var spot := to_3d(at, 0.1)
	_ring(spot + Vector3.UP * 0.2, color, radius * 1.15, 0.35)
	_chunks(spot, color, 60 if skill.ultimate else 26, 5.0 + radius * 1.6, 0.9 if skill.ultimate else 0.55, 0.12 + radius * 0.03)
	_flash_at(spot + Vector3.UP * 2.0, color, 12.0 if skill.ultimate else 5.0)
	match skill.kind:
		Skill.Kind.LINE:
			_spikes(spot, radius)
			_crack(at, radius, color)
			shake(0.55)
		Skill.Kind.NOVA when skill.ultimate:
			_dome(spot, color, radius)
			_ring(spot + Vector3.UP * 0.4, Color.WHITE, radius * 1.5, 0.6)
			_crack(at, radius, color)
			shake(1.0)
		Skill.Kind.RAIN:
			_dome(spot, color, radius)
			shake(0.35)
		Skill.Kind.NOVA:
			_crack(at, radius, color)
			shake(0.4)
		Skill.Kind.BLAST when skill.ultimate:
			_dome(spot, color, radius)
			_pillar(spot, Color("#fff0c0") if skill.element != Elements.Kind.DARK else Color("#5a20b0"), radius * 0.5, 16.0, 0.9)
			_crack(at, radius, color)
			shake(1.0)
		_:
			_dome(spot, color, radius * 0.8)
			shake(0.2)


func _show_shots(part: float) -> void:
	var here: Dictionary[int, bool] = {}
	for shot: BattleSim.Shot in sim.shots:
		here[shot.id] = true
		if not _shots.has(shot.id):
			_shots[shot.id] = _shot_body(shot)
		var node := _shots[shot.id]
		node.position = to_3d(shot.before.lerp(shot.at, part), 0.9)
		var ball := node.get_child(0) as Node3D
		ball.rotation.z -= 0.2 if shot.skill.element == Elements.Kind.EARTH else 0.45
	for id: int in _shots.keys():
		if not here.has(id):
			_shots[id].queue_free()
			_shots.erase(id)


func _shot_body(shot: BattleSim.Shot) -> Node3D:
	var node := Node3D.new()
	var color := Elements.COLORS[shot.skill.element]
	var body := MeshInstance3D.new()
	var r := shot.skill.radius
	match shot.skill.element:
		Elements.Kind.EARTH:
			body.mesh = HeroBody._ball(r, 7)
			var stone := StandardMaterial3D.new()
			stone.albedo_color = Color("#7a7088")
			stone.emission_enabled = true
			stone.emission = color * 0.25
			body.material_override = stone
		Elements.Kind.AIR:
			var blade := TorusMesh.new()
			blade.inner_radius = r * 0.7
			blade.outer_radius = r * 1.15
			blade.rings = 10
			blade.ring_segments = 4
			body.mesh = blade
			body.material_override = _glow(color, 2.0)
		_:
			body.mesh = HeroBody._ball(r * 0.9, 6)
			body.material_override = _glow(color, 2.4)
	node.add_child(body)
	node.rotation.y = -shot.way.angle()
	add_child(node)
	_trail(node, color, 0.0, r)
	return node


func _show_zones() -> void:
	var here: Dictionary[int, bool] = {}
	for zone: BattleSim.Zone in sim.zones:
		here[zone.id] = true
		var mine := sim.fighters[zone.by].team == me.team
		if not _zones.has(zone.id):
			var mark := _mark(zone.radius, Color("#ffb04a") if mine else Color("#ff4038"), 0)
			add_child(mark)
			_zones[zone.id] = mark
			if zone.lasts > 0.0:
				_storm(mark, zone)
			elif zone.skill.ultimate and zone.skill.kind == Skill.Kind.BLAST:
				_falling(zone, 1.9)
			elif zone.skill.kind == Skill.Kind.RAIN:
				_falling(zone, 0.5)
		var node := _zones[zone.id]
		node.position = to_3d(zone.at, 0.07)
		(node.material_override as ShaderMaterial).set_shader_parameter("fill", 1.0 - zone.wait / zone.total if zone.total > 0.0 else 1.0)
	for id: int in _zones.keys():
		if not here.has(id):
			_zones[id].queue_free()
			_zones.erase(id)


## The sun that comes down for the whole time of the warning.
func _falling(zone: BattleSim.Zone, size: float) -> void:
	var color := Elements.COLORS[zone.skill.element]
	var sun := MeshInstance3D.new()
	sun.mesh = HeroBody._ball(size, 9)
	sun.material_override = _glow(color if zone.skill.element != Elements.Kind.DARK else Color("#1a0830"), 2.6)
	sun.position = to_3d(zone.at, 20.0) + Vector3(-7, 0, -5)
	add_child(sun)
	_trail(sun, color, 0.0, size * 0.85)
	var tween := create_tween()
	tween.tween_property(sun, "position", to_3d(zone.at, 0.5), zone.total).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tween.tween_callback(sun.queue_free)


## Rings of wind that turn around the hero.
func _storm(mark: Node3D, zone: BattleSim.Zone) -> void:
	for i: int in 5:
		var wind := MeshInstance3D.new()
		var torus := TorusMesh.new()
		torus.outer_radius = zone.radius * (0.35 + i * 0.16)
		torus.inner_radius = torus.outer_radius - 0.16
		torus.rings = 14
		torus.ring_segments = 3
		wind.mesh = torus
		var look := _glow(Elements.COLORS[Elements.Kind.AIR], 1.4)
		look.albedo_color.a = 0.55
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		wind.material_override = look
		wind.position.y = 0.4 + i * 0.8
		wind.rotation = Vector3(0.16, 0, 0.1 * i)
		mark.add_child(wind)
		var tween := wind.create_tween().set_loops()
		tween.tween_property(wind, "rotation:y", -TAU, 0.45 + i * 0.08).from(0.0)
	var dust := _particles(Elements.COLORS[Elements.Kind.AIR], 60, 0.13)
	dust.one_shot = false
	dust.explosiveness = 0.0
	dust.lifetime = 0.8
	dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	dust.emission_sphere_radius = zone.radius * 0.8
	dust.gravity = Vector3(0, 6, 0)
	dust.initial_velocity_max = 2.0
	dust.tangential_accel_min = 20.0
	dust.tangential_accel_max = 40.0
	mark.add_child(dust)
	dust.emitting = true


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
	camera.fov = lerpf(camera.fov, fov, k)
	var now := (camera.position - _look_at).length() if delta < 1.0 else away
	var arm := lerpf(now, away, k)
	camera.position = _look_at + Vector3(0, sin(TILT), cos(TILT)) * arm
	camera.look_at(_look_at)
	var power := _shake * _shake * 0.55
	camera.position += Vector3(sin(_time * 61.0), sin(_time * 73.0 + 1.0), sin(_time * 67.0 + 2.0)) * power


# --- effects

func _glow(color: Color, energy: float) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = Color(color.r * energy, color.g * energy, color.b * energy)
	return look


func _mark_look(color: Color, shape: int) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = preload("res://src/battle/mark.gdshader")
	look.set_shader_parameter("color", color)
	look.set_shader_parameter("shape", shape)
	look.set_shader_parameter("strength", 1.0)
	return look


func _mark(radius: float, color: Color, shape: int) -> MeshInstance3D:
	var mark := MeshInstance3D.new()
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE * radius * 2.0
	mark.mesh = quad
	mark.material_override = _mark_look(color, shape)
	mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mark


func _fade_mark(mark: MeshInstance3D, seconds: float) -> void:
	var tween := create_tween()
	tween.tween_property(mark.material_override, "shader_parameter/strength", 0.0, seconds).from(1.6)
	tween.tween_callback(mark.queue_free)


func _ring(at: Vector3, color: Color, radius: float, seconds: float) -> void:
	var ring := _mark(1.0, color, 0)
	ring.position = at
	ring.scale = Vector3.ONE * 0.2
	add_child(ring)
	create_tween().tween_property(ring, "scale", Vector3.ONE * radius, seconds).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	_fade_mark(ring, seconds)


func _swelling(mesh: Mesh, at: Vector3, color: Color, from: Vector3, to: Vector3, seconds: float) -> void:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	var look := _glow(color, 1.8)
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color.a = 0.75
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = at
	node.scale = from
	add_child(node)
	var tween := create_tween().set_parallel()
	tween.tween_property(node, "scale", to, seconds).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(look, "albedo_color:a", 0.0, seconds)
	tween.chain().tween_callback(node.queue_free)


func _dome(at: Vector3, color: Color, radius: float) -> void:
	_swelling(HeroBody._ball(1.0, 12), at, color, Vector3.ONE * radius * 0.3, Vector3.ONE * radius, 0.45)
	_swelling(HeroBody._ball(1.0, 9), at, Color("#fff4d0"), Vector3.ONE * radius * 0.2, Vector3.ONE * radius * 0.6, 0.3)


func _pillar(at: Vector3, color: Color, radius: float, tall: float, seconds: float) -> void:
	_swelling(HeroBody._cone(1.0, 1.0, 1.0, 10), at + Vector3.UP * tall * 0.5, color, Vector3(radius, tall, radius), Vector3(radius * 0.1, tall * 1.2, radius * 0.1), seconds)


func _flash_at(at: Vector3, color: Color, energy: float) -> void:
	_flash.position = at
	_flash.light_color = color
	_flash.light_energy = energy


func _particles(color: Color, amount: int, size: float) -> CPUParticles3D:
	var bits := CPUParticles3D.new()
	bits.emitting = false
	bits.one_shot = true
	bits.amount = maxi(1, int(amount * (0.5 if Settings.quality == Settings.Quality.LOW else 1.0)))
	bits.mesh = HeroBody._box(size, size, size)
	bits.material_override = _glow(color, 1.7)
	bits.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var fade := Curve.new()
	fade.add_point(Vector2(0, 1))
	fade.add_point(Vector2(1, 0))
	bits.scale_amount_curve = fade
	bits.scale_amount_min = 0.5
	bits.scale_amount_max = 1.5
	bits.angle_max = 180.0
	return bits


func _chunks(at: Vector3, color: Color, amount: int, speed: float, seconds: float, size: float, way := Vector3.ZERO) -> void:
	var bits := _particles(color, amount, size)
	bits.explosiveness = 0.95
	bits.lifetime = seconds
	bits.direction = (way + Vector3.UP * 0.6).normalized()
	bits.spread = 80.0 if way == Vector3.ZERO else 45.0
	bits.gravity = Vector3(0, -14, 0)
	bits.initial_velocity_min = speed * 0.4
	bits.initial_velocity_max = speed
	bits.position = at
	add_child(bits)
	bits.emitting = true
	bits.finished.connect(bits.queue_free)


## Sparks left behind by something that moves; seconds = 0: for as long as it lives.
func _trail(where: Node3D, color: Color, seconds: float, size := 0.5) -> void:
	var bits := _particles(color, 22, 0.10 + size * 0.2)
	bits.one_shot = false
	bits.lifetime = 0.35
	bits.local_coords = false
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	bits.emission_sphere_radius = size * 0.6
	bits.gravity = Vector3(0, 1.5, 0)
	bits.initial_velocity_max = 0.8
	if seconds > 0.0:
		bits.position.y = 0.9
	where.add_child(bits)
	bits.emitting = true
	if seconds > 0.0:
		var tween := bits.create_tween()
		tween.tween_interval(seconds)
		tween.tween_callback(func() -> void: bits.emitting = false)
		tween.tween_interval(0.5)
		tween.tween_callback(bits.queue_free)


## Rocks that shoot out of the ground and sink back.
func _spikes(at: Vector3, radius: float) -> void:
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#8a7a70")
	look.roughness = 1.0
	for i: int in 5:
		var spike := MeshInstance3D.new()
		var tall := _dice.randf_range(1.8, 3.6)
		spike.mesh = HeroBody._cone(0.6, 0.0, tall, 5)
		spike.material_override = look
		var a := i * TAU / 5.0 + _dice.randf()
		var spot := at + Vector3(cos(a), 0, sin(a)) * radius * 0.55
		spike.rotation = Vector3(sin(a) * 0.35, 0, -cos(a) * 0.35)
		spike.position = spot - Vector3.UP * tall
		add_child(spike)
		var tween := create_tween()
		tween.tween_property(spike, "position:y", tall * 0.4, 0.12).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		tween.tween_interval(0.7)
		tween.tween_property(spike, "position:y", -tall, 0.5)
		tween.tween_callback(spike.queue_free)


## A dark, glowing scar that stays on the arena.
func _crack(at: Vector2, radius: float, color: Color) -> void:
	var scar := MeshInstance3D.new()
	scar.mesh = HeroBody._cone(radius * 0.8, radius * 0.8, 0.01, 11)
	var burnt := StandardMaterial3D.new()
	burnt.albedo_color = Color(0.04, 0.03, 0.09, 0.55)
	burnt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	burnt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	scar.material_override = burnt
	scar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scar.rotation.y = _dice.randf() * TAU
	scar.position = to_3d(at, 0.02 + _dice.randf() * 0.01)
	add_child(scar)
	var glow := _mark(radius * 0.8, color, 0)
	glow.position = to_3d(at, 0.035)
	add_child(glow)
	_fade_mark(glow, 3.5)


func _broken(event: Dictionary) -> void:
	var id: int = event["id"]
	if _rocks.has(id):
		_rocks[id].queue_free()
		_rocks.erase(id)
	_chunks(to_3d(event["at"], 0.8), Color("#6d6690"), 34, 7.0, 0.9, 0.3)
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


func _apply_quality() -> void:
	var q := Settings.quality
	get_viewport().scaling_3d_scale = [0.6, 0.8, 1.0][q]
	get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q]
	_sun.shadow_enabled = q != Settings.Quality.LOW
	_environment.glow_enabled = q != Settings.Quality.LOW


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


func _lantern(at: Vector3) -> void:
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#3a2436")
	var pole := MeshInstance3D.new()
	pole.mesh = HeroBody._cone(0.2, 0.13, 3.4)
	pole.material_override = wood
	pole.position = at + Vector3.UP * 1.7
	add_child(pole)
	var lamp := MeshInstance3D.new()
	lamp.mesh = HeroBody._cone(0.42, 0.3, 0.75)
	lamp.material_override = _glow(Color("#ffb449"), 2.2)
	lamp.position = at + Vector3.UP * 3.6
	add_child(lamp)
	var light := OmniLight3D.new()
	light.light_color = Color("#ffa550")
	light.light_energy = 2.5
	light.omni_range = 8.0
	light.position = at + Vector3.UP * 3.2
	add_child(light)


func _rock(rock: BattleSim.Rock) -> void:
	var node := Node3D.new()
	node.position = to_3d(rock.at)
	var look := StandardMaterial3D.new()
	look.albedo_color = sim.arena.walls.lightened(0.12)
	look.roughness = 1.0
	for i: int in 3:
		var part := MeshInstance3D.new()
		var size: float = rock.radius * [1.0, 0.62, 0.5][i]
		part.mesh = HeroBody._cone(size, size * 0.55, size * [1.9, 1.5, 1.1][i], 6)
		part.material_override = look
		var a := i * 2.4 + rock.at.x
		part.position = Vector3(cos(a), 0, sin(a)) * rock.radius * (0.0 if i == 0 else 0.6) + Vector3.UP * size * 0.7
		part.rotation = Vector3(_dice.randf() * 0.2, _dice.randf() * TAU, _dice.randf() * 0.2)
		node.add_child(part)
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
