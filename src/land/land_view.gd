class_name LandView
extends EffectsView
## Shows a LandSim: the Valley of Whispers at night, its creatures, the keeper and the light of the lantern.

const THINGS := preload("res://assets/models/land.glb")
const TILT := deg_to_rad(55.0)
const NEAR := 17.0
const EDGE := 14.0
## Color of the ground around every home.
const GROUNDS: Dictionary[StringName, Color] = {
	&"iskrak": Color("#6b4048"), &"szkwalia": Color("#3f8078"), &"glazomir": Color("#67607a"),
	&"perlosz": Color("#3c6a86"), &"switka": Color("#6f6a86"), &"zgliszcz": Color("#372f44"),
	&"rootusk": Color("#4f4a34"),
}
const GROUND := Color("#35605f")

var sim: LandSim
var keeper: HeroBody
## Bought at the market.
var who := Trade.KEEPERS[0]
var coat := Color("#2596a0")
var flame := Color("#ffc65a")
var bodies: Dictionary[int, Node3D] = {}
var _things: Dictionary[String, Mesh] = {}
var _poses: Dictionary[int, BattleSim.Fighter] = {}
var _signs: Dictionary[int, MeshInstance3D] = {}
var _me := BattleSim.Fighter.new()
var _spot := SpotLight3D.new()
var _glow_light := OmniLight3D.new()
var _cone_mark: MeshInstance3D
var _noise_mark: MeshInstance3D
var _baits: Dictionary[LandSim.Bait, Node3D] = {}
var _parcels: Dictionary[Vector2, Node3D] = {}
var _track: Node3D
var _trees: Array[MeshInstance3D] = []
var _floes: Array[MeshInstance3D] = []
## For each crystal of Glimra: the crystal, the line on the ground and the light.
var _prisms: Array[Array] = []
var _lamps: Array[Array] = []
## Of Umbrelle, when she is here.
var _shade: Node3D
var _shade_ring: MeshInstance3D
## Of Benthra: how long her note was, and how long the answer is.
var _note_mark: MeshInstance3D
var _answer_mark: MeshInstance3D
## Of Aurelin, and the colour of the lantern without them.
var _veils: Array[Node3D] = []
var _plain_light := Color.BLACK
## The reflections of Mirello.
var _masks: Array[HeroBody] = []
var _ask_mark: MeshInstance3D
## Of Carmesine, and the wave behind Tidara.
var _bats: Array[Node3D] = []
var _wake: Array[MeshInstance3D] = []
## How dark Morvane makes it, 0-1.
var _gloom := 0.0
## Of Ossandra: the next step.
var _step_mark: MeshInstance3D
var _look_at := Vector3.ZERO
var _time := 0.0


func _init(land: LandSim) -> void:
	sim = land


func _ready() -> void:
	_dice.seed = 8
	var model := THINGS.instantiate()
	for node: Node in model.find_children("*", "MeshInstance3D", true, false):
		_things[String(node.name)] = (node as MeshInstance3D).mesh
	model.free()
	_light()
	_ground()
	_plants()
	for c: LandSim.Creature in sim.creatures:
		if c.here():
			_creature(c)
	_keeper()
	add_child(_flash)
	_flash.light_energy = 0.0
	_flash.omni_range = 12.0
	add_child(camera)
	camera.fov = 42.0
	camera.current = true
	_look_at = to_3d(sim.at)
	Settings.events.graphics_changed.connect(_apply_quality)
	_apply_quality()
	_move_camera(1.0)


func _apply_quality() -> void:
	super()
	_spot.shadow_enabled = Settings.quality == Settings.Quality.HIGH


func show_state(delta: float, part: float) -> void:
	_time += delta
	var spot := sim.before.lerp(sim.at, part)
	keeper.position = to_3d(spot)
	_me.facing = sim.beam if sim.light_on else sim.facing
	keeper.animate(delta, _me, (sim.at - sim.before) / LandSim.STEP)
	var lamp := keeper.lantern()
	_spot.position = lamp
	_spot.look_at(to_3d(spot + sim.beam * 7.0, 0.3))
	_spot.light_energy = lerpf(_spot.light_energy, 14.0 if sim.light_on else 0.0, 1.0 - exp(-14.0 * delta))
	_glow_light.position = lamp + Vector3.UP * 0.25
	_glow_light.light_energy = (0.5 if sim.spent else lerpf(1.0, 2.2, sim.energy / LandSim.ENERGY)) + sin(_time * 9.0) * 0.12
	_cone_mark.visible = sim.light_on
	_cone_mark.position = to_3d(spot, 0.07)
	_cone_mark.rotation.y = -sim.beam.angle()
	var loud := maxf(sim.noise, 0.01)
	_noise_mark.visible = sim.noise > 0.0
	_noise_mark.position = to_3d(spot, 0.06)
	_noise_mark.scale = _noise_mark.scale.lerp(Vector3.ONE * loud, 1.0 - exp(-9.0 * delta))
	for c: LandSim.Creature in sim.creatures:
		if bodies.has(c.id) and c.here():
			_show_creature(c, delta, part)
		elif bodies.has(c.id) and c.mood == LandSim.Mood.GONE:
			_vanish(c)
	_show_baits(delta)
	_show_parcels()
	_show_track()
	_show_floes()
	_show_prisms(delta)
	_show_dance()
	_show_veils()
	if sim.stage == null and not _masks.is_empty():
		for mask: HeroBody in _masks:
			_glass(mask.position + Vector3.UP)
			mask.queue_free()
		_masks.clear()
		_ask_mark.visible = false
	_show_gloom(delta)
	_show_wake()
	for tree: MeshInstance3D in _trees:  # a tree in front of the keeper bows
		var off := Vector2(tree.position.x, tree.position.z) - spot
		var low := absf(off.x) < 1.9 and off.y > 0.2 and off.y < 4.4
		tree.scale = tree.scale.lerp((Vector3(1.0, 0.3, 1.0) if low else Vector3.ONE) * float(tree.get_meta("size")), 1.0 - exp(-10.0 * delta))
	for i: int in _lamps.size():
		(_lamps[i][0] as MeshInstance3D).visible = sim.lamps[i].z >= 1.0
		(_lamps[i][1] as OmniLight3D).visible = sim.lamps[i].z >= 1.0
	_flash.light_energy = maxf(0.0, _flash.light_energy - delta * 20.0)
	_move_camera(delta)


