class_name SavesWindow
extends WindowPanel
## The list of saved games: load or delete (with a second tap to be sure).

var _rows := VBoxContainer.new()
var _note := UiTheme.label("", 20, UiTheme.RED)


func _init() -> void:
	super(Lang.t("Wczytaj grę"), 860.0)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = 340.0
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(scroll)
	_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_rows.add_theme_constant_override("separation", 12)
	scroll.add_child(_rows)
	_note.visible = false
	body.add_child(_note)
	add_back()
	fill()


func fill() -> void:
	for row: Node in _rows.get_children():
		_rows.remove_child(row)
		row.queue_free()
	var games := SaveFiles.list()
	if games.is_empty():
		_rows.add_child(UiTheme.label(Lang.t("Pusto tu. Olbrzym czeka na pierwszego gościa!"), 24, UiTheme.SOFT))
	for game: Dictionary in games:
		_rows.add_child(_row(game))


func _row(game: Dictionary) -> Control:
	var broken := game.has("problem")
	var id := str(game["id"])
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_theme_constant_override("separation", 0)
	row.add_child(words)
	words.add_child(UiTheme.label(Lang.t("Uszkodzony zapis") if broken else str(game["player"]), 28))
	words.add_child(UiTheme.label(Lang.t("Nie da się go odczytać") if broken else describe(game), 19, UiTheme.SOFT))
	if not broken:
		var play := UiTheme.button(Lang.t("Graj"), true)
		play.custom_minimum_size.x = 130.0
		play.pressed.connect(func() -> void:
			if Session.open(id):
				Session.enter_market()
			else:
				_note.text = Lang.t("Tego zapisu nie da się wczytać.")
				_note.visible = true)
		row.add_child(play)
	var remove := UiTheme.button(Lang.t("Usuń"))
	remove.custom_minimum_size.x = 150.0
	remove.pressed.connect(func() -> void:
		if remove.text == Lang.t("Usuń"):
			remove.text = Lang.t("Na pewno?")
			remove.add_theme_color_override("font_color", UiTheme.RED)
			return
		SaveFiles.delete(id)
		fill())
	row.add_child(remove)
	return row


static func describe(game: Dictionary) -> String:
	var zone := int(Time.get_time_zone_from_system()["bias"]) * 60
	var when := Time.get_datetime_dict_from_unix_time(int(game["saved_at"]) + zone)
	return "%s   •   %02d.%02d.%d, %02d:%02d" % [play_time(float(game["seconds"])), when["day"], when["month"], when["year"],
		when["hour"], when["minute"]]


static func play_time(seconds: float) -> String:
	var minutes := int(seconds / 60.0)
	return Lang.t("%d min gry") % minutes if minutes < 60 else Lang.t("%d godz. %d min gry") % [floori(minutes / 60.0), minutes % 60]
