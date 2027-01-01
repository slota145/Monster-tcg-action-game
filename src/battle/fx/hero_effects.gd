class_name HeroEffects
extends SkillEffects
## What belongs to one hero only: passives (passives.gd) and unique cards. BattleView shows them.

const STEAM := Color("#d8f0ea")
const EMBER := Color("#ff8a2c")
const BOLT := Color("#ffe27a")
const COPPER := Color("#b8683c")
const MUD := Color("#6a4630")
const ROOT := Color("#9a6e44")
const NIGHT := Color("#8a3cf0")

## Small things that stay beside somebody: "what:fighter" -> node
var _beside: Dictionary[String, Node3D] = {}
var _parcels: Dictionary[int, Node3D] = {}
var _helpers: Dictionary[int, Node3D] = {}
var _hop := 0.0
## The shadow of Umbrelle: fighter -> flat figure with two eyes.
var _shades: Dictionary[int, Node3D] = {}


# --- pieces

## Lightning: a broken line, white inside, always turned to the camera.
func _bolt(from: Vector3, to: Vector3, wide := 0.5, seconds := 0.35, wild := 0.45, tint := BOLT) -> void:
	var parts := clampi(int(from.distance_to(to) / 0.9), 3, 11)
	var aside := (to - from).cross(Ribbon.VIEW).normalized()
	var line := PackedVector3Array([from])
	for i: int in range(1, parts):
		line.append(from.lerp(to, i / float(parts)) + aside * _dice.randf_range(0.4, 1.0) * wild * (1.0 if i % 2 else -1.0))
	line.append(to)
	for layer: int in 2:
		var mesh := ImmediateMesh.new()
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i: int in line.size():
			var way := (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]).normalized()
			var half := way.cross(Ribbon.VIEW).normalized() * wide * (0.5 if layer == 0 else 0.2) * (0.35 if i == 0 or i == line.size() - 1 else 1.0)
			for side: float in [-1.0, 1.0]:
				mesh.surface_add_vertex(line[i] + half * side + Ribbon.VIEW * 0.05 * layer)
		mesh.surface_end()
		var look := _veil(tint if layer == 0 else Color.WHITE, 1.2, 0.85 if layer == 0 else 1.0)
		look.cull_mode = BaseMaterial3D.CULL_DISABLED
		var flash := _put(mesh, look, Vector3.ZERO)
		var tween := flash.create_tween()
		tween.tween_interval(seconds * 0.35)
		tween.tween_property(look, "albedo_color:a", 0.0, seconds * 0.65)
		tween.tween_callback(flash.queue_free)


func _steam(where: Node3D, radius: float, amount: int, size: float, up := 1.2) -> CPUParticles3D:
	var bits := _particles(STEAM, amount, size, Bits.Kind.SMOKE)
	bits.one_shot = false
	bits.lifetime = 1.3
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	bits.emission_sphere_radius = radius
	bits.gravity = Vector3(0, up, 0)
	where.add_child(bits)
	bits.emitting = true
	return bits


## A gold watch that lies face up; its hand runs to the end of the time.
func _watch(where: Node3D, size: float, seconds: float) -> void:
	var node := Node3D.new()
	node.position.y = 0.25
	node.rotation.x = 0.45
	node.scale = Vector3.ONE * size
	where.add_child(node)
	_put(HeroBody._cone(1.0, 1.0, 0.24, 20), _glow(Color("#c98a22"), 1.0), Vector3.ZERO, node)
	_put(HeroBody._cone(0.84, 0.84, 0.26, 20), _glow(Color("#fff2cc"), 1.05), Vector3(0, 0.01, 0), node)
	_put(HeroBody._ball(0.2, 8), _glow(Color("#ffd768"), 1.0), Vector3(0, 0, -1.15), node)
	for i: int in 12:
		var a := i * TAU / 12.0
		_put(HeroBody._box(0.07, 0.02, 0.07 if i % 3 else 0.18), _glow(Color("#4a2a18"), 1.0), Vector3(sin(a) * 0.68, 0.15, cos(a) * 0.68), node).rotation.y = a
	var hand := Node3D.new()
	hand.position.y = 0.17
	node.add_child(hand)
	_put(HeroBody._box(0.09, 0.03, 0.66), _glow(Color("#7a20d8"), 1.2), Vector3(0, 0, -0.3), hand)
	hand.create_tween().tween_property(hand, "rotation:y", -TAU * 1.5, seconds)
	var beat := node.create_tween().set_loops()
	beat.tween_property(node, "scale", Vector3.ONE * size * 1.15, 0.1)
	beat.tween_property(node, "scale", Vector3.ONE * size, 0.1)


## A fist of steam with a copper band; it looks down.
func _fist(size: float) -> Node3D:
	var node := Node3D.new()
	node.scale = Vector3.ONE * size
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color("#b9dcd4")
	skin.emission_enabled = true
	skin.emission = Color("#5d8f88")
	skin.emission_energy_multiplier = 0.25
	_put(HeroBody._box(1.5, 1.2, 1.3), skin, Vector3(0, 0.75, 0), node)
	for i: int in 4:
		_put(HeroBody._box(0.34, 0.62, 0.5), skin, Vector3((i - 1.5) * 0.39, 0.25, 0.55), node)
		_put(HeroBody._box(0.05, 0.3, 0.05), _glow(EMBER, 1.3), Vector3((i - 1.0) * 0.39, 0.3, 0.8), node).visible = i < 3
	_put(HeroBody._cone(0.55, 0.72, 1.6, 8), skin, Vector3(0, 2.1, 0), node)
	var copper := StandardMaterial3D.new()
	copper.albedo_color = COPPER
	copper.emission_enabled = true
	copper.emission = Color("#4a1e0c")
	_put(HeroBody._cone(0.82, 0.86, 0.4, 10), copper, Vector3(0, 1.75, 0), node)
	return node


func _plain(color: Color, light := 0.3) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.emission_enabled = true
	look.emission = color
	look.emission_energy_multiplier = light
	return look


## Ignik's fire left on the ground: logs, a ball of coal and tall flames.
func _campfire(where: Node3D) -> void:
	for i: int in 6:
		var a := i * TAU / 6.0
		var wood := _put(HeroBody._cone(0.15, 0.13, 1.0, 6), _plain(Color("#6a3a20"), 0.15), Vector3(cos(a) * 0.6, 0.14, sin(a) * 0.6), where)
		wood.rotation = Vector3(0, -a, 1.35)
	var coal := Props.cells(0.55, 2.4)
	coal.position.y = 0.5
	where.add_child(coal)
	_flames(where, 0.6, 0.15, 9, 1.35, 0.4)
	_rising(where, FIRE, 0.5, 10, 0.2)


