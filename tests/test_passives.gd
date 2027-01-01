extends "res://tests/test_base.gd"
## What makes each hero different (src/battle/passives.gd) and the unique cards that only one hero may use.

var sim: BattleSim
var a: BattleSim.Fighter
var b: BattleSim.Fighter


func run() -> void:
	_words()
	_ignik()
	_boldrum()
	_squalia()
	_perlok()
	_lumoth()
	_ashorn()
	_velmo()
	_fulmi()
	_kettlo()
	_rootusk()
	_umbrelle()
	_basalda()
	_rimvald()
	_glimra()
	_tarkana()
	_sirrok()
	_ossandra()
	_benthra()
	_aurelin()
	_morvane()
	_mirello()
	_carmesine()
	_tidara()
	_every_role()
	_unique()


func _duel(mine: StringName, theirs: StringName = &"szkwalia", gap := 4.0) -> void:
	sim = BattleSim.new()
	sim.rocks.clear()
	sim.bushes.clear()
	a = sim.add(Heroes.get_hero(mine), 0, Vector2(-gap * 0.5, 0))
	b = sim.add(Heroes.get_hero(theirs), 1, Vector2(gap * 0.5, 0))


func _go(seconds: float) -> void:
	for i: int in roundi(seconds / BattleSim.STEP):
		sim.step()


func _heard(what: String) -> int:
	return sim.events.filter(func(event: Dictionary) -> bool: return event["what"] == what).size()


func _lost(f: BattleSim.Fighter) -> float:
	return f.hero.health - f.health


func _words() -> void:
	var seen := {}
	for id: StringName in Heroes.IDS:
		var hero := Heroes.get_hero(id)
		seen[hero.passive] = true
		check(hero.passive != Passives.Kind.NONE and Passives.title(hero.passive) != "" and Passives.about(hero.passive) in Cards.details(Cards.get_card(id)), "%s has a passive, and the card says so" % id)
	check(seen.size() == Heroes.IDS.size(), "every hero has one of their own")


func _ignik() -> void:
	_duel(&"iskrak")
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.5)
	var plain := _lost(b)
	b.burn = 1.0
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.5)
	check(is_equal_approx(_lost(b) - plain, plain * Passives.OIL), "Ignik: a basic attack hurts more somebody who burns")
	_duel(&"iskrak")
	sim.cast(a, 2, Vector2(4, 0))
	_go(1.0)
	check(b.burn > 0.0, "a card of fire sets on fire")


func _boldrum() -> void:
	var hurt: Array[float] = []
	for near: bool in [false, true]:
		_duel(&"iskrak", &"glazomir")
		if near:
			var rock := BattleSim.Rock.new()
			rock.at = b.at + Vector2(0, 2.4)
			sim.rocks.append(rock)
		sim.cast(a, 0, Vector2.RIGHT)
		_go(0.5)
		hurt.append(_lost(b))
	check(is_equal_approx(hurt[1], hurt[0] * Passives.ROCK), "Boldrum: hurt less next to a rock (%d, %d)" % [hurt[0], hurt[1]])


func _squalia() -> void:
	_duel(&"szkwalia", &"iskrak", 3.0)
	sim.cast(a, BattleSim.DODGE, Vector2.UP)
	_go(0.3)
	var wait := a.waits[BattleSim.DODGE]
	sim.cast(a, 1, b.at - a.at)
	_go(0.2)
	check(_heard("wind") == 1 and a.waits[BattleSim.DODGE] < wait - Passives.WIND, "Squalia: a hit with a skill brings the dodge back")


func _perlok() -> void:
	_duel(&"perlosz")
	sim.call("_heal", a, 90.0)
	check(is_equal_approx(a.shield, 90.0), "Perlok: healing above full health becomes a shield")
	for i: int in 9:
		sim.call("_heal", a, 90.0)
	check(a.shield <= Passives.SPILL_MOST, "but not without end")
	_duel(&"perlosz")
	sim.cast(a, 3, Vector2.RIGHT)
	_go(0.2)
	check(a.shield > a.hero.skills[3].damage + 30.0, "also on top of the shield from a card (%d)" % a.shield)
	_duel(&"iskrak")
	sim.call("_heal", a, 90.0)
	check(a.shield == 0.0, "nobody else has it")


func _lumoth() -> void:
	var hurt: Array[float] = []
	for gap: float in [3.0, 9.0]:
		_duel(&"switka", &"iskrak", gap)
		sim.cast(a, 0, Vector2.RIGHT)
		_go(0.8)
		hurt.append(_lost(b))
	check(hurt[1] > hurt[0] * 1.1, "Lumoth: farther is stronger (%d, %d)" % [hurt[0], hurt[1]])


func _ashorn() -> void:
	_duel(&"zgliszcz")
	sim.call("_lose", a, 9999.0)
	check(a.alive() and a.part() < 0.2 and _heard("rise") == 1 and _heard("down") == 0, "Ashorn: gets up from the ashes")
	_go(0.1)
	check(not sim.over, "the fight goes on")
	sim.call("_lose", a, 9999.0)
	_go(0.1)
	check(not a.alive() and sim.over and sim.winner == 1, "only once")


