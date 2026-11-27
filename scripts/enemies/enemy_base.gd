class_name EnemyBase
extends CharacterBody2D
## Базовый враг: идёт к игроку, наносит урон при контакте (через Hitbox).
## Создаётся через PoolManager; после add_child() нужно вызвать setup().

const BASE_RADIUS: float = 6.0
const PUDDLE_SCENE: PackedScene = preload("res://scenes/hazards/poop_puddle.tscn")
const PIXEL_HFRAMES: int = 4
const HD_DECALS: String = "res://assets/sprites/ground_decals.png"
const SPLAT: Texture2D = preload("res://assets/sprites/fx_splat.png")
static var _textures: Dictionary[StringName, Texture2D] = {}

@export var enemy_id: StringName = &"squid_gopnik"

@onready var _sprite: Sprite2D = $Sprite2D
@onready var _health: HealthComponent = $HealthComponent
@onready var _hurtbox: HurtboxComponent = $Hurtbox
@onready var _flash: HitFlashComponent = $HitFlash
@onready var _hitbox: HitboxComponent = $Hitbox
@onready var _anim: FrameAnimatorComponent = $FrameAnimator
var _hd_rows: Dictionary = {}   # детальный стиль: ряды листа {имя: [ряд, кадров]}

var _sep_radius: float = 6.0   # радиус мягкого расталкивания (по ширине спрайта)
var _squash_tween: Tween = null
var _target: Node2D = null
var _speed: float = 0.0
var _dead: bool = false
var _shapes_ready: bool = false
var _knockback: Vector2 = Vector2.ZERO
var _brain: BossBrain = null
var _neutral: bool = false
var _burn_dps: float = 0.0
var _burn_left: float = 0.0
var _burn_tick: float = 0.0
var _slow_factor: float = 1.0
var _slow_left: float = 0.0

# Управление движением для «мозгов» боссов.
var speed_mult: float = 1.0
var extra_velocity: Vector2 = Vector2.ZERO
var forced_velocity: Vector2 = Vector2.ZERO
var forced_sec: float = 0.0


func _ready() -> void:
	_hurtbox.hurt.connect(_on_hurt)
	_health.died.connect(_on_died)
	_hitbox.landed.connect(func() -> void: play_hd(&"attack"))
	_health.health_changed.connect(func(current: float, maximum: float) -> void: _flash.set_outline_by_health(current / maxf(maximum, 1.0)))


## Текущее и максимальное здоровье (для полоски элиты/босса в HUD).
func health_pair() -> Vector2:
	return Vector2(_health.current_health, _health.max_health)


func is_alive() -> bool:
	return not _dead


