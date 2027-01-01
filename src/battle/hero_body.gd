class_name HeroBody
extends Node3D
## A hero moved in code: a model from tools/blender/make_heroes.py, or simple solids until it has one.
## Forward is +X. The parts called here: "body", "head", "arm_*", "leg_*", "spin"; models also have
## "fore_*" (elbows), "shin_*" (knees), "cloth_*" (loose cloth), "hair_*" (flames) and "float_*" (hovering things).

const MODELS := "res://assets/models/heroes/%s.glb"

## Where the health bar hangs.
var tall := 2.35

var _hero: Heroes.Hero
var _tilt := Node3D.new()
var _parts: Dictionary[String, Node3D] = {}
var _looks: Array[StandardMaterial3D] = []
var _colors: Array[Color] = []
var _walk := 0.0
var _pace := 0.0
## Time of the flames.
var _fire := randf() * 10.0
var _hit := 0.0
var _swing := 0.0
var _swing_time := 0.3
var _down := 0.0
var _shield := MeshInstance3D.new()
var _aura := Node3D.new()


## Clothes of the keeper being built.
var _coat: Color
var _flame: Color


func _init(hero: Heroes.Hero, coat := Color("#7a3f5c"), flame := Color("#ffc65a")) -> void:
	_coat = coat
	_flame = flame
	_hero = hero
	add_child(_tilt)
	if ResourceLoader.exists(MODELS % hero.id):
		_take_model(load(MODELS % hero.id) as PackedScene)
	else:
		_build()
	_make_aura(hero.level)
	var ball := SphereMesh.new()
	ball.radius = 1.35
	ball.height = 2.7
	ball.radial_segments = 10
	ball.rings = 5
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(1.0, 0.8, 0.4, 0.28)
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_shield.mesh = ball
	_shield.material_override = look
	_shield.position.y = 1.1
	_shield.visible = false
	_shield.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shield)


func _build() -> void:
	match _hero.id:
		&"glazomir": _make_glazomir()
		&"perlosz": _make_perlosz()
		&"switka": _make_switka()
		&"zgliszcz": _make_zgliszcz()
		&"latarnik": _make_latarnik()
		_: _make_szkwalia()


## The parts of a model are its nodes; the two materials are made here, so that a hit can light them up.
func _take_model(scene: PackedScene) -> void:
	var paint := _look(Color.WHITE)
	paint.emission = Color.BLACK
	paint.metallic_specular = 0.15
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED  # cloth is seen from both sides
	_colors[-1] = Color.BLACK
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.vertex_color_use_as_albedo = true
	glow.vertex_color_is_srgb = true
	glow.albedo_color = Color(1.35, 1.2, 1.1)
	tall = 2.75
	var model := scene.instantiate()
	_tilt.add_child(model)
	for node: Node in model.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		part.set_meta("rest", part.position.y)
		_parts[String(part.name)] = part
		for i: int in part.mesh.get_surface_count():
			part.set_surface_override_material(i, glow if part.mesh.surface_get_material(i).resource_name == "glow" else paint)


## The player with their lantern.
static func keeper(coat: Color, flame: Color) -> HeroBody:
	var hero := Heroes.Hero.new()
	hero.id = &"latarnik"
	hero.speed = 6.0
	return HeroBody.new(hero, coat, flame)


