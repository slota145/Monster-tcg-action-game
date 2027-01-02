class_name MirrorEffects
extends SongAuroraNightEffects
## Mirello: stolen roles (Passives.ROLE), his double (Trick.DOUBLE) and the three mirrors of his encore (Trick.ENCORE).

const SILVER := Color("#e6eeff")
const GLASS := Color("#9fc4f0")

var _doubles: Dictionary[int, HeroBody] = {}
## The mirror remembers a place for a stolen Trick.SWAP.
var _places: Dictionary[int, Node3D] = {}
var _mirror_looks: Array[StandardMaterial3D] = []


# --- pieces

## A flat piece of a mirror, like a stretched hexagon; faces +Z.
static func pane() -> Mesh:
	var mesh := ImmediateMesh.new()
	var edge: Array[Vector2] = [Vector2(0, 1), Vector2(0.55, 0.62), Vector2(0.55, -0.62), Vector2(0, -1), Vector2(-0.55, -0.62), Vector2(-0.55, 0.62)]
	var looks: Array[Color] = [Color("#ffffff"), Color("#b9cdf0"), Color("#dfe8ff"), Color("#9fb4dc"), Color("#eee2ff"), Color("#c8d6f4")]
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in 6:
		for point: Vector2 in [Vector2(0.1, 0.15), edge[i], edge[(i + 1) % 6]]:
			mesh.surface_set_color(looks[i])
			mesh.surface_add_vertex(Vector3(point.x, point.y, 0.0))
	mesh.surface_end()
	return mesh


func _pane_look(alpha := 1.0) -> StandardMaterial3D:
	var look := _veil(Color.WHITE, 1.05, alpha)
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	return look


## Pieces of a mirror that fly apart, turning.
func _shards(at: Vector3, amount: int, far: float, size := 0.3) -> void:
	for i: int in amount:
		var one := _put(pane(), _pane_look(0.95), at + Vector3(0, _dice.randf_range(-0.6, 0.9), 0))
		one.scale = Vector3(1, _dice.randf_range(0.7, 1.4), 1) * size * _dice.randf_range(0.6, 1.2)
		one.rotation = Vector3(_dice.randf() * TAU, _dice.randf() * TAU, _dice.randf() * TAU)
		var a := TAU * (i + _dice.randf()) / amount
		var to := Vector3(one.position.x + cos(a) * far * _dice.randf_range(0.5, 1.0), 0.06, one.position.z + sin(a) * far * _dice.randf_range(0.5, 1.0))
		var from := one.position
		var high := _dice.randf_range(0.3, 1.1)
		var turn := Vector3(_dice.randf_range(4, 9), _dice.randf_range(4, 9), 0)
		var start := one.rotation
		var tween := create_tween()
		tween.tween_method(func(part: float) -> void:
			one.position = from.lerp(to, part) + Vector3.UP * sin(part * PI) * high
			one.rotation = start + turn * part, 0.0, 1.0, _dice.randf_range(0.4, 0.65))
		tween.tween_property(one.material_override, "albedo_color:a", 0.0, 0.3)
		tween.tween_callback(one.queue_free)


# --- the double

func _show_helpers(helpers: Array[BattleSim.Helper], battle: BattleSim, part: float, delta: float) -> void:
	var others: Array[BattleSim.Helper] = []
	var here: Dictionary[int, bool] = {}
	for helper: BattleSim.Helper in helpers:
		if helper.skill.trick != Skill.Trick.DOUBLE:
			others.append(helper)
			continue
		here[helper.id] = true
		if not _doubles.has(helper.id):
			_doubles[helper.id] = _double_body(helper)
		var body := _doubles[helper.id]
		var actor := BattleSim.Fighter.new()  # stands and turns; only the picture needs it
		actor.hero = battle.fighters[helper.by].hero
		actor.health = actor.hero.health
		actor.facing = helper.facing
		if delta > 0.0:
			body.animate(delta, actor, Vector2.ZERO)
		body.fade(0.12 + 0.10 * sin(_real_time() * 5.0))  # glass: light runs through it
		var worn := 1.0 - helper.health / BattleSim.DOUBLE_HEALTH
		(body.get_meta("coat") as StandardMaterial3D).albedo_color.a = 0.34 + 0.3 * worn
	for id: int in _doubles.keys():
		if not here.has(id):
			_doubles[id].queue_free()
			_doubles.erase(id)
	super(others, battle, part, delta)


