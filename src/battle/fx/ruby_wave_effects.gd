class_name RubyWaveEffects
extends MirrorEffects
## Carmesine: drops of life (Passives.RUBIES), her bats (Trick.BATS) and the red moon (Trick.MOON).
## Tidara: waves (Passives.SURF) and Brumbo who charges alone (Trick.CATCH).

const RUBY := Color("#ff2348")
const WINE := Color("#7a0a26")
const ROSE := Color("#ff9aa8")
const FOAM := Color("#e6fbff")
const CURL := Color("#39b6e8")
## How high she jumps.
const JUMP := 3.4

var _ruby_nodes: Dictionary[int, Node3D] = {}
var _wave_nodes: Dictionary[int, Node3D] = {}
var _moons: Dictionary[int, Node3D] = {}


# --- pieces

## A cut stone in the shape of a drop, its tip up.
static func drop() -> Mesh:
	return Shapes._keep("ruby_drop", func() -> Mesh:
		var mesh := ImmediateMesh.new()
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		var rows: Array[Vector2] = [Vector2(0.0, -0.5), Vector2(0.34, -0.3), Vector2(0.42, -0.05), Vector2(0.2, 0.34), Vector2(0.0, 0.72)]
		var dice := RandomNumberGenerator.new()
		dice.seed = 7
		for row: int in rows.size() - 1:
			for i: int in 6:
				var corners: Array[Vector3] = []
				for one: Vector2i in [Vector2i(row, i), Vector2i(row, i + 1), Vector2i(row + 1, i + 1), Vector2i(row + 1, i)]:
					var a := TAU * one.y / 6.0
					corners.append(Vector3(cos(a) * rows[one.x].x, rows[one.x].y, sin(a) * rows[one.x].x))
				mesh.surface_set_color(Color("#ff2a4c").lerp(Color("#ffb3bd") if i % 3 == 0 else Color("#8c0424"), dice.randf_range(0.1, 0.75)))
				for k: int in [0, 1, 2, 0, 2, 3]:
					mesh.surface_add_vertex(corners[k])
		mesh.surface_end()
		return mesh)


## One wing, from the shoulder to +Z: three fingers with skin between them.
static func bat_wing() -> Mesh:
	return Shapes._keep("bat_wing", func() -> Mesh:
		var mesh := ImmediateMesh.new()
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		var root := Vector3(0.1, 0, 0)
		var edge: Array[Vector3] = [Vector3(0.34, 0, 0.5), Vector3(0.12, 0, 1.25), Vector3(-0.22, 0, 0.95), Vector3(-0.42, 0, 0.72), Vector3(-0.3, 0, 0.42), Vector3(-0.45, 0, 0.16), Vector3(-0.2, 0, 0.0)]
		for i: int in edge.size() - 1:
			mesh.surface_set_color([Color("#ff3f5e"), Color("#d8123c"), Color("#a80a30"), Color("#e01a44"), Color("#8c0626"), Color("#c01038")][i] as Color)
			for point: Vector3 in [root, edge[i], edge[i + 1]]:
				mesh.surface_add_vertex(point)
		mesh.surface_end()
		return mesh)


static func _look(color: Color, light := 1.15) -> StandardMaterial3D:
	var look := Props.glow(color, light)
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	return look


static func _stone() -> StandardMaterial3D:
	var look := _look(Color.WHITE)
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	return look


## Flies towards +X; the wings are called "wing_l" and "wing_r".
static func bat(size: float) -> Node3D:
	var node := Node3D.new()
	node.scale = Vector3.ONE * size
	var body := Props._node(drop(), _stone())
	body.rotation.z = PI * 0.5
	body.scale = Vector3(0.55, 0.62, 0.55)
	node.add_child(body)
	for side: float in [-1.0, 1.0]:
		var wing := Props._node(bat_wing(), _stone())
		wing.name = "wing_r" if side > 0.0 else "wing_l"
		wing.scale.z = side
		node.add_child(wing)
		node.add_child(Props._node(Shapes.spindle(0.3, 0.2), _look(RUBY), Vector3(0.34, 0.16, side * 0.11), Vector3(0, 0, 1.2), Vector3.ONE * 0.3))
		node.add_child(Props._node(HeroBody._ball(0.045, 4), _look(Color("#fff0c0"), 1.8), Vector3(0.44, 0.08, side * 0.09)))
	return node


