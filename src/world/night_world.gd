class_name NightWorld
extends Node3D
## The world behind the menu and the market: the colossus walks at night through low-poly hills in the mist.
## The hills repeat every LENGTH meters, so they can pass by for ever.

enum View { MENU, MARKET }

const LENGTH := 240.0
const STEP := 6.0
const MOON := Vector3(0.12, 0.27, -1.0)

@export var view := View.MENU

var colossus: Colossus
var _camera := Camera3D.new()
var _environment := Environment.new()
var _moonlight := DirectionalLight3D.new()
var _hills: Array[Node3D] = []
var _time := 0.0
var _noise := FastNoiseLite.new()


func _ready() -> void:
	_noise.frequency = 1.0
	_light()
	colossus = Colossus.new()
	add_child(colossus)
	_lamp(colossus, Vector3(2.0, 18.3, 3.2), 11.0, 5.0)
	_lamp(colossus, Vector3(-5.0, 18.3, 3.0), 10.0, 4.0)
	_lamp(colossus, Vector3(20.5, 22.0, 3.5), 9.0, 2.5)
	# z of the strip, its depth, height of the hills, color, trees
	_strip(12.0, 72.0, 1.4, Color(0.10, 0.13, 0.24), 70)
	_strip(-52.0, 40.0, 13.0, Color(0.11, 0.11, 0.27), 90)
	_strip(-105.0, 50.0, 34.0, Color(0.15, 0.11, 0.31), 0)
	_mist(9.0, 7.0, 0.55, 0.012)
	_mist(-14.0, 13.0, 0.75, -0.007)
	_mist(-46.0, 24.0, 0.7, 0.005)
	_mist(-90.0, 44.0, 0.6, -0.003)
	_fireflies()
	add_child(_camera)
	_camera.current = true
	_camera.far = 400.0
	_frame()
	get_viewport().size_changed.connect(_frame)
	Settings.events.graphics_changed.connect(_apply_quality)
	_apply_quality()


## Where a point of the world is on the screen.
func on_screen(at: Vector3) -> Vector2:
	return _camera.unproject_position(at)


func _process(delta: float) -> void:
	_time += delta
	var x := fposmod(_time * Colossus.SPEED, LENGTH)
	for strip: Node3D in _hills:
		strip.position.x = -x
	_frame()


func _frame() -> void:
	var size := get_viewport().get_visible_rect().size
	var wide := size.x / maxf(size.y, 1.0)
	var sway := Vector3(sin(_time * 0.17) * 0.5, sin(_time * 0.23) * 0.25, 0.0)
	if view == View.MENU:
		# the colossus keeps to the right of the buttons; narrow screens need more distance
		var away := 52.0 * maxf(1.0, 1.78 / wide)
		_camera.fov = 38.0
		_camera.position = Vector3(2.0, 11.0, away) + sway
		_camera.look_at(Vector3(-3.6, 13.4, 0.0) + sway * 0.5)
	else:
		_camera.fov = 42.0
		_camera.position = Vector3(-7.0, 21.2, 15.5 * maxf(1.0, 1.6 / wide)) + sway * 0.4
		_camera.look_at(Vector3(-1.2, 17.4, 0.0) + sway * 0.2)


func _apply_quality() -> void:
	var q := Settings.quality
	get_viewport().scaling_3d_scale = [0.6, 0.8, 1.0][q]
	get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q]
	_moonlight.shadow_enabled = q != Settings.Quality.LOW
	_environment.glow_enabled = q != Settings.Quality.LOW


func _light() -> void:
	var sky_look := ShaderMaterial.new()
	sky_look.shader = preload("res://src/world/night_sky.gdshader")
	sky_look.set_shader_parameter("moon_dir", MOON)
	var sky := Sky.new()
	sky.sky_material = sky_look
	sky.process_mode = Sky.PROCESS_MODE_QUALITY  # the light of the sky is counted once, not every frame
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	_environment.background_mode = Environment.BG_SKY
	_environment.sky = sky
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_color = Color(0.40, 0.38, 0.75)
	_environment.ambient_light_energy = 0.34
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.fog_enabled = true
	_environment.fog_light_color = Color(0.10, 0.055, 0.17)
	_environment.fog_density = 0.0045
	_environment.fog_sky_affect = 0.0
	_environment.glow_intensity = 0.7
	_environment.glow_bloom = 0.06
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	# moonlight from the side, so the shapes read
	_moonlight.light_color = Color(0.66, 0.74, 1.0)
	_moonlight.light_energy = 0.75
	_moonlight.directional_shadow_max_distance = 90.0
	add_child(_moonlight)
	_moonlight.look_at_from_position(Vector3(18, 30, 22), Vector3.ZERO)
	# warm light from behind draws the edges
	var rim := DirectionalLight3D.new()
	rim.light_color = Color(1.0, 0.62, 0.45)
	rim.light_energy = 0.55
	add_child(rim)
	rim.look_at_from_position(Vector3(5, 16, -30), Vector3.ZERO)


