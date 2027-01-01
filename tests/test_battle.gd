extends "res://tests/test_base.gd"
## The rules of the fight, and AI duels: every one ends, better AI wins more, no hero is hopeless.


func run() -> void:
	_elements()
	_rules()
	_duels()


func _elements() -> void:
	var fire: Array[Elements.Kind] = [Elements.Kind.FIRE]
	var both: Array[Elements.Kind] = [Elements.Kind.FIRE, Elements.Kind.EARTH]
	check(Elements.multiplier(Elements.Kind.WATER, fire) == Elements.STRONG and Elements.multiplier(Elements.Kind.AIR, fire) == Elements.WEAK, "strong and weak elements")
	check(Elements.multiplier(Elements.Kind.LIGHT, [Elements.Kind.DARK] as Array[Elements.Kind]) == Elements.STRONG
		and Elements.multiplier(Elements.Kind.DARK, [Elements.Kind.LIGHT] as Array[Elements.Kind]) == Elements.STRONG, "light and darkness")
	check(is_equal_approx(Elements.multiplier(Elements.Kind.WATER, both), Elements.STRONG * Elements.WEAK), "two elements multiply")
	check(Elements.multiplier(Elements.Kind.NONE, fire) == 1.0, "neutral attack")


func _pair(a: StringName, b: StringName, gap := 4.0) -> BattleSim:
	var sim := BattleSim.new()
	sim.rocks.clear()
	sim.bushes.clear()
	sim.add(Heroes.get_hero(a), 0, Vector2(-gap * 0.5, 0))
	sim.add(Heroes.get_hero(b), 1, Vector2(gap * 0.5, 0))
	return sim


func _go(sim: BattleSim, seconds: float) -> void:
	for i: int in roundi(seconds / BattleSim.STEP):
		sim.step()


func _rules() -> void:
	var sim := _pair(&"iskrak", &"glazomir")
	var a := sim.fighters[0]
	var b := sim.fighters[1]
	check(sim.cast(a, 0, Vector2.RIGHT) and not sim.cast(a, 0, Vector2.RIGHT), "an attack has to wait for the next")
	_go(sim, 0.4)
	check(is_equal_approx(b.health, b.hero.health - 48.0), "a shot hurts once (%.1f)" % b.health)
	check(not sim.cast(a, 4, Vector2.RIGHT), "no ultimate without a full charge")
	a.charge = 100.0
	check(sim.cast(a, 4, Vector2(4, 0)), "ultimate with a full charge")
	_go(sim, 1.0)
	check(sim.zones.size() == 1 and b.part() > 0.97, "the ultimate is marked first")
	_go(sim, 0.5)
	check(b.part() < 0.85 and not sim.pools.is_empty(), "then it hurts and leaves lava")
	check(a.charge < 50.0, "the charge is used up")

	sim = _pair(&"iskrak", &"glazomir")
	sim.cast(sim.fighters[0], 2, Vector2(4, 0))
	_go(sim, 0.6)
	sim.cast(sim.fighters[1], BattleSim.DODGE, Vector2.DOWN)
	_go(sim, 0.4)
	check(sim.fighters[1].part() == 1.0, "a dodge in time saves from a blast")

	sim = _pair(&"glazomir", &"iskrak")
	sim.cast(sim.fighters[0], 2, Vector2.RIGHT)
	_go(sim, 0.2)
	sim.cast(sim.fighters[1], 0, Vector2.LEFT)
	_go(sim, 0.4)
	check(sim.fighters[0].part() == 1.0 and sim.fighters[0].shield < 300.0, "the shield takes the hurt")
	_go(sim, 4.0)
	check(sim.fighters[0].shield == 0.0, "the shield runs out")

	sim = _pair(&"glazomir", &"iskrak")
	sim.cast(sim.fighters[0], 1, Vector2.RIGHT)
	_go(sim, 0.45)
	check(sim.fighters[1].stun > 0.0 and not sim.cast(sim.fighters[1], 0, Vector2.LEFT), "stunned: cannot attack")

	sim = _pair(&"iskrak", &"glazomir", 8.0)
	var rock := BattleSim.Rock.new()
	sim.rocks.append(rock)
	sim.cast(sim.fighters[0], 0, Vector2.RIGHT)
	_go(sim, 1.0)
	check(sim.fighters[1].part() == 1.0 and rock.health < 320.0, "rocks stop shots")
	rock.health = 10.0
	sim.cast(sim.fighters[0], 0, Vector2.RIGHT)
	_go(sim, 0.5)
	check(sim.rocks.is_empty(), "and break")
	sim.bushes = [Vector3(4, 0, 1.5)]
	sim.fighters[1].revealed = 0.0
	check(not sim.sees(sim.fighters[0], sim.fighters[1]) and sim.nearest_seen(sim.fighters[0]) == null, "a bush hides")
	sim.fighters[0].at = Vector2(2.5, 0)
	check(sim.sees(sim.fighters[0], sim.fighters[1]), "but not from close")
	sim.fighters[0].move = Vector2(-1, -1) * 9.0
	_go(sim, 6.0)
	check(sim.fighters[0].at.x >= -BattleSim.HALF.x and sim.fighters[0].at.y >= -BattleSim.HALF.y, "nobody leaves the arena")

	sim = _pair(&"iskrak", &"glazomir")
	sim.limit = 1.0
	sim.fighters[0].health = 1970.0
	sim.fighters[1].health = 2000.0
	_go(sim, 1.2)
	check(sim.over and sim.winner == 0, "time up: the greater part of health wins")


