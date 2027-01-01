extends "res://tests/test_base.gd"
## Cards, the collection in a save, the rules of a match and every card used in a fight.


func run() -> void:
	_cards()
	_collection()
	_matches()
	_every_card_fights()
	_bodies()


func _cards() -> void:
	var fine := true
	for id: StringName in Cards.all():
		var card := Cards.get_card(id)
		fine = fine and card.title != "" and card.about != "" and not card.elements.is_empty() and Cards.details(card) != ""
	var bare: Array = Cards.all().keys().filter(func(id: StringName) -> bool: return not ResourceLoader.exists("res://assets/cards/%s.jpg" % id))
	check(bare.is_empty(), "every card has a picture %s" % [bare])
	check(fine, "%d cards have a name, words and an element" % Cards.all().size())
	for id: StringName in Heroes.IDS:
		var own := Heroes.get_hero(id).own
		var ok := own.size() == 4 and Cards.get_card(own[3]).type == Cards.Type.ULTIMATE
		for card: StringName in own:
			ok = ok and Cards.fits(Cards.get_card(card), id)
		check(ok, "%s can use their own set" % id)
	check(not Cards.fits(Cards.get_card(&"gejzer"), &"iskrak"), "a water card does not fit a fire hero")
	check(Cards.fits(Cards.get_card(&"krag_ognia"), &"zgliszcz") and Cards.fits(Cards.get_card(&"studnia_mroku"), &"zgliszcz"), "a hero of two elements uses both")


func _collection() -> void:
	var game := {"name": "Test", "wins": 3}  # a save from before the cards
	Collection.prepare(game)
	check(game["cards"].size() == 18 and Collection.team(game) == Collection.STARTERS, "old save gets three heroes with their cards")
	check(not Collection.equip(game, &"iskrak", 0, &"krag_ognia"), "a card that is not owned cannot be used")
	Collection.add(game, &"krag_ognia")
	check(Collection.equip(game, &"iskrak", 0, &"krag_ognia") and Collection.slots(game, &"iskrak")[0] == &"krag_ognia", "a new card goes into the set")
	Collection.equip(game, &"iskrak", 0, &"slup_zaru")
	var slots := Collection.slots(game, &"iskrak")
	check(slots[0] == &"slup_zaru" and slots[1] == &"krag_ognia", "a card already in the set changes places")
	check(not Collection.equip(game, &"iskrak", 3, &"krag_ognia"), "a skill does not go into the place of the ultimate")
	Collection.add(game, &"mlot_dzwonnika")
	Collection.equip(game, &"glazomir", 4, &"mlot_dzwonnika")
	var plain := Heroes.get_hero(&"glazomir").skills[0].damage
	check(Collection.hero(game, &"glazomir").skills[0].damage > plain and Heroes.get_hero(&"glazomir").skills[0].damage == plain, "a weapon changes only the armed hero")
	check(Collection.equip(game, &"glazomir", 4, &"") and Collection.slots(game, &"glazomir")[4] == &"", "a weapon can be taken off")
	var news := Collection.add(game, &"zgliszcz")
	check(news.size() == 6 and Collection.slots(game, &"zgliszcz").size() == 5, "a new hero brings new cards and has a set")
	Collection.set_hero(game, 0, &"zgliszcz")
	Collection.set_hero(game, 0, &"szkwalia")
	check(str(Collection.team(game)) == str([&"szkwalia", &"glazomir", &"zgliszcz"]), "heroes in the team change places")
	var back: Dictionary = JSON.parse_string(JSON.stringify(game))
	Collection.prepare(back)
	check(["cards", "team", "sets"].all(func(key: String) -> bool: return JSON.stringify(back[key]) == JSON.stringify(game[key])), "cards, team and sets survive saving")
	back["sets"]["iskrak"] = {"skills": ["nie_ma", 7], "ultimate": null}
	back["team"] = ["nie_ma"]
	back["cards"].append("nie_ma")
	Collection.prepare(back)
	check(Collection.slots(back, &"iskrak")[3] == &"upadek_slonca" and Collection.team(back).size() == 3 and not Collection.owns(back, &"nie_ma"), "a damaged save is repaired")
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var fresh := {}
	Collection.prepare(fresh)
	var matches := 0
	var right := true
	while matches < 100:
		var gifts := Collection.rewards(fresh, dice)
		if gifts.is_empty():
			break
		for id: StringName in gifts:
			right = right and not Collection.owns(fresh, id)
		Collection.add(fresh, gifts[0])
		matches += 1
	check(right and fresh["cards"].size() == Cards.all().keys().filter(func(id: StringName) -> bool: return Cards.get_card(id).owner == &"").size() - (Heroes.IDS.size() - 3) + 3, "rewards are always new and lead to every card but heroes and what is only theirs (%d matches)" % matches)


