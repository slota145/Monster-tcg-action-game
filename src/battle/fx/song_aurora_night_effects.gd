class_name SongAuroraNightEffects
extends SunSandBoneEffects
## Benthra (song), Aurelin (aurora) and Morvane (nightmare): their passives and unique cards.

const SONG := Color("#3fe8dc")
const ABYSS := Color("#3a5cff")
const FEATHER := Color("#1c1628")
const COLD := Color("#d8c8ff")

## Seconds for which somebody who leaps out of the night is seen.
var _glimpse: Dictionary[int, float] = {}
## How dark it is, 0-1.
var _dark := 0.0
var _day := Vector2(-1.0, -1.0)


# --- pieces

## A curtain of light between two places (from the middle of `where`): bright at the hem, nothing at the top.
func _curtain(where: Node3D, half: Vector3, tall: float, color: Color, strong := 1.0) -> MeshInstance3D:
	var node := curtain(half, tall, color, strong, _dice.randf() * 9.0)
	where.add_child(node)
	return node


static func curtain(half: Vector3, tall: float, color: Color, strong: float, seed_of: float) -> MeshInstance3D:
	var mesh := ImmediateMesh.new()
	var side := half.normalized().cross(Vector3.UP)
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	var parts := maxi(6, int(half.length() * 5.0))
	var rows: Array[Vector2] = [Vector2(0.0, 0.95), Vector2(0.12, 0.7), Vector2(0.5, 0.32), Vector2(1.0, 0.0)]  # height, alpha
	var point := func(i: int, row: int) -> Vector3:
		var t := float(i) / parts * 2.0 - 1.0
		var wave := sin(t * half.length() * 1.7 + seed_of) * 0.28
		var high := tall * rows[row].x * (0.72 + 0.28 * sin(i * 2.4 + seed_of * 3.0)) * (1.0 - 0.45 * t * t)
		return half * t + side * wave * (1.0 + rows[row].x * 0.5) + Vector3.UP * high
	for i: int in parts:
		for row: int in rows.size() - 1:
			for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var end := 1.0 - pow(absf(float(i + corner.x) / parts * 2.0 - 1.0), 6.0)
				mesh.surface_set_color(Color(color.lightened(0.45 if row + corner.y == 0 else 0.0), rows[row + corner.y].y * end * strong))
				mesh.surface_add_vertex(point.call(i + corner.x, row + corner.y))
	mesh.surface_end()
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.albedo_color = Color(1.25, 1.25, 1.25)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


func _tinted(at: Vector3, color: Color, amount: int, speed: float, seconds: float, size: float) -> void:
	_chunks(at, color, amount, speed, seconds, size, Vector3.ZERO, Bits.Kind.STAR)


## Black feathers that fly apart.
func _feathers(at: Vector3, amount: int, speed: float) -> void:
	for i: int in amount:
		var one := _put(Shapes.feather(), _plain(FEATHER.lightened(0.12 * (i % 3)), 0.25), at + Vector3(_dice.randf_range(-0.3, 0.3), _dice.randf_range(0.0, 0.8), _dice.randf_range(-0.3, 0.3)))
		one.scale = Vector3.ONE * _dice.randf_range(0.35, 0.6)
		one.rotation = Vector3(_dice.randf() * TAU, _dice.randf() * TAU, _dice.randf() * TAU)
		var a := _dice.randf() * TAU
		var to := one.position + Vector3(cos(a), _dice.randf_range(0.0, 0.5), sin(a)) * speed * _dice.randf_range(0.15, 0.35)
		var seconds := _dice.randf_range(0.5, 0.95)
		var tween := create_tween().set_parallel()
		tween.tween_property(one, "position", to, seconds).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		tween.tween_property(one, "rotation", one.rotation + Vector3(2.0, 3.0, 1.0), seconds)
		tween.tween_property(one, "scale", Vector3.ONE * 0.02, seconds).set_ease(Tween.EASE_IN)
		tween.chain().tween_callback(one.queue_free)


