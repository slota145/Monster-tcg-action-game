extends "res://tests/test_base.gd"
## Base of test_casual_easy / _normal / _hard and their second halves (apart, so they run side by side).
## Can a person new to the game win? tests/casual_player.gd plays every hero against every rival.

const Casual := preload("res://tests/casual_player.gd")
## Against each of the rivals; about 180 fights for every hero.
const GAMES := 9
## Smallest and greatest share of wins for each level, for every hero.
const RANGE: Array[Vector2] = [Vector2(0.75, 1.0), Vector2(0.4, 0.96), Vector2(0.03, 0.55)]


## Set by the tests.
var level := 0
## Which half of the heroes.
var half := 0


func run() -> void:
	for n: int in Heroes.IDS.size():
		if n % 2 != half:
			continue
		var a := Heroes.IDS[n]
		var won := 0
		for b: StringName in Heroes.IDS:
			for i: int in GAMES:
				var sim := BattleSim.new()
				sim._dice.seed = i + 1
				var me := sim.add(Heroes.get_hero(a), 0, Vector2(-7.5, 0))
				var player := Casual.new(sim, me, i * 7 + 1)
				var ai := BattleAi.new(sim, sim.add(Heroes.get_hero(b), 1, Vector2(7.5, 0)), level as BattleAi.Level, i * 5 + 3)
				while not sim.over:
					player.step()
					ai.step()
					sim.step()
					sim.events.clear()
				won += int(sim.winner == 0)
		var share := won / float(GAMES * Heroes.IDS.size())
		check(share >= RANGE[level].x and share <= RANGE[level].y, "level %d, %s: a new player wins %d%%" % [level, a, roundi(share * 100)])
