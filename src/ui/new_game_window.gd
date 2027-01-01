class_name NewGameWindow
extends WindowPanel
## Asks for the name of the player and starts a new game.

const LONGEST := 18

var _name := LineEdit.new()
var _start: Button
var _note := UiTheme.label("", 20, UiTheme.RED)


func _init() -> void:
	super(Lang.t("Nowa gra"))
	body.add_child(UiTheme.label(Lang.t("Jak mają Cię wołać na targu?"), 24, UiTheme.SOFT))
	_name.placeholder_text = Lang.t("Twoje imię")
	_name.max_length = LONGEST
	_name.custom_minimum_size.y = UiTheme.TOUCH
	_name.add_theme_font_size_override("font_size", 28)
	_name.text_changed.connect(func(_text: String) -> void: _refresh())
	_name.text_submitted.connect(func(_text: String) -> void: start())
	body.add_child(_name)
	_note.visible = false
	body.add_child(_note)
	_start = UiTheme.button(Lang.t("Wejdź na grzbiet olbrzyma"), true)
	_start.pressed.connect(start)
	body.add_child(_start)
	add_back()
	_refresh()


func _ready() -> void:
	if not Settings.is_phone():
		_name.grab_focus.call_deferred()


func start() -> void:
	var player := _name.text.strip_edges()
	if player == "":
		return
	if Session.start_new(player):
		Session.enter_market()
	else:
		_note.text = Lang.t("Nie udało się zapisać gry. Sprawdź wolne miejsce na urządzeniu.")
		_note.visible = true


func _refresh() -> void:
	_start.disabled = _name.text.strip_edges() == ""
