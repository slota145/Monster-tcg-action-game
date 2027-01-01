class_name HeroBody
extends Node3D
## A hero moved in code: a model from tools/blender/make_planes.py, and the keeper from simple solids.
## Forward is +X. The parts called here: "body", "head", "arm_*", "leg_*", "spin"; models also have
## "fore_*" (elbows), "shin_*" (knees), "cloth_*" (loose cloth), "hair_*" (flames), "float_*" (hovering things),
## "brumbo" and "ray_*" (a beast under a rider, see _ride), "mirror_*" (mirrors of Mirello: face forward and grow when he has a role), "umbrella", "frog", "shards", "tail_*", "wing_*", "hang_*" (legs in the air), "claw_*" and "leg_<number>_*" (legs of a crab).

const MODELS := "res://assets/models/heroes/%s.glb"

## Where the health bar hangs.
var tall := 2.35

var _hero: Heroes.Hero
var _tilt := Node3D.new()
## Above _tilt: what blows do to the hero, on springs. Only the picture moves; where they stand is up to the rules.
var _react := Node3D.new()
## Moved away, leaning (the top goes this way, in radians) and squashed; each with its speed. In the directions of the world.
var _pushed := Vector3.ZERO
var _pushed_speed := Vector3.ZERO
var _lean := Vector3.ZERO
var _lean_speed := Vector3.ZERO
var _squash := 0.0
var _squash_speed := 0.0
var _hop := 0.0
var _hop_speed := 0.0
var _last_way := Vector3.ZERO
## Where the springs hold _react; trembling goes around it.
var _place := Vector3.ZERO
## How far an attack carries the hero forward; less than 0: a shot kicks back.
var _lunge := 0.25
var _parts: Dictionary[String, Node3D] = {}
## Models have one skin on a skeleton: then _parts are joints without a mesh, and the bones follow them. For each bone: its joint, and where the bone is seen from that joint.
var _bones: Skeleton3D
var _follow: Array[Node3D] = []
var _offsets: Array[Transform3D] = []
var _crystal: ShaderMaterial
var _looks: Array[StandardMaterial3D] = []
var _colors: Array[Color] = []
## Trick.DARE: how wide the arms are open.
var _open := 0.0
var _walk := 0.0
var _pace := 0.0
## Time of the flames.
var _fire := randf() * 10.0
var _hit := 0.0
var _swing := 0.0
var _swing_time := 0.3
var _down := 0.0
var _shield: MeshInstance3D
var _aura := Node3D.new()
## A dome of cracked stone, open at the top.
var _plates := Node3D.new()
## Two halves of a pearl shell.
var _shell := Props.shell()


## Clothes of the keeper being built.
var _coat: Color
var _flame: Color

## Trick.CATCH: the beast is gone, she turns over in the air by so much.
var without_mount := false
var spin := 0.0
var _spun := false
## Only this part of the model is seen, with all that hangs from it.
var _only := ""


func _init(hero: Heroes.Hero, coat := Color("#7a3f5c"), flame := Color("#ffc65a"), model := &"") -> void:
	_coat = coat
	_flame = flame
	_hero = hero
	add_child(_react)
	_react.add_child(_tilt)
	var file := MODELS % (model if model else hero.id)
	if ResourceLoader.exists(file):
		var made := (load(file) as PackedScene).instantiate()
		_take_sculpture(made, made.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D)
	else:
		_make_latarnik()
	_make_aura(hero.level)
	_shield = Props.bubble(Color.WHITE, 1.35)
	_shield.position.y = 1.1
	_shield.visible = false
	add_child(_shield)
	_plates.add_child(Props.dome(1.35))
	_plates.position.y = 0.1
	_shell.visible = false
	add_child(_shell)
	_plates.visible = false
	add_child(_plates)


static func _glowing() -> StandardMaterial3D:
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.vertex_color_use_as_albedo = true
	glow.vertex_color_is_srgb = true
	glow.albedo_color = Color(1.35, 1.2, 1.1)
	glow.cull_mode = BaseMaterial3D.CULL_DISABLED  # wings too
	return glow


