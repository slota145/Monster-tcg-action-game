extends "res://tests/test_base.gd"
## The rules of an expedition: the wrong way fails, the right way works for every creature; scans, levels and wisps.

const S := LandSim.STEP
const Casual := preload("res://tests/casual_keeper.gd")
const Fighter := preload("res://tests/casual_player.gd")


func run() -> void:
	_land()
	_keeper()
	_creatures()
	_growth()
	_trips()
	_people()
	_strangers()
	_boss()


func _alone(id: StringName) -> LandSim:
	return LandSim.new([id], [], 3)


## Runs the land; `each` steers the keeper before every step. Stops when the creature is caught.
func _go(sim: LandSim, seconds: float, each := Callable()) -> bool:
	for i: int in roundi(seconds / S):
		if each.is_valid():
			each.call()
		sim.step()
		if sim.creatures[0].mood == LandSim.Mood.SCANNED:
			return true
	return false


func _place(sim: LandSim, off: Vector2) -> void:
	sim.at = sim.creatures[0].at + off
	sim.before = sim.at
	sim.beam = -off.normalized()


func _heard(sim: LandSim, what: String) -> bool:
	return sim.events.any(func(e: Dictionary) -> bool: return e["what"] == what)


func _land() -> void:
	var sim := _alone(&"iskrak")
	check(sim.trees.size() >= 40, "the land has %d trees" % sim.trees.size())
	var grid := AStarGrid2D.new()
	grid.region = Rect2i(-33, -21, 67, 43)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	grid.update()
	for x: int in range(-33, 34):
		for y: int in range(-21, 22):
			grid.set_point_solid(Vector2i(x, y), sim.keep_in(Vector2(x, y), LandSim.BODY, false) != Vector2(x, y))
	var fine := true
	var goals: Array[Vector2] = LandSim.PLACES.values()
	for lamp: Vector3 in sim.lamps:
		goals.append(Vector2(lamp.x, lamp.y))
	for goal: Vector2 in goals:
		fine = fine and not grid.get_id_path(Vector2i(0, 3), Vector2i(goal)).is_empty()
	check(fine, "every place can be reached on foot")


func _keeper() -> void:
	var sim := _alone(&"glazomir")
	sim.move = Vector2.RIGHT
	sim.step()
	var loud := sim.noise
	sim.quiet = true
	sim.step()
	check(loud > 7.0 and sim.noise < 2.0, "sneaking is quiet")
	sim.move = Vector2.ZERO
	sim.step()
	check(sim.noise == 0.0, "standing makes no noise")
	sim.light(true)
	_go(sim, 10.0)
	check(absf(sim.energy - (LandSim.ENERGY - 10.0)) < 0.1, "light uses energy")
	_go(sim, 3.0)
	check(not sim.light_on and sim.spent and _heard(sim, "dark"), "an empty lantern goes out")
	sim.light(true)
	check(not sim.light_on, "and does not light at once")
	sim.energy = 0.0
	sim.rested = 0.0
	var dark := _wait(sim, func() -> bool: return not sim.spent)
	check(dark > 1.5 and dark < 3.5, "an empty lantern lights again after %.1f s" % dark)
	sim.light(true)
	check(sim.light_on, "then it shines")
	sim.light(false)
	sim.energy = 0.0
	sim.rested = 0.0
	_go(sim, 1.5)
	var first := sim.energy
	_go(sim, 1.5)
	check(sim.energy - first > first * 1.5, "the longer it rests, the faster it fills")
	var full := 3.0 + _wait(sim, func() -> bool: return sim.energy >= LandSim.ENERGY)
	check(full > 4.0 and full < 6.0, "from empty to full in %.1f s" % full)
	for id: StringName in LandSim.NEEDS:
		var need := 0.0 if id in [&"carmesine", &"tidara"] else LandSim.NEEDS[id]  # these two do not need light
		check(need * 1.5 < LandSim.ENERGY, "one charge is enough for a scan of %.1f s and a mistake" % need)
	sim.energy = 0.0
	sim.spent = true
	sim.at = Vector2(sim.lamps[0].x + 1.0, sim.lamps[0].y)
	_go(sim, 0.1)
	check(sim.energy == LandSim.ENERGY and not sim.spent and sim.lamps[0].z < 1.0, "an old lamp fills the lantern at once")
	sim.energy = 1.0
	sim.rested = 0.0
	_go(sim, 0.2)
	check(sim.energy < 2.0, "then it is dark itself")
	sim.at = Vector2(0, 8)
	_go(sim, LandSim.LAMP_REST)
	check(sim.lamps[0].z == 1.0, "and burns again later")
	sim.move = Vector2(-1, -1)
	_go(sim, 30.0)
	check(sim.at.x >= -LandSim.HALF.x and sim.at.y >= -LandSim.HALF.y, "nobody leaves the land")
	var pair := LandSim.new([&"glazomir"], [&"echo"], 3)
	_place(pair, Vector2(-6, 0))
	pair.facing = Vector2.RIGHT
	pair.creatures[1].at = pair.at + Vector2(-5, 1)
	pair.creatures[1].home = pair.creatures[1].at
	_go(pair, 0.5)
	pair.light(true)
	_go(pair, 0.5)
	pair.creatures[1].at = pair.at + Vector2(0, 1.5)
	pair.creatures[1].home = pair.creatures[1].at
	_go(pair, 1.0)
	check(pair.creatures[0].lit, "a passing wisp does not steal the light")
	for i: int in 5:
		sim.throw_bait()
	check(sim.baits.size() == LandSim.BAITS and sim.baits_left == 0, "only so much bait")


