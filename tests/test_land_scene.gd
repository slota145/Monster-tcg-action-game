extends "res://tests/test_base.gd"
## An expedition on the screen: from the market, with fingers on the buttons, a scan, a duel and the way home.

const DIR := "user://test_land_scene"
const Trip := preload("res://src/land/expedition.gd")


func run() -> void:
	SaveFiles.folder = DIR
	Settings.file = DIR + "/none.cfg"
	remove_tree(DIR)
	var session := root.get_node("Session")
	session.call("start_new", "Mewa")
	var game: Dictionary = session.get("game")
	root.size = Vector2i(1280, 720)
	change_scene_to_file("res://scenes/market.tscn")
	await wait_frames(4)
	_press("Wyrusz z latarnią")
	await wait_frames(4)
	var land := current_scene
	check(land.name == "Land", "the market leads to the land")
	land.set_process(false)
	_press("Ruszam!")
	await wait_frames(2)
	check(land.get("_window") == null, "the first trip starts with a few words")

	# guests chosen for the test, then the land is entered again
	Trip.current.sim = LandSim.new([&"perlosz", &"zgliszcz"], [&"echo"], 3)
	land = await _enter()
	var sim: Variant = land.get("sim")
	var hud: Variant = land.get("hud")
	var start: Vector2 = sim.at
	hud.finger(_touch(0, Vector2(200, 500), true))
	hud.finger(_drag(0, Vector2(300, 500)))
	_pass(land, 0.5)
	check(sim.at.x > start.x + 1.5, "the left thumb walks")
	hud.finger(_touch(3, hud.spot(2), true))
	_pass(land, 0.2)
	check(sim.quiet and sim.noise < 2.0, "sneaking can be switched on")
	hud.finger(_touch(0, Vector2(300, 500), false))
	hud.finger(_touch(4, hud.spot(1), true))
	check(sim.baits_left == LandSim.BAITS - 1, "bait is thrown")

	var crab: Variant = sim.creatures[0]
	crab.progress = 0.8
	sim.at = crab.at + Vector2(-6, 0)
	hud.finger(_touch(1, hud.spot(0), true))
	_pass(land, 0.3)
	check(sim.light_on, "holding the button shines")
	_pass(land, 1.6)
	check(crab.mood == LandSim.Mood.SCANNED and Collection.owns(game, &"perlosz"), "the lantern turns by itself and catches")
	check("perlosz" in SaveFiles.newest()["cards"], "a caught card is saved at once")
	hud.finger(_touch(1, hud.spot(0), false))
	_pass(land, 0.1)
	check(not sim.light_on, "letting go puts the light out")

	sim.at = sim.creatures[1].at + Vector2(3.4, 0)
	_pass(land, 0.2)
	check(land.get("_window") != null, "the guardian asks for a duel")
	await wait_frames(2)
	land.call("duel", &"glazomir")
	await wait_frames(4)
	var battle := current_scene
	check(battle.name == "Battle" and battle.get("foe").hero.id == &"zgliszcz" and battle.get("me").hero.id == &"glazomir", "the duel starts")
	battle.set_process(false)
	_pass(battle, 2.2)
	var foe: Variant = battle.get("foe")
	foe.health = 1.0
	foe.risen = true  # his passive was already used
	foe.safe = 0.0
	foe.shield = 0.0
	battle.get("sim").call("_lose", foe, 5.0)
	_pass(battle, 3.0)
	_press("Dalej")
	await wait_frames(4)
	land = current_scene
	land.set_process(false)
	check(land.name == "Land" and land.get("sim") == sim and sim.creatures[1].willing, "victory: back in the same place, he agrees")
	check(land.get("trip").caught.size() == 1 and sim.baits_left == LandSim.BAITS - 1, "the trip goes on where it was")

	land.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(2)
	_press("Wracam na targ")
	await wait_frames(4)
	check(current_scene.name == "Market" and int(game["trips"]) == 1 and Trip.current == null, "and home")
	remove_tree(DIR)


func _enter() -> Node:
	change_scene_to_file("res://scenes/land.tscn")
	await wait_frames(4)
	current_scene.set_process(false)
	return current_scene


func _pass(battle: Node, seconds: float) -> void:
	for i: int in roundi(seconds / 0.02):
		battle.call("_process", 0.02)


func _press(text: String) -> void:
	for node: Node in current_scene.find_children("*", "Button", true, false):
		var b := node as Button
		if b.text == text and b.is_visible_in_tree() and not b.disabled:
			b.pressed.emit()
			return
	check(false, "button to press: " + text)


func _touch(index: int, at: Vector2, down: bool) -> InputEventScreenTouch:
	var e := InputEventScreenTouch.new()
	e.index = index
	e.position = at
	e.pressed = down
	return e


func _drag(index: int, at: Vector2) -> InputEventScreenDrag:
	var e := InputEventScreenDrag.new()
	e.index = index
	e.position = at
	return e