## Инициализировать (или заново инициализировать при выдаче из пула).
func setup(target: Node2D, spawn_position: Vector2, id: StringName = &"squid_gopnik", hp_mult: float = 1.0) -> void:
	enemy_id = id
	var stats: Dictionary = Balance.ENEMIES[enemy_id]
	_neutral = stats.get("neutral", false)
	if _neutral:
		remove_from_group(&"enemies")
		add_to_group(&"neutrals")
	else:
		remove_from_group(&"neutrals")
		add_to_group(&"enemies")
	if _squash_tween != null:   # враг из пула: недоигранное сплющивание вернуло бы старый размер (гигантизм оставался)
		_squash_tween.kill()
		_squash_tween = null
	_sprite.scale = Vector2.ONE
	_hitbox.set_deferred(&"monitoring", stats.get("contact", true))
	var tex_id: StringName = StringName("trash_bin_%d" % randi_range(0, Balance.BIN_VARIANTS - 1)) if enemy_id == &"trash_bin" else enemy_id  # разная начинка баков
	var tex_path: String = "res://assets/sprites/enemy_%s.png" % tex_id
	if enemy_id == &"trash_bin" and ArtStyle.has_hd("res://assets/sprites/enemy_trash_bin.png"):
		tex_path = "res://assets/sprites/enemy_trash_bin.png"   # детальный стиль: бак один, без вариантов начинки
	var hd: Dictionary = ArtStyle.info(tex_path)   # реалистичный стиль: свой лист кадров, своя сетка и масштаб
	var tex_scale: float = 1.0
	_sprite.frame = 0   # враг из пула мог стоять на кадре, которого нет в новом листе
	if hd.is_empty():
		_sprite.texture = _texture_for(tex_id)
		_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_sprite.hframes = PIXEL_HFRAMES
		_sprite.vframes = int(stats.get("anim_rows", 1))   # у боссов лист: ряд на каждое состояние (ходьба, замахи, ярость)
		_anim.fps = FrameAnimatorComponent.PIXEL_FPS
	else:
		tex_scale = ArtStyle.apply(_sprite, tex_path)
		_anim.fps = float(hd.get("fps", 12))
	_anim.reset()
	_hd_rows = hd.get("rows", {})
	if _hd_rows.has("walk"):
		_anim.row_frames = int(_hd_rows["walk"][1])
	var mod_size: float = WaveRules.mod_f("enemy_size", 1.0) if not _neutral and not stats.has("anim_rows") else 1.0   # боссов не трогаем
	var vis: float = mod_size * (Balance.ENEMY_VISUAL_SCALE if not stats.has("anim_rows") else Balance.BOSS_VISUAL_SCALE)
	_sprite.scale = Vector2.ONE * vis * tex_scale
	_base_scale = _sprite.scale
	var frame_w: float = _sprite.texture.get_width() / float(_sprite.hframes) * vis if _sprite.texture != null else 0.0
	var shadow: Node2D = get_node_or_null(^"HdShadow") as Node2D
	if shadow != null:
		shadow.visible = false
	if not hd.is_empty():
		frame_w = float(hd.get("body_w", 16.0)) * vis   # у детального листа поля вокруг фигуры: ширину тела берём из описания
		ArtStyle.shadow(self, frame_w, float(hd.get("foot", 8.0)) * vis, float(hd.get("cx", 0.0)) * vis)
	_apply_size(float(stats.get("radius", BASE_RADIUS)) * mod_size, maxf(float(stats.get("radius", BASE_RADIUS)) * mod_size, frame_w * Balance.ENEMY_BODY_FILL), frame_w)
	_revived = false
	modulate = Color.WHITE
	if stats.has("anim_rows") and ArtStyle.is_hd():   # элита и боссы светятся тревожным красным: видно, кто опасен
		ArtStyle.add_halo(_sprite, Color(1.0, 0.1, 0.15), 70.0)
	if not _neutral:
		_pop_in()
	_bounce_t = randf() * TAU
	# летающие проходят сквозь наземных (и наоборот): тело на своём слое, сталкивается только со стеной
	collision_layer = Balance.FLYER_BODY_LAYER if stats.get("flying", false) else Balance.GROUND_BODY_LAYER
	collision_mask = Balance.FLYER_BODY_MASK if stats.get("flying", false) else Balance.GROUND_BODY_MASK
	_speed = stats["speed"] * WaveRules.speed_mult(GameState.wave) * Balance.ENEMY_SPEED_GLOBAL
	speed_mult = 1.0
	_burn_left = 0.0
	_slow_left = 0.0
	extra_velocity = Vector2.ZERO
	forced_sec = 0.0
	_health.setup(stats["hp"] * hp_mult)
	_hitbox.damage = stats["damage"] * WaveRules.damage_mult(GameState.wave)
	_hitbox.source_id = id
	_target = target
	if _brain != null:
		_brain.queue_free()
		_brain = null
	if stats.has("brain"):
		_brain = (load(stats["brain"]) as GDScript).new() as BossBrain
		add_child(_brain)
		_brain.setup(self, target)
	_dead = false
	_knockback = Vector2.ZERO
	global_position = spawn_position
	reset_physics_interpolation()


func _physics_process(delta: float) -> void:
	if _dead or not is_instance_valid(_target):
		return
	if _brain != null:
		_brain.physics_tick(delta)
	_tick_status(delta)
	if _dead:
		return
	if forced_sec > 0.0:
		forced_sec -= delta
		velocity = forced_velocity
	else:
		velocity = global_position.direction_to(_target.global_position) * _speed * speed_mult * (_slow_factor if _slow_left > 0.0 else 1.0) + extra_velocity
	_knockback = _knockback.move_toward(Vector2.ZERO, Balance.KNOCKBACK_DECAY * delta)
	velocity += _knockback + _separation()
	if velocity.x != 0.0:
		_sprite.flip_h = velocity.x < 0.0
	move_and_slide()
	_keep_distance_from_target()
	if WaveRules.mod_fx("bounce", false):   # дискотека: враги подпрыгивают в такт
		_bounce_t += delta * 9.0
		_sprite.position.y = -absf(sin(_bounce_t)) * 4.0
	elif _sprite.position.y != 0.0:
		_sprite.position.y = 0.0


