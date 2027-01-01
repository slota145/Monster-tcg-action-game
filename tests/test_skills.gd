extends "res://tests/test_base.gd"
## The one special thing of every skill card (see docs/UMIEJETNOSCI.md).

var sim: BattleSim
var a: BattleSim.Fighter
var b: BattleSim.Fighter


func run() -> void:
	_fire()
	_earth()
	_air()
	_water()
	_light()
	_dark()
	_neutral()
	_unique()
	_different()


## A fighter with the card (slot 1, ultimates 4) on the left and a target on the right, nothing else.
func _duel(card: StringName, gap := 4.0, hero := &"zgliszcz") -> void:
	sim = BattleSim.new()
	sim.rocks.clear()
	sim.bushes.clear()
	a = sim.add(Heroes.with_cards(hero, [card, &"echo", &"echo", card], &""), 0, Vector2(-gap * 0.5, 0))
	b = sim.add(Heroes.get_hero(&"iskrak"), 1, Vector2(gap * 0.5, 0))
	a.charge = 100.0


func _use(aim := Vector2.ZERO, slot := 1) -> void:
	sim.cast(a, slot, aim if aim != Vector2.ZERO else b.at - a.at)


func _go(seconds: float) -> void:
	for i: int in roundi(seconds / BattleSim.STEP):
		sim.step()


func _stone(at: Vector2, radius := 1.0) -> BattleSim.Rock:
	var rock := BattleSim.Rock.new()
	rock.at = at
	rock.radius = radius
	sim.rocks.append(rock)
	return rock


func _heard(what: String) -> bool:
	return sim.events.any(func(event: Dictionary) -> bool: return event["what"] == what)


## Cards of one hero that do something by themselves (the rest of them: test_passives.gd).
func _unique() -> void:
	_duel(&"goraca_glowa", 5.0, &"iskrak")
	_use(Vector2(2, 0))
	_go(1.0)
	check(sim.helpers.size() == 1 and b.part() == 1.0, "Gorąca głowa: the fire stays where it was put")
	_go(2.5)
	check(b.part() < 1.0, "and shoots sparks by itself")
	_go(3.5)
	check(sim.helpers.is_empty() and sim.pools.is_empty(), "until it burns out")
	_duel(&"kamienny_kumpel", 5.0, &"glazomir")
	check(not sim.near_rock(a), "Kamienny kumpel: no rock here")
	_use()
	_go(0.4)
	check(sim.near_rock(a) and b.part() == 1.0, "a friend is as good as a rock")
	_go(2.3)
	check(b.part() < 1.0, "and jumps at the enemy")
	a.at = Vector2(-10, 5)
	b.at = Vector2(10, -5)
	_go(2.5)
	check(sim.helpers[0].at.distance_to(a.at) < 2.5, "then comes back to his hero")
	sim.call("_lose", a, 9999.0)
	_go(0.1)
	check(sim.helpers.is_empty() or sim.over, "and does not fight without him")
	_duel(&"wietrzna_sfora", 7.0, &"szkwalia")
	_stone(Vector2(0, 0), 1.4)
	_use()
	_go(0.3)
	b.at = Vector2(2.5, 4.5)
	check(a.quick > 1.0 and a.quick_left > 0.0, "Wietrzna sfora: the hero runs with the pack")
	_go(1.3)
	check(b.part() < 1.0, "it jumps over a rock and turns after the enemy")
	_duel(&"wielkie_szczypce", 5.0, &"perlosz")
	a.health = 1000.0
	_use()
	_go(0.7)
	check(b.stun > 0.4 and a.health > 1060.0, "Wielkie szczypce: hold the enemy and heal")
	_duel(&"wielkie_szczypce", 5.0, &"perlosz")
	a.health = 1000.0
	_use(Vector2(0, 5))
	_go(0.9)
	check(a.health == 1000.0, "but only when they catch somebody")
	_duel(&"do_swiatla", 4.0, &"switka")
	_use(Vector2(7, 0))
	_go(1.8)
	check(b.at.x > 3.6 and b.part() == 1.0, "Do światła!: the enemy is drawn to the lantern")
	_go(0.8)
	check(b.part() < 1.0 and b.slow > 0.0, "and blinded at the end")
	_duel(&"poroze_z_popiolu", 9.0)
	_use()
	_go(1.2)
	check(b.part() == 1.0 and sim.rocks.size() == 3, "Poroże z popiołu: too far for a healthy hero, but a wall stands")
	_go(2.8)
	check(sim.rocks.is_empty(), "and falls apart")
	_duel(&"poroze_z_popiolu", 9.0)
	a.health = a.hero.health * 0.1
	_use()
	_go(1.2)
	check(b.part() < 1.0 and sim.rocks.size() > 3, "wounds make it longer")
	_duel(&"las_pamieta", 5.0)
	_use(Vector2.ZERO, 4)
	_go(1.2)
	b.move = Vector2.RIGHT
	_go(1.4)
	check(b.at.x < 2.5 + 4.3 and b.part() < 1.0, "Las pamięta: nobody walks out, and it burns")
	var before := b.part()
	_go(0.6)
	check(before - b.part() > 0.1, "then it closes")
	_duel(&"las_pamieta", 5.0)
	_use(Vector2.ZERO, 4)
	_go(1.1)
	b.move = Vector2.RIGHT
	_go(0.5)
	sim.cast(b, BattleSim.DODGE, Vector2.RIGHT)
	_go(2.5)
	check(b.part() > 0.8 and b.part() < 0.96, "a dodge leads out, through the fire (%.2f left, %.1f away)" % [b.part(), b.at.x - 2.5])
	_duel(&"las_pamieta", 5.0)
	a.risen = true
	_use(Vector2.ZERO, 4)
	_go(0.5)
	check(sim.zones[0].radius > 5.0, "who got up from the ashes has a bigger forest")