## Two cold eyes that open in the dark.
func _eyes(at: Vector2, way: Vector2, seconds: float) -> void:
	var node := Node3D.new()
	add_child(node)
	node.position = to_3d(at, 1.5)
	for side: float in [-0.22, 0.22]:
		for i: int in 2:
			var eye := _put(HeroBody._ball(0.2 if i == 0 else 0.11, 8), _glow(NIGHT if i == 0 else COLD, 1.5), to_3d(way.orthogonal() * side + way * 0.12 * i, 0.05 * i), node)
			eye.scale = Vector3(1.0, 0.62, 1.0)
	node.scale = Vector3(1, 0.02, 1)
	var tween := node.create_tween()
	tween.tween_property(node, "scale", Vector3.ONE * 1.25, 0.12).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_interval(maxf(0.0, seconds - 0.2))
	tween.tween_property(node, "scale", Vector3(1.3, 0.02, 1.3), 0.08)
	tween.tween_callback(node.queue_free)
	_flare(to_3d(at, 1.5), COLD, 1.5, 0.35)


## A black shape with wings goes through.
func _raven(from: Vector2, to: Vector2) -> void:
	var node := Node3D.new()
	add_child(node)
	node.position = to_3d(from, 1.0)
	node.rotation.y = -(to - from).angle()
	for i: int in 2:
		var wing := _put(Shapes.moon(1.3, 0.55), _plain(FEATHER, 0.1) if i == 0 else _veil(NIGHT, 1.2, 0.8), Vector3(-1.1 - i * 0.22, -0.02 * i, 0), node)
		wing.scale = Vector3.ONE * (1.7 - i * 0.1)
	_put(HeroBody._cone(0.3, 0.02, 1.0, 6), _plain(Color("#efe2c8"), 0.4), Vector3(0.75, 0, 0), node).rotation.z = -PI * 0.5
	_ribbon(node, NIGHT, 1.5, 0.25, INF, Vector3.ZERO, Color(FEATHER, 0.0))
	var tween := node.create_tween()
	tween.tween_property(node, "position", to_3d(to, 1.0), 0.17)
	tween.tween_property(node, "scale", Vector3.ONE * 0.05, 0.12)
	tween.tween_callback(node.queue_free)
	for part: float in [0.15, 0.5, 0.85]:
		_feathers(to_3d(from.lerp(to, part), 0.7), 4, 6.0)


# --- marks on the ground

func _band_mark(zone: BattleSim.Zone, color: Color) -> MeshInstance3D:
	var mark := _mark(1.0, color, 2)
	(mark.mesh as PlaneMesh).size = Vector2(zone.band.length() * 2.0, zone.radius * 2.0)
	mark.rotation.y = -zone.band.angle()
	add_child(mark)
	return mark


## The marks of these three, or null.
func _own_mark(zone: BattleSim.Zone, mine: bool) -> MeshInstance3D:
	match zone.skill.trick:
		Skill.Trick.NOTE:
			var mark := _mark(zone.radius, SONG if mine else ENEMY, 0)
			(mark.material_override as ShaderMaterial).set_shader_parameter("body", 0.5 if mine else 0.9)
			add_child(mark)
			for i: int in 3:  # rings of sound go out from her, one after another
				var ring := _mark(zone.radius, SONG if i % 2 == 0 else ABYSS, 0)
				(ring.material_override as ShaderMaterial).set_shader_parameter("body", 0.0)
				ring.position.y = 0.03
				mark.add_child(ring)
				var tween := ring.create_tween().set_loops()
				tween.tween_property(ring, "scale", Vector3.ONE, 0.45).from(Vector3.ONE * 0.15).set_delay(i * 0.15)
				tween.tween_interval(0.3 - i * 0.15)
			return mark
		Skill.Trick.VERNISSAGE:
			var tint := Passives.TINTS[zone.skill.tint]
			var mark := _band_mark(zone, tint if mine else ENEMY)
			var half := Vector3.RIGHT * zone.band.length()
			if zone.night:  # hangs there until the end, once the first one has fallen
				var hung := _curtain(mark, half, 1.9, tint, 0.75)
				hung.name = "hung"
				hung.visible = false
			else:
				var falls := _curtain(mark, half, 2.6, tint)
				falls.position.y = 8.0
				falls.create_tween().tween_property(falls, "position:y", 0.0, maxf(0.05, zone.total)).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			return mark
		Skill.Trick.STROKE:
			var mark := _mark(zone.radius, Passives.TINTS[maxi(0, zone.skill.tint)] if mine else ENEMY, 0)
			add_child(mark)
			return mark
		Skill.Trick.NIGHT:
			return _band_mark(zone, NIGHT if mine else ENEMY)
	return null