func _velmo() -> void:
	_duel(&"velmo", &"iskrak", 3.0)
	b.waits = [0.0, 5.0, 3.0, 8.0, 0.0, 0.0]
	a.waits = [0.0, 0.0, 0.0, 5.0, 0.0, 0.0]
	sim.cast(a, 2, Vector2.RIGHT)
	_go(0.25)
	check(b.waits[2] > 3.5 and b.waits[1] < 5.0 and a.waits[2] < 5.0 and a.stolen == 1, "Velmo: steals a second from the skill that would be ready first")
	var hurt: Array[float] = []
	for stolen: int in [0, 3]:
		_duel(&"velmo", &"iskrak", 4.0)
		a.stolen = stolen
		sim.cast(a, 1, Vector2(4, 0))
		_go(0.5)
		check(_lost(b) == 0.0, "the watch ticks first")
		_go(0.6)
		hurt.append(_lost(b))
	check(hurt[0] > 50.0 and hurt[1] > hurt[0] * 1.5, "To chyba Twoje?: stolen seconds make it stronger (%d, %d)" % [hurt[0], hurt[1]])


func _fulmi() -> void:
	_duel(&"fulmi", &"iskrak", 6.0)
	for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.UP]:
		a.waits[BattleSim.DODGE] = 0.0
		sim.cast(a, BattleSim.DODGE, way)
		_go(0.4)
	check(sim.parcels.size() == Passives.PARCELS, "Fulmi: dodges leave two parcels at most")
	sim.cast(a, 0, b.at - a.at)
	_go(0.6)
	check(sim.parcels.size() == 2 and _lost(b) > 0.0, "a basic attack does not open them")
	var before := _lost(b)
	sim.cast(a, 3, b.at - a.at)
	_go(1.2)
	check(sim.parcels.is_empty() and _heard("current") == 2 and _lost(b) > before + 100.0, "a skill sends current from both")
	_duel(&"fulmi", &"iskrak", 6.0)
	var rock := BattleSim.Rock.new()
	sim.rocks.append(rock)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.4)
	check(_lost(b) == 0.0, "Ekspres: a rock stops it")
	_duel(&"fulmi", &"iskrak", 6.0)
	sim.rocks.append(BattleSim.Rock.new())
	sim.cast(a, BattleSim.DODGE, Vector2.LEFT)
	_go(0.3)
	sim.parcels[0].at = Vector2(0, 5)
	sim.cast(a, 1, Vector2.LEFT)
	_go(0.25)
	check(_lost(b) > 80.0, "but not when it goes through a parcel (%d)" % _lost(b))
	var bolts: Array[int] = []
	for more: bool in [false, true]:
		_duel(&"fulmi", &"iskrak", 6.0)
		a.charge = 100.0
		if more:
			sim.call("_leave_parcel", a)
		b.at = Vector2(9, 7)
		b.health = 99999.0
		sim.cast(a, 4, Vector2(6, 0))
		_go(3.5)
		bolts.append(_heard("blast"))
	check(bolts[1] == bolts[0] + 1, "Burza za pobraniem: a parcel adds a bolt (%d, %d)" % [bolts[0], bolts[1]])


func _kettlo() -> void:
	_duel(&"kettlo", &"iskrak", 3.0)
	sim.cast(b, 0, Vector2.LEFT)
	_go(0.4)
	var taken := a.pressure
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.5)
	check(taken > 0.0 and a.pressure > taken, "Kettlo: blows taken and given raise the pressure")
	a.pressure = BattleSim.FULL
	a.waits[2] = 5.0
	_go(0.1)
	check(a.giant > 0.0 and a.waits[2] == 0.0 and a.body > BattleSim.BODY and a.skill(0) == a.hero.giant and _heard("boil") == 1, "a giant comes out, everything is ready")
	b.at = a.at + Vector2(3, 0)
	var before := b.health
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.3)
	check(before - b.health > 80.0, "and his fists hurt (%d)" % (before - b.health))
	_go(Passives.GIANT_TIME)
	check(a.giant == 0.0 and a.body == BattleSim.BODY and a.skill(0) == a.hero.basic and a.pressure < 50.0, "then there is only a kettle again")
	_duel(&"kettlo", &"iskrak", 8.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(1.0)
	check(not sim.sees(b, a), "Gwizdek: steam hides Kettlo")
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.2)
	check(sim.sees(b, a), "until he attacks")
	b.at = a.at + Vector2(2.4, 0)
	before = b.health
	_go(1.0)
	check(b.health < before, "and it scalds")
	_duel(&"kettlo", &"iskrak", 8.0)
	a.charge = 100.0
	sim.cast(a, 4, Vector2(6, 0))
	_go(2.5)
	check(_lost(b) > 250.0 and sim.pools.size() >= 3, "Wrzątek: fists and boiling puddles (%d)" % _lost(b))


