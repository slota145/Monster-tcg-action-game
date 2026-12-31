class_name HeroBody
extends Node3D
## A hero built from simple solids and moved in code: enough to feel the fight before the real models.
## Forward is +X. The parts called here: "body", "head", "arm_l", "arm_r", "leg_*", "spin".

var _hero: Heroes.Hero
var _tilt := Node3D.new()
var _parts: Dictionary[String, Node3D] = {}
var _looks: Array[StandardMaterial3D] = []
var _colors: Array[Color] = []
var _walk := 0.0
var _pace := 0.0
var _hit := 0.0
var _swing := 0.0
var _swing_time := 0.3
var _down := 0.0
var _shield := MeshInstance3D.new()


func _init(hero: Heroes.Hero) -> void:
	_hero = hero
	add_child(_tilt)
	match hero.id:
		&"iskrak": _make_iskrak()
		&"glazomir": _make_glazomir()
		_: _make_szkwalia()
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


## Moves the parts. `moving` = meters per second, along the ground.
func animate(delta: float, fighter: BattleSim.Fighter, moving: Vector2) -> void:
	_pace = lerpf(_pace, clampf(moving.length() / _hero.speed, 0.0, 1.3), 1.0 - exp(-12.0 * delta))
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


## Slim, a coat of embers and a burning head.
func _make_iskrak() -> void:
	var coat := _look(Color("#5a1f2e"))
	var skin := _look(Color("#2b1a2e"))
	var fire := _look(Color("#ff7a1e"), 1.6)
	var core := _look(Color("#ffd76a"), 2.4)
	var body := _joint("body", Vector3(0, 0.75, 0))
	_solid(body, _cone(0.52, 0.26, 0.95), Vector3(0, 0.3, 0), coat)
	_solid(body, _cone(0.28, 0.28, 0.12), Vector3(0, 0.36, 0), fire)
	for z: float in [-0.36, 0.36]:
		_solid(body, _cone(0.24, 0.05, 0.3, 5), Vector3(0, 0.78, z), coat, Vector3(signf(z) * 0.9, 0, 0))
	var head := _joint("head", Vector3(0.04, 1.02, 0), "body")
	_solid(head, _ball(0.27), Vector3.ZERO, skin)
	for z: float in [-0.11, 0.11]:
		_solid(head, _box(0.06, 0.07, 0.10), Vector3(0.24, 0.03, z), core)
	for i: int in 5:
		var a := i * TAU / 5.0
		_solid(head, _cone(0.15, 0.0, 0.5 + 0.12 * (i % 2), 5), Vector3(cos(a) * 0.13 - 0.06, 0.34, sin(a) * 0.13), fire, Vector3(sin(a) * 0.35, 0, -cos(a) * 0.35 + 0.35))
	_solid(head, _cone(0.12, 0.0, 0.62, 5), Vector3(-0.04, 0.4, 0), core, Vector3(0, 0, 0.3))
	for s: String in ["l", "r"]:
		var z := -0.4 if s == "l" else 0.4
		var arm := _joint("arm_" + s, Vector3(0, 0.62, z), "body")
		_solid(arm, _cone(0.08, 0.12, 0.5, 5), Vector3(0, -0.24, 0), coat)
		_solid(arm, _ball(0.15, 6), Vector3(0.02, -0.55, 0), fire)
		var leg := _joint("leg_" + s, Vector3(0, 0.55, z * 0.5))
		_solid(leg, _cone(0.10, 0.13, 0.55, 5), Vector3(0, -0.26, 0), skin)


## A walking pile of rock with golden cracks.
func _make_glazomir() -> void:
	var rock := _look(Color("#6a6478"))
	var dark := _look(Color("#45405a"))
	var moss := _look(Color("#3f7a4a"))
	var gold := _look(Color("#ffc04a"), 1.8)
	var body := _joint("body", Vector3(0, 0.95, 0))
	_solid(body, _box(0.95, 1.0, 1.35), Vector3(0, 0.25, 0), rock, Vector3(0.05, 0.1, -0.1))
	_solid(body, _box(0.7, 0.4, 0.9), Vector3(0.03, -0.35, 0), dark)
	_solid(body, _box(0.06, 0.55, 0.12), Vector3(0.5, 0.25, 0.05), gold, Vector3(0.5, 0, -0.1))
	_solid(body, _box(0.06, 0.4, 0.10), Vector3(0.49, 0.2, 0.2), gold, Vector3(-0.7, 0, -0.1))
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
