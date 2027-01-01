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
		if args[2] not in ["market", "arena", "cards", "versus", "reward", "levels", "stall", "tailor", "errands", "rivals"] and not args[2].begins_with("land"):
			Session.game = {}
	var fight := args[2].begins_with("fight")
	if args[2] in ["versus", "reward"]:
		Collection.set_hero(Session.game, 2, &"iskrak")
		DuelMatch.current = DuelMatch.new(Session.game, BattleAi.Level.NORMAL, 4)
		DuelMatch.current.record(0, 1, 0)
		if args[2] == "reward":
			DuelMatch.current.record(1, 2, 0)
	if args[2] == "levels":
		for i: int in 15:
			Collection.scan(Session.game, &"iskrak")
		for i: int in 2:
			Collection.scan(Session.game, &"glazomir")
	if args[2].begins_with("land"):
		_trip(args[2])
	if args[2] == "cards":
		for id: StringName in [&"zgliszcz", &"switka", &"perlosz", &"krag_ognia", &"mlot_dzwonnika", &"echo", &"lyk_z_targu"]:
			Collection.add(Session.game, id)
		Collection.set_hero(Session.game, 0, &"zgliszcz")
		Collection.set_hero(Session.game, 1, &"perlosz")
		Collection.set_hero(Session.game, 2, &"switka")
	var places := {"market": Session.MARKET, "stall": Session.MARKET, "tailor": Session.MARKET, "errands": Session.MARKET, "rivals": Session.MARKET, "arena": Session.MARKET, "cards": Session.CARDS, "versus": Session.VERSUS, "reward": Session.VERSUS, "levels": Session.CARDS}
	get_tree().change_scene_to_file(Session.BATTLE if fight else Session.LAND if args[2].begins_with("land") else places.get(args[2], Session.MENU))
	for i: int in 3:
		await get_tree().process_frame
	var menu := get_tree().current_scene
	if fight:
		await _fight(menu, args[2])
	if args[2].begins_with("land") and args[2] != "land_welcome":
		await _land(menu, args[2])
	match args[2]:
		"model": await _model(menu)
		"card_near": _card_sizes(menu)
		"frames": _all_frames(menu)
		"skills": _all_skills(menu)
		"stall":
			Trade.restock(Session.game, 3)
			var window := StallWindow.new()
			menu.call("open", window)
			window.pick(Trade.stall(Session.game)[0])
		"tailor":
			Session.game["sparks"] = 700
			var window := TailorWindow.new()
			menu.call("open", window)
			window.pick(&"granat")
			window.pick(&"lod")
		"errands":
			for i: int in 3:
				Session.game["errands"][0]["have"] = Session.game["errands"][0]["need"]
			menu.call("open", ErrandsWindow.new())
		"rivals":
			Session.game["stars"].merge({"szprot": 3, "cesia": 1, "mruk": 4, "pyl": 2}, true)
			var window := RivalsWindow.new()
			menu.call("open", window)
			window.choose(&"szprot")
		"levels": menu.call("choose", 0, -1)
		"versus": menu.call("choose", 1)
		"arena": menu.call("open", ArenaWindow.new())
		"new_game": menu.call("open", NewGameWindow.new())
		"saves": menu.call("open", SavesWindow.new())
		"settings": menu.call("open", SettingsWindow.new())
		"menu":
			Updater.remote = {"build": 12, "packs": {"desktop": {"size": 3500000}}}
			Updater._set_state("available")
	for i: int in (0 if fight else 6):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(args[0].path_join(args[2] + args[1] + ".png"))
	print("saved ", args[2])
	get_tree().quit()


