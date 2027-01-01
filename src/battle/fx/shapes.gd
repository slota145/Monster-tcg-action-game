class_name Shapes
extends RefCounted
## Meshes of shots and effects, made once and shared.

static var _made: Dictionary[String, Mesh] = {}


static func _keep(named: String, make: Callable) -> Mesh:
	if not _made.has(named):
		_made[named] = make.call()
	return _made[named]


## Flat-shaded triangles; the normals do not matter, everything here glows.
static func _mesh(points: PackedVector3Array, uvs := PackedVector2Array(), colors := PackedColorArray()) -> ArrayMesh:
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	if not uvs.is_empty():
		data[Mesh.ARRAY_TEX_UV] = uvs
	if not colors.is_empty():
		data[Mesh.ARRAY_COLOR] = colors
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
	return mesh


## Points to +X, from -0.5 to 0.5, with a wide spot at `belly`.
static func spindle(wide := 0.3, belly := 0.15, flat := 1.0) -> Mesh:
	return _keep("spindle%s%s%s" % [wide, belly, flat], func() -> Mesh:
		var points := PackedVector3Array()
		for i: int in 4:
			var a := Vector3(belly, sin(i * PI * 0.5) * wide * flat, cos(i * PI * 0.5) * wide)
			var b := Vector3(belly, sin((i + 1) * PI * 0.5) * wide * flat, cos((i + 1) * PI * 0.5) * wide)
			points.append_array([Vector3(0.5, 0, 0), a, b, Vector3(-0.5, 0, 0), b, a])
		return _mesh(points))


## A thin moon lying on the ground plane, its back to +X.
static func moon(half := 1.9, fat := 0.42) -> Mesh:
	return _keep("moon%s%s" % [half, fat], func() -> Mesh:
		var points := PackedVector3Array()
		var colors := PackedColorArray()
		var turns := 16
		var outer := Color.WHITE
		var deep := Color(0.55, 0.62, 0.72)  # the back of the blade
		for i: int in turns:
			var spots: Array[Vector3] = []
			for j: int in 2:
				var part := float(i + j) / turns
				var a := lerpf(-half, half, part)
				var thick := sin(part * PI) * fat
				spots.append(Vector3(cos(a), 0, sin(a)))
				spots.append(Vector3(cos(a) * (1.0 - thick), 0.0, sin(a) * (1.0 - thick)))
			var up := Vector3.UP * 0.12
			for side: float in [1.0, -1.0]:
				points.append_array([spots[0], spots[2], spots[1] + up * side, spots[2], spots[3] + up * side, spots[1] + up * side])
				colors.append_array([outer, outer, deep, outer, deep, deep])
		return _mesh(points, PackedVector2Array(), colors))


## A breaking wave that runs to +X, one meter of half width along Z, about 1 high; UV.y = 0 on the crest.
static func wave() -> Mesh:
	return _keep("wave", func() -> Mesh:
		var side: Array[Vector2] = [Vector2(-0.95, 0.0), Vector2(-0.6, 0.35), Vector2(-0.25, 0.75), Vector2(0.1, 1.0), Vector2(0.42, 0.95), Vector2(0.56, 0.74), Vector2(0.3, 0.7), Vector2(0.14, 0.4), Vector2(0.22, 0.0)]
		var deep: Array[float] = [1.0, 0.7, 0.35, 0.05, 0.0, 0.08, 0.3, 0.65, 1.0]
		var points := PackedVector3Array()
		var uvs := PackedVector2Array()
		var parts := 12
		for i: int in parts:
			for k: int in side.size() - 1:
				var quad: Array[Vector3] = []
				var flat: Array[Vector2] = []
				for corner: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
					var z := float(i + corner.x) / parts * 2.0 - 1.0
					var tall := sqrt(maxf(0.0, 1.0 - z * z * 0.92))
					var spot := side[k + corner.y]
					quad.append(Vector3(spot.x * (0.5 + tall * 0.5) - z * z * 0.45, spot.y * tall, z))
					flat.append(Vector2(z * 0.5 + 0.5, deep[k + corner.y]))
				points.append_array([quad[0], quad[1], quad[2], quad[0], quad[2], quad[3]])
				uvs.append_array([flat[0], flat[1], flat[2], flat[0], flat[2], flat[3]])
		return _mesh(points, uvs))


