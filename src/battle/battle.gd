extends Control
## A duel: joins the rules (BattleSim), the picture (BattleView), the screen (BattleHud), the player and the AI.
## Set the static fields, then change the scene to scenes/battle.tscn.

const LEAD_IN := 1.9
## What a skill card of an element sounds like.
const VOICES: Dictionary[Elements.Kind, String] = {Elements.Kind.FIRE: "fire", Elements.Kind.EARTH: "earth", Elements.Kind.AIR: "air",
	Elements.Kind.WATER: "water", Elements.Kind.LIGHT: "lumen", Elements.Kind.DARK: "dark"}

static var mine: Heroes.Hero
static var theirs: Heroes.Hero
static var arena: StringName = &"plac"
static var level := BattleAi.Level.NORMAL
## In a match: which hero of each team fights; the result goes to DuelMatch.current.
static var places := Vector2i(-1, -1)
## A duel met on an expedition: the result goes to Expedition.current.
static var for_trip := false

var sim := BattleSim.new(arena)
var me: BattleSim.Fighter
var foe: BattleSim.Fighter
var view: BattleView
var hud := BattleHud.new()
var _ai: BattleAi
var _left_over := 0.0
var _freeze := 0.0
var _lead_in := LEAD_IN
var _after := 0.0
var _mouse_fire := false
var _mouse_seen := false
var _banner := UiTheme.title("", 76)
var _pause_button: Button
var _window: WindowPanel
var _finished := false


func _ready() -> void:
	theme = UiTheme.theme()
	me = sim.add(mine if mine else Heroes.get_hero(&"iskrak"), 0, Vector2(-7.5, 0))
	foe = sim.add(theirs if theirs else Heroes.get_hero(&"glazomir"), 1, Vector2(7.5, 0))
	_ai = BattleAi.new(sim, foe, level)
	view = BattleView.new(sim, me)
	add_child(view)
	hud.sim = sim
	hud.me = me
	hud.view = view
	hud.used.connect(_on_used)
	add_child(hud)
	_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_banner.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_banner)
	_banner.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_banner.anchor_bottom = 0.62
	_pause_button = UiTheme.button("II")
	_pause_button.focus_mode = Control.FOCUS_NONE
	_pause_button.custom_minimum_size = Vector2(60, 60)
	_pause_button.pressed.connect(pause)
	add_child(_pause_button)
	_fit()
	resized.connect(_fit)
	Music.play(self, Music.BATTLE)
	view.appear(me)
	view.appear(foe)
	UiSound.play("shield")
	_banner.text = "%s  kontra  %s" % [me.hero.title, foe.hero.title]


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	_pause_button.position = Vector2(free.x, free.y)


func _process(delta: float) -> void:
	if _window and not _finished:
		return
	delta = minf(delta, 0.1)
	if _lead_in > 0.0:
		_lead_in -= delta
		if _lead_in <= 0.0:
			_say("WALCZ!", 0.8)
			UiSound.play("ultimate")
			hud.active = true
	var runs := _lead_in <= 0.0 and view.picture <= 0.0 and _freeze <= 0.0 and not sim.over
	_freeze = maxf(0.0, _freeze - delta)
	if runs:
		_steer()
		_left_over += delta
		while _left_over >= BattleSim.STEP and not sim.over:
			_left_over -= BattleSim.STEP
			_ai.step()
			sim.step()
			_news()
			if view.picture > 0.0:
				_left_over = 0.0
	view.show_state(delta, clampf(_left_over / BattleSim.STEP, 0.0, 1.0))
	_show_aim()
	if sim.over:
		_after += delta
		if _after > 1.8 and not _finished:
			_finish()


## Movement and the held basic attack.
func _steer() -> void:
	var way := hud.move
	if not get_window().has_focus() and not Settings.is_phone():
		me.move = way
		return
	for key: Array in [[KEY_W, Vector2.UP], [KEY_S, Vector2.DOWN], [KEY_A, Vector2.LEFT], [KEY_D, Vector2.RIGHT],
			[KEY_UP, Vector2.UP], [KEY_DOWN, Vector2.DOWN], [KEY_LEFT, Vector2.LEFT], [KEY_RIGHT, Vector2.RIGHT]]:
		if Input.is_physical_key_pressed(key[0]):
			way += key[1]
	me.move = way.limit_length(1.0)
	if _mouse_fire:
		sim.cast(me, 0, _mouse_aim())
	elif hud.firing:
		var by_hand := hud.aiming == 0 and hud.aim.length() > BattleHud.DEAD
		if sim.ready(me, 0):
			sim.cast(me, 0, hud.aim if by_hand else auto_aim(me.hero.skills[0]))