func _creatures() -> void:
	# everybody: running straight at them with the light on is not the way
	for id: StringName in Heroes.WILD:
		if id == &"switka":
			continue  # she comes to the light by herself; see below
		var rush := _alone(id)
		_place(rush, Vector2(0, 9))
		rush.light(true)
		var run_at := func() -> void: rush.move = (rush.creatures[0].at - rush.at).normalized() if rush.at.distance_to(rush.creatures[0].at) > 1.5 else Vector2.ZERO
		check(not _go(rush, 12.0, run_at), "%s: a mad dash fails" % id)

	var sim := _alone(&"iskrak")
	_place(sim, Vector2(3, 8))
	sim.move = Vector2.DOWN
	_go(sim, 2.5)
	check(sim.at.distance_to(sim.creatures[0].at) < 6.5, "iskrak follows who leaves")
	sim.move = Vector2.ZERO
	sim.light(true)
	check(_go(sim, 32.0, _tag.bind(sim)), "iskrak: walk away, stop and shine")

	sim = _alone(&"szkwalia")
	_place(sim, Vector2(0, 12))
	sim.throw_bait()
	sim.quiet = true
	for i: int in 60 * 8:
		if sim.creatures[0].mood != LandSim.Mood.EAT:
			sim.step()
	check(sim.creatures[0].mood == LandSim.Mood.EAT, "szkwalia comes to the bait")
	var sneak := func() -> void:
		sim.move = (sim.creatures[0].at - sim.at).normalized() if sim.at.distance_to(sim.creatures[0].at) > 6.0 else Vector2.ZERO
		sim.light(sim.at.distance_to(sim.creatures[0].at) < 7.0)
	check(_go(sim, 9.0, sneak), "szkwalia: scanned while eating")

	sim = _alone(&"glazomir")
	_place(sim, Vector2(-6, 0))
	sim.light(true)
	check(_go(sim, 8.0), "glazomir: quiet light works while he sleeps")
	sim = _alone(&"glazomir")
	_place(sim, Vector2(-9, 0))
	sim.move = Vector2.RIGHT
	_go(sim, 2.2)
	check(_heard(sim, "alarm") and _heard(sim, "stomp"), "glazomir: noise wakes him and he stomps")

	sim = _alone(&"perlosz")
	_place(sim, Vector2(-7, 0))
	sim.light(true)
	check(not _go(sim, 3.0) and sim.creatures[0].mood == LandSim.Mood.HIDE, "perlok: long light shuts the shell")
	sim = _alone(&"perlosz")
	_place(sim, Vector2(-7, 0))
	var blink := func() -> void:
		var c := sim.creatures[0]
		sim.light(c.alert < 0.75 if sim.light_on else c.alert < 0.1)
	check(_go(sim, 16.0, blink), "perlok: short flashes add up")

	sim = _alone(&"switka")
	_place(sim, Vector2(0, -14))
	sim.light(true)
	check(_go(sim, 15.0), "lumoth comes to the light and is caught by turning it")
	sim = _alone(&"switka")
	_place(sim, Vector2(0, -14))
	check(not _go(sim, 15.0) and sim.at.distance_to(sim.creatures[0].at) > 6.0, "lumoth: no light, no visit")

	sim = _alone(&"rootusk")
	sim.creatures[0].at = Vector2(8, 11)
	_place(sim, Vector2(-3.6, 0.2))  # a rock right behind the keeper
	sim.creatures[0].left = 9.0
	var bull := func() -> void:
		var c := sim.creatures[0]
		sim.light(c.aiming <= 0.0 and c.charge == Vector2.ZERO)
		sim.move = Vector2.UP if c.aiming > 0.0 and c.aiming < 0.3 or c.charge else Vector2.ZERO
	_go(sim, 5.0, bull)
	check(_heard(sim, "snort") and _heard(sim, "crash") and sim.creatures[0].progress > 0.2, "rootusk: charges the light, hits a rock, can be scanned (%.2f)" % sim.creatures[0].progress)
	sim = _alone(&"rootusk")
	_place(sim, Vector2(0, -5))
	sim.light(true)
	_go(sim, 4.0)
	check(_heard(sim, "rammed") and sim.creatures[0].progress == 0.0, "rootusk: who does not step aside is rammed")

	sim = _alone(&"zgliszcz")
	_place(sim, Vector2(3.5, 0))
	sim.light(true)
	check(not _go(sim, 4.0) and _heard(sim, "challenge"), "zgliszcz: wants a duel first")
	sim.duel_result(true)
	check(_go(sim, 4.0), "zgliszcz: beaten, he allows the scan")
	sim = _alone(&"zgliszcz")
	sim.duel_result(false)
	check(not sim.creatures[0].here(), "zgliszcz: leaves the one who lost")


