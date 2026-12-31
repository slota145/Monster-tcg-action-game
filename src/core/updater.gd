extends Node
## Updates of the game without downloading the whole app (autoload "Updater", FIRST in the list).
## Based on the updater of the author's NewHaven. CI publishes in the GitHub release "nightly":
## full installs, game-<platform>.pck (the game without the engine) and version.json:
## {"build": N, "commit": "...", "version": "0.1.0", "base": BASE_LEVEL,
##  "packs": {"android": {"size": ..., "sha256": "..."}, "desktop": {...}}}
##
## - At start (_init, before other autoloads and the main scene) a pack downloaded earlier replaces the
##   game files, if it is newer than the install and fits its base level.
## - The pack in use is never written over: every build has its own file, info.json names the current one.
## - A pack that failed to reach the menu MAX_TRIES times in a row is thrown away (confirm_start()).
## Works only in an exported game (elsewhere: with the --with-updates argument).
## A pack does NOT carry changes of project.godot, export_presets.cfg, this file or the Godot version:
## bump BASE_LEVEL then, and the game asks for a full download. CI refuses to publish without it.

signal state_changed(state: String)

const BASE_LEVEL := 1
const RELEASE_URL := "https://github.com/slota145/Monster-tcg-action-game/releases/download/nightly/"
const FULL_DOWNLOAD_URL := "https://github.com/slota145/Monster-tcg-action-game/releases/tag/nightly"
const APK_URL := RELEASE_URL + "game.apk"
## Written at export (tools/build.sh); not in the repository.
const BUILD_INFO := "res://build_info.json"
const MAX_TRIES := 2
## A download without a single new byte for this long is given up.
const STALL_SECONDS := 25.0

## idle, checking, up_to_date, available, downloading, ready, need_full, error
var state := "idle"
## Tests point these somewhere else.
var base_url := RELEASE_URL
var dir := "user://update"
var enabled := false
## Build of the install, and the build that runs (install or pack).
var base_build := 0
var build := 0
var commit := ""
var pack_loaded := false
## The last update did not start and was taken back.
var rolled_back := false
var remote: Dictionary = {}
var _http: HTTPRequest
var _step := ""
var _seen_bytes := 0
var _stalled := 0.0


func _init() -> void:
	enabled = OS.has_feature("template") or "--with-updates" in OS.get_cmdline_user_args()
	var info := read_json(BUILD_INFO)
	base_build = int(info.get("build", 0))
	commit = str(info.get("commit", ""))
	build = base_build
	if enabled:
		load_pack()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_http = HTTPRequest.new()
	_http.request_completed.connect(_on_request_completed)
	add_child(_http)


func _process(delta: float) -> void:
	if state != "downloading":
		return
	var bytes := _http.get_downloaded_bytes()
	_stalled = 0.0 if bytes != _seen_bytes else _stalled + delta
	_seen_bytes = bytes
	if _stalled > STALL_SECONDS:
		_http.cancel_request()
		_http.download_file = ""
		DirAccess.remove_absolute(_part())
		_set_state("error")


static func platform() -> String:
	return "android" if OS.has_feature("android") else "desktop"


static func full_download_url() -> String:
	return APK_URL if platform() == "android" else FULL_DOWNLOAD_URL


## Loads the downloaded pack; removes one that is outdated or does not start.
func load_pack() -> void:
	var info := read_json(_info())
	var pack := dir.path_join(str(info.get("file", "")).get_file())
	var fits := int(info.get("base", -1)) == BASE_LEVEL and int(info.get("build", 0)) > base_build
	if info.is_empty() or not fits or not FileAccess.file_exists(pack):
		_clean("")
		return
	var tries := int(read_json(_tries()).get("tries", 0))
	if tries >= MAX_TRIES:
		rolled_back = true
		_clean("")
		return
	_write_json(_tries(), {"tries": tries + 1})
	_clean(pack.get_file())
	if ProjectSettings.load_resource_pack(pack, true):
		pack_loaded = true
		build = int(info.get("build", 0))
		commit = str(info.get("commit", commit))


