extends "res://tests/test_base.gd"
## The market on the screen: people to tap, buying, clothes, errands, a match with a chosen rival for a star.

const DIR := "user://test_market_scene"


func run() -> void:
	SaveFiles.folder = DIR
	Settings.file = DIR + "/none.cfg"
	remove_tree(DIR)
	var session := root.get_node("Session")
	session.call("start_new", "Mewa")
	var game: Dictionary = session.get("game")
	game["sparks"] = 1000
	game["stall"] = ["echo", "gejzer"]
	for size: Vector2i in [Vector2i(1280, 720), Vector2i(1560, 720), Vector2i(960, 720)]:
		root.size = size
		change_scene_to_file("res://scenes/market.tscn")
		await wait_frames(5)
		check(size.x != 1280 or not current_scene.get("view").landed(), "the town is shown from above first")
		for at: Vector2 in [Vector2(0.0, -4.0), Vector2(-8.0, -5.5), Vector2(8.0, 2.0), Vector2(12.5, 13.0), Vector2(-10.0, 1.0)]:
			await _go(at)
			_places(size, at)

	await _go(Vector2(0.0, -4.0))
	var start: Vector2 = current_scene.get("sim").at
	Input.action_press("ui_accept")  # not a way to walk
	current_scene.get("hud").move = Vector2.DOWN
	await create_timer(0.3).timeout
	current_scene.call("_process", 0.1)
	current_scene.get("hud").move = Vector2.ZERO
	Input.action_release("ui_accept")
	check(current_scene.get("sim").at.y > start.y + 0.3, "the joystick walks")
	var friend: Object = current_scene.get("sim").walkers[0]
	friend.at = current_scene.get("sim").at + Vector2(1.0, 0.0)
	current_scene.call("_process", 0.02)
	current_scene.call("act")
	check(current_scene.get("hud")._words_ != "", "heroes have something to say")
	await _go(HubSim.TERRACES[0])
	_press("Obejrzyj taras")
	await wait_frames(2)
	current_scene.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(2)
	await _go(Vector2(-8.6, -5.6))
	_press("Zagadaj: Fela")
	await wait_frames(2)
	check(_card(&"gejzer") != null, "close to Fela one can talk to her")
	current_scene.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(2)

	_plate("fela").pressed.emit()
	await wait_frames(2)
	check(not _plate("fela").is_visible_in_tree(), "a window covers the signs")
	_card(&"echo").pressed.emit()
	_press("Kupuję za %d" % Trade.price(&"echo"))
	await wait_frames(2)
	check(Collection.owns(game, &"echo") and "echo" in SaveFiles.newest()["cards"] and _card(&"echo") == null, "a card is bought, saved and gone from the stall")
	current_scene.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(2)
	check(_plate("fela").is_visible_in_tree(), "back between the stalls")

	_plate("igielka").pressed.emit()
	await wait_frames(2)
	var before := Trade.sparks(game)
	for b: Node in current_scene.find_children("*", "Button", true, false):
		if b.get_meta("look", &"") in [&"granat", &"lod"]:
			(b as Button).pressed.emit()
	check(game["coat"] == "morski" and Trade.sparks(game) == before, "trying on is free")
	_press("Latarnik")
	check(game["keeper"] == "latarniczka", "the other keeper is only tried on")
	_press("Biorę za %d" % (Trade.look(&"granat").price + Trade.look(&"lod").price))
	check(game["coat"] == "granat" and game["flame"] == "lod" and SaveFiles.newest()["coat"] == "granat", "clothes are bought and saved")
	check(SaveFiles.newest()["keeper"] == "latarnik", "and so is the other keeper")
	_press("Wróć")
	await wait_frames(2)
	change_scene_to_file("res://scenes/land.tscn")
	await wait_frames(4)
	check(current_scene.get("view").coat == Trade.look(&"granat").color, "and worn in the valley")
	current_scene.call("go_home")
	await wait_frames(4)

	game["errands"] = [Errands._errand("round", str(int(Heroes.get_hero(&"iskrak").elements[0])), 1, 60), Errands._errand("scan", "", 3, 40), Errands._errand("rival", "mruk", 1, 40)]
	_plate("rywale").pressed.emit()
	await wait_frames(2)
	_press("Stary Mruk")
	check(_button("Pojedynek").disabled and not _button("Rozgrzewka").disabled, "harder stages wait for the first star")
	_press("Mistrzyni Oktawia")
	check(_button("Wyzywam!").disabled, "the champion waits")
	(current_scene.get("_window") as Node).call("choose", &"mruk")
	check(_button("Stary Mruk").button_pressed and not _button("Mistrzyni Oktawia").button_pressed, "one name is marked")
	_press("Wyzywam!")
	await wait_frames(4)
	check(current_scene.name == "Versus" and current_scene.get("duel").rival.id == &"mruk", "a match with the chosen one")
	before = Trade.sparks(game)
	for hero: int in 2:
		await _round(hero)
	var cards := current_scene.find_children("*", "CardView", true, false)
	cards[0].emit_signal("pressed")
	_press("Biorę!")
	await wait_frames(4)
	check(Rivals.stars(game, &"mruk") == 1 and Trade.sparks(game) == before + Trade.WIN[0] + Rivals.STAR_PAY[0], "a star and sparks")
	check(_plate("plotka").text.contains("nagroda"), "aunt Plotka calls")
	_plate("plotka").pressed.emit()
	await wait_frames(2)
	before = Trade.sparks(game)
	_press("Odbierz 60")
	await wait_frames(1)
	_press("Odbierz 40")
	await wait_frames(1)
	check(Trade.sparks(game) == before + 100, "both errands are paid")
	_press("Zamień")
	await wait_frames(1)
	check(game["errands"].size() == 3 and SaveFiles.newest()["errands"].size() == 3, "and there are new ones")
	_press("Wróć")
	await wait_frames(2)
	game["parcels"] = 3
	remove_tree(DIR)


