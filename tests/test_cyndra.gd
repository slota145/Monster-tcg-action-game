extends "res://tests/test_base.gd"
## The kingdom of fire: where one can go when the lava flows and when it is cold, what throws one out of it, bells,
## steam, hearths; and nobody gets stuck.

const S := LandSim.STEP

const Casual := preload("res://tests/casual_keeper.gd")


func run() -> void:
	_ways()
	_lava()
	_things()
	_guests()
	_trips()
	_casual()


func _land(heroes: Array[StringName] = [], random_seed := 3) -> CyndraSim:
	return CyndraSim.new(heroes, [], random_seed)


func _grid(sim: CyndraSim) -> AStarGrid2D:
	var grid := AStarGrid2D.new()
	grid.region = Rect2i(-58, -38, 117, 77)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	grid.update()
	for x: int in range(-58, 59):
		for y: int in range(-38, 39):
			grid.set_point_solid(Vector2i(x, y), sim.keep_in(Vector2(x, y), LandSim.BODY, false).distance_to(Vector2(x, y)) > 0.01)
	return grid


func _ways() -> void:
	var sim := _land()
	check(sim.trees.size() >= 50 and CyndraSim.COLUMNS.size() >= 25, "the kingdom is not empty: %d trees, %d groups of columns" % [sim.trees.size(), CyndraSim.COLUMNS.size()])
	check(sim.half.x * sim.half.y > LandSim.HALF.x * LandSim.HALF.y * 3.0, "it is more than three times bigger than the valley")
	var hot := _grid(sim)
	sim.cold = true
	var cold := _grid(sim)
	var from := Vector2i(sim.start.round())
	var all: Dictionary[String, Vector2] = {"Brasa": CyndraSim.BRASA + Vector2(0, 2)}
	for id: StringName in CyndraSim.CYNDRA_HOMES:
		all["the home of " + id] = CyndraSim.CYNDRA_HOMES[id]
	for list: Array in [CyndraSim.OLD_LAMPS, CyndraSim.FORDS, CyndraSim.BRIDGES]:
		for spot: Vector2 in list:
			all["%s" % spot] = spot
	for list: Array in [CyndraSim.BELLS, CyndraSim.HEARTHS]:
		for spot: Vector2 in list:
			all["beside %s" % spot] = spot + Vector2(0, 2)
	for vent: Array in CyndraSim.VENTS:
		all["steam %s" % vent[0]] = vent[0]
		all["where steam throws: %s" % vent[1]] = vent[1]
	for what: String in all:
		check(not cold.get_id_path(from, Vector2i(all[what].round())).is_empty(), "over cold lava one can walk to %s" % what)
	check(hot.get_id_path(from, Vector2i(0, -32)).is_empty(), "the north is closed while the lava flows")
	check(hot.get_id_path(from, Vector2i(46, -22)).is_empty(), "so is the island")
	for id: StringName in [&"iskrak", &"basalda", &"tarkana"]:
		check(not hot.get_id_path(from, Vector2i(CyndraSim.CYNDRA_HOMES[id].round())).is_empty(), "bridges lead to %s" % id)
	for vent: Array in CyndraSim.VENTS:
		check(sim.keep_in(vent[1], LandSim.BODY, false).distance_to(vent[1]) < 0.01, "steam throws to a free place %s" % vent[1])
	for one: CyndraSim.Crossing in sim.crossings:
		for side: float in [-1.0, 1.0]:
			var bank := one.at + one.way.orthogonal() * side * (CyndraSim.WIDE_LAVA + 1.6)
			check(sim.keep_in(bank, LandSim.BODY, false).distance_to(bank) < 0.01, "room on the bank of the crossing %s" % one.at)


func _heard(sim: LandSim, what: String) -> bool:
	return sim.events.any(func(e: Dictionary) -> bool: return e["what"] == what)


func _wait(sim: LandSim, until: Callable, most := 60.0) -> float:
	for i: int in int(most / S):
		if until.call():
			return i * S
		sim.step()
	return INF


