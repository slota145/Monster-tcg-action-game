class_name NerethView
extends KingdomView
## Shows Nereth: everything that stands comes from tools/blender/make_nereth.py; the sea, boats, conches, pearls and the
## light of the lighthouse move here. The land is not flat, so to_3d() asks the rules how high the ground is.

const KINGDOM := preload("res://assets/models/nereth.glb")
const FOG := 0.010
const AQUA := Color("#7ff0e4")
const FOAM := Color("#dff8fa")
const LAMP_UP := 13.9
const BUOYS := 16
const JELLIES := 26

var _sea: MeshInstance3D
var _water: ShaderMaterial
var _boats: Array[Node3D] = []
var _rings: Array[MeshInstance3D] = []
var _mouths: Array[MeshInstance3D] = []
## For each pearl: the upper shell, the dull pearl, the shining one, its light and the ring on the ground.
var _pearls: Array[Array] = []
var _tower: MeshInstance3D
var _tower_light: MeshInstance3D
var _beams := Node3D.new()
var _sweep := SpotLight3D.new()
var _buoys: Array[MeshInstance3D] = []
var _jellies: Array[MeshInstance3D] = []
var _bits: CPUParticles3D
var _flow := 0.0
var _stood := 0.0


func kingdom() -> NerethSim:
	return sim as NerethSim


func _init(land: LandSim) -> void:
	super(land)
	terrain = kingdom().floor_at


func _exit_tree() -> void:
	if terrain.get_object() == sim:
		terrain = Callable()


func _apply_quality() -> void:
	super()
	_sweep.visible = Settings.quality != Settings.Quality.LOW


func show_state(delta: float, part: float) -> void:
	super(delta, part)
	var land := kingdom()
	# a step up to a pier, not a jump
	var high := keeper.position.y
	if land.flight == null and land.aboard == null and absf(high - _stood) < 1.3 and delta < 0.5:
		_stood = lerpf(_stood, high, 1.0 - exp(-18.0 * delta))
		keeper.position.y = _stood
	else:
		_stood = high
	_sea.position.y = land.sea
	_flow = move_toward(_flow, 1.0 if land.tide == NerethSim.Tide.RISES else -1.0 if land.tide == NerethSim.Tide.FALLS else 0.0, delta)
	_water.set_shader_parameter("level", land.sea)
	_water.set_shader_parameter("flow", _flow)
	_show_boats(land, delta)
	for i: int in _rings.size():
		var conch := land.conches[i]
		var look := _rings[i].material_override as ShaderMaterial
		look.set_shader_parameter("fill", conch.lit)
		look.set_shader_parameter("strength", 0.0 if conch.rest > 0.0 else 1.3 if conch.lit > 0.0 else 0.55 + 0.2 * sin(_time * 2.5))
		_mouths[i].visible = conch.rest <= 0.0
	_show_pearls(land, delta)
	for i: int in _buoys.size():
		var spot := Vector2(_buoys[i].position.x, _buoys[i].position.z)
		var lies := land.bed(spot) + 0.14 > land.sea
		_buoys[i].position.y = land.bed(spot) + 0.14 if lies else land.sea + 0.05 * sin(_time * 1.6 + i)
		_buoys[i].rotation = Vector3(0.35, i, 0.2) if lies else Vector3(0.10 * sin(_time * 1.3 + i), i, 0.10 * cos(_time * 1.1 + i * 2.0))
	for i: int in _jellies.size():
		var home: Vector2 = _jellies[i].get_meta("home")
		var spot := home + Vector2(sin(_time * 0.21 + i * 2.0), cos(_time * 0.17 + i)) * 1.4
		_jellies[i].visible = land.sea - land.bed(spot) > 0.75
		_jellies[i].position = Vector3(spot.x, land.sea - 0.30 + 0.12 * sin(_time * 1.2 + i), spot.y)
		_jellies[i].scale = Vector3(1.0, 1.0, 1.0) * (1.0 + 0.12 * sin(_time * 2.4 + i * 1.3))
	_beams.rotation.y = _time * 0.42
	_beams.visible = _flight > 0.0
	_sweep.rotation = Vector3(-0.42, _time * 0.42 - PI * 0.5, 0)
	StoneLook.fade(_tower, move_toward(float(_tower.get_meta("faded", 0.0)), 0.75 if _flight <= 0.0 and _hides(NerethSim.TOWER, 12.0) else 0.0, delta * 3.5))
	if _flight <= 0.0 and land.flight == null and land.aboard == null and sim.at.distance_to(sim.before) > 0.02 and land.sea > land.ground(sim.at) + 0.03 and int(_time * 60.0) % 7 == 0:
		_chunks(Vector3(sim.at.x, land.sea + 0.05, sim.at.y), FOAM, 5, 2.6, 0.45, 0.09, Vector3.UP, Bits.Kind.DROP)
	_bits.position = Vector3(_look_at.x, 0.2, _look_at.z - 1.0)
	_environment.fog_density = lerpf(FOG, 0.0035, smoothstep(0.0, 1.2, _flight))


