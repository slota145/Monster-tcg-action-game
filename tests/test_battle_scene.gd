extends "res://tests/test_base.gd"
## A whole duel on the screen: arena window, fingers on the buttons, the ultimate, pause, the end and the way back.

const DIR := "user://test_battle_scene"


func run() -> void:
	SaveFiles.folder = DIR
	Settings.file = DIR + "/none.cfg"
	remove_tree(DIR)
	var session := root.get_node("Session")
	session.call("start_new", "Mewa")
	root.size = Vector2i(1280, 720)
	change_scene_to_file("res://scenes/market.tscn")
	await wait_frames(4)
	current_scene.get("view").set("_flight", 0.0)  # the first look at the town
	await wait_frames(2)
	_press("Arena")
	await wait_frames(2)
	_press("Jedna walka na próbę")
	await wait_frames(4)
	check(current_scene.name == "Battle", "the arena leads to a duel")
	var battle := current_scene
	battle.set_process(false)  # time goes by hand here
	var sim: Variant = battle.get("sim")
	var me: Variant = battle.get("me")
	var foe: Variant = battle.get("foe")
	var hud: Variant = battle.get("hud")
	_pass(battle, 2.2)
	check(hud.active and sim.time > 0.0, "the fight starts by itself")

	var start: Vector2 = me.at
	hud.finger(_touch(0, Vector2(200, 500), true))
	hud.finger(_drag(0, Vector2(200, 380)))
	_pass(battle, 0.4)
	check(me.at.y < start.y - 0.5, "the left thumb moves the hero")
	hud.finger(_touch(1, hud.spot(1), true))
	hud.finger(_touch(1, hud.spot(1), false))
	check(me.waits[1] > 0.0, "a tap uses a skill")
	_pass(battle, 0.4)
	var at: Vector2 = hud.spot(2)
	hud.finger(_touch(2, at, true))
	hud.finger(_drag(2, at + Vector2(0, -90)))
	check(hud.aiming == 2, "dragging aims")
	hud.finger(_drag(2, at))
	hud.finger(_touch(2, at, false))
	check(me.waits[2] == 0.0 and hud.aiming == -1, "back to the middle cancels")
	hud.finger(_touch(2, at, true))
	hud.finger(_drag(2, at + Vector2(0, -90)))
	me.stun = 0.0
	hud.finger(_touch(2, at, false))
	check(me.waits[2] > 0.0 and me.aim.y < -1.0, "letting go uses it where aimed")
	hud.finger(_touch(0, Vector2(200, 380), false))
	check(hud.move == Vector2.ZERO, "the joystick lets go")

	_pass(battle, 0.6)
	# from here on the rival (who plays by chance) only walks: a stun would rightly stop what is checked below
	foe.waits.fill(99.0)
	foe.casting = -1
	foe.rush_left = 0.0
	foe.next_slot = -1
	sim.shots.clear()
	sim.zones.clear()
	sim.pools.clear()
	battle.get("_feel").stop = 0.0  # a blow just before would hold the picture back for a moment
	me.charge = 100.0
	me.stun = 0.0
	me.rush_left = 0.0
	me.casting = -1
	hud.finger(_touch(3, hud.spot(4), true))
	hud.finger(_touch(3, hud.spot(4), false))
	battle.call("_process", 0.02)
	var view: Variant = battle.get("view")
	var then: float = sim.time
	check(view.picture > 0.0, "the ultimate gets its picture")
	_pass(battle, 0.5)
	check(sim.time == then, "the fight waits for it")
	_pass(battle, 1.2)
	check(sim.time > then, "and goes on")

	# a hard blow: the fight stands, the one who was hit trembles, and then it goes on
	foe.safe = 0.0
	foe.shield = 0.0
	foe.at = me.at + Vector2(3, 0)
	sim.call("_hurt", foe, me, me.hero.skills[4], Vector2(1, 0))
	battle.call("_news")
	then = sim.time
	var react := view.bodies[1].get_child(0) as Node3D
	battle.call("_process", 0.016)
	var place := react.position
	battle.call("_process", 0.016)
	check(sim.time == then and react.position != place, "a hard blow: the fight stands, the hero trembles")
	me.waits[0] = 0.0
	hud.tapped = true  # pressed and let go before the fight goes on
	_pass(battle, 0.4)
	check(sim.time > then, "and it goes on")
	check(me.waits[0] > 0.0, "a quick tap during the stop is not lost")

	battle.call("pause")
	then = sim.time
	_pass(battle, 0.5)
	check(sim.time == then, "pause stops the fight")
	_press("Walczę dalej")
	await wait_frames(2)
	foe.health = 1.0
	foe.risen = true  # Ashorn would get up
	foe.safe = 0.0
	foe.shield = 0.0
	sim.call("_lose", foe, 5.0)
	battle.call("_process", 0.02)
	_pass(battle, 0.3)
	check(sim.over and not battle.get("_told"), "the last blow comes first, the result after it")
	_pass(battle, 2.7)
	check(battle.get("_told") and sim.over and sim.winner == 0 and int(session.get("game")["wins"]) == 1, "victory is written down")
	check(int(SaveFiles.newest()["wins"]) == 1, "and saved")
	_press("Jeszcze raz")
	await wait_frames(4)
	check(current_scene.name == "Battle" and current_scene != battle, "again")
	current_scene.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await wait_frames(2)
	_press("Poddaję się")
	await wait_frames(4)
	check(current_scene.name == "Market", "back on the market")

	# every pair of heroes, played to the end with the picture on
	for a: StringName in Heroes.IDS:
		for b: StringName in [Heroes.IDS[(Heroes.IDS.find(a) + 1) % Heroes.IDS.size()], Heroes.IDS[(Heroes.IDS.find(a) + 3) % Heroes.IDS.size()]]:
			var Battle: GDScript = load("res://src/battle/battle.gd")
			Battle.set("mine", Heroes.get_hero(a))
			Battle.set("theirs", Heroes.get_hero(b))
			change_scene_to_file("res://scenes/battle.tscn")
			await wait_frames(3)
			battle = current_scene
			battle.set_process(false)
			var ai := BattleAi.new(battle.get("sim"), battle.get("me"), BattleAi.Level.HARD, 3)
			for i: int in 3000:
				battle.call("_process", 0.05)
				# the player's side is steered by AI between the frames
				if battle.get("hud").get("active"):
					ai.step()
				if i % 40 == 0:
					await process_frame
				if battle.get("_finished"):
					break
			check(battle.get("_finished"), "%s - %s played to the end" % [a, b])
	await _roles()
	remove_tree(DIR)