func _lava() -> void:
	var sim := _land()
	var ford := sim.crossings[4]
	sim.at = ford.at + Vector2(0, 5)
	for i: int in 240:
		sim.move = Vector2.UP
		sim.step()
	check(not sim.in_river(sim.at) and sim.energy == LandSim.ENERGY, "hot lava stops one on its bank and takes nothing")
	sim.move = Vector2.ZERO
	check(_wait(sim, func() -> bool: return sim.cold) < CyndraSim.FLOWS, "then it cools")
	sim.at.x = ford.at.x
	sim.move = Vector2.UP
	check(_wait(sim, func() -> bool: return sim.at.y < ford.at.y - 4.0) < 3.0, "and one crosses the plates")
	check(_heard(sim, "cools") and not _heard(sim, "burned"), "unharmed")
	sim.at = ford.at
	sim.move = Vector2.ZERO
	check(_wait(sim, func() -> bool: return _heard(sim, "bells")) < CyndraSim.COLD and not _heard(sim, "flows"), "bells warn before it flows again")
	check(_wait(sim, func() -> bool: return _heard(sim, "burned")) < CyndraSim.WARNS + 0.5, "who stays is thrown out")
	check(sim.energy < LandSim.ENERGY, "and loses light")
	check(_wait(sim, func() -> bool: return sim.flight == null) < 1.5 and not sim.in_river(sim.at) and sim.air == 0.0, "but lands on the bank")
	# walking along the plates never slips into the lava, and every walk ends on land
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var wrong := 0
	for i: int in 24:
		var one := sim.crossings[i % sim.crossings.size()]
		sim.at = one.at + one.way.orthogonal() * 4.0
		for k: int in 400:
			if k % 20 == 0:
				sim.move = Vector2.from_angle(dice.randf() * TAU) if k % 40 else (one.at - sim.at).normalized()
			sim.step()
			var was := sim.crossing_at(sim.at)
			if sim.flight == null and sim.in_river(sim.at, -0.05) and not (was and (sim.cold or not was.ford)):
				wrong += 1
			if sim.flight == null and sim.at.distance_to(sim.before) > 0.6:
				wrong += 1
	check(wrong == 0, "nobody stands in hot lava or jumps aside (%d times)" % wrong)


func _things() -> void:
	var sim := _land()
	sim.at = CyndraSim.BELLS[0] + Vector2(0, 3)
	sim.light(true)
	check(_wait(sim, func() -> bool: return sim.cold) < 2.5 and _heard(sim, "rung"), "a bell in the light cools the lava, and the lantern finds it by itself")
	sim.light(false)
	for i: int in CyndraSim.VENTS.size():
		sim.at = CyndraSim.VENTS[i][0]
		sim.move = Vector2.ZERO
		_wait(sim, func() -> bool: return sim.flight != null, 2.0)
		check(_wait(sim, func() -> bool: return sim.flight == null, 3.0) < 2.0 and sim.at.distance_to(CyndraSim.VENTS[i][1]) < 0.1, "steam %d throws over the lava" % i)
	sim.energy = LandSim.ENERGY
	for i: int in CyndraSim.HEARTHS.size():
		sim.events.clear()
		sim.at = CyndraSim.HEARTHS[i] + Vector2(0, 2)
		sim.energy = LandSim.ENERGY
		sim.light(true)
		check(_wait(sim, func() -> bool: return _heard(sim, "kindled"), 8.0) < 5.0, "the hearth %d can be lit" % i)
	check(CyndraSim.new([], [], 1, [0, 2]).secrets == [1.0, 0.0, 1.0], "hearths lit before still burn")
	sim.at = CyndraSim.BRASA + Vector2(0, 2)
	check(sim.thing_near()["title"] == "Brasa", "Brasa talks to who comes")


func _guests() -> void:
	var cards: Array[StringName] = [&"echo", &"gejzer"]
	for random_seed: int in range(1, 9):
		var sim := CyndraSim.new([&"iskrak", &"zgliszcz", &"basalda", &"tarkana", &"fulmi"], cards, random_seed)
		sim.leave_track()
		var fine := not sim.in_river(sim.track) and sim.parcels.size() == LandSim.PARCELS
		for spot: Vector2 in sim.parcels:
			fine = fine and not sim.in_river(spot)
		for c: LandSim.Creature in sim.creatures:
			fine = fine and not sim.in_river(c.at)
		check(fine, "everybody and everything starts on land (%d)" % random_seed)
		for i: int in int(20.0 / S):
			sim.step()
		for c: LandSim.Creature in sim.creatures:
			if not c.wisp and not c.running:
				check(not sim.in_river(c.at), "%s rests on land (%d)" % [c.card, random_seed])