func _tend_mark(node: MeshInstance3D, zone: BattleSim.Zone) -> void:
	if zone.skill.trick == Skill.Trick.NOTE:
		node.scale = Vector3.ONE * zone.radius / BattleSim.NOTE_FROM
		(node.material_override as ShaderMaterial).set_shader_parameter("fill", 0.0)
	elif zone.skill.trick == Skill.Trick.VERNISSAGE and zone.night:
		var fallen := zone.wait < BattleSim.BANDS_END + BattleSim.BAND_GAP * (2 - zone.skill.tint)
		(node.get_node("hung") as Node3D).visible = fallen
		(node.material_override as ShaderMaterial).set_shader_parameter("strength", 1.0 if fallen else 0.0)
		(node.material_override as ShaderMaterial).set_shader_parameter("fill", 1.0 - zone.wait / BattleSim.BANDS_END)


# --- what goes off

## The bursts of these three; gives how much the camera shakes, or -1 when it is not theirs.
func _own_blast(event: Dictionary) -> float:
	var skill: Skill = event["skill"]
	var at: Vector2 = event["at"]
	var radius: float = event["radius"]
	var band: Vector2 = event["band"]
	match skill.trick:
		Skill.Trick.NOTE:
			var part := clampf((radius - BattleSim.NOTE_FROM) / (skill.radius - BattleSim.NOTE_FROM), 0.0, 1.0)
			var spot := to_3d(at, 0.1)
			_flash_at(spot + Vector3.UP * 1.5, SONG, 6.0 + 6.0 * part)
			for i: int in 2 + int(part * 2.5):
				_wall(spot + Vector3.UP * i * 0.25, SONG if i % 2 == 0 else ABYSS, 0.5, radius * (1.0 - i * 0.13), 1.3 + part, 0.34 + i * 0.07, 0.6)
				_ring(spot + Vector3.UP * (0.02 + i * 0.4), SONG if i % 2 == 0 else Color.WHITE, radius * (1.0 - i * 0.1), 0.35 + i * 0.05)
			_bits(WATER, spot + Vector3.UP, 14 + int(26 * part), 6.0 + 6.0 * part, 0.6, 0.13)
			return 0.2 + 0.5 * part
		Skill.Trick.VERNISSAGE:
			var tint := Passives.TINTS[skill.tint]
			var last: bool = event["night"]
			var where := Node3D.new()
			add_child(where)
			where.position = to_3d(at, 0.08)
			var curtain := _curtain(where, to_3d(band), 4.6 if last else 2.6, tint)
			var tween := where.create_tween().set_parallel()
			tween.tween_property(where, "scale", Vector3(1.05, 1.7 if last else 1.2, 1.05), 0.45).set_ease(Tween.EASE_OUT)
			tween.tween_property(curtain.material_override, "albedo_color:a", 0.0, 0.45).set_ease(Tween.EASE_IN)
			tween.chain().tween_callback(where.queue_free)
			for part: float in [-0.75, -0.25, 0.25, 0.75]:
				_tinted(to_3d(at + band * part, 0.6), tint, 12 if last else 7, 9.0 if last else 5.0, 0.6, 0.2)
				if last:
					_flare(to_3d(at + band * part, 1.2), tint, 2.3, 0.4, 6)
			_streak(to_3d(at - band, 0.25), to_3d(at + band, 0.25), tint, 0.9 if last else 0.5, 0.35)
			_flash_at(to_3d(at, 2.0), tint, 10.0 if last else 5.0)
			return 0.75 if last else 0.25
		Skill.Trick.STROKE:
			var tint := Passives.TINTS[maxi(0, skill.tint)]
			_tinted(to_3d(at, 0.4), tint, 7, 4.5, 0.45, 0.17)
			_ring(to_3d(at, 0.15), tint, radius, 0.25)
			return 0.05
		Skill.Trick.CLAWS:
			var way := sim.fighters[event["by"]].facing
			for i: int in 4:
				_cut(to_3d(at + way * (1.9 - i * 0.5), 0.9 + i * 0.07), way.angle() + (0.4 if i % 2 else -0.25), 2.0 - absf(i - 1.5) * 0.2, NIGHT, FEATHER, 0.42)
			_feathers(to_3d(at, 0.6), 10, 7.0)
			_bits(DARK, to_3d(at, 0.9), 12, 6.0, 0.5, 0.22, to_3d(way))
			return 0.3
		Skill.Trick.NIGHT:
			_bits(DARK, to_3d(at, 0.8), 16, 7.0, 0.5, 0.24)
			return 0.35
	return -1.0


