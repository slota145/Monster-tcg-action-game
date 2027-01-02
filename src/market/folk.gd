class_name Folk
extends Node3D
## People of the market: the merchants (tools/blender/merchants.py) and the rivals (rivals.py) have models like the
## heroes. Forward is +X. They breathe, and when somebody taps them, they greet in their own way.

const ALL: Array[StringName] = [&"fela", &"igielka", &"plotka", &"brasa", &"nacrea", &"szprot", &"mruk", &"pyl", &"cesia", &"jagna", &"oktawia", &"trach", &"trach_brat"]
## How far the left and the right arm go up in a greeting; who is not here throws up both.
## Mruk, Cesia and the brother of the twins have no moving arms at all: they only nod.
const WAVE: Dictionary[StringName, Vector2] = {
	&"nacrea": Vector2(0.5, 0.0),  # the spyglass stays where it is
	&"szprot": Vector2(0.15, 0.55),
	&"pyl": Vector2(0.0, 0.3),  # a book lies on the left hand
	&"jagna": Vector2(0.1, 0.18),  # a burning torch near the hair
	&"oktawia": Vector2(0.6, 0.0),  # the staff stays on the ground
	&"trach": Vector2(0.3, 0.1),
}
## The second of the twins stands beside the first one.
const TWIN := &"trach_brat"

var _models: Array[HeroBody] = []
var _pose := BattleSim.Fighter.new()


func _init(who: StringName) -> void:
	_pose.health = 1.0
	_add(who, Vector3.ZERO)
	if who == &"trach":
		_models[0].position.z = 0.42
		_add(TWIN, Vector3(-0.12, 0.0, -0.42))


func _add(who: StringName, at: Vector3) -> void:
	var model := HeroBody.folk(who)
	model.greeting = WAVE.get(who, Vector2.ONE)
	model.position = at
	_models.append(model)
	add_child(model)


func _process(delta: float) -> void:
	for model: HeroBody in _models:
		model.animate(delta, _pose, Vector2.ZERO)


func wave() -> void:
	for model: HeroBody in _models:
		model.strike(0.9, 0.0)


func alone() -> bool:
	return _models.size() == 1


## How high the face is.
func face() -> float:
	return _models[0].part_height("head")
