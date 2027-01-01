class_name SkillEffects
extends EffectsView
## How skills look. Each element has its own matter: fire burns on the ground, earth stands up, air turns,
## water flows, light flashes in thin lines, darkness falls inward.
## Rule: effects stay low or thin, so heroes and the warnings on the ground are always seen.

const FIRE := Elements.Kind.FIRE
const EARTH := Elements.Kind.EARTH
const AIR := Elements.Kind.AIR
const WATER := Elements.Kind.WATER
const LIGHT := Elements.Kind.LIGHT
const DARK := Elements.Kind.DARK
const ENEMY := Color("#ff4038")
const GOLD := Color("#ffc63c")
const STONE := Color("#8a7a70")
const DUST := Color("#cdb794")
const VIOLET := Color("#7a28e0")
## Every element has its own sparks, and its own colour for them.
const BITS: Dictionary[Elements.Kind, Bits.Kind] = {Elements.Kind.NONE: Bits.Kind.DUST, FIRE: Bits.Kind.FLAME, EARTH: Bits.Kind.STONE, AIR: Bits.Kind.SLIVER,
	WATER: Bits.Kind.DROP, LIGHT: Bits.Kind.STAR, DARK: Bits.Kind.SMOKE}
const TINTS: Dictionary[Elements.Kind, Color] = {Elements.Kind.NONE: DUST, FIRE: Color("#ff9a38"), EARTH: Color("#9a8878"), AIR: Color("#a8ffe8"),
	WATER: Color("#9fe0ff"), LIGHT: Color("#ffd75a"), DARK: Color("#6a22c8")}

var _ground_shader: Shader = preload("res://src/battle/fx/ground.gdshader")
var sim: BattleSim
var _flame_shader: Shader = preload("res://src/battle/fx/flame.gdshader")
var _wind_shader: Shader = preload("res://src/battle/fx/wind.gdshader")
var _water_shader: Shader = preload("res://src/battle/fx/water.gdshader")


func _bits(element: Elements.Kind, at: Vector3, amount: int, speed: float, seconds: float, size: float, way := Vector3.ZERO) -> CPUParticles3D:
	return _chunks(at, TINTS[element], amount, speed, seconds, size, way, BITS[element])


func _ribbon(thing: Node3D, color: Color, wide: float, seconds := 0.3, follow := INF, lift := Vector3.ZERO, end := Color.TRANSPARENT) -> void:
	add_child(Ribbon.new(thing, color, wide, seconds, follow, lift, end))


func _put(mesh: Mesh, look: Material, at: Vector3, where: Node3D = null) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = at
	(where if where else self).add_child(node)
	return node


func _wind_look(color: Color, speed := 9.0, twist := 5.0, solid := 0.05) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = _wind_shader
	look.set_shader_parameter("color", color)
	look.set_shader_parameter("speed", speed)
	look.set_shader_parameter("twist", twist)
	look.set_shader_parameter("solid", solid)
	look.set_shader_parameter("strength", 1.0)
	return look


func _water_look(wide := 6.0) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = _water_shader
	look.set_shader_parameter("wide", wide)
	return look


func _stone_look(color := STONE) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.roughness = 1.0
	return look


## Glass-like glow: see-through, both sides.
func _veil(color: Color, energy: float, alpha: float) -> StandardMaterial3D:
	var look := _glow(color, energy)
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color.a = alpha
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	return look


## Something tall here would cover a hero (the camera looks from the south).
func _would_hide(at: Vector3) -> bool:
	for f: BattleSim.Fighter in sim.fighters:
		if f.alive() and absf(at.x - f.at.x) < 1.3 and at.z > f.at.y - 0.8 and at.z < f.at.y + 2.6:
			return true
	return false


## Little flames on a circle (or a ring when `inner` > 0).
func _flames(where: Node3D, radius: float, inner: float, count: int, tall: float, fat := 0.42) -> MultiMeshInstance3D:
	if Settings.quality == Settings.Quality.LOW:
		count = ceili(count * 0.5)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = HeroBody._cone(0.5, 0.0, 1.0, 5)
	many.instance_count = count
	for i: int in count:
		var a := i * 2.4 + _dice.randf() * 0.4
		var r := sqrt(lerpf(inner * inner, radius * radius, (i + 0.5) / count)) * 0.92
		var size := _dice.randf_range(0.65, 1.15)
		var at := Vector3(cos(a) * r, 0, sin(a) * r)
		if tall > 1.6 and _would_hide(where.position + at):
			size *= 0.35
		many.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(tall * fat, tall * 1.45, tall * fat) * size), at))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	var look := ShaderMaterial.new()
	look.shader = _flame_shader
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	where.add_child(node)
	return node


# --- what stays on the ground

## The child 0 is the ground, the rest stands on it. `life` is set by _age_pool().
func _pool_body(pool: BattleSim.Pool, mine: bool) -> Node3D:
	var node := Node3D.new()
	add_child(node)
	var element := pool.skill.element
	var kind := 0
	if element == FIRE:
		kind = 1 if pool.skill.pool_slow else 0
	elif element == WATER:
		kind = 2
	elif element == LIGHT:
		kind = 3
	var ground := _ground_mark(pool.radius / 0.9, kind, _rim(pool, mine))
	(ground.material_override as ShaderMaterial).set_shader_parameter("hole", pool.inner / (pool.radius / 0.9))
	node.add_child(ground)
	if kind == 0:
		var area := (pool.radius * pool.radius - pool.inner * pool.inner)
		_flames(node, pool.radius, pool.inner, clampi(int(area * 2.2), 5, 26), 1.0)
	elif kind == 1:
		_flames(node, pool.radius, pool.radius * 0.75, 14, 0.8)
		_rising(node, FIRE, pool.radius, 14, 0.13)
	elif kind == 3:
		_flowers(node, pool.radius)
		_rising(node, LIGHT, pool.radius, 12, 0.11)
	elif kind == 2:
		_rising(node, WATER, pool.radius, 5, 0.06)
	return node


