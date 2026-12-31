class_name Folk
extends Node3D
## People of the market, built from simple solids like the heroes. Forward is +X. They breathe, look around and
## sometimes wave.

## coat, trim, skin, size, hat, hold, beard, hair
const LOOKS: Dictionary[StringName, Dictionary] = {
	&"fela": {"coat": "#2f8f8a", "trim": "#ffd27a", "skin": "#d9a07a", "hat": "bun", "hair": "#4a2436", "hold": "cards", "wide": 1.15},
	&"igielka": {"coat": "#8a4fb0", "trim": "#f0e0c8", "skin": "#f0c8a8", "hat": "cap", "hair": "#c8c4d8", "hold": "needle", "wide": 0.8, "tall": 1.12},
	&"plotka": {"coat": "#c0683a", "trim": "#5a2f4a", "skin": "#e8b898", "hat": "scarf", "hair": "#d85a4a", "hold": "paper", "wide": 1.2, "tall": 0.88},
	&"szprot": {"coat": "#28406e", "trim": "#f0e8d0", "skin": "#e0a888", "hat": "captain", "hair": "#e8e8f0", "beard": true, "hold": "", "wide": 1.1},
	&"cesia": {"coat": "#e8c04a", "trim": "#fff4d0", "skin": "#f4d0b0", "hat": "braids", "hair": "#f0a040", "hold": "lamp", "wide": 0.85, "tall": 0.85},
	&"mruk": {"coat": "#5c6068", "trim": "#7a5a3c", "skin": "#b88a70", "hat": "fur", "hair": "#a8a4a0", "beard": true, "hold": "", "wide": 1.4, "tall": 1.15},
	&"pyl": {"coat": "#4a3a70", "trim": "#c0b0e0", "skin": "#e8d0b8", "hat": "tall", "hair": "#e0dce8", "hold": "book", "wide": 0.85, "tall": 1.1, "glasses": true},
	&"trach": {"coat": "#58b090", "trim": "#f0f0e0", "skin": "#c88a60", "hat": "cap", "hair": "#30242c", "hold": "", "wide": 0.85, "tall": 0.82},
	&"jagna": {"coat": "#a03028", "trim": "#ffb040", "skin": "#e8b090", "hat": "fire", "hair": "#ff7a20", "hold": "torch", "wide": 0.95},
	&"oktawia": {"coat": "#e8e4f4", "trim": "#e0a930", "skin": "#8a5a44", "hat": "crown", "hair": "#241c30", "hold": "staff", "wide": 1.0, "tall": 1.2},
}

var _body := Node3D.new()
var _head := Node3D.new()
var _arm := Node3D.new()
var _twin: Folk
var _time := randf() * 20.0
var _wave := 0.0