func _show_creature(c: LandSim.Creature, delta: float, part: float) -> void:
	var node := bodies[c.id]
	var high := 0.0
	if c.wisp:
		high = 1.2 + sin(_time * 2.0 + c.id) * 0.25
	elif c.card == &"switka":
		high = 0.5 + sin(_time * 2.6) * 0.2
	node.position = to_3d(c.before.lerp(c.at, part), high)
	if node is HeroBody:
		var pose := _poses[c.id]
		pose.facing = c.facing
		pose.shield = 1.0 if c.mood == LandSim.Mood.HIDE or c.mood == LandSim.Mood.AWAKE else 0.0
		(node as HeroBody).animate(delta, pose, (c.at - c.before) / LandSim.STEP)
		var small := Vector3.ONE
		if c.mood == LandSim.Mood.HIDE:
			small = Vector3(1.0, 0.6, 1.0)
		elif c.card == &"glazomir" and c.mood == LandSim.Mood.CALM:
			small = Vector3(1.05, 0.78 + sin(_time * 1.6) * 0.03, 1.05)
		elif c.card == &"velmo":  # hard to see until he is caught
			(node as HeroBody).fade(0.5 if c.running else 0.0)
			small = Vector3(1.0, 0.85, 1.0) if c.running else Vector3.ONE
		elif c.card == &"rootusk":
			pose.stun = 1.0 if c.dazzled > 0.0 else 0.0
			small = Vector3(1.08, 0.86 + absf(sin(_time * 16.0)) * 0.1, 1.08) if c.aiming > 0.0 else Vector3.ONE
			_dizzy_stars(node, c.dazzled > 0.0)
			if (c.charge or c.aiming > 0.0) and int(_time * 60.0) % 3 == 0:
				_chunks(to_3d(c.at - c.facing * 0.8, 0.2), Color("#6a4630"), 5, 4.0, 0.5, 0.16)
		elif c.card == &"umbrelle":
			_show_her_shade(c, part, delta)
		elif c.card == &"sirrok":
			_show_burrow(c, node)
		elif c.card == &"tarkana":
			pose.streak = c.row
			_dizzy_stars(node, c.dazzled > 0.0)
			small = Vector3.ONE * (1.0 + 0.12 * absf(sin(_time * 14.0))) if c.aiming > 0.0 and c.aiming < LandSim.BLINK else Vector3(1.06, 0.9, 1.06) if c.aiming > 0.0 else Vector3.ONE
		elif c.card == &"benthra":
			_show_note(c)
		elif c.card == &"mirello":
			_show_stage(node as HeroBody, delta, part)
		elif c.card == &"carmesine":
			node.visible = not c.running
			_show_table(c, delta)
		elif c.card == &"morvane":
			node.visible = not c.running
			(node as HeroBody).fade(0.0 if c.lit else 0.45)
			_show_eyes(node)
		elif c.card == &"basalda":
			_show_cauldron(c, node, delta)
		elif c.mood == LandSim.Mood.EAT:
			small = Vector3(1.0, 0.9 + sin(_time * 14.0) * 0.05, 1.0)
		node.scale = node.scale.lerp(small, 1.0 - exp(-10.0 * delta))
	var sign_mark := _signs[c.id]
	sign_mark.visible = not (c.card in [&"sirrok", &"morvane", &"carmesine"] and c.running)
	sign_mark.position = to_3d(c.at if c.card != &"mirello" else sim.stage.middle, 0.05)
	var look := sign_mark.material_override as ShaderMaterial
	look.set_shader_parameter("fill", c.progress)
	look.set_shader_parameter("strength", 1.3 if c.lit and c.card != &"mirello" else 0.65 + sin(_time * 2.0 + c.id) * 0.15)


func _dizzy_stars(node: Node3D, on: bool) -> void:
	var stars := node.get_node_or_null("dizzy") as Node3D
	if stars == null:
		stars = Node3D.new()
		stars.name = "dizzy"
		stars.position.y = 2.3
		node.add_child(stars)
		for i: int in 4:
			var star := MeshInstance3D.new()
			star.mesh = Shapes.star(5, 0.42)
			var look := _glow(Color("#ffe45a"), 1.3)
			look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
			look.billboard_keep_scale = true
			look.cull_mode = BaseMaterial3D.CULL_DISABLED
			star.material_override = look
			star.scale = Vector3.ONE * 0.32
			star.position = to_3d(Vector2.from_angle(i * TAU / 4.0) * 0.9)
			stars.add_child(star)
	stars.visible = on
	stars.rotation.y = _time * 5.0


## The shadow with its own opinion; a thin thread shows whose it is.
func _show_her_shade(c: LandSim.Creature, part: float, delta: float) -> void:
	if _shade == null:
		_shade = HeroEffects.shade_body()
		add_child(_shade)
		_shade_ring = _mark(1.0, Color("#b55cff"), 0)
		add_child(_shade_ring)
	_shade.position = to_3d(c.shade_before.lerp(c.shade, part), 0.06)
	(_shade.get_child(0) as Node3D).rotation.y = lerp_angle((_shade.get_child(0) as Node3D).rotation.y, sin(_time * 1.3) * 0.35, 1.0 - exp(-6.0 * delta))
	_shade_ring.position = to_3d(c.shade, 0.05)
	(_shade_ring.material_override as ShaderMaterial).set_shader_parameter("strength", 1.3 if sim.shines_on(c.shade) else 0.5)


## Smoke and sparks over the cauldron say how hot it is.
func _show_cauldron(c: LandSim.Creature, node: Node3D, _delta: float) -> void:
	var light := node.get_node_or_null("heat") as OmniLight3D
	if light == null:
		light = OmniLight3D.new()
		light.name = "heat"
		light.light_color = Color("#ff7a2c")
		light.omni_range = 7.0
		light.position = Vector3(-0.6, 2.0, 0)
		node.add_child(light)
	light.light_energy = 0.4 + c.heat * 4.5 + sin(_time * 11.0) * 0.2
	var spot := to_3d(c.at - c.facing * 0.6, 1.7)
	if int(_time * 60.0) % maxi(3, int(26.0 - c.heat * 22.0)) == 0:
		_chunks(spot, Color("#ffb040") if c.heat > LandSim.GOOD.x else Color("#8a8090"), 2 if c.heat < LandSim.GOOD.y else 5, 1.5 + c.heat * 3.5, 0.8, 0.12 + c.heat * 0.1, Vector3.UP)


## Under the sand only a ridge is seen.
func _show_burrow(c: LandSim.Creature, node: Node3D) -> void:
	node.visible = not c.running
	if not c.running or int(_time * 60.0) % 4 != 0:
		return
	_chunks(to_3d(c.at, 0.25), Color("#e2b064"), 5, 3.0, 0.6, 0.2, Vector3.ZERO, Bits.Kind.DUST)
	var lump := MeshInstance3D.new()
	lump.mesh = HeroBody._cone(0.6, 0.14, 0.5, 6)
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#c8965a")
	lump.material_override = look
	lump.position = to_3d(c.at, -0.1)
	lump.rotation.y = _dice.randf() * TAU
	add_child(lump)
	var tween := lump.create_tween()
	tween.tween_property(lump, "position:y", 0.2, 0.1)
	tween.tween_interval(1.4)
	tween.tween_property(lump, "position:y", -0.4, 0.6)
	tween.tween_callback(lump.queue_free)


