class_name Props
extends RefCounted
const GOLD := Color("#ffc63c")
## Things from the paintings on the cards: a feather, a sword, a shell, a bottle, the head of the Colossus.


static func _node(mesh: Mesh, look: Material, at := Vector3.ZERO, turn := Vector3.ZERO, scale := Vector3.ONE) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = look
	node.position = at
	node.rotation = turn
	node.scale = scale
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


static func glow(color: Color, energy := 1.0, alpha := 1.0) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = Color(color.r * energy, color.g * energy, color.b * energy, alpha)
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	if alpha < 1.0:
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return look


static func stone(color := Color("#8d8078")) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.roughness = 1.0
	return look


## Points to +X, one meter long, lies flat.
static func feather() -> Node3D:
	var node := Node3D.new()
	node.add_child(_node(Shapes.feather(), glow(Color.WHITE)))
	return node


static func sword(color: Color) -> Node3D:
	var node := Node3D.new()
	node.add_child(_node(Shapes.spindle(0.12, 0.22, 0.4), glow(color, 1.1), Vector3(0.2, 0, 0), Vector3.ZERO, Vector3(1.5, 1, 1.3)))
	node.add_child(_node(Shapes.spindle(0.06, 0.22, 0.4), glow(Color("#f0fffa"), 1.1), Vector3(0.25, 0.05, 0), Vector3.ZERO, Vector3(1.3, 1, 1)))
	node.add_child(_node(HeroBody._box(0.1, 0.08, 0.42), glow(Color("#2f8f7f")), Vector3(-0.42, 0, 0)))
	node.add_child(_node(HeroBody._box(0.36, 0.07, 0.08), glow(Color("#1d5f58")), Vector3(-0.62, 0, 0)))
	return node


## The rolling ball or (with `cut`) the shell around a hero.
static func cells(radius: float, count := 2.6, cut := 99.0) -> MeshInstance3D:
	var look := ShaderMaterial.new()
	look.shader = preload("res://src/battle/fx/cells.gdshader")
	look.set_shader_parameter("cells", count)
	look.set_shader_parameter("cut", cut)
	var ball := HeroBody._ball(radius, 14)
	ball.rings = 9
	return _node(ball, look)


## A low dome of thick plates with light in the gaps, open at the top.
static func dome(radius: float) -> Node3D:
	var node := Node3D.new()
	var light := MeshInstance3D.new()
	light.material_override = glow(GOLD, 1.0)
	light.mesh = Shapes.tube(1.0, 0.8, 16)
	light.scale = Vector3(radius * 0.97, radius * 0.72, radius * 0.97)
	light.position.y = radius * 0.3
	node.add_child(light)
	var tones: Array[Material] = [stone(Color("#8d827c")), stone(Color("#a3978e")), stone(Color("#7b7274"))]
	for ring: int in 2:
		var count := 8 - ring
		var up := 0.14 + ring * 0.56
		for i: int in count:
			var a := (i + ring * 0.5) * TAU / count
			var out := Vector3(cos(a) * cos(up), sin(up), sin(a) * cos(up))
			var plate := _node(HeroBody._cone(radius * (0.41 - ring * 0.045), radius * (0.34 - ring * 0.045), radius * 0.2, 6), tones[(i * 2 + ring) % 3], out * radius)
			plate.basis = Basis(Quaternion(Vector3.UP, out))
			plate.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			node.add_child(plate)
	return node


static func bubble(color: Color, radius: float) -> MeshInstance3D:
	var look := ShaderMaterial.new()
	look.shader = preload("res://src/battle/fx/bubble.gdshader")
	look.set_shader_parameter("color", color)
	var ball := HeroBody._ball(radius, 28)
	ball.rings = 14
	return _node(ball, look)


## Two halves of an open shell with the hero between them.
static func shell() -> Node3D:
	var node := Node3D.new()
	for side: float in [-1.0, 1.0]:
		var half := Node3D.new()
		half.rotation = Vector3(0, PI * 0.5 - side * PI * 0.5, 0)
		half.add_child(_node(Shapes.fan(), glow(Color.WHITE), Vector3(0.75, -0.3, 0), Vector3(0, 0, -0.30), Vector3.ONE * 2.1))
		node.add_child(half)
	return node


