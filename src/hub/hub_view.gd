class_name HubView
extends EffectsView
## Shows a HubSim: the town at night on the back of the colossus, which walks; the land passes far below.
## The model with all buildings: tools/blender/make_hub.py.

const TOWN := preload("res://assets/models/hub.glb")
const TILT := 50.0
const AWAY := 17.5
## How long the first look at the whole town takes.
const FLIGHT := 3.4
const BELOW := -36.0
const LENGTH := 260.0
## Warm lights: x, height, y, reach, energy.
const LIGHTS: Array[Array] = [
	[Vector3(-7.4, 2.4, -7.0), 7.5, 3.2], [Vector3(0.6, 1.8, -8.6), 6.5, 2.8], [Vector3(8.8, 3.6, -7.6), 7.0, 2.6], [Vector3(-14.0, 2.7, 0.8), 7.0, 2.4],
	[Vector3(14.2, 3.0, 0.6), 8.0, 2.8], [Vector3(-8.0, 3.4, 7.2), 7.0, 2.2], [Vector3(0.0, 3.4, 7.3), 7.0, 2.0],
]

var sim: HubSim
var keeper: HeroBody
var who := Trade.KEEPERS[0]
var coat := Color("#2596a0")
var flame := Color("#ffc65a")
## The land where the colossus stands.
var over: StringName = Lands.VALLEY
## Everybody who can be talked to, by the id of their spot.
var people: Dictionary[StringName, Array] = {}
var walkers: Dictionary[StringName, HeroBody] = {}
var _poses: Dictionary[StringName, BattleSim.Fighter] = {}
var _parts: Dictionary[String, MeshInstance3D] = {}
var _me := BattleSim.Fighter.new()
var _glow_light := OmniLight3D.new()
var _fire := OmniLight3D.new()
var _lamps: Array[OmniLight3D] = []
var _places: Array[Array] = []
var _land := Node3D.new()
var _ring_mark: MeshInstance3D
## What may stand between the camera and the keeper: node, place, half of its width, how far behind it one is hidden.
var _covers: Array[Array] = []
var _look_at := Vector3.ZERO
var _view := 0.0
var _flight := 0.0
var _time := 0.0


func _init(town: HubSim, fly_in := false) -> void:
	sim = town
	_flight = FLIGHT if fly_in else 0.0


func _ready() -> void:
	_dice.seed = 4
	_flash.visible = false
	add_child(_flash)
	_light()
	_town()
	_below()
	keeper = HeroBody.keeper(coat, flame, who)
	_me.health = 1.0
	add_child(keeper)
	_glow_light.light_color = flame
	_glow_light.omni_range = 5.0
	_glow_light.light_energy = 1.5
	add_child(_glow_light)
	for one: HubSim.Walker in sim.walkers:
		var body := HeroBody.new(Heroes.get_hero(one.id))
		var pose := BattleSim.Fighter.new()
		pose.health = 1.0
		walkers[one.id] = body
		_poses[one.id] = pose
		add_child(body)
	_ring_mark = _mark(1.0, UiTheme.GOLD, 0)
	_ring_mark.visible = false
	add_child(_ring_mark)
	add_child(camera)
	camera.fov = 42.0
	camera.far = 320.0
	camera.current = true
	_look_at = to_3d(sim.at)
	Settings.events.graphics_changed.connect(_apply_quality)
	_apply_quality()
	show_state(0.0, 1.0)


func _apply_quality() -> void:
	super()
	for lamp: OmniLight3D in _lamps:
		lamp.queue_free()
	_lamps.clear()
	for i: int in [3, 5, 8][Settings.quality]:
		var lamp := OmniLight3D.new()
		lamp.light_color = Color("#ffab5a")
		lamp.light_energy = 0.0
		add_child(lamp)
		_lamps.append(lamp)


## Puts somebody of the market in their place.
func stand(id: StringName, body: Node3D, at: Vector2, turn: float) -> void:
	body.position = to_3d(at, 0.06)
	body.rotation.y = deg_to_rad(turn)
	add_child(body)
	if not people.has(id):
		people[id] = []
	people[id].append(body)


