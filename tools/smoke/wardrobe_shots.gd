extends Node

const OUT: String = "res://tools/_preview/actors"
const SETS: Array[Array] = [[&"pot", &"cigarette"], [&"foil_hat", &"dirty_glasses"], [&"golden_toilet", &"gum"], [&"ushanka", &"binoculars"], [&"helmet", &"dried_fish"], [&"crown", &"gold_tooth"], [&"combo_double_head", &"cursed_mirror"], [&"combo_russian_winter", &"combo_smoke"], [&"cursed_rat_crown", &""], [&"trophy_hat_0", &""], [&"trophy_hat_1", &""], [&"trophy_hat_2", &""], [&"trophy_hat_3", &""], [&"trophy_hat_4", &""], [&"trophy_hat_5", &""]]
const CELL: int = 200


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var heroes: Array[StringName] = []
	for key: String in ActorBook.all():
		if ActorBook.group_of(key) == "heroes":
			heroes.append(StringName(key))
	var sheet: Image = Image.create_empty(CELL * 10, CELL * 2, false, Image.FORMAT_RGBA8)
	var sets: Image = Image.create_empty(CELL * 5, CELL * 3, false, Image.FORMAT_RGBA8)
	for i: int in heroes.size():
		await _paste(sheet, Vector2i(i % 10, i / 10), heroes[i], &"pot", &"dirty_glasses")
	for i: int in SETS.size():
		await _paste(sets, Vector2i(i % 5, i / 5), &"hobo", SETS[i][0], SETS[i][1])
	sheet.save_png(ProjectSettings.globalize_path(OUT + "/wear_heroes.png"))
	sets.save_png(ProjectSettings.globalize_path(OUT + "/wear_sets.png"))
	get_tree().quit()


func _paste(sheet: Image, cell: Vector2i, hero: StringName, head: StringName, face: StringName) -> void:
	var stage: ActorStage = ActorStage.from_page(hero)
	add_child(stage)
	stage.show_pose("idle", 0.0, 2.0, Balance.ACTOR_REST_YAW)
	ActorWardrobe.new(stage.actor).wear(head, face)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image: Image = stage.get_texture().get_image()
	image.convert(Image.FORMAT_RGBA8)
	image.resize(CELL, CELL * image.get_height() / image.get_width(), Image.INTERPOLATE_NEAREST)
	var back: Image = Image.create_empty(CELL, CELL, false, Image.FORMAT_RGBA8)
	back.fill(Color(0.22, 0.14, 0.3))
	back.blend_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i.ZERO)
	sheet.blit_rect(back, Rect2i(Vector2i.ZERO, back.get_size()), cell * CELL)
	stage.free()