func _tag(sim: LandSim) -> void:
	var to := sim.creatures[0].at - sim.at
	sim.move = -to.normalized() if to.length() > 7.5 else Vector2.ZERO
	sim.light(to.length() < 8.0)


func _growth() -> void:
	var game := {"name": "Test"}
	Collection.prepare(game)
	check(Collection.level(game, &"iskrak") == 1 and Collection.level(game, &"perlosz") == 0, "old saves start at level 1")
	var first := Collection.scan(game, &"perlosz")
	check(first["news"].size() == 6 and Collection.level(game, &"perlosz") == 1, "the first scan gives the hero and their cards")
	var levels: Array[int] = []
	for i: int in 15:
		Collection.scan(game, &"perlosz")
		levels.append(Collection.level(game, &"perlosz"))
	check(levels == [1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5], "more scans, higher level %s" % [levels])
	var strong := Collection.hero(game, &"perlosz")
	var plain := Heroes.get_hero(&"perlosz")
	check(is_equal_approx(strong.health, plain.health * 1.08) and strong.skills[1].damage > plain.skills[1].damage, "a level makes stronger")
	check(is_equal_approx(Heroes.get_hero(&"perlosz").skills[1].damage, Cards.get_card(plain.own[0]).skill.damage), "but only the player's hero")
	var back: Dictionary = JSON.parse_string(JSON.stringify(game))
	Collection.prepare(back)
	check(Collection.level(back, &"perlosz") == 5, "levels survive saving")
	back["scans"] = {"perlosz": "x", "iskrak": 1e9}
	Collection.prepare(back)
	check(Collection.level(back, &"perlosz") == 1 and Collection.level(back, &"iskrak") == 5, "damaged levels are repaired")
	var dice := RandomNumberGenerator.new()
	check(Collection.rewards(game, dice).all(func(id: StringName) -> bool: return Cards.get_card(id).type != Cards.Type.HERO), "matches give no heroes")
	# a level helps, but does not play for you
	var won := 0
	var all := 0
	for id: StringName in Heroes.WILD:
		var own := Heroes.get_hero(id).own
		for i: int in 16:
			var sim := BattleSim.new()
			sim._dice.seed = i + 1
			var a := BattleAi.new(sim, sim.add(Heroes.with_cards(id, own, &"", 5), 0, Vector2(-7.5, 0)), BattleAi.Level.HARD, i * 5 + 1)
			var b := BattleAi.new(sim, sim.add(Heroes.get_hero(id), 1, Vector2(7.5, 0)), BattleAi.Level.HARD, i * 7 + 2)
			while not sim.over:
				a.step()
				b.step()
				sim.step()
				sim.events.clear()
			won += int(sim.winner == 0)
			all += 1
	var share := won / float(all)
	check(share > 0.55 and share < 0.85, "level 5 beats level 1 in %d%% of fights" % roundi(share * 100))


