class_name KingdomView
extends LandView
## What the views of all kingdoms share: the model in tiles, the first look from above, the leg of the colossus with the ladder.

const FLIGHT := 4.6

## The camera comes back right through it, so until then it is not there.
var _leg: MeshInstance3D
var _flight := 0.0
## Things seen only from afar, during the first look.
var _horizon: MeshInstance3D


## The first look: what the kingdom is known for, then back to the keeper.
func fly_in() -> void:
	_flight = FLIGHT
	_horizon.visible = true
	_move_camera(0.0)


func flying() -> bool:
	return _flight > 0.0


func skip_flight() -> void:
	_flight = minf(_flight, 0.6)


func show_state(delta: float, part: float) -> void:
	_flight = maxf(0.0, _flight - delta)
	super(delta, part)
	_horizon.visible = _flight > 0.0
	var foot := sim.rocks[0]  # always the first one
	StoneLook.fade(_leg, smoothstep(0.0, 0.7, _flight) if _flight > 0.0 else move_toward(float(_leg.get_meta("faded", 0.0)), 0.72 if _hides(foot, 13.0) else 0.0, delta * 3.5))
	_leg.visible = _flight < 0.7


## Does something tall that stands there hide the keeper?
func _hides(what: Vector3, reach: float) -> bool:
	var behind := what.y - sim.at.y
	return absf(sim.at.x - what.x) < what.z + 1.2 and behind > 1.0 and behind < reach


## Tiles go straight to the scene, other parts wait in _things.
func _load_model(model: Node) -> void:
	for node: Node in model.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		StoneLook.dress_mesh(part.mesh)
		if String(part.name).begins_with("tile_"):
			part.owner = null
			part.get_parent().remove_child(part)
			add_child(part)
		else:
			_things[String(part.name)] = part.mesh
	model.free()


func _put_leg() -> void:
	_leg = _thing("leg", Vector2(sim.rocks[0].x, sim.rocks[0].y), 1.0)


func _put_horizon(what: String) -> void:
	_horizon = _thing(what, Vector2.ZERO, 1.0)
	_horizon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_horizon.visible = false


func _put_lamps() -> void:
	for lamp: Vector3 in sim.lamps:
		var at := Vector2(lamp.x, lamp.y)
		_thing("lamp", at, 1.0)
		_lamps.append([_thing("lamp_light", at, 1.0), _lamp_light(at, 2.6, 7.0, 3.0)])


func _lamp_light(at: Vector2, up: float, reach: float, energy: float) -> OmniLight3D:
	var light := OmniLight3D.new()
	light.light_color = Color("#ffa550")
	light.light_energy = energy
	light.omni_range = reach
	light.position = to_3d(at, up) + Vector3(0.8, 0, 0)
	add_child(light)
	return light


## Tufts where one is not heard, and single ones from `more` (x, y, size).
func _tufts(what: String, more: Array[Vector3]) -> void:
	var spots := more.duplicate()
	for bush: Vector3 in sim.bushes:
		for i: int in 16:
			var off := Vector2.from_angle(i * 2.4) * sqrt(i / 16.0) * bush.z
			spots.append(Vector3(bush.x + off.x, bush.y + off.y, 1.5))
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _things[what]
	many.instance_count = spots.size()
	for i: int in spots.size():
		many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, _dice.randf() * TAU).scaled(Vector3.ONE * spots[i].z), to_3d(Vector2(spots[i].x, spots[i].y), -0.04)))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## Small lights that drift in the air around the keeper.
func _drifting(color: Color) -> CPUParticles3D:
	var bits := _particles(color, 46, 0.05)
	bits.one_shot = false
	bits.lifetime = 4.0
	bits.preprocess = 3.0
	bits.local_coords = false
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	bits.emission_box_extents = Vector3(13, 0.2, 9)
	bits.direction = Vector3(0.3, 1, 0)
	bits.spread = 20.0
	bits.gravity = Vector3(0.1, 0.25, 0)
	bits.initial_velocity_min = 0.5
	bits.initial_velocity_max = 1.4
	add_child(bits)
	bits.emitting = true
	return bits