## They open in the warm light.
func _flowers(where: Node3D, radius: float) -> void:
	for i: int in 7:
		var a := i * 2.4 + 0.6
		var at := Vector3(cos(a), 0, sin(a)) * radius * (0.42 + 0.1 * (i % 5))
		var flower := Node3D.new()
		flower.position = at
		where.add_child(flower)
		_put(Shapes.spindle(0.16, 0.0, 0.4), _glow(Color("#6fae4a"), 0.9), Vector3(0.14, 0.05, 0.05), flower).scale = Vector3.ONE * 0.4
		var bloom := _put(Shapes.star(5, 0.55), _veil(Color("#ffc9b8") if i % 2 else Color("#fff0cc"), 1.05, 1.0), Vector3(0, 0.3, 0), flower)
		bloom.rotation.x = -PI * 0.5 + 0.55
		_put(HeroBody._ball(0.3, 6), _glow(GOLD, 1.2), Vector3(0, 0, 0.05), bloom)
		bloom.scale = Vector3.ONE * 0.01
		bloom.create_tween().tween_property(bloom, "scale", Vector3.ONE * 0.27, 0.35).set_delay(0.1 + i * 0.07).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)


## The edge tells whose it is; a path of many circles has none of its own.
func _rim(pool: BattleSim.Pool, mine: bool) -> Color:
	if mine:
		return Color(Elements.COLORS[pool.skill.element].lightened(0.3), 0.0 if pool.skill.kind == Skill.Kind.RUSH else 0.55)
	return Color(ENEMY, 0.45 if pool.skill.kind == Skill.Kind.RUSH else 1.0)


func _ground_mark(radius: float, kind: int, rim: Color) -> MeshInstance3D:
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE * radius * 2.0
	var look := ShaderMaterial.new()
	look.shader = _ground_shader
	look.set_shader_parameter("kind", kind)
	look.set_shader_parameter("rim", rim)
	look.set_shader_parameter("radius", radius)
	look.set_shader_parameter("seed", _dice.randf() * 9.0)
	look.render_priority = -1
	var mark := MeshInstance3D.new()
	mark.mesh = quad
	mark.material_override = look
	mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mark


func _age_pool(node: Node3D, pool: BattleSim.Pool) -> void:
	var life := minf(1.0, pool.left / 0.7)
	node.scale = Vector3.ONE * minf(1.0, 0.35 + (pool.total - pool.left) * 4.0)
	for child: Node in node.get_children():
		if child is GeometryInstance3D and (child as GeometryInstance3D).material_override is ShaderMaterial:
			((child as GeometryInstance3D).material_override as ShaderMaterial).set_shader_parameter("life", life)
		elif child is CPUParticles3D:
			(child as CPUParticles3D).emitting = life >= 1.0


## Sparks that slowly go up from a circle for as long as it lives.
func _rising(where: Node3D, element: Elements.Kind, radius: float, amount: int, size: float) -> void:
	var bits := _particles(TINTS[element], amount, size, BITS[element])
	bits.one_shot = false
	bits.lifetime = 1.1
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	bits.emission_sphere_radius = radius * 0.85
	bits.gravity = Vector3(0, 2.2, 0)
	where.add_child(bits)
	bits.emitting = true


# --- shots

## The node points to +X; the child 0 is the thing itself.
func _shot_body(shot: BattleSim.Shot) -> Node3D:
	var node := Node3D.new()
	add_child(node)
	var skill := shot.skill
	var color := Elements.COLORS[skill.element]
	var r := shot.radius
	if shot.gift > 0.0:
		_put(HeroBody._ball(0.27, 12), _glow(Color("#ff2f5e"), 1.15), Vector3.ZERO, node)
		_put(HeroBody._ball(0.09, 6), _glow(Color("#ffe0e8"), 1.2), Vector3(0, 0.22, 0.08), node)
		_ribbon(node, Color("#ff4a78"), 0.5, 0.4, INF, Vector3.ZERO, Color("#62ff8c"))
		return node
	match skill.trick:
		Skill.Trick.TWISTER:
			_twister(node, r)
			return node
		Skill.Trick.CARRY:
			_wave(node, r, 1.35)
			return node
		Skill.Trick.HOOK:
			_harpoon(node)
			return node
		Skill.Trick.STICK:
			var feather := Props.feather()
			feather.scale = Vector3.ONE * 1.75
			node.add_child(feather)
			_ribbon(node, color, 0.5, 0.22)
			return node
		Skill.Trick.RETURN:
			var sword := Props.sword(color)
			sword.scale = Vector3.ONE * 1.2
			node.add_child(sword)
			_ribbon(node, color, 0.45, 0.16)
			return node
		Skill.Trick.ANSWER:
			_put(HeroBody._ball(0.36, 16), _glow(Color("#fffaf2"), 1.1), Vector3.ZERO, node)
			_put(HeroBody._ball(0.14, 8), _glow(Color("#ffc4e4"), 1.05), Vector3(0.05, 0.27, 0.16), node)
			_ribbon(node, Color("#e8f8ff"), 0.7, 0.3)
			return node
	if skill.ultimate and skill.element == WATER:
		_wave(node, r, 2.3)
		return node
	match skill.element:
		EARTH:
			if skill.trick != Skill.Trick.GROW:  # a piece of rock
				_put(HeroBody._ball(r * 1.15, 5), Props.stone(), Vector3.ZERO, node)
				_ribbon(node, DUST, r * 1.6, 0.25)
				return node
			var ball := Props.cells(r, 1.9)
			ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			node.add_child(ball)
			_trail(node, DUST, 0.0, r * 1.1, Bits.Kind.DUST, 16).position.y = -r * 0.7
		AIR:
			var blade := _put(Shapes.moon(), _veil(color, 1.15, 0.95), Vector3.ZERO, node)
			blade.scale = Vector3.ONE * r * 1.25
			_put(Shapes.moon(), _veil(Color.WHITE, 1.5, 0.35), Vector3(-0.22, -0.05, 0), node).scale = Vector3.ONE * r
			_ribbon(node, color, r * 1.2, 0.16)
		WATER:
			_put(HeroBody._ball(r * 0.95, 9), _veil(color, 1.3, 0.62), Vector3.ZERO, node)
			_put(HeroBody._ball(r * 0.34, 6), _glow(Color("#e8fbff"), 1.6), Vector3(0.0, r * 0.45, -r * 0.3), node)
			_ribbon(node, Color("#6fc4ff"), r * 1.5, 0.22)
		LIGHT:
			var swarm := skill.trick == Skill.Trick.SWARM
			var gem := _put(Shapes.spindle(0.2, 0.15), _glow(Color("#fff2ff") if swarm else GOLD, 1.1 if swarm else 1.3), Vector3.ZERO, node)
			gem.scale = Vector3.ONE * r * (3.4 if swarm else 2.6)
			if swarm:  # a crystal with a rosy and a blue side
				for side: float in [-1.0, 1.0]:
					_put(Shapes.spindle(0.2, 0.15), _veil(Color("#ff9ee0") if side < 0.0 else Color("#8fd0ff"), 1.05, 0.8), Vector3(0, -0.03, side * 0.07), node).scale = Vector3.ONE * r * 3.7
			_ribbon(node, GOLD, r * (0.9 if swarm else 1.2), 0.22)
		DARK:
			var spike := _put(Shapes.spindle(0.15, 0.25), _glow(Color("#1a0830"), 1.0), Vector3.ZERO, node)
			spike.scale = Vector3.ONE * r * 3.9
			var hull := _put(Shapes.spindle(0.15, 0.25), _veil(Color("#8a34f0"), 1.2, 0.5), Vector3(-0.3, -0.12, 0), node)
			hull.scale = Vector3(r * 4.6, r * 5.6, r * 5.6)
			_ribbon(node, VIOLET, r * 1.7, 0.28)
			_trail(node, TINTS[DARK], 0.0, r * 0.8, Bits.Kind.SMOKE, 8)
		FIRE:
			_put(HeroBody._ball(r * 0.9, 6), _glow(Color("#ffb040"), 1.5), Vector3.ZERO, node)
			var tail := _put(Shapes.spindle(0.32, 0.35), _veil(color, 1.35, 0.8), Vector3(-r, 0, 0), node)
			tail.scale = Vector3(r * 4.2, r * 2.6, r * 2.6)
			_ribbon(node, color, r * 1.5, 0.2)
			_trail(node, TINTS[FIRE], 0.0, r, Bits.Kind.FLAME, 9)
		_:
			if skill.trick == Skill.Trick.REPEAT:
				_put(HeroBody._ball(r * 0.94, 7), _glow(Color("#aeb6d8") if shot.power >= 1.0 else Color("#dfe4ff"), 1.0), Vector3.ZERO, node)
				_put(HeroBody._ball(r * 0.97, 5), _veil(Color.WHITE, 1.1, 0.45), Vector3.ZERO, node)
			for i: int in 3:
				var hoop := TorusMesh.new()
				hoop.outer_radius = r * (1.0 - i * 0.25)
				hoop.inner_radius = hoop.outer_radius - 0.09
				hoop.rings = 12
				hoop.ring_segments = 4
				_put(hoop, _veil(Color("#fff0cc"), 1.1, 0.9 - i * 0.2), Vector3(-i * 0.34, 0, 0), node).rotation.z = PI * 0.5
			_ribbon(node, Color("#e8dcc0"), r * 1.1, 0.25)
	return node


