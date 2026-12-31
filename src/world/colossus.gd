class_name Colossus
extends Node3D
## The colossus that carries the market: a slow walk on six legs, always in place (the land moves instead).
## Model: tools/blender/make_colossus.py; forward is +X.

const MODEL := preload("res://assets/models/colossus.glb")
const STEP_SECONDS := 5.2
const SWING := 0.27
const LEG := 13.0
## How fast the land has to pass so the feet do not slide.
const SPEED := 4.0 * LEG * SWING / STEP_SECONDS

var _time := 0.0
var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Vector3] = {}


func _ready() -> void:
	var model := MODEL.instantiate() as Node3D
	add_child(model)
	for node: Node in model.find_children("*", "Node3D", true, false):
		_parts[String(node.name)] = node as Node3D
		_rest[String(node.name)] = (node as Node3D).position
	_pose()


## Puts somebody on its back, between the stalls; `at` in the space of the colossus at rest.
func carry(node: Node3D, at: Vector3) -> void:
	node.position = at - _rest["body"] - _rest["market"]
	_parts["market"].add_child(node)


func _process(delta: float) -> void:
	_time += delta
	_pose()


func _pose() -> void:
	var walk := _time / STEP_SECONDS
	for i: int in 3:
		for side: String in ["l", "r"]:
			# three legs stand while the other three step
			var phase := fposmod(walk + (0.5 if (i % 2 == 0) == (side == "l") else 0.0), 1.0)
			var angle: float
			var lift := 0.0
			if phase < 0.5:
				angle = lerpf(SWING, -SWING, phase * 2.0)
			else:
				var t := (phase - 0.5) * 2.0
				angle = lerpf(-SWING, SWING, smoothstep(0.0, 1.0, t))
				lift = sin(t * PI)
			_parts["leg_%d%s" % [i, side]].rotation.z = angle + lift * 0.22
			_parts["shin_%d%s" % [i, side]].rotation.z = -lift * 0.7
	var beat := walk * TAU * 2.0
	for part: String in ["body", "leg_0l", "leg_0r", "leg_1l", "leg_1r", "leg_2l", "leg_2r"]:
		_parts[part].position.y = _rest[part].y + sin(beat) * 0.22
	_parts["body"].rotation = Vector3(sin(beat * 0.5) * 0.012, 0.0, sin(beat + 0.8) * 0.008)
	_parts["neck"].rotation = Vector3(0.0, sin(_time * 0.31) * 0.10, sin(beat - 0.7) * 0.03)
	_parts["head"].rotation = Vector3(sin(_time * 0.43) * 0.05, sin(_time * 0.31 - 0.6) * 0.16, sin(beat - 1.3) * 0.04)
	_parts["tail"].rotation = Vector3(0.0, sin(_time * 0.6) * 0.16, sin(beat - 0.5) * 0.04)
