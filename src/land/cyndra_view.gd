class_name CyndraView
extends LandView
## Shows Cyndra: the same keeper and creatures, another land. Everything that stands comes from tools/blender/make_cyndra.py;
## the lava, the plates at the fords, steam and bells move here.

const KINGDOM := preload("res://assets/models/cyndra.glb")
const LAVA_AT := -0.30
## The size of a plate at a ford.
const PLATE := 0.84
const FLIGHT := 4.6
const SPARKS := Color("#ff9a3c")
const FOG := 0.011

var _lava: ShaderMaterial
var _plates: Array[MultiMeshInstance3D] = []
var _bells: Array[Node3D] = []
var _rings: Array[MeshInstance3D] = []
var _hearths: Array[Node3D] = []
var _hearth_marks: Array[MeshInstance3D] = []
var _steam: Array[CPUParticles3D] = []
var _sparks: CPUParticles3D
var _fire := OmniLight3D.new()
## Lights that stand over the nearest lava.
var _glows: Array[OmniLight3D] = []
var _glow_spots: Array[Vector3] = []
var _volcano: MeshInstance3D
## The camera comes back right through it, so until then it is not there.
var _leg: MeshInstance3D
var _swing := 0.0
var _flight := 0.0
var _last_heat := -1.0


func kingdom() -> CyndraSim:
	return sim as CyndraSim


func _ready() -> void:
	super()
	_choose_glows()


func _apply_quality() -> void:
	super()
	for light: OmniLight3D in _glows:
		light.queue_free()
	_glows.clear()
	for i: int in [1, 3, 4][Settings.quality]:
		var light := OmniLight3D.new()
		light.light_color = Color("#ff6a28")
		light.omni_range = 8.5
		light.light_energy = 0.0
		add_child(light)
		_glows.append(light)


## The first look: the volcano and its city, then back to the keeper.
func fly_in() -> void:
	_flight = FLIGHT
	_volcano.visible = true
	_move_camera(0.0)


func flying() -> bool:
	return _flight > 0.0


func skip_flight() -> void:
	_flight = minf(_flight, 0.6)


func show_state(delta: float, part: float) -> void:
	_flight = maxf(0.0, _flight - delta)
	super(delta, part)
	var land := kingdom()
	var heat := land.heat()
	_lava.set_shader_parameter("heat", heat)
	_show_plates(land, heat)
	_swing = maxf(0.0, _swing - delta * 0.28)
	for i: int in _bells.size():
		_bells[i].rotation.z = sin(_time * 6.0 + i) * 0.55 * _swing * _swing
		var look := _rings[i].material_override as ShaderMaterial
		look.set_shader_parameter("fill", land.bells[i].lit)
		look.set_shader_parameter("strength", 0.0 if land.bells[i].rest > 0.0 else 1.3 if land.bells[i].lit > 0.0 else (0.25 if land.cold else 0.6 + 0.2 * sin(_time * 2.5)))
	for i: int in _hearths.size():
		var burns := land.hearths[i] >= 1.0
		_hearths[i].visible = burns
		if burns:
			for k: int in _hearths[i].get_child_count():
				var tongue := _hearths[i].get_child(k) as Node3D
				tongue.scale = Vector3(1.0 + 0.10 * sin(_time * 9.0 + k * 2.0), 1.0 + 0.2 * sin(_time * 7.0 + k * 1.7), 1.0) if tongue is MeshInstance3D else Vector3.ONE
				tongue.rotation.y = _time * 0.6 + k
		var look := _hearth_marks[i].material_override as ShaderMaterial
		look.set_shader_parameter("fill", land.hearths[i])
		look.set_shader_parameter("strength", 0.0 if burns else 0.9)
	_fire.light_energy = 4.5 + 0.5 * sin(_time * 9.0) + 0.3 * sin(_time * 21.0)
	_sparks.position = Vector3(_look_at.x, 0.2, _look_at.z - 1.0)
	_choose_glows()
	for light: OmniLight3D in _glows:
		light.light_energy *= 0.25 + 0.75 * heat
	_volcano.visible = _flight > 0.0
	var behind := CyndraSim.FOOT.y - sim.at.y
	var hides := absf(sim.at.x - CyndraSim.FOOT.x) < 3.6 and behind > 1.0 and behind < 13.0
	StoneLook.fade(_leg, smoothstep(0.0, 0.7, _flight) if _flight > 0.0 else move_toward(float(_leg.get_meta("faded", 0.0)), 0.72 if hides else 0.0, delta * 3.5))
	_leg.visible = _flight < 0.7
	_environment.fog_density = lerpf(FOG, 0.0032, smoothstep(0.0, 1.2, _flight))