## One skin for the whole body, bent by bones; its materials are made here, so that a hit can light them up.
func _take_sculpture(model: Node, bones: Skeleton3D) -> void:
	_tilt.add_child(model)
	_bones = bones
	var skin := _look(Color.WHITE)
	_colors[-1] = Color.BLACK
	skin.emission = Color.BLACK
	skin.metallic_specular = 0.2
	skin.cull_mode = BaseMaterial3D.CULL_DISABLED
	skin.vertex_color_use_as_albedo = true
	skin.vertex_color_is_srgb = true
	var glow := _glowing()
	_crystal = ShaderMaterial.new()
	_crystal.shader = preload("res://src/battle/fx/crystal.gdshader")
	tall = 0.0
	for node: Node in model.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		for k: int in part.mesh.get_surface_count():
			part.set_surface_override_material(k, {"crystal": _crystal, "glow": glow}.get(part.mesh.surface_get_material(k).resource_name, skin) as Material)
		if part.name == "skin":
			tall = part.get_aabb().end.y + 0.35
	for i: int in bones.get_bone_count():
		var rest := bones.get_bone_global_rest(i)
		var up := bones.get_bone_parent(i)
		var joint := Node3D.new()
		joint.position = rest.origin - (bones.get_bone_global_rest(up).origin if up >= 0 else Vector3.ZERO)
		joint.set_meta("rest", joint.position.y)
		(_follow[up] if up >= 0 else _tilt).add_child(joint)
		_parts[bones.get_bone_name(i)] = joint
		_follow.append(joint)
		_offsets.append(Transform3D(rest.basis, Vector3.ZERO))


func _bend() -> void:
	if _bones == null:
		return
	var places: Array[Transform3D] = []
	for i: int in _follow.size():
		var up := _bones.get_bone_parent(i)
		places.append((places[up] if up >= 0 else Transform3D.IDENTITY) * _follow[i].transform)
		_bones.set_bone_global_pose(i, places[i] * _offsets[i])


## A rider on a beast. Both float as one; her knees bend so that her feet stay on its back, her waist keeps the balance.
func _ride() -> void:
	var strike := sin(_swing * PI)
	var awake := 1.0 - 0.9 * _down
	var swim := _fire * 2.2 + _walk * 0.55
	var roll := (0.045 * sin(_fire * 1.7) + 0.085 * _pace * sin(_walk * 0.5)) * awake
	var pitch := (0.03 * sin(_fire * 1.3) + 0.05 * _pace + 0.05 * _pace * sin(_walk * 0.5 + 1.0) - 0.12 * strike) * awake
	_tilt.rotation.z = 0.0
	for part: String in _parts:  # the beast: a wave that goes from its head to its tail and to the ends of its fins
		var side := 1.0 if part.ends_with("l") else -1.0
		if part.begins_with("ray_tail"):
			var at := part.unicode_at(part.length() - 1) - 48
			_parts[part].rotation.z = sin(swim - 0.9 - at * 0.8) * (0.07 + 0.09 * _pace) * awake + strike * 0.10
			_parts[part].rotation.y = sin(swim * 0.5 - at * 0.6) * 0.06 * awake
		elif part.begins_with("ray_tip"):
			_parts[part].rotation.x = -side * (sin(swim - 1.0) * (0.14 + 0.16 * _pace) + 0.25 * strike) * awake
		elif part.begins_with("ray_"):
			_parts[part].rotation.x = -side * (sin(swim) * (0.07 + 0.12 * _pace) + 0.04 + 0.15 * strike) * awake
		elif part.begins_with("arm"):  # open to both sides, like on a rope; the right one is thrown forward with a blow
			var lead := strike * (1.0 if side < 0.0 else 0.35)
			_parts[part].rotation = Vector3(roll * 1.8 + side * (0.05 * sin(_fire * 1.9 + side) - 0.10 * _pace), side * 0.10 * sin(_fire * 1.4) + 0.45 * lead,
				0.06 * sin(_fire * 2.3 + side) + 0.50 * lead + _lean.length() * 1.2)
		elif part.begins_with("fore"):
			_parts[part].rotation = Vector3(0.0, 0.0, 0.10 * sin(_fire * 2.3 + side - 0.7) - 0.25 * strike)
	var mount := _parts["brumbo"]
	var hover := (0.02 + 0.05 * _pace + 0.018 * sin(_fire * 1.8)) * (1.0 - _down)
	mount.transform = Transform3D(Basis.from_euler(Vector3(roll, 0.0, pitch)), Vector3(0.0, mount.get_meta("rest") + hover, 0.0))
	# she stands in the space of its back, lower when she goes fast or strikes
	var rest := Vector3(0.0, _parts["body"].get_meta("rest") - mount.get_meta("rest"), 0.0)
	var dip := Vector3(0.03 * strike - 0.02 * _pace, -(0.022 + 0.022 * sin(_fire * 1.8 - 0.8) + 0.035 * _pace * (1.0 + 0.5 * sin(_walk * 0.5)) + 0.05 * strike), 0.0)
	_parts["body"].transform = mount.transform * Transform3D(Basis.IDENTITY, rest + dip)
	_parts["waist"].rotation = Vector3(-roll * 1.5, 0.05 * sin(_fire * 1.4) + 0.12 * strike, -pitch * 1.1 - 0.05 * _pace - 0.12 * strike)
	_parts["head"].rotation = Vector3(-roll * 0.5, 0.06 * sin(_fire * 0.9), 0.20 + 0.05 * _pace + 0.04 * sin(_fire * 1.9) + 0.15 * strike)  # chin up, she laughs at the storm
	for side: String in ["l", "r"]:  # two bones from the hip to the same place on the back
		var thigh := Vector2(_parts["shin_" + side].position.x, _parts["shin_" + side].position.y)
		var calf := Vector2(_parts["foot_" + side].position.x, _parts["foot_" + side].position.y)
		var way := thigh + calf - Vector2(dip.x, dip.y)
		var far := minf(way.length(), thigh.length() + calf.length() - 0.001)
		var up := way.angle() + acos(clampf((thigh.length_squared() + far * far - calf.length_squared()) / (2.0 * thigh.length() * far), -1.0, 1.0))
		var down := (way - Vector2.from_angle(up) * thigh.length()).angle() - calf.angle()
		up -= thigh.angle()
		_parts["leg_" + side].rotation = Vector3(0.0, 0.0, up)
		_parts["shin_" + side].rotation = Vector3(0.0, 0.0, down - up)
		_parts["foot_" + side].rotation = Vector3(0.0, 0.0, -down)