## Мягкое расталкивание врагов между собой (как в Brotato): твёрдых столкновений нет - толпа не встаёт пробкой,
## но и не сливается в кашу: налезшие соседи плавно разъезжаются. Соседи ищутся по сетке (220 врагов - дёшево).
static var _sep_grid: Dictionary = {}
static var _sep_frame: int = -1


static func _sep_cell(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / Balance.SEPARATION_CELL), floori(p.y / Balance.SEPARATION_CELL))


func _separation() -> Vector2:
	var frame: int = Engine.get_physics_frames()
	if frame != _sep_frame:   # первый враг в кадре строит сетку
		_sep_frame = frame
		_sep_grid.clear()
		for node: Node in get_tree().get_nodes_in_group(&"enemies"):
			var e: EnemyBase = node as EnemyBase
			if e != null and not e._dead:
				var c: Vector2i = _sep_cell(e.global_position)
				if not _sep_grid.has(c):
					_sep_grid[c] = []
				(_sep_grid[c] as Array).append(e)
	var push: Vector2 = Vector2.ZERO
	var me: Vector2i = _sep_cell(global_position)
	for dx: int in range(-1, 2):
		for dy: int in range(-1, 2):
			for other: EnemyBase in _sep_grid.get(me + Vector2i(dx, dy), []):
				if other == self:
					continue
				var off: Vector2 = global_position - other.global_position
				var reach: float = _sep_radius + other._sep_radius
				var d2: float = off.length_squared()
				if d2 < reach * reach:
					var d: float = sqrt(d2)
					var away: Vector2 = off / d if d > 0.01 else Vector2.from_angle(randf() * TAU)
					push += away * (1.0 - d / reach)
	return push * Balance.SEPARATION_SPEED


## Мягкое расталкивание: враг не заходит внутрь игрока, а отъезжает — через толпу можно проломиться.
func _keep_distance_from_target() -> void:
	if _speed <= 0.0:
		return
	var offset: Vector2 = global_position - _target.global_position
	var distance: float = offset.length()
	if distance < Balance.ENEMY_PLAYER_MIN_DISTANCE and distance > 0.001:
		global_position += offset / distance * (Balance.ENEMY_PLAYER_MIN_DISTANCE - distance)


## Убрать врага без смерти (конец волны): без дропа, без счёта убийств.
func vanish() -> void:
	if _dead:
		return
	_dead = true
	HitFx.burst(get_tree(), global_position, Color(0.2235, 1.0, 0.0784), 6, 60.0)
	PoolManager.release(self)


## Мерзость из бака: от удара летят объедки, слизь и мухи, бак трясётся; при разбитии — взрыв помоев.
func _bin_hit_fx(final: bool) -> void:
	var tree: SceneTree = get_tree()
	var at: Vector2 = global_position + Vector2(0.0, -4.0)
	var junk: Array[Color] = [Color(0.2235, 1.0, 0.0784), Color(0.58, 0.34, 0.12), Color(1.0, 1.0, 1.0),
			Color(0.968627, 1.0, 0.0), Color(0.0, 0.3, 1.0), Color(1.0, 0.0627, 0.9412), Color(1.0, 0.0, 0.2)]
	var pieces: int = 3 if not final else 6
	for i: int in pieces:
		HitFx.burst(tree, at, junk[randi() % junk.size()], 4 if not final else 8, 90.0 if not final else 150.0, 3.0, 0.7, true)
	HitFx.burst(tree, at, Color(0.0, 0.0, 0.0), 3, 60.0, 2.0, 1.0, true)  # мухи
	if not final:
		var tween: Tween = create_tween()
		_sprite.position = Vector2(randf_range(-2.0, 2.0), 0.0)
		tween.tween_property(_sprite, "position", Vector2.ZERO, 0.12)


