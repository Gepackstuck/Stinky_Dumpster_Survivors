extends Node

const CARD: PackedScene = preload("res://scenes/ui/perk_card.tscn")


func _ready() -> void:
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	GameState.reset_run()
	GameState.coins = 50
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	var bg: ColorRect = ColorRect.new()
	bg.color = Color(0.1, 0.09, 0.09)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(bg)
	var offers: Array[Dictionary] = [
		{"kind": &"item", "id": &"cursed_voodoo", "tier": 2, "price": 12, "locked": false},
		{"kind": &"item", "id": &"stray_dog", "tier": 1, "price": 9, "locked": false},
		{"kind": &"weapon", "id": &"syringe", "tier": 3, "price": 31, "locked": false},
		{"kind": &"weapon", "id": &"mosin", "tier": 4, "price": 60, "locked": true},
	]
	var x: float = 8.0
	for i in offers.size():
		var card: PerkCard = CARD.instantiate()
		layer.add_child(card)
		card.position = Vector2(x, 20.0)
		card.setup_offer(offers[i], i + 1, i)
		x += 118.0
	await get_tree().create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/_preview/"))
	img.save_png(ProjectSettings.globalize_path("res://tools/_preview/cards.png"))
	print("CARDS DONE")
	get_tree().quit()