## The player with their lantern.
static func keeper(coat: Color, flame: Color) -> HeroBody:
	var hero := Heroes.Hero.new()
	hero.id = &"latarnik"
	hero.speed = 6.0
	return HeroBody.new(hero, coat, flame)


## Moves the parts. `moving` = meters per second, along the ground.
func animate(delta: float, fighter: BattleSim.Fighter, moving: Vector2) -> void:
	_pace = lerpf(_pace, clampf(moving.length() / _hero.speed, 0.0, 1.3), 1.0 - exp(-12.0 * delta))
	_fire += delta
	_walk += delta * (3.0 + _pace * _hero.speed * 1.4)
	_hit = maxf(0.0, _hit - delta * 6.0)
	_swing = maxf(0.0, _swing - delta / _swing_time)
	rotation.y = lerp_angle(rotation.y, -fighter.facing.angle(), 1.0 - exp(-18.0 * delta))
	var step := sin(_walk) * _pace
	for part: String in _parts:
		var side := 1.0 if part.ends_with("l") else -1.0
		var i := part.unicode_at(part.length() - 1)
		if part.begins_with("leg") and part[4].is_valid_int():  # a crab: feet go in turns, sideways legs turn and lift
			var turn := _walk * 1.4 + part.unicode_at(4) * 2.1 + side * 1.5
			_parts[part].rotation.y = sin(turn) * 0.38 * _pace
			_parts[part].rotation.x = maxf(0.0, cos(turn)) * side * 0.35 * _pace
		elif part.begins_with("leg"):
			_parts[part].rotation.z = step * side * (0.35 if _parts.has("gown_f") else 1.0) * (0.8 if "front" not in part else -0.8)
		elif part.begins_with("arm"):
			var strike := sin(_swing * PI)
			_parts[part].rotation.z = -step * side * 0.6 + strike * 2.0 + _lean.length() * 2.2  # a blow throws them up
			_parts[part].rotation.y = strike * side * -0.5
			_open = lerpf(_open, 1.0 if fighter.dare > 0.0 else 0.0, 1.0 - exp(-14.0 * delta))
			_parts[part].rotation.x = -side * 1.25 * _open  # arms wide open: hit me
		elif part.begins_with("shin"):  # a knee bends when its leg swings forward
			_parts[part].rotation.z = -maxf(0.0, cos(_walk) * side) * _pace * 1.1
		elif part.begins_with("fore"):
			_parts[part].rotation.z = _pace * 0.35 - sin(_swing * PI) * 0.5
		elif part.begins_with("cloth"):
			var back := 1.0 if part.trim_prefix("cloth_").begins_with("b") else 0.35
			_parts[part].rotation.z = -back * (_pace * 0.55 + sin(_walk * 2.0 + side) * (0.03 + 0.10 * _pace)) - (maxf(0.0, step * side) * -0.5 if back < 1.0 else 0.0)
			_parts[part].rotation.x = sin(_walk * 1.3 + side * 2.0) * 0.04 - side * 0.10 * _pace
		elif part.begins_with("hair"):
			_parts[part].scale = Vector3(1.0, 1.0 + 0.16 * sin(_fire * 9.0 + i * 1.9) + 0.07 * sin(_fire * 23.0 + i), 1.0)
			_parts[part].rotation.z = _pace * 0.45 + 0.09 * sin(_fire * 7.0 + i * 2.3)
			_parts[part].rotation.x = 0.08 * sin(_fire * 5.5 + i * 1.3)
		elif part.begins_with("tress"):  # hair that floats: under water, or in a slow wind
			_parts[part].rotation.z = 0.05 * sin(_fire * 1.7 + i * 1.1) + _pace * 0.16
			_parts[part].rotation.y = 0.06 * sin(_fire * 1.3 + i * 1.9)
			_parts[part].rotation.x = 0.04 * sin(_fire * 2.1 + i * 0.7)
		elif part.begins_with("tail"):
			_parts[part].rotation.y = sin(_walk * 0.7 + i * 0.9) * (0.12 + 0.06 * _pace)
			_parts[part].rotation.z = sin(_fire * 3.4 + i * 1.7) * 0.07 + _pace * 0.14
		elif part.begins_with("wing"):  # the lower pair follows the upper one
			var late := 0.9 if part.begins_with("wing_b") else 0.0
			var beat := sin(_fire * 7.0 + _walk * 0.5 - late)
			_parts[part].rotation.y = side * (0.12 + 0.34 * beat + 0.22 * _pace + 0.5 * sin(_swing * PI))
			_parts[part].rotation.x = side * 0.12 * beat
		elif part.begins_with("pinion"):  # great slow wings: a cloak that breathes, thrown open by a blow or a run
			var open := 0.30 * sin(_swing * PI) + 0.16 * _pace
			_parts[part].rotation.y = side * (0.05 * sin(_fire * 1.6) - open)
			_parts[part].rotation.x = side * (0.045 * sin(_fire * 1.6 + 0.6) + open * 0.9)
			_parts[part].rotation.z = -0.14 * _pace
		elif part.begins_with("aurora"):  # curtains of light in a wind nobody else can feel
			_parts[part].rotation.y = side * (0.10 * sin(_fire * 1.3 + side * 0.4) + 0.20 * _pace + 0.35 * sin(_swing * PI))
			_parts[part].rotation.x = side * 0.07 * sin(_fire * 1.9 + side)
			_parts[part].position.y = _parts[part].get_meta("rest") + sin(_fire * 1.5 + side) * 0.03
		elif part.begins_with("hang"):
			_parts[part].rotation.z = -0.5 * _pace + sin(_fire * 2.4 + side) * 0.09
		elif part.begins_with("claw"):  # the raised claw slams down, the low one jabs
			var slam := sin(_swing * PI)
			_parts[part].rotation.z = (-1.15 if side < 0.0 else 0.45) * slam + sin(_fire * 2.1 + side) * 0.05 + sin(_walk) * 0.06 * _pace
			_parts[part].rotation.y = side * (0.07 * sin(_fire * 1.6) - 0.35 * slam)
		elif part == "umbrella":  # swings down in front with an attack
			_parts[part].rotation.z = -1.3 * sin(_swing * PI) + 0.14 * _pace + sin(_fire * 1.7) * 0.03
			_parts[part].rotation.x = sin(_fire * 1.1) * 0.03
		elif part == "halo":  # a ring of light behind the shoulders
			_parts[part].rotation.x += delta * (0.5 + 2.5 * fighter.streak)
			_parts[part].scale = Vector3.ONE * (1.0 + sin(_fire * 2.6) * 0.03 + 0.1 * fighter.streak + 0.25 * _open)
		elif part.begins_with("gown"):  # a long dress: each side sways out on its own, the back flies when she runs
			var which := part.trim_prefix("gown_")
			var sway := sin(_walk * 1.2 + i * 1.7) * (0.03 + 0.07 * _pace)
			_parts[part].rotation.z = {"f": 0.10 * _pace + absf(step) * 0.22 + sway * 0.5, "b": -0.30 * _pace - absf(sway)}.get(which, -0.16 * _pace)
			_parts[part].rotation.x = {"l": -0.05 - sway, "r": 0.05 - sway}.get(which, sway * 0.6)
		elif part.begins_with("coil"):  # a serpent: rolled up when it stands, a running wave when it goes
			var at := part.trim_prefix("coil_").to_int()
			var rolled := -1.35 if at == 0 else 0.62
			if _parts.has("arm_l"):  # a looser one, so that the fin at its end is seen
				rolled = -1.5 if at == 0 else 0.46
			var wave := sin(_walk * 1.1 - at * 0.85) * (0.34 + at * 0.045)
			_parts[part].rotation.y = lerpf(rolled + sin(_fire * 1.1 - at * 0.5) * 0.03, wave, clampf(_pace * 1.6, 0.0, 1.0))
		elif part.begins_with("neck"):  # draws back and strikes
			var at := part.trim_prefix("neck_").to_int()
			var bite := sin(_swing * PI)
			if _parts.has("arm_l"):  # a diva does not bite, she only leans into the note
				bite *= 0.22
			_parts[part].rotation.z = [0.25, -0.55, -0.75, 0.2][mini(at, 3)] * bite + sin(_fire * 1.5 - at * 0.8) * 0.035 - _lean.length() * 0.3 - 0.08 * _pace
			_parts[part].rotation.y = sin(_fire * 1.1 - at * 0.7) * 0.05
			_parts[part].rotation.x = 0.0
			if _down > 0.0 and _last_way:  # the last blow throws the neck over, the coils stay
				var over := Vector3.UP.cross(_last_way.rotated(Vector3.UP, -rotation.y)).normalized()
				_parts[part].basis = Basis(over, 0.5 * (1.0 - (1.0 - _down) * (1.0 - _down))) * _parts[part].basis
		elif part == "hood":  # opens before a bite
			_parts[part].scale = Vector3(1.0, 1.0 + 0.10 * sin(_swing * PI), 1.0 + 0.03 * sin(_fire * 1.8) + 0.28 * sin(_swing * PI))
		elif part == "shards":  # Passives.FROZEN: the more pain waits in the ice, the bigger they are
			var size := 0.72 + 0.75 * clampf(fighter.frozen / 200.0, 0.0, 1.3)
			_parts[part].scale = _parts[part].scale.lerp(Vector3.ONE * size, 1.0 - exp(-9.0 * delta))
		elif part == "frog":  # holds on, but every blow makes it hop
			_parts[part].position.y = _parts[part].get_meta("rest") + sin(_swing * PI) * 0.22 + absf(sin(_walk)) * 0.05 * _pace
		elif part == "fan":  # stolen crystals on her back
			_parts[part].rotation.z = -_pace * 0.10 + sin(_fire * 1.9) * 0.025 - sin(_swing * PI) * 0.16
			_parts[part].rotation.x = sin(_walk) * 0.05 * _pace
		elif part.begins_with("mirror"):  # always with the face to the front; Passives.ROLE: they shine up when there is something to play
			var size := 1.0 + (0.22 + 0.05 * sin(_fire * 6.0)) * float(fighter.role != null) + 0.3 * sin(_swing * PI)
			_parts[part].position.y = _parts[part].get_meta("rest") + sin(_fire * 1.9 + i * 2.1) * 0.06
			_parts[part].rotation.y = sin(_fire * 1.1 + i * 1.7) * 0.28
			_parts[part].rotation.x = sin(_fire * 0.9 + i) * 0.10
			_parts[part].scale = _parts[part].scale.lerp(Vector3.ONE * size, 1.0 - exp(-9.0 * delta))
		elif part.begins_with("float"):
			_parts[part].position.y = _parts[part].get_meta("rest") + sin(_fire * 3.0) * 0.035
			_parts[part].rotation.y += delta * 1.6
	_aura.rotation.y += delta * 2.2
	if _parts.has("spin"):
		_parts["spin"].rotation.y += delta * 3.0
	_parts["body"].position.y = _parts["body"].get_meta("rest") + absf(cos(_walk)) * 0.10 * _pace + sin(_walk * 0.5) * 0.03
	var stunned := fighter.stun > 0.0
	_tilt.rotation.z = -_pace * 0.16 - sin(_swing * PI) * (0.25 if _lunge > 0.0 else -0.12)
	if _parts.has("coil_0"):  # a serpent stays on the ground, only its neck leans
		_tilt.rotation.z = 0.0
		_parts["body"].position.y = _parts["body"].get_meta("rest")
	_tilt.position.x = sin(_swing * PI) * _lunge
	if _parts.has("aurora_l") or _parts.has("pinion_l"):  # they do not touch the ground
		_tilt.position.y = (0.13 if _parts.has("aurora_l") else 0.04) * (1.0 - _down) + sin(_fire * 1.8) * 0.03 * (1.0 - _down)
	_feel(delta, fighter.alive())
	_tilt.rotation.x = sin(_walk * 3.0) * 0.12 if stunned else 0.0
	if fighter.casting >= 0:
		_tilt.scale = _tilt.scale.lerp(Vector3(1.12, 0.88, 1.12), 1.0 - exp(-20.0 * delta))
	else:
		_tilt.scale = _tilt.scale.lerp(Vector3.ONE, 1.0 - exp(-14.0 * delta))
	if not fighter.alive():
		_down = minf(1.0, _down + delta * 2.5)
	_shield.visible = fighter.shield > 0.0
	if fighter.shield_skill and _shield.visible:
		var tint := Elements.COLORS[fighter.shield_skill.element] if fighter.shield_skill.element else Color("#ffd27a")
		(_shield.material_override as ShaderMaterial).set_shader_parameter("color", tint)
	elif _shield.visible:  # Passives.SPILL: healing that did not fit
		(_shield.material_override as ShaderMaterial).set_shader_parameter("color", Elements.COLORS[Elements.Kind.WATER])
	var rock := _shield.visible and fighter.shield_skill != null and (fighter.shield_skill.element == Elements.Kind.EARTH or (fighter.shield_skill.trick == Skill.Trick.LUCKY and fighter.shield > fighter.shield_skill.damage))
	_plates.visible = rock
	_shell.visible = _shield.visible and not rock and fighter.shield_skill != null and fighter.shield_skill.element == Elements.Kind.WATER
	if rock or _shell.visible:
		_shield.visible = false
	if rock:
		_plates.rotation.y += delta * 0.8
	if _shell.visible:
		_shell.global_rotation = Vector3(0, sin(_walk * 0.6) * 0.15, 0)  # one half on each side, seen from the camera
	_shield.scale = Vector3.ONE * (1.0 + sin(_walk * 1.7) * 0.03)
	if _parts.has("brumbo"):
		_ride()
		if without_mount:
			_parts["brumbo"].transform = Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.UP)
	if _only:
		_parts["body" if _only == "brumbo" else "brumbo"].transform = Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.UP * 0.4)
	if spin != 0.0 or _spun:  # only after a somersault: the rest of the time _bend() holds _react
		_spun = spin != 0.0
		_react.rotation.z = spin
		_react.position = Vector3(sin(spin), 1.0 - cos(spin), 0.0) * 1.1
	_bend()
	_shine()


