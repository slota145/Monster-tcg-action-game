extends Control
## A duel: joins the rules (BattleSim), the picture (BattleView), the screen (BattleHud), the player and the AI.
## Set the static fields, then change the scene to scenes/battle.tscn.

const LEAD_IN := 1.9
## The end of the names of sounds of each element: cast_fire, hit_fire, blast_fire...
const VOICES: Dictionary[Elements.Kind, String] = {Elements.Kind.FIRE: "fire", Elements.Kind.EARTH: "earth", Elements.Kind.AIR: "air",
	Elements.Kind.WATER: "water", Elements.Kind.LIGHT: "lumen", Elements.Kind.DARK: "dark"}

## Unique cards (and not only the element) decide how these sound.
const OWN_SOUNDS: Dictionary[Skill.Trick, String] = {Skill.Trick.EXPRESS: "thunder", Skill.Trick.BILL: "thunder", Skill.Trick.CLOUD: "steam", Skill.Trick.WATCH: "stolen", Skill.Trick.SWAP: "swap",
	Skill.Trick.THIN_ICE: "ice_crack", Skill.Trick.ZERO: "absolute_zero",
	Skill.Trick.DARE: "shield_up", Skill.Trick.QUICKSAND: "sand_dive", Skill.Trick.DANCE: "bone_chain",
	Skill.Trick.NOTE: "high_note", Skill.Trick.STROKE: "brush_stroke", Skill.Trick.VERNISSAGE: "aurora_falls", Skill.Trick.CLAWS: "dream_claws", Skill.Trick.NIGHT: "night_falls",
	Skill.Trick.DOUBLE: "mirror_double", Skill.Trick.ENCORE: "mirrors_rise",
	Skill.Trick.BATS: "ruby_bats", Skill.Trick.MOON: "red_moon", Skill.Trick.CATCH: "brumbo_charge"}
## Everything from a crystal.
const CRYSTAL_SOUNDS: Array[String] = ["crystal_lands", "crystal_split", "crystal_shatter", "crystal_rays"]
## What passives play.
const PASSIVE_SOUNDS: Dictionary[Passives.Kind, String] = {Passives.Kind.PARCELS: "thunder", Passives.Kind.POCKET: "stolen", Passives.Kind.RISE: "rise", Passives.Kind.KETTLE: "boil",
	Passives.Kind.CRUST: "lava_cools", Passives.Kind.FROZEN: "ice_shatter", Passives.Kind.CHEER: "sun_burst", Passives.Kind.LEFTOVERS: "bones_return", Passives.Kind.FEAR: "nightmare", Passives.Kind.ROLE: "role_taken",
	Passives.Kind.RUBIES: "ruby_falls", Passives.Kind.SURF: "wave_ride"}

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
var _feel := Impact.new()
## The result is said when the last blow is over.
var _told := false
## When each fighter last cried out.
var _cried: Dictionary[int, float] = {}
var _lead_in := LEAD_IN
var _after := 0.0
var _mouse_fire := false
var _tapped := false
var _mouse_seen := false
var _banner := UiTheme.title("", 76)
var _pause_button: Button
var _window: WindowPanel
var _finished := false


