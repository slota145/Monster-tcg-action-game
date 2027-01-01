extends Control
## The team and the cards. On the left three heroes and the set of the chosen one; on the right the owned cards
## that fit the chosen place. Tap a place, then a card.

var _game: Dictionary
## Place in the team, and what is being changed: -1 = the hero, 0-2 skills, 3 ultimate, 4 weapon.
var _place := 0
var _slot := 0
var _front := MarginContainer.new()
var _team := HBoxContainer.new()
var _set := HBoxContainer.new()
var _grid := HFlowContainer.new()
var _what := UiTheme.label("", 24, UiTheme.GOLD)
var _about := UiTheme.label("", 20)
var _set_title := UiTheme.label("", 22, UiTheme.SOFT)


func _ready() -> void:
	theme = UiTheme.theme()
	_game = Session.game
	if _game.is_empty():  # started from the editor
		_game = SaveFiles.new_game("Test")
		Collection.prepare(_game)
	var back := ColorRect.new()
	back.color = Color("#191636")
	add_child(back)
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	Music.play(self)
	add_child(_front)
	_front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 10)
	_front.add_child(rows)
	var top := HBoxContainer.new()
	rows.add_child(top)
	var title := UiTheme.title(Lang.t("Moja drużyna"), 42)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	top.add_child(UiTheme.label(Lang.t("Karty: %d / %d    ") % [_game["cards"].size(), Cards.all().size()], 22, UiTheme.SOFT))
	var leave := UiTheme.button(Lang.t("Gotowe"), true)
	leave.custom_minimum_size.x = 170.0
	leave.pressed.connect(close)
	top.add_child(leave)
	var columns := HBoxContainer.new()
	columns.size_flags_vertical = Control.SIZE_EXPAND_FILL
	columns.add_theme_constant_override("separation", 22)
	rows.add_child(columns)
	var left := VBoxContainer.new()
	left.custom_minimum_size.x = 540.0
	left.add_theme_constant_override("separation", 10)
	columns.add_child(left)
	_team.add_theme_constant_override("separation", 14)
	_set.add_theme_constant_override("separation", 8)
	left.add_child(_team)
	left.add_child(_set_title)
	left.add_child(_set)
	_about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_about.custom_minimum_size = Vector2(530, 100)
	left.add_child(_about)
	var right := PanelContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_stylebox_override("panel", UiTheme.box(Color("#12102a"), UiTheme.LINE, 2, 18, Vector2(18, 14)))
	columns.add_child(right)
	var list := VBoxContainer.new()
	right.add_child(list)
	list.add_child(_what)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	list.add_child(scroll)
	_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_grid.add_theme_constant_override("h_separation", 12)
	_grid.add_theme_constant_override("v_separation", 12)
	scroll.add_child(_grid)
	resized.connect(_fit)
	_fit()
	refresh()


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	var sides: Array[String] = ["left", "top", "right", "bottom"]
	for i: int in 4:
		_front.add_theme_constant_override("margin_" + sides[i], roundi(free[i]))


func hero() -> StringName:
	return Collection.team(_game)[_place]


func refresh() -> void:
	for box: Container in [_team, _set, _grid]:
		for child: Node in box.get_children():
			box.remove_child(child)
			child.queue_free()
	var team := Collection.team(_game)
	for i: int in team.size():
		var view := CardView.new(Cards.get_card(team[i]), 236.0)
		view.level = Collection.level(_game, team[i])
		view.chosen = i == _place
		view.pressed.connect(choose.bind(i, -1))
		_team.add_child(view)
	var slots := Collection.slots(_game, hero())
	for i: int in slots.size():
		var view := CardView.new(Cards.get_card(slots[i]), 139.0)
		view.empty_text = Lang.t("Bez broni")
		view.chosen = i == _slot
		view.pressed.connect(choose.bind(_place, i))
		_set.add_child(view)
	var name_text := Heroes.get_hero(hero()).title
	_set_title.text = Lang.t("Zestaw: %s (%s)") % [name_text, Heroes.get_hero(hero()).elements_text().to_lower()]
	var now := hero() if _slot < 0 else slots[_slot]
	_about.text = Cards.details(Cards.get_card(now), maxi(1, Collection.level(_game, now))) if now else Lang.t("Zwykły atak bohatera, bez dodatków.")
	if _slot < 0:
		var more := Collection.to_next(_game, now)
		_about.text += Lang.t("\nPoziom %d%s") % [Collection.level(_game, now), Lang.t("   •   Skany do następnego: %d") % more if more else Lang.t(" (najwyższy)")]
	_what.text = Lang.t("Kto ma tu walczyć?") if _slot < 0 else (Lang.t("Umiejętność %d") % (_slot + 1) if _slot < 3 else (Lang.t("Supermoc") if _slot == 3 else Lang.t("Broń")))
	var ids: Array[StringName] = []
	if _slot >= 0:
		ids = Collection.choices(_game, hero(), _slot)
	else:
		for id: StringName in Heroes.IDS:
			if Collection.owns(_game, id):
				ids.append(id)
	if _slot == 4:
		ids.push_front(&"")
	for id: StringName in ids:
		var view := CardView.new(Cards.get_card(id), 196.0)
		view.empty_text = Lang.t("Bez broni")
		view.level = Collection.level(_game, id)
		view.chosen = id == now
		view.dimmed = id != now and (id in team if _slot < 0 else (id != &"" and id in slots))
		view.pressed.connect(take.bind(id))
		_grid.add_child(view)


func choose(place: int, slot: int) -> void:
	_place = place
	_slot = slot
	refresh()


func take(id: StringName) -> void:
	if _slot < 0:
		Collection.set_hero(_game, _place, id)
	else:
		Collection.equip(_game, hero(), _slot, id)
	refresh()


func close() -> void:
	Session.save()
	get_tree().change_scene_to_file(Session.MARKET)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		close()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()