func show_only(part: String) -> void:
	_only = part


## Lit up by a hit.
func _shine() -> void:
	for i: int in _looks.size():
		_looks[i].emission = _colors[i].lerp(Color.WHITE, _hit)
		_looks[i].emission_energy_multiplier = lerpf(_looks[i].get_meta("glow"), 1.6, _hit)
	if _crystal:
		_crystal.set_shader_parameter("hit", _hit * 0.8)


func strike(seconds := 0.3, lunge := 0.25) -> void:
	_swing = 1.0
	_lunge = lunge
	_swing_time = seconds


func flash(strength := 1.0) -> void:
	_hit = maxf(_hit, strength)


## A blow from somewhere: they are thrown that way, bend and are squashed, and come back on springs.
func take(way: Vector2, weight: Impact.Weight, blocked := false) -> void:
	var to := Vector3(way.x, 0, way.y)
	_last_way = to
	var power: float = [0.3, 0.62, 1.0, 1.5][weight] * (0.35 if blocked else 1.0)
	_pushed_speed = to * 7.0 * power
	_lean_speed = to * 9.0 * power
	_squash_speed = 5.5 * power
	if weight >= Impact.Weight.HEAVY and not blocked:
		_hop_speed = 3.2 if weight == Impact.Weight.HEAVY else 5.0
	_feel(0.03, _down == 0.0)  # bent at once: this is what is seen while the fight stands still
	_bend()
	_shine()