func _fire() -> void:
	_duel(&"ogniste_piora", 6.0)
	b.at = Vector2(-3, 7)
	_use(Vector2(5, 0))
	_go(0.6)
	check(sim.shots.is_empty() and sim.zones.size() == 3 and absf(sim.zones[1].at.x - 2.0) < 1.0, "feathers stick in the ground where you aimed")
	b.at = sim.zones[1].at
	_go(0.7)
	check(b.part() < 1.0, "and go off a moment later")
	_duel(&"slup_zaru")
	_use()
	_go(0.9)
	var health := b.health
	_go(1.0)
	check(b.health < health - 20.0, "the ground burns after the blast")
	_duel(&"skok_plomienia")
	_use(Vector2.DOWN)
	_go(0.4)
	check(sim.pools.size() >= 4, "a burning path stays behind the jump (%d)" % sim.pools.size())
	_duel(&"krag_ognia", 5.0)
	_use()
	_go(0.5)
	health = b.health
	b.at = a.at + Vector2(2, 0)
	_go(0.7)
	check(b.health == health, "inside the ring of fire it is cool")
	b.at = a.at + Vector2(3.8, 0)
	_go(0.7)
	check(b.health < health - 20.0, "the ring burns")
	_duel(&"krag_ognia", 12.0)
	_use()
	_go(0.6)
	b.at = a.at + Vector2(3.8, 0)
	_go(0.1)
	b.at = a.at
	check(b.hero.health - b.health > 55.0, "one quick step over the ring burns too (%d)" % (b.hero.health - b.health))
	_duel(&"krag_ognia", 12.0)
	_use()
	_go(0.6)
	for i: int in 30:  # in and out, in and out
		b.at = a.at + Vector2(3.8 if i % 2 else 2.0, 0)
		_go(0.1)
	check(b.hero.health - b.health < 330.0, "dancing on its edge is not deadly (%d)" % (b.hero.health - b.health))
	_duel(&"upadek_slonca")
	_use(Vector2.ZERO, 4)
	_go(2.2)
	check(b.slow > 0.0 and sim.pools.size() == 1, "the fallen sun leaves lava that slows down")