## A boulder with a face that is not in the mood; it looks along x.
func _boulder(where: Node3D) -> void:
	var node := Node3D.new()
	where.add_child(node)
	_put(HeroBody._ball(0.72, 7), _stone_look(Color("#a39a90")), Vector3(0, 0.7, 0), node)
	for spot: Vector3 in [Vector3(-0.15, 1.3, 0.25), Vector3(-0.4, 1.15, -0.3), Vector3(0.1, 1.33, -0.15)]:
		_put(HeroBody._ball(0.27, 6), _plain(Color("#6f9a34"), 0.15), spot, node).scale = Vector3(1.0, 0.5, 1.0)
	for side: float in [-1.0, 1.0]:
		_put(HeroBody._ball(0.15, 8), _glow(Color("#ffc23c"), 1.5), Vector3(0.58, 0.85, side * 0.27), node)
		var brow := _put(HeroBody._box(0.14, 0.11, 0.38), _stone_look(Color("#6d645e")), Vector3(0.66, 1.03, side * 0.28), node)
		brow.rotation.x = -side * 0.4
	_put(HeroBody._box(0.06, 0.05, 0.28), _plain(Color("#3a322e"), 0.0), Vector3(0.7, 0.55, 0), node)


## A beast made of wind, running along x. The first child carries it all.
func _wolf(where: Node3D) -> void:
	var node := Node3D.new()
	where.add_child(node)
	var skin := _veil(Color("#8ff0dc"), 1.0, 0.9)
	var light := _glow(Color("#d8fff6"), 1.05)
	_put(Shapes.spindle(0.26, 0.15), skin, Vector3(0, 0.05, 0), node).scale = Vector3(1.9, 1.5, 1.5)
	_put(HeroBody._ball(0.27, 6), light, Vector3(0.68, 0.3, 0), node).scale = Vector3(1.1, 0.95, 0.95)
	var nose := _put(HeroBody._cone(0.15, 0.05, 0.42, 5), light, Vector3(1.02, 0.24, 0), node)
	nose.rotation.z = -PI * 0.5
	for side: float in [-1.0, 1.0]:
		_put(HeroBody._cone(0.1, 0.0, 0.34, 4), light, Vector3(0.56, 0.62, side * 0.15), node).rotation.z = 0.35
		_put(HeroBody._ball(0.06, 5), _glow(Color("#00c8a8"), 1.6), Vector3(0.88, 0.38, side * 0.16), node)
		for front: float in [-1.0, 1.0]:
			var leg := Node3D.new()
			leg.name = "leg_%s_%s" % ["f" if front > 0.0 else "b", "l" if side < 0.0 else "r"]
			leg.position = Vector3(front * 0.48, 0.0, side * 0.18)
			node.add_child(leg)
			_put(HeroBody._cone(0.05, 0.11, 0.72, 5), skin, Vector3(0, -0.34, 0), leg)
	var tail := _put(Shapes.spindle(0.2, 0.2), skin, Vector3(-0.95, 0.28, 0), node)
	tail.scale = Vector3(1.1, 1.0, 1.0)
	tail.rotation.z = -0.5
	_ribbon(where, Color("#7df0d8"), 0.9, 0.28)
	_trail(where, TINTS[AIR], 0.0, 0.6, Bits.Kind.SLIVER, 10)


## A claw of water. Open it rises as a warning; shut it holds for a moment and sinks.
func _claw(where: Node3D, seconds: float, shut: bool) -> void:
	var node := Node3D.new()
	node.rotation.y = 0.5
	where.add_child(node)
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color("#3fb4e8")
	skin.emission_enabled = true
	skin.emission = Color("#0e5c94")
	skin.emission_energy_multiplier = 0.7
	skin.roughness = 0.15
	skin.metallic_specular = 0.9
	var foam := _glow(Color("#dff6ff"), 1.0)
	_put(HeroBody._cone(0.75, 0.42, 1.0, 10), skin, Vector3(0, 0.4, 0), node)
	_put(HeroBody._cone(1.0, 0.7, 0.22, 10), foam, Vector3(0, 0.08, 0), node)
	for side: float in [-1.0, 1.0]:  # two hooked fingers that meet at the top
		var finger := Node3D.new()
		finger.position = Vector3(side * 0.3, 0.8, 0)
		node.add_child(finger)
		var spot := Vector2.ZERO
		for i: int in 5:
			var a := (0.75 - i * 0.42) * side
			var next := spot + Vector2(sin(a), cos(a)) * 0.56
			var wide := 0.5 - i * 0.09
			var piece := _put(HeroBody._cone(wide, maxf(0.02, wide - 0.1), 0.68, 8), skin, Vector3(spot.x + next.x, spot.y + next.y, 0) * 0.5, finger)
			piece.rotation.z = -a
			if i in [1, 2, 3]:
				_put(HeroBody._cone(0.1, 0.0, 0.26, 5), foam, Vector3(next.x - side * 0.3, next.y - 0.15, 0), finger).rotation.z = side * 1.3
			spot = next
		finger.rotation.z = -side * (0.05 if shut else 0.5)
		if shut:
			finger.rotation.z = -side * 0.5
			finger.create_tween().tween_property(finger, "rotation:z", side * 0.12, 0.09).set_ease(Tween.EASE_IN)
	var tween := node.create_tween()
	if shut:
		tween.tween_interval(seconds)
		tween.tween_property(node, "scale", Vector3(1.3, 0.05, 1.3), 0.2).set_ease(Tween.EASE_IN)
		tween.tween_callback(node.queue_free)
	else:
		node.scale = Vector3(1.2, 0.05, 1.2)
		tween.tween_property(node, "scale", Vector3.ONE, seconds).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)