func _vanishes(at: Vector2) -> void:
	_puff(to_3d(at), FEATHER, 1.5)
	_puff(to_3d(at, 0.4), Color("#3a1c66"), 1.0)
	_feathers(to_3d(at, 0.5), 9, 7.0)
	_ring(to_3d(at, 0.1), NIGHT, 1.5, 0.35)


func _dawn(at: Vector2) -> void:
	_flare(to_3d(at, 1.4), COLD, 2.4, 0.4, 8)
	_wall(to_3d(at, 0.1), NIGHT, 2.4, 0.5, 2.0, 0.4, 0.4)
	_feathers(to_3d(at, 0.6), 12, 7.0)


# --- what stays with a fighter

func _show_song_and_fear(f: BattleSim.Fighter, body: HeroBody) -> void:
	var sung := sim.fighters.any(func(o: BattleSim.Fighter) -> bool: return o.team != f.team and o.has(Passives.Kind.ARIA) and o.alive())
	_keep_beside("aria", f, body, sung and f.part() < Passives.ARIA_UNDER, func() -> Node3D:  # her song goes through them now
		var node := Node3D.new()
		add_child(node)
		for i: int in 2:
			var ring := _mark(1.25, SONG, 0)
			(ring.material_override as ShaderMaterial).set_shader_parameter("body", 0.0)
			ring.position.y = 0.06
			node.add_child(ring)
			var tween := ring.create_tween().set_loops()
			tween.tween_property(ring, "scale", Vector3.ONE * 0.25, 0.9).from(Vector3.ONE * 1.1).set_delay(i * 0.45)
			tween.tween_interval(0.45 - i * 0.45)
		return node)
	_keep_beside("fear", f, body, f.fear > 0.35 or f.flee > 0.0, func() -> Node3D:
		var node := Node3D.new()
		add_child(node)
		for i: int in 5:
			var a := i * TAU / 5.0
			var wisp := _put(Shapes.spindle(0.16, 0.3), _veil(NIGHT if i % 2 else FEATHER, 1.1, 0.85), Vector3(cos(a), 0.0, sin(a)) * 0.8, node)
			wisp.rotation = Vector3(0.5, -a + PI * 0.5, 0.25)
			wisp.scale = Vector3.ONE * 0.6
		return node)
	var key := "fear:%d" % f.id
	if _beside.has(key):  # closer and higher, the more afraid they are
		var node := _beside[key]
		var full := 1.0 if f.flee > 0.0 else f.fear
		node.rotation.y = _real_time() * (1.5 + full * 3.0)
		node.position.y = 0.3 + full * 1.1
		node.scale = Vector3.ONE * (1.25 - full * 0.4)
		for i: int in node.get_child_count():
			(node.get_child(i) as Node3D).visible = i < ceili(full * 5.0)
	for who: int in _glimpse.keys():
		if who == f.id and _glimpse[who] <= 0.0:
			_glimpse.erase(who)


