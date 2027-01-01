extends "res://tests/test_base.gd"
## The rules of the market: sparks, the stall, looks, errands, rivals and their stars, old and damaged saves.


func run() -> void:
	seed(5)
	_sparks()
	_errands()
	_rivals()
	_saves()
	_guests()
	_economy()


func _game() -> Dictionary:
	var game := {}
	_prepare(game)
	return game


func _prepare(game: Dictionary) -> void:
	Collection.prepare(game)
	Rivals.prepare(game)
	Trade.prepare(game)
	Errands.prepare(game)
	Guests.prepare(game)


func _sparks() -> void:
	var game := _game()
	check(Trade.sparks(game) == Trade.GIFT and Trade.stall(game).size() == 3, "a new player has some sparks and three cards to look at")
	var id := Trade.stall(game)[0]
	game["sparks"] = Trade.price(id) - 1
	check(not Trade.buy_card(game, id) and not Collection.owns(game, id), "one spark short: no card")
	game["sparks"] = Trade.price(id) + 5
	check(Trade.buy_card(game, id) and Collection.owns(game, id) and Trade.sparks(game) == 5 and Trade.stall(game).size() == 2, "a card is bought")
	game["sparks"] = 999
	check(not Trade.buy_card(game, id) and Trade.sparks(game) == 999, "not twice")
	var next := Trade.stall(game)[0]
	Collection.add(game, next)
	check(next not in Trade.stall(game), "a card won elsewhere leaves the stall")
	check(Trade.wear(game, &"zloto") and Trade.sparks(game) == 499 and game["coat"] == "zloto", "a coat is bought and put on")
	check(Trade.wear(game, &"sliwka") and Trade.wear(game, &"zloto") and Trade.sparks(game) == 499, "changing clothes is free")
	game["sparks"] = 10
	check(not Trade.wear(game, &"gwiazda") and game["flame"] == "bursztyn", "no sparks, no flame")
	check(Trade.coat_color(game) == Trade.look(&"zloto").color, "and it can be seen")


func _errands() -> void:
	var game := _game()
	var fine := true
	for i: int in 300:
		var kinds := {}
		for one: Dictionary in game["errands"]:
			kinds[one["kind"]] = true
			fine = fine and Errands._makes_sense(one) and Errands.words(one).length() > 10 and not Errands.done(one) and one["pay"] > 0
		fine = fine and kinds.size() == 3
		var before: String = game["errands"][i % 3]["kind"]
		Errands.change(game, i % 3)
		fine = fine and game["errands"][i % 3]["kind"] != before
	check(fine, "always three different errands; a change brings another kind")
	game["errands"] = [Errands._errand("hero", "iskrak", 1, 40), Errands._errand("round", "1", 2, 60), Errands._errand("scan", "", 3, 40)]
	check(Errands.collect(game, 0) == 0, "no pay before the work")
	Errands.note(game, "hero", "switka")
	check(not Errands.done(game["errands"][0]), "somebody else does not count")
	var trip := Expedition.new(game, 3)
	trip.catch_card(game, &"iskrak")
	check(Errands.done(game["errands"][0]) and int(game["errands"][2]["have"]) == 1 and trip.earned == Trade.SCAN, "a scan counts for both and pays")
	var before := Trade.sparks(game)
	check(Errands.collect(game, 0) == 40 and Trade.sparks(game) == before + 40 and not Errands.done(game["errands"][0]), "paid once, a new one comes")
	for id: StringName in Cards.all():
		Collection.add(game, id)
	for i: int in 60:
		Errands.change(game, i % 3)
		fine = fine and game["errands"].all(func(one: Dictionary) -> bool: return one["kind"] != "wisp")
	check(fine, "with all skills nobody asks for wisps")


func _match(game: Dictionary, who: StringName, stage: int, winner: int) -> Dictionary:
	var duel := DuelMatch.new(game, BattleAi.Level.NORMAL, 7, Rivals.get_rival(who), stage)
	duel.record(0, 0, winner)
	duel.record(1, 1, winner)
	return duel.settle(game)