func _trips() -> void:
	var game := {}
	Collection.prepare(game)
	var fine := true
	var trips := 0
	while trips < 200:
		var trip := Expedition.new(game, trips + 1)
		var heroes := {}
		for c: LandSim.Creature in trip.sim.creatures:
			if not c.wisp:
				heroes[c.card] = true
			trip.catch_card(game, c.card)
		fine = fine and heroes.size() == 4
		trips += 1
		if Heroes.WILD.all(func(id: StringName) -> bool: return Collection.level(game, id) == 5):
			break
	check(fine, "every trip has four different heroes")
	check(trips < 50 and Collection.missing(game, [Cards.Type.SKILL]).is_empty(), "%d perfect trips lead to every hero at level 5 and every skill" % trips)
	var late := Expedition.new(game, 7)
	check(late.sim.creatures.size() == 4 and not late.empty(), "with everything caught there is still somebody to meet")
	late.sim.creatures[0].mood = LandSim.Mood.SCANNED
	check(late.catch_card(game, late.sim.creatures[0].card)["level"] == 5, "and nothing breaks")


## Whole trips of a person with slow reactions.
func _people() -> void:
	var met := {}
	var got := {}
	var dark := 0.0
	var minutes := 0.0
	var count := 40
	for i: int in count:
		var game := {}
		Collection.prepare(game)
		var sim := Expedition.new(game, i + 1).sim
		var player := Casual.new(sim, i * 3 + 1)
		while sim.time < 420.0 and player.step():
			sim.step()
			sim.events.clear()
			dark += LandSim.STEP / count if sim.spent else 0.0
		minutes += sim.time / 60.0 / count
		for c: LandSim.Creature in sim.creatures:
			var what := &"wisp" if c.wisp else c.card
			met[what] = met.get(what, 0) + 1
			got[what] = got.get(what, 0) + int(c.mood == LandSim.Mood.SCANNED)
	for what: StringName in met:
		var share: float = got[what] / float(met[what])
		check(share >= 0.5, "%s: a new player catches %d%% (%d)" % [what, roundi(share * 100), met[what]])
	# measured 0.95-1.02 min with other seeds, since the lantern fills by itself
	check(minutes > 0.75 and minutes < 6.0, "a trip takes %.2f min" % minutes)
	check(dark < minutes * 60.0 * 0.1, "%.1f s of a trip with an empty lantern" % dark)


## Steps until it is true; seconds that took (at most 60).
func _wait(sim: LandSim, done: Callable) -> float:
	var start := sim.time
	while not done.call() and sim.time - start < 60.0:
		sim.step()
	return sim.time - start


