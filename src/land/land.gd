extends Control
## An expedition on the screen: joins LandSim, LandView, LandHud and the player. The trip lives in
## Expedition.current, so it goes on after a duel in another scene.

const Battle := preload("res://src/battle/battle.gd")

var trip: Expedition
var sim: LandSim
var view: LandView
var hud := LandHud.new()
var _left_over := 0.0
var _mouse_light := false
var _mouse_seen := false
var _pause_button: Button
var _home_button: Button
var _window: WindowPanel
var _prizes: Array[Dictionary] = []
var _prize: Control
var _step_wait := 0.0
var _farewell := false


func _ready() -> void:
	theme = UiTheme.theme()
	if Session.game.is_empty():  # started from the editor
		Session.start_new("Test")
	if Expedition.current == null:
		Expedition.current = Expedition.new(Session.game)
	trip = Expedition.current
	sim = trip.sim
	sim.move = Vector2.ZERO
	sim.light(false)
	view = CyndraView.new(sim) if sim is CyndraSim else NerethView.new(sim) if sim is NerethSim else LandView.new(sim)
	view.who = Trade.keeper(Session.game)
	view.coat = Trade.coat_color(Session.game)
	view.flame = Trade.flame_color(Session.game)
	add_child(view)
	hud.sim = sim
	hud.view = view
	hud.bait.connect(_bait)
	hud.quiet_changed.connect(func() -> void: sim.quiet = not sim.quiet)
	add_child(hud)
	_pause_button = UiTheme.button("II")
	_pause_button.focus_mode = Control.FOCUS_NONE
	_pause_button.custom_minimum_size = Vector2(60, 60)
	_pause_button.pressed.connect(pause)
	add_child(_pause_button)
	_home_button = UiTheme.button(Lang.t("Wejdź po drabinie"), true)
	_home_button.focus_mode = Control.FOCUS_NONE
	_home_button.custom_minimum_size.x = 320.0
	_home_button.visible = false
	_home_button.pressed.connect(ask_home)
	add_child(_home_button)
	resized.connect(_fit)
	_fit()
	Music.play(self, Music.CYNDRA if sim is CyndraSim else Music.NERETH if sim is NerethSim else Music.VALLEY)
	if not trip.begun:
		trip.begun = true
		if sim is KingdomSim:
			_welcome_to_kingdom(Lands.here(Session.game))
		elif int(Session.game.get("trips", 0)) == 0:
			_welcome()
		elif trip.stranger:
			hud.say(Lang.t({&"velmo": "Ktoś się tu skrada…", &"fulmi": "Ktoś tu pędzi jak burza!", &"kettlo": "Z głębi doliny słychać gwizd czajnika…",
				&"umbrelle": "Ktoś spaceruje z parasolem. Cienie są dwa…", &"basalda": "Ziemia drży od ciężkich kroków. Pachnie lawą…",
				&"rimvald": "Staw zamarzł w jednej chwili. Ktoś chodzi po lodzie…", &"glimra": "Coś błyska między drzewami. Ktoś rozstawił kryształy…",
				&"tarkana": "Ktoś śmieje się na całą dolinę i woła: kto następny?", &"sirrok": "Piasek szeleści, choć nie ma wiatru…", &"ossandra": "Słychać walca i cichy stukot kości…",
				&"benthra": "Ze stawu dobiega śpiew. Woda drży od każdej nuty…", &"aurelin": "Nad drzewami wisi zorza. Ktoś właśnie ją maluje…", &"morvane": "Robi się ciemniej. Coś na Ciebie patrzy…",
				&"mirello": "Między drzewami słychać brawa. Ktoś bije je sam sobie…", &"carmesine": "Księżyc zrobił się czerwony. Ktoś nakrywa do kolacji…", &"tidara": "Plusk! Śmiech! Ktoś pływa między drzewami…"}[trip.stranger]), 5.0)


func _fit() -> void:
	var free := UiTheme.safe_margins(get_viewport())
	_pause_button.position = Vector2(free.x, free.y)
	_home_button.position = Vector2((size.x - 320.0) * 0.5, size.y - free.w - (190.0 if not hud.touch else 90.0))