func _body_of(card: StringName) -> Node3D:
	for c: LandSim.Creature in sim.creatures:
		if c.card == card:
			return bodies[c.id]
	return null


## Her bats: a ring around the table, or a swarm that flies to the next one.
func _show_table(c: LandSim.Creature, delta: float) -> void:
	if _bats.is_empty():
		for i: int in LandSim.BATS:
			var one := RubyWaveEffects.bat(1.35)
			var mark := _mark(LandSim.BITES, RubyWaveEffects.RUBY, 0)
			mark.name = "mark"
			mark.scale = Vector3.ONE / 1.35
			one.add_child(mark)
			add_child(one)
			_bats.append(one)
			one.position = to_3d(c.at, 1.4)
		var light := OmniLight3D.new()
		light.light_color = Color("#ff3a50")
		light.omni_range = 6.5
		light.light_energy = 2.4
		light.position.y = 2.2
		bodies[c.id].add_child(light)
		var table := _mark(LandSim.TABLE, Color("#ff9aa8"), 0)
		table.position.y = 0.06
		bodies[c.id].add_child(table)
	var spots := sim.bats(c)
	for i: int in _bats.size():
		var high := 1.1 + 0.15 * sin(_time * 6.0 + i * 2.0) + (1.4 if c.running else 0.0)
		var spot := to_3d(spots[i] if not c.running else c.at + Vector2.from_angle(_time * 5.0 + i * TAU / 3.0) * 0.9, high)
		var was := _bats[i].position
		_bats[i].position = was.lerp(spot, 1.0 - exp(-(5.0 if c.running else 16.0) * delta))
		var way := _bats[i].position - was
		if Vector2(way.x, way.z).length() > 0.001:
			_bats[i].rotation.y = -Vector2(way.x, way.z).angle()
		RubyWaveEffects.flap(_bats[i], _time + i)
		(_bats[i].get_node("mark") as Node3D).global_position.y = 0.06
		_bats[i].get_node("mark").set("visible", not c.running)


func _show_wake() -> void:
	while _wake.size() < sim.wake.size():
		var mark := MeshInstance3D.new()
		var plate := HeroBody._cone(LandSim.WAKE_WIDE, LandSim.WAKE_WIDE * 0.9, 0.03, 12)
		mark.mesh = plate
		var look := _glow(RubyWaveEffects.CURL, 1.0)
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mark.material_override = look
		mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mark)
		_wake.append(mark)
	for i: int in _wake.size():
		_wake[i].visible = i < sim.wake.size()
		if _wake[i].visible:
			var w := sim.wake[i]
			_wake[i].position = to_3d(Vector2(w.x, w.y), 0.05 + 0.0015 * (i % 8))
			_wake[i].scale = Vector3.ONE * (0.75 + 0.25 * minf(1.0, w.z))
			(_wake[i].material_override as StandardMaterial3D).albedo_color.a = 0.16 * minf(1.0, w.z * 1.5)
	if not sim.wake.is_empty() and int(_time * 60.0) % 3 == 0:
		var w := sim.wake[-1]
		_chunks(to_3d(Vector2(w.x, w.y), 0.2), RubyWaveEffects.FOAM, 7, 5.0, 0.6, 0.12, Vector3.ZERO, Bits.Kind.DROP)


## A ring as wide as her note was long; the light fills it.
func _show_note(c: LandSim.Creature) -> void:
	if _note_mark == null:
		_note_mark = _mark(1.0, Color("#3fe8dc"), 0)
		_answer_mark = _mark(1.0, Color("#ffd873"), 0)
		for mark: MeshInstance3D in [_note_mark, _answer_mark]:
			add_child(mark)
			(mark.material_override as ShaderMaterial).set_shader_parameter("strength", 1.5)
	_note_mark.visible = c.tune > 0.0
	_answer_mark.visible = c.answer > 0.0
	_note_mark.position = to_3d(c.at, 0.07)
	_answer_mark.position = to_3d(c.at, 0.09)
	_note_mark.scale = Vector3.ONE * (1.2 + minf(c.voice, c.tune) * 2.2)
	_answer_mark.scale = Vector3.ONE * (1.2 + c.answer * 2.2)


## Three curtains of aurora; the lantern keeps the colour of the last one.
func _show_veils() -> void:
	if sim.veils.is_empty():
		for veil: Node3D in _veils:
			veil.queue_free()
		_veils.clear()
	for i: int in sim.veils.size():
		if i >= _veils.size():
			var made := Node3D.new()
			made.position = to_3d(sim.veils[i], 0.05)
			made.add_child(SongAuroraNightEffects.curtain(Vector3.RIGHT * 1.9, 3.6, Passives.TINTS[i], 1.0, i * 2.1))
			var light := OmniLight3D.new()
			light.light_color = Passives.TINTS[i]
			light.light_energy = 2.2
			light.omni_range = 4.5
			light.position.y = 1.2
			made.add_child(light)
			made.add_child(_mark(LandSim.VEIL_NEAR, Passives.TINTS[i], 0))
			add_child(made)
			_veils.append(made)
		_veils[i].scale.y = 1.0 + 0.08 * sin(_time * 1.7 + i * 2.0)
		_veils[i].rotation.y = 0.15 * sin(_time * 0.8 + i)
	if _plain_light == Color.BLACK:
		_plain_light = _spot.light_color
	_spot.light_color = Passives.TINTS[sim.tint] if sim.tint >= 0 else _plain_light
	_glow_light.light_color = _spot.light_color
	(_cone_mark.material_override as ShaderMaterial).set_shader_parameter("color", Passives.TINTS[sim.tint] if sim.tint >= 0 else flame.lerp(Color.WHITE, 0.2))