## Those who live in a kingdom have built their part of the town on its terrace; the light stands over `bright`.
func add_district(land: StringName, bright: Vector3) -> void:
	var at := HubSim.TERRACES[Lands.terrace(land)]
	var model := (load("res://assets/models/%s_district.glb" % land) as PackedScene).instantiate()
	for node: Node in model.find_children("*", "MeshInstance3D", true, false):
		StoneLook.dress(node as MeshInstance3D)
	model.position = to_3d(at, 0.06)
	add_child(model)
	_places.append([to_3d(at + Vector2(bright.x, bright.y), bright.z), 6.5, 3.4])


## The fountain of the Nerai: jets, rings and glowing bubbles that fly over the town.
func fountain() -> void:
	var at := to_3d(HubSim.TERRACES[Lands.terrace(Lands.NERETH)] + Vector2(0.55, 1.55), 1.3)
	UiSound.play("surf", -4.0, 1.3)
	var tween := create_tween()
	for i: int in 26:
		tween.tween_callback(_jet.bind(at, i))
		tween.tween_interval(0.14)


func _jet(at: Vector3, i: int) -> void:
	_chunks(at, Color("#d8fbff"), 22, 9.0 + 1.5 * sin(i * 0.9), 1.1, 0.17, Vector3.UP, Bits.Kind.DROP)
	if i % 4 == 0:
		_ring(at - Vector3.UP * 1.1, Color("#7ff0e4"), 2.6, 0.7)
		_flash_at(at + Vector3.UP * 1.5, Color("#8af0ff"), 5.0)
	if i % 2 == 0:
		UiSound.play("surf", -22.0, 2.0)
		_bubble(at)


func _bubble(from: Vector3) -> void:
	var bubble := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = _dice.randf_range(0.16, 0.42)
	ball.height = ball.radius * 2.0
	ball.radial_segments = 16
	ball.rings = 8
	bubble.mesh = ball
	var color: Color = [Color("#8af0ec"), Color("#ffc9f2"), Color("#b8a8ff")][_dice.randi() % 3]
	var look := ShaderMaterial.new()
	look.shader = preload("res://src/hub/bubble.gdshader")
	look.set_shader_parameter("color", color)
	bubble.material_override = look
	bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bubble.position = from
	add_child(bubble)
	var long := _dice.randf_range(3.0, 5.0)
	var tween := create_tween()
	tween.tween_property(bubble, "position", from + Vector3(_dice.randf_range(-2.0, 7.0), _dice.randf_range(4.0, 7.5), _dice.randf_range(-3.0, 3.0)), long).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_SINE)
	tween.parallel().tween_property(bubble, "scale", Vector3.ONE * 1.25, long).from(Vector3.ONE * 0.2).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	tween.tween_callback(func() -> void:
		_chunks(bubble.position, color, 8, 2.5, 0.4, 0.08, Vector3.ZERO, Bits.Kind.DROP)
		bubble.queue_free())


## Rockets over the forge, one after another.
func fireworks() -> void:
	var tween := create_tween()
	for i: int in 9:
		tween.tween_callback(_rocket.bind(i))
		tween.tween_interval(0.32)


func _rocket(i: int) -> void:
	var from := to_3d(HubSim.TERRACES[0] + Vector2(_dice.randf_range(-1.6, 0.2), -2.2), 1.2)
	var to := from + Vector3(_dice.randf_range(-5.0, 2.5), _dice.randf_range(3.0, 5.5), _dice.randf_range(-3.5, -0.5))
	var color: Color = Elements.COLORS[Elements.Kind.FIRE + i % 6]
	_chunks(from, Color("#ffd8a0"), 10, 2.5, 0.5, 0.2, Vector3.DOWN)
	UiSound.play("rise", -12.0, 1.5)
	var spark := MeshInstance3D.new()
	spark.mesh = HeroBody._cone(0.10, 0.0, 0.4, 6)
	spark.material_override = _glow(Color("#ffe6b0"), 3.0)
	spark.position = from
	add_child(spark)
	var tween := create_tween()
	tween.tween_property(spark, "position", to, 0.55).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_callback(func() -> void:
		spark.queue_free()
		_chunks(to, color, 60, 7.5, 1.1, 0.20)
		_chunks(to, color.lightened(0.6), 24, 4.0, 0.9, 0.16)
		_flash_at(to, color, 7.0)
		UiSound.play("slam", -14.0, 1.6))