func _init(who: StringName, second := false) -> void:
	var look := LOOKS[who]
	var wide: float = look["wide"]
	var coat := _paint(look["coat"] if not second else "#d0705a")
	var trim := _paint(look["trim"])
	var skin := _paint(look["skin"])
	var hair := _paint(look["hair"], 1.6 if look["hat"] == "fire" else 0.0)
	var dark := _paint("#2a2238")
	add_child(_body)
	scale = Vector3.ONE * float(look.get("tall", 1.0))
	_solid(_body, HeroBody._cone(0.46 * wide, 0.24 * wide, 1.15, 8), Vector3(0, 0.68, 0), coat)
	_solid(_body, HeroBody._cone(0.48 * wide, 0.46 * wide, 0.12, 8), Vector3(0, 0.15, 0), trim)
	_solid(_body, HeroBody._cone(0.36 * wide, 0.34 * wide, 0.1, 8), Vector3(0, 0.75, 0), trim)
	_solid(_body, HeroBody._cone(0.28 * wide, 0.22 * wide, 0.12, 8), Vector3(0, 1.26, 0), trim)
	for z: float in [-0.16, 0.16]:
		_solid(_body, HeroBody._box(0.34, 0.12, 0.17), Vector3(0.08, 0.05, z), dark)
	_head.position = Vector3(0, 1.52, 0)
	_body.add_child(_head)
	_solid(_head, HeroBody._ball(0.26, 9), Vector3.ZERO, skin)
	_solid(_head, HeroBody._ball(0.06, 5), Vector3(0.27, -0.03, 0), skin)
	for z: float in [-0.1, 0.1]:
		_solid(_head, HeroBody._box(0.04, 0.09, 0.05), Vector3(0.24, 0.05, z), dark)
	if look.get("glasses"):
		for z: float in [-0.11, 0.11]:
			_solid(_head, HeroBody._cone(0.09, 0.09, 0.03, 8), Vector3(0.28, 0.05, z), trim, Vector3(0, 0, PI * 0.5))
	if look.get("beard"):
		_solid(_head, HeroBody._cone(0.04, 0.22, 0.42, 6), Vector3(0.16, -0.27, 0), hair, Vector3(0, 0, 0.2))
	_hat(look["hat"], hair, trim, coat)
	for side: float in [-1.0, 1.0]:
		var arm := _arm if side > 0.0 else Node3D.new()
		arm.position = Vector3(0, 1.14, side * 0.27 * wide)
		_body.add_child(arm)
		_solid(arm, HeroBody._cone(0.09, 0.12, 0.5, 6), Vector3(0.12, -0.2, side * 0.05), coat, Vector3(0, 0, 0.55))
		_solid(arm, HeroBody._ball(0.09, 6), Vector3(0.27, -0.42, side * 0.05), skin)
		if side > 0.0:
			_thing(arm, look["hold"], trim, dark)
	if who == &"trach" and not second:
		_twin = Folk.new(who, true)
		_twin.scale = Vector3.ONE
		_twin.position = Vector3(-0.1, 0, -0.85)
		_body.position.z = 0.15
		add_child(_twin)


func _process(delta: float) -> void:
	_time += delta
	_body.scale = Vector3(1, 1.0 + sin(_time * 1.9) * 0.012, 1)
	_body.rotation.z = sin(_time * 0.8) * 0.02
	_head.rotation.y = sin(_time * 0.37) * 0.35 * smoothstep(-0.2, 0.6, sin(_time * 0.21))
	_head.rotation.z = sin(_time * 1.1) * 0.03
	_wave = maxf(0.0, _wave - delta)
	var up := smoothstep(0.0, 0.3, _wave) * smoothstep(1.4, 1.1, _wave)
	_arm.rotation = Vector3(sin(_time * 11.0) * 0.25 * up, 0, sin(_time * 1.3) * 0.05 + up * 1.5)


func wave() -> void:
	_wave = 1.4
	if _twin:
		_twin.wave()


func _hat(kind: String, hair: Material, trim: Material, coat: Material) -> void:
	var up := Vector3(-0.03, 0.17, 0)
	if kind != "fire" and kind != "scarf":
		_solid(_head, HeroBody._ball(0.28, 8), Vector3(-0.05, 0.05, 0), hair)
	match kind:
		"bun":
			_solid(_head, HeroBody._ball(0.16, 7), up + Vector3(-0.1, 0.2, 0), hair)
			_solid(_head, HeroBody._cone(0.02, 0.02, 0.5, 4), up + Vector3(-0.1, 0.2, 0), trim, Vector3(1.2, 0, 0))
		"cap":
			_solid(_head, HeroBody._cone(0.29, 0.24, 0.14, 8), up + Vector3(0, 0.06, 0), trim)
			_solid(_head, HeroBody._box(0.22, 0.03, 0.34), up + Vector3(0.28, 0.0, 0), trim)
		"scarf":
			_solid(_head, HeroBody._ball(0.31, 8), Vector3(-0.07, 0.05, 0), hair)
			_solid(_head, HeroBody._cone(0.02, 0.16, 0.26, 5), Vector3(-0.3, -0.12, 0), hair, Vector3(0, 0, -0.5))
		"captain":
			_solid(_head, HeroBody._cone(0.27, 0.36, 0.18, 9), up + Vector3(0, 0.09, 0), trim)
			_solid(_head, HeroBody._cone(0.29, 0.29, 0.07, 9), up, coat)
			_solid(_head, HeroBody._box(0.2, 0.03, 0.36), up + Vector3(0.28, -0.03, 0), coat)
		"braids":
			for z: float in [-0.27, 0.27]:
				_solid(_head, HeroBody._cone(0.04, 0.09, 0.42, 5), Vector3(-0.05, -0.18, z), hair)
				_solid(_head, HeroBody._ball(0.06, 5), Vector3(-0.05, -0.4, z), trim)
		"fur":
			_solid(_head, HeroBody._cone(0.36, 0.3, 0.26, 7), up + Vector3(0, 0.08, 0), trim)
		"tall":
			_solid(_head, HeroBody._cone(0.4, 0.4, 0.04, 9), up, coat)
			_solid(_head, HeroBody._cone(0.24, 0.27, 0.5, 9), up + Vector3(0, 0.26, 0), coat)
			_solid(_head, HeroBody._cone(0.255, 0.255, 0.08, 9), up + Vector3(0, 0.07, 0), trim)
		"fire":
			for i: int in 5:
				var a := i * TAU / 5.0
				_solid(_head, HeroBody._cone(0.13, 0.01, 0.4, 5), Vector3(cos(a) * 0.13 - 0.08, 0.28, sin(a) * 0.13), hair, Vector3(sin(a) * 0.35, 0, -cos(a) * 0.35))
			_solid(_head, HeroBody._cone(0.15, 0.01, 0.6, 5), Vector3(-0.08, 0.36, 0), hair)
		"crown":
			_solid(_head, HeroBody._cone(0.12, 0.26, 0.6, 6), Vector3(-0.2, -0.2, 0), hair)
			for i: int in 6:
				var a := i * TAU / 6.0
				_solid(_head, HeroBody._cone(0.06, 0.01, 0.24, 4), up + Vector3(cos(a) * 0.23, 0.06, sin(a) * 0.23), trim)