func _news() -> void:
	for event: Dictionary in sim.take_events():
		view.handle(event)
		match event["what"]:
			"cast" when event["slot"] == 4:
				var f := sim.fighters[event["who"]]
				_say(f.hero.skills[4].title, BattleView.PICTURE_SECONDS, Elements.COLORS[f.hero.skills[4].element])
				UiSound.play("ultimate")
			"release":
				var skill: Skill = event["skill"]
				UiSound.play({Skill.Kind.SHOT: "shot", Skill.Kind.SHIELD: "shield"}.get(skill.kind, "swing"))
				if skill.card:
					UiSound.play(VOICES.get(skill.element, "shot"))
			"dodge":
				UiSound.play("swing")
			"hurt":
				var amount: float = event["amount"]
				UiSound.play("hit")
				if amount > 80.0:
					_freeze = maxf(_freeze, 0.12 if amount > 300.0 else 0.05)
				if event["who"] == me.id and amount > 100.0 and Settings.is_phone():
					Input.vibrate_handheld(60)
			"blast":
				UiSound.play("boom" if (event["skill"] as Skill).ultimate else "burst")
			"rock" when not event.get("sinks", false):
				UiSound.play("burst")
			"rock_up":
				UiSound.play("earth")
			"deflect":
				UiSound.play("shield")
			"star":
				UiSound.play("lumen")
			"slam", "finale":
				UiSound.play("burst")
			"over":
				hud.active = false
				hud.release_all()
				view.show_aim(null, Vector2.ZERO)
				_freeze = 0.25
				_say("REMIS" if sim.winner < 0 else ("ZWYCIĘSTWO!" if sim.winner == me.team else "PORAŻKA"), 1.7)
				UiSound.play("win" if sim.winner == me.team else "lose")


## Aim for a tap: the nearest enemy in sight, a little ahead of it; else straight on.
func auto_aim(skill: Skill) -> Vector2:
	var target := sim.nearest_seen(me)
	if target == null:
		return me.facing * minf(skill.reach, 4.0)
	var aim := BattleAi.tap_aim(sim, me, target, skill, (target.at - target.before) / BattleSim.STEP)
	return aim if aim != Vector2.ZERO else target.at - me.at


func _on_used(slot: int, aim: Vector2, by_hand: bool) -> void:
	if view.picture > 0.0:
		return
	if slot == BattleSim.DODGE:
		sim.cast(me, slot, aim if aim.length() > 0.1 else me.facing)
		return
	var skill := me.hero.skills[slot]
	sim.cast(me, slot, aim * (skill.reach if skill.is_placed() else 1.0) if by_hand else auto_aim(skill))


func _mouse_aim() -> Vector2:
	return view.ground_at(get_viewport().get_mouse_position()) - me.at


func _show_aim() -> void:
	if not hud.active or view.picture > 0.0:
		view.show_aim(null, Vector2.ZERO)
	elif hud.aiming >= 0:
		var skill := me.hero.skills[hud.aiming]
		view.show_aim(skill, hud.aim * (skill.reach if skill.is_placed() else 1.0))
	elif not hud.touch and _mouse_seen:
		view.show_aim(me.hero.skills[0], _mouse_aim())
	else:
		view.show_aim(null, Vector2.ZERO)


func _input(event: InputEvent) -> void:
	if _window:
		return
	var tap := event is InputEventScreenTouch and (event as InputEventScreenTouch).pressed
	if view.picture > 0.0 and view.picture < BattleView.PICTURE_SECONDS - 0.25 and (tap or event is InputEventKey or event is InputEventMouseButton) and event.is_pressed():
		view.picture = 0.0  # skips the picture of an ultimate
	if tap and _pause_button.get_global_rect().grow(8).has_point((event as InputEventScreenTouch).position):
		return
	if hud.finger(event):
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		pause()
		return
	if _window or event.device == InputEvent.DEVICE_ID_EMULATION:
		return
	if event is InputEventMouseMotion:
		_mouse_seen = true
	elif event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		_mouse_seen = true
		hud.touch = false
		_mouse_fire = event.is_pressed() and hud.active
	elif event is InputEventKey and event.is_pressed() and not event.is_echo() and hud.active and view.picture <= 0.0:
		var slot := [KEY_Q, KEY_E, KEY_R, KEY_F, KEY_SPACE].find((event as InputEventKey).physical_keycode) + 1
		if slot == 5:
			sim.cast(me, BattleSim.DODGE, me.move if me.move.length() > 0.1 else _mouse_aim())
		elif slot > 0:
			sim.cast(me, slot, _mouse_aim() if _mouse_seen else auto_aim(me.hero.skills[slot]))