## Поджечь: урон в секунду на несколько секунд (повторный поджог обновляет таймер).
func ignite(dps: float, sec: float) -> void:
	_burn_dps = maxf(_burn_dps if _burn_left > 0.0 else 0.0, dps)
	_burn_left = maxf(_burn_left, sec)


## Замедлить: множитель скорости на несколько секунд.
func slow(factor: float, sec: float) -> void:
	_slow_factor = factor
	_slow_left = maxf(_slow_left, sec)


func _tick_status(delta: float) -> void:
	if _slow_left > 0.0:
		_slow_left -= delta
	if _burn_left <= 0.0:
		return
	_burn_left -= delta
	_burn_tick -= delta
	if _burn_tick <= 0.0:
		_burn_tick = 0.25
		HitFx.burst(get_tree(), global_position + Vector2(0.0, -4.0), Color(1.0, 0.45, 0.0), 3, 30.0, 2.0, 0.4, true)
		HitFx.burst(get_tree(), global_position + Vector2(0.0, -6.0), Color(1.0, 0.9, 0.2), 2, 24.0, 2.0, 0.35, true)
		_health.take_damage(_burn_dps * 0.25)


## Лечение долей от максимума (знахарка, обжора).
func heal_percent(fraction: float) -> void:
	if _dead:
		return
	_health.heal(_health.max_health * fraction)
	_flash.flash(Color(0.2235, 1.0, 0.0784))


## Обжора растёт: спрайт крупнее (до предела), здоровья чуть добавляется.
func grow(step: float) -> void:
	_base_scale = Vector2.ONE * minf(_base_scale.x + step, Balance.GLUTTON_MAX_SCALE * Balance.ENEMY_VISUAL_SCALE)
	_sprite.scale = _base_scale


## Яйцо лопается: враг исчезает без дропа и убийства, на его месте вылупляется другой.
func hatch_into(id: StringName) -> void:
	if _dead:
		return
	_dead = true
	HitFx.burst(get_tree(), global_position, Color(0.968627, 1.0, 0.0), 10, 80.0, 3.0, 0.5)
	spawn_enemy.call_deferred(get_parent(), _target, id, global_position, WaveRules.hp_mult(GameState.wave))
	PoolManager.release(self)


## Создать врага вне очереди спавна (вылупление, дети мамки).
static func spawn_enemy(parent: Node, target: Node2D, id: StringName, at: Vector2, hp_mult: float) -> EnemyBase:
	if not is_instance_valid(parent) or not is_instance_valid(target):
		return null
	var enemy: EnemyBase = PoolManager.acquire(load("res://scenes/enemies/enemy_base.tscn") as PackedScene) as EnemyBase
	parent.add_child(enemy)
	enemy.setup(target, at, id, hp_mult)
	return enemy


## Ряд анимации (состояние босса); restart — начать ряд с первого кадра.
func set_anim_row(row: int, restart: bool = true) -> void:
	if _anim.row == row and not restart:
		return
	_anim.row = row
	if not _hd_rows.is_empty():   # детальный стиль: у каждого ряда своя длина
		_anim.row_frames = 0
		for pair: Variant in _hd_rows.values():
			if int(pair[0]) == row:
				_anim.row_frames = int(pair[1])
	if restart:
		_anim.restart()


## Детальный стиль: разовый ряд анимации (attack, hurt), если он нарисован у этого врага.
func play_hd(row_name: StringName) -> void:
	if _dead or not _hd_rows.has(row_name):
		return
	_anim.play_once(int(_hd_rows[row_name][0]), int(_hd_rows[row_name][1]))


func flash(color: Color) -> void:
	_flash.flash(color)


func health_fraction() -> float:
	return _health.current_health / maxf(_health.max_health, 1.0)


static func _texture_for(id: StringName) -> Texture2D:
	if not _textures.has(id):
		_textures[id] = load("res://assets/sprites/enemy_%s.png" % id) as Texture2D
	return _textures[id]


