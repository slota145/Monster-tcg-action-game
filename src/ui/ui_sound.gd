class_name UiSound
extends RefCounted
## Sounds of the interface.

const TAP := preload("res://assets/audio/tap.wav")


static func tap() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var player := AudioStreamPlayer.new()
	player.stream = TAP
	player.bus = Settings.EFFECTS
	player.finished.connect(player.queue_free)
	tree.root.add_child(player)  # outlives a change of scene
	player.play()