func _process(delta: float) -> void:
	if _window:
		return
	delta = minf(delta, 0.1)
	_steer()
	if view is KingdomView:
		hud.active = not (view as KingdomView).flying()
		_pause_button.visible = hud.active
	_left_over += delta
	while _left_over >= LandSim.STEP and _window == null:
		_left_over -= LandSim.STEP
		sim.step()
		_news()
	view.show_state(delta, clampf(_left_over / LandSim.STEP, 0.0, 1.0))
	_step_wait -= delta
	if sim.noise > 2.0 and _step_wait <= 0.0:
		_step_wait = 0.34
		UiSound.play("step")
	_home_button.visible = sim.at.distance_to(sim.ladder) < 4.5 and (sim.time > 6.0 or not trip.caught.is_empty())
	_show_prize()
	if not _farewell and _prize == null and _prizes.is_empty() and trip.empty():
		_farewell = true
		ask_home()


func _steer() -> void:
	var way := hud.move
	if get_window().has_focus() or Settings.is_phone():
		for key: Array in [[KEY_W, Vector2.UP], [KEY_S, Vector2.DOWN], [KEY_A, Vector2.LEFT], [KEY_D, Vector2.RIGHT],
				[KEY_UP, Vector2.UP], [KEY_DOWN, Vector2.DOWN], [KEY_LEFT, Vector2.LEFT], [KEY_RIGHT, Vector2.RIGHT]]:
			if Input.is_physical_key_pressed(key[0]):
				way += key[1]
	sim.move = way.limit_length(1.0)
	var shine := hud.shining or _mouse_light
	if shine and not sim.light_on and not sim.spent:
		UiSound.play("light")
	sim.light(shine)
	sim.aim = hud.aim if not _mouse_light else view.ground_at(get_viewport().get_mouse_position()) - sim.at


