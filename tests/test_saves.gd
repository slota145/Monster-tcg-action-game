extends "res://tests/test_base.gd"
## Saved games: writing, reading, order, damage and the copy, newer versions.

const DIR := "user://test_saves"


func run() -> void:
	SaveFiles.folder = DIR
	remove_tree(DIR)
	check(SaveFiles.list().is_empty() and SaveFiles.newest().is_empty(), "nothing at the start")
	var a := SaveFiles.new_game("Żółta Mewa „Ź”")
	var id := str(a["id"])
	check(SaveFiles.write(a) == OK, "written")
	check(SaveFiles.read(id)["player"] == "Żółta Mewa „Ź”", "Polish letters survive")
	a["seconds"] = 125.5
	check(SaveFiles.write(a) == OK and is_equal_approx(float(SaveFiles.read(id)["seconds"]), 125.5), "written over")
	_break(id + ".save")
	check(not SaveFiles.read(id).is_empty(), "damaged file: the copy is used")
	a["seconds"] = 200.0
	check(SaveFiles.write(a) == OK and SaveFiles.read(id)["seconds"] == 200.0, "saving again repairs it")
	_break(id + ".save")
	check(not SaveFiles.read(id).is_empty(), "a damaged file never replaces the good copy")
	_break(id + ".save.bak")
	check(SaveFiles.read(id).is_empty() and SaveFiles.list().size() == 1 and SaveFiles.list()[0].has("problem"), "both damaged: listed as a problem")
	check(SaveFiles.newest().is_empty(), "nothing to continue")
	var b := SaveFiles.new_game("B")
	SaveFiles.write(b)
	check(SaveFiles.newest()["id"] == b["id"] and SaveFiles.list().size() == 2, "good one is the newest")
	SaveFiles.delete(id)
	check(SaveFiles.list().size() == 1, "deleted with its copy")
	b["version"] = SaveFiles.VERSION + 1
	var f := FileAccess.open(DIR + "/%s.save" % b["id"], FileAccess.WRITE)
	f.store_string(JSON.stringify(b))
	f.close()
	check(SaveFiles.read(str(b["id"])).is_empty(), "a save from a newer game is refused")
	remove_tree(DIR)


func _break(file: String) -> void:
	var f := FileAccess.open(DIR.path_join(file), FileAccess.WRITE)
	f.store_string("{\"version\": 1, \"pla")
	f.close()