## fight_1 (touch buttons), fight_2 (a storm), fight_picture, fight_sun, fight_boom, fight_spikes: plays by AI until the moment.
func _fight(battle: Node, shot: String) -> void:
	var Battle := preload("res://src/battle/battle.gd")
	var teams: Dictionary = {"fight_2": [&"szkwalia", &"iskrak"], "fight_spikes": [&"glazomir", &"iskrak"], "fight_wave": [&"perlosz", &"zgliszcz"],
		"fight_rain": [&"switka", &"perlosz"], "fight_dark": [&"zgliszcz", &"switka"]}
	if teams.has(shot):
		Battle.mine = Heroes.get_hero(teams[shot][0])
		Battle.theirs = Heroes.get_hero(teams[shot][1])
		Battle.arena = {"fight_wave": &"rafa", "fight_rain": &"zegar", "fight_dark": &"dziupla"}.get(shot, &"plac")
		get_tree().change_scene_to_file(Session.BATTLE)
		for i: int in 3:
			await get_tree().process_frame
		battle = get_tree().current_scene
	var sim: BattleSim = battle.get("sim")
	var view: BattleView = battle.get("view")
	var hud: BattleHud = battle.get("hud")
	hud.touch = shot != "fight_2"
	battle.set("_lead_in", 0.01)
	var me: BattleSim.Fighter = battle.get("me")
	var ai := BattleAi.new(sim, me, BattleAi.Level.HARD, 5)
	battle.set("_ai", BattleAi.new(sim, battle.get("foe"), BattleAi.Level.NORMAL, 9))
	battle.set_process(false)
	hud.active = true
	(battle.get("_banner") as Label).text = ""
	view.appear(me)
	for i: int in 60 * 5:
		ai.step()
		(battle.get("_ai") as BattleAi).step()
		sim.step()
	sim.events.clear()
	if shot != "fight_1":
		var foe: BattleSim.Fighter = battle.get("foe")
		foe.safe = 0.0
		foe.at = Vector2(4, 1)
		me.at = Vector2(0.5 if shot == "fight_2" else -2.0, 2.5)
		me.casting = -1
		me.stun = 0.0
		me.charge = 100.0
		me.rush_left = 0.0
		sim.cast(me, 4, foe.at - me.at)
	var steps: int = {"fight_1": 40, "fight_2": 60, "fight_picture": 1, "fight_sun": 82, "fight_boom": 104, "fight_spikes": 84, "fight_wave": 50, "fight_rain": 90, "fight_dark": 86}[shot]
	for i: int in steps:
		if shot == "fight_1":
			ai.step()
			(battle.get("_ai") as BattleAi).step()
		sim.step()
		battle.call("_news")
		view.picture = view.picture if shot == "fight_picture" else 0.0
		view.show_state(BattleSim.STEP, 1.0)
		await get_tree().process_frame  # one frame = one step (--fixed-fps 60)
	if shot == "fight_picture":
		battle.call("_news")
		for i: int in 14:
			view.show_state(0.04, 1.0)
			await get_tree().process_frame


## land_welcome, land_start, land_<hero>: beside that hero with the light on, land_caught, land_duel.
func _trip(shot: String) -> void:
	if shot != "land_welcome":
		Session.game["trips"] = 1
	Expedition.current = Expedition.new(Session.game, 3)
	Expedition.current.sim = LandSim.new(Heroes.IDS, [&"echo", &"gejzer"], 6)


func _land(land: Node, shot: String) -> void:
	var sim: LandSim = land.get("sim")
	var view: LandView = land.get("view")
	var hud: LandHud = land.get("hud")
	hud.touch = true
	land.set_process(false)
	var id := {"land_start": &"", "land_caught": &"switka", "land_duel": &"zgliszcz", "land_dark": &"iskrak"}.get(shot, StringName(shot.trim_prefix("land_"))) as StringName
	if id:
		var c := sim.creatures[Heroes.IDS.find(id)]
		c.willing = shot == "land_zgliszcz"
		sim.at = c.at + (Vector2(-3, 2) if shot == "land_duel" else Vector2(-5.0, 3.0))
		sim.beam = (c.at - sim.at).normalized()
		sim.light(shot != "land_duel")
		if shot == "land_dark":
			sim.energy = 0.05
		c.progress = 0.97 if shot == "land_caught" else 0.3
		if shot == "land_caught":
			c.mood = LandSim.Mood.CALM
	else:
		sim.move = Vector2(0.6, 0.8)
	view.call("_move_camera", 1.0)
	# frames nobody sees are not drawn (needs --fixed-fps; would not work with GPU particles)
	RenderingServer.render_loop_enabled = false
	for i: int in 40:
		if i == 35:
			RenderingServer.render_loop_enabled = true
		if land.get("_window") == null:
			sim.step()
			land.call("_news")
			view.show_state(LandSim.STEP, 1.0)
			land.call("_show_prize")
		await get_tree().process_frame