func _matches() -> void:
	var game := {}
	Collection.prepare(game)
	var fine := true
	for i: int in 200:
		var duel := DuelMatch.new(game, (i % 3) as BattleAi.Level, i + 1)
		var chosen: Array[int] = []
		while not duel.over():
			var other := duel.choose_theirs()
			fine = fine and other >= 0 and other not in chosen
			chosen.append(other)
			duel.record(duel.round_number, other, [0, 1, -1][(i / (duel.round_number + 1)) % 3])
		var ids := {}
		for hero: Heroes.Hero in duel.theirs:
			ids[hero.id] = true
			fine = fine and hero.skills.size() == 5 and hero.skills[1] != hero.skills[2] and hero.skills[2] != hero.skills[3] and hero.skills[1] != hero.skills[3]
		fine = fine and ids.size() == 3
	check(fine, "200 matches: the rival has 3 different heroes, proper sets and each fights once")
	var quick := DuelMatch.new(game, BattleAi.Level.EASY, 9)
	quick.record(0, 0, 0)
	check(not quick.over(), "one victory is not enough")
	quick.record(1, 1, 0)
	check(quick.over() and quick.winner() == 0, "two victories end the match")


func _every_card_fights() -> void:
	var idle: Array[String] = []
	for id: StringName in Cards.all():
		var card := Cards.get_card(id)
		if card.skill == null:
			continue
		var sim := BattleSim.new()
		var me := sim.add(Heroes.get_hero(&"glazomir"), 0, Vector2(-2.0, 7.0))
		var foe := sim.add(Heroes.get_hero(&"iskrak"), 1, Vector2(0.4, 7.0))
		me.hero = Heroes.with_cards(&"glazomir", [id, &"echo", &"echo", id], &"")
		sim.step()
		for i: int in 60 * 4:  # the start of a fight
			sim.step()
		me.health -= 500.0
		var mine := me.health
		var theirs := foe.health
		me.charge = BattleSim.FULL
		var slot := 4 if card.type == Cards.Type.ULTIMATE else 1
		sim.cast(me, slot, foe.at - me.at)
		var shield := 0.0
		for i: int in 60 * 3:
			sim.step()
			shield = maxf(shield, me.shield)
		if foe.health >= theirs and me.health <= mine and shield <= 0.0:
			idle.append(String(id))
	check(idle.is_empty(), "every skill does something in a fight %s" % [idle])


## Every hero can be shown and moved; a model must have the parts that the code turns.
func _bodies() -> void:
	var moving: Dictionary[StringName, Array] = {
		&"iskrak": ["arm_l", "fore_r", "leg_l", "shin_r", "cloth_bl", "hair_0", "float_ember"],
		&"glazomir": ["arm_l", "fore_r", "leg_l", "shin_r"],
		&"szkwalia": ["leg_front_l", "shin_front_r", "leg_l", "shin_r", "tail_0", "spin"],
		&"perlosz": ["claw_l", "claw_r", "leg_0_l", "leg_2_r"],
		&"switka": ["wing_t_l", "wing_b_r", "arm_l", "fore_low_r", "hang_l", "tail_0"],
		&"zgliszcz": ["arm_l", "fore_r", "leg_l", "shin_r", "cloth_f"],
		&"velmo": ["arm_l", "fore_r", "leg_l", "shin_r", "cloth_bl", "float_watch"],
		&"fulmi": ["arm_l", "fore_r", "leg_l", "shin_r", "hair_0", "float_parcel", "cloth_bs"],
		&"kettlo": ["arm_l", "fore_r", "leg_l", "shin_r"],
		&"rootusk": ["leg_front_l", "shin_front_r", "leg_l", "shin_r", "tail_0", "frog"],
		&"umbrelle": ["arm_l", "fore_l", "umbrella", "leg_l", "shin_r", "cloth_bl"],
		&"basalda": ["arm_l", "fore_r", "leg_l", "shin_r", "cloth_bl", "cloth_f"],
		&"rimvald": ["arm_l", "fore_r", "leg_l", "shin_r", "cloth_bl", "hair_0", "shards"],
		&"glimra": ["arm_l", "fore_r", "leg_l", "shin_r", "cloth_bl", "fan", "float_0"],
		&"tarkana": ["arm_l", "fore_r", "leg_l", "shin_r", "cloth_f", "hair_0", "halo"],
		&"sirrok": ["neck_0", "neck_3", "hood", "coil_0", "coil_9"],
		&"benthra": ["arm_l", "fore_r", "coil_0", "tress_0"],
		&"aurelin": ["arm_l", "fore_r", "hang_l", "shin_r", "aurora_l", "cloth_fl"],
		&"mirello": ["arm_l", "fore_r", "mirror_0", "mirror_2", "cloth_bl"],
		&"carmesine": ["spin", "pinion_l", "tress_b", "float_a"],
		&"tidara": ["brumbo", "ray_tail_1", "waist", "foot_l", "tress_0"],
		&"morvane": ["arm_l", "fore_r", "pinion_l", "pinion_r"],
		&"ossandra": ["arm_l", "fore_r", "leg_l", "shin_r", "gown_f", "gown_l"],
	}
	for id: StringName in Heroes.IDS:
		var sim := BattleSim.new()
		var fighter := sim.add(Heroes.get_hero(id), 0, Vector2.ZERO)
		var body := HeroBody.new(Heroes.get_hero(id))
		var missing: Array[String] = []
		var needed: Array[String] = ["body", "head"]
		needed.append_array(moving[id])
		for part: String in needed:
			if not body._parts.has(part):
				missing.append(part)
		body.strike()
		body.flash()
		for i: int in 30:
			body.animate(1.0 / 60.0, fighter, Vector2(5, 0))
		check(missing.is_empty() and body._tilt.rotation.is_finite(), "%s has a body that moves %s" % [id, missing])
		body.free()