## Plates come up from the lava one after another, from the banks to the middle; before it flows again they tremble.
func _show_plates(land: CyndraSim, heat: float) -> void:
	var late := land.cold and land.breath < CyndraSim.WARNS
	if absf(heat - _last_heat) < 0.0001 and not late:
		return
	_last_heat = heat
	var since := CyndraSim.COLD - land.breath if land.cold else -(CyndraSim.FLOWS - land.breath)
	for many: MultiMeshInstance3D in _plates:
		many.visible = land.cold or since > -1.0
		if not many.visible or absf(many.position.x - _look_at.x) > 26.0 or absf(many.position.z - _look_at.z) > 20.0:
			_last_heat = -1.0 if many.visible else _last_heat
			continue
		var spots: PackedVector2Array = many.get_meta("spots")
		for i: int in spots.size():
			var order := 0.35 * (1.0 - absf(spots[i].x) / CyndraSim.WIDE_LAVA) + 0.12 * fposmod(i * 0.618, 1.0)
			var up := smoothstep(order, order + 0.3, since) if land.cold else 1.0 - smoothstep(0.0, 0.45, -since + order * 0.3)
			var shake := 0.035 * sin(_time * 34.0 + i * 2.4) * (1.0 - land.breath / CyndraSim.WARNS) if late else 0.0
			many.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, i * 0.02).scaled(Vector3.ONE * PLATE * 0.97), Vector3(spots[i].x, lerpf(-0.95, 0.0, up) + shake, spots[i].y)))


func _choose_glows() -> void:
	var near := Vector3(_look_at.x, 0, _look_at.z)
	var order: Array[Vector2] = []
	for i: int in _glow_spots.size():
		var far := near.distance_to(_glow_spots[i])
		if far < 24.0:
			order.append(Vector2(far, i))
	order.sort()
	for i: int in _glows.size():
		_glows[i].light_energy = 0.0
		if i < order.size():
			_glows[i].position = _glow_spots[int(order[i].y)]
			var last := order[_glows.size()].x if order.size() > _glows.size() else 24.0
			_glows[i].light_energy = 3.0 * smoothstep(0.0, 3.0, last - order[i].x)


func handle(event: Dictionary) -> void:
	super(event)
	match event["what"]:
		"rung":
			_swing = 1.0
			_ring(to_3d(event["at"], 1.6), Color("#ffc070"), 7.0, 0.9)
			_ring(to_3d(event["at"], 0.3), Color("#8fd0ff"), 4.0, 0.6)
			_flash_at(to_3d(event["at"], 2.0), Color("#ffc070"), 6.0)
		"bells":
			_swing = 0.75
		"cools":
			for spot: Vector2 in CyndraSim.FORDS:
				if spot.distance_to(sim.at) < 18.0:
					for side: float in [-1.5, 0.0, 1.5]:
						_chunks(to_3d(spot + Vector2(side, side * 0.5), 0.2), Color("#c8b8b0"), 12, 3.0, 1.2, 0.4, Vector3.UP, Bits.Kind.SMOKE)
		"burned":
			_chunks(to_3d(event["at"], 0.3), Color("#ff8a2a"), 46, 8.0, 0.9, 0.24, Vector3.UP)
			_chunks(to_3d(event["at"], 0.4), Color("#ffcf5a"), 20, 5.0, 0.8, 0.3, Vector3.UP, Bits.Kind.FLAME)
			_ring(to_3d(event["at"], 0.2), Color("#ff6a20"), 3.0, 0.45)
			_flash_at(to_3d(event["at"], 1.5), Color("#ff7a2c"), 9.0)
		"vent":
			_pillar(to_3d(event["at"]), Color("#ffe8d8"), 0.9, 6.0, 0.6)
			_chunks(to_3d(event["at"], 0.4), Color("#e8dcd8"), 26, 7.0, 1.0, 0.5, Vector3.UP, Bits.Kind.SMOKE)
		"landed":
			_ring(to_3d(event["at"], 0.15), Color("#d8c8c0"), 2.4, 0.35)
			_chunks(to_3d(event["at"], 0.2), Color("#a89890"), 16, 4.0, 0.6, 0.3, Vector3.ZERO, Bits.Kind.DUST)
		"kindled":
			_pillar(to_3d(event["at"]), SPARKS, 1.4, 12.0, 1.4)
			_ring(to_3d(event["at"], 0.3), Color("#ffb040"), 5.0, 0.7)
			_chunks(to_3d(event["at"], 1.2), Color("#ffcf5a"), 60, 9.0, 1.3, 0.2, Vector3.UP)
			_flash_at(to_3d(event["at"], 2.0), SPARKS, 10.0)


