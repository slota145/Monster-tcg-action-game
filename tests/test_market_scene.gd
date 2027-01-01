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
		_places(size)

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
	check(game["coat"] == "sliwka" and Trade.sparks(game) == before, "trying on is free")
	_press("Biorę za %d" % (Trade.look(&"granat").price + Trade.look(&"lod").price))
	check(game["coat"] == "granat" and game["flame"] == "lod" and SaveFiles.newest()["coat"] == "granat", "clothes are bought and saved")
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
	_plate("goscie").pressed.emit()
	await wait_frames(2)
	_press("Fulmi")
	_press("Oddaję paczki")
	await wait_frames(2)
	check(Collection.owns(game, &"fulmi") and "fulmi" in SaveFiles.newest()["cards"], "parcels are changed for an echo")
	for win: bool in [false, true]:
		_press("Kettlo")
		_press("Ignik")
		await wait_frames(4)
		var battle := current_scene
		battle.set_process(false)
		check(battle.get("foe").hero.id == &"kettlo", "a fight with Kettlo")
		_pass(battle, 2.2)
		battle.get("foe" if win else "me").health = 0.0
		battle.get("sim").call("_judge")
		battle.call("leave")
		await wait_frames(4)
		check(current_scene.name == "Market" and current_scene.get("_window") != null and Collection.owns(game, &"kettlo") == win, "back to him, %s" % ("with the echo" if win else "without it"))
	remove_tree(DIR)


## Signs stay on the screen, do not cover each other nor the buttons.
func _places(size: Vector2i) -> void:
	var fine := true
	var seen: Array[Rect2] = []
	for id: String in ["fela", "igielka", "plotka", "rywale", "goscie"]:
		var box := _plate(id).get_global_rect()
		fine = fine and Rect2(Vector2.ZERO, current_scene.size).encloses(box)
		for other: Rect2 in seen:
			fine = fine and not other.intersects(box)
		seen.append(box)
	for text: String in ["Wyrusz z latarnią", "Wejdź na arenę", "Zapisz", "Do menu"]:
		for box: Rect2 in seen:
			fine = fine and not box.intersects(_button(text).get_global_rect())
	check(fine, "all signs can be read and tapped at %dx%d" % [size.x, size.y])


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
	return current_scene.find_child(id, true, false) as Button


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