func _bat(where: Node3D, size: float) -> Node3D:
	var node := bat(size)
	where.add_child(node)
	return node


static func flap(one: Node3D, time: float) -> void:
	for side: String in ["l", "r"]:
		(one.get_node("wing_" + side) as Node3D).rotation.x = (1.0 if side == "l" else -1.0) * (sin(time * 26.0) * 0.75 + 0.15)


# --- shots

func _shot_body(shot: BattleSim.Shot) -> Node3D:
	var skill := shot.skill
	if skill.trick == Skill.Trick.BATS:
		var node := Node3D.new()
		add_child(node)
		_bat(node, 0.95 if shot.gift <= 0.0 else 0.75)
		if shot.gift > 0.0:
			_put(drop(), _stone(), Vector3(0.1, -0.35, 0), node).scale = Vector3.ONE * 0.5
		_ribbon(node, RUBY if shot.gift <= 0.0 else ROSE, 0.42, 0.3, INF, Vector3.ZERO, Color(WINE, 0.0))
		return node
	if skill.trick == Skill.Trick.CATCH:
		var node := Node3D.new()
		add_child(node)
		var beast := HeroBody.new(Heroes.get_hero(&"tidara"))  # also when Mirello plays her role
		beast.name = "beast"
		node.add_child(beast)
		beast.show_only("brumbo")
		beast.scale = Vector3.ONE * 1.25
		_wave(node, skill.radius * 0.9, 0.7)
		(node.get_child(1) as Node3D).position.x = -1.3
		_ribbon(node, CURL, 1.7, 0.45, INF, Vector3(0, -0.6, 0), Color(FOAM, 0.0))
		return node
	if skill.card.is_empty() and sim.fighters[shot.by].hero.id == &"carmesine":
		var node := Node3D.new()
		add_child(node)
		var spike := _put(drop(), _stone(), Vector3.ZERO, node)
		spike.rotation.z = -PI * 0.5
		spike.scale = Vector3(0.62, 1.15, 0.62)
		_ribbon(node, RUBY, 0.42, 0.2, INF, Vector3.ZERO, Color(WINE, 0.0))
		return node
	return super(shot)


func _move_shot(node: Node3D, shot: BattleSim.Shot, delta: float) -> void:
	if shot.skill.trick == Skill.Trick.BATS:
		node.rotation.y = -shot.way.angle()
		node.position.y = 1.15 + sin(shot.age * 9.0 + shot.id * 1.7) * 0.16
		var one := node.get_child(0) as Node3D
		one.rotation.x = clampf(shot.curve * 0.25, -0.6, 0.6)
		flap(one, shot.age + shot.id * 0.13)
		return
	if shot.skill.trick == Skill.Trick.CATCH:
		node.rotation.y = lerp_angle(node.rotation.y, -shot.way.angle(), 1.0 - exp(-18.0 * delta)) if shot.age > 0.05 else -shot.way.angle()
		node.position.y = 0.0
		var pose := BattleSim.Fighter.new()
		pose.health = 1.0
		(node.get_node("beast") as HeroBody).animate(delta, pose, shot.way * shot.skill.speed)
		return
	if shot.skill.card.is_empty() and sim.fighters[shot.by].hero.id == &"carmesine":
		node.rotation.y = -shot.way.angle()
		(node.get_child(0) as Node3D).rotation.x += delta * 12.0
		return
	super(node, shot, delta)


# --- Carmesine