## Called by the menu once it works: the running pack is good.
func confirm_start() -> void:
	if FileAccess.file_exists(_tries()):
		DirAccess.remove_absolute(_tries())


## Asks for the newest build, without downloading it.
func check() -> void:
	if not enabled or state in ["checking", "downloading", "ready"]:
		return
	_step = "check"
	_http.timeout = 20.0
	_set_state("checking")
	# the t parameter skips server caches
	if _http.request(base_url + "version.json?t=%d" % int(Time.get_unix_time_from_system())) != OK:
		_set_state("error")


## Downloads the new pack (after check() ended with "available").
func download() -> void:
	if state != "available":
		return
	DirAccess.make_dir_recursive_absolute(dir)
	_step = "download"
	_http.timeout = 0.0  # slow networks may take long; _process() watches for a standstill
	_http.download_file = _part()
	_seen_bytes = 0
	_stalled = 0.0
	_set_state("downloading")
	if _http.request(base_url + "game-%s.pck?b=%d" % [platform(), int(remote.get("build", 0))]) != OK:
		_http.download_file = ""
		_set_state("error")


## 0..1
func progress() -> float:
	var total := int(_remote_pack().get("size", 0))
	return clampf(float(_http.get_downloaded_bytes()) / total, 0.0, 1.0) if total > 0 else 0.0


## Size of the waiting update in megabytes.
func megabytes() -> float:
	return float(_remote_pack().get("size", 0)) / 1048576.0


func _remote_pack() -> Dictionary:
	var packs: Variant = remote.get("packs", {})
	if not packs is Dictionary:
		return {}
	var pack: Variant = (packs as Dictionary).get(platform(), {})
	return pack if pack is Dictionary else {}


func _on_request_completed(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	_http.download_file = ""
	var ok := result == HTTPRequest.RESULT_SUCCESS and code == 200
	if _step == "check":
		_checked(JSON.parse_string(body.get_string_from_utf8()) if ok else null)
	elif _step == "download":
		_downloaded(ok)


func _checked(data: Variant) -> void:
	if not data is Dictionary:
		_set_state("error")
		return
	remote = data
	if int(remote.get("build", 0)) <= build:
		_set_state("up_to_date")
	elif int(remote.get("base", 0)) != BASE_LEVEL:
		_set_state("need_full")
	elif _remote_pack().is_empty():
		_set_state("error")
	else:
		_set_state("available")


func _downloaded(ok: bool) -> void:
	if not ok or FileAccess.get_sha256(_part()) != str(_remote_pack().get("sha256", "")):
		DirAccess.remove_absolute(_part())
		_set_state("error")
		return
	var file := "game-%d.pck" % int(remote.get("build", 0))
	var info := {"file": file, "build": int(remote.get("build", 0)), "base": int(remote.get("base", 0)),
		"commit": str(remote.get("commit", ""))}
	if DirAccess.rename_absolute(_part(), dir.path_join(file)) != OK or not _write_json(_info(), info):
		_set_state("error")
		return
	confirm_start()  # the new pack starts with a clean count
	_set_state("ready")


## Removes everything but the given pack and the notes about it.
func _clean(keep: String) -> void:
	if not DirAccess.dir_exists_absolute(dir):
		return
	for file: String in DirAccess.get_files_at(dir):
		if keep == "" or (file != keep and file not in [_info().get_file(), _tries().get_file()]):
			DirAccess.remove_absolute(dir.path_join(file))


func _part() -> String:
	return dir.path_join("download.part")


func _info() -> String:
	return dir.path_join("info.json")


func _tries() -> String:
	return dir.path_join("tries.json")


func _set_state(s: String) -> void:
	state = s
	state_changed.emit(s)


static func _write_json(path: String, data: Dictionary) -> bool:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(data))
	f.close()
	return true


static func read_json(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return data if data is Dictionary else {}