## New clothes from the tailor.
func dress(person: StringName, new_coat: Color, new_flame: Color) -> void:
	who = person
	coat = new_coat
	flame = new_flame
	keeper.queue_free()
	keeper = HeroBody.keeper(coat, flame, who)
	add_child(keeper)
	_glow_light.light_color = flame


## Is the first look at the town over?
func landed() -> bool:
	return _flight <= 0.0


func skip_flight() -> void:
	_flight = minf(_flight, 0.7)


func show_state(delta: float, part: float) -> void:
	_time += delta
	_flight = maxf(0.0, _flight - delta)
	var spot := sim.before.lerp(sim.at, part)
	keeper.position = to_3d(spot, 0.06)
	_me.facing = sim.facing
	keeper.animate(delta, _me, (sim.at - sim.before) / HubSim.STEP)
	_glow_light.position = keeper.lantern() + Vector3.UP * 0.25
	for one: HubSim.Walker in sim.walkers:
		var body := walkers[one.id]
		body.position = to_3d(one.before.lerp(one.at, part), 0.06)
		_poses[one.id].facing = one.facing
		body.animate(delta, _poses[one.id], (one.at - one.before) / HubSim.STEP)
	for i: int in 7:  # the fire
		var tongue := _parts["flame_%d" % i]
		tongue.scale = Vector3(1.0 + 0.10 * sin(_time * 9.0 + i * 2.0), 1.0 + 0.20 * sin(_time * 7.0 + i * 1.7) + 0.08 * sin(_time * 17.0 + i), 1.0 + 0.10 * sin(_time * 8.0 + i))
		tongue.rotation = Vector3(0.10 * sin(_time * 5.0 + i), _time * 0.5 + i, 0.12 * sin(_time * 4.3 + i * 1.3))
	_fire.light_energy = 5.0 + 0.5 * sin(_time * 9.0) + 0.3 * sin(_time * 21.0)
	# the steps of the colossus
	var beat := _time / Colossus.STEP_SECONDS * TAU * 2.0
	_parts["bell"].rotation = Vector3(0.05 * sin(_time * 1.3), 0, 0.10 * sin(beat * 0.5))
	_parts["neck"].rotation = Vector3(0.0, sin(_time * 0.27) * 0.03, sin(beat - 0.7) * 0.012)
	_parts["head"].rotation = Vector3(sin(_time * 0.43) * 0.04, sin(_time * 0.31 - 0.6) * 0.12, sin(beat - 1.3) * 0.03)
	_land.position = Vector3(-fposmod(_time * 6.5, LENGTH), BELOW - sin(beat) * 0.35, 0)
	for cover: Array in _covers:
		var off: Vector2 = cover[1] - spot
		var hides := absf(off.x) < float(cover[2]) and off.y > 0.3 and off.y < float(cover[3])
		var node := cover[0] as MeshInstance3D
		StoneLook.fade(node, move_toward(float(node.get_meta("faded", 0.0)), 0.68 if hides else 0.0, delta * 3.5))
	_move_camera(delta)
	_choose_lamps()


## A ring of light under what the keeper can talk to.
func mark(at: Vector2, on: bool, wide := 0.9) -> void:
	_ring_mark.visible = on
	_ring_mark.position = to_3d(at, 0.14)
	_ring_mark.scale = Vector3.ONE * (wide + 0.05 * sin(_time * 4.0))


## Where a point over somebody's head is on the screen.
func on_screen(at: Vector2, up: float) -> Vector2:
	return camera.unproject_position(to_3d(at, up))


## Only the nearest lanterns really light the ground: a phone cannot do all at once.
func _choose_lamps() -> void:
	var near := Vector3(_look_at.x, 0, _look_at.z)
	_places.sort_custom(func(a: Array, b: Array) -> bool: return near.distance_squared_to(a[0]) < near.distance_squared_to(b[0]))
	for i: int in _lamps.size():
		var place := _places[i]
		var at: Vector3 = place[0]
		_lamps[i].position = at
		_lamps[i].omni_range = place[1]
		var last: float = near.distance_to(_places[_lamps.size()][0])
		_lamps[i].light_energy = float(place[2]) * smoothstep(0.0, 2.5, last - near.distance_to(at))


