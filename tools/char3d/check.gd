extends SceneTree

const ROOT: String = "res://scripts/actors3d/%s"
const GROUPS: Array[String] = ["heroes", "enemies", "bosses", "companions"]
const SAMPLES: int = 12


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	await process_frame
	var broken: int = 0
	var total: int = 0
	for group: String in GROUPS:
		for file: String in DirAccess.get_files_at(ROOT % group):
			if file.get_extension() != "gd":
				continue
			total += 1
			var source: GDScript = load(ROOT % group + "/" + file)
			if not source.can_instantiate():
				broken += 1
				print("BROKEN ", file)
				continue
			var actor: Node3D = source.new()
			root.add_child(actor)
			actor.build()
			var parts: int = actor.skins.size()
			for entry: Dictionary in actor.ANIMS:
				for sample: int in SAMPLES:
					actor.pose(entry["id"], entry["length"] * sample / SAMPLES, entry["length"])
			print(file.get_basename(), " parts=", parts, " anims=", actor.ANIMS.size())
			actor.free()
	print("CHECKED ", total, " BROKEN ", broken)
	quit()
