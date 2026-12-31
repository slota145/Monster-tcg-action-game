extends SceneTree
## Starts tools/screenshot_run.gd once the autoloads exist (a main script compiles before them).


func _initialize() -> void:
	_start.call_deferred()


func _start() -> void:
	var script := load("res://tools/screenshot_run.gd") as GDScript
	if script == null or not script.can_instantiate():
		quit(1)
		return
	root.add_child(script.new() as Node)