## Размер тела/хитбоксов под тип врага (общие ресурсы форм копируем один раз на экземпляр).
## radius - урон и попадания (как в балансе); body - тело для толкотни (по ширине спрайта, чтобы не налезали);
## frame_w - ширина видимого спрайта: по нему врага можно задеть (не промахиваешься по краю тушки).
func _apply_size(radius: float, body_radius: float = -1.0, frame_w: float = 0.0) -> void:
	var body: CollisionShape2D = $CollisionShape2D
	var hurt_shape: CollisionShape2D = $Hurtbox/CollisionShape2D
	var hit_shape: CollisionShape2D = $Hitbox/CollisionShape2D
	if not _shapes_ready:
		body.shape = body.shape.duplicate()
		hurt_shape.shape = hurt_shape.shape.duplicate()
		hit_shape.shape = hit_shape.shape.duplicate()
		_shapes_ready = true
	var k: float = radius / BASE_RADIUS
	_sep_radius = body_radius if body_radius > 0.0 else radius
	(body.shape as CircleShape2D).radius = radius   # твёрдое тело маленькое (стены); друг от друга - мягкое расталкивание по _sep_radius
	(hurt_shape.shape as RectangleShape2D).size = Vector2.ONE * maxf(14.0 * k, frame_w * 0.6)
	(hit_shape.shape as RectangleShape2D).size = Vector2(12.0, 12.0) * k


## Удар оружием игрока: урон и (опционально) своя скорость отбрасывания.
func hit_by_weapon(damage: float, push: Vector2 = Vector2.ZERO, source: StringName = &"") -> void:
	if _dead:
		return
	if source != &"":
		GameState.hit_source = source
	if _hurtbox.receive_hit(damage) and push != Vector2.ZERO:
		_knockback = push


## Жара (погода волны): отъедает долю макс. ХП, но не добивает. Без цифр - иначе каша.
func weather_damage(fraction: float) -> void:
	if _dead or _neutral:
		return
	var take: float = minf(_health.max_health * fraction, _health.current_health - 1.0)
	if take > 0.0:
		_health.take_damage(take)
		_flash.flash(Color(1.0, 0.55, 0.1))


## Толчок без урона (вонь портков).
func shove(push: Vector2) -> void:
	if not _dead and not _neutral:
		_knockback = push


func _on_hurt(damage: float) -> void:
	if _dead:
		return
	if _brain != null:
		damage = _brain.filter_damage(damage)
		if damage <= 0.0:
			return
	_flash.flash(Color.WHITE)
	play_hd(&"hurt")
	_squash(Vector2(1.45, 0.7))   # сильнее сплющивает - видно, что попал
	var crit: bool = GameState.is_crit_damage(damage)
	if _neutral:
		_bin_hit_fx(false)
	if is_instance_valid(_target) and not _neutral:
		_knockback = _target.global_position.direction_to(global_position) * Balance.ENEMY_KNOCKBACK_SPEED
	if not _neutral:
		var hit_dir: Vector2 = _knockback.normalized() if _knockback != Vector2.ZERO else Vector2.RIGHT
		HitFx.impact(get_tree(), global_position - hit_dir * 4.0, hit_dir, crit)
		HitFx.burst(get_tree(), global_position, Color(1.0, 0.0, 0.2), 7 if crit else 5, 90.0 if crit else 70.0, 2.5)
		_item_hit_effects()
		EventBus.enemy_hurt.emit(crit)
		if crit:
			HitFx.hitstop(get_tree(), Balance.HITSTOP_CRIT_SEC)
	# цифры урона: по настройке (0 - нет, 1 - только криты, 2 - все); криты обычного размера - иначе врагов не видно
	if Settings.damage_numbers >= 1 and GameState.is_crit_damage(damage):
		HitFx.popup(get_tree(), global_position + Vector2(0.0, -14.0), str(int(damage)) + "!", Color(1.0, 0.85, 0.0), 14.0, 0.5)
	elif Settings.damage_numbers >= 2:
		HitFx.popup(get_tree(), global_position + Vector2(0.0, -10.0), str(int(damage)), Color.WHITE)
	if not _neutral:
		GameState.record_damage(minf(damage, _health.current_health))
	_health.take_damage(damage)


## Эффекты предметов на попадание: поджог (зажигалка) и сильный отброс (лом).
func _item_hit_effects() -> void:
	if GameState.ink_percent > 0.0 and randf() * 100.0 < GameState.ink_percent:   # кальмар: чернила
		slow(0.5, 1.5)
	if GameState.steal_percent > 0.0 and randf() * 100.0 < GameState.steal_percent:   # крыс: ворюга
		GameState.hit_coin()
	if GameState.burn_percent > 0.0 and randf() * 100.0 < GameState.burn_percent:
		ignite(Balance.ITEM_BURN_DPS, Balance.ITEM_BURN_SEC)
	if GameState.bash_percent > 0.0 and randf() * 100.0 < GameState.bash_percent and is_instance_valid(_target):
		_knockback = _target.global_position.direction_to(global_position) * Balance.ITEM_BASH_PUSH