static func bottle() -> Node3D:
	var node := Node3D.new()
	node.add_child(_node(HeroBody._ball(0.34, 12), glow(Color("#ffae2a"), 1.1)))
	node.add_child(bubble(Color("#eaf6ff"), 0.43))
	node.add_child(_node(HeroBody._cone(0.17, 0.12, 0.36, 10), glow(Color("#dbe8f0"), 1.0, 0.7), Vector3(0, 0.5, 0)))
	node.add_child(_node(HeroBody._cone(0.18, 0.18, 0.07, 10), glow(Color("#f2fbff")), Vector3(0, 0.66, 0)))
	node.add_child(_node(HeroBody._cone(0.10, 0.13, 0.2, 8), glow(Color("#b9814a")), Vector3(0, 0.78, 0)))
	return node


## Antlers, a stone muzzle and burning eyes; looks at the camera.
static func colossus() -> Node3D:
	var node := Node3D.new()
	var skin := stone(Color("#6d6472"))
	skin.emission_enabled = true  # never lost in the dark
	skin.emission = Color("#3c3350")
	var dark := stone(Color("#5a5068"))
	for side: float in [-1.0, 0.0, 1.0]:  # brows and the bridge of the nose, green with moss
		node.add_child(_node(HeroBody._ball(0.34, 5), stone(Color("#6f8a4a")) if side == 0.0 else skin, Vector3(side * 0.45, 0.45 + (0.15 if side == 0.0 else 0.0), 0.5), Vector3.ZERO, Vector3(1.1, 0.5, 0.9)))
	node.add_child(_node(HeroBody._ball(0.42, 6), skin, Vector3(0, -0.42, 0.72), Vector3.ZERO, Vector3(1.0, 0.75, 1.1)))
	node.add_child(_node(HeroBody._ball(0.9, 7), skin, Vector3.ZERO, Vector3.ZERO, Vector3(1.0, 1.05, 0.8)))
	node.add_child(_node(HeroBody._cone(0.34, 0.58, 1.0, 6), dark, Vector3(0, -0.75, 0.45)))
	node.add_child(_node(HeroBody._ball(0.3, 6), glow(Color("#ffb040"), 1.3), Vector3(0, -0.95, 0.85), Vector3.ZERO, Vector3(1.0, 1.25, 0.6)))
	for side: float in [-1.0, 1.0]:
		node.add_child(_node(HeroBody._ball(0.14, 6), glow(Color("#ffd860"), 1.6), Vector3(side * 0.42, 0.1, 0.72)))
		var spots: Array[Vector3] = [Vector3(side * 0.5, 0.7, 0), Vector3(side * 1.15, 1.1, 0), Vector3(side * 1.6, 1.65, 0), Vector3(side * 1.55, 2.15, 0)]
		for i: int in 3:
			node.add_child(_bone(spots[i], spots[i + 1], 0.17 - i * 0.045, skin))
		node.add_child(_bone(spots[1], spots[1] + Vector3(side * 0.95, 0.35, 0), 0.1, skin))
		node.add_child(_bone(spots[1], spots[1] + Vector3(-side * 0.25, 0.85, 0), 0.09, skin))
		node.add_child(_bone(spots[2], spots[2] + Vector3(side * 0.7, 0.45, 0), 0.08, skin))
		node.add_child(_node(HeroBody._ball(0.11, 6), glow(Color("#ffc65a"), 1.4), spots[1] + Vector3(side * 0.9, 0.1, 0)))
		node.add_child(_node(HeroBody._ball(0.11, 6), glow(Color("#ffc65a"), 1.4), spots[2] + Vector3(side * 0.65, 0.2, 0)))
	return node


static func _bone(from: Vector3, to: Vector3, fat: float, look: Material) -> MeshInstance3D:
	var way := to - from
	return _node(HeroBody._cone(fat, fat * 0.55, way.length(), 5), look, (from + to) * 0.5, Vector3(0, 0, -atan2(way.x, way.y)))