func _news() -> void:
	for event: Dictionary in sim.take_events():
		view.handle(event)
		match event["what"]:
			"scanned":
				_prizes.append(trip.catch_card(Session.game, event["card"]))
				Session.save()
				UiSound.play("caught")
				Settings.buzz(80)
			"alarm": UiSound.play("alarm")
			"giggle": UiSound.play("alarm")
			"stomp": UiSound.play("burst")
			"snort": UiSound.play("hurt_rootusk")
			"boiled_over":
				UiSound.play("lava_splash")
				Settings.buzz(60)
				hud.say(Lang.t("Wykipiało! Spróbuj jeszcze raz, delikatniej."))
			"ice_cracks": UiSound.play("ice_crack")
			"ice_broke":
				UiSound.play("ice_shatter")
				Settings.buzz(60)
				hud.say(Lang.t("Kra pękła! Świeć krócej i idź cicho."))
			"burrow": UiSound.play("sand_dive", -3.0)
			"surface": UiSound.play("sand_burst", -3.0)
			"swings": UiSound.play("hurt_tarkana", -4.0)
			"parried":
				UiSound.play("sun_fist", -2.0, 0.9 + 0.15 * event["count"])
				Settings.buzz(40)
				if event["count"] < LandSim.SPARS:
					hud.say(Lang.t("Prosto w oczy! %d z %d.") % [event["count"], LandSim.SPARS])
			"punched":
				UiSound.play("heavy_1")
				Settings.buzz(60)
				hud.say(Lang.t("Za wcześnie! Zgaś latarnię i błyśnij tuż przed ciosem.") if event["early"] else Lang.t("Auć! Błyśnij latarnią tuż przed ciosem."))
			"step_made": UiSound.play("crystal_split", -6.0, 0.7 + 0.08 * event["count"])
			"step_missed":
				UiSound.play("bone_chain", -8.0)
				hud.say(Lang.t("Zgubiony krok! Zaraz zacznie od nowa."))
			"sings": UiSound.play("high_note", -7.0, lerpf(1.7, 1.0, inverse_lerp(LandSim.NOTE_LONG.x, LandSim.NOTE_LONG.y, event["long"])))
			"in_tune":
				UiSound.play("note_burst", -5.0, 0.85 + 0.12 * event["count"])
				Settings.buzz(30)
				if event["count"] < LandSim.NOTES:
					hud.say(Lang.t("Czysto! %d z %d.") % [event["count"], LandSim.NOTES])
			"false_note":
				UiSound.play("deflect", -4.0, 0.7)
				hud.say(Lang.t("Nikt nie odpowiedział. Diwa nie lubi ciszy.") if not event["sung"] else Lang.t("Za długo! Zgaś latarnię, gdy krąg się wypełni.") if event["off"] > 0.0 else Lang.t("Za krótko! Trzymaj światło, aż krąg się wypełni."))
			"dipped": UiSound.play("brush_stroke", -3.0)
			"painted": UiSound.play("aurora_burst", -7.0, 1.1)
			"bows": UiSound.play("role_taken", -3.0)
			"change": UiSound.play("dodge", -3.0, 1.1)
			"unmasked":
				UiSound.play("mirrors_rise", -5.0, 1.1)
				Settings.buzz(40)
				if event["count"] < LandSim.SHOWS:
					hud.say(Lang.t("To on! %d z %d. Teraz szybciej!") % [event["count"], LandSim.SHOWS])
			"only_glass":
				UiSound.play("mirror_breaks", -3.0)
				hud.say(Lang.t("Tylko szkło! Nie spuszczaj prawdziwego z oka."))
			"bitten":
				UiSound.play("ruby_bats", -4.0, 1.2)
				Settings.buzz(40)
				hud.say(Lang.t("Nietoperze pilnują stołu! Wejdź w lukę między nimi."))
			"too_bright":
				UiSound.play("hurt_carmesine")
				hud.say(Lang.t("Za jasno! Do niej idzie się bez światła."))
			"course":
				UiSound.play("ruby_taken")
				hud.say(Lang.t("Danie %d z 3. Deser podadzą przy innym stole!") % event["count"])
			"sits_down": UiSound.play("ruby_bats", -6.0)
			"ready": UiSound.play("tidara_jumps", -2.0)
			"race":
				UiSound.play("wave_ride")
				hud.say(Lang.t("Za nią! Trzymaj się jej fali!"))
			"on_wave": UiSound.play("wave_ride", -7.0, 1.2)
			"race_lost":
				UiSound.play("hit_water")
				hud.say(Lang.t("Uciekła Ci! Podejdź, a chętnie zacznie od nowa."))
			"into_smoke": UiSound.play("dream_claws", -5.0)
			"eyes": UiSound.play("night_eyes", -2.0)
			"scares":
				UiSound.play("nightmare")
				Settings.buzz(70)
				hud.say(Lang.t("Dopadł Cię! Szukaj oczu w ciemności i świeć, zanim podejdzie."))
			"prism_turns": UiSound.play("step")
			"prism_points": UiSound.play("crystal_split", -3.0, 1.15 if event["her"] else 0.95)
			"huff": UiSound.play("stolen")
			"crash":
				UiSound.play("slam")
				Settings.buzz(60)
				hud.say(Lang.t("Bach! Teraz świeć!"))
			"rammed":
				UiSound.play("heavy_1")
				Settings.buzz(60)
				hud.say(Lang.t("Auć! Odskakuj w bok!"))
			"parcel":
				UiSound.play("coins")
				hud.say(Lang.t("Paczka Fulmiego! Masz już: %d") % event["count"] if event["count"] < LandSim.PARCELS else Lang.t("Wszystkie paczki! Fulmi już biegnie."))
			"late":
				UiSound.play("tap")
				hud.say(Lang.t("Za późno, paczki rozbiegły się po dolinie."))
			"track":
				Strangers.found_track(Session.game)
				Session.save()
				UiSound.play("steam")
				hud.say(Lang.t("Gorący ślad! Masz już %d z %d.") % [Strangers.tracks(Session.game), Strangers.tracks_needed(Session.game)], 4.0)
			"red_handed":
				UiSound.play("caught")
				Settings.buzz(40)
				hud.say(Lang.t("Mam Cię! Świeć dalej!"))
			"robbed":
				UiSound.play("stolen")
				hud.say(Lang.t("Velmo zwędził Ci przynętę!") if event["what_of"] == "bait" else Lang.t("Velmo zwędził Ci trochę światła!"))
			"lamp": UiSound.play("shield")
			"bells": UiSound.play("bell", -7.0, 0.85)
			"cools": UiSound.play("lava_cools", -8.0)
			"flows": UiSound.play("boil", -10.0, 0.8)
			"rung":
				UiSound.play("bell")
				Settings.buzz(40)
			"burned":
				UiSound.play("lava_splash")
				Settings.buzz(80)
				hud.say(Lang.t("Lawa Cię wyrzuciła! Gdy biją dzwony, zejdź z płyt."))
			"vent": UiSound.play("steam", -2.0)
			"landed": UiSound.play("slam", -12.0)
			"warns":
				UiSound.play("conch", -6.0, 0.8)
				if (sim as NerethSim).bed(sim.at) < NerethSim.HIGH_SEA - 0.1 and (sim as NerethSim).pier_at(sim.at) < 0:
					hud.say(Lang.t("Muszle szumią: woda wraca! Na brzeg!"))
			"rises": UiSound.play("surf", -6.0)
			"falls": UiSound.play("surf", -10.0, 0.8)
			"conch":
				UiSound.play("conch")
				Settings.buzz(40)
				hud.say(Lang.t("Morze rusza do brzegu!") if event["rises"] else Lang.t("Morze odchodzi!"))
			"boards": UiSound.play("step", 4.0, 0.7)
			"sails": UiSound.play("surf", -12.0, 1.4)
			"swept":
				UiSound.play("surf", 0.0, 1.2)
				Settings.buzz(80)
				hud.say(Lang.t("Fala odniosła Cię na brzeg! Gdy szumią muszle, uciekaj z dna."))
			"kindled":
				var last := Lands.kindle(Session.game, Lands.here(Session.game), event["which"])
				Session.save()
				trip.earned += Lands.SECRET
				UiSound.play("rise")
				Settings.buzz(80)
				var found := Lands.secrets(Session.game, Lands.here(Session.game)).size()
				if sim is NerethSim:
					hud.say(Lang.t("Wszystkie stare perły świecą! Nowy płomień latarni czeka u Mistrza Igiełki.") if last else Lang.t("Stara perła znów świeci! %d z 3, a w kieszeni nowe iskierki.") % found, 5.0)
				else:
					hud.say(Lang.t("Wszystkie paleniska płoną! Nowy płomień latarni czeka u Mistrza Igiełki.") if last else Lang.t("Palenisko znów płonie! %d z 3, a w kieszeni nowe iskierki.") % found, 5.0)
			"dark": UiSound.play("tap")
			"bait": UiSound.play("throw")
			"eats": UiSound.play("tap")
			"challenge":
				if sim.creatures[event["who"]].card == &"kettlo":
					_boss()
				else:
					_challenge()