## Those who only pass through: when they come, and how they are won.
func _strangers() -> void:
	var sim := _alone(&"velmo")
	_place(sim, Vector2(-8, 0))
	sim.light(true)
	check(not _go(sim, 9.0), "velmo: from afar the light only scares him")
	sim = _alone(&"velmo")
	_place(sim, Vector2(-8, 0))
	_go(sim, 9.0)
	check(_heard(sim, "robbed") and sim.baits_left == LandSim.BAITS - 1, "velmo: steals from who does not watch")
	sim = _alone(&"umbrelle")
	sim.creatures[0].at = Vector2(-8, 8)
	sim.creatures[0].shade = Vector2(-5, 8)
	sim.creatures[0].turn = 0.0
	_place(sim, Vector2(0, -5))
	sim.light(true)
	_go(sim, 1.0)
	check(sim.creatures[0].lit and sim.creatures[0].progress == 0.0, "umbrelle: light on her alone does nothing")
	_place(sim, Vector2(-4, 0))
	_go(sim, 1.0)
	check(sim.creatures[0].progress > 0.1, "umbrelle: in one line with her shadow it does")
	sim = _alone(&"fulmi")
	check(sim.parcels.size() == LandSim.PARCELS and not _go(sim, 5.0, func() -> void: sim.light(true)), "fulmi does not stop for the light")
	sim.at = sim.parcels[0]
	_go(sim, 1.0)
	check(sim.carried == 1 and sim.clock > 0.0, "the first parcel starts the clock")
	sim.at = LandSim.START
	_go(sim, LandSim.DELIVERY)
	check(_heard(sim, "late") and sim.carried == 0 and sim.parcels.size() == LandSim.PARCELS, "too late: they are all lost again")
	_cauldron()
	_ice()
	_prisms()
	_sand_spar_dance()
	_song_paint_night()
	_three_mirrors()
	_dinner()
	_race()
	for id: StringName in Strangers.IDS:
		var got := 0
		for i: int in 30:
			sim = LandSim.new([id], [], i + 1)
			var player := Casual.new(sim, i * 3 + 1)
			while sim.time < 150.0 and player.step():
				player._since = 0.0
				sim.step()
				sim.events.clear()
			got += int(sim.creatures[0].mood == LandSim.Mood.SCANNED)
		check(got >= 15, "%s: a new player catches %d%%" % [id, got * 100 / 30])
	# how long it takes to meet them
	var first := {&"velmo": 0.0, &"fulmi": 0.0, &"kettlo": 0.0, &"umbrelle": 0.0, &"basalda": 0.0, &"rimvald": 0.0, &"glimra": 0.0, &"tarkana": 0.0, &"sirrok": 0.0, &"ossandra": 0.0, &"benthra": 0.0, &"aurelin": 0.0, &"morvane": 0.0, &"mirello": 0.0, &"carmesine": 0.0, &"tidara": 0.0}
	var count := 30
	for i: int in count:
		seed(i + 1)
		var game := {}
		Collection.prepare(game)
		Strangers.prepare(game)
		var left := Strangers.IDS.duplicate()
		for trips: int in range(1, 120):
			var trip := Expedition.new(game, i * 100 + trips)
			if trip.sim.track.is_finite():
				Strangers.found_track(game)
			if trip.stranger:
				if trip.stranger in left:
					left.erase(trip.stranger)
					first[trip.stranger] += trips / float(count)
				trip.catch_card(game, trip.stranger)
			Strangers.trip_over(game, trip.stranger, true)
			game["trips"] = trips
			if left.is_empty():
				break
		check(left.is_empty(), "all of them were met") if not left.is_empty() else null
	check(first[&"kettlo"] >= 7.5, "Kettlo is there on trip %.1f on average" % first[&"kettlo"])
	for id: StringName in Strangers.BY_CHANCE:
		check(first[id] > 3.0 and first[id] < 16.0, "%s comes on trip %.1f on average" % [id, first[id]])
	var game := {"trips": 5, "parcels": 2, "strangers": {"tracks": "x", "waited": -3, "luck": INF}}
	Collection.prepare(game)
	Strangers.prepare(game)
	check(Strangers.tracks(game) == 0 and not game.has("parcels") and game["strangers"]["luck"] > 0, "a damaged save is repaired")
	var who := Strangers.who(game)
	Strangers.trip_over(game, who, false)
	check(Strangers.who(game) == who, "going in and out does not change who comes")
	for i: int in 9:
		Strangers.found_track(game)
	check(Strangers.tracks(game) == Strangers.TRACKS and Strangers.who(game) == &"kettlo" and not Strangers.has_track(game), "the tracks lead to Kettlo")
	Strangers.fought(game, false)
	check(Strangers.tracks(game) == Strangers.TRACKS - Strangers.TRACKS_LOST and Strangers.has_track(game), "when he wins, some have to be found again")