## Called every frame: what turns, grows or stretches on the way.
func _move_shot(node: Node3D, shot: BattleSim.Shot, delta: float) -> void:
	var thing := node.get_child(0) as Node3D
	node.rotation.y = -shot.way.angle()
	match shot.skill.trick:
		Skill.Trick.GROW:
			node.scale = Vector3.ONE * shot.radius / shot.skill.radius / 0.75
			node.position.y = shot.radius
			thing.rotation.z -= delta * 11.0
		Skill.Trick.CARRY, Skill.Trick.TWISTER, Skill.Trick.STICK:
			node.position.y = 0.0 if shot.skill.trick != Skill.Trick.STICK else 0.8
		_:
			if shot.gift > 0.0:
				node.scale = Vector3.ONE * (1.0 + 0.25 * sin(shot.age * 24.0))
			elif shot.skill.ultimate:
				node.position.y = 0.0
			elif shot.skill.element == AIR:
				node.rotation.y = -shot.way.angle()
				if shot.skill.trick == Skill.Trick.RETURN:
					thing.rotation.x += delta * 15.0  # the tip always leads
			elif shot.skill.element in [EARTH, WATER]:
				thing.rotation.z -= delta * 12.0
			elif shot.skill.element == LIGHT:
				thing.rotation.x += delta * 9.0


func _wave(node: Node3D, radius: float, tall: float) -> void:
	var wave := _put(Shapes.wave(), _water_look(radius * 3.0), Vector3.ZERO, node)
	wave.scale = Vector3(radius * 0.95, tall, radius * 1.1)
	var foam := _particles(Color("#dff6ff"), int(radius * 18.0), 0.09, Bits.Kind.DROP)
	foam.one_shot = false
	foam.lifetime = 0.5
	foam.local_coords = false
	foam.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	foam.emission_box_extents = Vector3(0.2, 0.1, radius * 0.95)
	foam.position = Vector3(0.2, tall * 0.75, 0)
	foam.gravity = Vector3(0, -7, 0)
	foam.initial_velocity_max = 2.0
	node.add_child(foam)
	foam.emitting = true


func _twister(node: Node3D, radius: float) -> void:
	for i: int in 3:
		var part := _put(Shapes.tube(0.28 + i * 0.05, 1.0), _wind_look(Elements.COLORS[AIR].lightened(i * 0.25), 11.0 + i * 3.0, 5.0 + i, 0.07), Vector3.ZERO, node)
		part.scale = Vector3(radius * (0.95 - i * 0.28), 2.9 - i * 0.3, radius * (0.95 - i * 0.28))
		part.position.y = part.scale.y * 0.5
	var dust := _particles(Color("#d8fff4"), 22, 0.12, Bits.Kind.SLIVER)
	dust.one_shot = false
	dust.lifetime = 0.7
	dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	dust.emission_ring_axis = Vector3.UP
	dust.emission_ring_radius = radius
	dust.emission_ring_inner_radius = radius * 0.6
	dust.emission_ring_height = 0.2
	dust.gravity = Vector3(0, 3, 0)
	dust.radial_accel_min = -14.0
	dust.radial_accel_max = -9.0
	dust.tangential_accel_min = 20.0
	dust.tangential_accel_max = 30.0
	node.add_child(dust)
	dust.emitting = true