var _revived: bool = false
var _base_scale: Vector2 = Vector2.ONE


## Появление: враг вырастает из точки с отскоком и коротко белеет, а не включается сразу.
func _pop_in() -> void:
	if _squash_tween != null:
		_squash_tween.kill()
	_sprite.scale = _base_scale * 0.25
	_flash.flash(Color.WHITE)
	_squash_tween = create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_squash_tween.tween_property(_sprite, "scale", _base_scale, Balance.SPAWN_POP_SEC)


## Сплющивание при ударе: читается, что попал (возврат за 0.12 с).
func _squash(amount: Vector2) -> void:
	if _squash_tween != null:
		_squash_tween.kill()
	_sprite.scale = _base_scale * amount
	_squash_tween = create_tween()
	_squash_tween.tween_property(_sprite, "scale", _base_scale, 0.12)


## Пятно на полу после смерти (кровь/кишки/говно/слизь), медленно тает; не больше Balance.SPLAT_MAX.
func _leave_splat() -> void:
	var tree: SceneTree = get_tree()
	var ground: Node = tree.current_scene.get_node_or_null(^"Ground")
	if ground == null:
		return
	var splats: Array[Node] = tree.get_nodes_in_group(&"splats")
	if splats.size() >= Balance.SPLAT_KEEP_MAX:
		splats[0].queue_free()
	var splat: Sprite2D = Sprite2D.new()
	var hd_decals: Dictionary = ArtStyle.info(HD_DECALS)
	splat.add_to_group(&"splats")
	ground.add_child(splat)
	if hd_decals.is_empty():
		splat.texture = SPLAT
		splat.hframes = 4
		splat.frame = randi() % 4
		splat.flip_h = randf() < 0.5
		splat.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		splat.scale = _base_scale
	else:   # детальный стиль: лужа крови из листа декалей (первые ячейки - кровь)
		var k: float = ArtStyle.apply(splat, HD_DECALS)
		var roll: float = randf()   # смерть оставляет кровь, чаще всего; иногда блевотину, а то и кучку
		splat.frame = randi() % int(hd_decals.get("blood", 1)) if roll < 0.68 else (int(hd_decals["blood"]) + randi() % 2 if roll < 0.86 else int(hd_decals["blood"]) + 2 + randi() % 3)
		splat.rotation = randf() * TAU
		splat.global_scale = Vector2.ONE * k * Balance.HD_SPLAT_SCALE
	splat.global_position = global_position + Vector2(0.0, 4.0)
	var tw: Tween = splat.create_tween()
	tw.tween_interval(Balance.SPLAT_FADE_SEC * 0.6)
	tw.tween_property(splat, "modulate:a", Balance.SPLAT_KEEP_ALPHA, Balance.SPLAT_FADE_SEC * 0.4)   # блёклый след остаётся: арена пачкается за забег
var _bounce_t: float = 0.0