func _earth() -> void:
	var hurt: Array[float] = []
	for gap: float in [2.5, 10.0]:
		_duel(&"toczacy_glaz", gap)
		_use()
		_go(1.3)
		hurt.append(b.hero.health - b.health)
	check(hurt[1] > hurt[0] * 1.5, "the boulder grows on its way (%d, %d)" % [hurt[0], hurt[1]])
	_duel(&"skorupa", 3.0)
	_use()
	_go(3.9)
	var whole := b.part()
	_go(0.4)
	check(whole == 1.0 and b.part() < 1.0, "the shell flies apart when it ends")
	_duel(&"wstrzas", 9.0)
	_stone(a.at + Vector2(0, 3))
	_use()
	_go(1.2)
	check(sim.rocks.is_empty() and b.part() < 1.0, "a rock breaks and its shards fly at the enemy")
	_duel(&"skalny_szpic", 9.0)
	_use(Vector2(4, 0))
	_go(0.8)
	check(sim.rocks.size() >= 4 and sim.blocked(a.at, b.at), "a wall of rocks grows")
	sim.cast(b, 0, a.at - b.at)
	_go(0.8)
	check(a.part() == 1.0, "and stops shots")
	_go(5.0)
	check(sim.rocks.is_empty(), "the wall goes away")
	_duel(&"gniew_gory", 6.0)
	_use(Vector2.ZERO, 4)
	_go(1.4)
	check(absf(b.at.y) > 1.5, "nobody is caught inside the ridge (%.1f)" % b.at.y)
	b.at = a.at + Vector2(8, 3)
	b.move = Vector2.UP
	_go(1.5)
	check(sim.rocks.size() >= 5 and b.part() < 0.9 and b.at.y > 1.0, "a ridge divides the arena, nobody walks through (%.1f)" % b.at.y)
	_duel(&"skalny_szpic", 4.0)
	_use()
	_go(0.8)
	check(b.stun > 0.0 and sim.rocks.size() >= 4 and not sim.blocked(a.at, b.at, 0.3) and sim.blocked(b.at, b.at + Vector2(4, 0)), "the wall grows behind the enemy, not between you")


func _air() -> void:
	_duel(&"podmuch", 6.0)
	sim.cast(b, 0, a.at - b.at)
	_go(0.16)
	_use()
	_go(0.9)
	check(a.part() == 1.0 and b.part() < 1.0, "a gust turns shots back")
	_duel(&"szarza_wichru", 3.0)
	_use()
	_go(0.6)
	check(sim.ready(a, 1), "after a hit the charge is ready at once")
	_use()
	_go(0.6)
	check(not sim.ready(a, 1), "but only once")
	_duel(&"szarza_wichru", 3.0)
	_use(Vector2.DOWN)
	_go(0.6)
	check(not sim.ready(a, 1), "and not after a miss")
	_duel(&"wir", 5.0)
	_use()
	_go(1.5)
	check(b.health < b.hero.health - 45.0 and sim.shots.size() == 1, "a twister goes on hurting")
	_duel(&"wir", 5.0)
	b.at += Vector2(0, 2.2)
	_use(Vector2(5, 0))
	_go(0.9)
	check(b.at.y < 1.2, "and draws in those who stand near (%.1f)" % b.at.y)
	_duel(&"szarza_wichru", 3.0)
	_use()
	_go(3.5)
	check(not sim.ready(a, 1), "the second jump does not wait forever")
	_duel(&"stado_ostrzy", 5.0)
	_use()
	_go(0.4)
	var first := b.health
	_go(0.9)
	check(b.health < first and sim.shots.is_empty(), "blades come back and hurt again")
	_duel(&"oko_cyklonu", 3.0)
	_use(Vector2.ZERO, 4)
	_go(3.3)
	var far := b.at.distance_to(a.at)
	_go(0.6)
	check(_heard("finale") and b.at.distance_to(a.at) > far + 1.5, "the storm throws the enemy away at the end")