func _harpoon(node: Node3D) -> void:
	var steel := _glow(Color("#c8f0ff"), 1.5)
	_put(Shapes.spindle(0.16, 0.2), steel, Vector3(0.25, 0, 0), node).scale = Vector3.ONE * 1.2
	for side: float in [-1.0, 1.0]:
		var barb := _put(Shapes.spindle(0.16, 0.0), _glow(Elements.COLORS[WATER], 1.6), Vector3(0.15, 0, side * 0.28), node)
		barb.rotation.y = side * 0.5 + PI
		barb.scale = Vector3.ONE * 0.6


# --- moments

## A thin bright line that fades.
func _streak(from: Vector3, to: Vector3, color: Color, wide: float, seconds: float) -> void:
	var long := from.distance_to(to)
	if long < 0.05:
		return
	for i: int in 2:
		var line := _put(HeroBody._box(long, wide * (1.0 - i * 0.6), wide * (1.0 - i * 0.6)), _veil(color if i == 0 else color.lightened(0.6), 1.3, 0.7 if i == 0 else 1.0), (from + to) * 0.5)
		line.rotation.y = -Vector2(to.x - from.x, to.z - from.z).angle()
		var tween := create_tween().set_parallel()
		tween.tween_property(line, "scale", Vector3(1, 0.05, 0.05), seconds).set_ease(Tween.EASE_IN)
		tween.tween_property(line.material_override, "albedo_color:a", 0.0, seconds).set_ease(Tween.EASE_IN)
		tween.chain().tween_callback(line.queue_free)


