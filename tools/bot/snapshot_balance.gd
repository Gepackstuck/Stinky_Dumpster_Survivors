extends SceneTree
## Export applied values as well as override instructions for the frozen epoch.


func _initialize() -> void:
	call_deferred("_snapshot")


func _snapshot() -> void:
	var args: Dictionary = {}
	for arg: String in OS.get_cmdline_user_args():
		var parts: PackedStringArray = arg.trim_prefix("--").split("=", true, 1)
		if parts.size() == 2:
			args[parts[0]] = parts[1]
	var balance: Node = root.get_node("Balance")
	var overrides: Variant = JSON.parse_string(FileAccess.get_file_as_string(String(args["balance"])))
	if not overrides is Dictionary:
		quit(1)
		return
	balance.apply_overrides(overrides)
	var values: Dictionary = {}
	for key: StringName in balance.TUNABLE:
		values[String(key)] = balance.get(key)
	for key: String in ["ITEMS", "WEAPONS", "CHARACTERS"]:
		values[key] = balance.get(key)
	var file: FileAccess = FileAccess.open(String(args["out"]), FileAccess.WRITE)
	if file == null:
		quit(1)
		return
	file.store_string(JSON.stringify(values, "  "))
	file.close()
	quit()