func _water() -> void:
	_duel(&"harpun_fali", 8.0)
	_use()
	_go(0.9)
	check(b.at.distance_to(a.at) < 2.2, "the harpoon pulls the enemy to you (%.1f)" % b.at.distance_to(a.at))
	_duel(&"harpun_fali", 8.0)
	b.at = Vector2(0, -8)
	_stone(Vector2(3, 0))
	_use(Vector2.RIGHT)
	_go(1.0)
	check(a.at.x > 0.5, "or its hero to a rock (%.1f)" % a.at.x)
	_duel(&"gejzer", 4.0, &"perlosz")
	_use()
	_go(0.9)
	check(sim.wet(b) and b.slow > 0.0, "a puddle stays and slows down")
	var health := b.health
	sim.cast(a, 0, b.at - a.at)
	_go(0.4)
	var wet := health - b.health
	_duel(&"gejzer", 4.0, &"perlosz")
	sim.cast(a, 0, b.at - a.at)
	_go(0.4)
	check(wet > (b.hero.health - b.health) * 1.2, "water hurts more in a puddle")
	_duel(&"perlowa_luska", 4.0)
	_use()
	_go(0.2)
	sim.cast(b, 0, a.at - b.at)
	_go(0.9)
	check(a.part() == 1.0 and b.part() < 1.0, "a pearl answers a blow")
	_duel(&"przyplyw", 4.0)
	_use()
	_go(1.2)
	check(b.at.x > 4.5 and b.stun <= 0.0, "a wave takes the enemy along (%.1f)" % b.at.x)
	_duel(&"przyplyw", 4.0)
	_stone(Vector2(5.5, 0))
	_use()
	_go(0.7)
	check(b.stun > 0.0, "into a rock: stunned")
	_duel(&"wielka_fala", 6.0)
	_use(Vector2.ZERO, 4)
	_go(1.6)
	check(sim.pools.size() >= 3 and b.part() < 0.85, "the great wave floods its way")


func _light() -> void:
	_duel(&"promien_switu", 8.0)
	_use()
	_go(0.3)
	check(b.part() < 1.0 and _heard("beam"), "a ray hits at once")
	_duel(&"promien_switu", 8.0)
	_stone(Vector2.ZERO)
	b.at = Vector2(4, 0)
	_use()
	_go(0.3)
	check(b.part() == 1.0, "a rock stops it")
	_duel(&"promien_switu", 8.0)
	_stone(Vector2.ZERO)
	_use(Vector2(4, -9).normalized())  # off the upper wall, down to the other side
	_go(0.3)
	check(b.part() < 1.0, "but it bounces off walls")
	_duel(&"odlamki_blasku", 5.0)
	_use(Vector2.UP)
	_go(0.3)
	check(sim.shots.size() == 4 and sim.shots.all(func(shot: BattleSim.Shot) -> bool: return shot.at.distance_to(a.at) < 2.0), "splinters circle around the hero")
	_go(2.0)
	check(_heard("star"), "three hits make a flash")
	_duel(&"cieply_blask", 9.0)
	a.health = 1000.0
	_use()
	_go(1.0)
	var health := a.health
	_go(1.0)
	check(a.health > health + 20.0, "standing in the light heals")
	a.at = Vector2(0, 8)
	health = a.health
	_go(0.5)
	check(a.health == health, "outside it does not")
	_duel(&"mgnienie", 3.0)
	var from := a.at
	_use(Vector2(0, 6))
	_go(0.1)
	check(a.at.distance_to(from) > 5.5, "a blink is at once")
	_go(0.3)
	check(b.part() == 1.0 or b.at.distance_to(from) < 3.0, "it flashes in both places")
	_duel(&"tysiac_switow", 5.0)
	_use(Vector2.ZERO, 4)
	_go(1.0)
	b.at += Vector2(0, 4)
	_go(1.0)
	check(sim.zones.any(func(zone: BattleSim.Zone) -> bool: return zone.at.distance_to(b.at) < 2.5), "stars go after the enemy")


