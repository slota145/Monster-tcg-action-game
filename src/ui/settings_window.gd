class_name SettingsWindow
extends WindowPanel
## Sound and graphics; everything works at once and is kept when the window closes.


func _init() -> void:
	super(Lang.t("Ustawienia"), 780.0)
	_volume(Lang.t("Głośność ogólna"), Settings.ALL)
	_volume(Lang.t("Muzyka"), Settings.MUSIC)
	_volume(Lang.t("Efekty"), Settings.EFFECTS)
	var choices := HBoxContainer.new()
	choices.add_theme_constant_override("separation", 10)
	var group := ButtonGroup.new()
	for i: int in 3:
		var b := UiTheme.button([Lang.t("Niska"), Lang.t("Średnia"), Lang.t("Wysoka")][i])
		b.toggle_mode = true
		b.button_group = group
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.button_pressed = i == Settings.quality
		b.pressed.connect(func() -> void: Settings.set_quality(i as Settings.Quality))
		choices.add_child(b)
	_line(Lang.t("Jakość grafiki"), choices)
	if not Settings.is_phone():
		var full := UiTheme.button("")
		var name_it := func() -> void: full.text = Lang.t("Włączony") if Settings.fullscreen else Lang.t("Wyłączony")
		full.pressed.connect(func() -> void:
			Settings.set_fullscreen(not Settings.fullscreen)
			name_it.call())
		name_it.call()
		_line(Lang.t("Pełny ekran"), full)
	else:
		var buzz := UiTheme.button("")
		var say_it := func() -> void: buzz.text = Lang.t("Włączone") if Settings.vibration else Lang.t("Wyłączone")
		buzz.pressed.connect(func() -> void:
			Settings.vibration = not Settings.vibration
			Settings.buzz(60)
			say_it.call())
		say_it.call()
		_line(Lang.t("Wibracje"), buzz)
	var languages := HBoxContainer.new()
	languages.add_theme_constant_override("separation", 10)
	var one_of := ButtonGroup.new()
	for code: String in Lang.NAMES:
		var b := UiTheme.button(Lang.NAMES[code])
		b.toggle_mode = true
		b.button_group = one_of
		b.button_pressed = code == Lang.code
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(_speak.bind(code))
		languages.add_child(b)
	_line("Język / Language", languages)
	add_back(Lang.t("Gotowe")).theme_type_variation = "Gold"
	closed.connect(Settings.save)


## The whole screen is made again, in the other language.
func _speak(code: String) -> void:
	if code == Lang.code:
		return
	Lang.use(code)
	Settings.save()
	get_tree().reload_current_scene()


func _volume(text: String, bus: StringName) -> void:
	var slider := HSlider.new()
	slider.custom_minimum_size.y = 52.0
	slider.max_value = 100.0
	slider.step = 5.0
	slider.value = Settings.volumes[bus]
	slider.value_changed.connect(func(value: float) -> void: Settings.set_volume(bus, int(value)))
	slider.drag_ended.connect(func(_changed: bool) -> void: UiSound.tap())
	_line(text, slider)


func _line(text: String, control: Control) -> void:
	var row := HBoxContainer.new()
	var name_label := UiTheme.label(text, 24, UiTheme.SOFT)
	name_label.custom_minimum_size.x = 230.0
	row.add_child(name_label)
	control.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(control)
	body.add_child(row)