## Moves the parts. `moving` = meters per second, along the ground.
func animate(delta: float, fighter: BattleSim.Fighter, moving: Vector2) -> void:
	_pace = lerpf(_pace, clampf(moving.length() / _hero.speed, 0.0, 1.3), 1.0 - exp(-12.0 * delta))
	_fire += delta
	_walk += delta * (3.0 + _pace * 9.0)
	_hit = maxf(0.0, _hit - delta * 6.0)
	_swing = maxf(0.0, _swing - delta / _swing_time)
	rotation.y = lerp_angle(rotation.y, -fighter.facing.angle(), 1.0 - exp(-18.0 * delta))
	var step := sin(_walk) * _pace
	for part: String in _parts:
		var side := 1.0 if part.ends_with("l") else -1.0
		if part.begins_with("leg"):
			_parts[part].rotation.z = step * side * (0.8 if "front" not in part else -0.8)
		elif part.begins_with("arm"):
			var strike := sin(_swing * PI)
			_parts[part].rotation.z = -step * side * 0.6 + strike * 2.0
			_parts[part].rotation.y = strike * side * -0.5
		elif part.begins_with("shin"):  # a knee bends when its leg swings forward
			_parts[part].rotation.z = -maxf(0.0, cos(_walk) * side) * _pace * 1.1
		elif part.begins_with("fore"):
			_parts[part].rotation.z = _pace * 0.35 - sin(_swing * PI) * 0.5
		elif part.begins_with("cloth"):
			var back := 1.0 if part.trim_prefix("cloth_").begins_with("b") else 0.35
			_parts[part].rotation.z = -back * (_pace * 0.55 + sin(_walk * 2.0 + side) * (0.03 + 0.10 * _pace)) - (maxf(0.0, step * side) * -0.5 if back < 1.0 else 0.0)
			_parts[part].rotation.x = sin(_walk * 1.3 + side * 2.0) * 0.04 - side * 0.10 * _pace
		elif part.begins_with("hair"):
			var i := part.unicode_at(part.length() - 1)
			_parts[part].scale = Vector3(1.0, 1.0 + 0.16 * sin(_fire * 9.0 + i * 1.9) + 0.07 * sin(_fire * 23.0 + i), 1.0)
			_parts[part].rotation.z = _pace * 0.45 + 0.09 * sin(_fire * 7.0 + i * 2.3)
			_parts[part].rotation.x = 0.08 * sin(_fire * 5.5 + i * 1.3)
		elif part.begins_with("float"):
			_parts[part].position.y = _parts[part].get_meta("rest") + sin(_fire * 3.0) * 0.035
			_parts[part].rotation.y += delta * 1.6
	_aura.rotation.y += delta * 2.2
	if _parts.has("spin"):
		_parts["spin"].rotation.y += delta * 3.0
	_parts["body"].position.y = _parts["body"].get_meta("rest") + absf(cos(_walk)) * 0.10 * _pace + sin(_walk * 0.5) * 0.03
	var stunned := fighter.stun > 0.0
	_tilt.rotation.z = -_pace * 0.16 - sin(_swing * PI) * 0.25
	_tilt.rotation.x = sin(_walk * 3.0) * 0.12 if stunned else 0.0
	if fighter.casting >= 0:
		_tilt.scale = _tilt.scale.lerp(Vector3(1.12, 0.88, 1.12), 1.0 - exp(-20.0 * delta))
	else:
		_tilt.scale = _tilt.scale.lerp(Vector3.ONE, 1.0 - exp(-14.0 * delta))
	if not fighter.alive():
		_down = minf(1.0, _down + delta * 2.5)
		_tilt.rotation.z = _down * _down * 1.5
		_tilt.position.y = -_down * 0.2
	_shield.visible = fighter.shield > 0.0
	_shield.scale = Vector3.ONE * (1.0 + sin(_walk * 1.7) * 0.03)
	for i: int in _looks.size():
		_looks[i].emission = _colors[i].lerp(Color.WHITE, _hit)
		_looks[i].emission_energy_multiplier = lerpf(_looks[i].get_meta("glow"), 1.6, _hit)


func strike(seconds := 0.3) -> void:
	_swing = 1.0
	_swing_time = seconds


func flash() -> void:
	_hit = 1.0


## In a bush: the player still sees their own hero, only paler.
func fade(amount: float) -> void:
	for node: Node in _tilt.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).transparency = amount


func _look(color: Color, glow := 0.0) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.roughness = 0.9
	look.emission_enabled = true
	look.emission = color
	look.emission_energy_multiplier = glow
	look.set_meta("glow", glow)
	_looks.append(look)
	_colors.append(color)
	return look


func _joint(part: String, at: Vector3, parent := "") -> Node3D:
	var node := Node3D.new()
	node.position = at
	node.set_meta("rest", at.y)
	(_parts[parent] if parent else _tilt).add_child(node)
	_parts[part] = node
	return node


func _solid(where: Node3D, mesh: Mesh, at: Vector3, look: Material, turn := Vector3.ZERO, size := Vector3.ONE) -> void:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = look
	m.position = at
	m.rotation = turn
	m.scale = size
	where.add_child(m)


