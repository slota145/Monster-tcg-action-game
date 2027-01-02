class_name EffectsView
extends Node3D
## What the fight and the land share: marks on the ground, rings, sparks, pillars, lamps and the quality of graphics.

var camera := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _environment := Environment.new()
var _flash := OmniLight3D.new()
var _dice := RandomNumberGenerator.new()


## How high the ground is at a place (Vector2 -> float); null where the land is flat.
static var terrain := Callable()


static func to_3d(at: Vector2, up := 0.0) -> Vector3:
	return Vector3(at.x, up if terrain.is_null() else up + float(terrain.call(at)), at.y)


func _apply_quality() -> void:
	var q := Settings.quality
	get_viewport().scaling_3d_scale = [0.6, 0.8, 1.0][q]
	get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q]
	_sun.shadow_enabled = q != Settings.Quality.LOW
	_environment.glow_enabled = q != Settings.Quality.LOW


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
	var look := _glow(color, 1.3)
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


## A skin of light that grows from a hit.
func _dome(at: Vector3, color: Color, radius: float) -> void:
	var skin := Props.bubble(color, 1.0)
	skin.position = at
	skin.scale = Vector3.ONE * radius * 0.3
	add_child(skin)
	var tween := create_tween().set_parallel()
	tween.tween_property(skin, "scale", Vector3.ONE * radius, 0.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(skin.material_override, "shader_parameter/color", Color(color, 0.0), 0.4).from(color)
	tween.chain().tween_callback(skin.queue_free)


func _pillar(at: Vector3, color: Color, radius: float, tall: float, seconds: float) -> void:
	_swelling(HeroBody._cone(1.0, 0.0, 1.0, 10), at + Vector3.UP * tall * 0.5, color, Vector3(radius, tall, radius), Vector3(radius * 0.1, tall * 1.2, radius * 0.1), seconds)


func _flash_at(at: Vector3, color: Color, energy: float) -> void:
	_flash.position = at
	_flash.light_color = color
	_flash.light_energy = energy


func _particles(color: Color, amount: int, size: float, kind := Bits.Kind.DOT) -> CPUParticles3D:
	var bits := CPUParticles3D.new()
	bits.emitting = false
	bits.one_shot = true
	bits.amount = maxi(1, int(amount * (0.5 if Settings.quality == Settings.Quality.LOW else 1.0)))
	bits.mesh = Bits.mesh(kind, size)
	bits.material_override = Bits.look(kind, color)
	bits.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var cloud := kind in [Bits.Kind.SMOKE, Bits.Kind.DUST]
	var size_in_time := Curve.new()
	size_in_time.add_point(Vector2(0, 0.45 if cloud else 1.0))
	size_in_time.add_point(Vector2(1, 1.0 if kind == Bits.Kind.DUST else 0.0))
	bits.scale_amount_curve = size_in_time
	if cloud:
		var fade := Gradient.new()
		fade.set_color(0, Color(1, 1, 1, 0.8))
		fade.set_color(1, Color(1, 1, 1, 0))
		bits.color_ramp = fade
	bits.scale_amount_min = 0.5
	bits.scale_amount_max = 1.5
	bits.particle_flag_align_y = kind == Bits.Kind.SLIVER
	if kind in [Bits.Kind.STAR, Bits.Kind.SMOKE, Bits.Kind.DUST]:
		bits.angle_max = 180.0
	return bits


func _chunks(at: Vector3, color: Color, amount: int, speed: float, seconds: float, size: float, way := Vector3.ZERO, kind := Bits.Kind.DOT) -> CPUParticles3D:
	var bits := _particles(color, amount, size, kind)
	bits.explosiveness = 0.95
	bits.lifetime = seconds
	bits.direction = (way + Vector3.UP * 0.6).normalized()
	bits.spread = 80.0 if way == Vector3.ZERO else 45.0
	bits.gravity = Vector3(0, -14, 0)
	if kind in [Bits.Kind.SMOKE, Bits.Kind.DUST, Bits.Kind.FLAME]:  # light: they stop in the air and rise
		bits.gravity = Vector3(0, 1.5, 0)
		bits.damping_min = speed
		bits.damping_max = speed * 1.6
	bits.initial_velocity_min = speed * 0.4
	bits.initial_velocity_max = speed
	bits.position = at
	add_child(bits)
	bits.emitting = true
	bits.finished.connect(bits.queue_free)
	return bits


## Sparks left behind by something that moves; seconds = 0: for as long as it lives.
func _trail(where: Node3D, color: Color, seconds: float, size := 0.5, kind := Bits.Kind.DOT, amount := 12) -> CPUParticles3D:
	var bits := _particles(color, amount, 0.07 + size * 0.14, kind)
	bits.one_shot = false
	bits.lifetime = 0.35 if kind != Bits.Kind.DUST else 0.55
	bits.local_coords = false
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	bits.emission_sphere_radius = size * 0.6
	bits.gravity = Vector3(0, 1.5, 0)
	bits.initial_velocity_max = 0.8
	if seconds > 0.0:
		bits.position.y = 0.9 if kind != Bits.Kind.DUST else 0.3
	where.add_child(bits)
	bits.emitting = true
	if seconds > 0.0:
		var tween := bits.create_tween()
		tween.tween_interval(seconds)
		tween.tween_callback(func() -> void: bits.emitting = false)
		tween.tween_interval(0.5)
		tween.tween_callback(bits.queue_free)
	return bits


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