func _lamp(where: Node3D, at: Vector3, reach: float, energy: float) -> void:
	var lamp := OmniLight3D.new()
	lamp.light_color = Color(1.0, 0.6, 0.28)
	lamp.light_energy = energy
	lamp.omni_range = reach
	lamp.position = at
	where.add_child(lamp)


## Height of the land; the same at x and x + LENGTH.
func _height(x: float, z: float, tall: float) -> float:
	var a := x / LENGTH * TAU
	var n := _noise.get_noise_3d(cos(a) * 2.6, sin(a) * 2.6, z * 0.05 + tall * 7.0)
	var small := _noise.get_noise_3d(cos(a) * 9.0, sin(a) * 9.0, z * 0.16 + 90.0)
	return maxf(0.0, 0.35 + n * 1.1) * tall + small * tall * 0.22


func _strip(z: float, depth: float, tall: float, color: Color, trees: int) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	for i: int in int(LENGTH / STEP):
		for j: int in int(depth / STEP):
			var c: Array[Vector3] = []
			for o: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
				var x := (i + o.x) * STEP
				var pz := z + depth * 0.5 - (j + o.y) * STEP
				c.append(Vector3(x, _height(x, pz, tall), pz))
			for k: int in [0, 3, 2, 0, 2, 1]:
				st.set_color(color * (0.9 + 0.2 * fposmod(i * 0.37 + j * 0.61, 1.0)))
				st.add_vertex(c[k])
	st.generate_normals()
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.roughness = 1.0
	st.set_material(look)
	var mesh := st.commit()
	var strip := Node3D.new()
	add_child(strip)
	_hills.append(strip)
	var forest := _forest(z, depth, tall, trees) if trees else null
	for copy: int in [-1, 0, 1]:
		var part := MeshInstance3D.new()
		part.mesh = mesh
		part.position.x = copy * LENGTH
		strip.add_child(part)
		if forest:
			var wood := MultiMeshInstance3D.new()
			wood.multimesh = forest
			wood.position.x = copy * LENGTH
			wood.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			strip.add_child(wood)


## Pointed trees standing on a strip, never where the colossus puts its feet.
func _forest(z: float, depth: float, tall: float, count: int) -> MultiMesh:
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = 1.3
	cone.height = 5.5
	cone.radial_segments = 6
	cone.rings = 1
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(0.07, 0.15, 0.24)
	look.roughness = 1.0
	cone.material = look
	var forest := MultiMesh.new()
	forest.transform_format = MultiMesh.TRANSFORM_3D
	forest.mesh = cone
	forest.instance_count = count
	var dice := RandomNumberGenerator.new()
	dice.seed = 5 + int(tall)
	for i: int in count:
		var x := dice.randf() * LENGTH
		var pz := z + dice.randf_range(-0.45, 0.45) * depth
		if absf(pz) < 11.0 or pz > 19.0:
			pz = -11.0 - dice.randf() * 10.0
		var size := dice.randf_range(0.5, 1.2)
		var turn := Basis(Vector3.UP, dice.randf() * TAU).scaled(Vector3.ONE * size)
		forest.set_instance_transform(i, Transform3D(turn, Vector3(x, _height(x, pz, tall) + 2.3 * size, pz)))
	return forest


func _mist(z: float, tall: float, thick: float, speed: float) -> void:
	var clouds := NoiseTexture2D.new()
	clouds.width = 256
	clouds.height = 128
	clouds.seamless = true
	clouds.noise = FastNoiseLite.new()
	var look := ShaderMaterial.new()
	look.shader = preload("res://src/world/mist.gdshader")
	look.set_shader_parameter("clouds", clouds)
	look.set_shader_parameter("color", Color(0.19, 0.12, 0.29, thick))
	look.set_shader_parameter("speed", speed)
	var quad := QuadMesh.new()
	quad.size = Vector2(260.0, tall)
	quad.material = look
	var sheet := MeshInstance3D.new()
	sheet.mesh = quad
	sheet.position = Vector3(0.0, tall * 0.3, z)
	add_child(sheet)


## Small lights that drift past.
func _fireflies() -> void:
	var dot := SphereMesh.new()
	dot.radius = 0.06
	dot.height = 0.12
	dot.radial_segments = 4
	dot.rings = 2
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = Color(1.6, 1.0, 0.45)
	dot.material = look
	var flies := CPUParticles3D.new()
	flies.mesh = dot
	flies.amount = 50
	flies.lifetime = 9.0
	flies.preprocess = 9.0
	flies.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	flies.emission_box_extents = Vector3(32, 9, 9)
	flies.position = Vector3(6, 12, 6)
	flies.direction = Vector3(-1, 0.25, 0)
	flies.spread = 35.0
	flies.gravity = Vector3.ZERO
	flies.initial_velocity_min = 0.5
	flies.initial_velocity_max = 2.0
	var fade := Curve.new()
	for p: Vector2 in [Vector2(0, 0), Vector2(0.2, 1), Vector2(0.8, 1), Vector2(1, 0)]:
		fade.add_point(p)
	flies.scale_amount_curve = fade
	add_child(flies)
