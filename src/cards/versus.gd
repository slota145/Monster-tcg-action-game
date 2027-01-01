extends Control
## Between the rounds of a match: the arena, both teams, the choice of a hero; at the end the result and the reward.

const Battle := preload("res://src/battle/battle.gd")

var duel: DuelMatch
var _front := MarginContainer.new()
var _rows := VBoxContainer.new()
var _pick := -1
var _fight: Button
var _mine: Array[CardView] = []
var _window: WindowPanel
## What the finished match paid.
var _pay := {}


func _ready() -> void:
	theme = UiTheme.theme()
	duel = DuelMatch.current
	if duel == null:
		get_tree().change_scene_to_file.call_deferred(Session.MARKET)
		return
	Music.play(self)
	var back := ColorRect.new()
	back.color = Color("#191636")
	add_child(back)
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_front)
	_front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_rows.add_theme_constant_override("separation", 10)
	_rows.alignment = BoxContainer.ALIGNMENT_CENTER
	_front.add_child(_rows)
	resized.connect(_fit)
	_fit()
	if duel.over():
		_show_end()
	else:
		_show_choice()


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	var sides: Array[String] = ["left", "top", "right", "bottom"]
	for i: int in 4:
		_front.add_theme_constant_override("margin_" + sides[i], roundi(free[i]))


func _middle(text: String, big: int, color := UiTheme.TEXT, title := false) -> Label:
	var l := UiTheme.title(text, big) if title else UiTheme.label(text, big, color)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_rows.add_child(l)
	return l


func _show_choice() -> void:
	var place := Arenas.get_arena(duel.arena())
	_middle(Lang.t("Runda %d      %d : %d") % [duel.round_number + 1, duel.score[0], duel.score[1]], 44, UiTheme.GOLD, true)
	var help := Lang.t("nie sprzyja nikomu") if place.element == Elements.Kind.NONE else Lang.t("%s: ataki mocniejsze o 10%%") % Elements.title(place.element)
	_middle("%s  •  %s" % [place.title, help], 24, Elements.COLORS[place.element])
	var sides := HBoxContainer.new()
	sides.alignment = BoxContainer.ALIGNMENT_CENTER
	sides.add_theme_constant_override("separation", 40)
	_rows.add_child(sides)
	sides.add_child(_team(Lang.t("Ty"), duel.mine, duel.used_mine, true))
	sides.add_child(_team(duel.rival.title, duel.theirs, duel.used_theirs, false))
	_middle(Lang.t("„%s”") % duel.rival.says, 21, UiTheme.SOFT)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	_rows.add_child(row)
	var leave := UiTheme.button(Lang.t("Poddaj mecz"))
	leave.pressed.connect(ask_to_leave)
	row.add_child(leave)
	_fight = UiTheme.button(Lang.t("Wybierz bohatera"), true)
	_fight.custom_minimum_size.x = 420.0
	_fight.add_theme_font_size_override("font_size", 28)
	_fight.disabled = true
	_fight.pressed.connect(fight)
	row.add_child(_fight)


func _team(name_text: String, heroes: Array[Heroes.Hero], used: Array[int], mine: bool) -> Control:
	var box := VBoxContainer.new()
	var words := UiTheme.label(name_text, 28, UiTheme.GOLD if mine else UiTheme.RED)
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if mine:
		box.add_child(words)
	else:
		var line := HBoxContainer.new()
		line.alignment = BoxContainer.ALIGNMENT_CENTER
		var face := TextureRect.new()
		face.texture = HeroPortrait.get_folk(duel.rival.id)
		face.custom_minimum_size = Vector2(90, 96)
		face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		line.add_child(face)
		line.add_child(words)
		box.add_child(line)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	for i: int in heroes.size():
		var view := CardView.new(Cards.get_card(heroes[i].id), 262.0 if mine else 210.0)
		view.level = heroes[i].level if mine or heroes[i].level > 1 else 0
		view.dimmed = i in used
		row.add_child(view)
		if mine:
			_mine.append(view)
			view.disabled = i in used
			view.pressed.connect(choose.bind(i))
		else:
			view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return box


func choose(i: int) -> void:
	if i in duel.used_mine:
		return
	_pick = i
	for j: int in _mine.size():
		_mine[j].chosen = j == i
	_fight.disabled = false
	_fight.text = Lang.t("Walczy %s!") % duel.mine[i].title