func _say(words: String, seconds: float, color := UiTheme.GOLD) -> void:
	_banner.text = words
	_banner.modulate = Color.WHITE
	_banner.add_theme_color_override("font_color", color)
	_banner.pivot_offset = _banner.size * 0.5
	_banner.scale = Vector2.ONE * 1.5
	var tween := create_tween()
	tween.tween_property(_banner, "scale", Vector2.ONE, 0.18).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_interval(maxf(0.0, seconds - 0.4))
	tween.tween_property(_banner, "modulate:a", 0.0, 0.22)


func pause() -> void:
	if _window or _finished or sim.over:
		return
	hud.release_all()
	_mouse_fire = false
	var window := WindowPanel.new("Pauza", 520.0)
	window.add_back("Walczę dalej").theme_type_variation = "Gold"
	if in_match():
		_add(window, "Poddaję rundę", func() -> void: _to_match(1))
	elif in_trip():
		_add(window, "Poddaję się", func() -> void: _to_trip(1))
	else:
		_add(window, "Od nowa", again)
		_add(window, "Poddaję się", leave)
	_open(window)


func _finish() -> void:
	_finished = true
	var won := sim.winner == me.team
	if not in_match() and not in_trip() and not Session.game.is_empty():
		var key := "wins" if won else ("losses" if sim.winner >= 0 else "draws")
		Session.game[key] = int(Session.game.get(key, 0)) + 1
		Session.save()
	var window := WindowPanel.new("Remis" if sim.winner < 0 else ("Zwycięstwo!" if won else "Porażka"), 560.0)
	var words := "Walka trwała %d s. Zostało Ci %d%% zdrowia." % [roundi(sim.time), ceili(me.part() * 100.0)]
	window.body.add_child(UiTheme.label(words, 22, UiTheme.SOFT))
	if in_match() or in_trip():
		_add(window, "Dalej", leave).theme_type_variation = "Gold"
	else:
		_add(window, "Jeszcze raz", again).theme_type_variation = "Gold"
		_add(window, "Wróć na targ", leave)
	_open(window)


func _add(window: WindowPanel, text: String, action: Callable) -> Button:
	var b := UiTheme.button(text)
	b.pressed.connect(action)
	window.body.add_child(b)
	return b


func _open(window: WindowPanel) -> void:
	_window = window
	_pause_button.visible = false
	window.closed.connect(func() -> void:
		_window = null
		_pause_button.visible = true)
	add_child(window)


func again() -> void:
	get_tree().change_scene_to_file(Session.BATTLE)


static func in_match() -> bool:
	return DuelMatch.current != null and places.x >= 0


static func in_trip() -> bool:
	return for_trip and Expedition.current != null


func _to_trip(winner: int) -> void:
	for_trip = false
	Expedition.current.sim.duel_result(winner == 0)
	get_tree().change_scene_to_file(Session.LAND)


func _to_match(winner: int) -> void:
	DuelMatch.current.record(places.x, places.y, winner)
	if winner == 0:
		for element: Elements.Kind in mine.elements:
			Errands.note(Session.game, "round", str(element))
		Session.save()
	places = Vector2i(-1, -1)
	get_tree().change_scene_to_file(Session.VERSUS)


func leave() -> void:
	if in_match():
		_to_match(sim.winner)
		return
	if in_trip():
		_to_trip(sim.winner)
		return
	get_tree().change_scene_to_file(Session.MARKET)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if _finished:
			leave()
		elif _window:
			_window.close()
		else:
			pause()
	elif what == NOTIFICATION_APPLICATION_PAUSED or (what == NOTIFICATION_WM_WINDOW_FOCUS_OUT and not OS.has_feature("editor")):
		if is_node_ready() and hud.active:
			pause()
