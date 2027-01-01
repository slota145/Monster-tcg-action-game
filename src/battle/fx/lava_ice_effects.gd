class_name LavaIceEffects
extends HeroEffects
## What belongs to Basalda (lava) and Rimvald (ice): their passives and unique cards. BattleView shows them.

const LAVA := Color("#ff6a1a")
const CRUST := Color("#2c2830")
const ICE := Color("#5ec4f0")
const FROST := Color("#dff6ff")


## A crystal standing on its root: `way` is where the tip points.
func _crystal(where: Node3D, at: Vector3, way: Vector3, tall: float, fat: float, alpha := 1.0) -> MeshInstance3D:
	var look: StandardMaterial3D = _glow(ICE, 1.0) if alpha >= 1.0 else _veil(ICE, 1.1, alpha)
	var piece := _put(HeroBody._cone(fat, 0.0, tall, 5), look, at + way.normalized() * tall * 0.4, where)
	var up := way.normalized()
	var side := up.cross(Vector3(0.1, 0.2, 1.0)).normalized()
	piece.basis = Basis(side, up, side.cross(up))
	_put(HeroBody._cone(fat * 0.45, 0.0, tall * 0.95, 4), _glow(FROST, 1.1), Vector3(fat * 0.25, tall * 0.02, fat * 0.45), piece)
	return piece


func _shot_body(shot: BattleSim.Shot) -> Node3D:
	if shot.skill != BattleSim._shard:
		return super(shot)
	var node := Node3D.new()
	add_child(node)
	_put(Shapes.spindle(0.16, 0.2), _glow(Color("#9be4ff"), 1.25), Vector3.ZERO, node).scale = Vector3.ONE * 1.25
	_ribbon(node, ICE, 0.55, 0.2)
	return node


## Trick.ZERO: a shot that hangs in the air is caught in a block of ice.
func _freeze_shot(node: Node3D, on: bool) -> void:
	var ice := node.get_node_or_null("ice") as Node3D
	if on and ice == null:
		ice = Node3D.new()
		ice.name = "ice"
		node.add_child(ice)
		for i: int in 6:
			var a := i * TAU / 6.0
			_crystal(ice, Vector3.ZERO, Vector3(cos(a), _dice.randf_range(-0.5, 0.9), sin(a)), _dice.randf_range(0.5, 0.85), 0.2, 0.75)
		_bits(WATER, node.position, 6, 3.0, 0.4, 0.1)
	elif not on and ice:
		ice.name = "gone"
		ice.queue_free()
		_shatter_at(node.position, 8)


func _shatter_at(at: Vector3, count: int, speed := 7.0) -> void:
	_chunks(at, Color("#8fdcff"), count, speed, 0.6, 0.2, Vector3.ZERO, Bits.Kind.SLIVER)
	_chunks(at, FROST, ceili(count * 0.6), speed * 0.7, 0.7, 0.16, Vector3.ZERO, Bits.Kind.STONE)


