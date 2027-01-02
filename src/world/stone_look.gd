class_name StoneLook
extends RefCounted
## Materials of the models made with tools/blender/town_kit.py (the town and the colossus): colours lie on the faces.

static var _looks: Dictionary[String, Material] = {}


static func dress(part: MeshInstance3D) -> void:
	if _looks.is_empty():
		_make()
	for k: int in part.mesh.get_surface_count():
		part.set_surface_override_material(k, _looks.get(part.mesh.surface_get_material(k).resource_name, _looks["paint"]))


## The same for a mesh that will be used many times.
static func dress_mesh(mesh: Mesh) -> void:
	if _looks.is_empty():
		_make()
	for k: int in mesh.get_surface_count():
		var now := mesh.surface_get_material(k)
		if now and _looks.has(now.resource_name):
			mesh.surface_set_material(k, _looks[now.resource_name])


## Makes a part see-through: 0 = solid. GeometryInstance3D.transparency does nothing in the mobile renderer.
static func fade(part: MeshInstance3D, amount: float) -> void:
	if is_equal_approx(amount, float(part.get_meta("faded", 0.0))):
		return
	part.set_meta("faded", amount)
	for k: int in part.mesh.get_surface_count():
		var key := "solid_%d" % k
		if not part.has_meta(key):
			part.set_meta(key, part.get_active_material(k))
		var solid := part.get_meta(key) as BaseMaterial3D
		if solid == null:
			continue
		var now := part.get_surface_override_material(k) as BaseMaterial3D
		if amount <= 0.0:
			part.set_surface_override_material(k, solid)
			continue
		if now == null or now == solid:
			now = solid.duplicate() as BaseMaterial3D
			now.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			now.cull_mode = BaseMaterial3D.CULL_BACK
			part.set_surface_override_material(k, now)
		now.albedo_color.a = (1.0 - amount) if now.shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED else (1.0 - amount) * (1.0 - amount)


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
