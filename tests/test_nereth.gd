extends "res://tests/test_base.gd"
## The kingdom of water: where one can go at low and at high tide, what the sea does with who stays on the sand, boats,
## conches, pearls; and nobody gets stuck.

const S := LandSim.STEP

const Casual := preload("res://tests/casual_keeper.gd")


func run() -> void:
	_ways()
	_sea()
	_boats()
	_things()
	_guests()
	_trips()
	_casual()


func _land(heroes: Array[StringName] = [], random_seed := 3) -> NerethSim:
	return NerethSim.new(heroes, [], random_seed)


func _set_sea(sim: NerethSim, high: bool) -> void:
	sim.full = 1.0 if high else 0.0
	sim.tide = NerethSim.Tide.HIGH if high else NerethSim.Tide.LOW
	sim.wait = NerethSim.FULL if high else NerethSim.DRY
	sim.sea = NerethSim.HIGH_SEA if high else NerethSim.LOW_SEA


func _grid(sim: NerethSim) -> AStarGrid2D:
	var grid := AStarGrid2D.new()
	grid.region = Rect2i(-58, -38, 117, 77)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	grid.update()
	for x: int in range(-58, 59):
		for y: int in range(-38, 39):
			var spot := Vector2(x, y)
			grid.set_point_solid(Vector2i(x, y), sim.deep(spot) or sim.keep_in(spot, LandSim.BODY, false).distance_to(spot) > 0.01)
	return grid


func _ways() -> void:
	var sim := _land()
	check(NerethSim.CORALS.size() >= 50 and NerethSim.ROCKS.size() >= 20, "the kingdom is not empty")
	var low := _grid(sim)
	_set_sea(sim, true)
	var high := _grid(sim)
	var from := Vector2i(sim.start.round())
	var far: Array[Vector2] = [NerethSim.PEARLS[1], NerethSim.PEARLS[2]]  # only by boat
	var all: Dictionary[String, Vector2] = {"Nacrea": NerethSim.NACREA + Vector2(0, 2)}
	for id: StringName in NerethSim.NERETH_HOMES:
		all["the home of " + id] = NerethSim.NERETH_HOMES[id]
	for spot: Vector2 in NerethSim.OLD_LAMPS:
		all["lamp %s" % spot] = spot
	for list: Array in [NerethSim.CONCHES, NerethSim.PEARLS]:
		for spot: Vector2 in list:
			all["beside %s" % spot] = spot + Vector2(0, 2)
	for what: String in all:
		var by_boat := Rect2(-12, -38, 20, 14).has_point(all[what]) or Rect2(-58, 24, 34, 14).has_point(all[what])
		check(low.get_id_path(from, Vector2i(all[what].round())).is_empty() == by_boat, "at low tide one %s to %s" % ["needs a boat" if by_boat else "walks", what])
	for spot: Vector2 in [Vector2(0, 8), Vector2(-39, 7), Vector2(34, 8), Vector2(-34, -20)]:
		check(high.get_id_path(from, Vector2i(spot)).is_empty(), "at high tide the sea is between the islands (%s)" % spot)
	# with boats: from everywhere one gets everywhere
	for tide: AStarGrid2D in [low, high]:
		for boat: NerethSim.Boat in sim.boats:
			for i: int in 2:
				check(not tide.is_point_solid(Vector2i(boat.shore[i].round())) or sim.ground(boat.shore[i]) >= 0.0, "room on the pier %s" % boat.shore[i])
	var known: Array[Vector2i] = [from]
	for round_of: int in 6:
		for boat: NerethSim.Boat in sim.boats:
			for i: int in 2:
				var here := Vector2i(boat.ends[i].round())
				var there := Vector2i(boat.ends[1 - i].round())
				if here not in known and known.any(func(k: Vector2i) -> bool: return not low.get_id_path(k, here).is_empty() or not high.get_id_path(k, here).is_empty()):
					known.append(here)
				if here in known and there not in known:
					known.append(there)
	check(known.size() == 1 + sim.boats.size() * 2, "every pier can be reached (%d)" % known.size())
	for spot: Vector2 in far:
		check(known.any(func(k: Vector2i) -> bool: return not low.get_id_path(k, Vector2i((spot + Vector2(0, 2)).round())).is_empty()), "and from them the pearl %s" % spot)
	for boat: NerethSim.Boat in sim.boats:
		for i: int in 21:
			check(sim.bed(boat.spot(i / 20.0)) < NerethSim.HIGH_SEA - 0.3, "water under the boat all the way %s %d" % [boat.ends[0], i])


func _heard(sim: LandSim, what: String) -> bool:
	return sim.events.any(func(e: Dictionary) -> bool: return e["what"] == what)