func _show_boats(land: NerethSim, delta: float) -> void:
	for i: int in _boats.size():
		var boat := land.boats[i]
		var at := boat.at()
		var node := _boats[i]
		var aground := land.bed(at) + 0.24 > land.sea
		node.position = Vector3(at.x, maxf(land.bed(at) + 0.24, land.sea + 0.04 * sin(_time * 1.7 + i * 2.0)), at.y)
		node.rotation.y = lerp_angle(node.rotation.y, -boat.way().angle(), 1.0 - exp(-5.0 * delta))
		node.rotation.x = lerp_angle(node.rotation.x, 0.24 if aground else 0.05 * sin(_time * 1.3 + i), 1.0 - exp(-4.0 * delta))
		if boat.sails and int(_time * 60.0) % 4 == 0:
			_chunks(node.position - node.basis.x * 1.4, FOAM, 6, 2.6, 0.6, 0.10, Vector3.UP, Bits.Kind.DROP)


func _show_pearls(land: NerethSim, delta: float) -> void:
	for i: int in _pearls.size():
		var awake := land.secrets[i] >= 1.0
		var opens := land.secret_open(i) or awake
		var top := _pearls[i][0] as Node3D
		top.rotation.x = lerpf(top.rotation.x, -1.12 if opens else 0.06, 1.0 - exp(-3.5 * delta))
		(_pearls[i][1] as Node3D).visible = not awake
		(_pearls[i][2] as Node3D).visible = awake
		(_pearls[i][3] as OmniLight3D).light_energy = 3.2 + 0.5 * sin(_time * 1.8 + i) if awake else 1.2 * land.secrets[i]
		var look := (_pearls[i][4] as MeshInstance3D).material_override as ShaderMaterial
		look.set_shader_parameter("fill", land.secrets[i])
		look.set_shader_parameter("strength", 0.0 if awake else 0.9 if opens else 0.3)


func handle(event: Dictionary) -> void:
	super(event)
	match event["what"]:
		"conch":
			for k: int in 3:
				_ring(to_3d(event["at"], 0.4 + 0.5 * k), Color("#ffc8a8") if k % 2 == 0 else AQUA, 4.0 + 3.0 * k, 0.6 + 0.25 * k)
			_flash_at(to_3d(event["at"], 2.0), Color("#ffc8a8"), 6.0)
		"warns":
			for conch: NerethSim.Conch in kingdom().conches:
				if conch.at.distance_to(sim.at) < 20.0:
					_ring(to_3d(conch.at, 0.5), Color("#ffb090"), 6.0, 1.0)
		"swept":
			_chunks(to_3d(event["at"], 0.4), FOAM, 50, 7.0, 0.9, 0.16, Vector3.UP, Bits.Kind.DROP)
			_chunks(to_3d(event["at"], 0.3), AQUA, 30, 5.0, 0.8, 0.24, Vector3.UP)
			_ring(to_3d(event["at"], 0.45), FOAM, 3.4, 0.5)
		"boards", "sails":
			_ring(Vector3(event["at"].x, kingdom().sea + 0.06, event["at"].y), FOAM, 2.6, 0.5)
		"landed":
			_chunks(to_3d(event["at"], 0.2), FOAM, 14, 3.5, 0.6, 0.12, Vector3.UP, Bits.Kind.DROP)
		"kindled":
			_pillar(to_3d(event["at"]), Color("#ffd8f4"), 1.3, 12.0, 1.4)
			_ring(to_3d(event["at"], 0.4), Color("#ffc9f2"), 5.0, 0.7)
			_ring(to_3d(event["at"], 0.5), AQUA, 7.0, 1.0)
			_chunks(to_3d(event["at"], 1.2), Color("#ffe6fa"), 60, 8.0, 1.4, 0.18, Vector3.UP)
			_flash_at(to_3d(event["at"], 2.0), Color("#ffd8f4"), 9.0)


func _move_camera(delta: float) -> void:
	super(delta)
	if _flight <= 0.0:
		return
	var t := smoothstep(0.0, 1.0, clampf(_flight / (FLIGHT - 0.9), 0.0, 1.0))
	var to := Vector3(NerethSim.TOWER.x + 7.0, 12.5, NerethSim.TOWER.y)
	var ahead := camera.position + (_look_at - camera.position).normalized() * 30.0
	camera.position = camera.position.lerp(Vector3(-13.0, 6.0, 19.0), t)
	camera.look_at(ahead.lerp(to, smoothstep(0.0, 0.75, t)))