func _move_camera(delta: float) -> void:
	super(delta)
	if _flight <= 0.0:
		return
	var t := smoothstep(0.0, 1.0, clampf(_flight / (FLIGHT - 0.9), 0.0, 1.0))
	var to := Vector3(6.0, 21.0, -112.0)
	var ahead := camera.position + (_look_at - camera.position).normalized() * 30.0
	camera.position = camera.position.lerp(Vector3(-3.0, 17.0, -8.0), t)
	camera.look_at(ahead.lerp(to, smoothstep(0.0, 0.75, t)))


# --- building

func _light() -> void:
	super()
	var sky_look := ProceduralSkyMaterial.new()
	sky_look.sky_top_color = Color("#1a0f2c")
	sky_look.sky_horizon_color = Color("#8a2f4a")
	sky_look.sky_curve = 0.22
	sky_look.ground_bottom_color = Color("#2a1426")
	sky_look.ground_horizon_color = Color("#8a2f4a")
	sky_look.sun_angle_max = 0.0
	var sky := Sky.new()
	sky.sky_material = sky_look
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	_environment.background_mode = Environment.BG_SKY
	_environment.sky = sky
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_environment.ambient_light_color = Color("#b09aa8")
	_environment.ambient_light_energy = 0.62
	_environment.fog_light_color = Color("#3a1a34")
	_environment.fog_density = FOG
	_environment.fog_sky_affect = 0.0
	_sun.light_color = Color("#e6d4e0")
	_sun.light_energy = 0.75


func _height(_spot: Vector2) -> float:
	return 0.0


func _ground() -> void:
	var model := KINGDOM.instantiate()
	for node: Node in model.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		StoneLook.dress_mesh(part.mesh)
		if String(part.name).begins_with("tile_"):
			part.owner = null
			part.get_parent().remove_child(part)
			add_child(part)
		else:
			_things[String(part.name)] = part.mesh
	model.free()
	_lava = ShaderMaterial.new()
	_lava.shader = preload("res://src/world/lava.gdshader")
	for river: Array in CyndraSim.RIVERS:
		_river(river)
	for one: CyndraSim.Crossing in kingdom().crossings:
		if one.ford:
			_ford(one)


## A strip along a river, wide enough to hide its edges under the banks.
func _river(line: Array) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wide := CyndraSim.WIDE_LAVA + 0.75
	var sides: Array[Vector3] = []
	var closed: bool = line[0] == line[-1]
	for i: int in line.size():
		var here: Vector2 = line[i]
		var before_it: Vector2 = line[i - 1] if i > 0 else line[-2] if closed else here
		var after: Vector2 = line[i + 1] if i < line.size() - 1 else line[1] if closed else here
		var a := (here - before_it).normalized() if here != before_it else (after - here).normalized()
		var b := (after - here).normalized() if here != after else a
		var out := (a + b).normalized().orthogonal()
		out *= wide / maxf(0.5, out.dot(a.orthogonal()))
		for side: float in [1.0, -1.0]:
			sides.append(to_3d(here + out * side, LAVA_AT))
	for i: int in line.size() - 1:
		for k: int in [0, 1, 2, 2, 1, 3]:
			st.add_vertex(sides[i * 2 + k])
	for i: int in line.size() - 1:  # lights over it
		var long: float = (line[i + 1] as Vector2).distance_to(line[i])
		for k: int in maxi(1, int(long / 5.0)):
			_glow_spots.append(to_3d((line[i] as Vector2).lerp(line[i + 1], (k + 0.5) / maxf(1.0, floorf(long / 5.0))), 1.5))
	var node := MeshInstance3D.new()
	node.mesh = st.commit()
	node.material_override = _lava
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


func _ford(one: CyndraSim.Crossing) -> void:
	var spots := PackedVector2Array()
	var rows := ceili(CyndraSim.WIDE_LAVA / (PLATE * 1.5))
	for i: int in range(-rows, rows + 1):
		for k: int in range(-3, 4):
			var spot := Vector2(i * PLATE * 1.5, (k + 0.5 * absi(i % 2)) * PLATE * 1.732)
			if absf(spot.y) < one.long + 0.3:
				spots.append(spot)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _things["plate"]
	many.instance_count = spots.size()
	many.custom_aabb = AABB(Vector3(-5, -2, -5), Vector3(10, 4, 10))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = to_3d(one.at, 0.0)
	node.rotation.y = -one.way.orthogonal().angle()
	node.set_meta("spots", spots)
	add_child(node)
	_plates.append(node)


