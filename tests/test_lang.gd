extends "res://tests/test_base.gd"
## Every Polish text of the game must have a translation in each lang/<code>.po, with the same %d and %s.
## A missing text is printed as it should be written in the file.

const PLACES: Array[String] = ["hub", "core", "ui", "cards", "battle", "battle/fx", "land", "market", "world"]
## Shown in Polish to everybody, or not a text at all.
const LEFT: Array[String] = ["Polski", "English", "Język / Language", "Test", "Skill has no "]


func run() -> void:
	var texts := _texts()
	check(texts.size() > 300, "%d texts found in the code" % texts.size())
	for code: String in Lang.NAMES:
		if code == Lang.SOURCE:
			continue
		var words := load("res://lang/%s.po" % code) as Translation
		var missing := 0
		for text: String in texts:
			var other := String(words.get_message(text))
			if other.is_empty():
				missing += 1
				print("msgid \"%s\"  (%s)\nmsgstr \"\"\n" % [text.c_escape(), texts[text]])
			elif _gaps(other) != _gaps(text):
				check(false, "%s: other %%d or %%s than in \"%s\"" % [code, text])
		check(missing == 0, "%s: %d texts without a translation" % [code, missing])
		var unused: Array[String] = []
		for text: String in words.get_message_list():
			if text not in texts and text != "":
				unused.append(text)
		check(unused.is_empty(), "%s: nothing that the game no longer says %s" % [code, unused])
		Lang.use(code)
		for text: String in texts:
			if Lang.t(Lang.t(text)) != Lang.t(text):
				check(false, "%s: \"%s\" would be translated twice" % [code, text])
		check(Cards.get_card(&"echo").about != "" and not _polish(Cards.details(Cards.get_card(&"slup_zaru"))), "a card describes itself: %s" % Cards.details(Cards.get_card(&"slup_zaru")).replace("\n", " "))
		await _screens(code)
	Lang.use(Lang.SOURCE)
	check(Lang.t("Nowa gra") == "Nowa gra" and Lang.number(1.5) == "1,5", "back to Polish")
	Lang.use("xx")
	check(Lang.code == Lang.SOURCE, "a language that is not there: Polish")
	await _settings()


func _settings() -> void:
	var before := Settings.file
	Settings.file = "user://test_lang.cfg"
	Lang.use("en")
	Settings.save()
	var config := ConfigFile.new()
	config.load(Settings.file)
	check(config.get_value("text", "language") == "en", "the choice is kept")
	var window := (load("res://src/ui/settings_window.gd") as GDScript).new() as Node
	current_scene.add_child(window)
	var shown := current_scene
	for b: Node in window.find_children("*", "Button", true, false):
		if (b as Button).text == "Polski":
			(b as Button).pressed.emit()
	await wait_frames(3)
	check(Lang.code == "pl" and current_scene != shown, "the button in the settings changes the language and the screen")
	config.load(Settings.file)
	check(config.get_value("text", "language") == "pl", "and it is kept")
	DirAccess.remove_absolute(Settings.file)
	Settings.file = before


## Opens the screens and looks for Polish words left in them.
func _screens(code: String) -> void:
	var folder := SaveFiles.folder
	SaveFiles.folder = "user://test_lang"
	var session := root.get_node("Session")
	session.call("start_new", "Mewa")
	var match_script := load("res://src/cards/duel_match.gd") as GDScript
	match_script.set("current", match_script.call("new", session.get("game"), BattleAi.Level.NORMAL, 4))
	for scene: String in ["main_menu", "market", "cards", "versus", "land", "battle"]:
		change_scene_to_file("res://scenes/%s.tscn" % scene)
		await wait_frames(4)
		_look(scene, code)
		if scene == "market":
			for window: String in ["ui/arena_window", "ui/settings_window", "ui/saves_window", "ui/new_game_window", "market/stall_window", "market/tailor_window", "market/errands_window", "market/rivals_window"]:
				current_scene.call("open", (load("res://src/%s.gd" % window) as GDScript).new())
				await wait_frames(2)
				_look(window, code)
				(current_scene.get("_window") as Object).call("close")
				await wait_frames(2)
	match_script.set("current", null)
	session.set("game", {})
	change_scene_to_file("res://scenes/main_menu.tscn")
	await wait_frames(3)
	remove_tree(SaveFiles.folder)
	SaveFiles.folder = folder


func _look(where: String, code: String) -> void:
	var found: Array[String] = []
	for node: Node in current_scene.find_children("*", "Control", true, false):
		for what: String in ["text", "tooltip_text", "placeholder_text", "empty_text"]:
			if what in node and node.get(what) is String and _polish(node.get(what)) and node.get(what) not in LEFT:
				found.append(node.get(what))
	check(found.is_empty(), "%s: no Polish in %s %s" % [code, where, found])


func _polish(text: String) -> bool:
	return RegEx.create_from_string("[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„]").search(text) != null


func _gaps(text: String) -> Array[String]:
	var out: Array[String] = []
	for found: RegExMatch in RegEx.create_from_string("%[0-9.]*[dsf%]").search_all(text):
		out.append(found.get_string())
	return out


## {text: file}. Texts are what Lang.t() gets, and everything in the code that looks like a text for people.
func _texts() -> Dictionary[String, String]:
	var out: Dictionary[String, String] = {}
	var called := RegEx.create_from_string("Lang\\.t\\(\"((?:[^\"\\\\]|\\\\.)*)\"")
	var written := RegEx.create_from_string("([&^$]?)\"((?:[^\"\\\\]|\\\\.)*)\"")
	var data: Array[String] = ["heroes.gd", "cards.gd", "arenas.gd", "rivals.gd", "trade.gd", "elements.gd", "passives.gd"]
	for place: String in PLACES:
		for file: String in DirAccess.get_files_at("res://src/" + place):
			if not file.ends_with(".gd") or file == "updater.gd":
				continue
			for line: String in FileAccess.get_file_as_string("res://src/%s/%s" % [place, file]).split("\n"):
				var code := line.strip_edges()
				if code.begins_with("#"):
					continue
				for found: RegExMatch in called.search_all(line):
					out[found.get_string(1).c_unescape()] = file
				for found: RegExMatch in written.search_all(line):
					var text := found.get_string(2).c_unescape()
					if found.get_string(1) or text in LEFT or text in out:
						continue
					if _polish(text) and not line.substr(0, found.get_start()).contains(" #"):
						out[text] = file
					elif file in data and _named(line, found.get_start(), text):
						out[text] = file
	for person: Array in (load("res://src/ui/market.gd") as GDScript).get_script_constant_map()["PEOPLE"]:
		out[person[3]] = "market.gd"
		out[person[4]] = "market.gd"
	for id: StringName in Talk.LINES:
		for line: String in Talk.LINES[id]:
			out[line] = "talk.gd"
	for key: String in (load("res://src/battle/battle_hud.gd") as GDScript).get_script_constant_map()["KEYS"]:
		if key.length() > 1:
			out[key] = "battle_hud.gd"
	for id: StringName in Heroes.IDS:
		out.erase(Heroes.get_hero(id).title_key)  # names are the same in every language
	out["Szybciej!"] = "battle_sim.gd"
	out["Szybkie nogi!"] = "battle_sim.gd"
	out["Drugi oddech!"] = "battle_sim.gd"
	return out


## Is it a title or a description in a file with data (and not a key like "damage")?
func _named(line: String, at: int, text: String) -> bool:
	var first := text.left(1)
	return first != first.to_lower() and not text.begins_with("#") and not line.substr(0, at).contains(" #")
