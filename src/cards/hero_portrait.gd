class_name HeroPortrait
extends SubViewport
## Takes one picture of a model (a hero, somebody from the market, the player) and keeps it.

var _camera := Camera3D.new()

static var _made: Dictionary[StringName, HeroPortrait] = {}


static func get_picture(id: StringName) -> Texture2D:
	return _take(id, func() -> Node3D: return HeroBody.new(Heroes.get_hero(id)))


static func get_folk(id: StringName) -> Texture2D:
	return _take("folk_" + id, func() -> Node3D: return Folk.new(id))


## The player in this coat and with this flame.
static func get_keeper(coat: Color, flame: Color, who: StringName) -> Texture2D:
	var mine := "keeper_%s_" % who
	var key := StringName(mine + "%s_%s" % [coat.to_html(), flame.to_html()])
	for old: StringName in _made.keys():  # only the last one of each is worth keeping
		if old.begins_with(mine) and old != key:
			_made[old].queue_free()
			_made.erase(old)
	return _take(key, func() -> Node3D: return HeroBody.keeper(coat, flame, who))


static func _take(key: StringName, make: Callable) -> Texture2D:
	if not _made.has(key):
		var portrait := HeroPortrait.new(make.call(), key == &"zgliszcz")
		if key.begins_with("keeper_"):  # from the front: the staff stands beside them
			portrait.get_child(0).rotation.y = deg_to_rad(-78.0)
			portrait.get_child(0).position.x = 0.14
		if key.begins_with("folk_"):  # down to the waist: the faces are the best part
			var folk := portrait.get_child(0) as Folk
			folk.rotation.y = deg_to_rad(-64.0)
			portrait._camera.position = Vector3(0.0, folk.face() + 0.17, 3.3 if folk.alone() else 3.9)
			portrait._camera.rotation_degrees.x = -3.5
		_made[key] = portrait
		Session.add_child(portrait)
	return _made[key].get_texture()


func _init(body: Node3D, big := false) -> void:
	size = Vector2i(330, 350)
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_ONCE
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
	_camera.fov = 30.0
	_camera.position = Vector3(0, 1.75, 5.0) if not big else Vector3(0, 2.1, 6.4)
	_camera.rotation_degrees.x = -7.0
	add_child(_camera)