## Three of him, all the same: only when he bows a light says which one is real.
func _show_stage(real: HeroBody, delta: float, part: float) -> void:
	var stage := sim.stage
	if _masks.is_empty():
		for i: int in 2:
			var mask := HeroBody.new(Heroes.get_hero(&"mirello"))
			add_child(mask)
			_masks.append(mask)
		var star := OmniLight3D.new()
		star.name = "star"
		star.light_color = Color("#ffd873")
		star.omni_range = 4.0
		star.position.y = 2.6
		real.add_child(star)
		var ring := _mark(1.3, Color("#ffd873"), 0)
		ring.name = "ring"
		ring.position.y = 0.09
		real.add_child(ring)
	var all: Array[HeroBody] = [real, _masks[0], _masks[1]]
	var pose := BattleSim.Fighter.new()
	pose.health = 1.0
	for i: int in 3:
		var body := all[i]
		body.position = to_3d(stage.before[i].lerp(stage.at[i], part))
		if i > 0:
			pose.facing = (sim.at - stage.at[i]).normalized()
			body.animate(delta, pose, (stage.at[i] - stage.before[i]) / LandSim.STEP)
		var asked := stage.act == LandSim.Act.GUESS and stage.lit == i
		body.scale = Vector3.ONE * (1.0 + 0.12 * stage.held / LandSim.ANSWER if asked else 1.0)
	if _ask_mark == null:  # under the one the light asks: it fills until the answer counts
		_ask_mark = _mark(1.05, Color("#ffd873"), 0)
		add_child(_ask_mark)
	_ask_mark.visible = stage.act == LandSim.Act.GUESS and stage.lit >= 0
	if _ask_mark.visible:
		_ask_mark.position = to_3d(stage.at[stage.lit], 0.1)
		(_ask_mark.material_override as ShaderMaterial).set_shader_parameter("fill", stage.held / LandSim.ANSWER)
		(_ask_mark.material_override as ShaderMaterial).set_shader_parameter("strength", 1.6)
	_masks[0].visible = not (stage.act == LandSim.Act.END and stage.picked == 1)
	_masks[1].visible = not (stage.act == LandSim.Act.END and stage.picked == 2)
	var shown := stage.act == LandSim.Act.BOW or stage.act == LandSim.Act.END
	(real.get_node("star") as OmniLight3D).light_energy = lerpf((real.get_node("star") as OmniLight3D).light_energy, 5.0 if shown else 0.0, 1.0 - exp(-14.0 * delta))
	(real.get_node("ring") as Node3D).visible = shown


func _glass(at: Vector3) -> void:
	_chunks(at, MirrorEffects.SILVER, 34, 6.0, 0.8, 0.22, Vector3.ZERO, Bits.Kind.SLIVER)
	_ring(Vector3(at.x, 0.15, at.z), MirrorEffects.SILVER, 2.2, 0.35)


func _show_eyes(node: Node3D) -> void:
	if node.has_node("eyes"):
		return
	var eyes := Node3D.new()
	eyes.name = "eyes"
	eyes.position = Vector3(0.45, 1.75, 0)
	node.add_child(eyes)
	for side: float in [-0.13, 0.13]:
		var eye := MeshInstance3D.new()
		eye.mesh = HeroBody._ball(0.085, 8)
		eye.material_override = _glow(Color("#d8c8ff"), 2.0)
		eye.position.z = side
		eyes.add_child(eye)
	var light := OmniLight3D.new()
	light.light_color = Color("#8a5cff")
	light.light_energy = 1.2
	light.omni_range = 3.5
	eyes.add_child(light)


## It gets dark where Morvane is.
func _show_gloom(delta: float) -> void:
	var near := sim.creatures.any(func(c: LandSim.Creature) -> bool: return c.card == &"morvane" and c.here() and c.at.distance_to(sim.at) < 13.0)
	if near or _gloom > 0.0:
		_gloom = move_toward(_gloom, 1.0 if near else 0.0, delta * 0.8)
		_environment.ambient_light_energy = lerpf(0.55, 0.22, _gloom)


## The next step of the dance: a circle that fills while it waits.
func _show_dance() -> void:
	if _step_mark == null and sim.dance.is_finite():
		_step_mark = _mark(LandSim.ON_STEP, Color("#c58aff"), 0)
		add_child(_step_mark)
	if _step_mark == null:
		return
	_step_mark.visible = sim.dance.is_finite()
	if _step_mark.visible:
		_step_mark.position = to_3d(sim.dance, 0.08)
		_step_mark.scale = Vector3.ONE * (1.0 + 0.06 * sin(_time * 9.0))
		var look := _step_mark.material_override as ShaderMaterial
		look.set_shader_parameter("fill", 1.0 - sim.beat / LandSim.BEAT)
		look.set_shader_parameter("strength", 1.5)


## Rimvald's ice: the weaker a floe is, the smaller and the redder at the edge.
func _show_floes() -> void:
	if sim.floes.is_empty():
		for node: MeshInstance3D in _floes:
			node.queue_free()
		_floes.clear()
	for i: int in sim.floes.size():
		var floe := sim.floes[i]
		if i >= _floes.size():
			var quad := PlaneMesh.new()
			quad.size = Vector2.ONE * LandSim.FLOE * 2.2
			var look := ShaderMaterial.new()
			look.shader = preload("res://src/battle/fx/ground.gdshader")
			look.set_shader_parameter("kind", 6)
			look.set_shader_parameter("radius", LandSim.FLOE)
			look.set_shader_parameter("seed", i * 1.7)
			var made := MeshInstance3D.new()
			made.mesh = quad
			made.material_override = look
			made.position = to_3d(floe.at, 0.02 + 0.002 * (i % 7))
			made.rotation.y = i * 1.3
			add_child(made)
			_floes.append(made)
		var node := _floes[i]
		node.visible = floe.broken <= 0.0
		var skin := node.material_override as ShaderMaterial
		skin.set_shader_parameter("life", 0.25 + 0.75 * floe.strong)
		skin.set_shader_parameter("rim", Color("#ff4a2c", 1.0).lerp(Color("#e8fbff", 0.9), smoothstep(LandSim.CRACKS, 0.8, floe.strong)))


## Crystals of Glimra: a faint line says where each one points, light adds a colour in every one of them.
func _show_prisms(delta: float) -> void:
	if sim.prisms.is_empty():
		for parts: Array in _prisms:
			_chunks((parts[0] as Node3D).position + Vector3.UP, CrystalEffects.EMERALD, 24, 6.0, 0.8, 0.2)
			for part: Node3D in parts:
				part.queue_free()
		_prisms.clear()
	for i: int in sim.prisms.size():
		var prism := sim.prisms[i]
		if i >= _prisms.size():
			_prisms.append(_prism_parts(i))
		var gem := _prisms[i][0] as Node3D
		var line := _prisms[i][1] as MeshInstance3D
		var light := _prisms[i][2] as Node3D
		gem.position = to_3d(prism.at)
		gem.rotation.y = -prism.way
		gem.scale = gem.scale.lerp(Vector3.ONE * (1.12 if prism.lit else 1.0), 1.0 - exp(-10.0 * delta))
		(gem.get_node("lamp") as OmniLight3D).light_energy = 3.0 + sin(_time * 13.0) * 0.4 if prism.lit else 0.9
		var middle := (prism.at + prism.end) * 0.5
		var long := prism.at.distance_to(prism.end)
		for bar: Node3D in [line, light]:
			bar.position = to_3d(middle, 0.1 if bar == line else 1.15)
			bar.rotation.y = -prism.way
			bar.scale = Vector3(long, 1.0, 1.0)
		line.visible = prism.lit == 0
		(line.material_override as StandardMaterial3D).albedo_color.a = 0.16 if prism.next == LandSim.Prism.NOTHING else 0.5
		light.visible = prism.lit > 0
		for k: int in light.get_child_count():
			(light.get_child(k) as Node3D).visible = k < prism.lit
			(light.get_child(k) as Node3D).position.z = (k - (prism.lit - 1) * 0.5) * 0.17


