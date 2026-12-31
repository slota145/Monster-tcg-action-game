extends "res://tests/test_base.gd"
## Can a person new to the game win? tests/casual_player.gd plays every hero against every rival.

const Casual := preload("res://tests/casual_player.gd")
const GAMES := 10
## Smallest and greatest share of wins for each level, for every hero.
const RANGE: Array[Vector2] = [Vector2(0.75, 1.0), Vector2(0.4, 0.96), Vector2(0.03, 0.55)]


func run() -> void:
	for level: int in 3:
		for a: StringName in Heroes.IDS:
			var won := 0
			for b: StringName in Heroes.IDS:
				for i: int in GAMES:
					var sim := BattleSim.new()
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