## The button of a stolen role is there only while there is one; every skill is played from it with the picture on, and by the mirrors.
func _roles() -> void:
	var Battle: GDScript = load("res://src/battle/battle.gd")
	Battle.set("mine", Heroes.get_hero(&"mirello"))
	Battle.set("theirs", Heroes.get_hero(&"glazomir"))
	change_scene_to_file("res://scenes/battle.tscn")
	await wait_frames(3)
	var battle := current_scene
	battle.set_process(false)
	var sim: Variant = battle.get("sim")
	var me: Variant = battle.get("me")
	var foe: Variant = battle.get("foe")
	var hud: Variant = battle.get("hud")
	_pass(battle, 2.2)
	me.role = null
	hud.finger(_touch(5, hud.spot(BattleSim.ROLE), true))
	check(BattleSim.ROLE not in hud._fingers.values(), "no role, no button")
	hud.finger(_touch(5, hud.spot(BattleSim.ROLE), false))
	hud.release_all()
	var lazy: Array[StringName] = []
	for id: StringName in Cards.all():
		if Cards.get_card(id).type != Cards.Type.SKILL:
			continue
		for mirrored: bool in [false, true]:
			sim.time = 1.0
			for f: Variant in [me, foe]:
				f.health = f.hero.health
				f.stun = 0.0
				f.root = 0.0
			foe.waits.fill(99.0)
			foe.at = Vector2(1.5, 0)
			me.at = Vector2(-1.5, 0)
			me.charge = 100.0
			me.casting = -1
			me.again_slot = -1
			sim.call("_steal", foe, Cards.get_card(id).skill)
			_pass(battle, 0.5)
			var slot := 4 if mirrored else BattleSim.ROLE
			hud.finger(_touch(5, hud.spot(slot), true))
			_pass(battle, 0.3)
			hud.queue_redraw()
			if not mirrored and Cards.get_card(id).skill.trick == Skill.Trick.NOTE:
				check(me.note != null and hud._shown(slot) != null, "a stolen note is held with the finger")
				hud.finger(_touch(5, hud.spot(slot), false))
				check(not me.holds, "and let go")
			else:
				hud.finger(_touch(5, hud.spot(slot), false))
			_pass(battle, 0.1)
			var again: bool = me.again_slot == BattleSim.ROLE  # a dash that hit keeps its second jump
			if (me.role != null and not mirrored and not again) or (mirrored and me.charge >= 100.0):
				lazy.append(id)
			_pass(battle, 3.0 if mirrored else 1.2)
			if int(mirrored) == 1:
				await process_frame
	check(lazy.is_empty() and not sim.over, "every role is played with the finger and by the mirrors %s" % [lazy])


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