func _cauldron() -> void:
	var sim := _alone(&"basalda")
	_place(sim, Vector2(-4, 0))
	sim.light(true)
	check(not _go(sim, 5.0) and _heard(sim, "boiled_over") and sim.at.distance_to(sim.creatures[0].at) > 5.0, "basalda: light without a break boils over and throws back")
	sim = _alone(&"basalda")
	_place(sim, Vector2(-4, 0))
	check(not _go(sim, 9.0) and sim.creatures[0].heat == 0.0, "basalda: without light the fire dies down")
	check(_go(sim, 20.0, func() -> void: sim.light(sim.creatures[0].heat < 0.64)) and not _heard(sim, "boiled_over"), "basalda: kept in the green she gives the card")


func _ice() -> void:
	var sim := _alone(&"rimvald")
	check(sim.floes.size() == 19 and not sim.has(&"perlosz"), "the pond freezes")
	var c := sim.creatures[0]
	sim.at = Vector2(LandSim.POND.x - LandSim.POND.z - 0.8, LandSim.POND.y)
	sim.light(true)
	_go(sim, 2.0)
	check(c.progress == 0.0, "rimvald: from the shore the light does nothing")
	sim.at = sim.floes[7].at
	sim.before = sim.at
	_go(sim, 3.5)
	check(_heard(sim, "ice_broke") and sim.floes.any(func(f: LandSim.Floe) -> bool: return f.broken > 0.0), "rimvald: light melts the floe under the keeper")
	_go(sim, LandSim.OPEN_WATER + 0.5)
	check(sim.floes.all(func(f: LandSim.Floe) -> bool: return f.broken <= 0.0), "and it freezes again")


func _prisms() -> void:
	var sim := _alone(&"glimra")
	var c := sim.creatures[0]
	check(sim.prisms.size() == 3, "glimra: three crystals stand around her")
	_place(sim, Vector2(-2.5, 0))
	sim.aim = c.at - sim.at
	sim.light(true)
	_go(sim, 4.0)
	check(c.progress == 0.0, "glimra: plain light bores her")
	var first := sim.prisms[0]
	var seen: Array[int] = []
	for i: int in 3:  # every touch turns it to the next thing
		sim.at = first.at + (first.at - c.at).normalized() * 4.0
		_go(sim, 0.1)
		sim.at = first.at + (first.at - c.at).normalized() * 1.5
		_go(sim, 3.6)
		seen.append(first.next)
	check(seen.has(1) and seen.has(2) and seen.has(LandSim.Prism.HER), "glimra: a touched crystal points at everything in turn %s" % [seen])
	for short: bool in [true, false]:
		sim = _alone(&"glimra")
		c = sim.creatures[0]
		var goals: Array[int] = [LandSim.Prism.HER if short else 1, 2, LandSim.Prism.HER]
		for i: int in 3:
			sim.prisms[i].way = ((c.at if goals[i] == LandSim.Prism.HER else sim.prisms[goals[i]].at) - sim.prisms[i].at).angle()
		sim.at = sim.prisms[0].at + (sim.prisms[0].at - c.at).normalized() * 3.0
		sim.aim = sim.prisms[0].at - sim.at
		sim.light(true)
		check(_go(sim, 6.0) != short and (c.progress == 0.0) == short, "glimra: %s" % ("one colour is not enough" if short else "light through all three wins her"))