## Where the body is now, on the ground: they may lie a little away from their place.
func middle() -> Vector3:
	var at := _react.to_global(Vector3.UP * tall * 0.45)
	return Vector3(at.x, 0, at.z)


## The last blow: however small it was, it throws them over.
func fall() -> void:
	take(Vector2(_last_way.x, _last_way.z), Impact.Weight.HUGE)


## The fight stands still: whoever was hit trembles. They are white only for a moment, so that the blow can be seen.
func quiver(time: float, delta: float, weight: Impact.Weight) -> void:
	_hit = maxf(0.0, _hit - delta * 14.0)
	_shine()
	var aside := _last_way.cross(Vector3.UP).rotated(Vector3.UP, -rotation.y)
	_react.position = _place + (aside * sin(time * 110.0) * 0.6 + Vector3(sin(time * 83.0), 0, 0) * 0.4) * (0.02 + 0.03 * weight)


func _feel(delta: float, alive: bool) -> void:
	var left := minf(delta, 0.1)
	while left > 0.0:  # small steps, so that springs are the same at every frame rate
		var dt := minf(left, 1.0 / 120.0)
		left -= dt
		_pushed_speed += (-_pushed * 190.0 - _pushed_speed * 17.0) * dt
		_pushed += _pushed_speed * dt
		_lean_speed += (-_lean * 210.0 - _lean_speed * 15.0) * dt
		_lean += _lean_speed * dt
		_squash_speed += (-_squash * 420.0 - _squash_speed * 20.0) * dt
		_squash += _squash_speed * dt
		_hop_speed -= 22.0 * dt
		_hop = maxf(0.0, _hop + _hop_speed * dt)
		if _hop == 0.0:
			_hop_speed = maxf(0.0, _hop_speed)
	var lean := _lean
	var away := _pushed
	if not alive:  # falls the way of the last blow
		var to := _last_way if _last_way != Vector3.ZERO else Basis(Vector3.UP, rotation.y) * Vector3.LEFT
		var part := 1.0 - (1.0 - _down) * (1.0 - _down)  # quick at first: the blow goes on into the fall
		lean = _lean.lerp(to * 1.5, part)
		away = _pushed.lerp(to * 0.7 + Vector3.UP * 0.4, part)  # lies on the ground, not in it
	if _parts.has("coil_0"):
		lean = _lean * 0.35
		away = _pushed.lerp(_last_way * 0.6, 1.0 - (1.0 - _down) * (1.0 - _down))
	var turn := Basis(Vector3.UP, -rotation.y)  # from the world to the hero
	lean = turn * lean
	_place = turn * away + Vector3.UP * _hop
	_react.position = _place
	_react.basis = (Basis(Vector3.UP.cross(lean).normalized(), lean.length()) if lean.length() > 0.001 else Basis.IDENTITY) * Basis.from_scale(Vector3(1.0 + _squash, 1.0 - _squash, 1.0 + _squash))
	if alive and _parts.has("head"):  # the head is late
		_parts["head"].rotation = Vector3(-lean.z, 0, lean.x) * 0.9


