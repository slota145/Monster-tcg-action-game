class_name RivalsWindow
extends WindowPanel
## Who wants to fight: the rival, their team, the stage and the way to the match.

static var _last: StringName = &"cesia"

var _names := VBoxContainer.new()
var _right := VBoxContainer.new()
var _who: Rivals.Rival
var _stage := 0


func _init() -> void:
	super(Lang.t("Rywale"), 1080.0)
	var sides := HBoxContainer.new()
	sides.add_theme_constant_override("separation", 26)
	body.add_child(sides)
	_names.custom_minimum_size.x = 350.0
	_names.add_theme_constant_override("separation", 6)
	sides.add_child(_names)
	_right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_right.add_theme_constant_override("separation", 10)
	sides.add_child(_right)
	var group := ButtonGroup.new()
	for one: Rivals.Rival in Rivals.all():
		var b := UiTheme.button(one.title)
		b.toggle_mode = true
		b.button_group = group
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.set_meta("rival", one.id)
		b.pressed.connect(choose.bind(one.id))
		b.draw.connect(_draw_stars.bind(b, one.id))
		_names.add_child(b)
	var back := UiTheme.button(Lang.t("Wróć"))
	back.pressed.connect(close)
	_names.add_child(back)
	choose(_last)


static func _draw_stars(b: Button, id: StringName) -> void:
	for i: int in Rivals.STAGES:
		star(b, Vector2(b.size.x - 98.0 + i * 24.0, b.size.y * 0.5), 10.0, i < Rivals.stars(Session.game, id))


static func star(on: CanvasItem, at: Vector2, r: float, full: bool) -> void:
	var points := PackedVector2Array()
	for i: int in 10:
		points.append(at + Vector2.from_angle(-PI * 0.5 + i * PI / 5.0) * (r if i % 2 == 0 else r * 0.45))
	on.draw_colored_polygon(points, UiTheme.GOLD if full else Color(UiTheme.SOFT, 0.25))


func choose(id: StringName) -> void:
	_last = id
	_who = Rivals.get_rival(id)
	for b: Node in _names.get_children():
		if b.get_meta("rival", &"") == id:
			(b as Button).button_pressed = true
	_stage = Rivals.top_stage(Session.game, id)
	_fill()


func _fill() -> void:
	for old: Node in _right.get_children():
		_right.remove_child(old)
		old.queue_free()
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 18)
	_right.add_child(top)
	var picture := TextureRect.new()
	picture.texture = HeroPortrait.get_folk(_who.id)
	picture.custom_minimum_size = Vector2(170, 180)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	top.add_child(picture)
	var words := VBoxContainer.new()
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(words)
	words.add_child(UiTheme.title(_who.title, 36))
	var open := Rivals.is_open(Session.game, _who.id)
	var says := UiTheme.label(Lang.t("„%s”") % (_who.says if open else Lang.t("Najpierw pokonaj całą resztę choć raz. Ja poczekam. Mam herbatę.")), 21, UiTheme.SOFT)
	says.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.add_child(says)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	_right.add_child(row)
	for id: StringName in _who.team:
		var view := CardView.new(Cards.get_card(id), 180.0)
		view.mouse_filter = Control.MOUSE_FILTER_IGNORE
		view.level = Rivals.hero_level(_who.id, _stage)
		row.add_child(view)
	var stages := HBoxContainer.new()
	stages.add_theme_constant_override("separation", 8)
	_right.add_child(stages)
	var group := ButtonGroup.new()
	for i: int in Rivals.STAGES:
		var b := UiTheme.button(Lang.t(Rivals.STAGE_NAMES[i]))
		b.toggle_mode = true
		b.button_group = group
		b.button_pressed = i == _stage
		b.disabled = not open or i > Rivals.top_stage(Session.game, _who.id)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 20)
		b.pressed.connect(func() -> void:
			_stage = i
			_fill())
		stages.add_child(b)
	var fresh := _stage == Rivals.stars(Session.game, _who.id)
	var pay := Trade.WIN[Rivals.ai_level(_who.id, _stage)] + (Rivals.STAR_PAY[_stage] if fresh else 0)
	var prize := UiTheme.label(Lang.t("Za wygraną: karta do wyboru i %d iskierek%s") % [pay, Lang.t(", w tym za nową gwiazdkę") if fresh else ""], 20, UiTheme.GOLD)
	prize.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_right.add_child(prize)
	var go := UiTheme.button(Lang.t("Wyzywam!"), true)
	go.disabled = not open
	go.pressed.connect(fight)
	_right.add_child(go)


func fight() -> void:
	(preload("res://src/battle/battle.gd")).for_trip = false
	DuelMatch.current = DuelMatch.new(Session.game, BattleAi.Level.NORMAL, 0, _who, _stage)
	get_tree().change_scene_to_file(Session.VERSUS)