static func duel(a: StringName, b: StringName, la: BattleAi.Level, lb: BattleAi.Level, random_seed: int) -> BattleSim:
	var sim := BattleSim.new()
	var fa := sim.add(Heroes.get_hero(a), 0, Vector2(-9, 0))
	var fb := sim.add(Heroes.get_hero(b), 1, Vector2(9, 0))
	var ai: Array[BattleAi] = [BattleAi.new(sim, fa, la, random_seed * 2 + 1), BattleAi.new(sim, fb, lb, random_seed * 2 + 2)]
	while not sim.over:
		for one: BattleAi in ai:
			one.step()
		sim.step()
		sim.events.clear()
	return sim


func _duels() -> void:
	var count := 14  # heroes are compared between good players; tests/test_casual_*.gd look after new ones
	var wins: Dictionary[StringName, int] = {}
	var seconds := 0.0
	var timeouts := 0
	for a: StringName in Heroes.IDS:
		for b: StringName in Heroes.IDS:
			if a == b:
				continue
			var won := 0
			for i: int in count:
				var sim := duel(a, b, BattleAi.Level.HARD, BattleAi.Level.HARD, i)
				seconds += sim.time
				timeouts += int(sim.time >= sim.limit)
				won += int(sim.winner == 0)
				if sim.winner >= 0:
					var winner: StringName = [a, b][sim.winner]
					wins[winner] = wins.get(winner, 0) + 1
			print("     %s - %s: %d%%" % [a, b, roundi(100.0 * won / count)])
	var average := seconds / (count * Heroes.IDS.size() * (Heroes.IDS.size() - 1))
	print("     average %.0f s, time ran out %d times" % [average, timeouts])
	check(average > 18.0 and average < 75.0, "a duel takes a sensible time")
	for id: StringName in Heroes.IDS:
		var rate: float = wins.get(id, 0) / (count * 2.0 * (Heroes.IDS.size() - 1))
		check(rate > 0.3 and rate < 0.7, "%s wins %d%%" % [id, roundi(rate * 100)])
	var better := 0
	for i: int in count:
		better += int(duel(&"iskrak", &"iskrak", BattleAi.Level.HARD, BattleAi.Level.EASY, i).winner == 0)
	check(better >= count * 0.75, "hard AI beats easy AI (%d of %d)" % [better, count])