## In a bush: the player still sees their own hero, only paler.
func fade(amount: float) -> void:
	for node: Node in _tilt.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).transparency = amount


func _look(color: Color, glow := 0.0) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	look.roughness = 0.9
	look.emission_enabled = true
	look.emission = color
	look.emission_energy_multiplier = glow
	look.set_meta("glow", glow)
	_looks.append(look)
	_colors.append(color)
	return look


func _joint(part: String, at: Vector3, parent := "") -> Node3D:
	var node := Node3D.new()
	node.position = at
	node.set_meta("rest", at.y)
	(_parts[parent] if parent else _tilt).add_child(node)
	_parts[part] = node
	return node


func _solid(where: Node3D, mesh: Mesh, at: Vector3, look: Material, turn := Vector3.ZERO, size := Vector3.ONE) -> void:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = look
	m.position = at
	m.rotation = turn
	m.scale = size
	where.add_child(m)


static func _box(x: float, y: float, z: float) -> BoxMesh:
	var mesh := BoxMesh.new()
	mesh.size = Vector3(x, y, z)
	return mesh


static func _cone(low: float, high: float, tall: float, sides := 6) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.bottom_radius = low
	mesh.top_radius = high
	mesh.height = tall
	mesh.radial_segments = sides
	mesh.rings = 1
	return mesh