func _ready() -> void:
	theme = UiTheme.theme()
	me = sim.add(mine if mine else Heroes.get_hero(&"iskrak"), 0, Vector2(-7.5, 0))
	foe = sim.add(theirs if theirs else Heroes.get_hero(&"glazomir"), 1, Vector2(7.5, 0))
	if in_trip() and Expedition.current.boss:
		foe.health = Expedition.current.boss.health
	_ai = BattleAi.new(sim, foe, level)
	view = BattleView.new(sim, me)
	add_child(view)
	hud.sim = sim
	hud.me = me
	hud.view = view
	hud.used.connect(_on_used)
	hud.let_go.connect(_let_go)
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
	UiSound.warm_up(sounds([me, foe]))
	view.appear(me)
	view.appear(foe)
	UiSound.play("shield")
	_banner.text = Lang.t("%s  kontra  %s") % [me.hero.title, foe.hero.title]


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
			_say(Lang.t("WALCZ!"), 0.8)
			UiSound.play("ultimate")
			hud.active = true
	var pace := _feel.pace(delta) if view.picture <= 0.0 else 1.0
	var runs := _lead_in <= 0.0 and view.picture <= 0.0 and pace > 0.0 and not sim.over
	if runs:
		_steer()
		_left_over += delta * pace
		while _left_over >= BattleSim.STEP and not sim.over and _feel.stop <= 0.0:
			_left_over -= BattleSim.STEP
			_ai.step()
			sim.step()
			_news()
			if view.picture > 0.0:
				_left_over = 0.0
		_left_over = minf(_left_over, BattleSim.STEP)  # a blow stopped the fight at once
	view.show_state(delta * pace, clampf(_left_over / BattleSim.STEP, 0.0, 1.0), delta)
	_show_aim()
	if sim.over:
		_after += delta
		if not _told and not _feel.busy():
			_tell_result()
		if _after > 2.7 and not _finished:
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
	var by_mouse := _tapped  # a quick tap counts also when the fight stood still
	var tapped := hud.tapped
	_tapped = false
	hud.tapped = false
	if _mouse_fire or by_mouse:
		sim.cast(me, 0, _mouse_aim())
	elif hud.firing or tapped:
		var by_hand := hud.aiming == 0 and hud.aim.length() > BattleHud.DEAD
		if sim.ready(me, 0):
			sim.cast(me, 0, hud.aim if by_hand else auto_aim(me.skill(0)))


