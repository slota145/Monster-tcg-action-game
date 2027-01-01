class_name CrystalEffects
extends LavaIceEffects
## What belongs to Glimra: crystals that split light (Passives.SPLIT) and her unique cards. BattleView shows them.

const EMERALD := Color("#2fd48c")
const HONEY := Color("#ffb83a")
const SKY := Color("#7fd4ff")
## The colours light falls apart into.
const SPECTRUM: Array[Color] = [EMERALD, HONEY, SKY, Color("#ff7ac8"), Color("#b48cff")]
const GIANT_TALL := 4.3

var _gems: Dictionary[int, Node3D] = {}
var _rays: Dictionary[int, Node3D] = {}


## Shaded, so that the sides of a crystal can be told apart.
func _gem_look(color: Color, light := 0.28, alpha := 1.0) -> StandardMaterial3D:
	var look := _plain(Color(color, alpha), light)
	look.roughness = 0.15
	look.metallic_specular = 0.9
	if alpha < 1.0:
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return look


## A prism with a pointed end that grows out of `at`.
func _prism(where: Node3D, at: Vector3, way: Vector3, tall: float, fat: float, look: Material) -> Node3D:
	var node := Node3D.new()
	node.position = at
	where.add_child(node)
	var up := way.normalized()
	var side := up.cross(Vector3(0.1, 0.2, 1.0)).normalized()
	node.basis = Basis(side, up, side.cross(up))
	_put(HeroBody._cone(fat * 0.7, fat, tall * 0.7, 6), look, Vector3(0, tall * 0.35, 0), node)
	_put(HeroBody._cone(fat, 0.0, tall * 0.34, 6), look, Vector3(0, tall * 0.87, 0), node)
	return node


## A cluster that stands on the ground; the giant one is white inside and bright in all colours.
func _gem_body(gem: BattleSim.Crystal, mine: bool) -> Node3D:
	var node := Node3D.new()
	add_child(node)
	var tall := GIANT_TALL if gem.giant else (2.1 if gem.ways > 3 else 1.35)
	var fat := tall * 0.19
	if gem.giant:
		_prism(node, Vector3(0, -0.2, 0), Vector3.UP, tall, fat, _gem_look(Color("#8fe8cc"), 0.4, 0.62))
		_prism(node, Vector3(0, -0.1, 0), Vector3.UP, tall * 0.8, fat * 0.3, _glow(Color("#f0fff8"), 1.1))
	else:
		_prism(node, Vector3(0, -0.1, 0), Vector3(0.12, 1, 0.1), tall, fat, _gem_look(EMERALD if gem.ways > 3 or gem.id % 2 else HONEY))
	var around := 7 if gem.giant else 4
	for i: int in around:
		var a := i * TAU / around + gem.id
		var tint := SPECTRUM[i % 3] if gem.giant else (HONEY if i % 2 == int(gem.ways > 3 or gem.id % 2) else EMERALD)
		_prism(node, Vector3(cos(a), -0.1, sin(a)) * fat * 0.9, Vector3(cos(a) * 0.7, 1.0, sin(a) * 0.7), tall * (0.42 + 0.12 * (i % 3)), fat * 0.5, _gem_look(tint))
	var ring := _ground_mark(fat * 3.4, 5, EMERALD if mine else ENEMY)
	ring.position.y = 0.04
	node.add_child(ring)
	if not mine:  # whose it is
		var edge := _mark(Passives.GEM_NEAR, ENEMY, 0)
		(edge.material_override as ShaderMaterial).set_shader_parameter("body", 0.0)
		edge.position.y = 0.06
		node.add_child(edge)
	node.scale = Vector3(0.5, 0.05, 0.5)
	return node


