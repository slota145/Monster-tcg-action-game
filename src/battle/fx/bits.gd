class_name Bits
extends RefCounted
## What the sparks of each element look like.

enum Kind { DOT, FLAME, STONE, SLIVER, DROP, STAR, SMOKE, DUST }

const SIDE := 48

static var _made: Dictionary[Kind, Texture2D] = {}


## White shapes on nothing; the material gives the colour.
static func picture(kind: Kind) -> Texture2D:
	if not _made.has(kind):
		var image := Image.create(SIDE, SIDE, false, Image.FORMAT_RGBA8)
		for y: int in SIDE:
			for x: int in SIDE:
				var p := (Vector2(x, y) + Vector2.ONE * 0.5) / SIDE * 2.0 - Vector2.ONE
				image.set_pixel(x, y, _pixel(kind, p))
		_made[kind] = ImageTexture.create_from_image(image)
	return _made[kind]


static func _pixel(kind: Kind, p: Vector2) -> Color:
	var r := p.length()
	var light := 1.0
	var solid := 0.0
	match kind:
		Kind.FLAME:  # round below, a sharp tip above
			var wide := 0.62 * sqrt(clampf(1.0 - p.y * p.y, 0.0, 1.0)) * clampf((p.y + 1.0) * 0.75, 0.0, 1.0)
			solid = smoothstep(0.0, 0.12, wide - absf(p.x))
			light = lerpf(0.72, 1.0, smoothstep(0.1, 0.45, wide - absf(p.x)))
		Kind.DROP:
			solid = smoothstep(0.85, 0.7, r)
			light = lerpf(0.72, 1.0, smoothstep(0.45, 0.3, (p - Vector2(-0.2, -0.25)).length()))
		Kind.STAR:
			var d := pow(absf(p.x), 0.5) + pow(absf(p.y), 0.5)
			solid = smoothstep(1.0, 0.86, d)
		Kind.SMOKE, Kind.DUST:
			var lumps := 0.10 * sin(p.angle() * 5.0 + 1.0) + 0.06 * sin(p.angle() * 3.0)
			solid = smoothstep(0.95, 0.35, r + lumps) * 0.8
			light = lerpf(0.72, 1.0, smoothstep(0.7, -0.7, p.y))
		_:
			solid = smoothstep(0.8, 0.45, r)
	return Color(light, light, light, solid)


static func mesh(kind: Kind, size: float) -> Mesh:
	match kind:
		Kind.STONE:
			return HeroBody._ball(size * 0.75, 5)
		Kind.SLIVER:
			return HeroBody._cone(size * 0.16, 0.0, size * 4.5, 4)
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size * (4.5 if kind in [Kind.SMOKE, Kind.DUST] else 2.4)
	return quad


static func look(kind: Kind, color: Color) -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.albedo_color = color
	if kind == Kind.STONE:
		out.roughness = 1.0
		return out
	out.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	out.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	out.vertex_color_use_as_albedo = true
	if kind != Kind.SLIVER:
		out.albedo_texture = picture(kind)
		out.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		out.billboard_keep_scale = true
	return out
