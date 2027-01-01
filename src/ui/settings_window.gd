class_name SettingsWindow
extends WindowPanel
## Sound and graphics; everything works at once and is kept when the window closes.


func _init() -> void:
	super("Ustawienia", 780.0)
	_volume("Głośność ogólna", Settings.ALL)
	_volume("Muzyka", Settings.MUSIC)
	_volume("Efekty", Settings.EFFECTS)
	var choices := HBoxContainer.new()
	choices.add_theme_constant_override("separation", 10)
	var group := ButtonGroup.new()
	for i: int in 3:
		var b := UiTheme.button(["Niska", "Średnia", "Wysoka"][i])
		b.toggle_mode = true
		b.button_group = group
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.button_pressed = i == Settings.quality
		b.pressed.connect(func() -> void: Settings.set_quality(i as Settings.Quality))
		choices.add_child(b)
	_line("Jakość grafiki", choices)
	if not Settings.is_phone():
		var full := UiTheme.button("")
		var name_it := func() -> void: full.text = "Włączony" if Settings.fullscreen else "Wyłączony"
		full.pressed.connect(func() -> void:
			Settings.set_fullscreen(not Settings.fullscreen)
			name_it.call())
		name_it.call()
		_line("Pełny ekran", full)
	else:
		var buzz := UiTheme.button("")
		var say_it := func() -> void: buzz.text = "Włączone" if Settings.vibration else "Wyłączone"
		buzz.pressed.connect(func() -> void:
			Settings.vibration = not Settings.vibration
			Settings.buzz(60)
			say_it.call())
		say_it.call()
		_line("Wibracje", buzz)
	add_back("Gotowe").theme_type_variation = "Gold"
	closed.connect(Settings.save)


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
