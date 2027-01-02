extends "res://tests/test_base.gd"
## The way to Cyndra on the screen: the map at the dock, the first look, a bell, a hearth, home, and the forge of Brasa there.

const DIR := "user://test_cyndra_scene"
const Trip := preload("res://src/land/expedition.gd")


func run() -> void:
	SaveFiles.folder = DIR
	Settings.file = DIR + "/none.cfg"
	remove_tree(DIR)
	var session := root.get_node("Session")
	session.call("start_new", "Mewa")
	var game: Dictionary = session.get("game")
	game["trips"] = 1
	root.size = Vector2i(1280, 720)
	await _town()
	check(current_scene.get("_places").get(&"brasa") == null, "no forge before the trip")
	_press("Wyprawa")
	await wait_frames(2)
	_press("Cyndra")
	for i: int in 1200:
		await process_frame
		if current_scene and current_scene.name == "Land":
			break
	await wait_frames(3)
	var land := current_scene
	check(land.name == "Land" and land.get("sim") is CyndraSim, "the map leads to Cyndra")
	land.set_process(false)
	var view: Variant = land.get("view")
	check(view.flying() and not land.get("hud").active, "first a look from above")
	_pass(land, 1.0)
	check(land.get("sim").at == land.get("sim").start, "where nobody walks yet")
	view.skip_flight()
	_pass(land, 1.0)
	await wait_frames(3)
	check(land.get("_window") != null, "then a few words")
	_press("Ruszam!")
	await wait_frames(2)
	var sim: Variant = land.get("sim")
	for c: LandSim.Creature in sim.creatures:  # nobody in the way
		c.at = Vector2(-50, -34)
	_pass(land, 0.04)
	_shine(land, sim.bells[0].at)
	_pass(land, 1.4)
	check(sim.cold, "light on a bell cools the lava")
	land.get("hud").finger(_touch(false))
	_pass(land, 12.0)
	check(not sim.cold, "and then it flows again")
	var which := 0
	for i: int in 3:  # the one on the island
		which = i if CyndraSim.HEARTHS[i].distance_to(Vector2(46, -20)) < 3.0 else which
	_shine(land, CyndraSim.HEARTHS[which])
	_pass(land, 4.0)
	check(Lands.secrets(game, Lands.CYNDRA) == [which] and SaveFiles.newest()["lands"]["cyndra"]["hearths"].size() == 1, "a hearth burns and is saved")
	land.get("hud").finger(_touch(false))
	sim.at = CyndraSim.VENTS[0][0]
	_pass(land, 2.5)
	check(sim.at.distance_to(CyndraSim.VENTS[0][1]) < 2.5, "steam carries over the lava")
	sim.at = Vector2(CyndraSim.FOOT.x, CyndraSim.FOOT.y - 4.0)
	_pass(land, 0.6)
	var leg: MeshInstance3D = view.get("_leg")
	check((leg.get_active_material(0) as BaseMaterial3D).albedo_color.a < 0.4, "the leg of the colossus does not hide the keeper")
	sim.at = Vector2(20, 2)
	_pass(land, 0.6)
	check((leg.get_active_material(0) as BaseMaterial3D).albedo_color.a == 1.0, "and is solid again")
	while sim.cold or sim.breath < 2.0:
		_pass(land, 0.1)
	sim.at = CyndraSim.FORDS[1]
	_pass(land, 0.6)
	check(not sim.in_river(sim.at), "the lava throws out who stands in it")

	await _town()
	check(current_scene.get("_places").get(&"brasa") != null, "Brasa has moved in")
	var town: Variant = current_scene.get("sim")
	town.at = town.settle(Vector2(23.9, 6.9))
	current_scene.call("_process", 0.02)
	_press("Zagadaj: Brasa")
	await wait_frames(2)
	_press("Puść fajerwerki!")
	await create_timer(1.6).timeout
	check(current_scene.get("_window") == null, "fireworks over the forge")
	remove_tree(DIR)


func _touch(down: bool) -> InputEventScreenTouch:
	var e := InputEventScreenTouch.new()
	e.index = 1
	current_scene.get("hud").touch = true
	e.position = current_scene.get("hud").spot(0)
	e.pressed = down
	return e


func _shine(land: Node, at: Vector2) -> void:
	var sim: Variant = land.get("sim")
	sim.at = at + Vector2(0, 2.6)
	sim.before = sim.at
	sim.beam = Vector2.UP
	sim.facing = Vector2.UP
	land.get("hud").finger(_touch(true))


func _town() -> void:
	change_scene_to_file("res://scenes/market.tscn")
	await wait_frames(4)
	current_scene.get("view").set("_flight", 0.0)
	await wait_frames(2)


func _pass(land: Node, seconds: float) -> void:
	for i: int in roundi(seconds / 0.02):
		land.call("_process", 0.02)


func _press(text: String) -> void:
	for node: Node in current_scene.find_children("*", "Button", true, false):
		var b := node as Button
		if b.text == text and b.is_visible_in_tree() and not b.disabled:
			b.pressed.emit()
			return
	check(false, "button to press: " + text)
