class_name Ribbon
extends MeshInstance3D
## A tapering band behind something that moves. Goes out by itself when that thing is gone.

## From the arena to the camera; the band lies flat to it.
const VIEW := Vector3(0.0, 0.83, 0.56)
const STEP := 1.0 / 60.0

var _thing: Node3D
var _lift: Vector3
var _color: Color
var _end: Color
var _wide: float
var _seconds: float
## How long the thing is still followed.
var _left: float
var _spots: Array[Vector3] = []
var _times: Array[float] = []
var _now := 0.0
var _band := ImmediateMesh.new()


func _init(thing: Node3D, color: Color, wide: float, seconds := 0.3, follow := INF, lift := Vector3.ZERO, end := Color.TRANSPARENT) -> void:
	_thing = thing
	_color = color
	_end = end if end.a > 0.0 else color
	_wide = wide
	_seconds = seconds
	_left = follow
	_lift = lift
	mesh = _band
	material_override = look()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


static func look() -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	out.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	out.vertex_color_use_as_albedo = true
	out.vertex_color_is_srgb = true
	out.cull_mode = BaseMaterial3D.CULL_DISABLED
	return out


func _process(delta: float) -> void:
	_now += delta
	_left -= delta
	var here := _left > 0.0 and is_instance_valid(_thing) and not _thing.is_queued_for_deletion() and _thing.is_inside_tree()
	if here and _thing.is_visible_in_tree() and (_times.is_empty() or _now - _times[-1] >= STEP * 0.9):
		_spots.append(_thing.global_position + _lift)
		_times.append(_now)
	while not _times.is_empty() and _now - _times[0] > _seconds:
		_times.remove_at(0)
		_spots.remove_at(0)
	_band.clear_surfaces()
	if _spots.size() > 1:
		_draw_band()
	elif not here:
		queue_free()


func _draw_band() -> void:
	_band.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i: int in _spots.size():
		var way := _spots[mini(i + 1, _spots.size() - 1)] - _spots[maxi(i - 1, 0)]
		var side := way.cross(VIEW).normalized()
		var part := 1.0 - (_now - _times[i]) / _seconds
		var color := _end.lerp(_color, part)
		color.a *= part * 0.85
		for k: float in [-0.5, 0.5]:
			_band.surface_set_color(color)
			_band.surface_add_vertex(_spots[i] + side * _wide * part * k)
	_band.surface_end()