## The arena goes dark while somebody's night lasts; for the one who made it, only a little.
func _show_night(mine: bool, theirs: bool, delta: float) -> void:
	if _day.x < 0.0:
		_day = Vector2(_sun.light_energy, _environment.ambient_light_energy)
	for who: int in _glimpse:
		_glimpse[who] -= delta
	_dark = lerpf(_dark, 0.72 if theirs else 0.45 if mine else 0.0, 1.0 - exp(-7.0 * delta))
	_sun.light_energy = _day.x * (1.0 - _dark)
	_environment.ambient_light_energy = _day.y * (1.0 - _dark * 0.7)


# --- hooks

func _pool_body(pool: BattleSim.Pool, mine: bool) -> Node3D:
	if pool.skill.trick != Skill.Trick.STROKE:
		return super(pool, mine)
	var tint := Passives.TINTS[maxi(0, pool.skill.tint)]
	var node := Node3D.new()
	add_child(node)
	var paint := _mark(pool.radius, tint, 0)
	(paint.material_override as ShaderMaterial).set_shader_parameter("body", 2.0)
	(paint.material_override as ShaderMaterial).set_shader_parameter("rim", 0.01)
	node.add_child(paint)
	for i: int in 3:  # the hairs of the brush
		var hair := _put(Shapes.spindle(0.1, 0.05), _veil(tint.lightened(0.35), 1.15, 0.7), Vector3(0, 0.02 + i * 0.006, (i - 1) * pool.radius * 0.45), node)
		hair.scale = Vector3(pool.radius * 0.95, 0.1, pool.radius)
	if not mine:
		var rim := _mark(pool.radius, ENEMY, 0)
		(rim.material_override as ShaderMaterial).set_shader_parameter("body", 0.0)
		rim.position.y = 0.02
		node.add_child(rim)
	var way := (pool.at - sim.fighters[pool.by].at).normalized()
	node.rotation.y = -way.angle()
	_curtain(node, Vector3.RIGHT * pool.radius, 1.1, tint, 0.6)
	return node


func _shot_body(shot: BattleSim.Shot) -> Node3D:
	var who := sim.fighters[shot.by].hero.id
	if not shot.skill.card.is_empty() or shot.skill != sim.fighters[shot.by].hero.skills[0]:
		return super(shot)
	if who == &"benthra":  # rings of sound, one behind another
		var node := Node3D.new()
		add_child(node)
		for i: int in 3:
			var hoop := TorusMesh.new()
			hoop.outer_radius = 0.62 - i * 0.13
			hoop.inner_radius = hoop.outer_radius - 0.1
			hoop.rings = 18
			hoop.ring_segments = 4
			var ring := _put(hoop, _veil(SONG if i != 1 else ABYSS, 1.25, 0.95 - i * 0.2), Vector3(-i * 0.34, 0, 0), node)
			ring.rotation.z = PI * 0.5
			var tween := ring.create_tween().set_loops()
			tween.tween_property(ring, "scale", Vector3.ONE * 1.15, 0.12)
			tween.tween_property(ring, "scale", Vector3.ONE * 0.9, 0.12)
		return node
	if who == &"aurelin":  # a drop of paint in the next colour of the three
		var tint := Passives.TINTS[shot.id % 3]
		var node := Node3D.new()
		add_child(node)
		_put(HeroBody._ball(0.24, 10), _glow(tint, 1.2), Vector3.ZERO, node)
		_put(Shapes.spindle(0.35, 0.3), _veil(tint.lightened(0.4), 1.2, 0.95), Vector3(-0.3, 0, 0), node).scale = Vector3.ONE * 0.75
		_ribbon(node, tint, 0.5, 0.22)
		return node
	return super(shot)