func _news() -> void:
	for event: Dictionary in sim.take_events():
		view.handle(event)
		match event["what"]:
			"cast" when event["slot"] == 4:
				var f := sim.fighters[event["who"]]
				_say(f.hero.skills[4].title, BattleView.PICTURE_SECONDS, Elements.COLORS[f.hero.skills[4].element])
				UiSound.play("ultimate")
			"release":
				_used_sound(event["skill"])
			"role" when event["skill"] != null:
				if sim.sees(me, sim.fighters[event["who"]]):
					UiSound.play("role_taken", -2.0)
			"mirror_plays":
				UiSound.play("mirror_breaks", -7.0, 1.2)
				_used_sound(event["skill"])
			"ruby":
				UiSound.play("ruby_falls", -4.0)
			"ruby_taken":
				UiSound.play("ruby_taken", -3.0)
			"ruby_lost":
				UiSound.play("deflect", -5.0, 0.8)
			"wave":
				UiSound.play("wave_ride", -3.0)
			"jump_off":
				UiSound.play("tidara_jumps")
			"caught":
				UiSound.play("hit_water", -2.0)
			"double_hit":
				UiSound.play("deflect", -5.0, 1.3)
			"double_breaks":
				UiSound.play("mirror_breaks")
			"dodge":
				UiSound.play("dodge")
			"hurt":
				_landed(event)
			"down":
				_feel.last_blow()
				view.finale = true
				UiSound.play("ko")
				Settings.buzz(180)
			"blast":
				var skill: Skill = event["skill"]
				var many := skill.kind in [Skill.Kind.LINE, Skill.Kind.RAIN]
				if skill.trick == Skill.Trick.BILL or (event["half"] and event["night"]):
					UiSound.play("thunder", -2.0)
				elif skill.trick == Skill.Trick.VERNISSAGE:
					if not event["night"]:
						UiSound.play("cast_lumen", -6.0, 1.0 + skill.tint * 0.12)
					elif skill.tint == 0:  # all three at once
						UiSound.play("aurora_burst")
				elif skill.trick in [Skill.Trick.NOTE, Skill.Trick.STROKE, Skill.Trick.CLAWS, Skill.Trick.NIGHT]:
					pass  # heard already
				elif skill.trick == Skill.Trick.LADLE:
					UiSound.play("lava_splash")
				elif skill.trick == Skill.Trick.THIN_ICE:
					pass  # the crack was heard when the glaive struck
				elif skill.trick == Skill.Trick.ZERO:
					UiSound.play("ice_shatter")
					UiSound.play("boom_air", -3.0)
				elif skill.trick in [Skill.Trick.GEM, Skill.Trick.MASTERPIECE]:
					UiSound.play("crystal_lands", 0.0 if skill.ultimate else -4.0, 0.85 if skill.ultimate else 1.15)
				elif skill.trick == Skill.Trick.QUICKSAND:
					UiSound.play("sand_burst")
				elif skill.trick == Skill.Trick.FURROW:
					UiSound.play("roots", -3.0)
				elif not VOICES.has(skill.element):
					UiSound.play("burst")
				else:
					UiSound.play(("boom_%s" if skill.ultimate else "blast_%s") % VOICES[skill.element], -4.0 if many else 0.0)
			"sung":
				UiSound.play("note_burst", lerpf(-6.0, 0.0, event["held"]), lerpf(1.2, 0.95, event["held"]))
			"note_breaks":
				UiSound.play("deflect", -2.0, 0.7)
			"blink" when (event["skill"] as Skill).trick == Skill.Trick.CLAWS:
				UiSound.play("dream_claws")
			"eyes":
				UiSound.play("night_eyes")
			"leap":
				UiSound.play("dream_claws", -1.0, 0.85)
			"scared":
				UiSound.play("nightmare")
			"split":
				UiSound.play("crystal_split", -6.0, 1.0 if event["ways"] < 5 else 0.86)
			"rays":
				UiSound.play("crystal_rays")
			"shatter" when event["giant"]:
				UiSound.play("crystal_shatter")
			"rock" when event.get("melts", false):
				pass  # its lava will be heard in a moment
			"rock" when not event.get("sinks", false):
				UiSound.play("rock_break")
			"rock_up":
				UiSound.play("blast_earth" if (event["rock"] as BattleSim.Rock).crust < 0 else "lava_cools", 0.0 if (event["rock"] as BattleSim.Rock).crust < 0 else -4.0)
			"sunburst":
				_feel.hit(Impact.Weight.MIDDLE)
				UiSound.play("sun_burst")
			"answer":
				UiSound.play("sun_fist", lerpf(-5.0, 0.0, event["part"]), lerpf(1.15, 0.95, event["part"]))
			"untied" when not event["broken"]:
				UiSound.play("bone_chain", -2.0, 1.3)
			"bones_called":
				UiSound.play("bones_return")
			"ice_breaks":
				UiSound.play("ice_shatter")
			"thaw":
				UiSound.play("hit_water")
				UiSound.play("hurt_%s" % sim.fighters[event["who"]].hero.id, -3.0)
			"deflect":
				UiSound.play("deflect")
			"shell_end":
				UiSound.play("block")
			"star":
				UiSound.play("blast_lumen")
			"slam":
				_feel.hit(Impact.Weight.HEAVY)
				UiSound.play("slam")
				UiSound.play("stun", -3.0)
			"finale":
				UiSound.play("boom_air")
			"current":
				UiSound.play("thunder", -5.0, 1.25)
			"stolen":
				UiSound.play("stolen", -2.0)
			"rise":
				_feel.hit(Impact.Weight.HEAVY)
				UiSound.play("rise")
			"boil":
				_say(Lang.t(Passives.TITLES[Passives.Kind.KETTLE]), 1.0, Color("#ff9a40"))
				UiSound.play("boil")
			"cool":
				UiSound.play("steam")
			"over":
				hud.active = false
				hud.release_all()
				view.show_aim(null, Vector2.ZERO)


func _used_sound(skill: Skill) -> void:
	if OWN_SOUNDS.has(skill.trick):
		if skill.trick not in [Skill.Trick.BILL, Skill.Trick.CLAWS]:  # heard later: when they strike
			UiSound.play(OWN_SOUNDS[skill.trick])
	elif not VOICES.has(skill.element):
		UiSound.play("swing")
	else:
		UiSound.play(("cast_%s" if skill.card else "shot_%s") % VOICES[skill.element])
	if skill.kind == Skill.Kind.SHIELD:
		UiSound.play("shield_up")


func _tell_result() -> void:
	_told = true
	view.end_finale()
	_say(Lang.t("REMIS") if sim.winner < 0 else (Lang.t("ZWYCIĘSTWO!") if sim.winner == me.team else Lang.t("PORAŻKA")), 1.7)
	UiSound.play("win" if sim.winner == me.team else "lose")