func _trips() -> void:
	var game := {"trips": 3, "cards": [], "strangers": {}, "looks": [], "sparks": 0}
	Collection.prepare(game)
	Trade.prepare(game)
	Strangers.prepare(game)
	Lands.prepare(game)
	check(Lands.here(game) == Lands.VALLEY and not Lands.visited(game, Lands.CYNDRA), "an old save stands in the valley")
	check(not Expedition.new(game, 4).sim is CyndraSim, "and its trips go there")
	Lands.visit(game, Lands.CYNDRA)
	var trip := Expedition.new(game, 4)
	check(trip.sim is CyndraSim, "the colossus went to Cyndra")
	var first: Array = trip.sim.creatures.filter(func(c: LandSim.Creature) -> bool: return not c.wisp).map(func(c: LandSim.Creature) -> StringName: return c.card)
	check(&"iskrak" in first and &"zgliszcz" in first and first.size() in [3, 4], "fire lives here, a guest or two come (%s)" % [first])
	var again: Array = Expedition.new(game, 9).sim.creatures.filter(func(c: LandSim.Creature) -> bool: return not c.wisp).map(func(c: LandSim.Creature) -> StringName: return c.card)
	check(first == again, "going in and out does not change the guests")
	var sparks := Trade.sparks(game)
	check(not Lands.kindle(game, Lands.CYNDRA, 1) and not Lands.kindle(game, Lands.CYNDRA, 1) and Trade.sparks(game) == sparks + Lands.SECRET, "a hearth pays once")
	check((Expedition.new(game, 4).sim as CyndraSim).secrets[1] >= 1.0, "and still burns next time")
	check(not Lands.kindle(game, Lands.CYNDRA, 0) and Lands.kindle(game, Lands.CYNDRA, 2) and Trade.has_look(game, &"zar"), "three hearths: the flame of Cyndra")
	var saved: Dictionary = JSON.parse_string(JSON.stringify(game))
	saved["lands"]["cyndra"]["hearths"].append("x")
	saved["lands"]["moon"] = {}
	Lands.prepare(saved)
	check(Lands.secrets(saved, Lands.CYNDRA).size() == 3 and Lands.visited(saved, Lands.CYNDRA) and not saved["lands"].has("moon"), "all of it is in the save")
	game["strangers"]["tracks"] = Strangers.TRACKS
	trip = Expedition.new(game, 4)
	check(trip.stranger == &"kettlo" and trip.sim.creatures.any(func(c: LandSim.Creature) -> bool: return c.card == &"kettlo"), "the tracks lead to the kettle here too")


## Somebody who reacts late, somewhere near the one they look for, with lava around.
func _casual() -> void:
	for id: StringName in [&"iskrak", &"basalda", &"tarkana", &"fulmi", &"gejzer"]:
		var got := 0
		for i: int in 20:
			var heroes: Array[StringName] = []
			var cards: Array[StringName] = []
			(cards if id == &"gejzer" else heroes).append(id)
			var sim := CyndraSim.new(heroes, cards, i * 7 + 2)
			var c := sim.creatures[0]
			var best := Vector2.INF
			for way: Array in CyndraSim.WAYS:
				for k: int in way.size() - 1:
					for t: int in 5:
						var spot := (way[k] as Vector2).lerp(way[k + 1], t / 5.0)
						if spot.distance_to(c.at) > 9.0 and not sim.in_river(spot) and spot.distance_to(c.at) < best.distance_to(c.at):
							best = spot
			sim.at = best
			sim.before = best
			var player := Casual.new(sim, i * 3 + 1)
			while sim.time < 150.0 and player.step():
				player._since = 0.0
				sim.step()
				sim.events.clear()
			got += int(c.mood == LandSim.Mood.SCANNED)
		check(got >= 9, "%s: a new player catches %d%% here" % [id, got * 5])