## A paper lantern with the wings of a moth; dust flies to it.
func _moth_lamp(where: Node3D, seconds: float) -> void:
	var node := Node3D.new()
	node.position.y = 1.9
	where.add_child(node)
	_put(HeroBody._ball(0.62, 12), _glow(Color("#ffdf9a"), 1.25), Vector3.ZERO, node)
	for i: int in 3:
		var hoop := _put(HeroBody._cone([0.5, 0.64, 0.5][i], [0.5, 0.64, 0.5][i], 0.04, 14), _glow(Color("#e09a48"), 1.0), Vector3(0, 0.32 * (1 - i), 0), node)
		hoop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for up: float in [-1.0, 1.0]:
		_put(HeroBody._cone(0.3, 0.3, 0.16, 10), _plain(COPPER), Vector3(0, up * 0.62, 0), node)
	for side: float in [-1.0, 1.0]:
		var wing := Node3D.new()
		wing.position.x = side * 0.5
		node.add_child(wing)
		for low: int in 2:
			var leaf := _put(HeroBody._ball(0.5, 9), _veil(Color("#fff0b0"), 1.1, 0.85), Vector3(side * (0.62 - low * 0.12), 0.35 - low * 0.62, 0), wing)
			leaf.scale = Vector3(1.35 - low * 0.45, 0.72 - low * 0.17, 0.08)
			leaf.rotation.z = side * (0.5 - low * 1.1)
		var flap := wing.create_tween().set_loops()
		flap.tween_property(wing, "rotation:y", side * 0.55, 0.13)
		flap.tween_property(wing, "rotation:y", -side * 0.35, 0.13)
	node.create_tween().set_loops().tween_property(node, "position:y", 2.15, 0.5)
	for i: int in int(seconds / 0.22):  # everything is drawn to the light
		var tween := where.create_tween()
		tween.tween_interval(i * 0.22)
		tween.tween_callback(func() -> void:
			var far := Vector2.from_angle(i * 2.4) * 4.2
			_streak(where.position + to_3d(far, 0.5), where.position + to_3d(far * 0.25, 1.5), GOLD, 0.1, 0.35))


func _shot_body(shot: BattleSim.Shot) -> Node3D:
	if shot.skill.trick != Skill.Trick.WOLVES:
		return super(shot)
	var node := Node3D.new()
	add_child(node)
	_wolf(node)
	return node


func _move_shot(node: Node3D, shot: BattleSim.Shot, delta: float) -> void:
	if shot.skill.trick != Skill.Trick.WOLVES:
		super(node, shot, delta)
		return
	node.rotation.y = -shot.way.angle()
	node.position.y = 0.72 + absf(sin(shot.age * 11.0 + shot.id)) * 0.3
	node.scale = Vector3.ONE * minf(1.25, 0.5 + shot.age * 5.0)
	var thing := node.get_child(0)
	for leg: Node in thing.get_children():
		if leg.name.begins_with("leg_"):
			(leg as Node3D).rotation.z = sin(shot.age * 22.0 + shot.id + (PI * 0.8 if leg.name.contains("_b_") else 0.0)) * 0.95


func _show_helpers(helpers: Array[BattleSim.Helper], sim: BattleSim, part: float, delta: float) -> void:
	var here: Dictionary[int, bool] = {}
	for helper: BattleSim.Helper in helpers:
		here[helper.id] = true
		var pal := helper.skill.trick == Skill.Trick.PAL
		if not _helpers.has(helper.id):
			var made := Node3D.new()
			made.position = to_3d(helper.at)
			add_child(made)
			if pal:
				_boulder(made)
			else:
				_campfire(made)
			_rubble(to_3d(helper.at, 0.2), 8, 4.0, 0.4, 0.2)
			_helpers[helper.id] = made
			made.scale = Vector3.ONE * 0.2
		var node := _helpers[helper.id]
		node.position = to_3d(helper.before.lerp(helper.at, part))
		node.scale = node.scale.lerp(Vector3.ONE * clampf(helper.left * 3.0, 0.3, 1.0), 1.0 - exp(-12.0 * delta))
		if not pal:
			continue
		var moving := helper.at - helper.before
		var foe := sim.nearest_seen(sim.fighters[helper.by])
		var look := moving if moving.length() > 0.01 else (foe.at - helper.at if foe else Vector2.RIGHT)
		node.rotation.y = lerp_angle(node.rotation.y, -look.angle(), 1.0 - exp(-12.0 * delta))
		var ball := node.get_child(0) as Node3D
		if helper.jump > 0.0:  # one somersault on the way
			var on := 1.0 - helper.jump / BattleSim.PAL_JUMP
			node.position.y = 10.0 * on * (1.0 - on)
			ball.rotation.z = -TAU * on
			ball.position = Vector3(0, 0.7, 0) - Vector3(0, 0.7, 0).rotated(Vector3.BACK, ball.rotation.z)
		else:
			ball.rotation.z = 0.0
			ball.position = Vector3.ZERO
			node.position.y = absf(sin(_hop * 11.0)) * 0.28 if moving.length() > 0.01 else 0.0
	_hop += delta
	for id: int in _helpers.keys():
		if not here.has(id):
			_helpers[id].queue_free()
			_helpers.erase(id)


func _helper_gone(at: Vector2, skill: Skill) -> void:
	if skill.trick == Skill.Trick.PAL:
		_rubble(to_3d(at, 0.5), 16, 5.0, 0.6, 0.24)
		_puff(to_3d(at, 0.4), DUST, 0.9)
	else:
		_chunks(to_3d(at, 0.5), Color("#4a3a44"), 14, 2.5, 0.9, 0.4, Vector3.UP, Bits.Kind.SMOKE)


## A bent piece of burnt wood between two points.
func _wood(from: Vector3, to: Vector3, low: float, high: float, look: Material, where: Node3D) -> void:
	var piece := _put(HeroBody._cone(low, high, from.distance_to(to) * 1.08, 5), look, (from + to) * 0.5, where)
	var up := (to - from).normalized()
	var side := up.cross(Vector3(0.1, 0.2, 1.0)).normalized()
	piece.basis = Basis(side, up, side.cross(up))


## Two burning antlers that came out of the ground, as on the card of Ashorn.
func _antlers(where: Node3D, size: float) -> void:
	var node := Node3D.new()
	node.scale = Vector3(0.68, 1.35, 0.8) * size
	where.add_child(node)
	var bark := _plain(Color("#4a3028"), 0.2)
	var hot := _glow(EMBER, 1.3)
	for side: float in [-1.0, 1.0]:
		var spots: Array[Vector3] = [Vector3(side * 0.12, -0.2, 0), Vector3(side * 0.5, 0.75, 0), Vector3(side * 0.85, 1.5, 0), Vector3(side * 0.6, 2.35, 0)]
		for i: int in 2:
			_wood(spots[i], spots[i + 1], 0.2 - i * 0.05, 0.15 - i * 0.04, bark, node)
		_wood(spots[2], spots[3], 0.11, 0.0, hot, node)
		for twig: Array in [[spots[1], Vector3(side * 0.95, 1.1, 0.25)], [spots[1], Vector3(side * 0.15, 1.5, 0.1)], [spots[2], Vector3(side * 1.3, 2.1, 0)]]:
			var middle := ((twig[0] as Vector3) + (twig[1] as Vector3)) * 0.5
			_wood(twig[0], middle, 0.11, 0.08, bark, node)
			_wood(middle, twig[1], 0.085, 0.0, hot, node)
	var scar := _ground_mark(0.95, 5, Color("#9a48ff"))
	scar.position.y = 0.03
	where.add_child(scar)
	_rising(where, FIRE, 0.4, 5, 0.14)