static func _box(x: float, y: float, z: float) -> BoxMesh:
	var mesh := BoxMesh.new()
	mesh.size = Vector3(x, y, z)
	return mesh


static func _cone(low: float, high: float, tall: float, sides := 6) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.bottom_radius = low
	mesh.top_radius = high
	mesh.height = tall
	mesh.radial_segments = sides
	mesh.rings = 1
	return mesh


static func _ball(radius: float, sides := 7) -> SphereMesh:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = sides
	mesh.rings = 3
	return mesh


## A walking pile of rock with golden cracks.
func _make_glazomir() -> void:
	var rock := _look(Color("#6a6478"))
	var dark := _look(Color("#45405a"))
	var moss := _look(Color("#3f7a4a"))
	var gold := _look(Color("#ffc04a"), 1.8)
	var body := _joint("body", Vector3(0, 0.95, 0))
	_solid(body, _box(0.95, 1.0, 1.35), Vector3(0, 0.25, 0), rock, Vector3(0.05, 0.1, -0.1))
	_solid(body, _box(0.7, 0.4, 0.9), Vector3(0.03, -0.35, 0), dark)
	_solid(body, _box(0.06, 0.4, 0.4), Vector3(0.5, 0.28, 0.05), gold, Vector3(PI / 4.0, 0, -0.1))
	_solid(body, _box(0.08, 0.2, 0.2), Vector3(0.5, 0.28, 0.05), dark, Vector3(PI / 4.0, 0, -0.1))
	_solid(body, _box(0.7, 0.18, 1.1), Vector3(-0.1, 0.8, 0), moss, Vector3(0.05, 0.2, 0))
	for z: float in [-0.75, 0.75]:
		_solid(body, _ball(0.42, 6), Vector3(0, 0.62, z), dark)
		_solid(body, _cone(0.2, 0.0, 0.45, 5), Vector3(-0.05, 1.05, z), rock, Vector3(signf(z) * 0.4, 0, 0))
	var head := _joint("head", Vector3(0.42, 0.72, 0), "body")
	_solid(head, _box(0.5, 0.42, 0.52), Vector3.ZERO, rock)
	for z: float in [-0.14, 0.14]:
		_solid(head, _box(0.06, 0.08, 0.13), Vector3(0.25, 0.04, z), gold)
	for s: String in ["l", "r"]:
		var z := -0.88 if s == "l" else 0.88
		var arm := _joint("arm_" + s, Vector3(0, 0.5, z), "body")
		_solid(arm, _box(0.32, 0.6, 0.32), Vector3(0, -0.35, 0), rock)
		_solid(arm, _box(0.56, 0.52, 0.54), Vector3(0.05, -0.85, 0), dark, Vector3(0, 0.3, 0))
		_solid(arm, _box(0.58, 0.08, 0.2), Vector3(0.05, -0.82, 0), gold, Vector3(0, 0.3, 0))
		var leg := _joint("leg_" + s, Vector3(0, 0.6, z * 0.42))
		_solid(leg, _box(0.44, 0.6, 0.44), Vector3(0, -0.3, 0), dark)