func _rootusk() -> void:
	_duel(&"rootusk", &"glazomir", 2.0)
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.3)
	var still := _lost(b)
	_duel(&"rootusk", &"glazomir", 2.0)
	a.at.x = -9.0
	a.move = Vector2.RIGHT
	_go(1.1)
	check(a.run > 0.4 and a.run < 0.6, "Z rozpędu: running fills it (%.2f)" % a.run)
	a.run = 1.0
	a.at = b.at - Vector2(2, 0)
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.2)
	check(absf(_lost(b) / still - 1.0 - Passives.RUNNING) < 0.02 and a.run < 0.2, "a blow at full run hurts more and uses it up")
	_duel(&"rootusk", &"glazomir", 4.0)
	a.charge = 0.0
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.6)
	var ran := _lost(b)
	check(ran > 0.0 and b.slow > 0.0 and a.at.x > b.at.x, "Zaorane: runs through, and the mud slows (%d)" % roundi(ran))
	_go(0.7)
	check(_lost(b) > ran and b.root > 0.0, "roots catch who stays in the furrow")
	b.move = Vector2.DOWN
	var at := b.at
	_go(0.3)
	check(b.at.distance_to(at) < 0.1 and sim.cast(b, 0, Vector2.RIGHT), "they hold the legs, not the hands")
	_go(0.3)
	check(sim.cast(b, BattleSim.DODGE, Vector2.DOWN) and b.root == 0.0, "a dodge tears free")


func _umbrelle() -> void:
	_duel(&"umbrelle", &"iskrak", 6.0)
	var home := a.at
	check(a.shade == home, "the shadow begins beside her")
	sim.cast(a, 3, Vector2.RIGHT)
	_go(0.16)
	check(a.shade == home and sim.shots.size() == 1, "her skill first")
	a.at = Vector2(-3, 5)
	_go(1.0)
	var both := _lost(b)
	_duel(&"umbrelle", &"iskrak", 6.0)
	a.hero.passive = Passives.Kind.NONE
	sim.cast(a, 3, Vector2.RIGHT)
	_go(1.2)
	a.hero.passive = Passives.Kind.SHADE
	check(both > _lost(b) * 1.3 and both < _lost(b) * 1.5, "then the shadow repeats it, weaker (%d, alone %d)" % [roundi(both), roundi(_lost(b))])
	_duel(&"umbrelle", &"iskrak", 2.0)
	a.shade = Vector2(6, 0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.6)
	check(a.at.distance_to(Vector2(6, 0)) < 0.3 and a.shade.distance_to(Vector2(-1, 0)) < 0.3 and _lost(b) > 50.0, "Zamiana: they change places, darkness stays behind (%d)" % roundi(_lost(b)))
	_duel(&"umbrelle", &"glazomir", 6.0)
	a.charge = 100.0
	b.at = Vector2(3, 1.5)
	sim.cast(a, 4, Vector2(6, 0))
	_go(1.3)
	var day := _lost(b)
	b.at = Vector2(3, 1.5)
	_go(0.7)
	check(day > 0.0 and _lost(b) == day, "Ani dzień, ani noc: the day half strikes, the night passes by")
	b.at = Vector2(3, -1.5)
	_go(1.0)
	check(_lost(b) == day, "and who crosses in time is safe (%d)" % roundi(day))


