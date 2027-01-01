class_name SunSandBoneEffects
extends CrystalEffects
## Tarkana (sun), Sirrok (sand) and Ossandra (bones): their passives and unique cards.

const SUN := Color("#ffb52e")
const WHITE_SUN := Color("#fff0b8")
const SAND := Color("#e2b064")
const SAND_DARK := Color("#9a6a3a")
const IVORY := Color("#efe2c8")
const PLUM := Color("#b45cff")

## Bones that wait on the ground.
var _left_bones: Dictionary[int, Node3D] = {}
## The chain of each who is tied: its links.
var _chains: Dictionary[int, Node3D] = {}
## Who is under the ground: the ridge of sand above them.
var _ridges: Dictionary[int, float] = {}


# --- pieces

## A small sun: a bright ball and a star of rays behind it, turned to the camera.
func _little_sun(where: Node3D, at: Vector3, size: float) -> Node3D:
	var sun := Node3D.new()
	sun.position = at
	where.add_child(sun)
	_put(HeroBody._ball(0.12 * size, 8), _glow(WHITE_SUN, 1.25), Vector3.ZERO, sun)
	var rays := _veil(SUN, 1.25, 0.95)
	rays.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	rays.billboard_keep_scale = true
	_put(Shapes.star(8, 0.45), rays, Vector3.ZERO, sun).scale = Vector3.ONE * 0.3 * size
	return sun


## A bone that lies on its side: a shaft and two knuckles at each end.
func _whole_bone(where: Node3D, long: float, look: Material) -> void:
	_put(HeroBody._cone(long * 0.1, long * 0.1, long, 6), look, Vector3.ZERO, where).rotation.z = PI * 0.5
	for end: float in [-0.5, 0.5]:
		for side: float in [-0.1, 0.1]:
			_put(HeroBody._ball(long * 0.15, 6), look, Vector3(end, 0, side) * long, where)


## One vertebra: a drum with three spikes.
func _vertebra(where: Node3D, size: float, look: Material) -> void:
	_put(HeroBody._cone(0.5, 0.42, 0.5, 7), look, Vector3.ZERO, where).rotation.z = PI * 0.5
	for a: float in [0.0, 2.2, -2.2]:
		var spike := _put(HeroBody._cone(0.2, 0.02, 0.75, 4), look, Vector3(0, cos(a), sin(a)) * 0.6, where)
		spike.rotation.x = a
	where.scale = Vector3.ONE * size


# --- Tarkana

func _sunburst(at: Vector2, radius: float) -> void:
	var spot := to_3d(at, 0.12)
	_flash_at(spot + Vector3.UP * 2.0, SUN, 12.0)
	_flare(spot + Vector3.UP * 1.2, SUN, radius * 1.15, 0.45, 12)
	_ring(spot, WHITE_SUN, radius * 1.1, 0.3)
	_wall(spot, SUN, 0.6, radius, 1.7, 0.4, 0.5)
	_bits(FIRE, spot + Vector3.UP * 0.8, 26, 10.0, 0.6, 0.26)
	_crack(at, radius * 0.75, EMBER)
	for i: int in 12:  # long rays over the ground
		var way := Vector2.from_angle(i * TAU / 12.0 + 0.13)
		_streak(to_3d(at + way * 0.8, 0.35), to_3d(at + way * radius * (1.0 if i % 2 else 0.72), 0.35), SUN, 0.32, 0.35)


## The fist made of sunlight: knuckles, a thumb and a tail of fire. `part` = how strong it is.
func _sun_fist(part: float) -> Node3D:
	var node := Node3D.new()
	add_child(node)
	var fist := Node3D.new()
	fist.scale = Vector3.ONE * lerpf(0.75, 1.5, part)
	node.add_child(fist)
	var gold := _glow(SUN, 1.15)
	var bright := _glow(WHITE_SUN, 1.25)
	_put(HeroBody._box(0.62, 0.62, 0.8), gold, Vector3(-0.1, 0, 0), fist)
	for i: int in 4:
		_put(HeroBody._box(0.34, 0.5, 0.17), bright, Vector3(0.3, 0.06 - absf(i - 1.5) * 0.03, (i - 1.5) * 0.2), fist)
	_put(HeroBody._box(0.46, 0.18, 0.2), bright, Vector3(0.16, -0.16, 0.42), fist).rotation.y = 0.3
	_put(HeroBody._cone(0.3, 0.42, 0.4, 8), _glow(EMBER, 1.1), Vector3(-0.55, 0, 0), fist).rotation.z = PI * 0.5
	_ribbon(node, SUN, lerpf(0.9, 1.8, part), 0.28, INF, Vector3.ZERO, Color(EMBER, 0.0))
	_trail(node, TINTS[FIRE], 0.0, lerpf(0.5, 1.1, part), Bits.Kind.FLAME, 18)
	return node