func _prism_parts(i: int) -> Array:
	var gem := Node3D.new()
	add_child(gem)
	var tint := CrystalEffects.SPECTRUM[i]
	for k: int in 4:  # one tall, three that lean; the longest leans where the light goes
		var look := StandardMaterial3D.new()
		look.albedo_color = tint if k != 1 else Color("#f0fff8")
		look.emission_enabled = true
		look.emission = look.albedo_color
		look.emission_energy_multiplier = 0.5
		look.roughness = 0.15
		var tall: float = [2.1, 1.3, 0.9, 0.8][k]
		var lean := Node3D.new()
		lean.rotation = Vector3(0, [0.0, 0.0, 2.2, -2.2][k], 0)
		gem.add_child(lean)
		for top: bool in [false, true]:
			var piece := MeshInstance3D.new()
			piece.mesh = HeroBody._cone(tall * 0.2, 0.0, tall * 0.34, 6) if top else HeroBody._cone(tall * 0.15, tall * 0.2, tall * 0.7, 6)
			piece.material_override = look
			var out := Vector3(0, 1, 0) if k == 0 else Vector3(0.75, 1, 0).normalized()
			piece.position = out * tall * (0.87 if top else 0.35)
			piece.rotation.z = 0.0 if k == 0 else -0.64
			lean.add_child(piece)
	var lamp := OmniLight3D.new()
	lamp.name = "lamp"
	lamp.light_color = tint
	lamp.omni_range = 4.5
	lamp.position.y = 1.6
	gem.add_child(lamp)
	var line := MeshInstance3D.new()
	line.mesh = HeroBody._box(1.0, 0.02, 0.16)
	var thin := _glow(Color(tint, 0.3), 1.0)
	thin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	line.material_override = thin
	add_child(line)
	var light := Node3D.new()
	add_child(light)
	for k: int in LandSim.PRISMS:
		var ray := MeshInstance3D.new()
		ray.mesh = HeroBody._box(1.0, 0.13, 0.15)
		ray.material_override = _glow(CrystalEffects.SPECTRUM[k], 1.5)
		ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		light.add_child(ray)
	return [gem, line, light]


func _show_baits(delta: float) -> void:
	for bait: LandSim.Bait in sim.baits:
		if not _baits.has(bait):
			var node := MeshInstance3D.new()
			node.mesh = HeroBody._ball(0.2, 7)
			node.material_override = _glow(Color("#ff9fb0"), 1.6)
			node.position = to_3d(sim.at, 1.4)
			add_child(node)
			_baits[bait] = node
			create_tween().tween_property(node, "position", to_3d(bait.at, 0.2), 0.3)
	for bait: LandSim.Bait in _baits.keys():
		_baits[bait].rotation.y += delta * 2.0
		if bait not in sim.baits:
			_baits[bait].queue_free()
			_baits.erase(bait)


## Fulmi's parcels shine from afar.
func _show_parcels() -> void:
	for spot: Vector2 in sim.parcels:
		if not _parcels.has(spot):
			var node := HeroEffects.parcel_body()
			node.scale = Vector3.ONE * 1.3
			node.position = to_3d(spot, 0.4)
			var light := OmniLight3D.new()
			light.light_color = Color("#ffc46a")
			light.light_energy = 2.2
			light.omni_range = 4.5
			light.position.y = 1.2
			node.add_child(light)
			_put_beam(node)
			add_child(node)
			_parcels[spot] = node
	for spot: Vector2 in _parcels.keys():
		_parcels[spot].rotation.y += 0.01
		_parcels[spot].position.y = 0.45 + sin(_time * 3.0) * 0.08
		if spot not in sim.parcels:
			_chunks(to_3d(spot, 0.6), Color("#ffe27a"), 22, 5.0, 0.6, 0.12)
			_parcels[spot].queue_free()
			_parcels.erase(spot)


## A hot puddle with rivets that fell off somebody made of copper.
func _show_track() -> void:
	if _track == null and sim.track.is_finite():
		_track = Node3D.new()
		_track.position = to_3d(sim.track, 0.02)
		add_child(_track)
		var puddle := MeshInstance3D.new()
		puddle.mesh = HeroBody._cone(0.95, 0.95, 0.04, 11)
		puddle.material_override = _glow(Color("#ff9a4a"), 0.9)
		puddle.scale = Vector3(1.2, 1.0, 0.85)
		_track.add_child(puddle)
		for i: int in 4:
			var rivet := MeshInstance3D.new()
			rivet.mesh = HeroBody._ball(0.17, 7)
			rivet.material_override = _glow(Color("#b8683c"), 1.0)
			rivet.position = Vector3(cos(i * 1.7) * 0.7, 0.08, sin(i * 1.7) * 0.55)
			_track.add_child(rivet)
		var steam := _particles(Color("#d8f0ea"), 16, 0.5, Bits.Kind.SMOKE)
		steam.one_shot = false
		steam.lifetime = 1.6
		steam.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		steam.emission_sphere_radius = 0.5
		steam.gravity = Vector3(0, 1.6, 0)
		_track.add_child(steam)
		steam.emitting = true
		var light := OmniLight3D.new()
		light.light_color = Color("#ff9a4a")
		light.light_energy = 2.0
		light.omni_range = 4.0
		light.position.y = 1.0
		_track.add_child(light)
	elif _track and not sim.track.is_finite():
		_chunks(_track.position + Vector3.UP * 0.5, Color("#d8f0ea"), 24, 4.0, 0.9, 0.3)
		_track.queue_free()
		_track = null


func _put_beam(node: Node3D) -> void:
	var beam := MeshInstance3D.new()
	beam.mesh = HeroBody._cone(0.28, 0.02, 3.4, 8)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	look.albedo_color = Color("#ffd27a", 0.25)
	beam.material_override = look
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beam.position.y = 1.9
	node.add_child(beam)