func _rivals() -> void:
	var game := _game()
	var fine := true
	for one: Rivals.Rival in Rivals.all():
		var different := {}
		for id: StringName in one.team:
			different[id] = Heroes.get_hero(id) != null
		fine = fine and different.size() == 3 and one.says and one.wins and one.loses
	check(fine and Rivals.all().size() == 7, "seven rivals with teams and something to say")
	check(not Rivals.is_open(game, Rivals.CHAMPION), "the champion does not fight with just anybody")
	var paid := _match(game, &"mruk", 0, 0)
	check(paid["star"] and paid["sparks"] == Trade.WIN[0] + Rivals.STAR_PAY[0] and Rivals.stars(game, &"mruk") == 1, "the first victory gives a star and more sparks")
	paid = _match(game, &"mruk", 0, 0)
	check(not paid["star"] and paid["sparks"] == Trade.WIN[0] and Rivals.stars(game, &"mruk") == 1, "the same stage again: only the usual pay")
	paid = _match(game, &"mruk", 1, 1)
	check(paid["sparks"] == Trade.LOSS and Rivals.stars(game, &"mruk") == 1 and game["match_losses"] == 1, "a lost match takes nothing away")
	for stage: int in [1, 2, 3, 3]:
		_match(game, &"mruk", stage, 0)
	check(Rivals.stars(game, &"mruk") == 4 and Rivals.top_stage(game, &"mruk") == 3, "four stars at most")
	for one: Rivals.Rival in Rivals.all():
		if one.id not in [&"mruk", Rivals.CHAMPION]:
			_match(game, one.id, 0, 0)
	check(Rivals.is_open(game, Rivals.CHAMPION), "everybody beaten once: the champion agrees")
	var duel := DuelMatch.new(game, BattleAi.Level.EASY, 7, Rivals.get_rival(&"mruk"), 3)
	check(duel.level == BattleAi.Level.HARD and duel.theirs[0].level == 4 and duel.theirs[0].id == &"glazomir", "the last stage: hard, with grown heroes of their own")
	check(DuelMatch.new(game, BattleAi.Level.EASY, 7).theirs[0].level == 1, "in the arena nobody has levels")
	duel.give_up(game)
	var sparks := Trade.sparks(game)
	check(duel.settle(game)["sparks"] == 0 and Trade.sparks(game) == sparks, "giving up pays nothing, also later")


func _saves() -> void:
	var old := {"cards": ["iskrak"], "match_wins": 4.0}
	_prepare(old)
	check(Trade.sparks(old) == Trade.GIFT + 120 and old["errands"].size() == 3 and old["stars"].size() == 7, "an old save gets the market and something for old victories")
	var copy: Dictionary = JSON.parse_string(JSON.stringify(old))
	_prepare(copy)
	check(Trade.sparks(copy) == Trade.sparks(old) and Trade.stall(copy) == Trade.stall(old) and Errands.words(copy["errands"][0]) == Errands.words(old["errands"][0]), "everything survives saving")
	var bad := {"sparks": -50, "stall": ["nie_ma", 7], "looks": ["zloto", "zloto", null], "coat": "bursztyn", "flame": 3, "stars": {"mruk": 99, "obcy": 2, "pyl": "x"},
		"errands": [5, {"kind": "hero", "what": "smok", "need": 1, "have": 0, "pay": 5}, {"kind": "round", "what": "99", "need": 1, "have": 0, "pay": 5}, {"kind": "scan"}]}
	_prepare(bad)
	check(Trade.sparks(bad) == 0 and Trade.stall(bad).is_empty() and bad["looks"].size() == 3 and bad["coat"] == "sliwka" and bad["flame"] == "bursztyn"
		and Rivals.stars(bad, &"mruk") == 4 and not bad["stars"].has("obcy") and bad["errands"].size() == 3, "a damaged one is repaired")