func _basalda() -> void:
	_duel(&"basalda", &"szkwalia", 14.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(5.0)
	check(sim.pools.is_empty() and sim.rocks.size() == 1 and sim.rocks[0].crust == a.id, "her fire cools down into a rock")
	var rock := sim.rocks[0]
	b.at = rock.at + Vector2(rock.radius + 1.4, 0)
	a.waits[1] = 0.0
	sim.cast(a, 1, (rock.at - a.at).normalized())
	_go(1.2)
	check(rock not in sim.rocks and _lost(b) > 60.0, "Dokładka melts it, and it splashes (%d)" % roundi(_lost(b)))
	_duel(&"basalda", &"szkwalia", 14.0)
	for i: int in 4:
		a.waits[1] = 0.0
		a.at = Vector2(-7, -4 + i * 3)
		sim.cast(a, 1, Vector2.RIGHT)
		_go(1.3)
	_go(3.5)
	check(sim.rocks.size() == Passives.CRUSTS, "never more than two rocks")
	_go(Passives.CRUST_TIME)
	check(sim.rocks.is_empty(), "and they do not stay")


func _rimvald() -> void:
	_duel(&"rimvald", &"iskrak", 5.0)
	sim.cast(b, 0, Vector2.LEFT)
	_go(0.6)
	var now := _lost(a)
	check(now > 0.0 and absf(a.frozen - now) < 1.0, "half of a blow freezes (%d and %d)" % [roundi(now), roundi(a.frozen)])
	_go(Passives.FROZEN_TIME)
	check(a.frozen == 0.0 and absf(_lost(a) - now * 2.0) < 1.0, "and hurts later")
	_duel(&"rimvald", &"iskrak", 5.0)
	a.frozen = 100.0
	a.frozen_left = 3.0
	sim.cast(a, 1, Vector2.RIGHT)
	_go(1.0)
	check(a.frozen == 0.0 and _lost(a) == 0.0 and _heard("ice_breaks") == 1, "unless he lands a skill first")
	a.frozen = 400.0
	a.frozen_left = 0.01
	a.health = 50.0
	_go(0.1)
	check(not a.alive(), "frozen wounds can kill: he is not immortal")
	# thin ice: who runs on it cannot stop
	var slid: Array[float] = []
	for ice: bool in [false, true]:
		_duel(&"rimvald", &"iskrak", 6.0)
		if ice:
			sim.cast(a, 1, Vector2.RIGHT)
			_go(0.9)
		b.at = Vector2(2, 0)
		b.push = Vector2.ZERO
		b.glide = Vector2(-4, 0)
		_go(0.4)
		slid.append(2.0 - b.at.x)
	check(slid[0] < 0.1 and slid[1] > 0.8 and slid[1] < 3.0, "Cienki lód: no brakes (%.1f and %.1f)" % [slid[0], slid[1]])
	_duel(&"rimvald", &"iskrak", 9.0)
	a.charge = 100.0
	sim.cast(a, 4, Vector2.RIGHT)
	_go(0.9)
	sim.cast(b, 0, Vector2.LEFT)
	_go(0.6)
	check(_heard("frozen") == 1 and _lost(a) == 0.0, "Zero absolutne: a shot stops in the air")
	_go(1.6)
	check(_lost(a) == 0.0 and _lost(b) > 0.0, "and flies back (%d)" % roundi(_lost(b)))


func _glimra() -> void:
	_duel(&"glimra", &"glazomir", 7.0)
	sim.cast(a, 2, Vector2.RIGHT)
	_go(1.2)
	check(_lost(b) > 0.0 and sim.crystals.size() == 1 and sim.crystals[0].by == a.id, "a skill that hits leaves a crystal")
	for i: int in 5:
		a.waits[2] = 0.0
		sim.cast(a, 2, (b.at - a.at).normalized())
		_go(0.8)
	check(sim.crystals.size() <= Passives.GEMS, "never more than three")
	_go(Passives.GEM_TIME + 0.2)
	check(sim.crystals.is_empty(), "and they go out")
	# one shot through a crystal hurts more than without, but not three times as much
	var hurt: Array[float] = []
	for ways: int in [0, 3, 5]:
		_duel(&"glimra", &"glazomir", 7.0)
		if ways:
			sim._plant(a, Vector2.ZERO, ways)
		sim.cast(a, 0, Vector2.RIGHT)
		_go(1.0)
		hurt.append(_lost(b))
		check(_heard("split") == mini(ways, 1), "%d ways: split once" % ways)
	check(hurt[1] > hurt[0] * 1.05 and hurt[1] < hurt[0] * 1.9 and hurt[2] < hurt[0] * 2.2, "the parts together are not too strong %s" % [hurt])
	_duel(&"glimra", &"glazomir", 7.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(1.0)
	check(sim.crystals.any(func(c: BattleSim.Crystal) -> bool: return c.ways == 5), "Błyskotka stays and splits into five")
	# the more crystals, the more light
	var rays: Array[int] = []
	for count: int in [0, 3]:
		_duel(&"glimra", &"glazomir", 7.0)
		a.charge = 100.0
		for i: int in count:
			sim._plant(a, Vector2(-1.0 + i, -3.0 + i * 3.0), 3)
		sim.cast(a, 4, Vector2.RIGHT)
		var most := 0
		for i: int in 200:
			b.at = Vector2(3, -4)  # away from where it falls
			sim.step()
			most = maxi(most, sim.rays.size())
		rays.append(most)
		_go(2.0)
		check(sim.rays.is_empty() and sim.crystals.is_empty(), "Arcydzieło: in the end all of it shatters")
	check(rays[0] == BattleSim.RAYS_LEAST and rays[1] > rays[0], "Arcydzieło: more crystals, more light %s" % [rays])


func _tarkana() -> void:
	_duel(&"tarkana", &"iskrak", 2.0)
	for i: int in 3:
		check(_heard("sunburst") == 0, "Brawa!: not before the third hit")
		a.waits[0] = 0.0
		b.at = Vector2(1, 0)
		sim.cast(a, 0, Vector2.RIGHT)
		_go(0.4)
	check(_heard("sunburst") == 1 and b.blind > 0.0 and not sim.sees(b, a) and a.streak == 0, "three in a row: the sun bursts and blinds")
	_go(Passives.BLIND)
	check(sim.sees(b, a), "but only for a moment")
	_duel(&"tarkana", &"iskrak", 2.0)
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.3)
	sim._hurt(a, b, b.hero.skills[0], Vector2.LEFT, 1.0)
	check(a.streak == 1, "a basic attack does not break the row")
	sim._hurt(a, b, b.hero.skills[1], Vector2.LEFT, 1.0)
	check(a.streak == 0, "a skill does")
	var answers: Array[float] = []
	var taken: Array[float] = []
	for blow: float in [0.0, 1.0]:
		_duel(&"tarkana", &"glazomir", 3.0)
		a.streak = 1
		a.streak_left = 9.0
		sim.cast(a, 1, Vector2.RIGHT)
		_go(0.3)
		check(a.dare > 0.0 and not sim.cast(a, 0, Vector2.RIGHT), "she waits with open arms")
		if blow:
			sim._hurt(a, b, Cards.get_card(&"slup_zaru").skill, Vector2.LEFT, 1.0)
			check(a.streak == 1, "the row stays")
		taken.append(_lost(a))
		_go(1.8)
		answers.append(_lost(b))
	check(answers[0] > 0.0 and answers[1] > answers[0] * 1.6, "the harder the blow, the harder the answer %s" % [answers])


func _sirrok() -> void:
	var lost: Array[float] = []
	for dodge: bool in [false, true]:
		_duel(&"sirrok", &"iskrak", 6.0)
		if dodge:
			sim.cast(a, BattleSim.DODGE, Vector2.LEFT)
		_go(0.6)
		sim._hurt(a, b, b.hero.skills[1], Vector2.LEFT, 1.0)
		lost.append(_lost(a))
	check(is_equal_approx(lost[1], lost[0] * Passives.CRUMBLE), "Rozsypka: less after a dodge %s" % [lost])
	_duel(&"sirrok", &"iskrak", 6.0)
	sim.cast(a, 1, b.at - a.at)
	_go(0.3)
	check(a.dive > 0.0 and a.safe > 0.0, "Lotne piaski: under the ground nothing reaches him")
	_go(0.5)
	check(a.dive <= 0.0 and a.at.distance_to(Vector2(3, 0)) < 1.5 and b.part() < 1.0, "he comes up where he aimed, and it hurts")
	b.at = a.at + Vector2(2.4, 0)
	var before := b.at.distance_to(sim.pools[0].at)
	_go(1.2)
	check(b.at.distance_to(sim.pools[0].at) < before - 0.5, "the funnel draws in (%.1f -> %.1f)" % [before, b.at.distance_to(sim.pools[0].at)])


func _ossandra() -> void:
	_duel(&"ossandra", &"iskrak", 6.0)
	sim.cast(a, 2, Vector2.UP * 5.0)
	_go(2.0)
	check(sim.bones.size() == 1 and _lost(b) == 0.0, "a skill that missed leaves a bone")
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.55)
	var once := _lost(b)
	check(sim.bones.is_empty() and once > 0.0, "the next hit calls it")
	_go(1.5)
	check(_lost(b) > once + 10.0, "and it goes through the enemy")
	_duel(&"ossandra", &"iskrak", 5.0)
	sim.cast(a, 2, Vector2.RIGHT * 5.0)
	_go(2.0)
	check(sim.bones.is_empty() and _lost(b) > 0.0, "a skill that hit leaves nothing")
	_duel(&"ossandra", &"iskrak", 5.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.6)
	check(b.tied_to == a.id, "Ostatni taniec: a chain ties them")
	b.move = Vector2.RIGHT
	_go(1.2)
	check(b.at.distance_to(a.at) < BattleSim.CHAIN + 0.3, "nobody goes farther than it is long")
	sim.cast(b, BattleSim.DODGE, Vector2.RIGHT)
	_go(0.1)
	check(b.tied_to < 0 and _heard("untied") == 1, "a dodge breaks it")
	_duel(&"ossandra", &"iskrak", 5.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.6)
	var held := _lost(b)
	_go(3.0)
	check(_lost(b) > held + 30.0, "else it closes at the end")