## Everything that may be heard in a fight of these two.
static func sounds(fighters: Array[BattleSim.Fighter]) -> Array[String]:
	var list: Array[String] = ["hit_none", "heavy", "huge", "ko", "block", "slam", "stun", "rock_break", "deflect", "dodge", "shield_up", "ultimate", "swing", "burst", "win", "lose", "blast_earth", "blast_lumen", "boom_air"]
	for f: BattleSim.Fighter in fighters:
		list.append("hurt_%s" % f.hero.id)
		if PASSIVE_SOUNDS.has(f.hero.passive):
			list.append(PASSIVE_SOUNDS[f.hero.passive])
		if f.hero.giant:
			list.append("steam")
		if f.has(Passives.Kind.RUBIES):
			list.append("ruby_taken")
		if f.has(Passives.Kind.SPLIT):
			list.append_array(CRYSTAL_SOUNDS)
		for skill: Skill in f.hero.skills:
			if OWN_SOUNDS.has(skill.trick) and OWN_SOUNDS[skill.trick] not in list:
				list.append(OWN_SOUNDS[skill.trick])
			for own: Array in [[Skill.Trick.FURROW, "roots"], [Skill.Trick.LADLE, "lava_splash"], [Skill.Trick.ZERO, "ice_shatter"], [Skill.Trick.THIN_ICE, "ice_crack"], [Skill.Trick.DARE, "sun_fist"], [Skill.Trick.QUICKSAND, "sand_burst"],
					[Skill.Trick.NOTE, "note_burst"], [Skill.Trick.VERNISSAGE, "aurora_burst"], [Skill.Trick.NIGHT, "night_eyes"], [Skill.Trick.NIGHT, "dream_claws"], [Skill.Trick.DOUBLE, "mirror_breaks"], [Skill.Trick.ENCORE, "mirror_breaks"], [Skill.Trick.CATCH, "tidara_jumps"]]:
				if skill.trick == own[0] and own[1] not in list:
					list.append(own[1])
			if skill.trick == Skill.Trick.HALVES and "thunder" not in list:
				list.append("thunder")
			if VOICES.has(skill.element):
				for kind: String in ["hit_", "cast_", "shot_", "blast_", "boom_"]:
					if kind + VOICES[skill.element] not in list:
						list.append(kind + VOICES[skill.element])
	return list


## A blow: the fight stands still for a moment, and the sound says what hit and how hard.
func _landed(event: Dictionary) -> void:
	var weight := Impact.weight(event["amount"])
	var who := sim.fighters[event["who"]]
	var blocked: bool = event["shield"]
	if sim.sees(me, who) or not who.alive():
		_feel.hit(weight, blocked)
	hud.struck(who, Impact.Weight.LIGHT if blocked else weight)
	if blocked:
		UiSound.play("block", -2.0 + weight)
		return
	UiSound.play("hit_%s" % VOICES.get((event["skill"] as Skill).element, "none"), [-5.0, -2.0, -1.0, 0.0][weight], [1.08, 1.0, 0.94, 0.88][weight])
	if weight >= Impact.Weight.HEAVY:
		UiSound.play("heavy" if weight == Impact.Weight.HEAVY else "huge")
	if weight >= Impact.Weight.MIDDLE and who.alive() and sim.time - _cried.get(who.id, -9.0) > 1.6:
		_cried[who.id] = sim.time
		UiSound.play("hurt_%s" % who.hero.id, -3.0)
	if (event["skill"] as Skill).stun > 0.0 and who.stun > 0.0 and who.alive():
		UiSound.play("stun", -3.0)
	Settings.buzz((Impact.BUZZ_ME if who == me else Impact.BUZZ_THEM)[weight])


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
	var skill := me.skill(slot)
	if skill == null:  # a stolen role that is gone
		return
	if skill.trick == Skill.Trick.NOTE:
		me.holds = true  # until let_go
	sim.cast(me, slot, aim * (skill.reach if skill.is_placed() else 1.0) if by_hand else auto_aim(skill))


func _let_go() -> void:
	sim.let_go(me)


