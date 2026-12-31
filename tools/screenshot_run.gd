extends Node
## Takes one picture: arguments are the folder, a tag for the file name and the name of the shot.
## Uses its own saves and settings, never the player's.


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	SaveFiles.folder = "user://shots/%s%s" % [args[2], args[1]]
	Settings.file = "user://shots/none.cfg"
	for game: Dictionary in SaveFiles.list():
		SaveFiles.delete(str(game["id"]))
	if args[2] not in ["menu_first", "new_game"]:
		for player: String in ["Zdzisia", "Kapitan Mewa"]:
			Session.start_new(player)
		if args[2] != "market":
			Session.game = {}
	get_tree().change_scene_to_file(Session.MARKET if args[2] == "market" else Session.MENU)
	for i: int in 3:
		await get_tree().process_frame
	var menu := get_tree().current_scene
	match args[2]:
		"new_game": menu.call("open", NewGameWindow.new())
		"saves": menu.call("open", SavesWindow.new())
		"settings": menu.call("open", SettingsWindow.new())
		"menu":
			Updater.remote = {"build": 12, "packs": {"desktop": {"size": 3500000}}}
			Updater._set_state("available")
	for i: int in 6:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(args[0].path_join(args[2] + args[1] + ".png"))
	print("saved ", args[2])
	get_tree().quit()
