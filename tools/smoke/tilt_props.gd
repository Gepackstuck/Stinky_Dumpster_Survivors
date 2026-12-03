extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")
const DIR: String = "res://tools/_preview/tilt_props"
const ROWS: Array[Array] = [
	[["car_wreck", 112.0], ["container", 108.0], ["dumpster_0", 40.0], ["dumpster_1", 40.0], ["fridge", 22.0]],
	[["crate_0", 20.0], ["tv_wreck_0", 24.0], ["tires_0", 22.0], ["drum_stack_0", 30.0], ["barrel_fire_0", 15.0], ["bucket_0", 13.0], ["toilet_0", 15.0], ["traffic_cone_0", 13.0]],
	[["sofa_0", 46.0], ["mattress_0", 42.0], ["bench_0", 36.0], ["pallet_stack_0", 30.0], ["bathtub", 44.0], ["shopping_cart_0", 26.0], ["wheelbarrow_0", 32.0]],
	[["stroller_0", 22.0], ["fence_0", 40.0], ["gravestone_0", 16.0], ["mailbox_0", 16.0], ["sign_post_0", 14.0], ["trash_pile_0", 30.0], ["bush_dead_0", 22.0], ["bones_0", 24.0], ["corpse_0", 34.0]],
]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	seed(5)
	GameState.character = &"guard"
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	level.get_node(^"Spawner").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.4).timeout
	get_tree().paused = false
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	var here: Vector2 = player.global_position
	for node: Node in TiltView.active.get_children():
		if node is TiltArena:
			for made: Node in node.get_children():
				if made is MeshInstance3D and made.global_position.distance_to(TiltSprite.ground_point(here)) < 3.2:
					made.visible = false
	for r: int in ROWS.size():
		var total: float = ROWS[r].reduce(func(sum: float, item: Array) -> float: return sum + item[1] + 22.0, 0.0)
		var x: float = -total * 0.5
		for item: Array in ROWS[r]:
			var at: Vector2 = here + Vector2(x + item[1] * 0.5, [-150.0, -70.0, 60.0, 150.0][r])
			TiltSolid.prop(TiltView.active, item[0], at, item[1], false, Color(Balance.TILT_SOLID_TINT, 1.0))
			x += item[1] + 22.0
	Settings.tilt_zoom = 1.7
	await get_tree().create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(DIR + "/all.png"))
	print("PROPS DONE")
	get_tree().quit()