func _dark() -> void:
	_duel(&"szpon_cienia", 2.5)
	_use()
	_go(0.3)
	check(b.slow > 0.0 and a.quick_left > 0.0, "a claw steals speed")
	_duel(&"kolec_nocy", 5.0)
	a.health = 1000.0
	_use()
	_go(0.9)
	check(a.health > 1040.0, "stolen life flies back")
	_duel(&"studnia_mroku", 8.0)
	_use(Vector2(4, 0))
	_go(3.0)
	check(sim.zones.size() == 1 and b.part() == 1.0, "a trap waits")
	b.at = sim.zones[0].at
	_go(0.6)
	check(sim.zones.is_empty() and b.part() < 1.0, "until somebody steps in")
	_duel(&"krok_w_cien", 5.0)
	_use()
	_go(0.15)
	check(a.at.x > b.at.x and a.facing.x < 0.0, "out of the shadow behind the enemy")
	_duel(&"krok_w_cien", 5.0)
	_use(Vector2(-4, 0))
	_go(0.15)
	check(a.at.x < -5.0, "aimed away it is a way out")
	_duel(&"zacmienie", 7.0)
	_use(Vector2(3.5, 0), 4)
	_go(1.5)
	check(b.at.x < 2.3 and b.part() == 1.0, "the black sun pulls before it strikes (%.1f)" % b.at.x)


func _neutral() -> void:
	_duel(&"echo", 5.0)
	_use()
	_go(0.5)
	var first := b.health
	_go(0.6)
	check(first < b.hero.health and b.health < first, "an echo comes twice")
	_duel(&"zryw", 3.0)
	_stone(Vector2(5.5, 0), 1.2)
	_use()
	_go(0.4)
	check(b.at.x > 2.5 and b.stun > 0.0, "a ram pushes the enemy into a rock")
	for card: StringName in [&"zryw", &"przyplyw"]:
		for shield: float in [0.0, 120.0]:
			_duel(card, 3.0)
			_stone(Vector2(5.5, 0), 1.2)
			b.steady = 5.0
			b.shield = shield
			b.shield_left = 5.0
			_use()
			_go(1.5)
			var slams := sim.events.filter(func(event: Dictionary) -> bool: return event["what"] == "slam").size()
			check(slams <= 1, "%s: one blow against a wall, also for somebody steady or shielded (%d)" % [card, slams])
	for spot: Vector2 in [Vector2(-BattleSim.HALF.x + 0.6, 0), Vector2(-BattleSim.HALF.x + 0.6, -BattleSim.HALF.y + 0.6)]:
		_duel(&"mgnienie", 3.0, &"switka")
		a.at = spot
		b.at = spot + Vector2(3, 0)
		sim.cast(a, 1, BattleAi.tap_aim(sim, a, b, a.hero.skills[1], Vector2.ZERO))
		_go(0.3)
		check(a.at.distance_to(spot) > 3.0, "a tap on Mgnienie gets away also from a wall (%.1f m)" % a.at.distance_to(spot))
	_duel(&"zryw", 3.0)
	_stone(Vector2(5.5, 0), 1.2)
	sim.cast(b, BattleSim.DODGE, Vector2.RIGHT)
	_use()
	_go(0.6)
	check(b.part() == 1.0 and b.stun <= 0.0, "who dodged a ram is not pushed")
	_duel(&"lyk_z_targu", 5.0)
	a.health = 1000.0
	_use()
	_go(0.4)
	check(a.health > 1090.0 and _heard("gift"), "a gulp heals and gives something")
	_duel(&"glos_kolosa", 4.0)
	_use(Vector2.ZERO, 4)
	_go(1.2)
	var whole := b.part()
	_go(0.5)
	check(whole == 1.0 and b.part() < 0.9, "the roar reaches farther ring by ring")


## No two cards may work the same way.
func _different() -> void:
	var seen: Dictionary[String, StringName] = {}
	var same: Array[String] = []
	for id: StringName in Cards.all():
		var skill := Cards.get_card(id).skill
		if skill == null:
			continue
		var how := str([skill.kind, skill.trick, skill.pool > 0.0, skill.pool_hole > 0.0, skill.pool_heal > 0.0, skill.pool_slow, skill.rocks_for > 0.0, skill.across, skill.ultimate])
		if seen.has(how):
			same.append("%s = %s" % [id, seen[how]])
		seen[how] = id
	check(same.is_empty(), "every card works in its own way %s" % [same])