func _double_body(helper: BattleSim.Helper) -> HeroBody:
	var body := HeroBody.new(sim.fighters[helper.by].hero)
	add_child(body)
	body.position = to_3d(helper.at)
	body.rotation.y = -helper.facing.angle()
	var coat := _veil(GLASS, 1.0, 0.34)
	body.set_meta("coat", coat)
	for node: Node in body.find_children("*", "MeshInstance3D", true, false):
		if node.name.begins_with("skin"):
			(node as MeshInstance3D).material_overlay = coat
	body.scale = Vector3(0.15, 1.0, 0.15)
	body.create_tween().tween_property(body, "scale", Vector3.ONE, 0.28).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	var puddle := _mark(0.95, SILVER if _is_mine(helper.by) else ENEMY, 0)
	(puddle.material_override as ShaderMaterial).set_shader_parameter("body", 0.55 if _is_mine(helper.by) else 0.35)
	puddle.position.y = 0.045
	body.add_child(puddle)
	return body


## In battle_view.gd.
func _is_mine(_who: int) -> bool:
	return true


func _double_appears(at: Vector2, way: Vector2) -> void:
	_ring(to_3d(at, 0.1), SILVER, 2.0, 0.4)
	_wall(to_3d(at, 0.05), SILVER, 0.5, 1.5, 2.3, 0.35, 0.45)
	_bits(WATER, to_3d(at, 0.5), 18, 5.5, 0.6, 0.13)
	for side: float in [-0.5, 0.5]:
		_streak(to_3d(at + way.orthogonal() * side, 0.2), to_3d(at + way.orthogonal() * side * 0.6, 2.6), SILVER, 0.22, 0.3)


func _double_strikes(event: Dictionary) -> void:
	if _doubles.has(event["id"]):
		_doubles[event["id"]].strike(0.3, 0.3)


func _double_hit(event: Dictionary) -> void:
	if _doubles.has(event["id"]):
		_doubles[event["id"]].flash(0.9)
	_shards(to_3d(event["at"], 1.1), 4, 1.4, 0.16)


func _double_breaks(event: Dictionary) -> void:
	var at: Vector2 = event["at"]
	_shards(to_3d(at, 1.0), 18, 3.2, 0.34)
	_flare(to_3d(at, 1.2), SILVER, 3.0, 0.35, 8)
	_ring(to_3d(at, 0.2), SILVER, 2.4, 0.35)
	_bits(LIGHT, to_3d(at, 1.0), 12, 7.0, 0.5, 0.2)
	_flash_at(to_3d(at, 1.6), SILVER, 6.0)


func _helper_gone(at: Vector2, skill: Skill) -> void:
	if skill.trick != Skill.Trick.DOUBLE:
		super(at, skill)
		return
	_ring(to_3d(at, 0.08), SILVER, 1.5, 0.5)  # melts into a puddle
	_bits(WATER, to_3d(at, 0.6), 20, 3.0, 0.7, 0.14)


# --- stolen roles

func _role_taken(event: Dictionary, body: HeroBody) -> void:
	var from := Node3D.new()
	add_child(from)
	from.position = to_3d(event["from"])
	_wisps(from, body, Elements.COLORS[(event["skill"] as Skill).element].lightened(0.35), 4)
	_wisps(from, body, SILVER, 2)
	create_tween().tween_callback(from.queue_free).set_delay(1.0)
	_flare(from.position + Vector3.UP * 1.3, SILVER, 1.3, 0.25, 4)


func _role_played(f: BattleSim.Fighter) -> void:
	_shards(to_3d(f.at, 1.3), 7, 1.8, 0.2)
	_ring(to_3d(f.at, 0.15), SILVER, 1.8, 0.35)


## Where a stolen Trick.SWAP would take him: a puddle of mirror with a thin post of light.
func _show_place(f: BattleSim.Fighter) -> void:
	if not f.has(Passives.Kind.ROLE):
		return
	var on := f.role != null and f.role.trick == Skill.Trick.SWAP and f.alive() and (_is_mine(f.id) or bodies_seen(f))
	if on and not _places.has(f.id):
		var node := Node3D.new()
		add_child(node)
		node.add_child(_mark(0.9, SILVER if _is_mine(f.id) else ENEMY, 0))
		_put(pane(), _pane_look(0.8), Vector3(0, 1.15, 0), node)
		_places[f.id] = node
	if _places.has(f.id):
		_places[f.id].visible = on
		_places[f.id].position = to_3d(f.shade, 0.05)
		_places[f.id].rotation.y = _real_time() * 1.5


