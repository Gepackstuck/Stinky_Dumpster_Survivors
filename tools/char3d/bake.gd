extends Node

const OUT: String = "res://assets/hd/actors"
const ATLAS_WIDTH: int = 2048
const PROBE_PPU: float = 80.0
const PROBE_FRAME: Vector2i = Vector2i(512, 512)
const GAP: int = 2


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var wanted: PackedStringArray = OS.get_environment("BAKE").split(",", false)
	var book: Dictionary = ActorBook.all().duplicate()
	for group: String in ActorBook.GROUPS:
		for file: String in DirAccess.get_files_at("res://scripts/actors3d/%s" % group):
			if file.get_extension() != "gd":
				continue
			var id: StringName = StringName(file.get_basename())
			if not wanted.is_empty() and not String(id) in wanted:
				continue
			book[String(id)] = await _bake(id, group)
			print("BAKED ", id, " ", book[String(id)]["frame"])
	var out: FileAccess = FileAccess.open(ActorBook.BOOK, FileAccess.WRITE)
	out.store_string(JSON.stringify(book))
	out.close()
	get_tree().quit()


func _bake(id: StringName, group: String) -> Dictionary:
	var hero: bool = group == "heroes"
	var path: String = "res://assets/sprites/%s_%s.png" % ["player" if hero else "enemy", id]
	if group == "companions":
		path = "res://assets/sprites/%s.png" % ("buddy_dog" if String(id).begins_with("buddy_dog") else String(id))
	var info: Dictionary = ArtStyle.info(path)
	var sprite: Sprite2D = Sprite2D.new()
	var vis: float = 1.0
	if group == "enemies" or group == "bosses":
		vis = Balance.BOSS_VISUAL_SCALE if Balance.ENEMIES[id].has("anim_rows") else Balance.ENEMY_VISUAL_SCALE
	var nominal: float = ArtStyle.apply(sprite, path) * vis
	var sheet: Image = TiltSprite.plain(sprite.texture).get_image()
	if sheet.is_compressed():
		sheet.decompress()
	var cell: Vector2i = Vector2i(sheet.get_width() / sprite.hframes, sheet.get_height() / sprite.vframes)
	var tall: float = sheet.get_region(Rect2i(Vector2i.ZERO, cell)).get_used_rect().size.y * nominal
	sprite.free()
	var probe: ActorStage = ActorStage.create(id, PROBE_PPU, PROBE_FRAME, 0.9)
	add_child(probe)
	var first: Dictionary = probe.actor.ANIMS[0]
	var seen: Image = await _render(probe, first["id"], 0.0, first["length"], Balance.ACTOR_PROBE_YAW)
	var height: float = seen.get_used_rect().size.y / PROBE_PPU
	probe.free()
	var size_mult: float = Balance.ACTOR_SIZE_MULT.get(id, 1.0)
	var unit: float = tall / height * size_mult
	var ppu: float = unit * Balance.ACTOR_DENSITY
	var extent: Vector2 = Balance.ACTOR_EXTENT[group]
	var frame: Vector2i = Vector2i((extent * ppu).ceil())
	var entry: Dictionary = {"ppu": ppu, "frame": [frame.x, frame.y], "center": Balance.ACTOR_CENTER, "world": 1.0 / Balance.ACTOR_DENSITY, "nominal": nominal, "foot": float(info.get("foot", 12.0)) * vis, "anims": {}}
	var stage: ActorStage = ActorStage.create(id, ppu, frame, Balance.ACTOR_CENTER)
	add_child(stage)
	var rest: Image = await _render(stage, first["id"], 0.0, first["length"], Balance.ACTOR_REST_YAW)
	var used_rest: Rect2i = rest.get_used_rect()
	var corner: Vector2 = Vector2(used_rest.position) - stage.pivot
	entry["box"] = [corner.x, corner.y, used_rest.size.x, used_rest.size.y]
	var shots: Array[Dictionary] = []
	var baked: bool = group in ActorBook.BAKED_GROUPS and OS.get_environment("BOOK") == ""
	for anim: Dictionary in stage.actor.ANIMS:
		var name: String = anim["id"]
		var length: float = anim["length"]
		var record: Dictionary = {"length": length}
		if baked:
			var count: int = Balance.ACTOR_BAKE_FRAMES.get(name, Balance.ACTOR_BAKE_FRAMES_DEFAULT)
			var yaws: int = Balance.ACTOR_BAKE_DEATH_YAWS if name == "death" else Balance.ACTOR_BAKE_YAWS
			record["count"] = count
			record["yaws"] = yaws
			record["frames"] = []
			record["frames"].resize(count * yaws)
			for yaw: int in yaws:
				for index: int in count:
					var at: float = length * index / (count - 1 if name == "death" else count)
					var image: Image = await _render(stage, name, at, length, 360.0 * yaw / yaws)
					var used: Rect2i = image.get_used_rect()
					if used.size == Vector2i.ZERO:
						used = Rect2i(Vector2i(stage.pivot), Vector2i.ONE)
					shots.append({"image": image.get_region(used), "anim": name, "slot": yaw * count + index, "pivot": Vector2i(stage.pivot.round()) - used.position})
		entry["anims"][name] = record
	stage.free()
	if group in ActorBook.BAKED_GROUPS and not baked:
		entry["anims"] = ActorBook.page(id)["anims"]
	if not shots.is_empty():
		_pack(id, entry, shots)
	return entry


func _render(stage: ActorStage, anim: String, time: float, length: float, yaw: float) -> Image:
	stage.show_pose(anim, time, length, yaw)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image: Image = stage.get_texture().get_image()
	image.convert(Image.FORMAT_RGBA8)
	return image


func _pack(id: StringName, entry: Dictionary, shots: Array[Dictionary]) -> void:
	shots.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["image"].get_height() > b["image"].get_height())
	var cursor: Vector2i = Vector2i.ZERO
	var shelf: int = 0
	for shot: Dictionary in shots:
		var size: Vector2i = shot["image"].get_size()
		if cursor.x + size.x > ATLAS_WIDTH:
			cursor = Vector2i(0, cursor.y + shelf + GAP)
			shelf = 0
		shot["at"] = cursor
		cursor.x += size.x + GAP
		shelf = maxi(shelf, size.y)
	var atlas: Image = Image.create_empty(ATLAS_WIDTH, cursor.y + shelf, false, Image.FORMAT_RGBA8)
	for shot: Dictionary in shots:
		var image: Image = shot["image"]
		var at: Vector2i = shot["at"]
		atlas.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), at)
		entry["anims"][shot["anim"]]["frames"][shot["slot"]] = [at.x, at.y, image.get_width(), image.get_height(), shot["pivot"].x, shot["pivot"].y]
	atlas.save_png(ProjectSettings.globalize_path(ActorBook.sheet_path(id)))
	print("ATLAS ", id, " ", atlas.get_size(), " frames=", shots.size())