func _mouse_aim() -> Vector2:
	return view.ground_at(get_viewport().get_mouse_position()) - me.at


func _show_aim() -> void:
	if not hud.active or view.picture > 0.0:
		view.show_aim(null, Vector2.ZERO)
	elif hud.aiming >= 0:
		var skill := me.skill(hud.aiming)
		view.show_aim(skill, hud.aim * (skill.reach if skill and skill.is_placed() else 1.0))
	elif not hud.touch and _mouse_seen:
		view.show_aim(me.skill(0), _mouse_aim())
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
		_tapped = _tapped or _mouse_fire
	elif event is InputEventKey and event.is_pressed() and not event.is_echo() and hud.active and view.picture <= 0.0:
		var slot := [KEY_Q, KEY_E, KEY_R, KEY_F, KEY_SPACE, KEY_C].find((event as InputEventKey).physical_keycode) + 1
		if slot == 5:
			sim.cast(me, BattleSim.DODGE, me.move if me.move.length() > 0.1 else _mouse_aim())
		elif slot > 0 and me.skill(slot):
			me.holds = me.holds or me.skill(slot).trick == Skill.Trick.NOTE
			sim.cast(me, slot, _mouse_aim() if _mouse_seen else auto_aim(me.skill(slot)))
	elif event is InputEventKey and not event.is_pressed():
		var key := (event as InputEventKey).physical_keycode
		var slot := [KEY_Q, KEY_E, KEY_R].find(key) + 1
		if (slot > 0 and me.skill(slot).trick == Skill.Trick.NOTE) or (key == KEY_C and me.playing and me.playing.trick == Skill.Trick.NOTE):
			_let_go()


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
	var window := WindowPanel.new(Lang.t("Pauza"), 520.0)
	window.add_back(Lang.t("Walczę dalej")).theme_type_variation = "Gold"
	if in_match():
		_add(window, Lang.t("Poddaję rundę"), func() -> void: _to_match(1))
	elif in_trip():
		_add(window, Lang.t("Poddaję się"), func() -> void: _to_trip(1))
	else:
		_add(window, Lang.t("Od nowa"), again)
		_add(window, Lang.t("Poddaję się"), leave)
	_open(window)


func _finish() -> void:
	_finished = true
	var won := sim.winner == me.team
	if not in_match() and not in_trip() and not Session.game.is_empty():
		var key := "wins" if won else ("losses" if sim.winner >= 0 else "draws")
		Session.game[key] = int(Session.game.get(key, 0)) + 1
		Session.save()
	var window := WindowPanel.new(Lang.t("Remis") if sim.winner < 0 else (Lang.t("Zwycięstwo!") if won else Lang.t("Porażka")), 560.0)
	var words := Lang.t("Walka trwała %d s. Zostało Ci %d%% zdrowia.") % [roundi(sim.time), ceili(me.part() * 100.0)]
	window.body.add_child(UiTheme.label(words, 22, UiTheme.SOFT))
	if in_trip() and Expedition.current.boss and not won and not Expedition.current.boss.last():
		window.body.add_child(UiTheme.label(Lang.t("Jego rany zostają. Teraz %s!") % Heroes.get_hero(Expedition.current.boss.team[Expedition.current.boss.turn + 1]).title, 24, UiTheme.GOLD))
	if in_match() or in_trip():
		_add(window, Lang.t("Dalej"), leave).theme_type_variation = "Gold"
	else:
		_add(window, Lang.t("Jeszcze raz"), again).theme_type_variation = "Gold"
		_add(window, Lang.t("Wróć na targ"), leave)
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
	var boss := Expedition.current.boss
	if boss and winner != 0 and not boss.last() and sim.over:  # the next one of the team goes in
		boss.turn += 1
		boss.health = foe.health
		mine = Collection.hero(Session.game, boss.team[boss.turn])
		get_tree().change_scene_to_file(Session.BATTLE)
		return
	for_trip = false
	Expedition.current.boss = null
	Expedition.current.sim.duel_result(winner == 0, theirs.id)
	if boss:
		Strangers.fought(Session.game, winner == 0)
		Session.save()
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