## A star with `tips` points standing up, seen from both sides.
static func star(tips := 4, thin := 0.22) -> Mesh:
	return _keep("star%d%s" % [tips, thin], func() -> Mesh:
		var points := PackedVector3Array()
		for i: int in tips * 2:
			var a := i * PI / tips
			var b := (i + 1) * PI / tips
			var ra := 1.0 if i % 2 == 0 else thin
			var rb := thin if i % 2 == 0 else 1.0
			points.append_array([Vector3(0, 0, 0.0), Vector3(sin(a) * ra, cos(a) * ra, 0), Vector3(sin(b) * rb, cos(b) * rb, 0)])
		return _mesh(points))


## Wall of a round tower without top and bottom, height 1, UV around and along.
static func tube(low := 1.0, high := 1.0, sides := 18) -> Mesh:
	return _keep("tube%s%s%d" % [low, high, sides], func() -> Mesh:
		var mesh := CylinderMesh.new()
		mesh.bottom_radius = low
		mesh.top_radius = high
		mesh.height = 1.0
		mesh.radial_segments = sides
		mesh.rings = 4
		mesh.cap_top = false
		mesh.cap_bottom = false
		return mesh)


## A burning feather lying flat, from -0.5 (the quill) to 0.5.
static func feather() -> Mesh:
	return _keep("feather", func() -> Mesh:
		var points := PackedVector3Array()
		var colors := PackedColorArray()
		var tip := Color(1.0, 0.25, 0.06)
		var root := Color(1.0, 0.62, 0.14)
		var parts := 7
		for side: float in [-1.0, 1.0]:
			for i: int in parts:  # barbs that overlap like scales
				var a := -0.3 + 0.72 * i / parts
				var b := a + 0.72 / parts
				var wide := 0.24 * sin((i + 1.2) / (parts + 1.2) * PI) + 0.03
				points.append_array([Vector3(a, 0.05, 0), Vector3(b, 0.05, 0), Vector3(b + 0.08, 0, side * wide)])
				colors.append_array([root, root, tip])
				points.append_array([Vector3(a, 0.05, 0), Vector3(b + 0.08, 0, side * wide), Vector3(a + 0.02, 0, side * wide * 0.8)])
				colors.append_array([root, tip, tip])
		points.append_array([Vector3(0.36, 0.05, 0.08), Vector3(0.36, 0.05, -0.08), Vector3(0.56, 0, 0)])
		colors.append_array([tip, tip, root])
		var bone := Color(1.0, 0.95, 0.65)
		points.append_array([Vector3(-0.56, 0.07, 0.025), Vector3(-0.56, 0.07, -0.025), Vector3(0.42, 0.07, 0)])
		colors.append_array([bone, bone, bone])
		return _mesh(points, PackedVector2Array(), colors))


## One half of a shell: stands on its hinge, opens up, hollow to -X; mother-of-pearl ribs.
static func fan() -> Mesh:
	return _keep("fan", func() -> Mesh:
		var points := PackedVector3Array()
		var colors := PackedColorArray()
		var ribs := 7
		var steps := ribs * 4
		var rows := 7
		var spot := func(i: int, k: int) -> Vector3:  # a rounded bowl, hollow towards -X
			var a := lerpf(-1.35, 1.35, float(i) / steps)
			var wave := absf(sin(float(i) / steps * ribs * PI))  # one bow for each rib
			var t := float(k) / rows
			var r := t * (1.0 + 0.07 * wave * t) * (1.0 - 0.10 * absf(a) / 1.35)
			return Vector3(sin(t * 2.6) * 0.38 + 0.05 * wave * t, cos(a) * r, sin(a) * r * 0.85)
		for i: int in steps:
			var wave := absf(sin((i + 0.5) / steps * ribs * PI))
			for k: int in rows:
				points.append_array([spot.call(i, k), spot.call(i + 1, k), spot.call(i + 1, k + 1), spot.call(i, k), spot.call(i + 1, k + 1), spot.call(i, k + 1)])
				var tone := Color("#e9a8c8").lerp(Color("#f6e6f4"), minf(1.0, k / 3.0)).lerp(Color("#bfe6f2"), maxf(0.0, (k - 3.0) / 4.0))
				if k == rows - 1:
					tone = Color("#fffaf6")
				tone = tone.darkened(0.30 * (1.0 - wave))
				for n: int in 6:
					colors.append(tone)
		return _mesh(points, PackedVector2Array(), colors))
