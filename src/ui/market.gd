extends Control
## The market on the back of the colossus: merchants and rivals stand between the stalls and can be tapped;
## below lead the ways to the land, the arena and the cards.

## Who stands where (space of the colossus) and what their sign says.
const PEOPLE: Array[Array] = [
	[&"fela", Vector3(-4.7, 15.9, 3.5), "Fela", "karty"],
	[&"igielka", Vector3(-1.9, 15.95, 4.2), "Mistrz Igiełka", "stroje i płomienie"],
	[&"plotka", Vector3(0.9, 15.95, 4.3), "Ciotka Plotka", "zlecenia"],
]
## Three of the rivals wait together; who, changes with every visit.
const RIVALS_AT: Array[Vector3] = [Vector3(3.5, 15.9, 3.9), Vector3(5.0, 15.85, 3.2), Vector3(6.5, 15.75, 2.9)]

## Heroes who give their echo by themselves (guests.gd).
const GUESTS_AT: Array[Vector3] = [Vector3(-8.7, 15.9, 3.2), Vector3(-7.6, 15.9, 3.6), Vector3(-6.45, 15.9, 3.6)]

var _world := NightWorld.new()
var _signs := Control.new()
var _people: Array[Array] = []
var _guests: Array[HeroBody] = []
var _idle := BattleSim.Fighter.new()
var _front := MarginContainer.new()
var _time := UiTheme.label("", 20, UiTheme.SOFT)
var _purse := UiTheme.label("", 26, UiTheme.GOLD)
var _note := UiTheme.label("", 20, UiTheme.SOFT)
var _cards: Button
var _window: WindowPanel


func _ready() -> void:
	theme = UiTheme.theme()
	_world.view = NightWorld.View.MARKET
	add_child(_world)
	Music.play(self)
	_signs.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_signs.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_signs)
	_idle.health = 1.0
	_place_people()
	add_child(_front)
	_front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", UiTheme.box(UiTheme.PANEL, UiTheme.LINE, 2, 16, Vector2(20, 10)))
	card.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	card.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_front.add_child(card)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 0)
	card.add_child(words)
	words.add_child(UiTheme.title(Lang.t("Witaj, %s!") % Session.game.get("player", Lang.t("wędrowcze")), 34))
	words.add_child(_purse)
	words.add_child(_time)
	var ways := HBoxContainer.new()
	ways.add_theme_constant_override("separation", 14)
	ways.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	ways.size_flags_vertical = Control.SIZE_SHRINK_END
	_front.add_child(ways)
	var arena := UiTheme.button(Lang.t("Wejdź na arenę"))
	arena.custom_minimum_size = Vector2(280, 72)
	arena.pressed.connect(func() -> void: open(ArenaWindow.new()))
	ways.add_child(arena)
	var trip := UiTheme.button(Lang.t("Wyrusz z latarnią"), true)
	trip.custom_minimum_size = Vector2(370, 80)
	trip.add_theme_font_size_override("font_size", 32)
	trip.pressed.connect(func() -> void:
		Expedition.current = null
		get_tree().change_scene_to_file(Session.LAND))
	ways.add_child(trip)
	_cards = UiTheme.button("")
	_cards.custom_minimum_size = Vector2(280, 72)
	_cards.pressed.connect(func() -> void: get_tree().change_scene_to_file(Session.CARDS))
	ways.add_child(_cards)
	var buttons := VBoxContainer.new()
	buttons.size_flags_horizontal = Control.SIZE_SHRINK_END
	buttons.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_front.add_child(buttons)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	buttons.add_child(row)
	for entry: Array in [[Lang.t("Zapisz"), _on_save], [Lang.t("Ustawienia"), _on_settings], [Lang.t("Do menu"), _on_leave]]:
		var b := UiTheme.button(entry[0])
		b.pressed.connect(entry[1])
		row.add_child(b)
	_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	buttons.add_child(_note)
	resized.connect(_fit)
	_fit()
	_refresh()
	if Guests.back:
		Guests.back = false
		open(GuestsWindow.new(Guests.won))


func _place_people() -> void:
	var windows: Dictionary[StringName, Callable] = {
		&"fela": func() -> WindowPanel: return StallWindow.new(),
		&"igielka": func() -> WindowPanel: return TailorWindow.new(),
		&"plotka": func() -> WindowPanel: return ErrandsWindow.new(),
	}
	for one: Array in PEOPLE:
		_person([one[0]], [one[1]], Lang.t(one[2]), Lang.t(one[3]), windows[one[0]])
	var here: Array[StringName] = []
	for one: Rivals.Rival in Rivals.open_ones(Session.game):
		here.append(one.id)
	here.shuffle()
	_person(Guests.IDS, GUESTS_AT, Lang.t("Goście"), Lang.t("oddają echa"), func() -> WindowPanel: return GuestsWindow.new())
	_person(here.slice(0, 3), RIVALS_AT, Lang.t("Rywale"), Lang.t("gwiazdki: %d / %d") % [Rivals.all_stars(Session.game), Rivals.all().size() * Rivals.STAGES], func() -> WindowPanel: return RivalsWindow.new())