func _thing(arm: Node3D, kind: String, trim: Material, dark: Material) -> void:
	var hand := Vector3(0.3, -0.4, 0.05)
	match kind:
		"cards":
			for i: int in 3:
				_solid(arm, HeroBody._box(0.02, 0.3, 0.2), hand + Vector3(0.05, 0.17, (i - 1) * 0.1), _paint(["#ff9a40", "#5ab0ff", "#c080ff"][i], 0.5), Vector3((i - 1) * 0.35, 0, 0))
		"needle":
			_solid(arm, HeroBody._cone(0.03, 0.005, 1.0, 5), hand + Vector3(0, 0.3, 0), _paint("#e8ecff", 0.4))
		"paper":
			_solid(arm, HeroBody._box(0.02, 0.36, 0.28), hand + Vector3(0.05, 0.12, 0), _paint("#f4e8c8", 0.2), Vector3(0, 0, -0.3))
		"lamp":
			_solid(arm, HeroBody._cone(0.1, 0.13, 0.22, 6), hand + Vector3(0.02, -0.16, 0), _paint("#ffc65a", 2.6))
			_solid(arm, HeroBody._cone(0.15, 0.02, 0.1, 6), hand + Vector3(0.02, -0.01, 0), dark)
		"book":
			_solid(arm, HeroBody._box(0.1, 0.34, 0.26), hand + Vector3(0.02, 0.1, 0), _paint("#a83a4a"))
			_solid(arm, HeroBody._box(0.07, 0.3, 0.27), hand + Vector3(0.02, 0.1, 0.01), trim)
		"torch":
			_solid(arm, HeroBody._cone(0.04, 0.05, 0.6, 5), hand + Vector3(0, 0.15, 0), dark)
			_solid(arm, HeroBody._cone(0.12, 0.01, 0.34, 6), hand + Vector3(0, 0.58, 0), _paint("#ff9a30", 2.6))
		"staff":
			_solid(arm, HeroBody._cone(0.035, 0.035, 1.9, 5), hand + Vector3(0, 0.2, 0), dark)
			_solid(arm, HeroBody._ball(0.13, 6), hand + Vector3(0, 1.2, 0), _paint("#ffe8a0", 2.4))


static func _paint(color: String, glow := 0.0) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(color)
	look.roughness = 0.9
	if glow > 0.0:
		look.emission_enabled = true
		look.emission = Color(color)
		look.emission_energy_multiplier = glow
	return look


static func _solid(where: Node3D, mesh: Mesh, at: Vector3, look: Material, turn := Vector3.ZERO) -> void:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = look
	m.position = at
	m.rotation = turn
	where.add_child(m)