func _show_rubies() -> void:
	var here: Dictionary[int, bool] = {}
	for ruby: BattleSim.Ruby in sim.rubies:
		here[ruby.id] = true
		var mine := _is_mine(ruby.by)
		if not _ruby_nodes.has(ruby.id):
			var node := Node3D.new()
			add_child(node)
			_put(drop(), _stone(), Vector3.ZERO, node).name = "stone"
			var mark := _mark(Passives.RUBY_NEAR * 0.62 if mine else Passives.RUBY_TRAMPLED, ROSE if mine else ENEMY, 0)
			mark.name = "mark"
			mark.top_level = true
			node.add_child(mark)
			_ruby_nodes[ruby.id] = node
		var node := _ruby_nodes[ruby.id]
		var fall := minf(1.0, ruby.age / Passives.RUBY_FALLS)
		var at := ruby.from.lerp(ruby.at, fall)
		node.position = to_3d(at, lerpf(1.1, 0.5, fall) + sin(fall * PI) * 1.3 + (sin(ruby.age * 3.5) * 0.08 if fall >= 1.0 else 0.0) + (0.5 if ruby.flies else 0.0))
		var stone := node.get_node("stone") as Node3D
		stone.rotation.y = ruby.age * 3.0
		stone.scale = Vector3.ONE * 0.72 * (1.0 if ruby.left > 1.5 or ruby.flies else 0.75 + 0.25 * absf(sin(ruby.left * 9.0)))
		var mark := node.get_node("mark") as Node3D
		mark.visible = fall >= 1.0 and not ruby.flies
		mark.global_position = to_3d(ruby.at, 0.05)
		if ruby.flies and not node.has_meta("flies"):
			node.set_meta("flies", true)
			_ribbon(node, RUBY, 0.4, 0.3, INF, Vector3.ZERO, Color(WINE, 0.0))
	for id: int in _ruby_nodes.keys():
		if not here.has(id):
			_ruby_nodes[id].queue_free()
			_ruby_nodes.erase(id)


func _ruby_taken(at: Vector2, body: Node3D) -> void:
	_wisps_from(to_3d(at, 0.5), body, ROSE)
	_ring(to_3d(at, 0.1), RUBY, 1.3, 0.3)


func _wisps_from(at: Vector3, body: Node3D, color: Color) -> void:
	for i: int in 4:
		var one := _put(HeroBody._ball(0.1, 5), _glow(color, 1.4), at + Vector3(_dice.randf_range(-0.3, 0.3), 0, _dice.randf_range(-0.3, 0.3)))
		var from := one.position
		var tween := one.create_tween()
		tween.tween_method(func(part: float) -> void:
			if is_instance_valid(body):
				one.position = from.lerp(body.position + Vector3.UP * 1.3, part) + Vector3.UP * sin(part * PI) * 0.7, 0.0, 1.0, 0.25 + i * 0.05)
		tween.tween_callback(one.queue_free)


func _ruby_lost(at: Vector2) -> void:
	_chunks(to_3d(at, 0.3), RUBY, 12, 4.0, 0.5, 0.14, Vector3.ZERO, Bits.Kind.SLIVER)
	_ring(to_3d(at, 0.1), WINE, 1.0, 0.25)


