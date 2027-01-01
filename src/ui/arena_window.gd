class_name ArenaWindow
extends WindowPanel
## The gate of the arena: a quick match with anybody who is there, or a single training fight.
## People with stages and stars: RivalsWindow.

const Battle := preload("res://src/battle/battle.gd")

static var _level := 1
static var _trainee := 0


func _init() -> void:
	super(Lang.t("Arena"), 860.0)
	_choice(Lang.t("Poziom"), [Lang.t("Łatwy"), Lang.t("Normalny"), Lang.t("Trudny")], _level, func(i: int) -> void: _level = i)
	body.add_child(UiTheme.label(Lang.t("Szybki mecz z kimś przypadkowym: 3 bohaterów, do dwóch wygranych rund."), 22, UiTheme.SOFT))
	var fight := UiTheme.button(Lang.t("Graj mecz"), true)
	fight.add_theme_font_size_override("font_size", 30)
	fight.pressed.connect(start_match)
	body.add_child(fight)
	var gap := Control.new()
	gap.custom_minimum_size.y = 6.0
	body.add_child(gap)
	var names: Array[String] = []
	for id: StringName in Collection.team(Session.game):
		names.append(Heroes.get_hero(id).title)
	_choice(Lang.t("Trening"), names, _trainee, func(i: int) -> void: _trainee = i)
	var train := UiTheme.button(Lang.t("Jedna walka na próbę"))
	train.pressed.connect(start_training)
	body.add_child(train)
	add_back()


func _choice(text: String, options: Array[String], chosen: int, action: Callable) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var words := UiTheme.label(text, 24, UiTheme.SOFT)
	words.custom_minimum_size.x = 100.0
	row.add_child(words)
	var group := ButtonGroup.new()
	for i: int in options.size():
		var b := UiTheme.button(options[i])
		b.toggle_mode = true
		b.button_group = group
		b.button_pressed = i == chosen
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(action.bind(i))
		row.add_child(b)
	body.add_child(row)


func start_match() -> void:
	Battle.for_trip = false
	DuelMatch.current = DuelMatch.new(Session.game, _level as BattleAi.Level)
	get_tree().change_scene_to_file(Session.VERSUS)


func start_training() -> void:
	DuelMatch.current = null
	Battle.for_trip = false
	Battle.places = Vector2i(-1, -1)
	Battle.mine = Collection.hero(Session.game, Collection.team(Session.game)[_trainee])
	Battle.theirs = Heroes.get_hero(Heroes.IDS[randi() % Heroes.IDS.size()])
	Battle.arena = Arenas.IDS[randi() % Arenas.IDS.size()]
	Battle.level = _level as BattleAi.Level
	get_tree().change_scene_to_file(Session.BATTLE)
