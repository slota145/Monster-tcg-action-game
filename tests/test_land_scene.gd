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
	current_scene.get("view").set("_flight", 0.0)  # the first look at the town
	await wait_frames(2)
	_press("Wyprawa")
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
	await _kettlo(game)
	remove_tree(DIR)


## The legend: three go in one after another, his wounds stay.
func _kettlo(game: Dictionary) -> void:
	for win: bool in [false, true]:
		game["trips"] = 5
		game["strangers"]["tracks"] = Strangers.TRACKS
		Trip.current = Trip.new(game, 3)
		check(Trip.current.stranger == &"kettlo", "all tracks: he is here")
		var land := await _enter()
		var sim: Variant = land.get("sim")
		sim.at = sim.creatures[-3].at + Vector2(3.4, 0) if sim.creatures[-3].card == &"kettlo" else Vector2.ZERO
		_pass(land, 0.2)
		await wait_frames(2)
		_press("Do walki!")
		var health := 0.0
		for turn: int in 3:
			await wait_frames(4)
			var battle := current_scene
			battle.set_process(false)
			check(battle.name == "Battle" and battle.get("me").hero.id == Collection.STARTERS[turn] and (turn == 0 or is_equal_approx(battle.get("foe").health, health)), "hero %d against what is left of Kettlo" % (turn + 1))
			_pass(battle, 2.2)
			var last := win and turn == 2
			battle.get("foe").health = 0.0 if last else 3000.0 - turn * 500.0
			health = battle.get("foe").health
			if not last:
				battle.get("me").health = 0.0
			battle.get("sim").call("_judge")
			_pass(battle, 3.2)
			_press("Dalej")
		await wait_frames(4)
		check(current_scene.name == "Land" and sim.has(&"kettlo") == win and Strangers.tracks(game) == (Strangers.TRACKS if win else Strangers.TRACKS - Strangers.TRACKS_LOST), "he %s" % ("gives up" if win else "runs away"))
		if win:
			land = current_scene
			land.set_process(false)
			Trip.current.catch_card(game, &"kettlo")
			check(Collection.owns(game, &"wrzatek") and Strangers.tracks(game) == 0, "his echo comes with his cards, the search starts again")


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