func _blast(skill: Skill, at: Vector2, radius: float, inner := 0.0) -> float:
	var spot := to_3d(at, 0.1)
	match skill.trick:
		Skill.Trick.LADLE:
			_ring(spot + Vector3.UP * 0.2, LAVA, radius * 1.1, 0.28)
			_wall(spot, LAVA, 0.5, radius, 0.8, 0.35, 0.6)
			for i: int in 9:  # heavy drops thrown to the edge
				var drop := _put(HeroBody._ball(_dice.randf_range(0.16, 0.3), 6), _glow(Color("#ff9a2c") if i % 2 else LAVA, 1.25), spot)
				var way := to_3d(Vector2.from_angle(i * TAU / 9.0 + _dice.randf() * 0.5) * radius * _dice.randf_range(0.7, 1.1))
				var high := _dice.randf_range(3.5, 6.5)
				var tween := create_tween()
				tween.tween_method(func(part: float) -> void:
					drop.position = spot + way * part + Vector3.UP * high * part * (1.0 - part)
					drop.scale = Vector3.ONE * minf(1.0, 4.0 * (1.0 - part) + 0.05), 0.0, 1.0, 0.45)
				tween.tween_callback(drop.queue_free)
			_bits(FIRE, spot + Vector3.UP * 0.3, 16, 7.0, 0.6, 0.2)
			_chunks(spot + Vector3.UP * 0.5, Color("#4a3a44"), 9, 2.5, 1.0, 0.45, Vector3.UP, Bits.Kind.SMOKE)
			_crack(at, radius, LAVA)
			_flash_at(spot + Vector3.UP * 2.0, LAVA, 5.0)
			return 0.35
		Skill.Trick.THIN_ICE:
			for i: int in 4:
				var a := i * TAU / 4.0 + _dice.randf()
				var out := Vector3(cos(a), 0, sin(a))
				var node := Node3D.new()
				node.position = spot + out * radius * 0.75 - Vector3.UP * 0.1
				add_child(node)
				_crystal(node, Vector3.ZERO, out * 0.8 + Vector3.UP, _dice.randf_range(0.7, 1.2), 0.2)
				node.scale = Vector3.ONE * 0.05
				var tween := node.create_tween()
				tween.tween_property(node, "scale", Vector3.ONE, 0.09).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
				tween.tween_interval(0.35)
				tween.tween_property(node, "scale", Vector3(1.0, 0.02, 1.0), 0.2)
				tween.tween_callback(node.queue_free)
			_shatter_at(spot + Vector3.UP * 0.2, 9, 5.0)
			return 0.18
		Skill.Trick.ZERO:
			var turn := _dice.randf() * TAU
			for i: int in 3:  # one cut across everything
				_cut(spot + Vector3.UP * (0.6 + i * 0.35), turn + (i - 1) * 0.12, radius * (1.1 - absf(i - 1) * 0.25), FROST, ICE, 0.5)
			_wall(spot, FROST, 1.0, radius * 1.15, 2.0, 0.5, 0.5)
			_ring(spot + Vector3.UP * 0.25, Color.WHITE, radius * 1.15, 0.4)
			for i: int in 14:
				_shatter_at(to_3d(at + Vector2.from_angle(i * 2.4) * radius * sqrt((i + 0.5) / 14.0), 0.5), 7, 8.0)
			_crack(at, radius, ICE)
			_flash_at(spot + Vector3.UP * 2.0, FROST, 11.0)
			return 1.0
	return super(skill, at, radius, inner)


func _pool_body(pool: BattleSim.Pool, mine: bool) -> Node3D:
	if pool.skill.trick not in [Skill.Trick.LADLE, Skill.Trick.THIN_ICE]:
		return super(pool, mine)
	var node := Node3D.new()
	add_child(node)
	if pool.skill.trick == Skill.Trick.LADLE:
		node.add_child(_ground_mark(pool.radius / 0.9, 1, _rim(pool, mine)))
		_rising(node, FIRE, pool.radius, 8, 0.12)
		for i: int in 3:  # slow, thick bubbles
			var bubble := _put(HeroBody._ball(0.2, 7), _glow(Color("#ff8a24"), 1.2), to_3d(Vector2.from_angle(i * 2.4 + pool.id) * pool.radius * 0.5), node)
			var beat := bubble.create_tween().set_loops()
			beat.tween_property(bubble, "scale", Vector3(1.0, 0.8, 1.0), 0.6 + i * 0.13).from(Vector3.ONE * 0.1)
			beat.tween_property(bubble, "scale", Vector3(1.5, 0.05, 1.5), 0.12)
		return node
	# a road has one edge, not six circles
	node.add_child(_ground_mark(pool.radius / 0.9, 6, Color(FROST if mine else ENEMY, 0.25 if mine else 0.7)))
	return node


## The circle of frost grows over the ground, snow turns in it.
func _zero(mark: Node3D, zone: BattleSim.Zone) -> void:
	var frost := _ground_mark(zone.radius / 0.9, 6, Color(FROST, 0.5))
	frost.position.y = -0.02
	frost.scale = Vector3.ONE * 0.05
	mark.add_child(frost)
	frost.create_tween().tween_property(frost, "scale", Vector3.ONE, BattleSim.ZERO_SPREADS)
	_wall(mark.position, FROST, 0.5, zone.radius, 1.0, BattleSim.ZERO_SPREADS + 0.2, 0.4)
	var snow := _particles(FROST, 60, 0.11, Bits.Kind.STAR)
	snow.one_shot = false
	snow.lifetime = 1.2
	snow.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	snow.emission_ring_axis = Vector3.UP
	snow.emission_ring_radius = zone.radius
	snow.emission_ring_inner_radius = zone.radius * 0.35
	snow.emission_ring_height = 1.2
	snow.gravity = Vector3(0, -0.6, 0)
	snow.tangential_accel_min = 3.0
	snow.tangential_accel_max = 6.0
	snow.position.y = 1.0
	mark.add_child(snow)
	snow.emitting = true