# --- building

func _light() -> void:
	super()
	var look := ShaderMaterial.new()
	look.shader = preload("res://src/world/night_sky.gdshader")
	look.set_shader_parameter("moon_dir", Vector3(0.95, 0.42, -1.0))
	var sky := Sky.new()
	sky.sky_material = look
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	_environment.background_mode = Environment.BG_SKY
	_environment.sky = sky
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_environment.ambient_light_color = Color("#8f9ce0")
	_environment.ambient_light_energy = 0.62
	_environment.fog_light_color = Color("#1c2450")
	_environment.fog_density = FOG
	_environment.fog_sky_affect = 0.0
	_sun.light_color = Color("#c4d2ff")
	_sun.light_energy = 0.78


func _ground() -> void:
	_load_model(KINGDOM.instantiate())
	_water = _sea_look()
	_sea = MeshInstance3D.new()
	_sea.mesh = _surface(Rect2(-sim.half - Vector2.ONE * 15.0, sim.half * 2.0 + Vector2.ONE * 30.0), true)
	_sea.material_override = _water
	_sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_sea)
	var deep := MeshInstance3D.new()  # where the model has no bottom any more
	var dark := PlaneMesh.new()
	dark.size = sim.half * 2.0 + Vector2.ONE * 30.0
	dark.material = _glow(Color("#0a2238"), 1.0)
	deep.mesh = dark
	deep.position.y = -2.8
	deep.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(deep)
	var lake := MeshInstance3D.new()
	lake.mesh = _surface(Rect2(Vector2(sim.pond.x, sim.pond.y) - Vector2.ONE * sim.pond.z, Vector2.ONE * sim.pond.z * 2.0), false)
	var still := _sea_look()
	still.set_shader_parameter("level", -0.07)
	still.set_shader_parameter("calm", 1.0)
	lake.material_override = still
	lake.position.y = -0.07
	lake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(lake)


func _sea_look() -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = preload("res://src/world/sea.gdshader")
	look.render_priority = -2  # under the marks on the ground
	return look