## An ordinary player: trip, match (two of three won), errands, the stall. When is everything bought? Average of many.
func _economy() -> void:
	var sum := Vector3.ZERO
	for i: int in 12:
		sum += _evenings() / 12.0
	check(sum.x > 0.9 and sum.x < 3.0, "the first card is bought after %.1f evenings" % sum.x)
	check(sum.y > 4.0 and sum.y < 25.0, "all cards after %.1f evenings" % sum.y)
	check(sum.z > 12.0 and sum.z < 50.0, "all clothes after %.1f evenings" % sum.z)


func _evenings() -> Vector3:
	var game := _game()
	var first := -1
	var cards := -1
	var all := -1
	var wanted := Trade.looks(true) + Trade.looks(false)
	for i: int in 300:
		var trip := Expedition.new(game, i + 1)
		for c: LandSim.Creature in trip.sim.creatures:
			if randf() < 0.8:
				trip.catch_card(game, c.card)
		Trade.restock(game)
		var who: Rivals.Rival = Rivals.open_ones(game).pick_random()
		var stage := Rivals.top_stage(game, who.id)
		var gifts := Collection.rewards(game, RandomNumberGenerator.new())
		var won := randf() < 0.66
		_match(game, who.id, stage, 0 if won else 1)
		if won and not gifts.is_empty():
			Collection.add(game, gifts[0])
		for j: int in 3:
			Errands.collect(game, j)
		for id: StringName in Trade.stall(game):
			if Trade.buy_card(game, id) and first < 0:
				first = i + 1
		if Trade.stall(game).is_empty() and cards < 0 and Collection.missing(game, [Cards.Type.SKILL, Cards.Type.ULTIMATE, Cards.Type.WEAPON]).is_empty():
			cards = i + 1
		if cards > 0:
			for one: Trade.Look in wanted:
				Trade.wear(game, one.id)
			if game["looks"].size() == wanted.size():
				all = i + 1
				break
	return Vector3(first, cards, all)


## Velmo sells his echo, Fulmi takes parcels, Kettlo fights.
func _guests() -> void:
	var game := _game()
	_prepare(game)
	game["sparks"] = Guests.PRICE - 1
	check(Guests.take(game, &"velmo").is_empty() and not Collection.owns(game, &"velmo"), "Velmo gives nothing on credit")
	game["sparks"] = Guests.PRICE + Guests.PRICE_NEXT
	check(Guests.take(game, &"velmo")["news"].size() > 1 and Collection.owns(game, &"to_chyba_twoje") and Trade.sparks(game) == Guests.PRICE_NEXT, "his echo comes with his own card")
	check(Guests.take(game, &"velmo")["news"].is_empty() and Trade.sparks(game) == 0, "the next ones are cheaper")
	check(Guests.take(game, &"fulmi").is_empty(), "Fulmi waits for parcels")
	var trips := 0
	while Guests.parcels(game) < Guests.PARCELS and trips < 9:
		trips += 1
		var trip := Expedition.new(game, trips)
		for spot: Vector2 in trip.sim.parcels.duplicate():
			trip.sim.at = spot
			trip.sim.step()
		for event: Dictionary in trip.sim.take_events():
			if event["what"] == "parcel":
				Guests.found(game)
	check(trips == 2, "parcels for an echo are found in %d trips" % trips)
	check(Collection.owns(game, &"fulmi") == false and not Guests.take(game, &"fulmi").is_empty() and Guests.parcels(game) == 1, "an echo for three parcels")
	check(Guests.level(game) == BattleAi.Level.NORMAL and not Guests.take(game, &"kettlo").is_empty() and Guests.level(game) == BattleAi.Level.HARD, "Kettlo fights harder the second time")
	for id: StringName in Guests.IDS:
		while not Guests.finished(game, id):
			game["sparks"] = 999
			game["parcels"] = 9
			Guests.take(game, id)
		check(Guests.take(game, id).is_empty() and Guests.says(game, id) != "", "%s has nothing more" % id)
	check(Expedition.new(game, 3).sim.parcels.is_empty(), "no more parcels are lost then")
	var bad := {"cards": ["iskrak"], "parcels": "x"}
	_prepare(bad)
	check(Guests.parcels(bad) == 0, "a damaged count is repaired")
