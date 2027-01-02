extends Control
## The town on the back of the colossus. The keeper walks between the merchants, the arena and the dock; the heroes of the
## player walk here too. Joins HubSim, HubView and HubHud; the quick buttons at the top lead to the same places.

## Who stands where (see HubSim), where they look, and what their sign says.
const PEOPLE: Array[Array] = [
	[&"fela", Vector2(-9.2, -7.1), -60.0, "Fela", "karty"],
	[&"igielka", Vector2(2.1, -8.3), -105.0, "Mistrz Igiełka", "stroje i płomienie"],
	[&"plotka", Vector2(6.9, -8.9), -75.0, "Ciotka Plotka", "zlecenia"],
]
## Three of the rivals wait by the gate of the arena; who, changes with every visit.
const RIVALS_AT: Array[Vector2] = [Vector2(9.0, -1.3), Vector2(8.4, 3.2), Vector2(9.7, 3.9)]
const ARENA_AT := Vector2(9.6, 1.1)
const DOCK_AT := Vector2(13.4, 14.2)
## Who has moved in from a kingdom, once it has been visited: who, where they look, their sign, what stands in the way on
## their terrace, where their light is (from its middle).
const DISTRICTS: Dictionary[StringName, Array] = {
	Lands.CYNDRA: [&"brasa", Vector2(25.0, 6.5), -130.0, "Brasa", "kuźnia z Cyndry", [Vector3(1.15, -1.75, 0.4), Vector3(2.05, 0.0, 0.4), Vector3(-0.75, -2.25, 0.4)], Vector3(1.1, -0.6, 1.2)],
	Lands.NERETH: [&"nacrea", Vector2(-23.7, 1.5), -75.0, "Nacrea", "muszla z fontanną", [Vector3(-1.15, -1.55, 1.3), Vector3(0.55, 1.55, 0.95), Vector3(2.25, -1.5, 0.3)], Vector3(0.7, 1.7, 1.7)],
}
const BRASA_SAYS: Array[String] = [
	"Mam dwie kuźnie i jedne nogi. Dlatego chodzę szybko.",
	"Kolos pozwolił mi rozpalić piec. Pod warunkiem, że nie będę kuć, gdy śpi.",
	"Te rakiety? Testowe. Ta większa też. Cofnij się o krok. Jeszcze o krok.",
	"Ashorn wpada tu się ogrzać. Ja przy nim też.",
]
const NACREA_SAYS: Array[String] = [
	"Dom na grzbiecie olbrzyma. Kołysze jak łódź, więc śpię tu lepiej niż na lądzie.",
	"Ta fontanna pamięta morze. Czasem robi przypływ i Fela zbiera karty z kałuży.",
	"Patrzę przez lunetę na światła w dole. Bez obaw, w okna nie zaglądam. Zwykle.",
	"Tidara sprawdzała, czy na fontannie da się pływać na desce. Da się. Raz.",
]
const TREE_AT := Vector2(-11.3, -0.9)
## How many heroes walk here besides the team.
const GUESTS := 2

## Where the keeper was before they went away; INF: the game has just begun, so the whole town is shown first.
static var _left_at := Vector2.INF

var sim: HubSim
var view: HubView
var hud := HubHud.new()
var _signs := Control.new()
## For each sign: where it hangs (place and height), the button, and what it does.
var _places: Dictionary[StringName, Array] = {}
var _front := MarginContainer.new()
var _time := UiTheme.label("", 20, UiTheme.SOFT)
var _purse := UiTheme.label("", 26, UiTheme.GOLD)
var _cards: Button
var _act: Button
var _near := &""
var _left_over := 0.0
var _step_wait := 0.0
var _window: WindowPanel
## The colossus is walking to another land: nothing else can be done.
var _way_there := false


func _ready() -> void:
	theme = UiTheme.theme()
	if Session.game.is_empty():  # started from the editor
		Session.start_new("Test")
	sim = HubSim.new(_heroes())
	if _left_at.is_finite():
		sim.at = sim.settle(_left_at)
		sim.before = sim.at
	view = HubView.new(sim, not _left_at.is_finite())
	_left_at = sim.at
	view.over = Lands.here(Session.game)
	view.who = Trade.keeper(Session.game)
	view.coat = Trade.coat_color(Session.game)
	view.flame = Trade.flame_color(Session.game)
	add_child(view)
	hud.sim = sim
	hud.view = view
	add_child(hud)
	Music.play(self)
	_signs.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_signs.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_signs)
	_place_people()
	_build_front()
	resized.connect(_fit)
	_fit()
	_refresh()
	_process(0.0)


