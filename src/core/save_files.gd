class_name SaveFiles
extends RefCounted
## Saved games: one JSON file per game (JSON can never run code when loaded). A save is written aside
## and swapped in; the one before stays as .bak and is used when the main file is damaged.

const VERSION := 1
const EXTENSION := "save"

## Tests use their own folder.
static var folder := "user://saves"


static func new_game(player: String) -> Dictionary:
	var now := Time.get_unix_time_from_system()
	return {"version": VERSION, "id": "%08x%08x" % [randi(), randi()], "player": player,
		"created": now, "saved_at": now, "seconds": 0.0, "cards": []}


## All games, the last played first. Damaged ones are listed too: {"id", "problem"}.
static func list() -> Array[Dictionary]:
	var ids: Dictionary[String, bool] = {}
	if DirAccess.dir_exists_absolute(folder):
		for file: String in DirAccess.get_files_at(folder):
			var name := file.trim_suffix(".bak")
			if name.get_extension() == EXTENSION:
				ids[name.get_basename()] = true
	var out: Array[Dictionary] = []
	for id: String in ids:
		var game := read(id)
		out.append(game if not game.is_empty() else {"id": id, "problem": true, "saved_at": 0.0})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["saved_at"]) > float(b["saved_at"]))
	return out


## The last played game that can be loaded, or {}.
static func newest() -> Dictionary:
	for game: Dictionary in list():
		if not game.has("problem"):
			return game
	return {}


## {} when neither the save nor its copy can be used.
static func read(id: String) -> Dictionary:
	var game := _read_file(_path(id), id)
	return game if not game.is_empty() else _read_file(_path(id) + ".bak", id)


static func write(game: Dictionary) -> Error:
	DirAccess.make_dir_recursive_absolute(folder)
	var id := str(game["id"])
	game["saved_at"] = Time.get_unix_time_from_system()
	var aside := _path(id) + ".tmp"
	var f := FileAccess.open(aside, FileAccess.WRITE)
	if f == null:
		return FileAccess.get_open_error()
	f.store_string(JSON.stringify(game, "\t", false, true))
	f.flush()
	var error := f.get_error()
	f.close()
	if error == OK and _read_file(aside, id).is_empty():
		error = ERR_FILE_CORRUPT  # e.g. a full disk
	if error == OK and not _read_file(_path(id), id).is_empty():
		error = DirAccess.rename_absolute(_path(id), _path(id) + ".bak")
	if error == OK:
		error = DirAccess.rename_absolute(aside, _path(id))
	if error != OK:
		DirAccess.remove_absolute(aside)
	return error


static func delete(id: String) -> void:
	for path: String in [_path(id), _path(id) + ".bak"]:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)


static func _path(id: String) -> String:
	return folder.path_join(id.validate_filename() + "." + EXTENSION)


static func _read_file(path: String, id: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Dictionary:
		return {}
	var game: Dictionary = json.data
	if not game.has_all(["version", "id", "player", "saved_at", "seconds"]) or str(game["id"]) != id:
		return {}
	return game if int(game["version"]) <= VERSION else {}