## A standing star that turns to the camera, opens and closes.
func _flare(at: Vector3, color: Color, size: float, seconds: float, tips := 4) -> void:
	for i: int in 2:
		var star := _put(Shapes.star(tips, 0.16), _veil(color if i == 0 else color.lightened(0.6), 1.05, 0.95), at)
		(star.material_override as StandardMaterial3D).billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		(star.material_override as StandardMaterial3D).billboard_keep_scale = true
		star.scale = Vector3.ONE * 0.1
		var tween := create_tween()
		tween.tween_property(star, "scale", Vector3.ONE * size * (1.0 - i * 0.45), seconds * 0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		tween.tween_property(star, "scale", Vector3.ONE * 0.02, seconds * 0.7).set_ease(Tween.EASE_IN)
		tween.tween_callback(star.queue_free)


## A moving wall of a round tower: rings of sound, wind, pulling darkness.
func _wall(at: Vector3, color: Color, from: float, to: float, tall: float, seconds: float, solid := 0.25) -> void:
	var look := _wind_look(color, 8.0, 3.0, solid)
	var wall := _put(Shapes.tube(1.0, 1.0, 24), look, at + Vector3.UP * tall * 0.5)
	wall.scale = Vector3(from, tall, from)
	var tween := create_tween().set_parallel()
	tween.tween_property(wall, "scale", Vector3(to, tall * 0.7, to), seconds).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(look, "shader_parameter/strength", 0.0, seconds).from(1.0).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(wall.queue_free)


func _geyser(at: Vector3, radius: float, tall: float) -> void:
	for i: int in 2:  # a tapering column with a torn top, a whiter one inside
		var look := _water_look(5.0 - i * 2.0)
		look.set_shader_parameter("ragged", 1.0)
		look.set_shader_parameter("foamy", 0.35 + i * 0.4)
		look.set_shader_parameter("strength", 0.75 + i * 0.25)
		var wide := radius * (0.52 - i * 0.24)
		var column := _put(Shapes.tube(1.0, 0.45, 16), look, at)
		column.scale = Vector3(wide, 0.1, wide)
		var high := tall * (0.9 + i * 0.25)
		var tween := create_tween()
		tween.tween_method(func(h: float) -> void:
			column.scale.y = h
			column.position.y = at.y + h * 0.5, 0.1, high, 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		tween.tween_interval(0.14)
		tween.tween_method(func(h: float) -> void:
			column.scale = Vector3(wide * (0.5 + 0.5 * h / high), h, wide * (0.5 + 0.5 * h / high))
			column.position.y = at.y + h * 0.5, high, 0.05, 0.28).set_ease(Tween.EASE_IN)
		tween.tween_callback(column.queue_free)
	for i: int in 9:  # the crown falls outwards in arcs
		var drop := _put(HeroBody._ball(0.16, 6), _glow(Color("#e2f6ff"), 1.05), at + Vector3.UP * tall * 0.7)
		_ribbon(drop, Color("#bfe8ff"), 0.5, 0.2)
		drop.visible = false
		var out := Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 9.0 + _dice.randf() * 0.4) * radius * _dice.randf_range(0.8, 1.25)
		var top := tall * _dice.randf_range(0.75, 1.0)
		var tween := create_tween()
		tween.tween_interval(0.09)
		tween.tween_callback(drop.show)
		tween.tween_method(func(part: float) -> void:
			drop.position = at + out * part + Vector3.UP * (top + 1.6 * part - (top + 1.6) * part * part), 0.0, 1.0, 0.5)
		tween.tween_callback(drop.queue_free)
	_bits(WATER, at + Vector3.UP * tall * 0.7, 30, 6.5, 0.8, 0.16)
	_bits(WATER, at + Vector3.UP * 0.2, 16, 5.0 + radius, 0.5, 0.13)


## Rocks that shoot out of the ground and sink back.
func _spikes(at: Vector3, radius: float, count := 5, tall_most := 3.2) -> void:
	var look := _stone_look()
	for i: int in count:
		var tall := _dice.randf_range(0.55, 1.0) * tall_most
		var spike := _put(HeroBody._cone(0.5, 0.0, tall, 5), look, Vector3.ZERO)
		spike.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		var a := i * TAU / count + _dice.randf()
		var spot := at + Vector3(cos(a), 0, sin(a)) * radius * 0.6
		spike.rotation = Vector3(sin(a) * 0.45, 0, -cos(a) * 0.45)
		spike.position = spot - Vector3.UP * tall
		var tween := create_tween()
		tween.tween_property(spike, "position:y", tall * 0.35, 0.12).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		tween.tween_interval(0.55)
		tween.tween_property(spike, "position:y", -tall, 0.4)
		tween.tween_callback(spike.queue_free)


## Everything falls into one point.
func _implode(at: Vector3, radius: float, color: Color, seconds: float) -> void:
	_wall(at, color, radius * 1.1, 0.2, 1.5, seconds, 0.2)
	for i: int in 9:
		var a := i * TAU / 9.0 + _dice.randf() * 0.4
		var from := at + Vector3(cos(a), 0.25, sin(a)) * radius * _dice.randf_range(0.8, 1.15)
		var claw := _put(Shapes.spindle(0.1, 0.3), _glow(Color("#1c0638") if i % 2 else Color("#7a28e0"), 1.2), from)
		claw.scale = Vector3.ONE * radius * 0.55
		claw.rotation.y = -a + PI + 0.7
		var tween := create_tween().set_parallel()
		tween.tween_property(claw, "position", at + Vector3.UP * 0.5, seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tween.tween_property(claw, "scale", Vector3.ONE * 0.05, seconds).set_ease(Tween.EASE_IN)
		tween.tween_property(claw, "rotation:y", claw.rotation.y - 1.2, seconds)
		tween.chain().tween_callback(claw.queue_free)
	_swelling(HeroBody._ball(1.0, 10), at + Vector3.UP * 0.4, Color("#12031f"), Vector3.ONE * radius * 0.5, Vector3.ONE * 0.05, seconds)


## Smoke that hides somebody who disappears or comes out.
func _puff(at: Vector3, color: Color, size: float) -> void:
	var cloud := _chunks(at + Vector3.UP * 0.8, color, 16, 2.4 * size, 0.6, 0.32 * size, Vector3.ZERO, Bits.Kind.SMOKE)
	cloud.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	cloud.emission_box_extents = Vector3(0.35, 0.8, 0.35) * size


## A broken, glowing scar that stays on the arena for a while.
func _crack(at: Vector2, radius: float, color: Color) -> void:
	var scar := _ground_mark(radius * 1.15, 5, color)
	scar.position = to_3d(at, 0.02 + _dice.randf() * 0.01)
	add_child(scar)
	var look := scar.material_override as ShaderMaterial
	var tween := create_tween()
	tween.tween_method(func(life: float) -> void: look.set_shader_parameter("life", life), 1.0, 0.3, 1.6)
	tween.tween_interval(2.5)
	tween.tween_method(func(life: float) -> void: look.set_shader_parameter("life", life), 0.3, 0.0, 1.5)
	tween.tween_callback(scar.queue_free)


## Pieces of stone: lit, not glowing.
func _rubble(at: Vector3, amount: int, speed: float, seconds: float, size: float, way := Vector3.ZERO) -> void:
	_bits(EARTH, at, amount, speed, seconds, size, way)
	_bits(Elements.Kind.NONE, at, ceili(amount * 0.3), speed * 0.5, seconds, size * 0.8, way)


## A circle goes off. Returns how much the camera shakes.
func _blast(skill: Skill, at: Vector2, radius: float, inner := 0.0) -> float:
	var color := Elements.COLORS[skill.element]
	var spot := to_3d(at, 0.1)
	var big := skill.ultimate
	_flash_at(spot + Vector3.UP * 2.0, color, 11.0 if big and skill.kind not in [Skill.Kind.RAIN, Skill.Kind.NOVA] else 4.0)
	if skill.trick == Skill.Trick.WAVES:
		_wall(spot, Color("#ffe2a0"), inner + 0.3, radius, 2.4, 0.5, 0.45)
		_ring(spot + Vector3.UP * 0.1, Color("#fff4d8"), radius, 0.35)
		for i: int in 10:
			var way := Vector2.from_angle(i * TAU / 10.0)
			_rubble(to_3d(at + way * (radius - 0.8), 0.1), 4, 5.0, 0.6, 0.26)
		if inner <= 0.0:
			_roar(at)
		return 0.75
	_ring(spot + Vector3.UP * 0.2, color, radius * 1.1, 0.3)
	match skill.element:
		FIRE:
			if big:
				_wall(spot, Color("#ff7a1e"), 0.6, radius * 1.35, 1.1, 0.5, 0.5)
				_ring(spot + Vector3.UP * 0.25, Color("#ffb648"), radius * 1.5, 0.45)
				_burst_of_flames(spot, radius, 26, 2.4)
				_burst_of_flames(spot, radius * 0.6, 9, 3.4, 0.24)
				_bits(FIRE, spot, 50, 13.0, 1.0, 0.3)
				_rubble(spot, 16, 11.0, 0.9, 0.3)
				_crack(at, radius, color)
				return 1.0
			_burst_of_flames(spot, radius, 12 if radius > 1.8 else 6, 1.15 if skill.kind == Skill.Kind.BLAST else (1.6 if radius > 1.8 else 1.0))
			if skill.kind == Skill.Kind.BLAST:  # the pillar from the card
				_burst_of_flames(spot, 0.12, 3, 3.3, 0.6)
				_burst_of_flames(spot + Ribbon.VIEW * 0.9, 0.05, 2, 2.2, 0.42)
			_bits(FIRE, spot, 20, 6.0 + radius, 0.6, 0.2)
			return 0.2
		EARTH:
			_rubble(spot, 16, 5.0 + radius, 0.7, 0.26)
			if skill.kind == Skill.Kind.LINE:
				if not skill.across:
					_spikes(spot, radius, 6, 3.0)
					_crack(at, radius, color)
				return 0.5
			if skill.kind == Skill.Kind.SHIELD:
				for i: int in 9:
					_plate(at, i * TAU / 9.0, radius)
				_bits(Elements.Kind.NONE, spot + Vector3.UP * 0.6, 12, 9.0, 0.6, 0.3)
				return 0.35
			for i: int in 7:  # slabs jump up around
				var a := i * TAU / 7.0 + 0.3
				_slab(spot + Vector3(cos(a), 0, sin(a)) * radius * 0.72, a)
			_crack(at, radius, color)
			return 0.45
		WATER:
			_geyser(spot, radius, 4.2)
			return 0.2
		LIGHT:
			if skill.kind == Skill.Kind.RAIN:
				_flare(spot + Vector3.UP * 0.9, GOLD, 2.8, 0.45)
				_bits(LIGHT, spot, 12, 7.0, 0.55, 0.2)
				var glowing := _ground_mark(radius * 0.6, 3, Color(GOLD, 0.0))
				glowing.position = to_3d(at, 0.05 + _dice.randf() * 0.01)
				add_child(glowing)
				var look := glowing.material_override as ShaderMaterial
				var tween := create_tween()
				tween.tween_method(func(life: float) -> void: look.set_shader_parameter("life", life), 1.0, 0.0, 1.3)
				tween.tween_callback(glowing.queue_free)
				return 0.35
			if skill.kind == Skill.Kind.BLINK:
				_flare(spot + Vector3.UP, GOLD, 2.3, 0.4, 6)
				_bits(LIGHT, spot + Vector3.UP, 14, 7.0, 0.5, 0.18)
				return 0.12
			_wall(spot, GOLD, 0.5, radius, 0.6, 0.4, 0.5)
			_bits(LIGHT, spot + Vector3.UP * 0.5, 18, 6.0, 0.7, 0.2)
			return 0.1
		DARK:
			if big:
				_implode(spot, radius, color, 0.5)
				_wall(spot, color, 0.5, radius * 1.2, 2.2, 0.6, 0.4)
				_bits(DARK, spot, 26, 9.0, 1.0, 0.4)
				_rubble(spot, 20, 11.0, 0.9, 0.28)
				_crack(at, radius, color)
				return 1.0
			if skill.kind == Skill.Kind.BLINK:
				for i: int in 2:  # two crossing cuts out of the dark
					_cut(to_3d(at, 0.8 + i * 0.3), 0.6 + i * 1.9, radius * 1.15, Color("#b070ff"), Color("#12031f"), 0.3)
				_bits(DARK, spot + Vector3.UP * 0.5, 12, 4.0, 0.5, 0.25)
				return 0.15
			_implode(spot, radius, color, 0.4)
			return 0.3
	_dome(spot, color, radius * 0.8)
	_bits(skill.element, spot, 20, 5.0 + radius * 1.6, 0.55, 0.2)
	return 0.2


func _burst_of_flames(at: Vector3, radius: float, count: int, tall: float, fat := 0.42) -> void:
	var node := Node3D.new()
	node.position = at
	node.scale = Vector3(0.4, 0.5, 0.4)
	add_child(node)
	var look := _flames(node, radius * 0.95, 0.0, count, tall, fat).material_override as ShaderMaterial
	var tween := create_tween()
	tween.tween_property(node, "scale", Vector3.ONE, 0.12).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_method(func(life: float) -> void: look.set_shader_parameter("life", life), 1.0, 0.0, 0.45)
	tween.tween_callback(node.queue_free)


func _slab(at: Vector3, a: float) -> void:
	var slab := Node3D.new()
	slab.position = at - Vector3.UP * 0.5
	slab.rotation.y = -a
	add_child(slab)
	var tile := _put(HeroBody._cone(0.75, 0.0, 2.0, 3), Props.stone(), Vector3(0.3, 0, 0), slab)  # a low wedge that points outward
	tile.rotation = Vector3(0, 0, -1.15)
	tile.scale = Vector3(0.42, 1.0, 1.0)
	tile.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var tween := create_tween()
	tween.tween_property(slab, "position:y", at.y + 0.1, 0.13).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_interval(0.4)
	tween.tween_property(slab, "position:y", at.y - 1.0, 0.35)
	tween.tween_callback(slab.queue_free)


## The ray of light with a flare on every bounce.
func _beam(path: PackedVector2Array, skill: Skill) -> void:
	var color := GOLD
	for i: int in path.size() - 1:
		_streak(to_3d(path[i], 0.95), to_3d(path[i + 1], 0.95), color if i == 0 else Color("#fff0b0"), 0.34 + i * 0.14, 0.42)
		_flare(to_3d(path[i + 1], 1.0), color, 1.5 + i * 0.5, 0.4)
		for k: int in 4:  # dust in the light
			_bits(LIGHT, to_3d(path[i].lerp(path[i + 1], (k + 0.5) / 4.0), 0.95), 4, 1.6, 0.6, 0.15)
	_flash_at(to_3d(path[1], 2.0), Elements.COLORS[skill.element], 5.0)


## Rings of wind that turn around the hero; the middle stays free, so the hero is seen.
func _storm(mark: Node3D, radius: float) -> void:
	for i: int in 3:
		var wind := _put(Shapes.tube(0.62, 1.0, 24), _wind_look(Elements.COLORS[AIR].lightened(i * 0.22), 12.0 - i * 2.0, 3.0 + i * 2.0, 0.05), Vector3.ZERO, mark)
		var wide := radius * (1.0 - i * 0.2)
		wind.scale = Vector3(wide, 2.0 + i * 1.3, wide)
		wind.position.y = wind.scale.y * 0.5
	var bits := _particles(Color("#d8fff4"), 36, 0.13, Bits.Kind.SLIVER)
	bits.one_shot = false
	bits.lifetime = 0.8
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	bits.emission_ring_axis = Vector3.UP
	bits.emission_ring_radius = radius
	bits.emission_ring_inner_radius = radius * 0.7
	bits.emission_ring_height = 0.5
	bits.gravity = Vector3(0, 5, 0)
	bits.tangential_accel_min = 20.0
	bits.tangential_accel_max = 40.0
	mark.add_child(bits)
	bits.emitting = true


## Comes down from the sky for the whole time of the warning.
func _falling(at: Vector2, skill: Skill, seconds: float) -> void:
	var node := Node3D.new()
	add_child(node)
	var from := to_3d(at, 20.0) + Vector3(-7, 0, -5)
	match skill.element:
		LIGHT:
			_put(Shapes.star(5, 0.42), _veil(Color("#ffe48a"), 1.25, 1.0), Vector3.ZERO, node).scale = Vector3.ONE * 0.95
			(node.get_child(0) as MeshInstance3D).material_override.set("billboard_mode", BaseMaterial3D.BILLBOARD_ENABLED)
			(node.get_child(0) as MeshInstance3D).material_override.set("billboard_keep_scale", true)
			from = to_3d(at, 8.5) + Vector3(-3.5, 0, -1)
			node.scale = Vector3.ONE * 0.05
			node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.12)
			_ribbon(node, Color(GOLD, 0.8), 0.6, 0.2)
			_ribbon(node, Color("#fff8dc"), 0.26, 0.11, INF, Ribbon.VIEW * 0.05)
		DARK:
			from = to_3d(at, 4.3)
			_put(HeroBody._ball(1.15, 20), _glow(Color("#08020f"), 1.0), Vector3.ZERO, node)
			for i: int in 3:  # a thin burning edge
				var hoop := TorusMesh.new()
				hoop.inner_radius = 1.12 + i * 0.09
				hoop.outer_radius = hoop.inner_radius + 0.13 - i * 0.02
				hoop.rings = 40
				hoop.ring_segments = 4
				_put(hoop, _veil([Color("#f0d8ff"), Color("#a84cff"), Color("#6a1fd0")][i], 1.15, 1.0 - i * 0.28), Vector3.ZERO, node).rotation.x = 0.59
			var dust := _particles(TINTS[DARK], 26, 0.3, Bits.Kind.SMOKE)
			dust.one_shot = false
			dust.lifetime = 0.7
			dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE_SURFACE
			dust.emission_sphere_radius = 3.4
			dust.gravity = Vector3.ZERO
			dust.radial_accel_min = -16.0
			dust.radial_accel_max = -11.0
			dust.tangential_accel_min = 8.0
			dust.tangential_accel_max = 12.0
			node.add_child(dust)
			dust.emitting = true
			var pull := _put(Shapes.tube(1.0, 0.35, 24), _wind_look(Elements.COLORS[DARK], -10.0, 7.0, 0.04), to_3d(at, 1.9))
			pull.scale = Vector3(skill.radius, 3.8, skill.radius)
			var fade := pull.create_tween()
			fade.tween_property(pull, "scale", Vector3(skill.radius * 0.5, 5.0, skill.radius * 0.5), seconds)
			fade.tween_callback(pull.queue_free)
		_:
			_put(HeroBody._ball(1.75, 14), _glow(Color("#ffab3a"), 1.05), Vector3.ZERO, node)
			_put(HeroBody._ball(2.05, 14), _veil(Color("#ff5a14"), 1.1, 0.5), Vector3.ZERO, node)
			_ribbon(node, Color("#ff7a1e"), 3.4, 0.35)
			_trail(node, TINTS[FIRE], 0.0, 1.9, Bits.Kind.FLAME, 22)
	node.position = from
	var tween := create_tween()
	tween.tween_property(node, "position", to_3d(at, 0.6), seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_EXPO if skill.element == DARK else (Tween.TRANS_LINEAR if skill.element == LIGHT else Tween.TRANS_QUAD))
	tween.tween_callback(node.queue_free)


# --- things from the cards

## A curved cut: a dark middle with a burning edge, sharp at both ends. `a` = its direction on the ground.
func _cut(at: Vector3, a: float, size: float, color: Color, core: Color, seconds: float) -> void:
	for i: int in 2:
		var moon := _put(Shapes.moon(0.85, 0.2 if i == 0 else 0.13), _veil(color if i == 0 else core, 1.2 if i == 0 else 1.0, 1.0), at + Ribbon.VIEW * i * 0.06)
		moon.rotation.y = -a
		var back := Vector3(cos(a), 0, sin(a)) * size * (0.85 if i == 0 else 0.86)
		moon.position -= back
		moon.scale = Vector3(size, 1.0, size) * (0.3 if i == 0 else 0.28)
		var whole := Vector3(size, 1.0, size) * (1.0 if i == 0 else 0.985)
		if i == 1:
			whole.z *= 0.86
		var tween := create_tween()
		tween.tween_property(moon, "scale", whole, seconds * 0.25).set_ease(Tween.EASE_OUT)
		tween.tween_interval(seconds * 0.35)
		tween.tween_property(moon.material_override, "albedo_color:a", 0.0, seconds * 0.4)
		tween.tween_callback(moon.queue_free)


## Strength that flies from one hero to another.
func _wisps(from: Node3D, to: Node3D, color: Color, count: int) -> void:
	for i: int in count:
		var bead := _put(HeroBody._ball(0.11, 6), _glow(color, 1.3), from.position + Vector3.UP)
		_ribbon(bead, color, 0.34, 0.3)
		var start := bead.position
		var bow := Vector3(_dice.randf_range(-1, 1), _dice.randf_range(0.3, 1.4), _dice.randf_range(-1, 1)) * 1.6
		var tween := bead.create_tween()
		tween.tween_method(func(part: float) -> void:
			bead.position = start.lerp(to.position + Vector3.UP * 0.5, part) + bow * sin(part * PI), 0.0, 1.0, 0.4).set_delay(i * 0.06).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tween.tween_callback(bead.queue_free)


## Violet footsteps from the dark puddle to the back of the enemy.
func _steps(from: Vector2, to: Vector2) -> void:
	var puddle := _ground_mark(1.3, 4, Color("#b070ff"))
	puddle.position = to_3d(from, 0.06)
	add_child(puddle)
	var shrink := create_tween()
	shrink.tween_interval(0.35)
	shrink.tween_property(puddle, "scale", Vector3.ONE * 0.02, 0.45).set_ease(Tween.EASE_IN)
	shrink.tween_callback(puddle.queue_free)
	var way := (to - from).normalized()
	var count := maxi(3, int(from.distance_to(to) / 0.75))
	for i: int in count:
		var spot := from.lerp(to, (i + 0.7) / (count + 0.4)) + way.orthogonal() * (0.28 if i % 2 else -0.28)
		var foot := _put(HeroBody._ball(0.15, 8), _veil(Color("#b060ff"), 1.1, 0.0), to_3d(spot, 0.06))
		foot.rotation.y = -way.angle()
		foot.scale = Vector3(1.1, 0.15, 0.95)
		_put(HeroBody._ball(0.19, 8), foot.material_override, Vector3(0.33, 0, 0), foot).scale = Vector3(1.05, 1, 0.95)
		for toe: int in 4:
			_put(HeroBody._ball(0.065, 5), foot.material_override, Vector3(0.6 - absf(toe - 1.0) * 0.04, 0, (toe - 1.5) * 0.115), foot)
		var tween := create_tween()
		tween.tween_interval(i * 0.03)
		tween.tween_property(foot.material_override, "albedo_color:a", 1.0, 0.05)
		tween.tween_interval(0.35)
		tween.tween_property(foot.material_override, "albedo_color:a", 0.0, 0.45)
		tween.tween_callback(foot.queue_free)


## A plate of the broken shell flies to the edge of its circle.
func _plate(at: Vector2, a: float, radius: float) -> void:
	var plate := _put(HeroBody._cone(0.42, 0.34, 0.2, 6), Props.stone(), to_3d(at + Vector2.from_angle(a) * 1.1, 0.8))
	plate.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_ribbon(plate, GOLD, 0.5, 0.2, 0.3)
	plate.rotation = Vector3(0, -a, -1.1)
	var tween := create_tween().set_parallel()
	tween.tween_property(plate, "position", to_3d(at + Vector2.from_angle(a) * radius, 0.15), 0.26).set_ease(Tween.EASE_OUT)
	tween.tween_property(plate, "rotation:z", -TAU - 0.35, 0.26)
	tween.chain().tween_interval(0.5)
	tween.chain().tween_property(plate, "scale", Vector3.ONE * 0.02, 0.25)
	tween.chain().tween_callback(plate.queue_free)


## The head of the Colossus behind the one who calls it.
func _roar(at: Vector2) -> void:
	var head := Props.colossus()
	head.position = to_3d(at + Vector2(0, -3.0), -1.2)
	head.scale = Vector3.ONE * 0.4
	head.rotation.x = -0.35
	for part: MeshInstance3D in head.find_children("*", "MeshInstance3D", true, false):  # a ghost of golden light
		var look := part.material_override as StandardMaterial3D
		if look.shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED:
			look.albedo_color = Color("#b98a4e", 0.9)
			look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
			look.emission_enabled = true
			look.emission = Color("#4a2a12")
	add_child(head)
	var tween := create_tween()
	tween.tween_property(head, "scale", Vector3(1.0, 0.86, 1.0), 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.parallel().tween_property(head, "position:y", 1.1, 0.2).set_ease(Tween.EASE_OUT)
	tween.tween_interval(0.6)
	tween.tween_property(head, "position:y", -3.0, 0.45).set_ease(Tween.EASE_IN)
	tween.tween_callback(head.queue_free)


## A bottle that empties over the head.
func _drink(body: Node3D) -> void:
	var bottle := Props.bottle()
	bottle.position = Vector3(-0.15, 2.9, 0)
	bottle.scale = Vector3.ONE * 0.1
	body.add_child(bottle)
	var tween := bottle.create_tween()
	tween.tween_property(bottle, "scale", Vector3.ONE * 1.15, 0.12).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_property(bottle, "rotation:z", -2.1, 0.18).set_ease(Tween.EASE_OUT)
	tween.tween_callback(func() -> void:
		_chunks(body.position + Vector3(0.3, 2.5, 0), Color("#ffb530"), 26, 2.6, 0.7, 0.17, Vector3.DOWN * 0.6, Bits.Kind.DROP))
	tween.tween_interval(0.5)
	tween.tween_property(bottle, "scale", Vector3.ONE * 0.02, 0.15)
	tween.tween_callback(bottle.queue_free)


## What was in the bottle: wind at the feet, a stone skin or a clock that turns back.
func _gift(body: Node3D, text: String) -> void:
	if text.begins_with("Drugi"):
		for i: int in 3:
			_ring(body.position + Vector3.UP * (0.15 + i * 0.5), Color("#9fe8ff"), 1.5 - i * 0.25, 0.45 + i * 0.1)
		for i: int in 3:  # three skills come back to the hero
			var star := _put(Shapes.spindle(0.22, 0.15), _glow([Color("#9fe8ff"), Color("#ffe08a"), Color("#ffb0e0")][i], 1.2), Vector3.ZERO)
			star.scale = Vector3.ONE * 0.75
			star.rotation.z = PI * 0.5
			_ribbon(star, Color("#dff6ff"), 0.3, 0.25)
			var tween := create_tween()
			tween.tween_method(func(part: float) -> void:
				var a := part * TAU * 1.6 + i * TAU / 3.0
				star.position = body.position + Vector3(cos(a), 0, sin(a)) * 1.25 * (1.0 - part * part * 0.8) + Vector3.UP * (0.6 + part * 1.1), 0.0, 1.0, 1.1)
			tween.tween_callback(star.queue_free)
	elif text.begins_with("Twarda"):
		_rubble(body.position + Vector3.UP * 0.3, 14, 5.0, 0.5, 0.24)
	else:
		_wall(body.position, Elements.COLORS[AIR], 1.5, 0.7, 1.6, 0.5, 0.35)
		_ribbon(body, Elements.COLORS[AIR], 0.9, 0.25, 1.4, Vector3.UP * 0.5)


## The broken shell: pieces of mother-of-pearl fly apart.
func burst_shell(at: Vector3) -> void:
	for i: int in 8:
		var a := i * TAU / 8.0
		var piece := _put(HeroBody._cone(0.3, 0.12, 0.07, 4), _glow([Color("#fff2f8"), Color("#cfeaf4"), Color("#ead8ff")][i % 3], 1.0), at)
		var out := Vector3(cos(a), 0, sin(a)) * _dice.randf_range(2.0, 2.8)
		var spin := Vector3(_dice.randf(), _dice.randf(), _dice.randf()) * 9.0
		var tween := create_tween()
		tween.tween_method(func(part: float) -> void:
			piece.position = at + out * (0.4 + 0.6 * part) + Vector3.UP * (0.7 + 1.6 * part - 2.2 * part * part)
			piece.rotation = spin * part
			piece.scale = Vector3.ONE * minf(1.0, 3.0 * (1.0 - part) + 0.02), 0.0, 1.0, 0.55)
		tween.tween_callback(piece.queue_free)
	_ring(at + Vector3.UP * 0.4, Color("#e8f6ff"), 1.9, 0.3)
