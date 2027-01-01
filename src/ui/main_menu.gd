extends Control
## Main menu: buttons on the left, the colossus walking behind them, the version and updates in the corner.
## Updates work only in an exported game: the menu looks for a new build by itself, the player downloads it.

var _world := NightWorld.new()
var _front := MarginContainer.new()
var _continue: Button
var _new_game: Button
var _load: Button
var _version := UiTheme.label("", 18, UiTheme.SOFT)
var _note := UiTheme.label("", 20)
var _update: Button
var _corner := PanelContainer.new()
var _window: WindowPanel


func _ready() -> void:
	theme = UiTheme.theme()
	add_child(_world)
	_build()
	_refresh()
	Music.play(self)
	Updater.state_changed.connect(_on_update_state)
	_on_update_state(Updater.state)
	_version.text = version_label()
	resized.connect(_fit)
	_fit()
	# the menu works: the running update is good
	await get_tree().create_timer(1.0).timeout
	Updater.confirm_start()
	if Updater.state == "idle":
		Updater.check()


func _build() -> void:
	var dusk := TextureRect.new()  # darker under the buttons
	var ramp := GradientTexture2D.new()
	ramp.gradient = Gradient.new()
	ramp.gradient.set_color(0, Color(0.03, 0.03, 0.10, 0.88))
	ramp.gradient.set_color(1, Color(0.03, 0.03, 0.10, 0.0))
	dusk.texture = ramp
	dusk.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	dusk.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dusk)
	dusk.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dusk.anchor_right = 0.55
	add_child(_front)
	_front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	column.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	column.custom_minimum_size.x = 400.0
	column.add_theme_constant_override("separation", 12)
	_front.add_child(column)
	column.add_child(UiTheme.title(Lang.t("Echa Kolosa"), 88))
	column.add_child(UiTheme.label(Lang.t("Złap echo. Stań się legendą."), 26, UiTheme.SOFT))
	var gap := Control.new()
	gap.custom_minimum_size.y = 16.0
	column.add_child(gap)
	_continue = _button(column, Lang.t("Kontynuuj"), _on_continue, true)
	_new_game = _button(column, Lang.t("Nowa gra"), func() -> void: open(NewGameWindow.new()))
	_load = _button(column, Lang.t("Wczytaj grę"), func() -> void: open(SavesWindow.new()))
	_button(column, Lang.t("Ustawienia"), func() -> void: open(SettingsWindow.new()))
	_button(column, Lang.t("Wyjdź"), func() -> void: get_tree().quit())
	_corner.size_flags_horizontal = Control.SIZE_SHRINK_END
	_corner.size_flags_vertical = Control.SIZE_SHRINK_END
	_corner.add_theme_stylebox_override("panel", UiTheme.box(Color(UiTheme.NIGHT, 0.82), UiTheme.LINE, 1, 16, Vector2(20, 14)))
	_front.add_child(_corner)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 6)
	_corner.add_child(words)
	words.add_child(_note)
	_update = UiTheme.button("")
	_update.pressed.connect(_on_update_pressed)
	words.add_child(_update)
	words.add_child(_version)


func _button(column: Container, text: String, action: Callable, gold := false) -> Button:
	var b := UiTheme.button(text, gold)
	b.add_theme_font_size_override("font_size", 28)
	b.clip_text = true
	b.pressed.connect(action)
	column.add_child(b)
	return b


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	_front.add_theme_constant_override("margin_left", roundi(free.x + 36.0))
	_front.add_theme_constant_override("margin_top", roundi(free.y))
	_front.add_theme_constant_override("margin_right", roundi(free.z))
	_front.add_theme_constant_override("margin_bottom", roundi(free.w))


func open(window: WindowPanel) -> void:
	_window = window
	_front.visible = false
	window.closed.connect(func() -> void:
		_window = null
		_front.visible = true
		_refresh())
	add_child(window)


## Continue and Load only when there is something to load.
func _refresh() -> void:
	var newest := SaveFiles.newest()
	_continue.visible = not newest.is_empty()
	_load.visible = not SaveFiles.list().is_empty()
	_new_game.theme_type_variation = "" if _continue.visible else "Gold"
	if _continue.visible:
		_continue.text = Lang.t("Kontynuuj: %s") % newest["player"]
	if not Settings.is_phone():
		(_continue if _continue.visible else _new_game).grab_focus.call_deferred()


func _on_continue() -> void:
	if Session.open(str(SaveFiles.newest().get("id", ""))):
		Session.enter_market()
	else:
		open(SavesWindow.new())


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if _window:
			_window.close()
		else:
			get_tree().quit()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and _window:
		get_viewport().set_input_as_handled()
		_window.close()


func _process(_delta: float) -> void:
	if Updater.state == "downloading":
		_note.text = Lang.t("Pobieranie: %d%%") % roundi(Updater.progress() * 100.0)


static func version_label() -> String:
	var version := Lang.t("Wersja %s") % ProjectSettings.get_setting("application/config/version")
	return version + (Lang.t(", kompilacja %d") % Updater.build if Updater.build > 0 else "")


func _on_update_pressed() -> void:
	match Updater.state:
		"available":
			Updater.download()
		"ready":
			if not Settings.is_phone():
				OS.set_restart_on_exit(true, OS.get_cmdline_args())
			get_tree().quit()  # the new version loads on the next start
		"need_full":
			OS.shell_open(Updater.full_download_url())
		"error", "up_to_date":
			Updater.check()


func _on_update_state(state: String) -> void:
	_note.visible = state != "idle"
	_update.visible = state in ["up_to_date", "available", "ready", "need_full", "error"]
	_update.theme_type_variation = "Gold" if state in ["available", "ready", "need_full"] else ""
	match state:
		"checking":
			_note.text = Lang.t("Szukam aktualizacji…")
		"up_to_date":
			_note.text = Lang.t("Masz najnowszą wersję")
			_update.text = Lang.t("Sprawdź ponownie")
		"available":
			_note.text = Lang.t("Nowa kompilacja %d (%.1f MB)") % [int(Updater.remote.get("build", 0)), Updater.megabytes()]
			if Updater.rolled_back:
				_note.text = Lang.t("Poprzednia aktualizacja nie ruszyła, więc ją wycofałem.\n") + _note.text
			_update.text = Lang.t("Aktualizuj")
		"ready":
			_note.text = Lang.t("Aktualizacja pobrana!") if not Settings.is_phone() else Lang.t("Pobrana! Zamknij grę i włącz ją jeszcze raz.")
			_update.text = Lang.t("Uruchom ponownie") if not Settings.is_phone() else Lang.t("Zamknij grę")
		"need_full":
			_note.text = Lang.t("Ta wersja wymaga pobrania całej gry")
			_update.text = Lang.t("Pobierz pełną wersję")
		"error":
			_note.text = Lang.t("Aktualizacja się nie udała")
			_update.text = Lang.t("Spróbuj ponownie")