## A long, light beast with sail-like fins, on four legs.
func _make_szkwalia() -> void:
	var fur := _look(Color("#d8eef0"))
	var teal := _look(Color("#1f9c95"))
	var deep := _look(Color("#1d3f63"))
	var glow := _look(Color("#7dfff0"), 1.8)
	var body := _joint("body", Vector3(0, 0.85, 0))
	_solid(body, _ball(0.5, 8), Vector3(0.2, 0, 0), fur, Vector3.ZERO, Vector3(1.3, 0.95, 0.85))
	_solid(body, _ball(0.4, 8), Vector3(-0.5, 0, 0), teal, Vector3.ZERO, Vector3(1.2, 0.85, 0.8))
	for i: int in 3:
		_solid(body, _cone(0.24, 0.0, 0.75 - i * 0.14, 4), Vector3(0.3 - i * 0.42, 0.55 - i * 0.06, 0), glow, Vector3(0, 0, 0.7), Vector3(1, 1, 0.3))
	for z: float in [-1.0, 1.0]:
		_solid(body, _cone(0.34, 0.0, 1.15, 4), Vector3(-0.2, 0.25, z * 0.62), teal, Vector3(z * 1.15, 0, 0.5), Vector3(1, 1, 0.22))
	var head := _joint("head", Vector3(0.88, 0.32, 0), "body")
	_solid(head, _ball(0.32, 7), Vector3.ZERO, fur)
	_solid(head, _cone(0.2, 0.05, 0.5, 5), Vector3(0.36, -0.06, 0), deep, Vector3(0, 0, -PI * 0.5))
	for z: float in [-1.0, 1.0]:
		_solid(head, _box(0.10, 0.09, 0.06), Vector3(0.2, 0.1, z * 0.22), glow)
		_solid(head, _cone(0.13, 0.0, 0.65, 4), Vector3(-0.2, 0.34, z * 0.17), teal, Vector3(z * 0.3, 0, 0.8))
	for i: int in 3:
		_solid(body, _ball(0.2 - i * 0.045, 6), Vector3(-1.0 - i * 0.3, 0.08 + i * 0.13, 0), glow if i == 2 else teal)
	for s: String in ["front_l", "front_r", "l", "r"]:
		var z := -0.28 if s.ends_with("l") else 0.28
		var leg := _joint("leg_" + s, Vector3(0.45 if "front" in s else -0.55, 0.7, z))
		_solid(leg, _cone(0.07, 0.14, 0.7, 5), Vector3(0, -0.33, 0), deep)


## A broad crab with a pearl shell, two claws and eyes on stalks.
func _make_perlosz() -> void:
	var shell := _look(Color("#3b6fb0"))
	var pearl := _look(Color("#e4e9ff"))
	var skin := _look(Color("#e07a6a"))
	var glow := _look(Color("#58c8ff"), 1.8)
	var body := _joint("body", Vector3(0, 0.7, 0))
	_solid(body, _ball(0.75, 9), Vector3(-0.1, 0.1, 0), shell, Vector3.ZERO, Vector3(0.95, 0.75, 1.2))
	_solid(body, _ball(0.55, 8), Vector3(0.18, -0.12, 0), skin, Vector3.ZERO, Vector3(1.0, 0.6, 1.25))
	for i: int in 5:
		_solid(body, _ball(0.2 - absf(i - 2.0) * 0.035, 7), Vector3(-0.15, 0.62 - absf(i - 2.0) * 0.12, (i - 2) * 0.34), pearl)
	_solid(body, _ball(0.2, 8), Vector3(-0.5, 0.45, 0), glow)
	var head := _joint("head", Vector3(0.5, 0.2, 0), "body")
	for z: float in [-0.2, 0.2]:
		_solid(head, _cone(0.05, 0.05, 0.4, 5), Vector3(0.05, 0.2, z), skin)
		_solid(head, _ball(0.12, 7), Vector3(0.07, 0.44, z), glow)
	for s: String in ["l", "r"]:
		var z := -0.85 if s == "l" else 0.85
		var arm := _joint("arm_" + s, Vector3(0.25, 0.1, z), "body")
		_solid(arm, _cone(0.12, 0.12, 0.5, 5), Vector3(0.15, -0.12, 0), skin, Vector3(0, 0, 1.0))
		_solid(arm, _ball(0.33, 7), Vector3(0.5, -0.05, 0), shell, Vector3.ZERO, Vector3(1.2, 0.8, 0.8))
		_solid(arm, _cone(0.14, 0.0, 0.45, 4), Vector3(0.92, 0.07, 0.1), pearl, Vector3(0, 0, -1.5))
		_solid(arm, _cone(0.14, 0.0, 0.45, 4), Vector3(0.92, -0.1, -0.1), pearl, Vector3(0, 0, -1.7))
	for i: int in 3:
		for s: String in ["l", "r"]:
			var side := -1.0 if s == "l" else 1.0
			var leg := _joint("leg_%d_%s" % [i, s], Vector3(0.25 - i * 0.35, 0.55, side * 0.6))
			_solid(leg, _cone(0.05, 0.11, 0.65, 5), Vector3(0, -0.24, side * 0.18), skin, Vector3(side * -0.6, 0, 0))