## The team, and a few of the others.
func _heroes() -> Array[StringName]:
	var here := Collection.team(Session.game)
	var others: Array[StringName] = []
	for id: String in Session.game["cards"]:
		if Cards.get_card(StringName(id)).type == Cards.Type.HERO and StringName(id) not in here:
			others.append(StringName(id))
	others.shuffle()
	here.append_array(others.slice(0, GUESTS))
	return here


func _build_front() -> void:
	add_child(_front)
	_front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", UiTheme.box(Color(UiTheme.NIGHT, 0.82), UiTheme.LINE, 2, 16, Vector2(18, 6)))
	card.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	card.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_front.add_child(card)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", -2)
	card.add_child(words)
	words.add_child(UiTheme.title(str(Session.game.get("player", "")), 30))
	words.add_child(_purse)
	words.add_child(_time)
	var ways := HBoxContainer.new()
	ways.add_theme_constant_override("separation", 10)
	ways.size_flags_horizontal = Control.SIZE_SHRINK_END
	ways.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_front.add_child(ways)
	_cards = _quick(ways, "", func() -> void: _go(Session.CARDS))
	_quick(ways, Lang.t("Arena"), func() -> void: open(ArenaWindow.new()))
	_quick(ways, Lang.t("Wyprawa"), _set_out, true)
	_quick(ways, "II", pause).custom_minimum_size.x = 64.0
	_act = UiTheme.button("", true)
	_act.focus_mode = Control.FOCUS_NONE
	_act.custom_minimum_size = Vector2(300, 88)
	_act.add_theme_font_size_override("font_size", 28)
	_act.size_flags_horizontal = Control.SIZE_SHRINK_END
	_act.size_flags_vertical = Control.SIZE_SHRINK_END
	_act.visible = false
	_act.pressed.connect(act)
	_front.add_child(_act)


func _quick(where: Container, text: String, action: Callable, gold := false) -> Button:
	var b := UiTheme.button(text, gold)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(action)
	where.add_child(b)
	return b


func _place_people() -> void:
	var windows: Dictionary[StringName, Callable] = {
		&"fela": func() -> void: open(StallWindow.new()),
		&"igielka": func() -> void: open(TailorWindow.new()),
		&"plotka": func() -> void: open(ErrandsWindow.new()),
	}
	for one: Array in PEOPLE:
		_stand(one[0], one[0], one[1], one[2])
		_sign(one[0], one[1], 2.55, Lang.t(one[3]), Lang.t(one[4]), windows[one[0]])
	var here: Array[StringName] = []
	for one: Rivals.Rival in Rivals.open_ones(Session.game):
		here.append(one.id)
	here.shuffle()
	here.resize(mini(3, here.size()))
	if &"trach" in here:  # two people need the widest place
		here.erase(&"trach")
		here.push_front(&"trach")
	for i: int in here.size():
		_stand(&"rywale", here[i], RIVALS_AT[i], -118.0 + 12.0 * i)
	_sign(&"rywale", RIVALS_AT[0], 3.5, Lang.t("Rywale"), Lang.t("gwiazdki: %d / %d") % [Rivals.all_stars(Session.game), Rivals.all().size() * Rivals.STAGES], func() -> void: open(RivalsWindow.new()))
	_sign(&"arena", ARENA_AT + Vector2(0.9, 0.0), 4.4, Lang.t("Arena"), Lang.t("trening"), func() -> void: open(ArenaWindow.new()), ARENA_AT)
	_sign(&"dock", DOCK_AT, 3.4, Lang.t("Pomost"), Lang.t("wyprawa z latarnią"), _set_out)
	_sign(&"tree", TREE_AT, 2.9, Lang.t("Stare drzewo"), Lang.t("Twoje karty"), func() -> void: _go(Session.CARDS))
	for land: Lands.Land in Lands.all():
		if land.element == Elements.Kind.NONE:
			continue
		var i := Lands.terrace(land.id)
		if not Lands.visited(Session.game, land.id):
			sim.add_spot(StringName("terrace_%d" % i), HubSim.TERRACES[i], 2.6)
			continue
		var one := DISTRICTS[land.id]
		view.add_district(land.id, one[6])
		_stand(one[0], one[0], one[1], one[2])
		_sign(one[0], one[1], 2.55, Lang.t(one[3]), Lang.t(one[4]), func() -> void: open(_forge() if land.id == Lands.CYNDRA else _fountain()))
		for off: Vector3 in one[5]:
			sim.add_solid(HubSim.TERRACES[i] + Vector2(off.x, off.y), off.z)