## A dead tree with embers in the trunk, bent towards x.
func _dead_tree(where: Node3D, tall: float) -> void:
	var bark := _plain(Color("#3a2830"), 0.25)
	var hot := _glow(EMBER, 1.3)
	var spots: Array[Vector3] = [Vector3(0, -0.2, 0), Vector3(-0.15, tall * 0.4, 0), Vector3(0.35, tall * 0.75, 0), Vector3(1.1, tall, 0)]
	for i: int in 3:
		_wood(spots[i], spots[i + 1], 0.36 - i * 0.1, 0.27 - i * 0.1, bark, where)
	for side: float in [-1.0, 1.0]:
		var bough := Vector3(0.5, tall * 0.85, side * 0.95)
		_wood(spots[1], bough, 0.17, 0.09, bark, where)
		_wood(bough, bough + Vector3(0.5, 0.35, side * 0.1), 0.09, 0.0, hot, where)
		_wood(bough, bough + Vector3(0.0, 0.7, side * 0.35), 0.09, 0.0, hot, where)
		_wood(spots[2], spots[2] + Vector3(-0.1, 0.9, side * 0.5), 0.12, 0.0, hot, where)
	for i: int in 2:
		var seam := _put(Shapes.spindle(0.13, 0.0), hot, Vector3(0.24 - i * 0.05, tall * (0.2 + i * 0.25), 0.1), where)
		seam.rotation.z = 1.4


## The burnt forest: grows around the circle, closes in with it, and falls to ashes after the blow.
func _forest(zone: BattleSim.Zone) -> void:
	var grove := Node3D.new()
	grove.position = to_3d(zone.at)
	add_child(grove)
	var count := 11
	var trees: Array[Node3D] = []
	for i: int in count:
		var a := i * TAU / count + 0.2
		var turn := Node3D.new()
		turn.rotation.y = -a + PI  # they all bend to the middle
		grove.add_child(turn)
		var near := sin(a) > 0.4  # lower in front, so the fight can be seen
		_dead_tree(turn, (1.9 if near else 3.3) + _dice.randf() * 0.5)
		trees.append(turn)
	_rising(grove, FIRE, zone.wide * 0.7, 22, 0.16)
	var tween := grove.create_tween()
	tween.tween_method(func(age: float) -> void:
		var shut := clampf((age - BattleSim.FOREST_SHUTS) / (zone.total - BattleSim.FOREST_SHUTS), 0.0, 1.0)
		var far := zone.wide * lerpf(1.0, BattleSim.FOREST_END, shut)
		for i: int in count:
			var a := i * TAU / count + 0.2
			var up := clampf((age - i * 0.03) / 0.3, 0.0, 1.0)
			trees[i].position = Vector3(cos(a) * far, -4.2 * pow(1.0 - up, 2.0), sin(a) * far), 0.0, zone.total, zone.total)
	tween.tween_property(grove, "scale", Vector3(0.75, 1.0, 0.75), 0.1)
	tween.tween_interval(0.25)
	tween.tween_property(grove, "position:y", -4.5, 0.5).set_ease(Tween.EASE_IN)
	tween.tween_callback(grove.queue_free)


# --- unique cards

