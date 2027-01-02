extends "res://tests/test_base.gd"
## The way of a player: menu, new game, market, save, menu, continue, settings, delete.
## Windows are pressed through their buttons.

const DIR := "user://test_flow"
const CFG := "user://test_flow.cfg"


func run() -> void:
	SaveFiles.folder = DIR
	Settings.file = CFG
	remove_tree(DIR)
	var session := root.get_node("Session")
	change_scene_to_file("res://scenes/main_menu.tscn")
	await wait_frames(5)
	check(not _button("Kontynuuj").is_visible_in_tree() and not _button("Wczytaj grę").is_visible_in_tree(), "no saves: no Continue and Load")
	await _press("Nowa gra")
	check(_button("Wejdź na grzbiet olbrzyma").disabled, "a name is needed")
	var field := root.find_children("*", "LineEdit", true, false)[0] as LineEdit
	field.text = "  Mewa  "
	field.text_changed.emit(field.text)
	await _press("Wejdź na grzbiet olbrzyma")
	check(current_scene.name == "Market" and session.get("game")["player"] == "Mewa", "new game leads to the market")
	check(SaveFiles.list().size() == 1, "saved at once")
	(session.get("game") as Dictionary)["seconds"] = 3700.0
	current_scene.get("view").set("_flight", 0.0)  # the first look at the town
	await wait_frames(2)
	await _press("II")
	await _press("Zapisz")
	check(float(SaveFiles.newest()["seconds"]) >= 3700.0, "Save button saves")
	await _press("Do menu")
	check(current_scene.name == "MainMenu" and (session.get("game") as Dictionary).is_empty(), "back in the menu")
	check(_button("Kontynuuj").text == "Kontynuuj: Mewa", "Continue names the player")
	await _press("Ustawienia")
	(root.find_children("*", "HSlider", true, false)[1] as HSlider).value = 25.0
	await _press("Niska")
	await _press("Gotowe")
	var config := ConfigFile.new()
	config.load(CFG)
	check(config.get_value("sound", "Music") == 25 and config.get_value("graphics", "quality") == 0, "settings kept")
	await _press("Kontynuuj")
	check(current_scene.name == "Market" and float(session.get("game")["seconds"]) >= 3700.0, "Continue loads the game")
	current_scene.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(3)
	await _press("Do menu")
	check(current_scene.name == "MainMenu", "the back key of the phone leads to the menu")
	await _press("Wczytaj grę")
	await _press("Usuń")
	check(SaveFiles.list().size() == 1, "one tap does not delete")
	await _press("Na pewno?")
	check(SaveFiles.list().is_empty(), "the second one does")
	current_scene.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(3)
	check(not _button("Kontynuuj").is_visible_in_tree(), "Continue is gone")
	remove_tree(DIR)
	DirAccess.remove_absolute(CFG)


func _button(text: String) -> Button:
	var hidden: Button
	for node: Node in current_scene.find_children("*", "Button", true, false):
		var b := node as Button
		if b.text.begins_with(text) and not b.is_queued_for_deletion():
			if b.is_visible_in_tree():
				return b
			hidden = b
	return hidden


func _press(text: String) -> void:
	var b := _button(text)
	if b == null or b.disabled or not b.is_visible_in_tree():
		check(false, "button to press: " + text)
		return
	b.button_pressed = true if b.toggle_mode else b.button_pressed
	b.pressed.emit()
	await wait_frames(5)