func _bait() -> void:
	sim.throw_bait(view.ground_at(get_viewport().get_mouse_position()) - sim.at if not hud.touch and _mouse_seen else Vector2.ZERO)


## Shows caught cards one after another; the land does not wait.
func _show_prize() -> void:
	if _prize or _prizes.is_empty():
		return
	var result: Dictionary = _prizes.pop_front()
	_prize = Prize.new(result)
	_prize.tree_exited.connect(func() -> void: _prize = null)
	add_child(_prize)


func _welcome() -> void:
	var window := _open(Lang.t("Dolina Szeptów"), 860.0)
	for words: String in [Lang.t("Świeć latarnią na istotę, aż złoty pierścień się zapełni. Wtedy jej karta jest Twoja."),
			Lang.t("Każda istota wymaga innego podejścia. Podpowiedź zobaczysz u góry, gdy podejdziesz bliżej."),
			Lang.t("Jasny krąg wokół Ciebie to hałas. Przycisk „Cicho” go zmniejsza."),
			Lang.t("Latarnia jest magiczna: gdy odpoczywa, jej światło wraca, im dłużej, tym szybciej. Stare latarnie w dolinie ładują ją od razu."),
			Lang.t("Strzałki przy krawędzi ekranu wskazują echa. Na targ wraca się po drabinie przy stopie olbrzyma.")]:
		var line := UiTheme.label(words, 23)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		window.body.add_child(line)
	window.add_back(Lang.t("Ruszam!")).theme_type_variation = "Gold"