## Trick.LADLE: a lump of lava flies from the ladle; a melting rock swells and glows.
func _pour(zone: BattleSim.Zone) -> void:
	var melts := zone.total <= BattleSim.MELTS + 0.01
	var lump := _put(HeroBody._ball(0.5, 8), _glow(LAVA, 1.3), to_3d(zone.at))
	var tween := lump.create_tween()
	if melts:
		lump.scale = Vector3(1.0, 1.2, 1.0)
		tween.tween_property(lump, "scale", Vector3(2.2, 1.1, 2.2), zone.total)
	else:
		var from := to_3d(sim.fighters[zone.by].at + sim.fighters[zone.by].facing * 1.3, 1.1)
		var to := to_3d(zone.at, 0.1)
		_ribbon(lump, LAVA, 0.9, 0.25)
		_trail(lump, TINTS[FIRE], 0.0, 0.6, Bits.Kind.FLAME, 10)
		tween.tween_method(func(part: float) -> void:
			lump.position = from.lerp(to, part) + Vector3.UP * 9.0 * part * (1.0 - part), 0.0, 1.0, zone.total)
	tween.tween_callback(lump.queue_free)


## Passives.CRUST: black lava that is still hot in the cracks.
func _crust_rock(node: Node3D, rock: BattleSim.Rock) -> void:
	var r := rock.radius
	var look := _plain(CRUST, 0.25)
	_put(HeroBody._ball(r, 6), look, Vector3(0, r * 0.55, 0), node).scale = Vector3(1.0, 1.15, 1.0)
	_put(HeroBody._ball(r * 0.93, 9), _glow(LAVA, 1.15), Vector3(0, r * 0.5, 0), node).scale = Vector3(1.02, 1.05, 1.02)
	for i: int in 5:
		var a := i * TAU / 5.0 + rock.id
		_put(HeroBody._ball(r * _dice.randf_range(0.4, 0.58), 5), look, Vector3(cos(a), 0.3, sin(a)) * r * 0.85, node)
	var scar := _ground_mark(r * 1.7, 5, LAVA)
	scar.position.y = 0.03
	node.add_child(scar)
	_chunks(to_3d(rock.at, 0.6), STEAM, 12, 2.0, 1.0, 0.45, Vector3.UP, Bits.Kind.SMOKE)


func _melted(at: Vector2) -> void:
	_bits(FIRE, to_3d(at, 0.5), 14, 4.0, 0.5, 0.2)
	_flare(to_3d(at, 0.8), LAVA, 1.8, 0.25, 8)


## Passives.FROZEN: in time, the armour of ice bursts.
func _ice_breaks(body: HeroBody, amount: float) -> void:
	var at := body.position + Vector3.UP * 1.5
	_shatter_at(at, clampi(int(amount / 8.0), 10, 34), 8.0)
	_ring(body.position + Vector3.UP * 0.3, FROST, 1.5 + amount * 0.004, 0.3)
	_flare(at, Color("#bfefff"), 1.6 + amount * 0.006, 0.3, 6)


## Too late: it melts and hurts.
func _thawed(body: HeroBody) -> void:
	_bits(WATER, body.position + Vector3.UP * 1.4, 22, 4.0, 0.7, 0.13)
	_ring(body.position + Vector3.UP * 0.2, Color("#3f86c8"), 1.6, 0.4)


## Frost climbs up whoever slides or is slowed by Trick.ZERO.
func _show_cold(f: BattleSim.Fighter, body: HeroBody) -> void:
	_keep_beside("slide", f, body, f.sliding or f.chill > 0.05, func() -> Node3D:
		var node := Node3D.new()
		add_child(node)
		for i: int in 7:
			var a := i * TAU / 7.0
			_crystal(node, Vector3(cos(a), 0, sin(a)) * 0.6, Vector3(cos(a) * 0.6, 1.0, sin(a) * 0.6), 0.5 + 0.2 * (i % 3), 0.13)
		return node)
	if _beside.has("slide:%d" % f.id):
		_beside["slide:%d" % f.id].scale = Vector3.ONE * lerpf(0.55, 1.35, f.chill)
