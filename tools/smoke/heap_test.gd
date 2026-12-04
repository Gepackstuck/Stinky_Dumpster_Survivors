extends Node

const MAIN: PackedScene = preload("res://scenes/levels/main.tscn")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(40.0, true, false, true).timeout.connect(get_tree().quit)
	Profile.sandbox = true
	Settings.art_style = "new"
	_run.call_deferred()


func _run() -> void:
	var level: Node = MAIN.instantiate()
	get_tree().root.add_child(level)
	get_tree().current_scene = level
	level.get_node(^"WaveManager").process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(3.0).timeout
	level.find_child("LevelUpScreen", true, false).get_node(^"Root").hide()
	get_tree().paused = false
	await get_tree().create_timer(2.0).timeout
	var player: Node2D = get_tree().get_first_node_in_group(&"player")
	for k: int in 5:
		EventBus.xp_drop_requested.emit(player.global_position + Vector2(-130.0, -30.0) + Vector2(k * 8.0, 0.0), 2)
	for k: int in 8:
		EventBus.xp_drop_requested.emit(player.global_position + Vector2(100.0, -40.0) + Vector2.from_angle(k * 0.8) * 30.0, 2)
	for k: int in 60:
		EventBus.xp_drop_requested.emit(player.global_position + Vector2(60.0, 80.0) + Vector2.from_angle(k * 1.3) * (k % 9), 1)
	await get_tree().create_timer(1.2).timeout
	_report("LAID")
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/heaps.png" % OS.get_environment("OUT"))
	var earned: int = GameState.run_coins_earned
	var got: Array[int] = [0, 0]
	EventBus.xp_collected.connect(func(a: int) -> void:
		got[0] += a
		got[1] += 1)
	for node: Node in get_tree().get_nodes_in_group(&"pickups"):
		var pickup: XpPickup = node
		pickup.rush(player)
	await get_tree().create_timer(3.0).timeout
	print("TAKEN value=%d pieces=%d coins=%d left=%d" % [got[0], got[1], GameState.run_coins_earned - earned, get_tree().get_nodes_in_group(&"pickups").size()])
	for k: int in 12:
		EventBus.xp_drop_requested.emit(player.global_position + Vector2(-100.0, 40.0), 1)
	await get_tree().create_timer(1.0).timeout
	_report("AGAIN")
	get_tree().quit()


func _report(label: String) -> void:
	var rows: Array = get_tree().get_nodes_in_group(&"pickups").reduce(func(found: Array, node: Node) -> Array:
		var pickup: XpPickup = node
		found.append("%d/%d" % [pickup.pieces(), pickup.amount()])
		return found
	, [])
	print("%s count=%d pieces/value=%s" % [label, rows.size(), rows])
