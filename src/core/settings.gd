class_name Settings
extends RefCounted
## Settings of the device (not part of a saved game): sound, graphics, full screen.

signal graphics_changed

const MUSIC := &"Music"
const EFFECTS := &"Effects"
const ALL := &"Master"
const BUSES: Array[StringName] = [ALL, MUSIC, EFFECTS]
const START: Dictionary[StringName, int] = {ALL: 80, MUSIC: 70, EFFECTS: 80}
enum Quality { LOW, MEDIUM, HIGH }

## Tests use their own file.
static var file := "user://settings.cfg"
static var volumes: Dictionary[StringName, int] = {}
static var quality := Quality.MEDIUM
static var fullscreen := false
static var vibration := true
## Carries the signal (static signals do not exist).
static var events := Settings.new()


static func prepare() -> void:
	if not volumes.is_empty():
		return
	for bus: StringName in BUSES:
		if AudioServer.get_bus_index(bus) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
			AudioServer.set_bus_send(AudioServer.bus_count - 1, ALL)
	if AudioServer.get_bus_effect_count(0) == 0:  # many sounds at once must not crackle
		AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())
	var config := ConfigFile.new()
	config.load(file)  # none yet = the defaults
	for bus: StringName in BUSES:
		set_volume(bus, _number(config, "sound", String(bus), START[bus]))
	quality = clampi(_number(config, "graphics", "quality", Quality.MEDIUM if is_phone() else Quality.HIGH), 0, 2) as Quality
	vibration = _number(config, "feel", "vibration", 1) == 1
	Lang.use(str(config.get_value("text", "language", Lang.of_device() if SaveFiles.newest().is_empty() else Lang.SOURCE)))  # who played before there was a choice stays with Polish
	if not is_phone() and _number(config, "graphics", "fullscreen", 0) == 1:
		set_fullscreen(true)


static func save() -> void:
	var config := ConfigFile.new()
	config.load(file)  # keeps what others have there
	for bus: StringName in BUSES:
		config.set_value("sound", String(bus), volumes[bus])
	config.set_value("graphics", "quality", int(quality))
	config.set_value("graphics", "fullscreen", int(fullscreen))
	config.set_value("feel", "vibration", int(vibration))
	config.set_value("text", "language", Lang.code)
	config.save(file)


## In percent.
static func set_volume(bus: StringName, percent: int) -> void:
	percent = clampi(percent, 0, 100)
	volumes[bus] = percent
	var i := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_mute(i, percent == 0)
	# squared: half way on the slider also sounds like half
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(pow(percent / 100.0, 2.0), 0.0001)))


static func set_quality(value: Quality) -> void:
	quality = value
	events.graphics_changed.emit()


static func set_fullscreen(on: bool) -> void:
	fullscreen = on
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)


## The phone trembles for some milliseconds.
static func buzz(milliseconds: int) -> void:
	if milliseconds > 0 and vibration and is_phone():
		Input.vibrate_handheld(milliseconds)


static func is_phone() -> bool:
	return OS.has_feature("mobile")


static func _number(config: ConfigFile, section: String, key: String, start: int) -> int:
	var value: Variant = config.get_value(section, key, start)
	return int(value) if value is int or value is float else start