## The moon hangs over the far side of her, so that it never covers the fight.
func _show_moon(f: BattleSim.Fighter, body: HeroBody, delta: float) -> void:
	if not _moons.has(f.id):
		if f.moon <= 0.0:
			return
		var node := Node3D.new()
		add_child(node)
		node.position = to_3d(f.at + Vector2(0, -4.5), 1.0)
		_put(HeroBody._ball(1.05, 14), _glow(Color("#e02038"), 1.05), Vector3.ZERO, node)
		for spot: Array in [[Vector3(-0.4, 0.5, 0.72), 0.3], [Vector3(0.45, 0.6, 0.6), 0.2], [Vector3(0.1, 0.15, 0.95), 0.24]]:
			_put(HeroBody._ball(spot[1], 8), _glow(Color("#a80c28"), 1.0), spot[0], node)
		var halo := _put(HeroBody._ball(1.35, 14), _veil(RUBY, 1.1, 0.22), Vector3.ZERO, node)
		halo.name = "halo"
		for i: int in 3:
			_bat(node, 0.55).name = "bat_%d" % i
		var light := OmniLight3D.new()
		light.light_color = Color("#ff3048")
		light.omni_range = 11.0
		light.light_energy = 2.2
		node.add_child(light)
		_moons[f.id] = node
	var node := _moons[f.id]
	if f.moon <= 0.0:
		_moons.erase(f.id)
		var tween := node.create_tween()
		tween.tween_property(node, "scale", Vector3.ONE * 0.01, 0.5).set_ease(Tween.EASE_IN)
		tween.tween_callback(node.queue_free)
		return
	var rise := minf(1.0, float(node.get_meta("age", 0.0)) / 0.7)
	node.set_meta("age", float(node.get_meta("age", 0.0)) + delta)
	var spot := to_3d(f.at + Vector2(0, -2.9), lerpf(0.0, 2.1, ease(rise, 0.4)))
	node.position = node.position.lerp(spot, 1.0 - exp(-3.0 * delta)) if rise >= 1.0 else spot
	node.scale = Vector3.ONE * lerpf(0.2, 0.78, rise)
	var age: float = node.get_meta("age")
	(node.get_node("halo") as Node3D).scale = Vector3.ONE * (1.0 + 0.05 * sin(age * 4.0))
	for i: int in 3:
		var one := node.get_node("bat_%d" % i) as Node3D
		var a := age * 1.9 + i * TAU / 3.0
		one.position = Vector3(cos(a) * 1.9, 0.3 * sin(a * 2.0), sin(a) * 1.3 + 0.3)
		one.rotation.y = -a - PI * 0.5
		flap(one, age + i)
	_keep_beside("moonlit", f, body, f.moon > 0.0 and f.alive(), func() -> Node3D:
		var where := Node3D.new()
		add_child(where)
		var mark := _mark(1.5, RUBY, 0)
		mark.position.y = 0.05
		where.add_child(mark)
		return where)


# --- Tidara

func _show_waves() -> void:
	var here: Dictionary[int, bool] = {}
	for wave: BattleSim.Wave in sim.waves:
		here[wave.id] = true
		var mine := _is_mine(wave.by)
		if not _wave_nodes.has(wave.id):
			_wave_nodes[wave.id] = _wave_road(wave, mine)
		var node := _wave_nodes[wave.id]
		var age := Passives.WAVE_TIME - wave.left
		var grown := minf(1.0, age / 0.3)
		node.scale = Vector3(grown, minf(1.0, wave.left * 2.0), 1.0)
		for i: int in 3:  # crests run along it: this is where it carries you
			var crest := node.get_node("crest_%d" % i) as Node3D
			var part := fposmod(age * 0.55 + i / 3.0, 1.0)
			crest.position.x = part * wave.long
			crest.scale = Vector3(0.5, 0.62 * sin(part * PI), 1.0) * Vector3(1, 1, Passives.WAVE_WIDE * 0.95)
	for id: int in _wave_nodes.keys():
		if not here.has(id):
			_wave_nodes[id].queue_free()
			_wave_nodes.erase(id)


func _wave_road(wave: BattleSim.Wave, mine: bool) -> Node3D:
	var node := Node3D.new()
	add_child(node)
	node.position = to_3d(wave.at, 0.0)
	node.rotation.y = -wave.way.angle()
	var road := _mark(1.0, CURL if mine else ENEMY, 2)
	(road.mesh as PlaneMesh).size = Vector2(wave.long + 0.6, Passives.WAVE_WIDE * 2.0)
	road.position = Vector3(wave.long * 0.5, 0.05, 0)
	node.add_child(road)
	var water := PlaneMesh.new()
	water.size = Vector2(wave.long, Passives.WAVE_WIDE * 1.8)
	_put(water, _veil(CURL, 1.0, 0.34), Vector3(wave.long * 0.5, 0.07, 0), node)
	for i: int in 3:
		_put(Shapes.wave(), _water_look(3.0), Vector3.ZERO, node).name = "crest_%d" % i
	var foam := _particles(FOAM, 26, 0.09, Bits.Kind.DROP)
	foam.one_shot = false
	foam.lifetime = 0.6
	foam.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	foam.emission_box_extents = Vector3(wave.long * 0.5, 0.05, Passives.WAVE_WIDE * 0.9)
	foam.position = Vector3(wave.long * 0.5, 0.2, 0)
	foam.direction = Vector3(0.6, 1.0, 0)
	foam.initial_velocity_min = 1.0
	foam.initial_velocity_max = 2.5
	foam.gravity = Vector3(0, -7, 0)
	node.add_child(foam)
	foam.emitting = true
	return node