func _show_crystals(crystals: Array[BattleSim.Crystal], time: float, mine: Callable, delta: float) -> void:
	var here: Dictionary[int, bool] = {}
	for gem: BattleSim.Crystal in crystals:
		here[gem.id] = true
		if not _gems.has(gem.id):
			_gems[gem.id] = _gem_body(gem, mine.call(gem.by))
			_gems[gem.id].position = to_3d(gem.at)
		var node := _gems[gem.id]
		var size := 1.0 + 0.03 * sin(time * 4.0 + gem.id)
		if gem.giant:  # about to burst
			size *= 1.0 + 0.1 * maxf(0.0, 1.0 - gem.left * 1.6) * (1.0 + sin(time * 60.0) * 0.5)
		elif gem.left < 1.2:
			size *= 0.8 + 0.2 * absf(sin(gem.left * 9.0))
		node.scale = node.scale.lerp(Vector3.ONE * size, 1.0 - exp(-16.0 * delta))
	for id: int in _gems.keys():
		if not here.has(id):
			_gems[id].queue_free()
			_gems.erase(id)


## First a line on the ground, then a ray of three colours at the height of a hero.
func _show_rays(rays: Array[BattleSim.Ray], time: float, mine: Callable) -> void:
	var here: Dictionary[int, bool] = {}
	for ray: BattleSim.Ray in rays:
		here[ray.id] = true
		var long := ray.from.distance_to(ray.to)
		if not _rays.has(ray.id):
			var made := Node3D.new()
			made.position = to_3d((ray.from + ray.to) * 0.5)
			made.rotation.y = -(ray.to - ray.from).angle()
			add_child(made)
			var own: bool = mine.call(ray.by)
			var line := _put(HeroBody._box(long, 0.02, 0.5 if own else BattleSim.RAY_WIDE * 2.0 + 0.5), _veil(SKY if own else ENEMY, 1.0, 0.16 if own else 0.5), Vector3(0, 0.06, 0), made)
			line.name = "line"
			var light := Node3D.new()
			light.name = "light"
			light.position.y = 0.75
			made.add_child(light)
			for i: int in 3:
				_put(HeroBody._box(long, 0.16, 0.16), _veil(SPECTRUM[(i + ray.id) % 5], 1.2, 0.75), Vector3(0, 0.06 * (i - 1), (i - 1) * 0.17), light)
			_put(HeroBody._box(long, 0.12, 0.12), _glow(Color.WHITE, 1.3), Vector3(0, 0.1, 0), light)
			light.visible = false
			_rays[ray.id] = made
		var node := _rays[ray.id]
		var burns := ray.wait <= 0.0
		var light := node.get_node("light") as Node3D
		if burns and not light.visible:
			light.visible = true
			_flare(to_3d(ray.to, 1.0), SPECTRUM[ray.id % 5], 1.8, 0.35, 6)
			_bits(LIGHT, to_3d(ray.to, 1.0), 8, 5.0, 0.5, 0.16)
		if burns:
			var wide := 1.0 + 0.35 * sin(time * 38.0 + ray.id) + 0.8 * maxf(0.0, 1.0 - ray.left * 3.0)
			light.scale = Vector3(1.0, wide, wide)
	for id: int in _rays.keys():
		if not here.has(id):
			_rays[id].queue_free()
			_rays.erase(id)


## Splinters in the colours of her fan.
func _splinters(at: Vector3, count: int, speed: float, size := 0.2) -> void:
	for i: int in 3:
		_chunks(at, SPECTRUM[i], ceili(count / 3.0), speed, 0.65, size, Vector3.ZERO, Bits.Kind.SLIVER)


func _split_light(at: Vector2, ways: int) -> void:
	_flare(to_3d(at, 1.1), Color("#e8fff6"), 1.5 if ways < 5 else 2.2, 0.22, 6)
	_splinters(to_3d(at, 1.0), ways * 2, 4.0, 0.14)


## A ray that came out of a crystal.
func _side_ray(path: PackedVector2Array, turn: int) -> void:
	_streak(to_3d(path[0], 0.95), to_3d(path[1], 0.95), SPECTRUM[turn % 5], 0.3, 0.4)
	_flare(to_3d(path[1], 1.0), SPECTRUM[turn % 5], 1.1, 0.3)