## A few words about a kingdom: the title, what to know, and what is said on later visits.
func _about(land: StringName) -> Array:
	match land:
		Lands.NERETH: return [Lang.t("Nereth, królestwo wody"), [Lang.t("Morze przychodzi i odchodzi. Gdy jest odpływ, przejdziesz po dnie z wyspy na wyspę, a pod wodą czeka sporo do znalezienia."),
			Lang.t("Przy wysokiej wodzie pływają łodzie bez załogi. Stań na końcu pomostu, a same Cię zabiorą."),
			Lang.t("Wielkie muszle zaszumią, zanim woda wróci. Kto zostanie na dnie, tego fala odniesie na brzeg i zabierze mu trochę światła."),
			Lang.t("Nie chcesz czekać? Oświetl latarnią wielką muszlę, a morze zawróci. O resztę pytaj Nacreę przy latarni morskiej.")],
			Lang.t("Morze oddycha. Zerknij na zegar z falą w rogu.")]
	return [Lang.t("Cyndra, królestwo ognia"), [Lang.t("Lawa oddycha. Gdy płynie, nikt przez nią nie przejdzie. Gdy stygnie, na brodach pojawiają się płyty i możesz przebiec."),
			Lang.t("Dzwony ostrzegają, że zaraz znów popłynie. Kto zostanie na płytach, tego lawa wyrzuci na brzeg i zabierze mu trochę światła."),
			Lang.t("Nie chcesz czekać? Oświetl latarnią dzwon, a lawa ostygnie od razu. Są też kamienne mosty i otwory z gorącą parą."),
			Lang.t("W kuźni na środku mieszka Brasa. Zagląda tu głównie ogień: Ignik, Ashorn i ich gorący znajomi.")],
			Lang.t("Lawa oddycha. Biegnij, gdy ciemnieje.")]


## The first time there are words; later only a short look from above.
func _welcome_to_kingdom(land: StringName) -> void:
	var first := not Lands.visited(Session.game, land)
	Lands.visit(Session.game, land)
	Session.save()
	var from_above := view as KingdomView
	from_above.fly_in()
	var about := _about(land)
	if not first:
		hud.say(about[2] if trip.stranger == &"" else Lang.t("Gdzieś w oddali gwiżdże czajnik…"), 5.0)
		return
	while from_above.flying():
		await get_tree().process_frame
		if not is_inside_tree():
			return
	if _window:
		return
	var window := _open(about[0], 860.0)
	for words: String in about[1]:
		var line := UiTheme.label(words, 23)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		window.body.add_child(line)
	window.add_back(Lang.t("Ruszam!")).theme_type_variation = "Gold"


func _challenge() -> void:
	var window := _open(Lang.t("Ashorn zagradza drogę"), 760.0)
	window.body.add_child(UiTheme.label(Lang.t("„Światło to za mało. Pokaż, kim potrafisz się stać.”"), 23, UiTheme.SOFT))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	window.body.add_child(row)
	var picked: Array[StringName] = []
	var views: Array[CardView] = []
	var go := UiTheme.button(Lang.t("Wybierz bohatera"), true)
	go.disabled = true
	for id: StringName in Collection.team(Session.game):
		var one := CardView.new(Cards.get_card(id), 220.0)
		one.level = Collection.level(Session.game, id)
		views.append(one)
		row.add_child(one)
		one.pressed.connect(func() -> void:
			picked.assign([id])
			for other: CardView in views:
				other.chosen = other == one
			go.disabled = false
			go.text = Lang.t("Walczy %s!") % Heroes.get_hero(id).title)
	go.pressed.connect(func() -> void: duel(picked[0]))
	window.body.add_child(go)
	window.body.add_child(UiTheme.label(Lang.t("Jeśli przegrasz, Ashorn odejdzie do następnej wyprawy."), 20, UiTheme.SOFT))
	window.add_back(Lang.t("Może później"))


func _boss() -> void:
	var window := _open(Lang.t("Kettlo kipi"), 760.0)
	var words := UiTheme.label(Lang.t("„Echo? Pfff! Dawaj całą trójkę, bo jeden mi na herbatę nie starczy.”"), 23, UiTheme.SOFT)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	window.body.add_child(words)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	window.body.add_child(row)
	for id: StringName in Collection.team(Session.game):
		var one := CardView.new(Cards.get_card(id), 220.0)
		one.level = Collection.level(Session.game, id)
		one.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(one)
	var rules := UiTheme.label(Lang.t("Walczą po kolei, od lewej. Kto padnie, ten odpoczywa, ale rany Kettlo zostają. Jeśli wygra z całą drużyną, ucieknie i trzeba będzie znaleźć jeszcze %d ślady.") % Strangers.TRACKS_LOST, 20, UiTheme.SOFT)
	rules.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	window.body.add_child(rules)
	var go := UiTheme.button(Lang.t("Do walki!"), true)
	go.pressed.connect(fight_boss)
	window.body.add_child(go)
	window.add_back(Lang.t("Może później"))