func _stand(spot: StringName, who: StringName, at: Vector2, turn: float) -> void:
	view.stand(spot, Folk.new(who), at, turn)
	sim.add_solid(at)


## A sign that can be tapped from afar; close to it the big button does the same.
func _sign(id: StringName, at: Vector2, up: float, title: String, about: String, action: Callable, spot := Vector2.INF) -> void:
	var plate := UiTheme.button("%s\n%s" % [title, about])
	plate.name = String(id)
	plate.focus_mode = Control.FOCUS_NONE
	plate.add_theme_font_size_override("font_size", 19)
	_paint(plate, false)
	plate.pressed.connect(func() -> void:
		for body: Folk in view.people.get(id, []):
			body.wave()
		action.call())
	_signs.add_child(plate)
	_places[id] = [at, up, plate, title]
	sim.add_spot(id, spot if spot.is_finite() else at)


func _paint(plate: Button, near: bool) -> void:
	for state: String in ["normal", "hover", "pressed"]:
		plate.add_theme_stylebox_override(state, UiTheme.box(Color(UiTheme.NIGHT, 0.82), UiTheme.GOLD if near or state != "normal" else UiTheme.LINE, 3 if near else 2, 12, Vector2(12, 2)))


func _process(delta: float) -> void:
	_time.text = SavesWindow.play_time(float(Session.game.get("seconds", 0.0)))
	delta = minf(delta, 0.1)
	sim.move = Vector2.ZERO if _window or _way_there else _way()
	if sim.move != Vector2.ZERO:
		view.skip_flight()
	_left_over += delta
	while _left_over >= HubSim.STEP:
		_left_over -= HubSim.STEP
		sim.step()
	_left_at = sim.at
	view.show_state(delta, clampf(_left_over / HubSim.STEP, 0.0, 1.0))
	_step_wait -= delta
	if sim.at != sim.before and _step_wait <= 0.0:
		_step_wait = 0.34
		UiSound.play("step", -6.0)
	_signs.visible = _window == null and view.landed() and not _way_there
	_front.visible = _signs.visible
	_show_near()
	var taken: Array[Rect2] = []
	for id: StringName in _places:
		var plate := _places[id][2] as Button
		var at := view.on_screen(_places[id][0], _places[id][1])
		var box := Rect2(at - Vector2(plate.size.x * 0.5, plate.size.y), plate.size)
		if view.on_screen(_places[id][0], 0.0).y > box.size.y + 90.0:  # somebody at the top of the screen: their sign stays under the buttons
			box.position.y = maxf(box.position.y, _cards.get_global_rect().end.y + 8.0)
		plate.position = box.position
		plate.visible = Rect2(Vector2.ZERO, size).encloses(box) and not _covered(box) and not taken.any(box.intersects)
		if plate.visible:
			taken.append(box)


## The buttons at the top go first.
func _covered(box: Rect2) -> bool:
	for node: Node in _front.get_children():
		var one := node as Control
		if one.visible and one.get_global_rect().intersects(box):
			return true
	return false


func _way() -> Vector2:
	var way := hud.move
	if get_window().has_focus() or Settings.is_phone():
		for key: Array in [[KEY_W, Vector2.UP], [KEY_S, Vector2.DOWN], [KEY_A, Vector2.LEFT], [KEY_D, Vector2.RIGHT],
				[KEY_UP, Vector2.UP], [KEY_DOWN, Vector2.DOWN], [KEY_LEFT, Vector2.LEFT], [KEY_RIGHT, Vector2.RIGHT]]:
			if Input.is_physical_key_pressed(key[0]):
				way += key[1]
	return way.limit_length(1.0)