static func _ball(radius: float, sides := 7) -> SphereMesh:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = sides
	mesh.rings = 3
	return mesh


## Lantern flames that circle a hero scanned many times: one for each level above the first; at the top also a ring.
func _make_aura(level: int) -> void:
	add_child(_aura)
	var gold := StandardMaterial3D.new()
	gold.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gold.albedo_color = Color(2.2, 1.5, 0.6)
	for i: int in level - 1:
		var a := i * TAU / maxf(1.0, level - 1.0)
		_solid(_aura, _ball(0.09, 6), Vector3(cos(a) * 1.05, 1.3, sin(a) * 1.05), gold, Vector3.ZERO, Vector3(1, 1.7, 1))
	if level >= 5:
		var ring := TorusMesh.new()
		ring.inner_radius = 0.95
		ring.outer_radius = 1.02
		ring.rings = 28
		ring.ring_segments = 4
		_solid(_aura, ring, Vector3(0, 0.12, 0), gold)
	for node: Node in _aura.get_children():
		(node as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The player on an expedition: a small figure in a wide hooded coat, with a lantern on a hooked stick.
func _make_latarnik() -> void:
	var coat := _look(_coat)
	var lining := _look(Color("#3a2a4c"))
	var scarf := _look(Color("#e0a04a"))
	var skin := _look(Color("#e8c0a0"))
	var glow := _look(_flame, 2.6)
	var body := _joint("body", Vector3(0, 0.6, 0))
	_solid(body, _cone(0.52, 0.2, 0.95, 7), Vector3(0, 0.22, 0), coat)
	_solid(body, _cone(0.27, 0.21, 0.16, 8), Vector3(0, 0.66, 0), scarf)
	_solid(body, _box(0.12, 0.34, 0.1), Vector3(-0.26, 0.5, 0.12), scarf, Vector3(0, 0, -0.5))
	var head := _joint("head", Vector3(0, 0.92, 0), "body")
	_solid(head, _ball(0.24, 8), Vector3(0.05, 0, 0), skin)
	_solid(head, _cone(0.36, 0.02, 0.62, 7), Vector3(-0.08, 0.16, 0), coat, Vector3(0, 0, 0.35))
	for z: float in [-0.09, 0.09]:
		_solid(head, _box(0.04, 0.09, 0.05), Vector3(0.27, 0.0, z), lining)
	var arm := _joint("arm_r", Vector3(0.05, 0.5, 0.3), "body")
	_solid(arm, _cone(0.08, 0.11, 0.45, 5), Vector3(0.16, -0.08, 0), coat, Vector3(0, 0, 1.1))
	_solid(arm, _cone(0.035, 0.03, 1.5, 5), Vector3(0.42, 0.15, 0), lining, Vector3(0, 0, -0.25))
	_solid(arm, _cone(0.13, 0.16, 0.26, 6), Vector3(0.78, 0.62, 0), glow)
	_solid(arm, _cone(0.19, 0.02, 0.14, 6), Vector3(0.78, 0.82, 0), lining)
	var other := _joint("arm_l", Vector3(0, 0.5, -0.3), "body")
	_solid(other, _cone(0.08, 0.11, 0.5, 5), Vector3(0, -0.2, -0.05), coat)
	for s: String in ["l", "r"]:
		var leg := _joint("leg_" + s, Vector3(0, 0.38, -0.15 if s == "l" else 0.15))
		_solid(leg, _cone(0.1, 0.08, 0.38, 5), Vector3(0.02, -0.19, 0), lining)
