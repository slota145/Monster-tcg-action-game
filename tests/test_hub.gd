extends "res://tests/test_base.gd"
## Walking in the town on the colossus: everything can be reached, nobody falls off or walks through walls and merchants.

## Who stands where (loaded late: the market needs the autoloads).
var MARKET: Dictionary


func run() -> void:
	MARKET = (load("res://src/ui/market.gd") as GDScript).get_script_constant_map()
	var nobody: Array[StringName] = []
	var sim := HubSim.new(nobody, 1)
	check(HubSim.is_free(sim.at), "the keeper starts on free ground")
	for line: Array in HubSim.PATHS:
		for i: int in line.size() - 1:
			for k: int in 11:
				var spot: Vector2 = (line[i] as Vector2).lerp(line[i + 1], k / 10.0)
				if not HubSim.is_free(spot):
					check(false, "the way is free at %s" % spot)
	_reach(sim)
	_edges()
	_strolls()
	for id: StringName in Heroes.IDS:
		check(Talk.LINES.get(id, []).size() >= 2, "%s has something to say" % id)
	var friends: Array[StringName] = [&"iskrak"]
	sim = HubSim.new(friends, 1)
	sim.walkers[0].at = sim.at + Vector2(1.5, 0.0)
	sim.walkers[0].goal = sim.walkers[0].at
	sim.move = Vector2.RIGHT
	var closest := INF
	for i: int in 90:
		sim.step()
		closest = minf(closest, sim.at.distance_to(sim.walkers[0].at))
	check(closest > 0.6 and sim.at.x > sim.walkers[0].at.x + 1.0, "the keeper slides past a hero (%.2f m)" % closest)


## Floods the town from the start and looks at what can be reached.
func _reach(sim: HubSim) -> void:
	for one: Array in MARKET.PEOPLE:
		sim.add_solid(one[1])
	for at: Vector2 in MARKET.RIVALS_AT:
		sim.add_solid(at)
	var seen := {Vector2i(0, 9): true}
	var queue: Array[Vector2i] = [Vector2i(0, 9)]
	while not queue.is_empty():
		var c: Vector2i = queue.pop_back()
		for way: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			var next := c + way
			var spot := Vector2(next) * 0.4
			if not seen.has(next) and sim.settle(spot).distance_to(spot) < 0.01:
				seen[next] = true
				queue.append(next)
	check(seen.size() > 2500, "there is a lot of room (%d)" % seen.size())
	var goals: Dictionary[String, Vector2] = {"the arena": MARKET.ARENA_AT, "the dock": MARKET.DOCK_AT, "the tree": MARKET.TREE_AT, "the neck": HubSim.LOOKOUT, "a rival": MARKET.RIVALS_AT[0]}
	for one: Array in MARKET.PEOPLE:
		goals[one[3]] = one[1]
	for i: int in HubSim.TERRACES.size():
		goals["terrace %d" % i] = HubSim.TERRACES[i]
	for goal: String in goals:
		var ok := seen.keys().any(func(c: Vector2i) -> bool: return (Vector2(c) * 0.4).distance_to(goals[goal]) < 1.7)
		check(ok, "one can walk to: " + goal)


## Whoever pushes against the edge for a long time stays on the town.
func _edges() -> void:
	var nobody: Array[StringName] = []
	var fine := true
	for i: int in 24:
		var sim := HubSim.new(nobody, 1)
		for k: int in 900:
			sim.move = Vector2.from_angle(i * TAU / 24.0 + 0.7 * sin(k * 0.02))
			sim.step()
			fine = fine and HubSim._inside(sim.at).distance_to(sim.at) < 0.01
		for s: Vector3 in HubSim.solids():
			fine = fine and sim.at.distance_to(Vector2(s.x, s.y)) > s.z + HubSim.BODY * 0.5
	check(fine, "nobody falls off the colossus or stands in a wall")


func _strolls() -> void:
	var people: Array[StringName] = [&"iskrak", &"glazomir", &"szkwalia", &"velmo", &"tidara"]
	var far := 0.0
	var wrong := ""
	for luck: int in [1, 2, 3]:
		var sim := HubSim.new(people, luck)
		sim.at = Vector2(21.0, -9.0)
		var solid := HubSim.solids()
		for one: Array in MARKET.PEOPLE:
			solid.append(Vector3(one[1].x, one[1].y, 0.4))
		for at: Vector2 in MARKET.RIVALS_AT:
			solid.append(Vector3(at.x, at.y, 0.4))
		for k: int in 60 * 100:
			sim.step()
			for one: HubSim.Walker in sim.walkers:
				far += one.at.distance_to(one.before)
				if k % 10 == 0:
					for s: Vector3 in solid:
						if one.at.distance_to(Vector2(s.x, s.y)) < s.z + 0.05:
							wrong = "%s walks into %s" % [one.id, s]
	check(wrong == "", "the heroes walk around things " + wrong)
	check(far > 300.0, "and they really walk (%d m)" % far)
