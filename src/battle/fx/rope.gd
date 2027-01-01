class_name Rope
extends MeshInstance3D
## Two twisted strands of water between two things. Lives for some seconds, or as long as its end.

const PARTS := 16

var _from: Node3D
var _to: Node3D
var _spot: Vector3
var _lift: float
var _left: float
var _now := 0.0
var _band := ImmediateMesh.new()


## `to` = null: the rope ends in `spot`. `lift` = how far above the origin of `to` it holds.
func _init(from: Node3D, to: Node3D, spot: Vector3, seconds: float, lift := 0.0) -> void:
	_from = from
	_to = to
	_spot = spot
	_left = seconds
	_lift = lift
	mesh = _band
	material_override = Ribbon.look()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(delta: float) -> void:
	_now += delta
	_left -= delta
	_band.clear_surfaces()
	if is_instance_valid(_to) and not _to.is_queued_for_deletion():
		_spot = _to.global_position + Vector3.UP * _lift
	elif _left == INF or _to != null:
		queue_free()
		return
	if _left <= 0.0 or not is_instance_valid(_from):
		queue_free()
		return
	var start := _from.global_position + Vector3.UP * 0.9
	var way := _spot - start
	if way.length() < 0.2:
		return
	var side := way.cross(Ribbon.VIEW).normalized()
	var fade := clampf(_left / 0.15, 0.0, 1.0)
	for strand: int in 3:
		var color: Color = [Color("#1c6fd0"), Color("#49b4ff"), Color("#d8f6ff")][strand]
		color.a = fade * 0.92
		var wide: float = [0.3, 0.15, 0.06][strand]
		_band.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i: int in PARTS + 1:
			var part := float(i) / PARTS
			var turn := sin(part * way.length() * 4.0 - _now * 24.0 + strand * 2.6) * (0.0 if strand == 0 else 0.11) + sin(part * PI) * sin(_now * 9.0) * 0.1
			var at := start + way * part + side * turn + Ribbon.VIEW * strand * 0.03
			for k: float in [-0.5, 0.5]:
				_band.surface_set_color(color)
				_band.surface_add_vertex(at + side * wide * k)
		_band.surface_end()
