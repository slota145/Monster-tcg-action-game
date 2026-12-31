extends "res://tests/test_base.gd"
## The updater against a small HTTP server that plays the GitHub release.
## Needs: godot --headless --path . -s res://tests/test_updater.gd -- --with-updates

const DIR := "user://test_update"
const SRV := "user://test_update_srv"
const PROBE := "res://updater_probe.txt"

var _server := TCPServer.new()
var _files: Dictionary[String, PackedByteArray] = {}
var _peers: Array[Array] = []


func _process(_delta: float) -> bool:
	while _server.is_listening() and _server.is_connection_available():
		_peers.append([_server.take_connection(), ""])
	for entry: Array in _peers.duplicate():
		var peer: StreamPeerTCP = entry[0]
		peer.poll()
		if peer.get_available_bytes() > 0:
			entry[1] += peer.get_utf8_string(peer.get_available_bytes())
		if not (entry[1] as String).contains("\r\n\r\n"):
			continue
		var path := (entry[1] as String).get_slice(" ", 1).get_slice("?", 0)
		var body: PackedByteArray = _files.get(path, PackedByteArray())
		peer.put_data(("HTTP/1.1 %s\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % [
			"200 OK" if _files.has(path) else "404 Not Found", body.size()]).to_utf8_buffer())
		peer.put_data(body)
		peer.disconnect_from_host()
		_peers.erase(entry)
	return false


func _publish(build: int, base: int, sha_ok := true, with_pack := true) -> void:
	DirAccess.make_dir_recursive_absolute(SRV)
	var f := FileAccess.open(SRV + "/probe.txt", FileAccess.WRITE)
	f.store_string("build %d" % build)
	f.close()
	var path := SRV + "/game.pck"
	var packer := PCKPacker.new()
	packer.pck_start(path)
	packer.add_file(PROBE, SRV + "/probe.txt")
	packer.flush()
	var platform: String = updater.platform()
	_files["/game-%s.pck" % platform] = FileAccess.get_file_as_bytes(path)
	var packs := {}
	if with_pack:
		packs[platform] = {"size": FileAccess.get_file_as_bytes(path).size(), "sha256": FileAccess.get_sha256(path) if sha_ok else "bad"}
	_files["/version.json"] = JSON.stringify({"build": build, "base": base, "commit": "c%d" % build, "packs": packs}).to_utf8_buffer()


func _wait(states: Array[String]) -> void:
	var until := Time.get_ticks_msec() + 8000
	while updater.state not in states and Time.get_ticks_msec() < until:
		await process_frame


func _check_now() -> void:
	updater.state = "idle"
	updater.check()
	await _wait(["up_to_date", "available", "error", "need_full"])


func _download() -> void:
	await _check_now()
	updater.download()
	await _wait(["ready", "error"])


func run() -> void:
	check(updater.enabled, "updates enabled by --with-updates")
	check(_server.listen(0, "127.0.0.1") == OK, "server listens")
	updater.base_url = "http://127.0.0.1:%d/" % _server.get_local_port()
	updater.dir = DIR
	remove_tree(DIR)
	updater.build = 5
	updater.base_build = 5

	await _check_now()
	check(updater.state == "error", "no version.json: error")
	_publish(5, updater.BASE_LEVEL)
	await _check_now()
	check(updater.state == "up_to_date", "same build: up to date")
	_publish(7, updater.BASE_LEVEL + 1)
	await _check_now()
	check(updater.state == "need_full", "another base level: full download")
	_publish(7, updater.BASE_LEVEL, true, false)
	await _check_now()
	check(updater.state == "error", "no pack for this platform: error")
	_publish(7, updater.BASE_LEVEL, false)
	await _download()
	check(updater.state == "error" and DirAccess.get_files_at(DIR).is_empty(), "damaged pack refused and removed")

	_publish(8, updater.BASE_LEVEL)
	await _download()
	check(updater.state == "ready" and FileAccess.file_exists(DIR + "/game-8.pck"), "pack downloaded")
	check(not FileAccess.file_exists(PROBE), "not used before a restart")
	updater.load_pack()
	check(updater.pack_loaded and updater.build == 8, "pack loaded at start")
	check(FileAccess.get_file_as_string(PROBE) == "build 8", "its files are in the game")
	updater.confirm_start()

	_publish(9, updater.BASE_LEVEL)
	await _download()
	check(FileAccess.file_exists(DIR + "/game-8.pck") and FileAccess.file_exists(DIR + "/game-9.pck"), "the pack in use stays until the restart")
	updater.build = 5
	updater.load_pack()
	check(updater.build == 9 and not FileAccess.file_exists(DIR + "/game-8.pck"), "newer pack loaded, older removed")

	# two starts without reaching the menu: the third start goes back to the install
	updater.build = 5
	updater.load_pack()
	check(updater.build == 9 and not updater.rolled_back, "second try of the pack")
	updater.build = 5
	updater.load_pack()
	check(updater.build == 5 and updater.rolled_back and DirAccess.get_files_at(DIR).is_empty(), "pack that never starts is taken back")

	await _download()
	updater.build = 20
	updater.base_build = 20
	updater.load_pack()
	check(updater.build == 20 and DirAccess.get_files_at(DIR).is_empty(), "older pack removed after a newer install")
	_server.stop()
	remove_tree(DIR)
	remove_tree(SRV)