func _plants() -> void:
	_leg = _thing("leg", Vector2(CyndraSim.FOOT.x, CyndraSim.FOOT.y), 1.0)
	for tree: Vector3 in sim.trees:
		_trees.append(_thing("coal_%d" % (_dice.randi() % 3), Vector2(tree.x, tree.y), _dice.randf_range(0.85, 1.2), _dice.randf() * TAU))
	for i: int in sim.lamps.size():
		var at := Vector2(sim.lamps[i].x, sim.lamps[i].y)
		_thing("lamp", at, 1.0)
		var shine := _thing("lamp_light", at, 1.0)
		_lamps.append([shine, _lamp_light(at, 2.6, 7.0, 3.0)])
	for bell: CyndraSim.Bell in kingdom().bells:
		_thing("bell_stand", bell.at, 1.0)
		var body := _thing("bell", bell.at, 1.0)
		body.position.y = 2.32
		_bells.append(body)
		var ring := _mark(1.5, Color("#ffc070"), 0)
		ring.position = to_3d(bell.at, 0.07)
		add_child(ring)
		_rings.append(ring)
	for spot: Vector2 in CyndraSim.HEARTHS:
		_thing("hearth", spot, 1.0)
		var fire := Node3D.new()
		fire.position = to_3d(spot)
		add_child(fire)
		for i: int in 3:
			var tongue := MeshInstance3D.new()
			tongue.mesh = _things["hearth_fire_%d" % i]
			tongue.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			fire.add_child(tongue)
		var light := OmniLight3D.new()
		light.light_color = Color("#ff9a40")
		light.light_energy = 4.0
		light.omni_range = 9.0
		light.position.y = 2.2
		fire.add_child(light)
		_hearths.append(fire)
		var ring := _mark(1.9, Color("#ffb040"), 0)
		ring.position = to_3d(spot, 0.07)
		add_child(ring)
		_hearth_marks.append(ring)
	for vent: Array in CyndraSim.VENTS:
		_thing("vent", vent[0], 1.0)
		_thing("target", vent[1], 1.0)
		var steam := _particles(Color("#f0dcd4"), 14, 0.34, Bits.Kind.SMOKE)
		steam.one_shot = false
		steam.lifetime = 1.3
		steam.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		steam.emission_sphere_radius = 0.35
		var way := ((vent[1] as Vector2) - (vent[0] as Vector2)).normalized()
		steam.direction = Vector3(way.x * 0.5, 1.0, way.y * 0.5).normalized()
		steam.spread = 8.0
		steam.gravity = Vector3.ZERO
		steam.initial_velocity_min = 2.6
		steam.initial_velocity_max = 3.6
		steam.position = to_3d(vent[0], 0.2)
		add_child(steam)
		steam.emitting = true
		_steam.append(steam)
	_fire.light_color = Color("#ff8a3a")
	_fire.omni_range = 11.0
	_fire.position = to_3d(CyndraSim.FORGE + Vector2(0, 2.4), 1.8)
	add_child(_fire)
	var brasa := Folk.new(&"brasa")
	brasa.position = to_3d(CyndraSim.BRASA, 0.0)
	brasa.rotation.y = deg_to_rad(-70.0)
	add_child(brasa)
	_ferns()
	_sparks = _particles(SPARKS, 46, 0.05)
	_sparks.one_shot = false
	_sparks.lifetime = 4.0
	_sparks.preprocess = 3.0
	_sparks.local_coords = false
	_sparks.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_sparks.emission_box_extents = Vector3(13, 0.2, 9)
	_sparks.direction = Vector3(0.3, 1, 0)
	_sparks.spread = 20.0
	_sparks.gravity = Vector3(0.1, 0.25, 0)
	_sparks.initial_velocity_min = 0.5
	_sparks.initial_velocity_max = 1.4
	add_child(_sparks)
	_sparks.emitting = true
	_volcano = _thing("volcano", Vector2.ZERO, 1.0)
	_volcano.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_volcano.visible = false


func _lamp_light(at: Vector2, up: float, reach: float, energy: float) -> OmniLight3D:
	var light := OmniLight3D.new()
	light.light_color = Color("#ffa550")
	light.light_energy = energy
	light.omni_range = reach
	light.position = to_3d(at, up) + Vector3(0.8, 0, 0)
	add_child(light)
	return light


func _ferns() -> void:
	var spots: Array[Vector3] = []
	for bush: Vector3 in sim.bushes:
		for i: int in 16:
			var off := Vector2.from_angle(i * 2.4) * sqrt(i / 16.0) * bush.z
			spots.append(Vector3(bush.x + off.x, bush.y + off.y, 1.5))
	for i: int in 170:
		var at := Vector2(_dice.randf_range(-1, 1), _dice.randf_range(-1, 1)) * sim.half
		if not kingdom().in_river(at, 1.5) and at.distance_to(CyndraSim.FORGE) > 8.0:
			spots.append(Vector3(at.x, at.y, _dice.randf_range(0.6, 1.1)))
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _things["fern"]
	many.instance_count = spots.size()
	for i: int in spots.size():
		many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, _dice.randf() * TAU).scaled(Vector3.ONE * spots[i].z), Vector3(spots[i].x, -0.04, spots[i].y)))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