func _show_near() -> void:
	var near := sim.near() if view.landed() else &""
	if near != _near:
		for id: StringName in [_near, near]:
			if _places.has(id):
				_paint(_places[id][2], id == near)
		_near = near
		_act.visible = near != &""
		_act.text = _act_words(near)
	var walker := _walker(near)
	view.mark(walker.at if walker else _places[near][0] if _places.has(near) else Vector2.ZERO, walker != null or near in [&"fela", &"igielka", &"plotka", &"rywale", &"brasa", &"nacrea"])


func _act_words(id: StringName) -> String:
	match id:
		&"": return ""
		&"dock": return Lang.t("Wyrusz z latarnią")
		&"tree": return Lang.t("Przejrzyj karty")
		&"arena": return Lang.t("Wejdź na arenę")
		&"rywale": return Lang.t("Wyzwij rywali")
	if String(id).begins_with("terrace"):
		return Lang.t("Obejrzyj taras")
	return Lang.t("Zagadaj: %s") % (Heroes.get_hero(id).title if _walker(id) else String(_places[id][3]))


func _walker(id: StringName) -> HubSim.Walker:
	for one: HubSim.Walker in sim.walkers:
		if one.id == id:
			return one
	return null


## The big button: does what can be done here.
func act() -> void:
	var walker := _walker(_near)
	if walker:
		walker.rest = maxf(walker.rest, 5.0)
		view.walkers[walker.id].strike(0.6, 0.0)
		hud.speak(walker, Talk.next(walker.id))
	elif _places.has(_near):
		(_places[_near][2] as Button).pressed.emit()
	elif String(_near).begins_with("terrace"):
		open(_terrace(int(String(_near).trim_prefix("terrace_"))))


func _forge() -> WindowPanel:
	var found := Lands.secrets(Session.game, Lands.CYNDRA).size()
	return _district(Lang.t("Kuźnia Brasy"), BRASA_SAYS, Lang.t("Stare paleniska Cyndry: %d / 3") % found if found < 3 else Lang.t("Wszystkie trzy paleniska płoną. Żar Cyndry jest Twój, znajdziesz go u Igiełki."),
			Lang.t("Puść fajerwerki!"), view.fireworks)


func _fountain() -> WindowPanel:
	var found := Lands.secrets(Session.game, Lands.NERETH).size()
	return _district(Lang.t("Fontanna Nacrei"), NACREA_SAYS, Lang.t("Stare perły Nereth: %d / 3") % found if found < 3 else Lang.t("Wszystkie trzy perły świecą. Perła Nereth jest Twoja, znajdziesz ją u Igiełki."),
			Lang.t("Uruchom fontannę!"), view.fountain)


## A word from somebody who has moved in, how the secrets of their kingdom are doing, and something to play with.
func _district(title: String, says: Array[String], about: String, play: String, action: Callable) -> WindowPanel:
	var window := WindowPanel.new(title, 640.0)
	var words := UiTheme.label("„%s”" % Lang.t(says.pick_random()), 24)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	window.body.add_child(words)
	window.body.add_child(UiTheme.label(about, 20, UiTheme.SOFT))
	var toy := UiTheme.button(play, true)
	toy.pressed.connect(func() -> void:
		window.close()
		action.call())
	window.body.add_child(toy)
	window.add_back()
	return window


func _terrace(i: int) -> WindowPanel:
	var kind := (Elements.Kind.FIRE + i) as Elements.Kind
	var window := WindowPanel.new(Lang.t("Pusty taras: %s") % Elements.title(kind), 620.0)
	var words := UiTheme.label(Lang.t("Kolos czeka, aż odkryjesz krainę tego żywiołu. Wtedy jej mieszkańcy zbudują tu swoją dzielnicę."), 24)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	window.body.add_child(words)
	window.add_back()
	return window


func _refresh() -> void:
	_purse.text = Lang.t("Iskierki: %d") % Trade.sparks(Session.game)
	_cards.text = Lang.t("Karty  %d / %d") % [Session.game.get("cards", []).size(), Cards.all().size()]
	var done := Errands.done_count(Session.game)
	var plate := _places[&"plotka"][2] as Button
	plate.text = Lang.t("Ciotka Plotka\n%s") % (Lang.t("nagroda czeka!") if done else Lang.t("zlecenia"))
	for state: String in ["font_color", "font_hover_color"]:
		plate.add_theme_color_override(state, UiTheme.GOLD if done else UiTheme.TEXT)
	if Trade.keeper(Session.game) != view.who or Trade.coat_color(Session.game) != view.coat or Trade.flame_color(Session.game) != view.flame:
		view.dress(Trade.keeper(Session.game), Trade.coat_color(Session.game), Trade.flame_color(Session.game))


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	var sides: Array[String] = ["left", "top", "right", "bottom"]
	for i: int in 4:
		_front.add_theme_constant_override("margin_" + sides[i], roundi(free[i]))