## A sheet of water whose colour says how deep the ground is; with `far` it goes on to the horizon.
func _surface(where: Rect2, far: bool) -> ArrayMesh:
	var size := 1.2
	var wide := ceili(where.size.x / size)
	var deep := ceili(where.size.y / size)
	var spots := PackedVector3Array()
	var tones := PackedColorArray()
	var order := PackedInt32Array()
	for j: int in deep + 1:
		for i: int in wide + 1:
			var at := where.position + Vector2(i, j) * size
			spots.append(Vector3(at.x, 0, at.y))
			var land := kingdom()
			var steep := Vector2(land.bed(at + Vector2(0.6, 0)) - land.bed(at - Vector2(0.6, 0)), land.bed(at + Vector2(0, 0.6)) - land.bed(at - Vector2(0, 0.6))).length() / 1.2
			tones.append(Color(clampf(-land.bed(at) / 3.0, 0.0, 1.0), clampf(steep, 0.0, 1.0), 0))
	for j: int in deep:
		for i: int in wide:
			var a := j * (wide + 1) + i
			if maxf(maxf(tones[a].r, tones[a + 1].r), maxf(tones[a + wide + 1].r, tones[a + wide + 2].r)) < 0.02:
				continue  # dry for ever
			order.append_array([a, a + 1, a + wide + 1, a + 1, a + wide + 2, a + wide + 1])
	if far:
		var near := Rect2(where.position, Vector2(wide, deep) * size)
		var all := near.grow(320.0)
		for one: Rect2 in [Rect2(all.position, Vector2(all.size.x, 320.0)), Rect2(Vector2(all.position.x, near.end.y), Vector2(all.size.x, 320.0)),
				Rect2(Vector2(all.position.x, near.position.y), Vector2(320.0, near.size.y)), Rect2(Vector2(near.end.x, near.position.y), Vector2(320.0, near.size.y))]:
			var a := spots.size()
			for corner: Vector2 in [Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN, Vector2.ONE]:
				var at := one.position + one.size * corner
				spots.append(Vector3(at.x, 0, at.y))
				tones.append(Color(0.9, 0, 0))
			order.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = spots
	parts[Mesh.ARRAY_COLOR] = tones
	parts[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	return mesh


func _plants() -> void:
	var land := kingdom()
	_put_leg()
	for tree: Vector3 in sim.trees:
		_trees.append(_thing("coral_%d" % (_dice.randi() % 6), Vector2(tree.x, tree.y), _dice.randf_range(0.85, 1.15), _dice.randf() * TAU))
	_put_lamps()
	for conch: NerethSim.Conch in land.conches:
		_thing("conch", conch.at, 1.0)
		_mouths.append(_thing("conch_glow", conch.at, 1.0))
		_rings.append(_floor_ring(conch.at, 1.6, Color("#ffb898")))
	for spot: Vector2 in NerethSim.PEARLS:
		_thing("clam", spot, 1.0)
		var top := _thing("clam_top", spot, 1.0)
		top.position += Vector3(0, 0.5, -1.15)
		var dull := _thing("pearl_dull", spot, 1.0)
		var bright := _thing("pearl", spot, 1.0)
		for one: MeshInstance3D in [dull, bright]:
			one.position.y += 0.42
		var light := OmniLight3D.new()
		light.light_color = Color("#ffc9f2")
		light.omni_range = 8.0
		light.position = to_3d(spot, 1.8) + Vector3(0, 0, 0.8)
		add_child(light)
		_pearls.append([top, dull, bright, light, _floor_ring(spot, 2.1, Color("#ffd0f4"))])
	for boat: NerethSim.Boat in land.boats:
		var node := _thing("boat", boat.at(), 1.0)
		node.rotation.y = -boat.way().angle()
		var light := OmniLight3D.new()
		light.light_color = Color("#ffb45a")
		light.light_energy = 2.4
		light.omni_range = 5.5
		light.position = Vector3(-1.3, 1.9, 0)
		node.add_child(light)
		_boats.append(node)
	_tower = _thing("tower", Vector2(NerethSim.TOWER.x, NerethSim.TOWER.y), 1.0)
	_tower_light = _thing("tower_light", Vector2(NerethSim.TOWER.x, NerethSim.TOWER.y), 1.0)
	_beams.position = to_3d(Vector2(NerethSim.TOWER.x, NerethSim.TOWER.y), LAMP_UP)
	add_child(_beams)
	for side: float in [0.0, PI]:
		var beam := MeshInstance3D.new()
		beam.mesh = HeroBody._cone(0.7, 5.0, 60.0, 24)
		var look := ShaderMaterial.new()
		look.shader = preload("res://src/land/beam.gdshader")
		beam.material_override = look
		beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		beam.rotation = Vector3(0, side, -PI * 0.5)
		beam.position = Vector3(30.0, 0, 0).rotated(Vector3.UP, side)
		_beams.add_child(beam)
	_sweep.light_color = Color("#ffe9b8")
	_sweep.light_energy = 5.0
	_sweep.spot_range = 46.0
	_sweep.spot_angle = 11.0
	_sweep.spot_attenuation = 0.4
	_sweep.position = _beams.position
	add_child(_sweep)
	var nacrea := Folk.new(&"nacrea")
	nacrea.position = to_3d(NerethSim.NACREA, 0.0)
	nacrea.rotation.y = deg_to_rad(-80.0)
	add_child(nacrea)
	_lamp_light(NerethSim.NACREA + Vector2(0.6, 1.2), 2.4, 7.0, 2.6)
	for house: Vector3 in NerethSim.HOUSES:
		var out := Vector2.DOWN.rotated(deg_to_rad(house.z))
		_lamp_light(Vector2(house.x, house.y) + out * 3.2 - Vector2(0.8, 0), 1.4, 5.5, 2.4)
	var tufts: Array[Vector3] = []
	for i: int in 260:
		var at := Vector2(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1)) * sim.half
		if land.bed(at) > -0.05 and land.bed(at) <= 0.0 and land.keep_in(at, 0.3, false).distance_to(at) < 0.01 and _off_ways(at) > 1.6:
			tufts.append(Vector3(at.x, at.y, _dice.randf_range(0.4, 0.8)))
	_tufts("grass", tufts)
	for i: int in 900:
		var at := Vector2(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1)) * (sim.half + Vector2(4, 4))
		var low := land.bed(at)
		if land.pier_at(at, 2.0) >= 0:
			continue
		if _buoys.size() < BUOYS and low < -0.8 and low > -1.9 and _buoys.all(func(b: MeshInstance3D) -> bool: return Vector2(b.position.x, b.position.z).distance_to(at) > 9.0):
			_buoys.append(_thing("buoy", at, 1.0))
		elif _jellies.size() < JELLIES and low < -2.0:
			var one := _thing("jelly", at, 1.0)
			one.set_meta("home", at)
			one.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_jellies.append(one)
	_bits = _drifting(Color("#8af4ee"))
	_put_horizon("horizon")


func _off_ways(spot: Vector2) -> float:
	var best := 99.0
	for way: Array in NerethSim.WAYS:
		for i: int in way.size() - 1:
			best = minf(best, Geometry2D.get_closest_point_to_segment(spot, way[i], way[i + 1]).distance_to(spot))
	return best


func _floor_ring(at: Vector2, radius: float, color: Color) -> MeshInstance3D:
	var ring := _mark(radius, color, 0)
	ring.position = to_3d(at, 0.07)
	add_child(ring)
	return ring