func _blast(skill: Skill, at: Vector2, radius: float, inner := 0.0) -> float:
	var spot := to_3d(at, 0.1)
	match skill.trick:
		Skill.Trick.FURROW:
			_roots(spot, radius)
			_chunks(spot + Vector3.UP * 0.2, MUD, 9, 6.0, 0.6, 0.2)
			_bits(WATER, spot + Vector3.UP * 0.3, 7, 6.0, 0.6, 0.11)
			return 0.18
		Skill.Trick.SWAP:
			_ring(spot + Vector3.UP * 0.2, Color("#ffe8b0"), radius * 1.1, 0.3)
			_bits(LIGHT, spot + Vector3.UP * 0.5, 10, 6.0, 0.6, 0.2)
			return 0.3
		Skill.Trick.WATCH:
			_ring(spot + Vector3.UP * 0.2, Color("#ffd768"), radius * 1.1, 0.3)
			_wall(spot, Elements.COLORS[DARK], 0.4, radius, 1.2, 0.35, 0.4)
			_flare(spot + Vector3.UP, Color("#c070ff"), 2.4, 0.35, 8)
			for i: int in 9:  # its insides fly apart
				var wheel := _put(HeroBody._cone(0.2, 0.2, 0.07, 7), _glow(Color("#ffc84a") if i % 2 else Color("#d89030"), 1.1), spot)
				var way := to_3d(Vector2.from_angle(i * TAU / 9.0 + _dice.randf() * 0.4) * radius)
				var tween := create_tween()
				tween.tween_method(func(part: float) -> void:
					wheel.position = spot + way * part + Vector3.UP * (3.6 * part * (1.0 - part) + 0.1)
					wheel.rotation = Vector3(part * 9.0, part * 5.0, 0)
					wheel.scale = Vector3.ONE * minf(1.0, 3.0 * (1.0 - part) + 0.02), 0.0, 1.0, 0.6)
				tween.tween_callback(wheel.queue_free)
			_bits(DARK, spot + Vector3.UP * 0.4, 16, 6.0, 0.5, 0.25)
			return 0.3
		Skill.Trick.PINCH:
			var hold := Node3D.new()
			hold.position = to_3d(at)
			add_child(hold)
			_claw(hold, 0.6, true)
			var gone := hold.create_tween()
			gone.tween_interval(1.0)
			gone.tween_callback(hold.queue_free)
			_ring(spot + Vector3.UP * 0.2, Elements.COLORS[WATER], radius * 1.1, 0.3)
			_wall(spot, Elements.COLORS[WATER], 0.5, radius, 0.9, 0.35, 0.5)
			_bits(WATER, spot + Vector3.UP * 1.6, 30, 6.0, 0.7, 0.14)
			return 0.3
		Skill.Trick.ANTLERS:
			_burst_of_flames(spot, radius * 0.6, 5, 1.3)
			_rubble(spot, 10, 6.0, 0.6, 0.22)
			_bits(DARK, spot, 8, 5.0, 0.6, 0.25)
			_crack(at, radius, Color("#9a48ff"))
			return 0.3
		Skill.Trick.FOREST:
			_wall(spot, EMBER, radius * 1.3, 0.5, 2.4, 0.3, 0.5)
			_ring(spot + Vector3.UP * 0.2, Color("#9a48ff"), radius * 1.4, 0.4)
			_burst_of_flames(spot, radius, 18, 2.6)
			_bits(FIRE, spot, 40, 11.0, 1.0, 0.28)
			_bits(DARK, spot, 22, 8.0, 1.0, 0.4)
			_flash_at(spot + Vector3.UP * 2.0, EMBER, 9.0)
			_crack(at, radius, EMBER)
			return 1.0
		Skill.Trick.LURE:
			_flare(spot + Vector3.UP * 1.9, GOLD, 2.8, 0.45, 8)
			_wall(spot, GOLD, 0.4, radius, 1.6, 0.4, 0.5)
			_ring(spot + Vector3.UP * 0.2, Color.WHITE, radius * 1.1, 0.3)
			_bits(LIGHT, spot + Vector3.UP * 1.5, 34, 8.0, 0.8, 0.2)
			_flash_at(spot + Vector3.UP * 2.0, GOLD, 8.0)
			return 0.35
		Skill.Trick.PAL:
			_rubble(spot, 16, 6.0, 0.6, 0.24)
			_puff(spot + Vector3.UP * 0.2, DUST, 1.1)
			_ring(spot + Vector3.UP * 0.2, Elements.COLORS[EARTH], radius * 1.1, 0.28)
			_crack(at, radius * 0.8, Elements.COLORS[EARTH])
			return 0.3
		Skill.Trick.BILL:
			_bolt(spot + Vector3(_dice.randf_range(-2, 2), 12.0, -3.0), spot, 0.95, 0.32, 0.9)
			_flash_at(spot + Vector3.UP * 2.5, BOLT, 9.0)
			_flare(spot + Vector3.UP * 0.6, Color("#fff4c8"), 2.6, 0.3, 8)
			_ring(spot + Vector3.UP * 0.15, EMBER, radius, 0.25)
			for i: int in 5:  # it runs along the ground
				var way := Vector2.from_angle(i * TAU / 5.0 + _dice.randf())
				_bolt(spot, to_3d(at + way * radius * 0.9, 0.15), 0.3, 0.28, 0.3)
			_bits(FIRE, spot, 10, 7.0, 0.5, 0.18)
			_crack(at, radius * 0.6, EMBER)
			return 0.4
		Skill.Trick.CLOUD:
			_wall(spot, STEAM, 0.6, radius, 1.8, 0.45, 0.5)
			_ring(spot + Vector3.UP * 0.3, Color.WHITE, radius * 1.1, 0.3)
			_chunks(spot + Vector3.UP * 0.6, STEAM, 34, 6.5, 0.9, 0.5, Vector3.ZERO, Bits.Kind.SMOKE)
			_bits(FIRE, spot + Vector3.UP * 0.4, 10, 5.0, 0.4, 0.16)
			return 0.25
		Skill.Trick.FISTS:
			_ring(spot + Vector3.UP * 0.2, STEAM, radius * 1.15, 0.3)
			_wall(spot, STEAM, 0.8, radius * 1.1, 1.5, 0.4, 0.45)
			_chunks(spot + Vector3.UP * 0.4, STEAM, 24, 7.0, 0.8, 0.45, Vector3.ZERO, Bits.Kind.SMOKE)
			_bits(WATER, spot + Vector3.UP * 0.3, 18, 8.0, 0.6, 0.15)
			_rubble(spot, 14, 8.0, 0.7, 0.28)
			_crack(at, radius * 0.8, EMBER)
			_flash_at(spot + Vector3.UP * 2.0, EMBER, 6.0)
			return 0.6
	return super(skill, at, radius, inner)