func fight() -> void:
	if _pick < 0:
		return
	var other := duel.choose_theirs()
	Battle.mine = duel.mine[_pick]
	Battle.theirs = duel.theirs[other]
	Battle.arena = duel.arena()
	Battle.level = duel.level
	Battle.places = Vector2i(_pick, other)
	get_tree().change_scene_to_file(Session.BATTLE)


func _show_end() -> void:
	var winner := duel.winner()
	if not duel.settled and winner != 0:
		_settle()
	_middle([Lang.t("Remis!"), Lang.t("Mecz wygrany!"), Lang.t("Mecz przegrany")][winner + 1], 64, UiTheme.GOLD, true)
	_middle(Lang.t("%d : %d   przeciwko: %s") % [duel.score[0], duel.score[1], duel.rival.title], 26, UiTheme.SOFT)
	if winner >= 0:
		_middle(Lang.t("„%s”") % (duel.rival.loses if winner == 0 else duel.rival.wins), 21, UiTheme.SOFT)
	var gifts: Array[StringName] = []
	if winner == 0 and not duel.settled:
		var dice := RandomNumberGenerator.new()
		dice.randomize()
		gifts = Collection.rewards(Session.game, dice)
	if gifts.is_empty():
		if winner == 0:
			if not duel.settled:
				_settle(true)
			_middle(Lang.t("Masz już wszystkie karty z targu. Zamiast karty dostajesz więcej iskierek!"), 24)
		_show_pay()
		_go_home()
		return
	_middle(Lang.t("Wybierz jedną kartę. Do tego iskierki: %d%s") % [duel.pay(Session.game), Lang.t(" i nowa gwiazdka!") if duel.new_star(Session.game) else ""], 26, UiTheme.GOLD)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 26)
	_rows.add_child(row)
	var about := _middle(Lang.t("Dotknij karty, żeby ją obejrzeć.\n "), 20, UiTheme.SOFT)
	about.custom_minimum_size.y = 80.0
	var take := UiTheme.button(Lang.t("Biorę!"), true)
	take.disabled = true
	take.custom_minimum_size.x = 420.0
	take.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var views: Array[CardView] = []
	for id: StringName in gifts:
		var view := CardView.new(Cards.get_card(id), 280.0)
		views.append(view)
		row.add_child(view)
		view.turn_over(0.3 + 0.25 * (views.size() - 1))
		view.pressed.connect(func() -> void:
			_pick = gifts.find(id)
			for one: CardView in views:
				one.chosen = one == view
			about.text = Cards.details(view.card)
			take.disabled = false)
	take.pressed.connect(func() -> void:
		if duel.settled:
			return
		Collection.add(Session.game, gifts[_pick])
		_settle()
		UiSound.play("coins")
		home())
	_rows.add_child(take)


func _settle(no_card := false) -> void:
	_pay = duel.settle(Session.game, no_card)
	Session.save()


func _show_pay() -> void:
	if not _pay.is_empty():
		_middle(Lang.t("Iskierki: +%d%s") % [_pay["sparks"], Lang.t("      Nowa gwiazdka!") if _pay["star"] else ""], 28, UiTheme.GOLD)


func _go_home() -> void:
	var b := UiTheme.button(Lang.t("Wróć na targ"), true)
	b.custom_minimum_size.x = 420.0
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(home)
	_rows.add_child(b)


func home() -> void:
	DuelMatch.current = null
	get_tree().change_scene_to_file(Session.MARKET)


func ask_to_leave() -> void:
	if _window or duel.over():
		return
	_window = WindowPanel.new(Lang.t("Poddać mecz?"), 560.0)
	_window.body.add_child(UiTheme.label(Lang.t("Będzie się liczył jako przegrany, bez iskierek."), 22, UiTheme.SOFT))
	var yes := UiTheme.button(Lang.t("Tak, poddaję"))
	yes.pressed.connect(func() -> void:
		duel.give_up(Session.game)
		Session.save()
		home())
	_window.body.add_child(yes)
	_window.add_back(Lang.t("Gram dalej")).theme_type_variation = "Gold"
	_window.closed.connect(func() -> void: _window = null)
	add_child(_window)


func _back() -> void:
	if _window:
		_window.close()
	elif duel and not duel.over():
		ask_to_leave()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_back()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_back()