func handle(event: Dictionary) -> void:
	match event["what"]:
		"scanned":
			_caught(sim.creatures[event["who"]])
		"alarm":
			_chunks(to_3d(event["at"], 0.4), Color("#d8d0ff"), 14, 4.0, 0.5, 0.1)
		"giggle":
			_chunks(to_3d(event["at"], 1.0), Color("#ff9a40"), 16, 4.0, 0.5, 0.1)
		"stomp":
			_ring(to_3d(event["at"], 0.15), Color("#d9a441"), 4.6, 0.45)
			_chunks(to_3d(event["at"], 0.2), Color("#6d6690"), 30, 7.0, 0.8, 0.22)
		"crash":
			_ring(to_3d(event["at"], 0.15), Color("#9a6e44"), 3.0, 0.35)
			_chunks(to_3d(event["at"], 0.8), Color("#7fb444"), 26, 6.0, 0.8, 0.2)
			_chunks(to_3d(event["at"], 0.4), Color("#6a4630"), 22, 7.0, 0.7, 0.22)
		"rammed":
			_ring(to_3d(event["at"], 0.3), Color("#ff6a4a"), 2.4, 0.3)
			_chunks(to_3d(event["at"], 0.8), Color("#6a4630"), 20, 6.0, 0.6, 0.2)
		"snort":
			_chunks(to_3d(event["at"], 1.0), Color("#e8dcc8"), 14, 4.0, 0.6, 0.2)
		"boiled_over":
			_chunks(to_3d(event["at"], 1.6), Color("#ff6a20"), 46, 7.0, 0.9, 0.24)
			_ring(to_3d(event["at"], 0.2), Color("#ff7a2c"), LandSim.SPLASH, 0.5)
			_flash_at(to_3d(event["at"], 2.0), Color("#ff7a2c"), 9.0)
		"burrow", "surface":
			_chunks(to_3d(event["at"], 0.4), Color("#e2b064"), 26, 5.0, 0.8, 0.35, Vector3.ZERO, Bits.Kind.DUST)
			_chunks(to_3d(event["at"], 0.3), Color("#9a6a3a"), 16, 6.0, 0.7, 0.2)
			_ring(to_3d(event["at"], 0.15), Color("#e2b064"), 2.4, 0.4)
		"parried":
			_ring(to_3d(event["at"], 0.3), Color("#ffb52e"), 2.6, 0.35)
			_chunks(to_3d(event["at"], 1.6), Color("#ffe08a"), 26, 6.0, 0.6, 0.16)
			_flash_at(to_3d(event["at"], 2.0), Color("#ffd060"), 8.0)
		"punched":
			_ring(to_3d(event["at"], 0.3), Color("#ff6a2a"), 2.0, 0.3)
			_chunks(to_3d(event["at"], 1.0), Color("#ffb52e"), 18, 6.0, 0.5, 0.16)
			for c: LandSim.Creature in sim.creatures:
				if c.card == &"tarkana" and bodies.has(c.id):
					(bodies[c.id] as HeroBody).strike(0.3, 0.6)
		"step_made":
			_ring(to_3d(event["at"], 0.15), Color("#c58aff"), 2.0, 0.35)
			_chunks(to_3d(event["at"], 0.3), Color("#e8ccff"), 16, 4.0, 0.7, 0.14)
		"in_tune":
			_ring(to_3d(event["at"], 0.2), Color("#3fe8dc"), 4.5, 0.5)
			_ring(to_3d(event["at"], 0.3), Color.WHITE, 3.0, 0.4)
			_chunks(to_3d(event["at"], 1.2), Color("#8af4ec"), 24, 5.0, 0.8, 0.16)
		"false_note":
			_ring(to_3d(event["at"], 0.2), Color("#ff6a5a"), 2.2, 0.3)
		"dipped":
			_ring(to_3d(event["at"], 0.15), Passives.TINTS[event["tint"]], 2.2, 0.4)
			_chunks(to_3d(event["at"], 1.2), Passives.TINTS[event["tint"]], 22, 4.0, 0.8, 0.16)
		"painted":
			_ring(to_3d(event["at"], 0.2), Passives.TINTS[event["tint"]], 3.0, 0.5)
			_chunks(to_3d(event["at"], 1.5), Passives.TINTS[event["tint"]], 40, 6.0, 0.9, 0.18)
			_flash_at(to_3d(event["at"], 2.0), Passives.TINTS[event["tint"]], 8.0)
		"bows":
			_chunks(to_3d(event["at"], 1.6), Color("#ffd873"), 18, 3.5, 0.7, 0.16, Vector3.UP, Bits.Kind.STAR)
			(_body_of(&"mirello") as HeroBody).strike(0.7, 0.35)
		"unmasked":
			_ring(to_3d(event["at"], 0.15), Color("#ffd873"), 3.0, 0.5)
			_chunks(to_3d(event["at"], 1.5), Color("#ffd873"), 30, 6.0, 0.9, 0.18, Vector3.ZERO, Bits.Kind.STAR)
			_flash_at(to_3d(event["at"], 2.0), Color("#ffd873"), 7.0)
		"only_glass":
			_glass(to_3d(event["at"], 1.0))
			_chunks(to_3d(event["real"], 1.8), Color("#ffd873"), 12, 3.0, 0.6, 0.14, Vector3.UP, Bits.Kind.STAR)
		"bitten":
			_ring(to_3d(event["at"], 0.3), RubyWaveEffects.RUBY, 2.0, 0.3)
			_chunks(to_3d(event["at"], 1.0), RubyWaveEffects.RUBY, 16, 5.0, 0.5, 0.14, Vector3.ZERO, Bits.Kind.SLIVER)
		"too_bright", "course":
			_ring(to_3d(event["at"], 0.2), RubyWaveEffects.RUBY, 2.8, 0.4)
			_chunks(to_3d(event["at"], 1.2), RubyWaveEffects.RUBY if event["what"] == "course" else RubyWaveEffects.WINE, 34, 6.0, 0.8, 0.2, Vector3.ZERO, Bits.Kind.SLIVER)
		"sits_down":
			_chunks(to_3d(event["at"], 1.0), RubyWaveEffects.RUBY, 20, 4.0, 0.6, 0.16, Vector3.ZERO, Bits.Kind.SLIVER)
		"ready", "race":
			_ring(to_3d(event["at"], 0.15), RubyWaveEffects.CURL, 2.6, 0.4)
			_chunks(to_3d(event["at"], 0.4), RubyWaveEffects.FOAM, 30, 7.0, 0.8, 0.14, Vector3.UP, Bits.Kind.DROP)
		"into_smoke":
			_chunks(to_3d(event["at"], 0.9), Color("#2a1c46"), 34, 4.5, 0.8, 0.34, Vector3.ZERO, Bits.Kind.DUST)
			_ring(to_3d(event["at"], 0.15), Color("#8a5cff"), 2.0, 0.35)
		"eyes":
			_chunks(to_3d(event["at"], 1.6), Color("#d8c8ff"), 8, 2.5, 0.5, 0.12)
		"scares":
			_ring(to_3d(event["at"], 0.3), Color("#8a5cff"), 3.0, 0.4)
			_chunks(to_3d(event["at"], 1.2), Color("#2a1c46"), 30, 7.0, 0.7, 0.3, Vector3.ZERO, Bits.Kind.DUST)
		"prism_points":
			_ring(to_3d(event["at"], 0.2), CrystalEffects.EMERALD, 1.6, 0.3)
			_chunks(to_3d(event["at"], 1.4), Color("#e8fff6"), 12, 3.0, 0.5, 0.12)
		"ice_cracks":
			_chunks(to_3d(event["at"], 0.2), Color("#e8fbff"), 12, 3.0, 0.5, 0.14)
		"ice_broke":
			_chunks(to_3d(event["at"], 0.3), Color("#bfeaff"), 34, 6.0, 0.9, 0.24)
			_ring(to_3d(event["at"], 0.2), Color("#d8f6ff"), 2.6, 0.4)
		"huff":
			_chunks(to_3d(event["at"], 0.4), Color("#7a3cf0"), 16, 4.0, 0.6, 0.14)
		"red_handed":
			_ring(to_3d(event["at"], 0.2), Color("#ffe08a"), 2.4, 0.35)
			_flash_at(to_3d(event["at"], 2.0), Color("#ffe08a"), 7.0)
		"robbed":
			_chunks(to_3d(event["at"], 1.0), Color("#9a48ff"), 20, 5.0, 0.6, 0.14)
		"lamp":
			_pillar(to_3d(event["at"]), Color("#ffb449"), 0.7, 5.0, 0.8)
			_flash_at(to_3d(event["at"], 2.0), Color("#ffb449"), 6.0)