func _move_camera(delta: float) -> void:
	var size := get_viewport().get_visible_rect().size
	var narrow := maxf(1.0, 1.6 / (size.x / maxf(size.y, 1.0)))
	var middle := to_3d(sim.at + sim.facing * 0.6, 0.4)
	_look_at = _look_at.lerp(middle, 1.0 - exp(-4.0 * delta))
	# close to the neck the camera goes down and looks at the one who carries the town
	_view = lerpf(_view, smoothstep(5.0, 1.6, sim.at.distance_to(HubSim.LOOKOUT)), 1.0 - exp(-2.2 * delta))
	var tilt := deg_to_rad(lerpf(TILT, 17.0, _view))
	var turn := deg_to_rad(lerpf(0.0, -38.0, _view))
	var from := _look_at + Vector3(0, sin(tilt), cos(tilt)).rotated(Vector3.UP, turn) * AWAY * narrow * lerpf(1.0, 0.72, _view)
	var to := _look_at + Vector3(4.2, 3.4, -3.0) * _view
	if _flight > 0.0:  # from far away, where the whole town is seen
		var t := smoothstep(0.0, 1.0, clampf(_flight / (FLIGHT - 0.7), 0.0, 1.0))
		from = from.lerp(Vector3(-6.0 + 9.0 * t, 30.0, 47.0 * narrow), t)
		to = to.lerp(Vector3(5.0, -1.0, 0.0), t)
	from += Vector3(0.06 * sin(_time * 0.6), 0.10 * sin(_time / Colossus.STEP_SECONDS * TAU * 2.0), 0.0)
	camera.position = from
	camera.look_at(to)


# --- building

func _light() -> void:
	var sky_look := ShaderMaterial.new()
	sky_look.shader = preload("res://src/world/night_sky.gdshader")
	sky_look.set_shader_parameter("moon_dir", Vector3(0.42, 0.24, -0.8))
	sky_look.set_shader_parameter("ember", 1.0 if over == Lands.CYNDRA else 0.0)
	var sky := Sky.new()
	sky.sky_material = sky_look
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	_environment.background_mode = Environment.BG_SKY
	_environment.sky = sky
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_color = Color("#9c93cc")
	_environment.ambient_light_energy = 0.55
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.glow_intensity = 0.6
	_environment.fog_enabled = true
	_environment.fog_light_color = Color("#4a1c34") if over == Lands.CYNDRA else Color("#2a1f4c")
	_environment.fog_density = 0.0016
	_environment.fog_height = -9.0
	_environment.fog_height_density = 0.045
	_environment.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_sun.light_color = Color("#a9bdff")
	_sun.light_energy = 0.7
	_sun.directional_shadow_max_distance = 46.0
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	add_child(_sun)
	_sun.look_at_from_position(Vector3(-9, 15, 7), Vector3.ZERO)
	_fire.light_color = Color("#ff9a3c")
	_fire.omni_range = 11.0
	_fire.position = Vector3(0, 2.6, 0)
	add_child(_fire)
	for one: Array in LIGHTS:
		_places.append(one.duplicate())
	for lamp: Vector2 in HubSim.LAMPS:
		_places.append([to_3d(lamp, 2.5), 6.5, 2.4])


func _town() -> void:
	var town := TOWN.instantiate()
	add_child(town)
	for node: Node in town.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		var id := String(part.name)
		_parts[id] = part
		StoneLook.dress(part)
		if id.begins_with("ground") or id.begins_with("cliff") or id.begins_with("flame"):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i: int in HubSim.HOUSES.size():
		var house := HubSim.HOUSES[i]
		_covers.append([_parts["house_%d" % i], Vector2(house.x, house.y), 2.1, 4.3])
	_covers.append([_parts["tree"], HubSim.PLACES[&"tree"], 3.4, 5.4])
	_covers.append([_parts["tent"], HubSim.PLACES[&"tent"], 2.9, 6.0])
	_covers.append([_parts["tower"], HubSim.PLACES[&"tower"], 2.3, 7.0])
	_covers.append([_parts["stall"], HubSim.PLACES[&"stall"], 3.2, 4.0])


