extends ColorRect
## Корень уровня. Сбрасывает состояние забега, задаёт размер арены, ставит игрока в центр.

@onready var _player: Node2D = $Player
@onready var _wave_manager: WaveManager = $WaveManager


func _enter_tree() -> void:
	# До _ready() детей: игрок и HUD сразу видят свежее состояние (и сброшенные перки).
	GameState.reset_run()


func _ready() -> void:
	size = Vector2(Balance.ARENA_SIZE, Balance.ARENA_SIZE)
	var from_tape: bool = SceneFlow.from_tape
	SceneFlow.from_tape = false
	if from_tape:
		ArtStyle.arrive_from_screen()
		ArtStyle.landing.connect(_on_landing, CONNECT_ONE_SHOT)
	var veil: CanvasLayer = _hang_static() if from_tape else null
	if from_tape:
		_park_player()
	else:
		_start_run(false)
	add_child(CompanionManager.new())
	add_child(BottleGrenades.new())   # Н7: бутылки-гранаты
	add_child(Graffiti.new())         # Н30: граффити о прошлых смертях
	add_child(DuelScreen.new())       # Н31: экран раунда битвы героев
	add_child(BuddyKeeper.new())      # Н16: пёс-спутник и бездомный пёс
	if ArtStyle.is_hd():
		var air: HdAtmosphere = HdAtmosphere.new()   # свет, тьма, туман реалистичного стиля
		add_child(air)
		air.setup(_player)
		y_sort_enabled = true   # вид 3/4: герой, враги и декорации сортируются по высоте экрана (кто ниже - тот ближе)
		$Enemies.y_sort_enabled = true
		$Pickups.z_index = -1
		var props: ArenaProps = ArenaProps.new()
		add_child(props)
		if Settings.tilt_view:
			var tilt: TiltView = TiltView.new()
			add_child(tilt)
			await tilt.setup(self, _player, props, air, from_tape)
			if not is_inside_tree():
				return
			add_child(TiltZoomKeys.new())
	ArtStyle.prewarm_wave(1, _kinds_ahead(1))
	EventBus.wave_started.connect(_prewarm_for_wave)
	EventBus.run_won.connect(_open_gate)
	if from_tape:
		_start_run(true)
		ArtStyle.release_arrival()
		_drop_static(veil)
	if not GameState.weapons.is_empty():
		# у персонажа своё стартовое оружие: выдаём его и запускаем 1-ю волну без выбора
		EventBus.weapons_changed.emit()
		if ArtStyle.arriving():
			await ArtStyle.arrived
		EventBus.perk_chosen.emit(StringName("w_" + String(GameState.weapons[0]["id"])))


func _kinds_ahead(wave: int) -> Array[StringName]:
	var kinds: Array[StringName] = []
	for w: int in range(wave, wave + Balance.PREWARM_WAVES_AHEAD + 1):
		var kind: StringName = _wave_manager.wave_kind(w)
		if (kind == &"elite" or kind == &"boss") and not kinds.has(kind):
			kinds.append(kind)
	return kinds


func _prewarm_for_wave(wave: int) -> void:
	ArtStyle.prewarm_wave(wave, _kinds_ahead(wave))


func _hang_static() -> CanvasLayer:
	var veil: CanvasLayer = CanvasLayer.new()
	veil.layer = Balance.TUNE_LAYER
	var noise: ColorRect = ColorRect.new()
	noise.set_anchors_preset(Control.PRESET_FULL_RECT)
	noise.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = preload("res://assets/shaders/tune_static.gdshader")
	noise.material = material
	veil.add_child(noise)
	get_tree().root.add_child.call_deferred(veil)
	tree_exiting.connect(veil.queue_free)
	return veil


func _drop_static(veil: CanvasLayer) -> void:
	var noise: ColorRect = veil.get_child(0)
	var fade: Tween = veil.create_tween()
	fade.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	fade.tween_property(noise, "modulate:a", 0.0, Balance.TUNE_FADE_SEC)
	fade.tween_callback(veil.queue_free)


func _park_player() -> void:
	_player.position = size / 2.0
	_player.set_physics_process(false)


func _on_landing() -> void:
	if TiltView.active != null:
		TiltView.active.drop_hero()
	_spawn_flash()


func _start_run(from_tape: bool) -> void:
	var center: Vector2 = size / 2.0
	_player.position = center
	_player.set_physics_process(false)
	var animator: FrameAnimatorComponent = _player.get_node_or_null("FrameAnimator")
	if animator != null:
		animator.row = 2
		animator.active = false
	var props: RoomProps = ArtStyle.room_props()
	if props != null:
		props.set_console_state(&"loading")
	ArtStyle.play_power_on()
	await get_tree().create_timer(Balance.TV_POWER_FLASH_AT).timeout
	if not from_tape:
		_spawn_flash()
	await get_tree().create_timer(Balance.TV_POWER_ON_SEC - Balance.TV_POWER_FLASH_AT).timeout
	if props != null:
		props.set_console_state(&"idle")
	await get_tree().create_timer(Balance.RUN_START_SEC - Balance.TV_POWER_ON_SEC).timeout
	_player.set_physics_process(true)


func _spawn_flash() -> void:
	var at: Vector2 = _player.global_position
	HitFx.crit_ring(get_tree(), at, Color.WHITE)
	HitFx.burst(get_tree(), at, Color.WHITE, 20, 140.0, 3.0, 0.6, true, true)
	ArtStyle.pulse_aberration(Balance.HD_ABERRATION_HIT)
	var sprite: Sprite2D = _player.get_node_or_null("Sprite2D")
	if sprite != null:
		sprite.self_modulate = Color(Balance.RUN_FLASH_WHITE, Balance.RUN_FLASH_WHITE, Balance.RUN_FLASH_WHITE, 1.0)
		var tw: Tween = sprite.create_tween()
		tw.tween_property(sprite, "self_modulate", Color.WHITE, Balance.RUN_FLASH_SEC)


## Босс убит: внизу арены открываются ворота на кладбище.
func _open_gate() -> void:
	get_tree().paused = false
	var gate: Node2D = Node2D.new()
	gate.set_script(preload("res://scripts/levels/win_gate.gd"))
	gate.position = Vector2(size.x * 0.5, size.y)
	add_child(gate)
	HitFx.popup(get_tree(), _player.global_position + Vector2(0.0, -20.0), FlavorText.random_win(), Color(0.968627, 1.0, 0.0), 18.0, 2.5)
	HitFx.popup(get_tree(), _player.global_position + Vector2(0.0, 8.0), "ВАЛИ В ВОРОТА ВНИЗУ", Color(0.2235, 1.0, 0.0784), 14.0, 3.0)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"toggle_fullscreen"):
		var is_full: bool = DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if is_full else DisplayServer.WINDOW_MODE_FULLSCREEN)