## The echo flies into the lantern.
func _caught(c: LandSim.Creature) -> void:
	var color := Cards.get_card(c.card).color()
	var spot := to_3d(c.at)
	_pillar(spot, color, 1.0, 9.0, 1.1)
	_pillar(spot, Color("#ffe2a0"), 0.6, 11.0, 0.8)
	_ring(spot + Vector3.UP * 0.2, color, 3.2, 0.5)
	_chunks(spot + Vector3.UP, color, 50, 7.0, 1.1, 0.14)
	_flash_at(spot + Vector3.UP * 2.0, color, 9.0)
	_signs[c.id].queue_free()
	for bat: Node3D in _bats:
		bat.queue_free()
	_bats.clear()
	if c.card == &"umbrelle" and _shade:
		_shade.queue_free()
		_shade_ring.queue_free()
	var node := bodies[c.id]
	bodies.erase(c.id)
	var tween := create_tween().set_parallel()
	tween.tween_property(node, "position", to_3d(sim.at, 1.6), 0.6).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_BACK)
	tween.tween_property(node, "scale", Vector3.ONE * 0.03, 0.6).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(node.queue_free)


func _vanish(c: LandSim.Creature) -> void:
	_chunks(to_3d(c.at, 1.0), Color("#7a5cc0"), 40, 4.0, 1.2, 0.14)
	_signs[c.id].queue_free()
	bodies[c.id].queue_free()
	bodies.erase(c.id)


## The spot of the land under a point of the screen.
func ground_at(point: Vector2) -> Vector2:
	var from := camera.project_ray_origin(point)
	var way := camera.project_ray_normal(point)
	if way.y > -0.01:
		return sim.at
	var hit := from + way * (-from.y / way.y)
	return Vector2(hit.x, hit.z)


func _move_camera(delta: float) -> void:
	var size := get_viewport().get_visible_rect().size
	var away := NEAR * maxf(1.0, 1.6 / (size.x / maxf(size.y, 1.0)))
	var middle := to_3d(sim.at + (sim.beam * 2.0 if sim.light_on else sim.facing * 0.8))
	if sim.stage and sim.stage.middle.distance_to(sim.at) < 12.0:  # all three of him have to be seen
		middle = middle.lerp(to_3d(sim.stage.middle + Vector2(0, -1.2)), 0.6)
	_look_at = _look_at.lerp(middle, 1.0 - exp(-4.0 * delta) if delta < 1.0 else 1.0)
	camera.position = _look_at + Vector3(0, sin(TILT), cos(TILT)) * away
	camera.look_at(_look_at)


# --- building

func _light() -> void:
	_environment.background_mode = Environment.BG_COLOR
	_environment.background_color = Color("#17132f")
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_color = Color("#8088d8")
	_environment.ambient_light_energy = 0.55
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.glow_intensity = 0.7
	_environment.fog_enabled = true
	_environment.fog_light_color = Color("#241c46")
	_environment.fog_density = 0.012
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_sun.light_color = Color("#a9bdff")
	_sun.light_energy = 0.62
	_sun.directional_shadow_max_distance = 48.0
	add_child(_sun)
	_sun.look_at_from_position(Vector3(-10, 17, 5), Vector3.ZERO)


func _color_at(spot: Vector2) -> Color:
	var color := GROUND
	for id: StringName in LandSim.PLACES:
		color = color.lerp(GROUNDS[id], smoothstep(11.0, 5.0, spot.distance_to(LandSim.PLACES[id])))
	color = color.lerp(Color("#8a7390"), smoothstep(5.5, 3.5, spot.distance_to(LandSim.START)) * 0.6)
	return color


## Flat where one can walk, hills around, a cliff on the side of the camera.
func _height(spot: Vector2) -> float:
	var out := Vector2(maxf(0.0, absf(spot.x) - LandSim.HALF.x), maxf(0.0, -spot.y - LandSim.HALF.y))
	var hill := out.length()
	var rough := sin(spot.x * 0.9 + spot.y * 1.7) * cos(spot.y * 0.8 - spot.x * 0.4)
	var low := maxf(0.0, spot.y - LandSim.HALF.y - 1.0)
	var pond := smoothstep(LandSim.POND.z, LandSim.POND.z - 2.0, spot.distance_to(Vector2(LandSim.POND.x, LandSim.POND.y)))
	return hill * 0.75 + (rough * hill * 0.22 if hill > 0.0 else -absf(rough) * 0.10) - low * 1.6 - pond * 0.35


func _ground() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var size := 1.75
	var wide := int((LandSim.HALF.x + EDGE) * 2.0 / size)
	var deep := int((LandSim.HALF.y + EDGE) * 2.0 / size)
	for i: int in wide:
		for j: int in deep:
			var c: Array[Vector3] = []
			for o: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var spot := Vector2((i + o.x) * size - LandSim.HALF.x - EDGE, (j + o.y) * size - LandSim.HALF.y - EDGE)
				c.append(Vector3(spot.x, _height(spot), spot.y))
			var color := _color_at(Vector2(c[0].x, c[0].z))
			for t: Array in [[0, 1, 2], [0, 2, 3]]:
				var shade := color * _dice.randf_range(0.86, 1.1)
				for k: int in t:
					st.set_color(shade)
					st.add_vertex(c[k])
	st.generate_normals()
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.roughness = 1.0
	st.set_material(look)
	var ground := MeshInstance3D.new()
	ground.mesh = st.commit()
	add_child(ground)
	var water := MeshInstance3D.new()
	water.mesh = HeroBody._cone(LandSim.POND.z - 0.4, LandSim.POND.z - 0.4, 0.02, 24)
	var wet := StandardMaterial3D.new()
	wet.albedo_color = Color("#3f9fd0b0")
	wet.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wet.roughness = 0.15
	wet.metallic_specular = 0.9
	wet.emission_enabled = true
	wet.emission = Color("#123a60")
	water.material_override = wet
	water.position = Vector3(LandSim.POND.x, -0.06, LandSim.POND.y)
	add_child(water)