func _sand_spar_dance() -> void:
	var sim := _alone(&"sirrok")
	var c := sim.creatures[0]
	_place(sim, Vector2(-4, 0))
	sim.light(true)
	var home := c.at
	check(not _go(sim, LandSim.BASKS + 4.0) and c.at.distance_to(home) > 4.0 and _heard(sim, "burrow") and _heard(sim, "surface"), "sirrok: goes elsewhere under the sand before he is won")
	check(c.progress > 0.4, "and does not forget the light he had (%.2f)" % c.progress)
	sim = _alone(&"tarkana")
	c = sim.creatures[0]
	_place(sim, Vector2(-2.8, 0))
	sim.light(true)
	check(not _go(sim, 6.0) and _heard(sim, "punched") and c.row == 0, "tarkana: light all the time does nothing")
	sim = _alone(&"tarkana")
	c = sim.creatures[0]
	_place(sim, Vector2(-2.8, 0))
	check(_go(sim, 15.0, func() -> void: sim.light(c.aiming > 0.0 and c.aiming < 0.5)), "tarkana: three flashes at the last moment win her")
	sim = _alone(&"ossandra")
	c = sim.creatures[0]
	_place(sim, Vector2(-3, 0))
	check(not _go(sim, 6.0) and _heard(sim, "step_missed"), "ossandra: who stands loses the step")
	check(_go(sim, 20.0, func() -> void: sim.move = sim.dance - sim.at if sim.dance.is_finite() else Vector2.ZERO), "ossandra: seven steps win her")


func _song_paint_night() -> void:
	for late: float in [0.0, 0.6]:
		var sim := _alone(&"benthra")
		var c := sim.creatures[0]
		_place(sim, Vector2(-5, 0))
		var won := _go(sim, 30.0, func() -> void: sim.light(c.listens and c.asked and c.answer < c.tune + late))
		check(won == (late == 0.0) and _heard(sim, "false_note") == (late > 0.0), "benthra: %s" % ("light as long as her notes wins her" if late == 0.0 else "too long is not in tune"))
	var silent := _alone(&"benthra")
	_place(silent, Vector2(-5, 0))
	check(not _go(silent, 9.0) and _heard(silent, "false_note"), "benthra: silence is no answer")
	var sim := _alone(&"aurelin")
	var c := sim.creatures[0]
	_place(sim, Vector2(-3, 0))
	sim.light(true)
	check(not _go(sim, 5.0) and c.progress == 0.0, "aurelin: plain light is not a colour")
	for i: int in [2, 0, 1]:
		sim.at = sim.veils[c.order[i]]
		sim.energy = LandSim.ENERGY
		sim.light(true)
		_go(sim, 2.5)
		check(sim.creatures[0].row == (0 if i == 2 else i + 1), "aurelin: %s" % ("not the colour he wants" if i == 2 else "the right colour"))
	sim.at = sim.veils[c.order[2]]
	sim.energy = LandSim.ENERGY
	check(_go(sim, 3.0), "aurelin: three colours and the portrait is ready")
	sim = _alone(&"morvane")
	c = sim.creatures[0]
	_place(sim, Vector2(-6, 0))
	check(not _go(sim, 6.0) and _heard(sim, "scares") and c.progress == 0.0, "morvane: gets to who does not look")
	sim = _alone(&"morvane")
	c = sim.creatures[0]
	_place(sim, Vector2(-6, 0))
	sim.facing = Vector2.LEFT
	sim.beam = Vector2.LEFT
	sim.light(true)
	_go(sim, 0.8)
	check(c.progress == 0.0, "morvane: the lantern does not find him behind the back")
	check(_go(sim, 20.0, func() -> void:
		sim.energy = LandSim.ENERGY
		sim.light(not c.running)
		sim.facing = (c.at - sim.at).normalized()) and _heard(sim, "into_smoke"), "morvane: who turns to his eyes in time wins him")