func _show_cheer(f: BattleSim.Fighter, body: HeroBody) -> void:
	if not f.has(Passives.Kind.CHEER):
		return
	for i: int in Passives.CHEER - 1:
		_keep_beside("cheer%d" % i, f, body, f.streak > i, func() -> Node3D:
			var node := Node3D.new()
			add_child(node)
			_ribbon(_little_sun(node, Vector3(1.05, 1.5, 0), 1.5), SUN, 0.22, 0.25)
			return node)
		var key := "cheer%d:%d" % [i, f.id]
		if _beside.has(key):
			_beside[key].rotation.y = -_real_time() * 3.4 + i * PI
	_keep_beside("dare", f, body, f.dare > 0.0, func() -> Node3D:
		var node := Node3D.new()
		add_child(node)
		var ring := _mark(1.5, SUN, 0)
		ring.position.y = 0.06
		node.add_child(ring)
		for i: int in 10:  # a crown of rays: come on!
			var a := i * TAU / 10.0
			var ray := _put(Shapes.spindle(0.16, 0.2), _veil(SUN, 1.2, 0.9), Vector3(cos(a), 0, sin(a)) * 1.55 + Vector3.UP * 0.12, node)
			ray.rotation.y = -a
			ray.scale = Vector3.ONE * 0.6
		_rising(node, FIRE, 1.1, 10, 0.16)
		return node)
	var around := "dare:%d" % f.id
	if _beside.has(around):
		_beside[around].rotation.y = _real_time() * 1.5
		_beside[around].scale = Vector3.ONE * (1.0 + 0.45 * BattleSim.dared_part(f) + sin(_real_time() * 12.0) * 0.05)


## Everybody blinded has a band of light over the eyes.
func _show_blind(f: BattleSim.Fighter, body: HeroBody) -> void:
	_keep_beside("blind", f, body, f.blind > 0.0, func() -> Node3D:
		var node := Node3D.new()
		add_child(node)
		for i: int in 5:
			var a := i * TAU / 5.0
			_little_sun(node, Vector3(cos(a), 0, sin(a)) * 0.55, 0.9)
		_put(Shapes.tube(0.5, 0.5, 14), _veil(WHITE_SUN, 1.2, 0.7), Vector3.ZERO, node).scale = Vector3(1, 0.2, 1)
		return node)
	var key := "blind:%d" % f.id
	if _beside.has(key):
		_beside[key].position.y = body.tall * 0.74
		_beside[key].rotation.y = _real_time() * 4.0


# --- Sirrok

func _show_sand(f: BattleSim.Fighter, body: HeroBody) -> void:
	_keep_beside("crumble", f, body, f.crumble > 0.0, func() -> Node3D:
		var node := Node3D.new()
		add_child(node)
		var sand := _particles(SAND, 34, 0.12, Bits.Kind.STONE)
		sand.one_shot = false
		sand.lifetime = 0.7
		sand.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
		sand.emission_ring_axis = Vector3.UP
		sand.emission_ring_radius = 0.95
		sand.emission_ring_inner_radius = 0.6
		sand.emission_ring_height = 1.6
		sand.gravity = Vector3(0, -1.5, 0)
		sand.tangential_accel_min = 9.0
		sand.tangential_accel_max = 15.0
		sand.position.y = 0.9
		node.add_child(sand)
		sand.emitting = true
		return node)
	var on := "crumble:%d" % f.id
	if _beside.has(on):
		(_beside[on].get_child(0) as CPUParticles3D).emitting = f.crumble > 0.0
	if f.dive <= 0.0:
		_ridges.erase(f.id)
		return
	# a ridge of sand runs over the ground: everybody sees where he goes
	var part := 1.0 - f.dive / f.dive_total
	if part - _ridges.get(f.id, -1.0) < 0.09:
		return
	_ridges[f.id] = part
	var side := (f.dive_to - f.dive_from).normalized().orthogonal()
	var lump := _put(HeroBody._cone(0.55, 0.12, 0.5, 6), _plain(SAND, 0.15), to_3d(f.at + side * _dice.randf_range(-0.2, 0.2), -0.25))
	lump.rotation.y = _dice.randf() * TAU
	var tween := lump.create_tween()
	tween.tween_property(lump, "position:y", 0.2, 0.08)
	tween.tween_interval(0.5)
	tween.tween_property(lump, "position:y", -0.35, 0.4)
	tween.tween_callback(lump.queue_free)
	_chunks(to_3d(f.at, 0.3), SAND, 6, 3.0, 0.5, 0.16, Vector3.ZERO, Bits.Kind.DUST)