## The valley far below: hills with pointed trees in the mist. Repeats every LENGTH meters.
func _below() -> void:
	add_child(_land)
	var noise := FastNoiseLite.new()
	noise.frequency = 1.0
	var high := func(x: float, z: float) -> float:
		var a := x / LENGTH * TAU
		return 15.0 * noise.get_noise_3d(cos(a) * 3.0, sin(a) * 3.0, z * 0.022) + maxf(0.0, -z - 70.0) * 0.16
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var size := 13.0
	for i: int in int(LENGTH / size):
		for j: int in 19:
			var c: Array[Vector3] = []
			for o: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
				var x := (i + o.x) * size
				var z := 60.0 - (j + o.y) * size
				c.append(Vector3(x, high.call(x, z), z))
			for t: Array in [[0, 3, 2], [0, 2, 1]]:
				var low := (c[t[0]].y + c[t[1]].y + c[t[2]].y) / 3.0
				if over == Lands.CYNDRA:
					st.set_color(Color("#ff6a1c").lerp(Color("#ffb040"), _dice.randf()) if low < -2.2 else Color("#3a2634").lerp(Color("#5c3a40"), _dice.randf()))
				elif over == Lands.NERETH:
					st.set_color(Color("#0f3a58").lerp(Color("#1f7a8c"), pow(_dice.randf(), 2.0)) if low < 0.5 else Color("#8a7a78").lerp(Color("#3a8a8c"), _dice.randf()))
				else:
					st.set_color(Color("#24405a").lerp(Color("#2f5f62"), _dice.randf()))
				for k: int in t:
					st.add_vertex(c[k])
	st.generate_normals()
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.roughness = 1.0
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(look)
	var mesh := st.commit()
	var cone := HeroBody._cone(2.4, 0.0, 9.0, 5)
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color("#1c141c") if over == Lands.CYNDRA else Color("#5a2c50") if over == Lands.NERETH else Color("#1d3a4c")
	dark.roughness = 1.0
	cone.material = dark
	var wood := MultiMesh.new()
	wood.transform_format = MultiMesh.TRANSFORM_3D
	wood.mesh = cone
	wood.instance_count = 170
	for i: int in wood.instance_count:
		var x := _dice.randf() * LENGTH
		var z := _dice.randf_range(-150.0, 50.0)
		var big := _dice.randf_range(0.7, 1.5)
		wood.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * big), Vector3(x, high.call(x, z) + 3.6 * big, z)))
	var puffs := NoiseTexture2D.new()
	puffs.width = 256
	puffs.height = 256
	puffs.seamless = true
	puffs.noise = FastNoiseLite.new()
	for sheet: Array in [[-25.0, 0.62, 0.016], [-15.0, 0.42, 0.026]]:
		var mist := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(380.0, 300.0)
		mist.mesh = plane
		var soft := ShaderMaterial.new()
		soft.shader = preload("res://src/hub/clouds.gdshader")
		soft.set_shader_parameter("clouds", puffs)
		soft.set_shader_parameter("color", Color(0.55, 0.22, 0.28, float(sheet[1]) * 0.45) if over == Lands.CYNDRA else Color(0.26, 0.42, 0.62, float(sheet[1]) * 0.6) if over == Lands.NERETH else Color(0.40, 0.33, 0.62, sheet[1]))
		soft.set_shader_parameter("speed", Vector2(sheet[2], 0.002))
		mist.material_override = soft
		mist.position = Vector3(0, sheet[0], -40.0)
		mist.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mist)
	for copy: int in [-1, 0, 1]:
		var hills := MeshInstance3D.new()
		hills.mesh = mesh
		hills.position.x = copy * LENGTH
		hills.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_land.add_child(hills)
		var trees := MultiMeshInstance3D.new()
		trees.multimesh = wood
		trees.position.x = copy * LENGTH
		trees.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_land.add_child(trees)
