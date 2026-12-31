class_name HeroPortrait
extends SubViewport
## Takes one picture of a hero's model for their card and keeps it.

static var _made: Dictionary[StringName, HeroPortrait] = {}


static func get_picture(id: StringName) -> Texture2D:
	if not _made.has(id):
		var portrait := HeroPortrait.new(id)
		_made[id] = portrait
		Session.add_child(portrait)
	return _made[id].get_texture()


func _init(id: StringName) -> void:
	size = Vector2i(330, 350)
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_ONCE
	var body := HeroBody.new(Heroes.get_hero(id))
	body.rotation.y = deg_to_rad(-52.0)
	add_child(body)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.3
	sun.rotation_degrees = Vector3(-42, 28, 0)
	add_child(sun)
	var back := DirectionalLight3D.new()
	back.light_color = Color("#a090ff")
	back.light_energy = 0.7
	back.rotation_degrees = Vector3(-20, 200, 0)
	add_child(back)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_CLEAR_COLOR
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#9a94c8")
	world.environment.ambient_light_energy = 0.6
	add_child(world)
	var camera := Camera3D.new()
	camera.fov = 30.0
	camera.position = Vector3(0, 1.75, 5.0) if id != &"zgliszcz" else Vector3(0, 2.1, 6.4)
	camera.rotation_degrees.x = -7.0
	add_child(camera)