func _thing(what: String, at: Vector2, size: float, turn := 0.0) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = _things[what]
	node.position = to_3d(at, -0.05)
	node.scale = Vector3.ONE * size
	node.rotation.y = turn
	node.set_meta("size", size)
	add_child(node)
	return node


func _plants() -> void:
	for i: int in sim.rocks.size():
		var rock := sim.rocks[i]
		if i == 0:
			_thing("foot", Vector2(rock.x, rock.y), 1.0)
		else:
			_thing("rock_b" if i % 3 == 0 else "rock_a", Vector2(rock.x, rock.y), rock.z * 0.95, i * 1.9)
	for tree: Vector3 in sim.trees:
		var at := Vector2(tree.x, tree.y)
		var burnt := minf(at.distance_to(LandSim.PLACES[&"zgliszcz"]), at.distance_to(LandSim.PLACES[&"iskrak"])) < 10.0
		_trees.append(_thing("burnt" if burnt else ("plum" if _dice.randf() < 0.4 else "pine"), at, _dice.randf_range(0.85, 1.15), _dice.randf() * TAU))
	for i: int in sim.lamps.size():
		var at := Vector2(sim.lamps[i].x, sim.lamps[i].y)
		_thing("lamp", at, 1.0)
		var shine := _thing("lamp_light", at, 1.0)
		var light := OmniLight3D.new()
		light.light_color = Color("#ffa550")
		light.light_energy = 3.0
		light.omni_range = 7.0
		light.position = to_3d(at, 2.6) + Vector3(0.8, 0, 0)
		add_child(light)
		_lamps.append([shine, light])
	# small things, many at once
	var spots: Dictionary[String, Array] = {"grass": [], "flower": [], "mushroom": [], "reed": [], "pine": []}
	for bush: Vector3 in sim.bushes:
		for i: int in 26:
			var off := Vector2.from_angle(i * 2.4) * sqrt(i / 26.0) * bush.z
			spots["grass"].append([Vector2(bush.x, bush.y) + off, 2.1])
	for i: int in 900:
		var at := Vector2(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1)) * LandSim.HALF
		var in_pond := at.distance_to(Vector2(LandSim.POND.x, LandSim.POND.y)) - LandSim.POND.z
		if in_pond < 0.0 or at.distance_to(LandSim.PLACES[&"zgliszcz"]) < 7.0:
			continue
		if in_pond < 1.2:
			spots["reed"].append([at, 0.8])
		elif at.distance_to(LandSim.PLACES[&"switka"]) < 7.0 and i % 4 == 0:
			spots["mushroom"].append([at, _dice.randf_range(0.7, 1.7)])
		elif at.distance_to(LandSim.PLACES[&"szkwalia"]) < 7.0 and i % 2 == 0:
			spots["flower"].append([at, 1.3])
		else:
			spots["grass"].append([at, _dice.randf_range(0.7, 1.2)])
	for i: int in 24:
		spots["reed"].append([Vector2(LandSim.POND.x, LandSim.POND.y) + Vector2.from_angle(i * 0.262 + _dice.randf() * 0.15) * (LandSim.POND.z - 0.3), 0.9])
	for i: int in 150:  # the forest on the hills around
		var at := Vector2(_dice.randf_range(-1, 1) * (LandSim.HALF.x + EDGE - 1.0), _dice.randf_range(-1, 1) * (LandSim.HALF.y + EDGE - 1.0))
		if (absf(at.x) > LandSim.HALF.x + 1.5 and at.y < LandSim.HALF.y) or at.y < -LandSim.HALF.y - 1.5:
			spots["pine"].append([at, _dice.randf_range(0.9, 1.7)])
	for what: String in spots:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = _things[what]
		many.instance_count = spots[what].size()
		for i: int in spots[what].size():
			var at: Vector2 = spots[what][i][0]
			var turn := Basis(Vector3.UP, _dice.randf() * TAU).scaled(Vector3.ONE * float(spots[what][i][1]))
			many.set_instance_transform(i, Transform3D(turn, Vector3(at.x, _height(at) - 0.02, at.y)))
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)


func _creature(c: LandSim.Creature) -> void:
	var color := Cards.get_card(c.card).color()
	if c.wisp:
		var ball := MeshInstance3D.new()
		ball.mesh = HeroBody._ball(0.24, 8)
		ball.material_override = _glow(color, 2.6)
		var light := OmniLight3D.new()
		light.light_color = color
		light.light_energy = 2.0
		light.omni_range = 4.5
		ball.add_child(light)
		add_child(ball)
		_trail(ball, color, 0.0, 0.35)
		bodies[c.id] = ball
	else:
		var body := HeroBody.new(Heroes.get_hero(c.card))
		add_child(body)
		bodies[c.id] = body
		var pose := BattleSim.Fighter.new()
		pose.health = 1.0
		_poses[c.id] = pose
	_signs[c.id] = _mark(0.8 if c.wisp else 1.25, color, 0)
	add_child(_signs[c.id])


func _keeper() -> void:
	keeper = HeroBody.keeper(coat, flame, who)
	_me.health = 1.0
	add_child(keeper)
	_spot.light_color = flame.lerp(Color.WHITE, 0.25)
	_spot.spot_range = 14.0
	_spot.spot_attenuation = 0.35
	_spot.spot_angle_attenuation = 0.6
	_spot.spot_angle = rad_to_deg(LandSim.WIDE) + 5.0
	_spot.light_energy = 0.0
	add_child(_spot)
	_glow_light.light_color = flame
	_glow_light.omni_range = 5.5
	add_child(_glow_light)
	_cone_mark = _mark(LandSim.REACH, flame.lerp(Color.WHITE, 0.2), 1)
	var look := _cone_mark.material_override as ShaderMaterial
	look.set_shader_parameter("half_angle", LandSim.WIDE)
	look.set_shader_parameter("strength", 0.3)
	add_child(_cone_mark)
	_noise_mark = _mark(1.0, Color("#cfd4ff"), 0)
	(_noise_mark.material_override as ShaderMaterial).set_shader_parameter("strength", 0.17)
	add_child(_noise_mark)
