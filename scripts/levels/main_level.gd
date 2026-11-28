extends ColorRect
## Корень уровня. Сбрасывает состояние забега, задаёт размер арены, ставит игрока в центр.

const ENTER_SEC: float = 0.8

@onready var _player: Node2D = $Player
@onready var _wave_manager: WaveManager = $WaveManager


func _enter_tree() -> void:
	# До _ready() детей: игрок и HUD сразу видят свежее состояние (и сброшенные перки).
	GameState.reset_run()


func _ready() -> void:
	size = Vector2(Balance.ARENA_SIZE, Balance.ARENA_SIZE)
	_enter_from_top()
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
		add_child(ArenaProps.new())
	ArtStyle.prewarm_wave(1, _kinds_ahead(1))
	EventBus.wave_started.connect(_prewarm_for_wave)
	EventBus.run_won.connect(_open_gate)
	if not GameState.weapons.is_empty():
		# у персонажа своё стартовое оружие: выдаём его и запускаем 1-ю волну без выбора
		EventBus.weapons_changed.emit()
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


## Герой приходит сверху арены (с кладбища) и идёт к центру; пока идёт, управление заблокировано.
func _enter_from_top() -> void:
	var center: Vector2 = size / 2.0
	_player.position = Vector2(center.x, 6.0)
	var animator: FrameAnimatorComponent = _player.get_node_or_null("FrameAnimator") as FrameAnimatorComponent
	_player.set_physics_process(false)
	if animator != null:
		animator.row = 2
		animator.active = true
	var tween: Tween = create_tween()
	tween.tween_property(_player, "position", center, ENTER_SEC)
	await tween.finished
	_player.set_physics_process(true)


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