func _wait(sim: LandSim, until: Callable, most := 60.0) -> float:
	for i: int in int(most / S):
		if until.call():
			return i * S
		sim.step()
	return INF


func _sea() -> void:
	var sim := _land()
	# across the sand at the calm pace of somebody who looks around
	sim.at = Vector2(-4, 26)
	for goal: Vector2 in [Vector2(-6.5, 19), Vector2(-3, 9)]:
		check(_walk_to(sim, goal) < 4.0, "low tide: one walks over the sand to %s" % goal)
	check(not _heard(sim, "swept"), "unharmed")
	sim.at = Vector2(-6.5, 19)
	sim.move = Vector2.ZERO
	check(_wait(sim, func() -> bool: return _heard(sim, "warns")) < NerethSim.DRY and not _heard(sim, "rises"), "the conches warn before the sea comes back")
	var left := _wait(sim, func() -> bool: return _heard(sim, "swept"))
	check(left > 4.0 and left < NerethSim.WARNS + NerethSim.MOVES, "who stays is swept away, but has time to run (%.1f s)" % left)
	check(sim.energy < LandSim.ENERGY, "and loses light")
	check(_wait(sim, func() -> bool: return sim.flight == null) < 1.6 and not sim.deep(sim.at) and sim.ground(sim.at) > -0.3, "but lands on the shore")
	_wait(sim, func() -> bool: return sim.tide == NerethSim.Tide.HIGH)
	sim.at = Vector2(-5, 23.5)
	sim.before = sim.at
	_wait(sim, func() -> bool: return sim.flight == null and not sim.deep(sim.at), 2.0)
	sim.events.clear()
	for i: int in 200:
		sim.move = Vector2.UP
		sim.step()
	check(not _heard(sim, "swept") and not sim.deep(sim.at, 0.05), "the high sea stops one at the beach and takes nothing")
	# whatever one does, one never stands in the deep
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var wrong := 0
	var jumps := 0
	for i: int in 40:
		var pier: Array = NerethSim.PIERS[i % NerethSim.PIERS.size()]
		sim.at = pier[0]
		sim.before = sim.at
		sim.flight = null
		sim.aboard = null
		for k: int in 500:
			if k % 25 == 0:
				sim.move = Vector2.from_angle(dice.randf() * TAU) if k % 50 else ((pier[1] as Vector2) - sim.at).normalized()
			sim.step()
			if sim.flight == null and sim.aboard == null:
				wrong += int(sim.deep(sim.at, 0.06))
				jumps += int(sim.at.distance_to(sim.before) > 1.1)
	check(wrong == 0 and jumps == 0, "nobody stands in the deep or jumps aside (%d, %d times)" % [wrong, jumps])


func _walk_to(sim: LandSim, goal: Vector2) -> float:
	return _wait(sim, func() -> bool:
		sim.move = (goal - sim.at).normalized()
		return sim.at.distance_to(goal) < 0.4, 12.0)


func _boats() -> void:
	var sim := _land()
	for boat: NerethSim.Boat in sim.boats:
		for i: int in 2:
			_set_sea(sim, false)
			sim.events.clear()
			sim.at = boat.shore[i]
			sim.before = sim.at
			sim._ashore = true
			_walk_to(sim, boat.ends[i])
			check(sim.aboard == null, "at low tide the boat lies too low")
			_set_sea(sim, true)
			sim.move = Vector2.ZERO
			check(_wait(sim, func() -> bool: return sim.aboard == boat, 8.0) < 6.0, "at high tide it comes and takes one in %s" % boat.ends[i])
			check(_wait(sim, func() -> bool: return sim.aboard == null and sim.flight == null, 9.0) < 6.0 and sim.at.distance_to(boat.shore[1 - i]) < 0.4, "and carries to the other pier %s" % boat.ends[1 - i])
			check(_wait(sim, func() -> bool: return sim.aboard != null, 1.5) == INF and sim.air == 0.0, "where one stays")


func _things() -> void:
	var sim := _land()
	sim.at = NerethSim.CONCHES[1] + Vector2(0, 3)
	sim.light(true)
	check(_wait(sim, func() -> bool: return sim.tide == NerethSim.Tide.RISES) < 2.5 and _heard(sim, "conch"), "a conch in the light calls the sea, and the lantern finds it by itself")
	sim.light(false)
	_wait(sim, func() -> bool: return sim.tide == NerethSim.Tide.HIGH and sim.conches[1].rest <= 0.0)
	sim.light(true)
	check(_wait(sim, func() -> bool: return sim.tide == NerethSim.Tide.FALLS) < 2.5, "or sends it away")
	sim.light(false)
	for i: int in NerethSim.PEARLS.size():
		sim.events.clear()
		sim.at = NerethSim.PEARLS[i] + Vector2(0, 2.2)
		sim.before = sim.at
		sim.energy = LandSim.ENERGY
		_set_sea(sim, i != NerethSim.HIGH_PEARL)
		check(not sim.secret_open(i), "the shell %d is closed at the wrong tide" % i)
		_set_sea(sim, i == NerethSim.HIGH_PEARL)
		sim.light(true)
		check(_wait(sim, func() -> bool: return _heard(sim, "kindled"), 8.0) < 5.0, "the pearl %d can be woken" % i)
	check(NerethSim.new([], [], 1, [0, 2]).secrets == [1.0, 0.0, 1.0], "pearls woken before still shine")
	sim.at = NerethSim.NACREA + Vector2(0, 2)
	check(sim.thing_near()["title"] == "Nacrea", "Nacrea talks to who comes")