## One card in the sizes used by the game: above the whole picture, below the nearer part.
func _card_sizes(menu: Node) -> void:
	var back := ColorRect.new()
	back.color = UiTheme.NIGHT
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	menu.add_child(back)
	for near: int in 2:
		var x := 30.0 + near * 625.0
		for height: float in [560.0, 262.0, 145.0]:
			var view := CardView.new(Cards.get_card(&"iskrak"), height)
			view.level = 3
			if near == 0:
				view.part = Rect2(0, 0, 1, 1)
			view.position = Vector2(x, 60.0 if height != 145.0 else 400.0)
			if height == 145.0:
				view.position.x = x - 170.0
			back.add_child(view)
			x += height * 150.0 / 210.0 + 22.0


## Every frame big and small, and the back.
func _all_frames(menu: Node) -> void:
	var back := ColorRect.new()
	back.color = UiTheme.NIGHT
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	menu.add_child(back)
	var ids: Array[StringName] = [&"iskrak", &"perlosz", &"glazomir", &"szkwalia", &"switka", &"zgliszcz", &"echo", &"mlot_dzwonnika"]
	for small: int in 2:
		for i: int in ids.size():
			var view := CardView.new(Cards.get_card(ids[i]), 139.0 if small else 300.0)
			view.level = 0 if small or view.card.type != Cards.Type.HERO else 2
			view.face_down = i == 7
			view.position = Vector2(20 + i * 110, 660) if small else Vector2(25 + (i % 4) * 235, 12 + (i / 4) * 316)
			if small:
				view.position = Vector2(970 + (i % 2) * 130, 20 + (i / 2) * 165)
			back.add_child(view)


## Every card that is not a hero, in the size of the list and smaller.
func _all_skills(menu: Node) -> void:
	var back := ColorRect.new()
	back.color = UiTheme.NIGHT
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	menu.add_child(back)
	var at := 0
	for id: StringName in Cards.all():
		if Cards.get_card(id).type == Cards.Type.HERO:
			continue
		var view := CardView.new(Cards.get_card(id), 172.0)
		view.position = Vector2(8 + (at % 10) * 127, 6 + (at / 10) * 179)
		back.add_child(view)
		at += 1


## A hero from all sides: standing, running, striking; below as seen in a fight.
func _model(menu: Node) -> void:
	menu.queue_free()
	await get_tree().process_frame
	var world := Node3D.new()
	get_tree().root.add_child(world)
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color("#4a3f6b")
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color("#9a94c8")
	sky.environment.ambient_light_energy = 0.6
	world.add_child(sky)
	for turn: Array in [[Vector3(-42, 28, 0), Color("#ffe8cc"), 1.3], [Vector3(-20, 200, 0), Color("#a090ff"), 0.7]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = turn[0]
		sun.light_color = turn[1]
		sun.light_energy = turn[2]
		world.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 5.6
	camera.position = Vector3(0, 1.9, 12)
	camera.rotation_degrees.x = -7.0
	world.add_child(camera)
	camera.make_current()
	if OS.has_environment("NEAR"):
		camera.size = 2.75
		camera.position = Vector3(0, 3.4, 12)
	var sim := BattleSim.new()
	var id := StringName(OS.get_environment("HERO")) if OS.has_environment("HERO") else &"iskrak"
	var f := sim.add(Heroes.get_hero(id), 0, Vector2.ZERO)
	for i: int in 10:
		var low := i >= 5
		if OS.has_environment("NEAR") and i not in [0, 1, 3]:
			continue
		var body := HeroBody.new(Heroes.get_hero(id))
		world.add_child(body)
		var angle: float = ([0.9, 0.0, 1.57, 3.14, -2.2] as Array[float])[i % 5]
		f.facing = Vector2.from_angle(angle)
		for n: int in 47 + i * 3:
			body.animate(1.0 / 60.0, f, f.facing * (6.0 if low else 0.0))
			if low and i >= 8 and n == 38 + i * 3:
				body.strike()
		body.position = Vector3((i % 5 - 2) * 1.95, -1.9 if low else 0.75, 0)
		if OS.has_environment("NEAR"):
			body.position.x = [-1.55, 0.0, 0.0, 1.55][i]
		if low:
			body.rotate_x(0.75)
	for i: int in 3:
		await get_tree().process_frame
