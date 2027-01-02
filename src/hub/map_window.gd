class_name MapWindow
extends WindowPanel
## The map at the dock: the player says where the colossus goes.

signal picked(land: StringName)

const BIG := Vector2(350.0, 170.0)
const SMALL := Vector2(166.0, 84.0)


func _init() -> void:
	super(Lang.t("Dokąd idzie kolos?"), 1160.0)
	var near := HBoxContainer.new()
	near.alignment = BoxContainer.ALIGNMENT_CENTER
	near.add_theme_constant_override("separation", 22)
	body.add_child(near)
	var far := HBoxContainer.new()
	far.alignment = BoxContainer.ALIGNMENT_CENTER
	far.add_theme_constant_override("separation", 12)
	for land: Lands.Land in Lands.all():
		if land.ready:
			near.add_child(_known(land))
		else:
			far.add_child(_unknown(land))
	body.add_child(UiTheme.label(Lang.t("Tam kolos nie zna jeszcze drogi:"), 19, UiTheme.SOFT))
	body.add_child(far)
	add_back()


func _known(land: Lands.Land) -> Control:
	var column := VBoxContainer.new()
	column.custom_minimum_size.x = BIG.x
	column.add_theme_constant_override("separation", 6)
	column.add_child(_picture(land, BIG))
	var about := UiTheme.label(land.about, 19, UiTheme.SOFT)
	about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	about.custom_minimum_size = Vector2(BIG.x, 84)
	column.add_child(about)
	var go := UiTheme.button(land.title, true)
	go.name = String(land.id)
	go.pressed.connect(func() -> void: picked.emit(land.id))
	column.add_child(go)
	return column


func _unknown(land: Lands.Land) -> Control:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 2)
	var view := _picture(land, SMALL)
	view.self_modulate = Color(0.42, 0.42, 0.55)
	column.add_child(view)
	var words := UiTheme.label(Elements.title(land.element), 18, Elements.COLORS[land.element])
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(words)
	return column


func _picture(land: Lands.Land, big: Vector2) -> TextureRect:
	var view := TextureRect.new()
	view.texture = land.picture()
	view.custom_minimum_size = big
	view.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	view.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	view.clip_contents = true
	return view
