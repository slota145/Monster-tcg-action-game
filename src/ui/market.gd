extends Control
## The market on the back of the colossus. For now a place to stand: the game is loaded, its time counts,
## it saves itself. The arena, stalls and people come with the next stages (docs/WIZJA.md).

var _front := MarginContainer.new()
var _time := UiTheme.label("", 20, UiTheme.SOFT)
var _note := UiTheme.label("", 20, UiTheme.SOFT)
var _window: WindowPanel


func _ready() -> void:
	theme = UiTheme.theme()
	var world := NightWorld.new()
	world.view = NightWorld.View.MARKET
	add_child(world)
	Music.play(self)
	add_child(_front)
	_front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var card := PanelContainer.new()
	card.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	card.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_front.add_child(card)
	var words := VBoxContainer.new()
	card.add_child(words)
	words.add_child(UiTheme.title("Witaj, %s!" % Session.game.get("player", "wędrowcze"), 40))
	words.add_child(_time)
	var soon := PanelContainer.new()
	soon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	soon.size_flags_vertical = Control.SIZE_SHRINK_END
	_front.add_child(soon)
	soon.add_child(UiTheme.label("Kupcy dopiero rozkładają stragany. Arena otworzy się w następnym etapie!", 24))
	var buttons := VBoxContainer.new()
	buttons.size_flags_horizontal = Control.SIZE_SHRINK_END
	buttons.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	buttons.custom_minimum_size.x = 230.0
	_front.add_child(buttons)
	for entry: Array in [["Zapisz", _on_save], ["Ustawienia", _on_settings], ["Do menu", _on_leave]]:
		var b := UiTheme.button(entry[0])
		b.pressed.connect(entry[1])
		buttons.add_child(b)
	_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	buttons.add_child(_note)
	resized.connect(_fit)
	_fit()


func _process(_delta: float) -> void:
	_time.text = SavesWindow.play_time(float(Session.game.get("seconds", 0.0)))


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	var sides: Array[String] = ["left", "top", "right", "bottom"]
	for i: int in 4:
		_front.add_theme_constant_override("margin_" + sides[i], roundi(free[i]))


func _on_save() -> void:
	_note.text = "Zapisane!" if Session.save() else "Zapis się nie udał"


func _on_settings() -> void:
	_window = SettingsWindow.new()
	_front.visible = false
	_window.closed.connect(func() -> void:
		_window = null
		_front.visible = true)
	add_child(_window)


func _on_leave() -> void:
	if not Session.leave():
		_note.text = "Zapis się nie udał"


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
