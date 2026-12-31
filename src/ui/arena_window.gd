class_name ArenaWindow
extends WindowPanel
## Before a duel: the player's hero, the rival and how good the rival is.

const Battle := preload("res://src/battle/battle.gd")

static var _mine := 0
## Heroes.IDS.size() = a random one.
static var _rival := 3
static var _level := 1

var _about := UiTheme.label("", 20, UiTheme.SOFT)
var _skills := UiTheme.label("", 19, UiTheme.SOFT)


func _init() -> void:
	super("Arena", 940.0)
	body.add_theme_constant_override("separation", 10)
	var names: Array[String] = []
	var colors: Array[Color] = []
	for id: StringName in Heroes.IDS:
		var hero := Heroes.get_hero(id)
		names.append("%s\n%s" % [hero.title, Elements.NAMES[hero.elements[0]]])
		colors.append(hero.color())
	_choice("Ty", names, colors, _mine, func(i: int) -> void:
		_mine = i
		_describe())
	body.add_child(_about)
	_skills.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_skills.custom_minimum_size.y = 52.0
	body.add_child(_skills)
	names.append("Kto wpadnie")
	colors.append(UiTheme.TEXT)
	_choice("Rywal", names, colors, _rival, func(i: int) -> void: _rival = i)
	_choice("Poziom", ["Łatwy", "Normalny", "Trudny"], [], _level, func(i: int) -> void: _level = i)
	var fight := UiTheme.button("Do walki!", true)
	fight.pressed.connect(start)
	body.add_child(fight)
	add_back()
	_describe()


func _choice(text: String, options: Array[String], colors: Array[Color], chosen: int, action: Callable) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var words := UiTheme.label(text, 24, UiTheme.SOFT)
	words.custom_minimum_size.x = 90.0
	row.add_child(words)
	var group := ButtonGroup.new()
	for i: int in options.size():
		var b := UiTheme.button(options[i])
		b.toggle_mode = true
		b.button_group = group
		b.button_pressed = i == chosen
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 22)
		if not colors.is_empty():
			for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
				b.add_theme_color_override(state, colors[i])
		b.pressed.connect(action.bind(i))
		row.add_child(b)
	body.add_child(row)


func _describe() -> void:
	var hero := Heroes.get_hero(Heroes.IDS[_mine])
	_about.text = hero.about
	var titles: Array[String] = []
	for skill: Skill in hero.skills:
		titles.append(("Supermoc: " if skill.ultimate else "") + skill.title)
	_skills.text = "  •  ".join(titles)


func start() -> void:
	Battle.player_hero = Heroes.IDS[_mine]
	Battle.rival_hero = Heroes.IDS[_rival if _rival < Heroes.IDS.size() else randi() % Heroes.IDS.size()]
	Battle.level = _level as BattleAi.Level
	get_tree().change_scene_to_file(Session.BATTLE)