## The player says where the colossus should go; the first trip always leads to the valley.
func _set_out() -> void:
	if not Lands.open(Session.game):
		_travel(Lands.VALLEY)
		return
	var map := MapWindow.new()
	map.picked.connect(_travel)
	open(map)


func _travel(land: StringName) -> void:
	Expedition.current = null
	var far := land != Lands.here(Session.game)
	Session.game["land"] = String(land)
	if not far:
		_go(Session.LAND)
		return
	# a few heavy steps in the dark, and it is there
	_way_there = true
	if _window:
		_window.close()
	var night := ColorRect.new()
	night.color = Color("#0d0a1c", 0.0)
	night.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(night)
	var words := UiTheme.title(Lang.t("Kolos rusza: %s") % Lands.get_land(land).title, 46)
	words.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	words.modulate.a = 0.0
	night.add_child(words)
	var tween := create_tween()
	tween.tween_property(night, "color:a", 1.0, 0.5)
	tween.parallel().tween_property(words, "modulate:a", 1.0, 0.5)
	for i: int in 3:
		tween.tween_callback(func() -> void:
			UiSound.play("huge", -8.0, 0.55)
			Settings.buzz(40))
		tween.tween_interval(0.45)
	tween.tween_callback(_go.bind(Session.LAND))


func _go(scene: String) -> void:
	get_tree().change_scene_to_file(scene)


func pause() -> void:
	var window := WindowPanel.new(Lang.t("Przerwa"), 460.0)
	var note := UiTheme.label("", 22, UiTheme.SOFT)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.visible = false
	for entry: Array in [
			[Lang.t("Zapisz"), func() -> void:
				note.visible = true
				note.text = Lang.t("Zapisane!") if Session.save() else Lang.t("Zapis się nie udał")],
			[Lang.t("Ustawienia"), func() -> void:
				window.close()
				open(SettingsWindow.new())],
			[Lang.t("Do menu"), func() -> void:
				_left_at = Vector2.INF
				if not Session.leave():
					note.visible = true
					note.text = Lang.t("Zapis się nie udał")]]:
		var b := UiTheme.button(entry[0])
		b.pressed.connect(entry[1])
		window.body.add_child(b)
	window.body.add_child(note)
	window.add_back(Lang.t("Wracam na targ"))
	open(window)


func open(window: WindowPanel) -> void:
	_window = window
	hud.release_all()
	hud.active = false
	_front.visible = false
	_signs.visible = false
	_window.closed.connect(func() -> void:
		if _window == window:
			_window = null
			hud.active = true
			_front.visible = true
			_signs.visible = true
		_refresh())
	add_child(_window)


func _input(event: InputEvent) -> void:
	if _way_there:
		get_viewport().set_input_as_handled()
		return
	if _window:
		return
	if event is InputEventScreenTouch and (event as InputEventScreenTouch).pressed:
		var touch := event as InputEventScreenTouch
		view.skip_flight()
		for b: Node in find_children("*", "Button", true, false):
			if (b as Button).is_visible_in_tree() and (b as Button).get_global_rect().has_point(touch.position):
				if touch.index > 0:  # only the first finger is a mouse for buttons; the thumb on the joystick may be first
					get_viewport().set_input_as_handled()
					(b as Button).pressed.emit()
				return
	if hud.finger(event):
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_back()
	elif _window == null and event is InputEventMouseButton and event.is_pressed() and event.device != InputEvent.DEVICE_ID_EMULATION:
		hud.touch = false
		view.skip_flight()
	elif _window == null and event is InputEventKey and event.is_pressed() and not event.is_echo():
		hud.touch = false
		view.skip_flight()
		if (event as InputEventKey).physical_keycode in [KEY_E, KEY_SPACE, KEY_ENTER]:
			act()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_back()


func _back() -> void:
	if _way_there:
		return
	if _window:
		_window.close()
	else:
		pause()