## People with one sign above them. The sign and the figures can both be tapped.
func _person(ids: Array[StringName], places: Array, title: String, about: String, window: Callable) -> void:
	var bodies: Array[Node3D] = []
	for i: int in ids.size():
		var body: Node3D = Folk.new(ids[i]) if Folk.LOOKS.has(ids[i]) else _guest(ids[i])
		body.rotation.y = deg_to_rad(-100.0 + 12.0 * i)
		_world.colossus.carry(body, places[i])
		bodies.append(body)
	var act := func() -> void:
		for body: Node3D in bodies:
			if body is Folk:
				(body as Folk).wave()
			else:
				(body as HeroBody).strike(0.5, 0.0)
		open(window.call())
	var area := Button.new()
	area.flat = true
	area.focus_mode = Control.FOCUS_NONE
	area.pressed.connect(UiSound.tap)
	area.pressed.connect(act)
	_signs.add_child(area)
	var plate := UiTheme.button("%s\n%s" % [title, about])
	plate.name = String(ids[0]) if ids.size() == 1 else ("goscie" if ids == Guests.IDS else "rywale")
	plate.add_theme_font_size_override("font_size", 20)
	for state: String in ["normal", "hover", "pressed"]:
		plate.add_theme_stylebox_override(state, UiTheme.box(Color(UiTheme.NIGHT, 0.82), UiTheme.GOLD if state != "normal" else UiTheme.LINE, 2, 12, Vector2(14, 4)))
	plate.pressed.connect(act)
	_signs.add_child(plate)
	_people.append([bodies, plate, area])


func _guest(id: StringName) -> HeroBody:
	var body := HeroBody.new(Heroes.get_hero(id))
	_guests.append(body)
	return body


func _process(delta: float) -> void:
	for body: HeroBody in _guests:  # they only stand and breathe
		_idle.facing = Vector2.from_angle(-body.rotation.y)
		body.animate(delta, _idle, Vector2.ZERO)
	_time.text = SavesWindow.play_time(float(Session.game.get("seconds", 0.0)))
	for one: Array in _people:
		var box := Rect2()
		var first := true
		for body: Node3D in one[0]:
			var tall := body.scale.y if body is Folk else 1.0
			var low := _world.on_screen(body.global_position)
			var high := _world.on_screen(body.global_position + Vector3.UP * 2.1 * tall)
			var wide := absf(low.y - high.y) * 0.3
			var shape := Rect2(high.x - wide, high.y, wide * 2.0, low.y - high.y)
			box = shape if first else box.merge(shape)
			first = false
		var plate := one[1] as Button
		var area := one[2] as Button
		area.position = box.position
		area.size = box.size
		plate.position = Vector2(box.get_center().x - plate.size.x * 0.5, box.position.y - plate.size.y - 4.0).clamp(Vector2(8, 8), size - plate.size - Vector2(8, 8))


func _refresh() -> void:
	_purse.text = Lang.t("Iskierki: %d") % Trade.sparks(Session.game)
	_cards.text = Lang.t("Moje karty  (%d / %d)") % [Session.game.get("cards", []).size(), Cards.all().size()]
	var done := Errands.done_count(Session.game)
	var plate := _signs.get_node("plotka") as Button
	plate.text = Lang.t("Ciotka Plotka\n%s") % (Lang.t("nagroda czeka!") if done else Lang.t("zlecenia"))
	plate.add_theme_color_override("font_color", UiTheme.GOLD if done else UiTheme.TEXT)


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	var sides: Array[String] = ["left", "top", "right", "bottom"]
	for i: int in 4:
		_front.add_theme_constant_override("margin_" + sides[i], roundi(free[i]))


func _on_save() -> void:
	_note.text = Lang.t("Zapisane!") if Session.save() else Lang.t("Zapis się nie udał")


func _on_settings() -> void:
	open(SettingsWindow.new())


func open(window: WindowPanel) -> void:
	_window = window
	_front.visible = false
	_signs.visible = false
	_window.closed.connect(func() -> void:
		_window = null
		_front.visible = true
		_signs.visible = true
		_refresh())
	add_child(_window)


func _on_leave() -> void:
	if not Session.leave():
		_note.text = Lang.t("Zapis się nie udał")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_back()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_back()


func _back() -> void:
	if _window:
		_window.close()
	else:
		_on_leave()