func _gem_gone(at: Vector2) -> void:
	_splinters(to_3d(at, 0.6), 9, 3.0, 0.15)


func _gem_shatters(at: Vector2, giant: bool, radius: float) -> void:
	var spot := to_3d(at, 0.2)
	if not giant:
		_splinters(spot + Vector3.UP * 0.8, 21, 8.0)
		_ring(spot, EMERALD, radius, 0.3)
		_flare(spot + Vector3.UP, EMERALD, 1.5, 0.25, 6)
		return
	for i: int in 4:
		_splinters(spot + Vector3.UP * (0.6 + i * 1.1), 24, 11.0 - i, 0.26)
	_shatter_at(spot + Vector3.UP * 2.0, 16, 10.0)
	_wall(spot, Color("#c8fff0"), 0.6, radius * 1.2, 2.2, 0.45, 0.5)
	_ring(spot, Color.WHITE, radius * 1.15, 0.4)
	_flare(spot + Vector3.UP * 1.8, Color("#9fffdc"), 3.2, 0.35, 8)
	_crack(at, radius, EMERALD)
	_flash_at(spot + Vector3.UP * 2.5, Color("#bfffe6"), 12.0)


func _blast(skill: Skill, at: Vector2, radius: float, inner := 0.0) -> float:
	var spot := to_3d(at, 0.15)
	match skill.trick:
		Skill.Trick.GEM:
			_ring(spot, EMERALD, radius * 1.1, 0.3)
			_flare(spot + Vector3.UP, HONEY, 1.7, 0.25, 6)
			_splinters(spot + Vector3.UP * 0.4, 18, 7.0)
			_rubble(spot, 7, 5.0, 0.5, 0.2)
			_crack(at, radius * 0.8, EMERALD)
			return 0.3
		Skill.Trick.MASTERPIECE:
			_ring(spot, Color("#d8fff0"), radius * 1.15, 0.35)
			_wall(spot, EMERALD, 0.5, radius, 1.3, 0.35, 0.45)
			_rubble(spot, 20, 8.0, 0.7, 0.3)
			_splinters(spot + Vector3.UP * 0.5, 24, 8.0)
			_crack(at, radius, HONEY)
			_flash_at(spot + Vector3.UP * 2.0, EMERALD, 8.0)
			return 0.8
	return super(skill, at, radius, inner)


func _falling(at: Vector2, skill: Skill, seconds: float) -> void:
	if skill.trick not in [Skill.Trick.GEM, Skill.Trick.MASTERPIECE]:
		super(at, skill, seconds)
		return
	var giant := skill.trick == Skill.Trick.MASTERPIECE
	var tall := GIANT_TALL if giant else 2.1
	var node := Node3D.new()
	add_child(node)
	_prism(node, Vector3(0, tall * 0.5, 0), Vector3.DOWN, tall, tall * 0.19, _gem_look(Color("#8fe8cc") if giant else EMERALD, 0.4))
	_ribbon(node, EMERALD if giant else HONEY, tall * 0.4, 0.25)
	node.position = to_3d(at, 18.0 if giant else 9.0)
	var tween := node.create_tween().set_parallel()
	tween.tween_property(node, "position", to_3d(at, tall * 0.4), seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(node, "rotation:y", 4.0, seconds)
	tween.chain().tween_callback(node.queue_free)


## Her shots are splinters; what comes out of a crystal has the colour it fell apart into.
func _splinter_shot(shot: BattleSim.Shot) -> Node3D:
	var node := Node3D.new()
	add_child(node)
	var tint := Color("#dffff0") if not shot.split else SPECTRUM[shot.id % 5]
	_put(Shapes.spindle(0.2, 0.15), _glow(tint, 1.2), Vector3.ZERO, node).scale = Vector3.ONE * (1.0 if not shot.split else 0.8)
	_ribbon(node, tint if shot.split else EMERALD, 0.45 if not shot.split else 0.34, 0.2)
	return node
