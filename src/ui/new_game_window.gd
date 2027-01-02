class_name NewGameWindow
extends WindowPanel
## Asks for the name of the player and who they are, and starts a new game.

const LONGEST := 18

var _name := LineEdit.new()
var _start: Button
var _who := Trade.KEEPERS[0]
var _people: Array[Button] = []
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
	var people := HBoxContainer.new()
	people.add_theme_constant_override("separation", 14)
	body.add_child(people)
	for who: StringName in Trade.KEEPERS:
		var b := UiTheme.button("")
		b.custom_minimum_size = Vector2(0, 268)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tooltip_text = Trade.keeper_title(who)
		b.pressed.connect(be.bind(who))
		var picture := HeroPortrait.get_keeper(Trade.looks(true)[0].color, Trade.looks(false)[0].color, who)
		b.draw.connect(func() -> void:
			b.draw_texture_rect(picture, Rect2((b.size.x - 226.0) * 0.5, 2, 226, 240), false)
			b.draw_string(UiTheme.TEXT_FONT, Vector2(0, b.size.y - 12.0), Trade.keeper_title(who), HORIZONTAL_ALIGNMENT_CENTER, b.size.x, 22, UiTheme.GOLD if who == _who else UiTheme.SOFT)
			if who == _who:
				b.draw_rect(Rect2(Vector2(4, 4), b.size - Vector2(8, 8)), UiTheme.GOLD, false, 4.0))
		_people.append(b)
		people.add_child(b)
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
	if Session.start_new(player, _who):
		Session.enter_market()
	else:
		_note.text = Lang.t("Nie udało się zapisać gry. Sprawdź wolne miejsce na urządzeniu.")
		_note.visible = true


func be(who: StringName) -> void:
	_who = who
	for b: Button in _people:
		b.queue_redraw()


func _refresh() -> void:
	_start.disabled = _name.text.strip_edges() == ""