func _benthra() -> void:
	var lost: Array[float] = []
	for part: float in [1.0, 0.39]:
		_duel(&"benthra", &"iskrak", 4.0)
		b.health = b.hero.health * part
		var before := b.health
		sim._hurt(b, a, a.hero.skills[2], Vector2.RIGHT, 1.0)
		lost.append(before - b.health)
	check(absf(lost[1] - lost[0] * Passives.ARIA) < 0.5, "Ostatnia aria: more for who is nearly beaten %s" % [lost])
	var sung: Array[float] = []
	for hold: float in [0.4, 3.0]:
		_duel(&"benthra", &"iskrak", 3.0)
		a.holds = true
		sim.cast(a, 1, Vector2.RIGHT)
		_go(hold)
		sim.let_go(a)
		_go(0.1)
		sung.append(_lost(b))
		check((b.stun > 0.0 or _heard("sung") == 1) and a.note == null, "Wysokie C: the note ends")
	check(sung[0] > 0.0 and sung[1] > sung[0] * 1.5, "the longer, the stronger %s" % [sung])
	_duel(&"benthra", &"iskrak", 5.5)
	a.holds = true
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.5)
	sim.let_go(a)
	_go(0.2)
	check(_lost(b) == 0.0, "a short note does not reach far")
	_duel(&"benthra", &"iskrak", 5.0)
	a.holds = true
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.5)
	sim._hurt(a, b, Cards.get_card(&"slup_zaru").skill, Vector2.LEFT, 1.0)
	_go(1.6)
	check(_heard("note_breaks") == 1 and _lost(b) == 0.0, "a strong hit breaks it")


