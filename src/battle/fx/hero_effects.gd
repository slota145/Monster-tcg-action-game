class_name HeroEffects
extends SkillEffects
## What belongs to one hero only: passives (passives.gd) and unique cards. BattleView shows them.

const STEAM := Color("#d8f0ea")
const EMBER := Color("#ff8a2c")
const BOLT := Color("#ffe27a")
const COPPER := Color("#b8683c")

## Small things that stay beside somebody: "what:fighter" -> node
var _beside: Dictionary[String, Node3D] = {}
var _parcels: Dictionary[int, Node3D] = {}


# --- pieces

## Lightning: a broken line, white inside, always turned to the camera.
func _bolt(from: Vector3, to: Vector3, wide := 0.5, seconds := 0.35, wild := 0.45) -> void:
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
		var look := _veil(BOLT if layer == 0 else Color.WHITE, 1.2, 0.85 if layer == 0 else 1.0)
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


# --- unique cards

func _blast(skill: Skill, at: Vector2, radius: float, inner := 0.0) -> float:
	var spot := to_3d(at, 0.1)
	match skill.trick:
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