func _dived(event: Dictionary) -> void:
	_rubble(to_3d(event["from"], 0.2), 12, 5.0, 0.5, 0.18)
	_chunks(to_3d(event["from"], 0.4), SAND, 20, 4.0, 0.7, 0.4, Vector3.ZERO, Bits.Kind.DUST)
	_streak(to_3d(event["from"], 0.06), to_3d(event["to"], 0.06), SAND_DARK, 0.5, float(event["seconds"]) + 0.15)


## A funnel: rings of sand that sink and turn.
func _funnel(node: Node3D, radius: float) -> void:
	for i: int in 4:
		var part := 1.0 - i * 0.23
		var ring := _put(HeroBody._cone(radius * part, radius * (part - 0.2), 0.05, 20), _plain(SAND.lerp(SAND_DARK, i / 3.0), 0.12), Vector3.UP * (0.02 + i * 0.012), node)
		ring.scale.y = 0.3
	for i: int in 9:  # arms of a whirl
		var a := i * TAU / 9.0
		var arm := _put(Shapes.spindle(0.14, 0.3), _plain(WHITE_SUN.lerp(SAND, 0.5), 0.25), Vector3(cos(a), 0, sin(a)) * radius * 0.6 + Vector3.UP * 0.09, node)
		arm.rotation.y = -a + 0.75
		arm.scale = Vector3(radius * 0.38, 0.2, radius * 0.4)
	var turn := node.create_tween().set_loops()
	turn.tween_property(node, "rotation:y", TAU, 1.6).from(0.0)


# --- Ossandra

func _show_bones(bones: Array[BattleSim.Bone], mine: Callable) -> void:
	var here: Dictionary[int, bool] = {}
	for bone: BattleSim.Bone in bones:
		here[bone.id] = true
		if not _left_bones.has(bone.id):
			var node := Node3D.new()
			add_child(node)
			node.position = to_3d(bone.at)
			var ring := _mark(0.55, PLUM if mine.call(bone.by) else ENEMY, 0)
			ring.position.y = 0.05
			node.add_child(ring)
			var body := Node3D.new()
			node.add_child(body)
			_whole_bone(body, 0.75, _plain(IVORY, 0.35))
			body.rotation = Vector3(0.0, bone.id * 1.7, 0.5)
			body.position.y = 2.2
			body.create_tween().tween_property(body, "position:y", 0.42, 0.25).set_ease(Tween.EASE_IN)
			_rising(node, DARK, 0.3, 5, 0.1)
			_left_bones[bone.id] = node
		var thing := _left_bones[bone.id].get_child(1) as Node3D
		thing.rotation.y += 0.02
		_left_bones[bone.id].visible = bone.left > 2.0 or fmod(bone.left, 0.3) > 0.1
	for id: int in _left_bones.keys():
		if not here.has(id):
			_puff(_left_bones[id].position, Color("#3a1458"), 0.5)
			_left_bones[id].queue_free()
			_left_bones.erase(id)


