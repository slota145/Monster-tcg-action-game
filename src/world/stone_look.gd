class_name StoneLook
extends RefCounted
## Materials of the models made with tools/blender/town_kit.py (the town and the colossus): colours lie on the faces.

static var _looks: Dictionary[String, Material] = {}


static func dress(part: MeshInstance3D) -> void:
	if _looks.is_empty():
		_make()
	for k: int in part.mesh.get_surface_count():
		part.set_surface_override_material(k, _looks.get(part.mesh.surface_get_material(k).resource_name, _looks["paint"]))


static func _make() -> void:
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 0.95
	paint.metallic_specular = 0.15
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.vertex_color_use_as_albedo = true
	glow.vertex_color_is_srgb = true
	glow.albedo_color = Color(1.5, 1.35, 1.2)
	glow.cull_mode = BaseMaterial3D.CULL_DISABLED
	var water := ShaderMaterial.new()
	water.shader = preload("res://src/world/fall.gdshader")
	_looks = {"paint": paint, "glow": glow, "water": water}
