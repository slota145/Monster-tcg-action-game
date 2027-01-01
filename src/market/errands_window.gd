class_name ErrandsWindow
extends WindowPanel
## Aunt Plotka knows who needs what done.

var _purse := UiTheme.label("", 24, UiTheme.GOLD)
var _list := VBoxContainer.new()


func _init() -> void:
	super(Lang.t("Zlecenia ciotki Plotki"), 900.0)
	body.add_child(UiTheme.label(Lang.t("„Nikomu nie mów, ale podobno potrzebna jest pomoc. Nikomu się nie spieszy.”"), 21, UiTheme.SOFT))
	var rumour := UiTheme.label(Strangers.rumour(Session.game), 21, UiTheme.TEXT)  # where the strangers of the valley are
	rumour.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(rumour)
	body.add_child(_purse)
	_list.add_theme_constant_override("separation", 12)
	body.add_child(_list)
	add_back()
	_fill()


func _fill() -> void:
	_purse.text = Lang.t("Masz iskierek: %d") % Trade.sparks(Session.game)
	for old: Node in _list.get_children():
		_list.remove_child(old)
		old.queue_free()
	for i: int in Session.game["errands"].size():
		var one: Dictionary = Session.game["errands"][i]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 16)
		_list.add_child(row)
		var words := UiTheme.label(Errands.words(one), 23)
		words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		words.custom_minimum_size.y = 76.0
		row.add_child(words)
		var done := Errands.done(one)
		var count := UiTheme.label("%d / %d" % [one["have"], one["need"]], 24, UiTheme.GOLD if done else UiTheme.SOFT)
		row.add_child(count)
		var b := UiTheme.button(Lang.t("Odbierz %d") % one["pay"] if done else Lang.t("Zamień"), done)
		b.custom_minimum_size.x = 190.0
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.pressed.connect(press.bind(i))
		row.add_child(b)
		if not done:
			var pay := UiTheme.label(Lang.t("za %d") % one["pay"], 22, UiTheme.GOLD)
			row.add_child(pay)
			row.move_child(pay, 2)


## Takes the pay for a finished one, or changes one that does not suit.
func press(i: int) -> void:
	if Errands.collect(Session.game, i):
		UiSound.play("coins")
	else:
		Errands.change(Session.game, i)
	Session.save()
	_fill()