func _guests() -> void:
	var cards: Array[StringName] = [&"echo", &"gejzer"]
	for random_seed: int in range(1, 9):
		var sim := NerethSim.new([&"perlosz", &"rootusk", &"tidara", &"benthra", &"rimvald", &"fulmi", &"kettlo"], cards, random_seed)
		sim.leave_track()
		var fine := sim.bed(sim.track) >= -0.05 and sim.parcels.size() == LandSim.PARCELS
		for spot: Vector2 in sim.parcels:
			fine = fine and sim.bed(spot) >= -0.05
		for c: LandSim.Creature in sim.creatures:
			fine = fine and not sim.deep(c.at)
		check(fine, "everybody and everything starts on land (%d)" % random_seed)
		for i: int in int(40.0 / S):
			sim.step()
		for c: LandSim.Creature in sim.creatures:
			if not c.wisp:
				check(not sim.deep(c.at, 0.1), "%s is not in the deep (%d)" % [c.card, random_seed])


func _names(trip: Expedition) -> Array:
	return trip.sim.creatures.filter(func(c: LandSim.Creature) -> bool: return not c.wisp).map(func(c: LandSim.Creature) -> StringName: return c.card)


func _trips() -> void:
	var game := {"trips": 3, "cards": [], "strangers": {}, "looks": [], "sparks": 0}
	Collection.prepare(game)
	Trade.prepare(game)
	Strangers.prepare(game)
	Lands.prepare(game)
	Lands.visit(game, Lands.NERETH)
	var trip := Expedition.new(game, 4)
	check(trip.sim is NerethSim, "the colossus went to Nereth")
	var first := _names(trip)
	check(&"perlosz" in first and &"rootusk" in first and first.size() in [3, 4], "water lives here, a guest or two come (%s)" % [first])
	check(first == _names(Expedition.new(game, 9)), "going in and out does not change the guests")
	var sparks := Trade.sparks(game)
	check(not Lands.kindle(game, Lands.NERETH, 1) and not Lands.kindle(game, Lands.NERETH, 1) and Trade.sparks(game) == sparks + Lands.SECRET, "a pearl pays once")
	check((Expedition.new(game, 4).sim as NerethSim).secrets[1] >= 1.0, "and still shines next time")
	check(not Lands.kindle(game, Lands.NERETH, 0) and Lands.kindle(game, Lands.NERETH, 2) and Trade.has_look(game, &"perla"), "three pearls: the flame of Nereth")
	check(not Trade.has_look(game, &"zar") and Lands.secrets(game, Lands.CYNDRA).is_empty(), "and nothing of Cyndra")
	var saved: Dictionary = JSON.parse_string(JSON.stringify(game))
	Lands.prepare(saved)
	check(Lands.secrets(saved, Lands.NERETH).size() == 3 and Lands.here(saved) == Lands.NERETH, "all of it is in the save")
	game["strangers"]["tracks"] = Strangers.TRACKS
	check(Expedition.new(game, 4).stranger == &"kettlo", "the tracks lead to the kettle here too")


## Somebody who reacts late, somewhere near the one they look for, with the sea around.
func _casual() -> void:
	for id: StringName in [&"perlosz", &"rootusk", &"tidara", &"benthra", &"rimvald", &"gejzer"]:
		var got := 0
		for i: int in 20:
			var heroes: Array[StringName] = []
			var cards: Array[StringName] = []
			(cards if id == &"gejzer" else heroes).append(id)
			var sim := NerethSim.new(heroes, cards, i * 7 + 2)
			var c := sim.creatures[0]
			var best := Vector2.INF
			for way: Array in NerethSim.WAYS:
				for k: int in way.size() - 1:
					for t: int in 5:
						var spot := (way[k] as Vector2).lerp(way[k + 1], t / 5.0)
						if spot.distance_to(c.at) > 7.0 and sim.bed(spot) > -0.1 and spot.distance_to(c.at) < best.distance_to(c.at):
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