func _aurelin() -> void:
	var colours: Array[int] = []
	_duel(&"aurelin", &"iskrak", 4.0)
	a.health *= 0.5
	var healed := false
	for i: int in 4:
		colours.append(a.colour)
		var had := a.health
		a.waits[3] = 0.0
		b.at = a.at + Vector2(2.5, 0)
		sim.cast(a, 3, Vector2.RIGHT)
		_go(0.8)
		if i == 0:
			healed = a.health > had + 20.0
		elif i == 1:
			check(b.slow > 0.0, "the blue one slows")
	check(colours == [0, 1, 2, 0] and healed, "Trzy barwy: in turns, the green one heals %s" % [colours])
	for tint: int in 3:
		_duel(&"aurelin", &"iskrak", 4.0)
		a.health *= 0.5
		a.colour = tint
		sim.cast(a, 1, Vector2.RIGHT)
		_go(0.8)
		var hit := _lost(b)
		var had := a.health
		a.at = b.at + Vector2(-0.3, 1.0)
		_go(1.0)
		check((a.health > had + 5.0) == (tint == 0) and (b.slow > 0.0) == (tint == 1) and (_lost(b) > hit + 5.0) == (tint == 2), "Pociągnięcie pędzla: colour %d does its own thing" % tint)
	_duel(&"aurelin", &"glazomir", 5.0)
	a.charge = 100.0
	sim.cast(a, 4, b.at - a.at)
	_go(1.6)
	var first := _lost(b)
	_go(1.4)
	check(first > 0.0 and _lost(b) > first + 50.0, "Wernisaż: the end hurts once more")


func _morvane() -> void:
	_duel(&"morvane", &"iskrak", 9.0)
	_go(5.0)
	check(b.fear == 0.0, "Zły sen: nobody is afraid from afar")
	b.at = a.at + Vector2(2.2, 0)
	_go(Passives.FEAR_GROWS + 0.1)
	check(b.fear >= 1.0 and b.flee <= 0.0, "near him fear grows")
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.3)
	var far := a.at.distance_to(b.at)
	check(b.flee > 0.0 and not sim.cast(b, 1, Vector2.LEFT), "then a hit makes them run")
	_go(0.5)
	check(a.at.distance_to(b.at) > far + 0.5, "away from him")
	_go(0.5)
	check(b.flee <= 0.0 and b.fear == 0.0 and b.waits[1] > 0.0, "not for long, not again at once, and the skill they wanted comes after")
	var hits: Array[float] = []
	for turns: bool in [false, true]:
		_duel(&"morvane", &"iskrak", 5.0)
		b.facing = Vector2.LEFT
		sim.cast(a, 1, b.at - a.at)
		_go(0.25)
		check(a.gone() and not sim.sees(b, a), "Szpony snu: only smoke")
		_go(0.3)
		if turns:
			b.facing = (a.at - b.at).normalized()
		_go(0.6)
		hits.append(_lost(b))
	check(hits[1] > 0.0 and hits[0] > hits[1] * 1.4, "weaker when somebody turns around %s" % [hits])
	_duel(&"morvane", &"glazomir", 5.0)
	a.charge = 100.0
	sim.cast(a, 4, Vector2.RIGHT)
	_go(0.8)
	check(sim.in_night(b) and not sim.in_night(a) and not sim.sees(b, a) and sim.sees(a, b), "Najdłuższa noc: dark only for the rival")
	_go(4.5)
	check(_heard("eyes") == 3 and _heard("leap") == 3 and _heard("dawn") == 1 and _lost(b) > 100.0 and not sim.in_night(b), "three leaps, each after a flash of the eyes, then it is day")