## In battle_view.gd.
func bodies_seen(_f: BattleSim.Fighter) -> bool:
	return true


# --- three mirrors

## A tall mirror with a frame of gold; it rises out of a puddle and looks at the middle.
func _own_mark(zone: BattleSim.Zone, mine: bool) -> MeshInstance3D:
	if zone.skill.trick != Skill.Trick.ENCORE:
		return super(zone, mine)
	var mark := _mark(1.2, SILVER if mine else ENEMY, 0)
	(mark.material_override as ShaderMaterial).set_shader_parameter("body", 0.3)
	add_child(mark)
	var stand := Node3D.new()
	stand.name = "stand"
	mark.add_child(stand)
	var glass := _put(pane(), _pane_look(0.96), Vector3(0, 1.75, 0), stand)
	glass.scale = Vector3(1.45, 1.7, 1.0)
	var back := _put(pane(), _plain(GOLD, 0.55), Vector3(0, 1.75, -0.05), stand)
	(back.material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
	back.scale = Vector3(1.75, 1.95, 1.0)
	var behind := _put(pane(), _pane_look(1.0), Vector3(0, 1.75, -0.1), stand)  # glass on both sides: the camera sees some of them from behind
	(behind.material_override as StandardMaterial3D).albedo_color = Color("#8fa2cc")
	behind.scale = Vector3(-1.4, 1.65, 1.0)
	var tint := Elements.COLORS[zone.plays.element].lightened(0.15)
	var role := _put(HeroBody._ball(0.34, 10), _veil(tint, 1.4, 0.9), Vector3(0, 1.75, 0.1), stand)  # what it will play swells in the glass
	role.scale = Vector3(0.1, 0.1, 0.1)
	role.create_tween().tween_property(role, "scale", Vector3(1.5, 1.9, 0.6), maxf(0.1, zone.total)).set_ease(Tween.EASE_IN)
	stand.scale = Vector3(1, 0.02, 1)
	stand.create_tween().tween_property(stand, "scale", Vector3.ONE, 0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	return mark


func _tend_mark(node: MeshInstance3D, zone: BattleSim.Zone) -> void:
	if zone.skill.trick != Skill.Trick.ENCORE:
		super(node, zone)
		return
	var middle := Vector2.ZERO
	var many := 0
	for other: BattleSim.Zone in sim.zones:
		if other.skill == zone.skill and other.by == zone.by:
			middle += other.at
			many += 1
	if many == BattleSim.MIRRORS and not node.has_meta("turned"):
		node.set_meta("turned", true)
		var way := (middle / many - zone.at).normalized()
		(node.get_node("stand") as Node3D).rotation.y = PI * 0.5 - way.angle()


func _mirror_plays(event: Dictionary) -> void:
	var at: Vector2 = event["at"]
	var way: Vector2 = event["way"]
	var skill: Skill = event["skill"]
	_flare(to_3d(at + way * 0.4, 1.5), Elements.COLORS[skill.element].lightened(0.4), 2.4, 0.3, 6)
	_shards(to_3d(at, 1.5), 9, 2.2, 0.32)
	_ring(to_3d(at, 0.15), SILVER, 1.6, 0.3)
	if skill.kind == Skill.Kind.SLASH:
		_slash(at, skill, way)


# --- shots

func _shot_body(shot: BattleSim.Shot) -> Node3D:
	var card := shot.skill.card
	if sim.fighters[shot.by].hero.id != &"mirello" or not (card.is_empty() or card == &"bis" or card == &"dubler"):
		return super(shot)
	var node := Node3D.new()  # a shard that spins and throws light
	add_child(node)
	var big := 0.95 if card == &"bis" else 0.55 if card.is_empty() else 0.5
	for i: int in 2:
		var glass := _put(pane(), _pane_look(1.0), Vector3.ZERO, node)
		glass.rotation = Vector3(PI * 0.5 * i, 0, PI * 0.5)
		glass.scale = Vector3.ONE * big
	_ribbon(node, SILVER, big * 0.7, 0.18, INF, Vector3.ZERO, Color(GOLD, 0.0))
	return node