## Vertebrae on a line between two fighters; a loose chain hangs, a tight one trembles.
func _show_chain(f: BattleSim.Fighter, bodies: Array[HeroBody]) -> void:
	if f.tied_to < 0:
		if _chains.has(f.id):
			_chains[f.id].queue_free()
			_chains.erase(f.id)
		return
	if not _chains.has(f.id):
		_chains[f.id] = Node3D.new()
		add_child(_chains[f.id])
		for i: int in 15:
			var link := Node3D.new()
			_chains[f.id].add_child(link)
			_vertebra(link, 0.25, _plain(IVORY, 0.3) if i % 3 else _glow(PLUM, 1.1))
	var from := bodies[f.tied_to].position + Vector3.UP * 1.1
	var to := bodies[f.id].position + Vector3.UP
	var slack := clampf(1.0 - from.distance_to(to) / BattleSim.CHAIN, 0.0, 1.0)
	var way := to - from
	var count := _chains[f.id].get_child_count()
	for i: int in count:
		var part := (i + 0.5) / count
		var link := _chains[f.id].get_child(i) as Node3D
		link.position = from + way * part + Vector3.DOWN * sin(part * PI) * slack * 0.8
		if slack <= 0.02:
			link.position.y += sin(_real_time() * 60.0 + i) * 0.05
		link.rotation = Vector3(i * 1.05 + _real_time() * 2.0, -Vector2(way.x, way.z).angle(), 0)
	_chains[f.id].visible = bodies[f.id].visible and bodies[f.tied_to].visible


func _chain_ends(at: Vector3, from: Vector3, broken: bool) -> void:
	for i: int in 8:
		_chunks(at.lerp(from, i / 7.0) + Vector3.UP, IVORY, 3, 4.0, 0.6, 0.2, Vector3.ZERO, Bits.Kind.STONE)
	if not broken:
		_wall(at + Vector3.UP * 0.3, PLUM, 1.6, 0.3, 1.5, 0.3, 0.5)
		_flare(at + Vector3.UP, PLUM, 2.0, 0.3, 8)


# --- hooks

func _real_time() -> float:
	return Time.get_ticks_msec() / 1000.0


func _blast(skill: Skill, at: Vector2, radius: float, inner := 0.0) -> float:
	if skill.trick != Skill.Trick.QUICKSAND:
		return super(skill, at, radius, inner)
	var spot := to_3d(at, 0.1)
	_rubble(spot, 26, 8.0, 0.7, 0.26)
	_chunks(spot + Vector3.UP * 0.4, SAND, 30, 7.0, 0.8, 0.5, Vector3.ZERO, Bits.Kind.DUST)
	_wall(spot, SAND, 0.4, radius, 2.0, 0.4, 0.55)
	for i: int in 7:  # slabs of the ground stand up around him
		var a := i * TAU / 7.0
		var slab := _put(HeroBody._cone(0.3, 0.04, 1.2, 4), _plain(SAND_DARK if i % 2 else SAND, 0.1), to_3d(at + Vector2.from_angle(a) * radius * 0.75, -0.4))
		slab.rotation = Vector3(sin(a) * 0.5, 0, -cos(a) * 0.5)
		var tween := slab.create_tween()
		tween.tween_property(slab, "position:y", 0.45, 0.08)
		tween.tween_interval(0.15)
		tween.tween_property(slab, "position:y", -0.8, 0.35).set_ease(Tween.EASE_IN)
		tween.tween_callback(slab.queue_free)
	return 0.45


func _pool_body(pool: BattleSim.Pool, mine: bool) -> Node3D:
	if pool.skill.trick != Skill.Trick.QUICKSAND:
		return super(pool, mine)
	var node := Node3D.new()
	add_child(node)
	var rim := _mark(pool.radius, SAND if mine else ENEMY, 0)
	rim.position.y = 0.03
	node.add_child(rim)
	_funnel(node, pool.radius * 0.94)
	return node


func _shot_body(shot: BattleSim.Shot) -> Node3D:
	if shot.skill == BattleSim._rib:
		var bone := Node3D.new()
		add_child(bone)
		var body := Node3D.new()
		bone.add_child(body)
		_whole_bone(body, 0.8, _plain(IVORY, 0.5))
		body.create_tween().set_loops().tween_property(body, "rotation:y", TAU, 0.25).from(0.0)
		_ribbon(bone, PLUM, 0.6, 0.25)
		return bone
	match shot.skill.trick:
		Skill.Trick.DARE:
			return _sun_fist(clampf((shot.power - 1.0) * shot.skill.damage / shot.skill.extra, 0.0, 1.0))
		Skill.Trick.DANCE:
			var node := Node3D.new()
			add_child(node)
			for i: int in 5:
				var link := Node3D.new()
				node.add_child(link)
				link.position.x = -i * 0.32
				_vertebra(link, 0.34 - i * 0.03, _plain(IVORY, 0.4) if i else _glow(PLUM, 1.2))
			_ribbon(node, PLUM, 0.7, 0.3)
			return node
	return super(shot)