## A moth of light: thin, with four wide wings and a lantern in the belly.
func _make_switka() -> void:
	var fur := _look(Color("#f3e6cf"))
	var wing := _look(Color("#ffd98a"), 0.35)
	var spot := _look(Color("#c96f9a"))
	var glow := _look(Color("#fff2a8"), 2.4)
	var body := _joint("body", Vector3(0, 1.15, 0))
	_solid(body, _ball(0.3, 8), Vector3(0, 0.15, 0), fur, Vector3.ZERO, Vector3(1.0, 1.15, 1.0))
	_solid(body, _ball(0.27, 7), Vector3(-0.08, -0.3, 0), glow, Vector3.ZERO, Vector3(0.85, 1.4, 0.85))
	_solid(body, _cone(0.36, 0.2, 0.2, 9), Vector3(0, 0.36, 0), fur)
	var head := _joint("head", Vector3(0.05, 0.62, 0), "body")
	_solid(head, _ball(0.24, 8), Vector3.ZERO, fur)
	for z: float in [-1.0, 1.0]:
		_solid(head, _ball(0.1, 7), Vector3(0.17, 0.03, z * 0.12), spot)
		_solid(head, _cone(0.09, 0.0, 0.6, 4), Vector3(0.05, 0.4, z * 0.2), wing, Vector3(z * 0.5, 0, -0.35), Vector3(1, 1, 0.4))
	for s: String in ["l", "r"]:
		var z := -1.0 if s == "l" else 1.0
		var arm := _joint("arm_" + s, Vector3(-0.12, 0.25, z * 0.18), "body")
		_solid(arm, _cone(0.62, 0.12, 1.25, 5), Vector3(-0.1, 0.3, z * 0.62), wing, Vector3(z * -1.05, 0, 0.1), Vector3(1, 1, 0.12))
		_solid(arm, _cone(0.42, 0.1, 0.85, 5), Vector3(-0.15, -0.28, z * 0.46), wing, Vector3(z * -2.0, 0, 0.1), Vector3(1, 1, 0.12))
		_solid(arm, _ball(0.17, 7), Vector3(-0.06, 0.4, z * 0.85), spot, Vector3.ZERO, Vector3(0.6, 1, 1))
		var leg := _joint("leg_" + s, Vector3(0, 0.6, z * 0.12))
		_solid(leg, _cone(0.03, 0.06, 0.55, 4), Vector3(0, -0.25, 0), spot)


## A tall guardian of burnt wood: a skull-like mask, branching horns, embers under the bark.
func _make_zgliszcz() -> void:
	var bark := _look(Color("#2c2333"))
	var ash := _look(Color("#6a6070"))
	var mask := _look(Color("#cfc3b8"))
	var ember := _look(Color("#ff5a2a"), 1.8)
	var gloom := _look(Color("#a04cff"), 1.7)
	var body := _joint("body", Vector3(0, 1.0, 0))
	_solid(body, _cone(0.34, 0.56, 1.0, 6), Vector3(0, 0.2, 0), bark, Vector3(0, 0, -0.18))
	for i: int in 3:
		_solid(body, _box(0.07, 0.1, 0.5 - i * 0.12), Vector3(0.45 - i * 0.05, 0.42 - i * 0.24, 0), ember, Vector3(0.3 * (i - 1), 0, 0))
	for i: int in 7:
		_solid(body, _cone(0.2, 0.0, 0.7, 4), Vector3(-0.28, 0.6 - i * 0.05, (i - 3) * 0.17), ash, Vector3((i - 3) * 0.15, 0, 0.9))
	var head := _joint("head", Vector3(0.24, 0.92, 0), "body")
	_solid(head, _cone(0.12, 0.27, 0.6, 5), Vector3(0.12, -0.05, 0), mask, Vector3(0, 0, 0.35))
	for z: float in [-1.0, 1.0]:
		_solid(head, _box(0.08, 0.09, 0.11), Vector3(0.3, 0.1, z * 0.12), gloom)
		_solid(head, _cone(0.09, 0.05, 0.6, 5), Vector3(-0.05, 0.42, z * 0.32), bark, Vector3(z * 0.75, 0, 0.2))
		_solid(head, _cone(0.06, 0.0, 0.55, 5), Vector3(-0.1, 0.86, z * 0.5), bark, Vector3(z * -0.1, 0, 0.1))
		_solid(head, _cone(0.05, 0.0, 0.42, 5), Vector3(0.1, 0.68, z * 0.52), ember, Vector3(z * 0.3, 0, -0.7))
	for s: String in ["l", "r"]:
		var z := -0.62 if s == "l" else 0.62
		var arm := _joint("arm_" + s, Vector3(0, 0.55, z), "body")
		_solid(arm, _cone(0.1, 0.17, 0.75, 5), Vector3(0, -0.32, 0), bark)
		for i: int in 3:
			_solid(arm, _cone(0.06, 0.0, 0.38, 4), Vector3(0.1, -0.84, (i - 1) * 0.1), gloom, Vector3(0, 0, PI + 0.3))
		var leg := _joint("leg_" + s, Vector3(0, 0.75, z * 0.4))
		_solid(leg, _cone(0.1, 0.17, 0.75, 5), Vector3(0, -0.36, 0), ash)


