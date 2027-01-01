class_name GuestsWindow
extends WindowPanel
## The heroes who stand on the market: what each of them wants for their echo.

const Battle := preload("res://src/battle/battle.gd")

static var _last: StringName = &"velmo"

var _names := VBoxContainer.new()
var _right := VBoxContainer.new()
var _who: StringName


## `result` = an echo just won in a fight.
func _init(result := {}) -> void:
	super(Lang.t("Goście"), 1060.0)
	var sides := HBoxContainer.new()
	sides.add_theme_constant_override("separation", 26)
	body.add_child(sides)
	_names.custom_minimum_size.x = 230.0
	_names.add_theme_constant_override("separation", 8)
	sides.add_child(_names)
	_right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_right.add_theme_constant_override("separation", 14)
	sides.add_child(_right)
	var group := ButtonGroup.new()
	for id: StringName in Guests.IDS:
		var b := UiTheme.button(Heroes.get_hero(id).title)
		b.toggle_mode = true
		b.button_group = group
		b.set_meta("guest", id)
		b.pressed.connect(choose.bind(id))
		_names.add_child(b)
	var back := UiTheme.button(Lang.t("Wróć"))
	back.pressed.connect(close)
	_names.add_child(back)
	choose(result["id"] if result else _last)
	if result:
		show_prize(result)


func choose(id: StringName) -> void:
	_last = id
	_who = id
	for b: Node in _names.get_children():
		if b.get_meta("guest", &"") == id:
			(b as Button).button_pressed = true
	_fill()


func _fill() -> void:
	for old: Node in _right.get_children():
		_right.remove_child(old)
		old.queue_free()
	var game := Session.game
	var hero := Heroes.get_hero(_who)
	var owned := Collection.owns(game, _who)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 22)
	_right.add_child(top)
	var card := CardView.new(Cards.get_card(_who), 330.0)
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if owned:
		card.level = Collection.level(game, _who)
	top.add_child(card)
	var words := VBoxContainer.new()
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_theme_constant_override("separation", 10)
	top.add_child(words)
	words.add_child(UiTheme.title(hero.title, 38))
	_line(words, Lang.t("„%s”") % Guests.says(game, _who), 22, UiTheme.SOFT)
	_line(words, Passives.title(hero.passive), 22, UiTheme.GOLD)
	_line(words, Passives.about(hero.passive), 20, UiTheme.TEXT)
	if Guests.finished(game, _who):
		_line(_right, Lang.t("Najwyższy poziom"), 24, UiTheme.GOLD)
		return
	match _who:
		&"velmo":
			_line(_right, Lang.t("Twoje iskierki: %d") % Trade.sparks(game), 22, UiTheme.GOLD)
			_button(Lang.t("Kupuję echo za %d") % Guests.price(game), take)
		&"fulmi":
			_line(_right, Lang.t("Paczki znalezione w dolinie: %d / %d") % [Guests.parcels(game), Guests.PARCELS], 22, UiTheme.GOLD)
			_button(Lang.t("Oddaję paczki"), take)
		&"kettlo":
			_fighters()


func _line(where: Control, text: String, big: int, color: Color) -> void:
	var line := UiTheme.label(text, big, color)
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	where.add_child(line)


func _button(text: String, act: Callable) -> Button:
	var b := UiTheme.button(text, true)
	b.disabled = not Guests.can(Session.game, _who)
	b.pressed.connect(act)
	_right.add_child(b)
	return b


## Who of the team goes to fight.
func _fighters() -> void:
	_line(_right, Lang.t("Pojedynek jeden na jednego. Kto walczy?"), 22, UiTheme.GOLD)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	_right.add_child(row)
	for id: StringName in Collection.team(Session.game):
		var b := UiTheme.button(Heroes.get_hero(id).title, true)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(fight.bind(id))
		row.add_child(b)


func take() -> void:
	var result := Guests.take(Session.game, _who)
	if result.is_empty():
		return
	Session.save()
	_fill()
	show_prize(result)


func show_prize(result: Dictionary) -> void:
	UiSound.play("caught")
	var prize := Prize.new(result)
	prize.top_level = true
	add_child(prize)


func fight(hero: StringName) -> void:
	DuelMatch.current = null
	Battle.places = Vector2i(-1, -1)
	Battle.for_trip = false
	Battle.for_guest = _who
	Battle.mine = Collection.hero(Session.game, hero)
	Battle.theirs = Heroes.get_hero(_who)
	Battle.arena = &"plac"
	Battle.level = Guests.level(Session.game)
	get_tree().change_scene_to_file(Session.BATTLE)