## Эффект модификатора волны при смерти врага: лужа, взрыв, «зомби» встаёт, джекпот.
func _mod_death_effect() -> void:
	var stats: Dictionary = Balance.ENEMIES[enemy_id]
	if stats.has("anim_rows"):
		return   # элиты и боссы - без фокусов
	var tree: SceneTree = get_tree()
	var at: Vector2 = global_position
	match WaveRules.mod_fx("on_death", &""):
		&"puddle":
			if randf() < Balance.DEATH_PUDDLE_CHANCE:
				var puddle: TimedHazard = PUDDLE_SCENE.instantiate() as TimedHazard
				tree.current_scene.add_child.call_deferred(puddle)
				puddle.ready.connect(func() -> void:
					puddle.source_id = enemy_id
					puddle.setup(at, 14.0, Balance.DEATH_PUDDLE_DAMAGE * WaveRules.hazard_mult(GameState.wave), 3.0), CONNECT_ONE_SHOT)
		&"explode":
			HitFx.burst(tree, at, Color(1.0, 0.6, 0.0), 16, 90.0, 3.0, 0.4, true)
			HitFx.burst(tree, at, Color(1.0, 1.0, 0.3), 8, 50.0, 4.0, 0.3, true)
			var player: Node2D = tree.get_first_node_in_group(&"player") as Node2D
			if player != null and player.global_position.distance_to(at) < Balance.EXPLODE_ON_DEATH_RADIUS:
				var hb: HurtboxComponent = player.get_node_or_null(^"Hurtbox") as HurtboxComponent
				if hb != null and hb.receive_hit(Balance.EXPLODE_ON_DEATH_DAMAGE * WaveRules.hazard_mult(GameState.wave)):
					GameState.last_damage_source = enemy_id
			for node: Node in tree.get_nodes_in_group(&"enemies"):
				var other: EnemyBase = node as EnemyBase
				if other != null and other != self and other.global_position.distance_to(at) < Balance.EXPLODE_ON_DEATH_RADIUS:
					other.hit_by_weapon.call_deferred(20.0, at.direction_to(other.global_position) * 200.0)
		&"revive":
			if not _revived and randf() < Balance.REVIVE_CHANCE:
				var parent: Node = get_parent()
				var id: StringName = enemy_id
				var target: Node2D = _target
				HitFx.chatter(tree, at + Vector2(0.0, -10.0), "ВСТАЁТ!", Color(0.6, 1.0, 0.3), 12.0, 0.8)
				tree.create_timer(1.0, false).timeout.connect(func() -> void:
					if is_instance_valid(parent) and is_instance_valid(target) and GameState.wave_mod == &"zombies":
						var zombie: EnemyBase = EnemyBase.spawn_enemy(parent, target, id, at, WaveRules.hp_mult(GameState.wave) * 0.6)
						if zombie != null:
							zombie._revived = true
							zombie.modulate = Color(0.6, 1.0, 0.5))
		&"jackpot":
			if randf() < Balance.JACKPOT_CHANCE:
				HitFx.popup(tree, at + Vector2(0.0, -14.0), "ДЖЕКПОТ!", Color(1.0, 0.9, 0.0), 22.0, 1.2, true)
				for i: int in Balance.JACKPOT_DROPS:
					EventBus.xp_drop_requested.emit(at + Vector2.from_angle(randf() * TAU) * randf_range(4.0, 26.0), 3)


func _on_died() -> void:
	if _dead:
		return
	_dead = true
	if _neutral:
		_bin_hit_fx(true)
	else:
		HitFx.burst(get_tree(), global_position, Color(1.0, 0.0625, 0.9412), 12, 120.0, 3.0, 0.45)
		HitFx.burst(get_tree(), global_position, Color(0.2235, 1.0, 0.0784), 6, 90.0, 2.0, 0.45)
		HitFx.burst(get_tree(), global_position, Color(0.55, 0.0, 0.05), 4, 70.0, 4.0, 0.7, true)   # ошмётки
		HitFx.impact(get_tree(), global_position, Vector2.from_angle(randf() * TAU), true, Color(1.0, 0.3, 0.8))
		if Balance.ENEMIES[enemy_id].has("anim_rows"):   # элита или босс
			HitFx.hitstop(get_tree(), Balance.HITSTOP_BIG_KILL_SEC)
	if _revived:   # ачивка «ЗОМБИ-ОХОТНИК»
		Profile.stat_add(&"zombie_kills", 1)
		if Profile.stat(&"zombie_kills") >= 100:
			Achievements.unlock(&"zombie_100")
	if not _neutral:
		_mod_death_effect()
	if not _neutral:
		_leave_splat()
		if Balance.ENEMIES[enemy_id].has("anim_rows"):
			EventBus.shake_requested.emit(Balance.SHAKE_BOSS_SLAM * 1.5)
	if _hd_rows.has("death"):   # детальный стиль: тело доигрывает смерть и тает
		HdCorpse.spawn(get_parent(), _sprite, global_position, int(_hd_rows["death"][0]), int(_hd_rows["death"][1]), _anim.fps, _knockback)
	EventBus.enemy_died.emit(enemy_id, global_position)
	if _brain != null:
		_brain.on_death()
	PoolManager.release(self)
