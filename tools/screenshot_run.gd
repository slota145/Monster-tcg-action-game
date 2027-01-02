extends Node
## Takes one picture: arguments are the folder, a tag for the file name and the name of the shot.
## Uses its own saves and settings, never the player's.


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	SaveFiles.folder = "user://shots/%s%s" % [args[2], args[1]]
	Settings.file = "user://shots/none.cfg"
	if OS.has_environment("QUALITY"):  # 0 = low, 1 = medium, 2 = high
		Settings.quality = int(OS.get_environment("QUALITY")) as Settings.Quality
	Lang.use(OS.get_environment("GAME_LANG"))  # Polish when not given
	for game: Dictionary in SaveFiles.list():
		SaveFiles.delete(str(game["id"]))
	if args[2] not in ["menu_first", "new_game"]:
		for player: String in ["Zdzisia", "Kapitan Mewa"]:
			Session.start_new(player)
		if args[2] not in ["market", "arena", "cards", "versus", "reward", "levels", "stall", "tailor", "errands", "rivals"] and not args[2].begins_with("land") and not args[2].begins_with("hub"):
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
		for id: StringName in [&"velmo", &"fulmi", &"kettlo", &"zgliszcz", &"switka", &"perlosz", &"rootusk", &"umbrelle", &"basalda", &"rimvald", &"glimra", &"tarkana", &"sirrok", &"ossandra", &"benthra", &"aurelin", &"morvane", &"mirello", &"krag_ognia", &"mlot_dzwonnika", &"echo", &"lyk_z_targu"]:
			Collection.add(Session.game, id)
		Collection.set_hero(Session.game, 0, &"zgliszcz")
		Collection.set_hero(Session.game, 1, &"kettlo")
		Collection.set_hero(Session.game, 2, &"velmo")
	var places := {"market": Session.MARKET, "stall": Session.MARKET, "tailor": Session.MARKET, "errands": Session.MARKET, "rivals": Session.MARKET, "arena": Session.MARKET, "cards": Session.CARDS, "versus": Session.VERSUS, "reward": Session.VERSUS, "levels": Session.CARDS}
	if args[2].begins_with("hub"):
		places[args[2]] = Session.MARKET
		Session.game["trips"] = 1
		if OS.has_environment("CYNDRA"):  # it has been visited, its forge stands here
			Lands.visit(Session.game, Lands.CYNDRA)
		if OS.has_environment("NERETH"):
			Lands.visit(Session.game, Lands.NERETH)
		if OS.has_environment("OVER"):  # where the colossus stands
			Session.game["land"] = OS.get_environment("OVER")
	get_tree().change_scene_to_file(Session.BATTLE if fight else Session.LAND if args[2].begins_with("land") else places.get(args[2], Session.MENU))
	for i: int in 3:
		await get_tree().process_frame
	var menu := get_tree().current_scene
	if fight:
		await _fight(menu, args[2])
	if args[2].begins_with("skill_"):
		for card: String in args[2].trim_prefix("skill_").split(","):
			await _skill(StringName(card), args[0], args[1])
		get_tree().quit()
		return
	if args[2].begins_with("impact_"):
		for card: String in args[2].trim_prefix("impact_").split(","):
			await _impact(card, args[0], args[1])
		get_tree().quit()
		return
	if args[2].begins_with("land") and args[2] != "land_welcome":
		await _land(menu, args[2])
	if menu.get("sim") is HubSim:
		await _hub(menu, args[2])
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
			window.choose(StringName(OS.get_environment("WHO") if OS.has_environment("WHO") else "szprot"))
		"levels": menu.call("choose", 0, -1)
		"cards" when OS.has_environment("SLOT"):  # the second hero; SLOT=-1 is the hero, 0-4 a card
			menu.call("choose", 1, int(OS.get_environment("SLOT")))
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
	if OS.has_environment("STATS"):  # what the phone has to draw
		print("saved stats: %d objects, %d triangles, %d draw calls" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("saved ", args[2])
	get_tree().quit()


## hub: the whole town from afar; hub_<place> (see HubSim.PLACES), hub_<x>,<y>: the keeper stands there. TOUCH=1: with the joystick.
func _hub(market: Node, shot: String) -> void:
	var view: HubView = market.get("view")
	var sim: HubSim = market.get("sim")
	if shot == "hub":
		view.set("_flight", HubView.FLIGHT)
		market.set_process(false)
		view.show_state(0.0, 1.0)
		return
	view.set("_flight", 0.0)
	if OS.has_environment("WHO"):  # WHO=mruk,trach,pyl: these rivals wait by the arena
		for old: Node3D in view.people[&"rywale"]:
			old.queue_free()
		view.people.erase(&"rywale")
		var spots: Array[Vector2] = (market.get_script() as GDScript).get("RIVALS_AT")
		for i: int in spots.size():
			view.stand(&"rywale", Folk.new(StringName(OS.get_environment("WHO").get_slice(",", i))), spots[i], -118.0 + 12.0 * i)
	var place := shot.trim_prefix("hub_")
	if "," in place:
		sim.at = sim.settle(Vector2(float(place.get_slice(",", 0)), float(place.get_slice(",", 1))))
	elif HubSim.PLACES.has(StringName(place)):
		sim.at = sim.settle(HubSim.PLACES[StringName(place)] + Vector2(0.5, 3.4))
	else:
		sim.at = Vector2(0.0, 3.6)
	(market.get("hud") as Control).visible = false  # drawing it without frames only fills the memory
	RenderingServer.render_loop_enabled = false  # needs --fixed-fps
	for i: int in 200:
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	(market.get("hud") as HubHud).touch = OS.has_environment("TOUCH")
	(market.get("hud") as Control).visible = true
	if shot == "hub_map":
		market.call("_set_out")
	elif OS.has_environment("FIREWORKS") or OS.has_environment("FOUNTAIN"):
		if OS.has_environment("FOUNTAIN"):
			view.fountain()
		else:
			view.fireworks()
		for i: int in 75:
			await get_tree().process_frame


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


## impact_<card>[,<card>...]: a blow in eight pictures, from just before it (every AFTER frames of 1/60 s, 3 if not given);
## <card> may also be basic_<hero>; with LAST=1 it is the last blow, with FOE=1 I am the one who is hit.
func _impact(card: String, folder: String, tag: String) -> void:
	var Battle := preload("res://src/battle/battle.gd")
	var basic := card.begins_with("basic_")
	var hero := StringName(card.trim_prefix("basic_"))
	var s: Skill = Heroes.get_hero(hero).skills[0] if basic else Cards.get_card(StringName(card)).skill
	if not basic:
		hero = &"zgliszcz"
		for id: StringName in Heroes.IDS:
			if s.element in Cards.get_card(id).elements:
				hero = id
				break
		if Cards.get_card(StringName(card)).owner:
			hero = Cards.get_card(StringName(card)).owner
	var red := OS.get_environment("FOE") != ""
	var who := Heroes.get_hero(hero) if basic else Heroes.with_cards(hero, [StringName(card), &"echo", &"echo", StringName(card)], &"")
	var other := Heroes.get_hero(StringName(OS.get_environment("HERO")) if OS.has_environment("HERO") else (&"glazomir" if hero != &"glazomir" else &"iskrak"))
	Battle.mine = other if red else who
	Battle.theirs = who if red else other
	get_tree().change_scene_to_file(Session.BATTLE)
	for i: int in 3:
		await get_tree().process_frame
	var battle := get_tree().current_scene
	battle.set_process(false)
	battle.set("_lead_in", 0.0)
	(battle.get("_banner") as Label).text = ""
	var sim: BattleSim = battle.get("sim")
	(battle.get("hud") as BattleHud).active = true
	var me: BattleSim.Fighter = battle.get("foe" if red else "me")
	var foe: BattleSim.Fighter = battle.get("me" if red else "foe")
	var ai: BattleSim.Fighter = battle.get("foe")
	ai.hero.speed = 0.01  # the rival only stands there
	ai.waits.fill(99.0)
	me.waits.fill(0.0)
	me.at = Vector2(-2.0, 2.6)
	foe.at = me.at + Vector2(2.4 if s.kind in [Skill.Kind.NOVA, Skill.Kind.SLASH] else 4.2, 0)
	me.charge = 100.0
	if OS.get_environment("LAST"):
		foe.health = 1.0
	get_viewport().disable_3d = true
	for i: int in 90:
		(battle.get("view") as BattleView).show_state(BattleSim.STEP, 1.0)
		await get_tree().process_frame
	sim.cast(me, 0 if basic else (4 if s.ultimate else 1), foe.at - me.at)
	var before := foe.health
	var size := Vector2i(800, 450)
	var sheet := Image.create(size.x * 2, size.y * 4, false, Image.FORMAT_RGB8)
	for i: int in 400:
		battle.call("_process", BattleSim.STEP)
		(battle.get("view") as BattleView).picture = 0.0
		await get_tree().process_frame
		if me.casting < 0 and i > 2:  # cast once, not again
			me.waits.fill(99.0)
			me.charge = 0.0
		if foe.health != before:
			break
	var after := int(OS.get_environment("AFTER")) if OS.has_environment("AFTER") else 3
	for i: int in 8:
		for k: int in after:
			get_viewport().disable_3d = k < after - 1
			battle.call("_process", BattleSim.STEP)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var shot := get_viewport().get_texture().get_image()
		shot.convert(Image.FORMAT_RGB8)
		shot.resize(size.x, size.y, Image.INTERPOLATE_BILINEAR)
		sheet.blit_rect(shot, Rect2i(Vector2i.ZERO, size), Vector2i(i % 2 * size.x, i / 2 * size.y))
	sheet.save_png(folder.path_join("impact_%s%s.png" % [card, tag]))
	get_viewport().disable_3d = false
	print("saved impact_", card)


## skill_<card>[,<card>...]: four moments of that skill in one picture (times after the cast in SECONDS, or chosen by kind).
func _skill(card: StringName, folder: String, tag: String) -> void:
	var Battle := preload("res://src/battle/battle.gd")
	var what := Cards.get_card(card)
	var hero := &"zgliszcz" if what.elements[0] in [Elements.Kind.DARK, Elements.Kind.NONE] else &""
	for id: StringName in Heroes.IDS:
		if hero.is_empty() and what.elements[0] in Cards.get_card(id).elements:
			hero = id
	if what.owner:
		hero = what.owner
	elif OS.has_environment("HERO"):
		hero = StringName(OS.get_environment("HERO"))
	Battle.mine = Heroes.with_cards(hero, [card, &"echo", &"echo", card], &"")
	Battle.theirs = Heroes.get_hero(&"glazomir" if hero != &"glazomir" else &"iskrak")
	var red := OS.get_environment("FOE") != ""  # the same skill, used by the enemy
	if red:
		var hers := Battle.mine
		Battle.mine = Battle.theirs
		Battle.theirs = hers
	Battle.arena = &"plac"
	get_tree().change_scene_to_file(Session.BATTLE)
	for i: int in 3:
		await get_tree().process_frame
	var battle := get_tree().current_scene
	battle.set_process(false)
	battle.set("_lead_in", 0.0)
	(battle.get("_banner") as Label).text = ""
	var sim: BattleSim = battle.get("sim")
	var view: BattleView = battle.get("view")
	(battle.get("hud") as BattleHud).active = true
	(battle.get("hud") as BattleHud).touch = OS.has_environment("TOUCH")
	var me: BattleSim.Fighter = battle.get("me")
	var foe: BattleSim.Fighter = battle.get("foe")
	if red:
		me = battle.get("foe")
		foe = battle.get("me")
	me.at = Vector2(-2.6, 2.6)
	foe.at = Vector2(2.6, 2.6)
	var s := what.skill
	match s.kind:
		Skill.Kind.NOVA, Skill.Kind.SLASH, Skill.Kind.STORM, Skill.Kind.SHIELD: foe.at = me.at + Vector2(2.9, 0.3)
	if s.kind == Skill.Kind.BEAM:  # around the corner, off the edge of the arena
		me.at = Vector2(-5.0, 7.0)
		foe.at = Vector2(1.5, 7.0)
	me.charge = 100.0
	me.health *= 0.6
	var slot := 4 if s.ultimate else 1
	var end := s.windup + s.delay
	var times: Array[float] = [end + 0.08, end + 0.25, end + 0.6, end + 1.3]
	if s.kind == Skill.Kind.SHOT:
		times = [s.windup + 0.12, s.windup + 0.28, s.windup + 0.6, s.windup + 1.1]
	if s.trick in [Skill.Trick.TWISTER, Skill.Trick.SWARM, Skill.Trick.CHASE, Skill.Trick.FINALE]:
		times = [s.windup + 0.3, s.windup + 0.8, s.windup + 1.4, s.windup + (3.1 if s.trick == Skill.Trick.FINALE else 2.1)]
	if s.trick in [Skill.Trick.STICK]:
		times = [0.3, 0.6, 1.14, 1.3]
	if s.trick in [Skill.Trick.SUCTION] or (s.ultimate and s.element == Elements.Kind.FIRE):
		times = [end - 0.35, end + 0.1, end + 0.3, end + 1.2]
	if s.trick == Skill.Trick.WAVES:
		times = [end - 0.1, end + 0.08, end + 0.36, end + 0.64]
	if s.trick == Skill.Trick.TRAP:
		foe.at += Vector2(0, -4)
	if s.trick in [Skill.Trick.SHELL, Skill.Trick.ANSWER, Skill.Trick.LUCKY]:
		times = [0.2, 0.9, 1.6, 4.14]
	if s.trick == Skill.Trick.DEFLECT:
		foe.at = me.at + Vector2(5.5, 0)
		foe.hero = Heroes.get_hero(&"iskrak")
		sim.cast(foe, 0, me.at - foe.at)
		for i: int in 7:
			sim.step()
		times = [0.14, 0.2, 0.28, 0.45]
	if me.has(Passives.Kind.SHADE):
		me.shade = Vector2(0.6, 6.2)
	if s.trick == Skill.Trick.FURROW:
		times = [0.25, 0.5, 1.1, 1.5]
	elif s.trick == Skill.Trick.HALVES:
		times = [0.8, end + 0.1, end + s.gap - 0.15, end + s.gap + 0.1]
	if me.has(Passives.Kind.PARCELS):
		for spot: Vector2 in [Vector2(-0.5, 5.2), Vector2(2.0, 0.2)]:
			me.at = spot
			sim.call("_leave_parcel", me)
		me.at = Vector2(-2.6, 2.6)
	if me.has(Passives.Kind.KETTLE) and OS.get_environment("GIANT"):
		me.pressure = 100.0
		me.stolen = 3
	if s.trick == Skill.Trick.LADLE:  # a cooled rock is waiting to be melted
		sim.call("_pool", me, s, Vector2(4.6, 3.6))
		sim.pools[0].left = 0.01
		times = [s.windup + 0.25, end + 0.06, end + 0.32, end + 1.0]
	if s.trick == Skill.Trick.THIN_ICE:
		times = [end + 0.05, end + 0.3, end + 0.7, end + 1.4]
	if s.trick == Skill.Trick.ZERO:  # two sparks fly in and stay in the air
		me.frozen = 180.0
		me.frozen_left = 4.0
		foe.at = me.at + Vector2(3.4, 0.4)
		times = [s.windup + 0.25, end - 0.3, end + 0.05, end + 0.25]
	if s.trick == Skill.Trick.WATCH:
		me.stolen = 3
		times = [end - 0.35, end - 0.05, end + 0.1, end + 0.3]
	if s.trick == Skill.Trick.FOREST:
		times = [s.windup + 0.35, s.windup + 1.2, end - 0.1, end + 0.12]
	if s.trick == Skill.Trick.ANTLERS:
		times = [end + 0.05, end + 0.3, end + 0.7, end + 1.6]
	if s.trick == Skill.Trick.CROWN:
		times = [end + 0.05, end + 0.5, end + 1.0, end + 1.5]
	if s.trick == Skill.Trick.PAL:
		times = [end + 0.3, end + 0.75, end + 1.0, end + 1.15]
	if s.trick == Skill.Trick.WOLVES:
		times = [0.15, 0.25, 0.35, 0.45]
	if s.trick in [Skill.Trick.PINCH, Skill.Trick.LURE]:
		times = [end - 0.25, end - 0.05, end + 0.06, end + 0.3]
	if me.has(Passives.Kind.SPLIT):
		for spot: Vector2 in [Vector2(0.4, 4.6), Vector2(4.6, 0.6)]:
			sim.call("_plant", me, spot, 3)
		if s.trick == Skill.Trick.GEM:
			times = [end - 0.08, end + 0.08, end + 0.76, end + 0.92]
			foe.at = me.at + Vector2(8.6, -1.0)
		elif s.trick == Skill.Trick.MASTERPIECE:
			times = [end - 0.12, end + 0.3, end + 1.3, end + BattleSim.RAYS_END + 0.06]
	if s.trick == Skill.Trick.DARE:  # he takes the challenge; her answer is the third hit in a row
		me.streak = 2
		me.streak_left = 9.0
		times = [0.24, 0.5, 0.64, 0.95]
	if s.trick == Skill.Trick.DANCE:  # bones of skills that missed come back through him
		for spot: Vector2 in [Vector2(-0.5, 5.2), Vector2(4.8, 5.0), Vector2(3.0, -0.6)]:
			var bone := BattleSim.Bone.new()
			bone.id = 9000 + sim.bones.size()
			bone.by = me.id
			bone.at = spot
			bone.left = 9.0
			sim.bones.append(bone)
		times = [s.windup + 0.12, s.windup + 0.4, s.windup + 1.1, s.windup + s.lasts + 0.35]
	if s.trick == Skill.Trick.NOTE:
		foe.at = me.at + Vector2(4.6, 0.3)
		foe.health *= 0.5
		times = [0.3, 0.9, s.windup + s.lasts - 0.06, s.windup + s.lasts + 0.06]
	if s.trick == Skill.Trick.STROKE:
		me.colour = OS.get_environment("COLOUR").to_int()
	if s.trick == Skill.Trick.VERNISSAGE:
		times = [end - 0.25, end + 0.06, end + BattleSim.BAND_GAP * 2.0 + 0.3, end + BattleSim.BAND_GAP * 2.0 + BattleSim.BANDS_END + 0.06]
	if s.trick == Skill.Trick.CLAWS:
		foe.fear = 0.8
		times = [s.windup + 0.08, s.windup + BattleSim.SMOKE + 0.1, s.windup + BattleSim.SMOKE + s.delay + 0.05, s.windup + BattleSim.SMOKE + s.delay + 0.3]
	if s.trick == Skill.Trick.NIGHT:
		foe.at = me.at + Vector2(4.2, 0.3)
		foe.fear = 1.0
		var first := s.windup + BattleSim.NIGHT_FIRST
		times = [first + 0.3, first + BattleSim.NIGHT_WARNS + 0.07, first + BattleSim.NIGHT_WARNS + 0.25, first + 2.0 * BattleSim.NIGHT_WARNS + BattleSim.NIGHT_GAP + 0.07]
	if s.trick == Skill.Trick.DOUBLE:
		foe.at = me.at + Vector2(5.0, -1.2)
		times = [s.windup + 0.12, s.windup + 0.9, s.windup + 2.0, s.windup + 2.45]
	if s.trick == Skill.Trick.ENCORE:  # ROLE=<card> is what he has stolen
		if OS.has_environment("ROLE"):
			sim.call("_steal", foe, Cards.get_card(StringName(OS.get_environment("ROLE"))).skill)
		times = [s.windup + 0.35, end - 0.05, end + 0.12, end + 0.4]
	if s.trick == Skill.Trick.BATS:
		me.health *= 0.5
		times = [s.windup + 0.22, s.windup + 0.45, s.windup + 0.62, s.windup + 0.95]
	if s.trick == Skill.Trick.MOON:
		foe.at = me.at + Vector2(3.6, 0.4)
		me.health *= 0.5
		times = [s.windup + 0.35, end + 0.08, end + 0.75, end + 1.4]
	if s.trick == Skill.Trick.CATCH:
		times = [s.windup + 0.12, s.windup + 0.3, s.windup + 0.5, s.windup + 0.72]
	if s.trick == Skill.Trick.EXPRESS:
		times = [0.05, end + 0.04, end + 0.15, end + 0.35]
	if s.trick in [Skill.Trick.BILL, Skill.Trick.FISTS]:
		times = [end - 0.1, end + 0.05, end + 0.4, end + 1.2]
	get_viewport().disable_3d = true  # frames nobody sees; much quicker without a graphics card
	for i: int in 90:  # the heroes come in
		view.show_state(BattleSim.STEP, 1.0)
		await get_tree().process_frame
	var aim := Vector2(5.2, 0.0)
	if s.kind == Skill.Kind.BEAM:
		aim = Vector2(3.25, BattleSim.HALF.y - 7.0)
	sim.cast(me, slot, aim)
	var size := Vector2i(800, 450)
	var sheet := Image.create(size.x * 2, size.y * 2, false, Image.FORMAT_RGB8)
	var now := 0.0
	for i: int in 4:
		while now < times[i]:
			now += BattleSim.STEP
			get_viewport().disable_3d = times[i] - now > 1.5 * BattleSim.STEP
			if s.trick in [Skill.Trick.ANSWER, Skill.Trick.DARE] and sim.ready(foe, 0):
				sim.cast(foe, 0, me.at - foe.at)
			if s.trick == Skill.Trick.ZERO and absf(now - 0.8) < BattleSim.STEP * 0.5:
				for off: float in [-1.6, 1.4]:
					sim.call("_shot", foe, Heroes.get_hero(&"iskrak").basic, me.at + Vector2(3.2, off), Vector2.LEFT)
			if s.trick == Skill.Trick.GEM and now > end + 0.35 and sim.ready(me, 0):
				sim.cast(me, 0, sim.crystals[-1].at - me.at)
			if s.trick == Skill.Trick.DOUBLE:  # he slips away
				me.move = Vector2(-0.35, 1.0) if now < 0.75 else Vector2.ZERO
			if s.trick == Skill.Trick.DOUBLE and now > 1.9 and not sim.helpers.is_empty():  # somebody breaks it
				sim.call("_hurt_double", sim.helpers[-1], foe, 9.0)
			if s.trick == Skill.Trick.MOON and now > end + 0.3 and sim.ready(me, 0):
				sim.cast(me, 0, foe.at - me.at)
			if s.trick == Skill.Trick.TRAP and now > 0.7:
				foe.move = Vector2(0, 1)
			sim.step()
			battle.call("_news")
			(battle.get("_banner") as Label).text = ""  # in the game it is gone before the fight goes on
			view.picture = 0.0
			view.show_state(BattleSim.STEP, 1.0)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var shot := get_viewport().get_texture().get_image()
		shot.convert(Image.FORMAT_RGB8)
		shot.resize(size.x, size.y, Image.INTERPOLATE_BILINEAR)
		sheet.blit_rect(shot, Rect2i(Vector2i.ZERO, size), Vector2i(i % 2 * size.x, i / 2 * size.y))
	sheet.save_png(folder.path_join("skill_%s%s.png" % [card, tag]))
	get_viewport().disable_3d = false
	print("saved skill_", card)


## land_welcome, land_start, land_<hero>: beside that hero with the light on, land_caught, land_duel.
func _trip(shot: String) -> void:
	if shot != "land_welcome":
		Session.game["trips"] = 1
	for land: StringName in [Lands.CYNDRA, Lands.NERETH]:
		if not shot.begins_with("land_" + land):
			continue
		if not shot.ends_with("welcome"):
			Lands.visit(Session.game, land)
		Session.game["land"] = String(land)
		Expedition.current = Expedition.new(Session.game, 3)
		var heroes: Array[StringName] = []
		heroes.assign(Expedition.RESIDENTS[land] + Expedition.GUESTS[land])
		Expedition.current.sim = Expedition.kingdom(land, heroes, [&"echo", &"gejzer"], 6, [0] if OS.has_environment("FOUND") else [])
		return
	Expedition.current = Expedition.new(Session.game, 3)
	Expedition.current.sim = LandSim.new(Heroes.WILD, [&"echo", &"gejzer"], 6)
	if shot == "land_track":
		Expedition.current.sim.track = LandSim.START + Vector2(4, 2)
	for id: StringName in Strangers.IDS:
		if shot == "land_" + id or (shot == "land_boss" and id == &"kettlo"):
			Expedition.current.stranger = id
			Expedition.current.sim = LandSim.new([id], [&"echo"], 6)


func _land(land: Node, shot: String) -> void:
	var sim: LandSim = land.get("sim")
	var view: LandView = land.get("view")
	var hud: LandHud = land.get("hud")
	hud.touch = true
	hud.visible = not OS.has_environment("BARE")
	land.set_process(false)
	if sim is KingdomSim:  # land_cyndra (the arrival), land_cyndra_<x>,<y>; COLD=7: the lava has just cooled
		await _kingdom(land, sim as KingdomSim, view as KingdomView, hud, shot.trim_prefix("land_cyndra").trim_prefix("land_nereth").trim_prefix("_"))
		return
	var id := {"land_start": &"", "land_track": &"", "land_boss": &"kettlo", "land_caught": &"switka", "land_duel": &"zgliszcz", "land_dark": &"iskrak"}.get(shot, StringName(shot.trim_prefix("land_"))) as StringName
	if id:
		var c := sim.creatures[maxi(0, Heroes.WILD.find(id)) if id not in Strangers.IDS else 0]
		c.willing = shot in ["land_zgliszcz", "land_kettlo"]
		sim.at = c.at + (Vector2(-3, 2) if shot in ["land_duel", "land_boss"] else Vector2(-3.8, 2.4))
		sim.beam = (c.at - sim.at).normalized()
		sim.light(shot not in ["land_duel", "land_boss"])
		if id == &"fulmi":  # two of the three, close to him
			sim.carried = 1
			sim.clock = 23.0
			sim.parcels = [sim.at + Vector2(-2, 3), sim.parcels[0]]
		elif id == &"basalda":
			c.heat = 0.5
		elif id == &"glimra":
			var goals: Array[Vector2] = [sim.prisms[1].at, sim.prisms[2].at, c.at]
			for i: int in 3:
				sim.prisms[i].way = (goals[i] - sim.prisms[i].at).angle()
			sim.at = sim.prisms[0].at + (sim.prisms[0].at - c.at).normalized() * 2.6
			sim.aim = sim.prisms[0].at - sim.at
			sim.beam = sim.aim.normalized()
		elif id == &"tarkana":
			sim.at = c.at + Vector2(-2.4, 1.6)
			c.aiming = 0.9
			c.row = 1
		elif id == &"ossandra":
			sim.light(false)
			sim.at = c.at + Vector2(-2.6, 1.6)
			c.row = 3
		elif id == &"benthra":
			sim.light(false)
			c.row = 2
			c.tune = 1.5
			c.voice = 1.5
			c.listens = true
			c.asked = true
			c.answer = 0.4
			c.left = 4.0
		elif id == &"aurelin":
			sim.at = c.at + Vector2(-2.2, 1.9)
			c.row = 1
			sim.tint = c.order[1]
		elif id == &"mirello":
			sim.at = sim.stage.middle + Vector2(-1.5, 5.0)
			c.row = 1
			sim.stage.act = {"bow": LandSim.Act.BOW, "end": LandSim.Act.END}.get(OS.get_environment("ACT"), LandSim.Act.GUESS) as LandSim.Act
			sim.stage.picked = 1
			sim.stage.left = 9.0
			sim.beam = (sim.stage.at[2] - sim.at).normalized()
			sim.aim = sim.stage.at[2] - sim.at
			sim.light(sim.stage.act == LandSim.Act.GUESS)
			sim.stage.lit = 2
			sim.stage.held = 0.1
		elif id == &"carmesine":
			sim.light(false)
			sim.at = c.at + Vector2(-1.7, 1.0)
			c.turn = 0.4
			c.progress = 0.5
			c.row = 1
		elif id == &"tidara":
			sim.light(false)
			sim.at = c.at + Vector2(-2.5, 1.0)
			sim.before = sim.at
			for i: int in 150:
				if not sim.wake.is_empty():
					var w := sim.wake[maxi(0, sim.wake.size() - 5)]
					sim.move = (Vector2(w.x, w.y) - sim.at).normalized()
				sim.step()
		elif id == &"morvane":
			sim.facing = sim.beam
		elif id == &"rimvald":
			sim.at = sim.floes[8].at
			sim.floes[3].broken = 5.0
			sim.floes[14].strong = 0.3
			sim.floes[8].strong = 0.8
			c.at = sim.at + Vector2(3.0, -1.6)
			sim.beam = (c.at - sim.at).normalized()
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


func _kingdom(land: Node, sim: KingdomSim, view: KingdomView, hud: LandHud, where: String) -> void:
	if "+" in where:  # many places in one run: 6,15+10,9~1 (~1 = high tide, ~0.5 = half way up)
		for one: String in where.split("+"):
			await _kingdom(land, sim, view, hud, one)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[0].path_join("%s_%s.png" % [Lands.here(Session.game), one]))
		return
	var ahead := 0.0
	var high := where.get_slice("~", 1) if "~" in where else ""
	where = where.get_slice("~", 0)
	if "," in where:
		sim.at = Vector2(float(where.get_slice(",", 0)), float(where.get_slice(",", 1)))
		sim.before = sim.at
		sim.facing = Vector2.UP
		sim.beam = Vector2.UP
		view.set("_flight", 0.0)
		view._move_camera(1.0)
		if sim is NerethSim:
			var sea := sim as NerethSim
			sea.full = float(high)
			sea.tide = NerethSim.Tide.HIGH if sea.full >= 1.0 else NerethSim.Tide.RISES if sea.full > 0.0 else NerethSim.Tide.LOW
			sea.wait = NerethSim.FULL
		if OS.has_environment("COLD"):
			(sim as CyndraSim)._breathe(true)
			(sim as CyndraSim).breath = float(OS.get_environment("COLD"))
		sim.light(OS.has_environment("LIGHT"))
	elif where != "welcome":
		ahead = float(OS.get_environment("AHEAD")) if OS.has_environment("AHEAD") else 0.2
	RenderingServer.render_loop_enabled = false
	for i: int in 24 + int(ahead * 60.0):
		if i == 20 + int(ahead * 60.0):
			RenderingServer.render_loop_enabled = true
		if where == "welcome":
			view.set("_flight", 0.0)
		if land.get("_window") == null:
			sim.step()
			land.call("_news")
			view.show_state(LandSim.STEP, 1.0)
			hud.active = not view.flying()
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
			var view := CardView.new(Cards.get_card(StringName(OS.get_environment("HERO")) if OS.has_environment("HERO") else &"iskrak"), height)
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
	var face := OS.has_environment("FACE")  # only the head and the shoulders: from five sides
	if face:
		camera.size = 1.35
		camera.position = Vector3(0, 3.78, 12)
	var giant := OS.has_environment("LOOK")  # another look of this hero (kettlo_olbrzym) takes more room
	if giant:
		camera.size *= 1.75
		camera.position.y *= 1.1
	var sim := BattleSim.new()
	var id := StringName(OS.get_environment("HERO")) if OS.has_environment("HERO") else &"iskrak"
	var f := sim.add(Heroes.get_hero(id if id not in Trade.KEEPERS and id not in Folk.ALL else &"iskrak"), 0, Vector2.ZERO)
	for i: int in 10:
		var low := i >= 5
		if face and low:
			break
		if OS.has_environment("NEAR") and i not in [0, 1, 3]:
			continue
		var body := HeroBody.keeper(Trade.look(StringName(OS.get_environment("COAT"))).color if OS.has_environment("COAT") else Trade.looks(true)[0].color, Trade.look(StringName(OS.get_environment("FLAME"))).color if OS.has_environment("FLAME") else Trade.looks(false)[0].color, id) if id in Trade.KEEPERS else HeroBody.folk(id) if id in Folk.ALL else HeroBody.new(Heroes.get_hero(id), Color.WHITE, Color.WHITE, StringName(OS.get_environment("LOOK")))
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
		if giant:
			body.position *= 1.75
		if face:
			body.position.x = (i - 2) * 0.47
			if id in Folk.ALL:  # some of them are very tall
				body.position.y -= body.part_height("head") - 1.5
			if body._parts.has("lantern"):  # it would hang in front of the next face
				body._parts["fore_r"].scale = Vector3.ONE * 0.001
				body._bend()
		if low:
			body.rotate_x(0.75)
		if OS.has_environment("WAVE"):  # in the middle of a greeting
			body.greeting = Folk.WAVE.get(id, Vector2.ONE)
			body.strike(0.9, 0.0)
			body.animate(0.45, f, Vector2.ZERO)
		if OS.has_environment("FADE"):  # as in a bush
			body.fade(float(OS.get_environment("FADE")))
	for i: int in 3:
		await get_tree().process_frame