func fight_boss() -> void:
	trip.boss = Strangers.Boss.new()
	trip.boss.team = Collection.team(Session.game)
	duel(trip.boss.team[0])
	Battle.theirs = Strangers.boss(Collection.level(Session.game, &"kettlo"))
	Battle.arena = &"plac"
	Battle.level = BattleAi.Level.HARD
	trip.boss.health = Battle.theirs.health


func duel(hero: StringName) -> void:
	DuelMatch.current = null
	Battle.places = Vector2i(-1, -1)
	Battle.for_trip = true
	Battle.mine = Collection.hero(Session.game, hero)
	Battle.theirs = Heroes.get_hero(&"zgliszcz")
	Battle.arena = &"dziupla"
	Battle.level = BattleAi.Level.NORMAL
	get_tree().change_scene_to_file(Session.BATTLE)


func pause() -> void:
	if _window:
		return
	var window := _open(Lang.t("Pauza"), 520.0)
	window.add_back(Lang.t("Szukam dalej")).theme_type_variation = "Gold"
	var b := UiTheme.button(Lang.t("Wracam na targ"))
	b.pressed.connect(go_home)
	window.body.add_child(b)


func ask_home() -> void:
	if _window:
		return
	var window := _open(Lang.t("Koniec wyprawy?"), 640.0)
	if trip.caught.is_empty():
		window.body.add_child(UiTheme.label(Lang.t("Tym razem nic. Echa jeszcze się z Ciebie śmieją."), 23, UiTheme.SOFT))
	for result: Dictionary in trip.caught:
		window.body.add_child(UiTheme.label("%s: %s" % [Cards.get_card(result["id"]).title, Prize.words(result)], 24))
	if trip.earned:
		window.body.add_child(UiTheme.label(Lang.t("Zarobione iskierki: %d") % trip.earned, 24, UiTheme.GOLD))
	var b := UiTheme.button(Lang.t("Wracam na targ"), true)
	b.pressed.connect(go_home)
	window.body.add_child(b)
	window.add_back(Lang.t("Jeszcze zostaję"))


func go_home() -> void:
	Expedition.current = null
	if not trip.caught.is_empty():
		Trade.restock(Session.game)
	Strangers.trip_over(Session.game, trip.stranger, not trip.caught.is_empty())
	Session.game["trips"] = int(Session.game.get("trips", 0)) + 1
	Session.save()
	get_tree().change_scene_to_file(Session.MARKET)


func _open(title_text: String, width: float) -> WindowPanel:
	hud.release_all()
	_mouse_light = false
	sim.light(false)
	hud.active = false
	_pause_button.visible = false
	_home_button.visible = false
	_window = WindowPanel.new(title_text, width)
	_window.closed.connect(func() -> void:
		_window = null
		hud.active = true
		_pause_button.visible = true)
	add_child(_window)
	return _window


func _input(event: InputEvent) -> void:
	if _window:
		return
	if view is KingdomView and event.is_pressed() and (event is InputEventScreenTouch or event is InputEventKey or event is InputEventMouseButton):
		(view as KingdomView).skip_flight()
	if event is InputEventScreenTouch and (event as InputEventScreenTouch).pressed:
		for b: Button in [_pause_button, _home_button]:
			if b.visible and b.get_global_rect().grow(8).has_point((event as InputEventScreenTouch).position):
				return
	if hud.finger(event):
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_back()
		return
	if _window or event.device == InputEvent.DEVICE_ID_EMULATION:
		return
	if event is InputEventMouseMotion:
		_mouse_seen = true
	elif event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		_mouse_seen = true
		hud.touch = false
		_mouse_light = event.is_pressed()
	elif event is InputEventKey and not event.is_echo():
		match (event as InputEventKey).physical_keycode:
			KEY_SHIFT: sim.quiet = event.is_pressed()
			KEY_E when event.is_pressed(): _bait()


func _back() -> void:
	if _window:
		_window.close()
	else:
		pause()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED or (what == NOTIFICATION_WM_WINDOW_FOCUS_OUT and not OS.has_feature("editor")):
		if is_node_ready() and view:
			pause()