func _mirello() -> void:
	_duel(&"mirello", &"iskrak", 5.0)
	_go(1.0)
	check(a.role == null and a.skill(BattleSim.ROLE) == null and not sim.cast(a, BattleSim.ROLE, Vector2.RIGHT), "Kradziona rola: nothing to play before the enemy did anything")
	sim.cast(b, 0, Vector2.LEFT)
	_go(0.6)
	check(a.role == null, "a basic attack is no role")
	sim.cast(b, 1, a.at - b.at)
	_go(1.0)
	var used := b.skill(1)
	check(a.role != null and a.role.card == used.card and is_equal_approx(a.role.damage, used.damage * Passives.ROLE) and _heard("role") == 1, "a skill of the enemy is, a little weaker")
	sim.cast(b, 3, a.at - b.at)
	_go(1.2)
	check(a.role.card == b.skill(3).card, "a new one takes its place")
	check(sim.cast(a, BattleSim.ROLE, b.at - a.at) and a.role == null, "he plays it")
	_go(1.0)
	check(not sim.cast(a, BattleSim.ROLE, b.at - a.at) and a.last_role != null and b.role == null, "once; the mirrors remember it")
	a.role = null
	b.charge = 100.0
	sim.cast(b, 4, a.at - b.at)
	_go(1.0)
	check(a.role == null, "ultimates are not stolen")
	# the double
	_duel(&"mirello", &"glazomir", 5.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.3)
	check(sim.doubles(b).size() == 1 and sim.doubles(a).is_empty(), "Dubler: leaves a double, and only the enemy can break it")
	a.at = Vector2(-9, 6)
	_go(1.6)
	check(_lost(b) > 0.0, "it attacks by itself")
	var before := _lost(b)
	var mine := _lost(a)
	sim.call("_hurt_double", sim.doubles(b)[0], b, 999.0)
	_go(0.8)
	check(sim.doubles(b).is_empty() and _heard("double_breaks") == 1 and _lost(b) > before + 30.0 and _lost(a) == mine, "shards hurt who broke it")
	_duel(&"mirello", &"glazomir", 5.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(7.0)
	check(sim.helpers.is_empty() and _heard("double_breaks") == 0, "left alone it melts")
	# three mirrors
	var lost: Array[float] = []
	for known: bool in [false, true]:
		_duel(&"mirello", &"tarkana", 5.0)
		if known:
			sim.call("_steal", b, Cards.get_card(&"skalny_szpic").skill)
		a.charge = 100.0
		sim.cast(a, 4, b.at - a.at)
		_go(2.5)
		check(_heard("mirrors") == 1 and _heard("mirror_plays") == BattleSim.MIRRORS, "Bis!: three mirrors play")
		lost.append(_lost(b))
	check(lost[0] > 0.0 and lost[1] > 0.0, "with a role and without one %s" % [lost])


func _carmesine() -> void:
	_duel(&"carmesine", &"glazomir", 5.0)
	a.health = 1000.0
	sim.cast(a, 0, Vector2.RIGHT)
	_go(0.8)
	check(sim.rubies.is_empty(), "Rubinowe krople: a basic attack gives none")
	sim.cast(a, 2, b.at - a.at)
	_go(0.9)
	check(sim.rubies.size() == 1 and sim.rubies[0].at.distance_to(b.at) > 1.2, "a skill knocks one out, beside the enemy")
	var health := a.health
	a.at = sim.rubies[0].at
	_go(0.6)
	check(sim.rubies.is_empty() and a.health >= health + Passives.RUBY_HEALS - 0.1, "she takes it and is healed")
	sim.call("_bleed", a, b)
	a.at = Vector2(-9, 7)
	health = a.health
	_go(Passives.RUBY_SAFE - 0.1)
	b.at = sim.rubies[0].at
	_go(0.05)
	check(sim.rubies.size() == 1, "nobody can trample it at once")
	_go(0.3)
	check(sim.rubies.is_empty() and _heard("ruby_lost") == 1 and a.health == health, "then they can")
	for i: int in 5:
		sim.call("_bleed", a, b)
	check(sim.rubies.size() == Passives.RUBY_MOST, "no more than three")
	_go(Passives.RUBY_TIME + 0.1)
	check(sim.rubies.is_empty(), "they dry up")
	# the bats
	for far: float in [4.0, 7.0]:
		_duel(&"carmesine", &"glazomir", far)
		a.health = 1000.0
		sim.cast(a, 1, b.at - a.at)
		_go(1.6)
		var bats := roundi(_lost(b) / (a.skill(1).damage * a.skill(1).multiplier(b.hero.elements)))
		check(bats == 6 and a.health >= 1000.0 + 6.0 * a.skill(1).extra, "Rubinowe nietoperze: all six meet %s m away and bring health back (%d)" % [far, bats])
	# the moon
	_duel(&"carmesine", &"glazomir", 3.0)
	a.health = 1000.0
	a.charge = 100.0
	sim.cast(a, 4, Vector2.RIGHT)
	_go(2.0)
	var first := _heard("ruby")
	check(a.moon > 0.0 and first == 1 and _heard("ruby_taken") == 1, "Czerwony księżyc: drops come by themselves")
	sim.cast(a, 0, b.at - a.at)
	_go(1.5)
	check(_heard("ruby") == 2 and _heard("ruby_taken") == 2, "under it every blow gives one")


func _tidara() -> void:
	_duel(&"tidara", &"glazomir", 5.0)
	sim.cast(a, BattleSim.DODGE, Vector2.RIGHT)
	_go(0.4)
	check(sim.waves.size() == 1 and sim.on_wave(a) and not sim.on_wave(b), "Na fali: a dodge leaves a wave, and only she rides on it")
	var spots: Array[float] = []
	for riding: bool in [false, true]:
		_duel(&"tidara", &"glazomir", 16.0)
		if riding:
			sim.call("_leave_wave", a)
			sim.waves[0].way = Vector2.RIGHT
		a.move = Vector2.RIGHT
		_go(0.6)
		spots.append(a.at.x + 8.0)
	check(is_equal_approx(spots[1] / spots[0], Passives.WAVE_PACE), "she is faster there %s" % [spots])
	_duel(&"tidara", &"glazomir", 3.0)
	a.aim = Vector2.RIGHT
	sim.call("_leave_wave", a)
	var x := b.at.x
	_go(1.0)
	check(absf(b.at.x - x - Passives.WAVE_CARRIES) < 0.1, "it carries the enemy along %.2f" % (b.at.x - x))
	_go(Passives.WAVE_TIME)
	check(sim.waves.is_empty(), "it goes away")
	# Brumbo
	_duel(&"tidara", &"glazomir", 4.0)
	sim.cast(a, 1, Vector2.RIGHT)
	_go(0.25)
	check(a.air > 0.0 and not sim.cast(a, 0, Vector2.RIGHT), "Łap mnie!: she is in the air and only falls")
	sim.call("_hurt", a, b, b.hero.basic, Vector2.LEFT)
	check(_lost(a) == 0.0, "nobody reaches her there")
	a.move = Vector2.UP
	_go(1.5)
	var s := a.skill(1)
	check(a.air == 0.0 and _heard("caught") == 1 and a.at.y < -1.0, "she steers, and he catches her where she is")
	check(_heard("hurt") == 2 and _lost(b) > (s.damage + s.extra) * 0.9 * s.multiplier(b.hero.elements), "he hits on the way there and back %d" % _heard("hurt"))
	_duel(&"tidara", &"glazomir", 14.0)
	sim.cast(a, 1, Vector2.LEFT)
	_go(BattleSim.AIR_MOST + 0.3)
	check(a.air == 0.0, "she never stays up there")


## Every skill that can be stolen works in his hands, and in the mirrors: it does something, and nothing breaks.
func _every_role() -> void:
	var idle: Array[StringName] = []
	var count := 0
	for id: StringName in Cards.all():
		var card := Cards.get_card(id)
		if card.type != Cards.Type.SKILL:
			continue
		count += 1
		for mirrored: bool in [false, true]:
			_duel(&"mirello", &"glazomir", 3.0)
			a.health *= 0.5
			sim.call("_steal", b, card.skill)
			_go(0.5)
			var health := a.health
			var spot := a.at
			var things := sim.zones.size() + sim.shots.size() + sim.pools.size() + sim.helpers.size()
			a.charge = 100.0
			var slot := 4 if mirrored else BattleSim.ROLE
			var did := false
			var played := sim.cast(a, slot, b.at - a.at)
			for i: int in 150:
				sim.cast(b, 0, a.at - b.at)
				sim.step()
				did = did or _lost(b) > 0.0 or a.health > health + 5.0 or a.shield > 0.0 or a.dare > 0.0 or a.quick_left > 0.0 or b.slow > 0.0 or b.stun > 0.0 or b.root > 0.0 \
					or (not mirrored and (a.at.distance_to(spot) > 2.0 or sim.zones.size() + sim.shots.size() + sim.pools.size() + sim.helpers.size() > things + 1))
			if not played or not did or (mirrored and _heard("mirror_plays") != BattleSim.MIRRORS):
				idle.append(id)
	check(count > 45 and idle.is_empty(), "all %d skills can be stolen and played, also by the mirrors %s" % [count, idle])


func _unique() -> void:
	var fine := true
	var all: Array[StringName] = []
	for id: StringName in Cards.all():
		var card := Cards.get_card(id)
		if not card.owner:
			continue
		all.append(id)
		for hero: StringName in Heroes.IDS:
			fine = fine and Cards.fits(card, hero) == (hero == card.owner)
	check(fine and all.size() == 33, "unique cards are only for their heroes %s" % [all])
	var game := {}
	Collection.prepare(game)
	var news := Collection.add(game, &"fulmi")
	check(&"ekspres" in news and &"burza_za_pobraniem" in news and not Collection.owns(game, &"gwizdek"), "they come with the hero")
	check(not Collection.missing(game, [Cards.Type.SKILL, Cards.Type.ULTIMATE]).any(func(id: StringName) -> bool: return id in all), "and never to the stall, rewards or the valley")
	game["cards"].erase("ekspres")
	Collection.prepare(game)
	check(Collection.owns(game, &"ekspres"), "a save from before the card gets it")
	check(Collection.equip(game, &"fulmi", 0, &"slup_zaru") and not Collection.slots(game, &"fulmi").slice(0, 3).is_empty(), "nobody has to carry them")
	check(Cards.get_card(&"ekspres").skill.multiplier([Elements.Kind.EARTH] as Array[Elements.Kind]) == Elements.STRONG
		and Cards.get_card(&"ekspres").skill.multiplier([Elements.Kind.AIR] as Array[Elements.Kind]) == Elements.STRONG, "of two elements of a card the better one counts")