func _falling(at: Vector2, skill: Skill, seconds: float) -> void:
	if skill.trick == Skill.Trick.BILL:  # only a small cloud gathers; the bolt is quicker than the eye
		var cloud := Node3D.new()
		cloud.position = to_3d(at, 0.4)
		add_child(cloud)
		_rising(cloud, AIR, skill.radius * 0.5, 8, 0.12)
		var tween := cloud.create_tween()
		tween.tween_interval(seconds)
		tween.tween_callback(cloud.queue_free)
		return
	if skill.trick != Skill.Trick.FISTS:
		super(at, skill, seconds)
		return
	var fist := _fist(0.95)
	fist.position = to_3d(at, 15.0)
	fist.rotation.y = _dice.randf_range(-0.7, 0.7)
	add_child(fist)
	_steam(fist, 0.8, 16, 0.5, 2.0)
	var tween := fist.create_tween()
	tween.tween_property(fist, "position:y", 0.0, seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	tween.tween_interval(0.12)
	tween.tween_property(fist, "scale", Vector3(1.5, 0.05, 1.5), 0.3).set_ease(Tween.EASE_IN)
	tween.tween_callback(fist.queue_free)


func _beam(path: PackedVector2Array, skill: Skill) -> void:
	if skill.trick != Skill.Trick.EXPRESS:
		super(path, skill)
		return
	for i: int in path.size() - 1:
		_bolt(to_3d(path[i], 1.0), to_3d(path[i + 1], 1.0), 0.55 + i * 0.18, 0.42)
		_flare(to_3d(path[i + 1], 1.0), BOLT, 1.7 + i * 0.5, 0.35, 8)
		_bits(FIRE, to_3d(path[i + 1], 0.9), 10, 6.0, 0.45, 0.16)
	_flash_at(to_3d(path[-1], 2.0), BOLT, 7.0)


func _pool_body(pool: BattleSim.Pool, mine: bool) -> Node3D:
	if pool.skill.trick == Skill.Trick.FURROW:
		return _mud(pool, mine)
	if pool.skill.trick not in [Skill.Trick.CLOUD, Skill.Trick.FISTS]:
		return super(pool, mine)
	var node := Node3D.new()
	add_child(node)
	var cloud := pool.skill.trick == Skill.Trick.CLOUD
	if cloud:
		var edge := _mark(pool.radius, STEAM if mine else ENEMY, 0)
		(edge.material_override as ShaderMaterial).set_shader_parameter("body", 0.35)
		node.add_child(edge)
	else:
		node.add_child(_ground_mark(pool.radius / 0.9, 2, Color(EMBER, 0.8) if mine else ENEMY))
	# of the cloud there is more at the edge: whoever stands inside has to be seen by the player
	var steam := _steam(node, pool.radius * (0.9 if cloud else 0.7), 80 if cloud else 12, 1.05 if cloud else 0.4, 0.6)
	if cloud:
		steam.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
		steam.emission_ring_axis = Vector3.UP
		steam.emission_ring_radius = pool.radius * 0.95
		steam.emission_ring_inner_radius = pool.radius * 0.45
		steam.emission_ring_height = 0.6
		steam.position.y = 0.4
	else:
		_rising(node, WATER, pool.radius * 0.8, 8, 0.1)
	return node


# --- passives

func _show_parcels(parcels: Array[BattleSim.Parcel], time: float) -> void:
	var here: Dictionary[int, bool] = {}
	for parcel: BattleSim.Parcel in parcels:
		here[parcel.id] = true
		if not _parcels.has(parcel.id):
			_parcels[parcel.id] = parcel_body()
			add_child(_parcels[parcel.id])
			_parcels[parcel.id].position = to_3d(parcel.at, 0.3)
			_puff(to_3d(parcel.at), DUST, 0.5)
		var node := _parcels[parcel.id]
		node.rotation.y = sin(time * 3.0 + parcel.id) * 0.2 + 0.5
		node.scale = Vector3.ONE * minf(1.0, parcel.left * 2.0) * (1.0 + 0.04 * sin(time * 9.0))
		if int(time * 60.0) % 24 == parcel.id % 24:
			var way := to_3d(Vector2.from_angle(_dice.randf() * TAU) * 0.75, _dice.randf_range(0.1, 0.5))
			_bolt(node.position, node.position + way, 0.16, 0.2, 0.2)
	for id: int in _parcels.keys():
		if not here.has(id):
			_parcels[id].queue_free()
			_parcels.erase(id)


static func parcel_body() -> Node3D:
	var node := Node3D.new()
	var paper := StandardMaterial3D.new()
	paper.albedo_color = Color("#d8a868")
	paper.emission_enabled = true
	paper.emission = Color("#6a3c10")
	paper.emission_energy_multiplier = 0.6
	var string := StandardMaterial3D.new()
	string.albedo_color = Color("#6a4020")
	for one: Array in [[Vector3(0.62, 0.48, 0.62), paper], [Vector3(0.65, 0.51, 0.09), string], [Vector3(0.09, 0.51, 0.65), string]]:
		var part := MeshInstance3D.new()
		part.mesh = HeroBody._box(one[0].x, one[0].y, one[0].z)
		part.material_override = one[1]
		node.add_child(part)
	for side: float in [-1.0, 1.0]:
		var bow := MeshInstance3D.new()
		bow.mesh = HeroBody._ball(0.12, 6)
		bow.material_override = string
		bow.position = Vector3(side * 0.12, 0.3, 0)
		bow.scale = Vector3(1.0, 0.5, 0.7)
		node.add_child(bow)
	return node


## Something that is beside a fighter for as long as `on`.
func _keep_beside(what: String, f: BattleSim.Fighter, body: HeroBody, on: bool, make: Callable) -> void:
	var key := "%s:%d" % [what, f.id]
	if on and not _beside.has(key):
		_beside[key] = make.call()
	if _beside.has(key):
		var node := _beside[key]
		node.visible = on and body.visible and f.alive()
		node.position = Vector3(body.position.x, 0.0, body.position.z)


func _show_passives(f: BattleSim.Fighter, body: HeroBody, oil: bool, rock: bool) -> void:
	# burning is shown when it matters: an Ignik is here and his sparks hurt more
	_keep_beside("burn", f, body, oil and f.burn > 0.0, func() -> Node3D:
		var node := Node3D.new()
		add_child(node)
		_rising(node, FIRE, 0.5, 12, 0.22)
		node.get_child(0).set("position", Vector3.UP * 0.9)
		return node)
	_keep_beside("rock", f, body, rock, func() -> Node3D:
		var node := Node3D.new()
		add_child(node)
		for i: int in 6:
			var a := i * TAU / 6.0
			var piece := _put(HeroBody._cone(0.17, 0.05, 0.34, 5), _stone_look(Color("#b09a84")), Vector3(cos(a) * 1.05, 0.25 + 0.12 * (i % 2), sin(a) * 1.05), node)
			piece.rotation = Vector3(0.3, a, 0.4)
		var ring := _ground_mark(1.25, 5, Color(GOLD, 0.0))
		ring.position.y = 0.05
		node.add_child(ring)
		return node)
	if _beside.has("rock:%d" % f.id):
		_beside["rock:%d" % f.id].rotation.y += 0.012


func _boiled(body: HeroBody) -> void:
	var at := body.position
	_wall(at, STEAM, 0.5, 3.0, 2.6, 0.5, 0.5)
	_ring(at + Vector3.UP * 0.2, EMBER, 3.0, 0.4)
	_chunks(at + Vector3.UP, STEAM, 46, 7.0, 1.0, 0.55, Vector3.UP, Bits.Kind.SMOKE)
	_rubble(at, 12, 7.0, 0.7, 0.24)
	_flash_at(at + Vector3.UP * 2.0, EMBER, 9.0)


func _cooled(body: HeroBody) -> void:
	_chunks(body.position + Vector3.UP * 1.4, STEAM, 40, 3.5, 1.2, 0.55, Vector3.UP, Bits.Kind.SMOKE)


func _rose(body: HeroBody) -> void:
	var at := body.position
	_pillar(at, EMBER, 1.1, 7.0, 0.9)
	_burst_of_flames(at, 1.3, 16, 2.2)
	_ring(at + Vector3.UP * 0.2, Color("#b070ff"), 2.6, 0.5)
	_bits(FIRE, at + Vector3.UP, 40, 7.0, 1.1, 0.26, Vector3.UP)
	_flash_at(at + Vector3.UP * 2.0, EMBER, 10.0)


# --- Rootusk

## A puddle of mud in the furrow, with clods at its edge.
func _mud(pool: BattleSim.Pool, mine: bool) -> Node3D:
	var node := Node3D.new()
	add_child(node)
	var wet := StandardMaterial3D.new()
	wet.albedo_color = Color("#4a3022")
	wet.roughness = 0.25
	wet.metallic_specular = 0.8
	_put(HeroBody._cone(pool.radius * 0.95, pool.radius * 0.95, 0.03, 9), wet, Vector3.ZERO, node).rotation.y = pool.id
	node.add_child(_mark(pool.radius, Color("#4ff0dc") if mine else ENEMY, 0))
	((node.get_child(1) as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("body", 0.0)
	((node.get_child(1) as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("strength", 0.35)
	for i: int in 6:
		var a := i * TAU / 6.0 + pool.id
		_put(HeroBody._ball(_dice.randf_range(0.14, 0.26), 5), _plain(MUD, 0.12), Vector3(cos(a), 0.05, sin(a)) * pool.radius * 0.9, node).scale.y = 0.6
	return node


## Bent roots shoot out of the ground, stay for a moment and sink.
func _roots(spot: Vector3, size: float, seconds := 0.8, count := 5) -> Node3D:
	var node := Node3D.new()
	node.position = spot - Vector3.UP * 0.1
	node.rotation.y = _dice.randf() * TAU
	add_child(node)
	var bark := _plain(ROOT, 0.25)
	var tip := _plain(Color("#f0dcae"), 0.5)
	for i: int in count:
		var a := i * TAU / count
		var out := Vector3(cos(a), 0, sin(a))
		var tall := _dice.randf_range(1.0, 1.7)
		var spots: Array[Vector3] = [out * size * 0.62, out * size * 0.72 + Vector3.UP * tall * 0.5, out * size * 0.42 + Vector3.UP * tall * 0.9, out * size * 0.1 + Vector3.UP * tall * 1.05]
		_wood(spots[0], spots[1], 0.17, 0.12, bark, node)
		_wood(spots[1], spots[2], 0.12, 0.08, bark, node)
		_wood(spots[2], spots[3], 0.08, 0.0, tip, node)
	node.scale = Vector3(1.0, 0.05, 1.0)
	var tween := node.create_tween()
	tween.tween_property(node, "scale", Vector3.ONE, 0.12).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_interval(seconds)
	tween.tween_property(node, "scale", Vector3(1.0, 0.02, 1.0), 0.25).set_ease(Tween.EASE_IN)
	tween.tween_callback(node.queue_free)
	return node


## Roots around the legs of somebody caught.
func _hold(body: HeroBody, seconds: float) -> void:
	_roots(Vector3(body.position.x, 0.1, body.position.z), 1.0, seconds, 7)
	_ring(body.position + Vector3.UP * 0.2, Color("#4ff0dc"), 1.5, 0.3)


## Two waves of mud fly from under the tusks.
func _plough(body: Node3D, way: Vector2, run: float) -> void:
	var side := to_3d(way.orthogonal())
	for turn: float in [-1.0, 1.0]:
		_ribbon(body, MUD, 0.8, 0.3, run, side * turn * 0.6 + Vector3.UP * 0.4)
	_trail(body, MUD, run + 0.05, 1.1, Bits.Kind.STONE, 26)
	_trail(body, TINTS[WATER], run + 0.05, 1.0, Bits.Kind.DROP, 22)
	_rubble(body.position + Vector3.UP * 0.2, 8, 5.0, 0.5, 0.2, to_3d(-way))


## The faster he is, the more mud flies from under his feet.
func _show_run(f: BattleSim.Fighter, body: HeroBody) -> void:
	if not f.has(Passives.Kind.RUNNING):
		return
	var key := "run:%d" % f.id
	if not _beside.has(key):
		var node := Node3D.new()
		add_child(node)
		var drops := _particles(MUD, 22, 0.16, Bits.Kind.STONE)
		drops.one_shot = false
		drops.lifetime = 0.5
		drops.direction = Vector3(-1, 1.2, 0)
		drops.spread = 35.0
		drops.initial_velocity_min = 3.0
		drops.initial_velocity_max = 5.5
		drops.gravity = Vector3(0, -14, 0)
		node.add_child(drops)
		for side: float in [-1.0, 1.0]:  # steam of water at the tusks when the blow is ready
			var glint := _put(Shapes.moon(0.7), _veil(Color("#4ff0dc"), 1.2, 0.85), Vector3(0.25, 0.55 + side * 0.12, 0), node)
			glint.scale = Vector3.ONE * (1.5 + side * 0.15)
		_beside[key] = node
	var node := _beside[key]
	node.visible = body.visible and f.alive()
	node.position = body.position
	node.rotation.y = body.rotation.y
	(node.get_child(0) as CPUParticles3D).emitting = f.run > 0.35 and node.visible
	for i: int in [1, 2]:
		(node.get_child(i) as Node3D).visible = f.run > 0.95


func _rammed(o: BattleSim.Fighter, by: HeroBody) -> void:
	var spot := to_3d(o.at, 0.9)
	_flare(spot, Color("#9cfff0"), 2.0, 0.28, 8)
	_rubble(to_3d(o.at, 0.3), 12, 7.0, 0.5, 0.22, (spot - by.position).normalized())
	_bits(WATER, spot, 12, 7.0, 0.5, 0.12)


# --- Umbrelle

## Her shadow lies on the ground with its hands on its hips, looks where it likes, and has eyes.
static func shade_body() -> Node3D:
	var node := Node3D.new()
	var ink := StandardMaterial3D.new()
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.albedo_color = Color("#160a2e")
	var figure := Node3D.new()
	node.add_child(figure)
	# flat on the ground, the head away from the camera; lengths in meters
	var flat := 0.03
	for part: Array in [[Vector2(0, -0.55), 0.55, 0.75], [Vector2(0, -1.45), 0.34, 0.34]]:  # coat and head
		figure.add_child(Props._node(HeroBody._cone(1.0, 1.0, flat, 14), ink, _flat(part[0]), Vector3.ZERO, Vector3(part[1], 1, part[2])))
	figure.add_child(Props._node(HeroBody._cone(0.95, 0.95, flat, 8), ink, _flat(Vector2(0.45, -1.95), -0.005), Vector3(0, -0.35, 0), Vector3(1.0, 1.0, 0.55)))
	for side: float in [-1.0, 1.0]:
		for bone: Array in [[Vector2(0.35, -1.0), Vector2(0.85, -0.7)], [Vector2(0.85, -0.7), Vector2(0.4, -0.42)], [Vector2(0.2, 0.0), Vector2(0.24, 0.62)], [Vector2(0.28, -1.5), Vector2(0.78, -1.38)]]:
			var from: Vector2 = bone[0] * Vector2(side, 1)
			var to: Vector2 = bone[1] * Vector2(side, 1)
			figure.add_child(Props._node(HeroBody._box(from.distance_to(to) + 0.12, flat, 0.17), ink, _flat((from + to) * 0.5), Vector3(0, -(to - from).angle(), 0)))
		figure.add_child(Props._node(HeroBody._ball(0.085, 8), Props.glow(Color("#b55cff"), 1.9), _flat(Vector2(side * 0.14, -1.5), 0.03), Vector3.ZERO, Vector3(1.0, 0.4, 0.75)))
	return node


static func _flat(spot: Vector2, up := 0.0) -> Vector3:
	return Vector3(spot.x, up, spot.y)


func _show_shade(f: BattleSim.Fighter, body: HeroBody, delta: float) -> void:
	if not f.has(Passives.Kind.SHADE):
		return
	if not _shades.has(f.id):
		_shades[f.id] = shade_body()
		add_child(_shades[f.id])
		_shades[f.id].add_child(_ground_mark(0.9, 4, Color(NIGHT, 0.5)))
		_shades[f.id].position = to_3d(f.shade, 0.05)
	var node := _shades[f.id]
	node.visible = f.alive() and body.visible
	if float(node.get_meta("busy", 0.0)) > 0.0:  # strikes first, then goes
		node.set_meta("busy", float(node.get_meta("busy")) - delta)
	else:
		node.position = node.position.lerp(to_3d(f.shade, 0.05), 1.0 - exp(-11.0 * delta))
	var figure := node.get_child(0) as Node3D
	figure.rotation.y = lerp_angle(figure.rotation.y, 0.35 * sin(_hop * 1.3), 1.0 - exp(-6.0 * delta))
	figure.scale = figure.scale.lerp(Vector3.ONE, 1.0 - exp(-8.0 * delta))


func _shade_strikes(event: Dictionary) -> void:
	var node: Node3D = _shades.get(event["who"])
	var at: Vector2 = event["at"]
	var skill: Skill = event["skill"]
	if node:
		node.position = to_3d(at, 0.05)
		node.set_meta("busy", 0.3)
		(node.get_child(0) as Node3D).scale = Vector3(1.45, 1.0, 1.45)
	_ring(to_3d(at, 0.2), NIGHT, 1.7, 0.3)
	_bits(DARK, to_3d(at, 0.5), 9, 4.0, 0.5, 0.2)
	if skill.kind == Skill.Kind.SLASH:
		_slash(at, skill, event["way"])


## In battle_view.gd.
func _slash(_from: Vector2, _skill: Skill, _way: Vector2) -> void:
	pass


## Light where she comes out, darkness where she was; two trails cross between them.
func _swapped(from: Vector2, to: Vector2) -> void:
	_pillar(to_3d(to), GOLD, 0.8, 6.0, 0.4)
	_flare(to_3d(to, 1.0), Color("#ffe9b0"), 2.4, 0.35, 8)
	_puff(to_3d(from), Color("#22093f"), 1.5)
	_bits(DARK, to_3d(from, 0.6), 18, 7.0, 0.7, 0.28)
	var aside := (to - from).orthogonal().normalized() * minf(1.6, from.distance_to(to) * 0.25)
	for turn: float in [-1.0, 1.0]:
		var last := from
		for i: int in range(1, 8):
			var part := i / 7.0
			var next := from.lerp(to, part) + aside * turn * sin(part * PI)
			_streak(to_3d(last, 0.9), to_3d(next, 0.9), GOLD if turn > 0.0 else NIGHT, 0.3, 0.45)
			last = next


## The circle is a great umbrella seen from above: eight thin ribs on the ground, half of them day, half night.
func _sky_umbrella(zone: BattleSim.Zone) -> void:
	var node := Node3D.new()
	node.position = to_3d(zone.at, 0.09)
	node.rotation.y = -zone.half.angle()
	add_child(node)
	var r := zone.radius
	for i: int in 8:
		var a := (i + 0.5) * TAU / 8.0
		var color := Color("#ffc860") if cos(a) > 0.0 else Color("#9a5cf5")
		var rib := _put(HeroBody._box(r, 0.02, 0.07), _veil(color, 1.1, 0.75), Vector3(cos(a), 0, sin(a)) * r * 0.5, node)
		rib.rotation.y = -a
		_put(HeroBody._ball(0.13, 6), _glow(color, 1.2), Vector3(cos(a), 0, sin(a)) * r, node)
	node.scale = Vector3(0.05, 1.0, 0.05)
	var tween := node.create_tween()
	tween.tween_property(node, "scale", Vector3.ONE, 0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_interval(maxf(0.1, zone.skill.delay + zone.skill.gap - 0.3))
	tween.tween_property(node, "scale", Vector3(0.05, 1.0, 0.05), 0.25).set_ease(Tween.EASE_IN)
	tween.tween_callback(node.queue_free)


## Darkness bursts where Umbrelle stood a moment ago.
func _night_falls(at: Vector2, radius: float) -> float:
	var spot := to_3d(at)
	_ring(spot + Vector3.UP * 0.15, NIGHT, radius * 1.1, 0.35)
	_puff(spot, Color("#22093f"), radius * 0.9)
	_bits(DARK, spot + Vector3.UP * 0.4, 20, 7.0, 0.7, 0.3)
	for i: int in 6:
		var out := to_3d(Vector2.from_angle(i * TAU / 6.0))
		_streak(spot + out * 0.3, spot + out * radius * 0.9 + Vector3.UP * 1.3, NIGHT, 0.35, 0.3)
	return 0.3


## Sun or lightning on one half of the circle.
func _half_blast(at: Vector2, radius: float, half: Vector2, night: bool) -> float:
	var color := NIGHT if night else GOLD
	var along := half.orthogonal()
	for i: int in 7:  # a curtain of light on the line
		var spot := to_3d(at + along * radius * (i / 3.0 - 1.0), 0.05)
		_streak(spot, spot + Vector3.UP * (2.6 - absf(i - 3) * 0.4), color, 0.4, 0.3)
	for i: int in 7:
		var far := radius * (0.35 + 0.5 * (i % 3) / 2.0)
		var spot := at + half.rotated((i / 6.0 - 0.5) * 2.5) * far
		if night:
			if i % 2 == 0:
				_bolt(to_3d(spot, 7.0) + Vector3(_dice.randf_range(-1, 1), 0, -1), to_3d(spot), 0.6, 0.32, 0.7, Color("#a050ff"))
			_bits(DARK, to_3d(spot, 0.3), 7, 6.0, 0.7, 0.3)
		else:
			_pillar(to_3d(spot), GOLD, 0.45, 5.0, 0.35)
			_bits(LIGHT, to_3d(spot, 0.4), 6, 6.0, 0.6, 0.2)
		_ring(to_3d(spot, 0.15), color, 1.3, 0.3)
	_flash_at(to_3d(at + half * radius * 0.5, 2.5), color, 10.0)
	return 0.75
