extends "res://tests/test_base.gd"
## The way to Nereth on the screen: the map at the dock, the first look, a conch, a pearl, a boat, a wave, and Nacrea's fountain.

const DIR := "user://test_nereth_scene"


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
	check(current_scene.get("_places").get(&"nacrea") == null, "no fountain before the trip")
	_press("Wyprawa")
	await wait_frames(2)
	_press("Nereth")
	for i: int in 1200:
		await process_frame
		if current_scene and current_scene.name == "Land":
			break
	await wait_frames(3)
	var land := current_scene
	check(land.name == "Land" and land.get("sim") is NerethSim, "the map leads to Nereth")
	land.set_process(false)
	var view: Variant = land.get("view")
	check(view.flying() and not land.get("hud").active, "first a look from above")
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
	check(is_equal_approx(EffectsView.to_3d(Vector2(-28, -3)).y, sim.floor_at(Vector2(-28, -3))), "marks lie on the ground of the land")
	sim.wait = 9.0
	_shine(land, sim.conches[0].at)
	_pass(land, 1.3)
	check(sim.tide == NerethSim.Tide.RISES, "light on a conch calls the sea")
	land.get("hud").finger(_touch(false))
	_pass(land, 5.0)
	check(sim.tide == NerethSim.Tide.HIGH and view.get("_sea").position.y > NerethSim.HIGH_SEA - 0.05, "and the water on the screen comes up")
	var boat: Variant = sim.boats[0]
	sim.at = boat.ends[boat.side]
	sim.before = sim.at
	var from: Vector2 = sim.at
	_pass(land, 0.3)
	check(sim.aboard == boat, "a boat takes the keeper")
	check(absf(view.keeper.position.y - sim.sea) < 1.2, "who stands in it")
	for i: int in 400:
		if sim.aboard == null and sim.flight == null:
			break
		_pass(land, 0.1)
	check(sim.at.distance_to(from) > 8.0, "and sets them down on the other side")
	sim.full = 0.0
	sim.tide = NerethSim.Tide.LOW
	sim.wait = 12.0
	_pass(land, 0.1)
	var which := 1 if NerethSim.HIGH_PEARL != 1 else 0
	_shine(land, NerethSim.PEARLS[which])
	_pass(land, 4.0)
	check(Lands.secrets(game, Lands.NERETH) == [which] and SaveFiles.newest()["lands"]["nereth"]["hearths"].size() == 1, "a pearl shines and is saved")
	land.get("hud").finger(_touch(false))
	sim.at = NerethSim.PEARLS[which] + Vector2(0, 2.0)
	sim.tide = NerethSim.Tide.RISES
	_pass(land, 7.0)
	check(not sim.deep(sim.at) and sim.at.distance_to(NerethSim.PEARLS[which]) > 2.5, "the wave carries who stays on the bottom")
	check(sim.aboard == null, "and no boat takes them from the pier")
	sim.full = 0.0
	sim.tide = NerethSim.Tide.LOW
	sim.wait = 12.0
	sim.at = Vector2(NerethSim.FOOT.x, NerethSim.FOOT.y - 2.5)
	_pass(land, 0.6)
	check((view.get("_leg").get_active_material(0) as BaseMaterial3D).albedo_color.a < 0.4, "the leg of the colossus does not hide the keeper")

	await _town()
	check(not EffectsView.terrain.is_valid(), "the town is flat again")
	check(current_scene.get("_places").get(&"nacrea") != null, "Nacrea has moved in")
	var town: Variant = current_scene.get("sim")
	town.at = town.settle(Vector2(-22.9, 2.6))
	current_scene.call("_process", 0.02)
	_press("Zagadaj: Nacrea")
	await wait_frames(2)
	_press("Uruchom fontannę!")
	await create_timer(1.6).timeout
	check(current_scene.get("_window") == null, "water over the town")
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