func _dinner() -> void:
	var sim := _alone(&"carmesine")
	var c := sim.creatures[0]
	_place(sim, Vector2(-1.5, 0))
	sim.light(false)
	check(not _go(sim, 1.5) and c.progress > 0.1 and c.lit == false, "carmesine: dinner is in the dark")
	var spot := c.at
	sim.energy = LandSim.ENERGY
	sim.beam = Vector2.RIGHT
	sim.aim = c.at - sim.at
	sim.light(true)
	_go(sim, 0.5)
	check(_heard(sim, "too_bright") and c.at.distance_to(spot) > 5.0, "carmesine: light drives her away")
	sim.light(false)
	_go(sim, LandSim.SWARM + 0.1)
	sim.at = sim.bats(c)[0]
	sim.before = sim.at
	_go(sim, 0.1)
	check(_heard(sim, "bitten"), "carmesine: her bats bite")
	check(_go(sim, 30.0, func() -> void:
		if not c.running:
			sim.at = c.at + Vector2(1.2, 0)), "carmesine: three courses win her")


func _race() -> void:
	var sim := _alone(&"tidara")
	var c := sim.creatures[0]
	_place(sim, Vector2(-3, 0))
	_go(sim, LandSim.READY + 0.2)
	check(c.running and not sim.wake.is_empty(), "tidara: the race is on")
	sim.at = c.at + Vector2(-9, 0)
	_go(sim, LandSim.PATIENT + 0.3, func() -> void: sim.at = Vector2(-c.at.x, -c.at.y))
	check(_heard(sim, "race_lost") and not c.running, "tidara: who loses her wave loses the race")
	sim = _alone(&"tidara")
	c = sim.creatures[0]
	_place(sim, Vector2(-3, 0))
	check(_go(sim, 40.0, func() -> void:
		if not sim.wake.is_empty():
			var w := sim.wake[maxi(0, sim.wake.size() - 4)]
			sim.move = (Vector2(w.x, w.y) - sim.at).normalized()), "tidara: who stays on it wins")


func _three_mirrors() -> void:
	for pick: int in [0, 1]:
		var sim := _alone(&"mirello")
		var c := sim.creatures[0]
		sim.at = sim.stage.middle + Vector2(0, 5.5)
		sim.before = sim.at
		var won := _go(sim, 45.0, func() -> void:
			sim.energy = LandSim.ENERGY
			sim.aim = sim.stage.at[pick] - sim.at if sim.stage else Vector2.ZERO
			sim.light(sim.stage != null and sim.stage.act == LandSim.Act.GUESS))
		check(won == (pick == 0) and _heard(sim, "only_glass") == (pick == 1) and (c.row == 0) == (pick == 1), "mirello: %s" % ("light on the real one wins him" if pick == 0 else "a reflection is only glass"))
	var sim := _alone(&"mirello")
	sim.at = sim.stage.middle + Vector2(0, 5.5)
	sim.before = sim.at
	sim.light(true)
	_go(sim, LandSim.BOWS + 1.0)
	check(sim.creatures[0].progress == 0.0, "mirello: light before the question is no answer")
	var spots := sim.stage.at.duplicate()
	_go(sim, 3.0)
	check(sim.stage == null or sim.stage.at != spots, "mirello: he changes places with his reflections")


## Kettlo against a whole team in the hands of a person: a hard fight, not a hopeless one.
func _boss() -> void:
	for level: int in [1, 3]:
		var won := 0
		var count := 40
		for i: int in count:
			won += int(boss_fight(Collection.STARTERS, level, i))
		var share := won * 100 / count
		check(share >= [15, 30][level / 2] and share <= [65, 90][level / 2], "the starters at level %d beat Kettlo in %d%%" % [level, share])


static func boss_fight(team: Array[StringName], level: int, i: int) -> bool:
	var health := Strangers.boss().health
	for id: StringName in team:
		var sim := BattleSim.new()
		sim._dice.seed = i + 1
		var me := sim.add(Heroes.with_cards(id, Heroes.get_hero(id).own, &"", level), 0, Vector2(-7.5, 0))
		var player := Fighter.new(sim, me, i * 7 + 1)
		var foe := sim.add(Strangers.boss(), 1, Vector2(7.5, 0))
		foe.health = health
		var ai := BattleAi.new(sim, foe, BattleAi.Level.HARD, i * 5 + 3)
		while not sim.over:
			player.step()
			ai.step()
			sim.step()
			sim.events.clear()
		if sim.winner == 0:
			return true
		health = foe.health
	return false
