extends "res://tests/test_base.gd"
## How blows feel: how long the fight stands still, how heroes bend, and that every sound is there.


func run() -> void:
	var Sounds: GDScript = load("res://src/ui/ui_sound.gd")  # not by name: tests compile before autoloads exist
	check(Impact.weight(40.0) == Impact.Weight.LIGHT and Impact.weight(110.0) == Impact.Weight.MIDDLE
		and Impact.weight(200.0) == Impact.Weight.HEAVY and Impact.weight(520.0) == Impact.Weight.HUGE, "blows have weights")
	var feel := Impact.new()
	check(feel.pace(0.016) == 1.0, "no blow, no stop")
	feel.hit(Impact.Weight.HUGE)
	check(feel.pace(0.016) == 0.0, "a blow stops the fight")
	var stood := 0.016
	while feel.pace(0.016) == 0.0:
		stood += 0.016
	check(stood > 0.12 and stood < 0.2, "a huge one for %.2f s" % stood)
	feel = Impact.new()
	stood = 0.0
	for i: int in 600:  # ten blows a second for ten seconds
		if i % 6 == 0:
			feel.hit(Impact.Weight.MIDDLE)
		if feel.pace(1.0 / 60.0) == 0.0:
			stood += 1.0 / 60.0
	check(stood < 2.0, "a hail of blows: the fight stands for %.1f s of 10" % stood)
	feel.last_blow()
	stood = 0.0
	var slow := 0.0
	for i: int in 180:
		var pace := feel.pace(1.0 / 60.0)
		stood += 1.0 / 60.0 if pace == 0.0 else 0.0
		slow += 1.0 / 60.0 if pace > 0.0 and pace < 1.0 else 0.0
	check(stood > 0.2 and slow > 0.6 and feel.pace(0.016) == 1.0, "the last blow: stands, goes slowly, then as always")

	var sim := BattleSim.new()
	for id: StringName in Heroes.IDS:
		var f := sim.add(Heroes.get_hero(id), 0, Vector2.ZERO)
		var body := HeroBody.new(f.hero)
		root.add_child(body)
		body.take(Vector2(1, 0), Impact.Weight.HUGE)
		var react := body.get_child(0) as Node3D
		var top := react.to_global(Vector3.UP * 2.0) - body.global_position
		check(top.x > 0.15, "%s bends the way of the blow at once (%.2f m)" % [id, top.x])
		body.quiver(0.011, 0.016, Impact.Weight.HUGE)
		var trembles := react.position
		body.quiver(0.034, 0.016, Impact.Weight.HUGE)
		check(trembles.distance_to(react.position) > 0.03, "%s trembles" % id)
		var far := 0.0
		for i: int in 90:
			body.animate(1.0 / 60.0, f, Vector2.ZERO)
			far = maxf(far, (react.global_position - body.global_position).length())
		check(far < 1.2 and (react.global_position - body.global_position).length() < 0.02 and absf(react.scale.x - 1.0) < 0.02, "%s comes back (was %.2f m away)" % [id, far])
		if body._parts.has("coil_0"):
			_serpent(body, f)
			continue
		f.health = 0.0
		body.take(Vector2(1, 0), Impact.Weight.LIGHT)
		body.fall()
		var least := 9.0
		for i: int in 48:  # the slow motion
			body.animate(Impact.SLOW_PACE / 60.0, f, Vector2.ZERO)
			least = minf(least, react.to_global(Vector3.UP * 2.0).x - body.global_position.x)
		var bent := react.to_global(Vector3.UP * 2.0) - body.global_position
		check(least > 0.15 and bent.x > 1.0, "%s never stands up again while falling (%.2f m, %.2f m)" % [id, least, bent.x])
		for i: int in 60:
			body.animate(1.0 / 60.0, f, Vector2.ZERO)
		top = react.to_global(Vector3.UP * 2.0) - body.global_position
		check(top.y < 0.9 and top.x > 1.0, "%s falls away from the last blow" % id)
		body.queue_free()

	var missing: Array[String] = []
	for sound: String in load("res://src/battle/battle.gd").call("sounds", sim.fighters):
		for file: String in Sounds.call("files", sound):
			if not ResourceLoader.exists(file):
				missing.append(file)
	check(missing.is_empty(), "every sound of a fight is there %s" % [missing])
	var words := RegEx.create_from_string("UiSound\\.play(?:\\.bind)?\\(\"([a-z_]+)\"")
	for folder: String in ["battle", "land", "market", "cards", "ui"]:
		for file: String in DirAccess.get_files_at("res://src/" + folder):
			if file.ends_with(".gd"):
				for found: RegExMatch in words.search_all(FileAccess.get_file_as_string("res://src/%s/%s" % [folder, file])):
					for path: String in Sounds.call("files", found.get_string(1)):
						if not ResourceLoader.exists(path):
							missing.append(path)
	check(missing.is_empty(), "and every other one that is played %s" % [missing])


## It lies on the ground already: only its neck falls, the way of the blow.
func _serpent(body: HeroBody, f: BattleSim.Fighter) -> void:
	var head := body._parts["head"]
	for way: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.DOWN]:
		body._down = 0.0
		f.health = f.hero.health
		for i: int in 90:
			body.animate(1.0 / 60.0, f, Vector2.ZERO)
		var from := head.global_position
		f.health = 0.0
		body.take(way, Impact.Weight.LIGHT)
		body.fall()
		var most := 0.0
		var back := 0.0
		for i: int in 108:  # the slow motion, then as always
			body.animate((Impact.SLOW_PACE if i < 48 else 1.0) / 60.0, f, Vector2.ZERO)
			var off := (head.global_position - from).dot(Vector3(way.x, 0, way.y))
			most = maxf(most, off)
			back = maxf(back, most - off)
		check(most > 0.7 and back < 0.25, "%s: the neck falls away from the blow %s (%.2f m, back %.2f m)" % [f.hero.id, way, most, back])
		check(head.global_position.y < from.y * 0.6 and head.global_position.y > 0.0, "and lies low (%.2f m of %.2f m)" % [head.global_position.y, from.y])
