extends "res://tests/test_base.gd"
## The player's way through the cards: changing a set, a whole match on the screen, the reward, giving up.

const DIR := "user://test_match_scene"


func run() -> void:
	SaveFiles.folder = DIR
	Settings.file = DIR + "/none.cfg"
	remove_tree(DIR)
	var session := root.get_node("Session")
	session.call("start_new", "Mewa")
	var game: Dictionary = session.get("game")
	Collection.add(game, &"echo")
	root.size = Vector2i(1280, 720)
	change_scene_to_file("res://scenes/market.tscn")
	await wait_frames(4)
	current_scene.get("view").set("_flight", 0.0)  # the first look at the town
	await wait_frames(2)
	_press("Karty  19 / %d" % Cards.all().size())
	await wait_frames(4)
	check(current_scene.name == "Cards", "the market leads to the cards")
	current_scene.call("choose", 0, 1)
	current_scene.call("take", &"echo")
	await wait_frames(2)
	_press("Gotowe")
	await wait_frames(4)
	check(current_scene.name == "Market" and SaveFiles.newest()["sets"]["iskrak"]["skills"][1] == "echo", "a changed set is saved")

	await _start_match()
	check(current_scene.name == "Versus", "the arena leads to a match")
	await _round(0, 0)
	await _round(1, 1)
	var duel: Variant = current_scene.get("duel")
	check(duel.score == [1, 1] and duel.round_number == 2, "both results are written down")
	current_scene.call("choose", 0)
	check(current_scene.get("_pick") == -1, "a hero who fought cannot fight again")
	await _round(2, 0)
	var before: int = game["cards"].size()
	check(duel.over() and game.get("match_wins", 0) == 0, "victory waits for the reward")
	var cards := current_scene.find_children("*", "CardView", true, false)
	check(cards.size() == 3, "three cards to choose from")
	cards[0].emit_signal("pressed")
	_press("Biorę!")
	await wait_frames(4)
	check(current_scene.name == "Market" and game["cards"].size() > before and game["match_wins"] == 1, "the card is taken")
	check(SaveFiles.newest()["cards"].size() == game["cards"].size(), "and saved")

	await _start_match()
	current_scene.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(2)
	_press("Tak, poddaję")
	await wait_frames(4)
	check(current_scene.name == "Market" and game["match_losses"] == 1, "giving up counts as lost")
	await _start_match()
	await _round(0, 1)
	await _round(1, 1)
	check(game["match_losses"] == 2, "a lost match is written down")
	_press("Wróć na targ")
	await wait_frames(4)
	check(current_scene.name == "Market", "back on the market")
	remove_tree(DIR)


func _start_match() -> void:
	_press("Arena")
	await wait_frames(2)
	_press("Graj mecz")
	await wait_frames(4)


## Plays one round with a hero; `winner` is made to win.
func _round(hero: int, winner: int) -> void:
	current_scene.call("choose", hero)
	current_scene.call("fight")
	await wait_frames(4)
	var battle := current_scene
	check(battle.name == "Battle" and battle.get("me").hero.id == Collection.STARTERS[hero], "round with %s" % Collection.STARTERS[hero])
	battle.set_process(false)
	_pass(battle, 2.2)
	var sim: Variant = battle.get("sim")
	var loser: Variant = battle.get("foe" if winner == 0 else "me")
	loser.health = 1.0
	loser.risen = true  # Ashorn would get up
	loser.safe = 0.0
	loser.shield = 0.0
	sim.call("_lose", loser, 5.0)
	_pass(battle, 3.0)
	_press("Dalej")
	await wait_frames(4)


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
