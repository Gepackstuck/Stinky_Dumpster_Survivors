extends Node
## Шторм событий для проверки звукового микса: что реально играет за секунду. Запуск с --audio-driver Dummy.


func _ready() -> void:
	Settings.art_style = "new"
	Profile.sandbox = false
	_run.call_deferred()


func _run() -> void:
	await get_tree().create_timer(0.3).timeout
	AudioManager.take_stats()
	var kills: Array[StringName] = [&"squid_gopnik", &"chaser", &"spitter", &"microbe"]
	for sec: int in 3:
		for step: int in 60:
			for k: int in 3:
				EventBus.enemy_died.emit(kills[randi() % kills.size()], Vector2.ZERO)
			for h: int in 10:
				EventBus.enemy_hurt.emit(randf() < 0.1, randf_range(0.6, 4.0))
			for w: int in 6:
				EventBus.weapon_fired.emit(&"shoot", [&"mosin", &"pipe_gun", &"slingshot", &"mop"][randi() % 4])
			for x: int in 3:
				EventBus.xp_collected.emit(1)
			await get_tree().create_timer(1.0 / 60.0).timeout
		print("СЕКУНДА %d: %s" % [sec + 1, JSON.stringify(AudioManager.take_stats())])
	get_tree().quit()