## Puts the keeper somewhere, with the camera over them.
func _go(at: Vector2) -> void:
	var sim: HubSim = current_scene.get("sim")
	sim.at = sim.settle(at)
	sim.before = sim.at
	var view: Node3D = current_scene.get("view")
	view.set("_flight", 0.0)
	view.set("_look_at", Vector3(sim.at.x, 0.0, sim.at.y))
	for i: int in 30:
		current_scene.call("_process", 0.05)
	await wait_frames(1)


## Signs that are seen stay on the screen, do not cover each other nor the buttons; somebody is always in sight.
func _places(size: Vector2i, at: Vector2) -> void:
	var fine := true
	var seen: Array[Rect2] = []
	for id: String in ["fela", "igielka", "plotka", "rywale", "arena", "dock", "tree"]:
		if not _plate(id).is_visible_in_tree():
			continue
		var box := _plate(id).get_global_rect()
		fine = fine and Rect2(Vector2.ZERO, current_scene.size).encloses(box)
		for other: Rect2 in seen:
			fine = fine and not other.intersects(box)
		seen.append(box)
	for text: String in ["Arena", "Wyprawa", "II"]:
		for box: Rect2 in seen:
			fine = fine and not box.intersects(_button(text).get_global_rect())
	check(fine and not seen.is_empty(), "signs can be read and tapped at %dx%d, at %s" % [size.x, size.y, at])


func _round(hero: int) -> void:
	current_scene.call("choose", hero)
	current_scene.call("fight")
	await wait_frames(4)
	var battle := current_scene
	battle.set_process(false)
	_pass(battle, 2.2)
	var foe: Variant = battle.get("foe")
	foe.health = 1.0
	foe.risen = true  # Ashorn would get up
	foe.safe = 0.0
	foe.shield = 0.0
	battle.get("sim").call("_lose", foe, 5.0)
	_pass(battle, 3.0)
	_press("Dalej")
	await wait_frames(4)


func _pass(battle: Node, seconds: float) -> void:
	for i: int in roundi(seconds / 0.02):
		battle.call("_process", 0.02)


func _plate(id: String) -> Button:
	return current_scene.get("_signs").get_node(id) as Button


func _card(id: StringName) -> Button:
	for view: Node in current_scene.find_children("*", "CardView", true, false):
		if view.get("card").id == id:
			return view as Button
	return null


func _button(text: String) -> Button:
	for node: Node in current_scene.find_children("*", "Button", true, false):
		var b := node as Button
		if b.text == text and b.is_visible_in_tree():
			return b
	check(false, "button: " + text)
	return Button.new()


func _press(text: String) -> void:
	var b := _button(text)
	if b.disabled:
		check(false, "can press: " + text)
		return
	b.pressed.emit()