## How high she is above the ground, and turning over on the way.
func _show_jump(f: BattleSim.Fighter, body: HeroBody) -> void:
	if f.air <= 0.0 and not body.without_mount:
		return
	var away := f.air > 0.0
	body.without_mount = away
	if away:
		var part := clampf((BattleSim.AIR_MOST - f.air) / maxf(0.2, f.air_total), 0.0, 1.0)
		body.position.y = sin(part * PI) * JUMP * (1.0 if part < 1.0 else 0.0)
		body.spin = part * TAU
	else:
		body.spin = 0.0
	_keep_beside("landing", f, body, away, func() -> Node3D:
		var where := Node3D.new()
		add_child(where)
		var mark := _mark(0.9, CURL, 0)
		mark.position.y = 0.06
		where.add_child(mark)
		return where)


func _jumps_off(at: Vector2) -> void:
	_wall(to_3d(at, 0.05), CURL, 0.5, 2.0, 1.4, 0.4, 0.45)
	_bits(WATER, to_3d(at, 0.4), 26, 8.0, 0.7, 0.12)
	_ring(to_3d(at, 0.1), FOAM, 2.0, 0.35)


func _caught(at: Vector2) -> void:
	_bits(WATER, to_3d(at, 0.4), 30, 7.0, 0.7, 0.13)
	_wall(to_3d(at, 0.05), CURL, 0.6, 2.4, 0.9, 0.4, 0.45)
	_ring(to_3d(at, 0.1), FOAM, 2.3, 0.35)


# --- blasts and blows

func _blast(skill: Skill, at: Vector2, radius: float, inner := 0.0) -> float:
	if skill.trick != Skill.Trick.MOON:
		return super(skill, at, radius, inner)
	_wall(to_3d(at, 0.05), RUBY, 0.6, radius, 2.4, 0.5, 0.45)
	_ring(to_3d(at, 0.15), ROSE, radius, 0.4)
	_flash_at(to_3d(at, 3.0), RUBY, 9.0)
	for i: int in 9:  # bats burst out of her
		var one := _bat(self, 0.9)
		var a := TAU * i / 9.0
		var tween := one.create_tween()
		tween.tween_method(func(part: float) -> void:
			one.position = to_3d(at + Vector2.from_angle(a + part * 1.1) * radius * part, 0.8 + part * 2.6)
			one.rotation.y = -(a + part * 1.1 + 0.6)
			one.scale = Vector3.ONE * 0.9 * (1.0 - part * part * 0.95)
			flap(one, part + i), 0.0, 1.0, 0.8)
		tween.tween_callback(one.queue_free)
	return 0.7


func _slash(from: Vector2, skill: Skill, way: Vector2) -> void:
	super(from, skill, way)
	if skill.card.is_empty() and _is_tidara(from):  # Brumbo's fin throws water
		var at := to_3d(from + way * skill.reach * 0.6, 0.5)
		_bits(WATER, at, 16, 7.0, 0.5, 0.12, to_3d(way))
		_cut(to_3d(from, 0.6), way.angle(), skill.reach * 0.92, CURL, FOAM, 0.24)


func _is_tidara(at: Vector2) -> bool:
	return sim.fighters.any(func(f: BattleSim.Fighter) -> bool: return f.hero.id == &"tidara" and f.at.distance_to(at) < 0.5)