## Lantern flames that circle a hero scanned many times: one for each level above the first; at the top also a ring.
func _make_aura(level: int) -> void:
	add_child(_aura)
	var gold := StandardMaterial3D.new()
	gold.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gold.albedo_color = Color(2.2, 1.5, 0.6)
	for i: int in level - 1:
		var a := i * TAU / maxf(1.0, level - 1.0)
		_solid(_aura, _ball(0.09, 6), Vector3(cos(a) * 1.05, 1.3, sin(a) * 1.05), gold, Vector3.ZERO, Vector3(1, 1.7, 1))
	if level >= 5:
		var ring := TorusMesh.new()
		ring.inner_radius = 0.95
		ring.outer_radius = 1.02
		ring.rings = 28
		ring.ring_segments = 4
		_solid(_aura, ring, Vector3(0, 0.12, 0), gold)
	for node: Node in _aura.get_children():
		(node as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The player on an expedition: a small figure in a wide hooded coat, with a lantern on a hooked stick.
func _make_latarnik() -> void:
	var coat := _look(_coat)
	var lining := _look(Color("#3a2a4c"))
	var scarf := _look(Color("#e0a04a"))
	var skin := _look(Color("#e8c0a0"))
	var glow := _look(_flame, 2.6)
	var body := _joint("body", Vector3(0, 0.6, 0))
	_solid(body, _cone(0.52, 0.2, 0.95, 7), Vector3(0, 0.22, 0), coat)
	_solid(body, _cone(0.27, 0.21, 0.16, 8), Vector3(0, 0.66, 0), scarf)
	_solid(body, _box(0.12, 0.34, 0.1), Vector3(-0.26, 0.5, 0.12), scarf, Vector3(0, 0, -0.5))
	var head := _joint("head", Vector3(0, 0.92, 0), "body")
	_solid(head, _ball(0.24, 8), Vector3(0.05, 0, 0), skin)
	_solid(head, _cone(0.36, 0.02, 0.62, 7), Vector3(-0.08, 0.16, 0), coat, Vector3(0, 0, 0.35))
	for z: float in [-0.09, 0.09]:
		_solid(head, _box(0.04, 0.09, 0.05), Vector3(0.27, 0.0, z), lining)
	var arm := _joint("arm_r", Vector3(0.05, 0.5, 0.3), "body")
	_solid(arm, _cone(0.08, 0.11, 0.45, 5), Vector3(0.16, -0.08, 0), coat, Vector3(0, 0, 1.1))
	_solid(arm, _cone(0.035, 0.03, 1.5, 5), Vector3(0.42, 0.15, 0), lining, Vector3(0, 0, -0.25))
	_solid(arm, _cone(0.13, 0.16, 0.26, 6), Vector3(0.78, 0.62, 0), glow)
	_solid(arm, _cone(0.19, 0.02, 0.14, 6), Vector3(0.78, 0.82, 0), lining)
	var other := _joint("arm_l", Vector3(0, 0.5, -0.3), "body")
	_solid(other, _cone(0.08, 0.11, 0.5, 5), Vector3(0, -0.2, -0.05), coat)
	for s: String in ["l", "r"]:
		var leg := _joint("leg_" + s, Vector3(0, 0.38, -0.15 if s == "l" else 0.15))
		_solid(leg, _cone(0.1, 0.08, 0.38, 5), Vector3(0.02, -0.19, 0), lining)
