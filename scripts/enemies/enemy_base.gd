class_name EnemyBase
extends CharacterBody2D
## Базовый враг: идёт к игроку, наносит урон при контакте (через Hitbox).
## Создаётся через PoolManager; после add_child() нужно вызвать setup().

const BASE_RADIUS: float = 6.0
const PUDDLE_SCENE: PackedScene = preload("res://scenes/hazards/poop_puddle.tscn")
const FIRE_FX: GDScript = preload("res://scripts/effects/fire_fx.gd")
const PIXEL_HFRAMES: int = 4
const HD_DECALS: String = "res://assets/sprites/ground_decals.png"
const SPLAT: Texture2D = preload("res://assets/sprites/fx_splat.png")
static var _textures: Dictionary[StringName, Texture2D] = {}

signal cued(cue_name: StringName)
signal fell(push: Vector2)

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
var _target_body: CharacterBody2D = null
var _speed: float = 0.0
var _dead: bool = false
var _shapes_ready: bool = false
var _push: Vector2 = Vector2.ZERO
var _sep_turn: int = randi() % Balance.SEPARATION_EVERY
var _knockback: Vector2 = Vector2.ZERO
var _brain: BossBrain = null
var _neutral: bool = false
var _burn_dps: float = 0.0
var _burn_left: float = 0.0
var _burn_tick: float = 0.0
var _slow_factor: float = 1.0
var _slow_left: float = 0.0
var _mass: float = 1.0               # вес: тяжёлый меньше отлетает и дольше держит удар
var _last_impact: StringName = &"bullet"   # чем убили/ударили: пуля, дуга, огонь, молния...
var _pending_frame: int = 0
var _pending_push: Vector2 = Vector2.ZERO   # отброс добивающего удара: труп должен успеть его получить
var _number: DamageNumber = null
var _death_force: float = 1.0          # сила добивающего оружия (мосинка/взрыв ~1.8, швабра ~1.15)
var _fire: Node2D = null             # огонь над горящим врагом
static var _gore_colors: Dictionary = {}

# Управление движением для «мозгов» боссов.
var speed_mult: float = 1.0
var bare: bool = false
var extra_velocity: Vector2 = Vector2.ZERO
var forced_velocity: Vector2 = Vector2.ZERO
var forced_sec: float = 0.0
var _flank_sign: float = 1.0
var _flank_phase: float = 0.0
var _can_lunge: bool = false
var _lunge_cd: float = 0.0
var _lunge_windup: float = 0.0
var _lunge_dir: Vector2 = Vector2.ZERO
var _lunge_origin: Vector2 = Vector2.ZERO
var _lunge_dashing: bool = false
var _lunge_hit: bool = false
var _lunge_token: bool = false


func _ready() -> void:
	_hurtbox.hurt.connect(_on_hurt)
	_health.died.connect(_on_died)
	_hitbox.landed.connect(func() -> void:
		if _lunge_dashing:
			_lunge_hit = true
		play_hd(&"attack"))
	_health.health_changed.connect(func(current: float, maximum: float) -> void: _flash.set_outline_by_health(current / maxf(maximum, 1.0)))


## Насколько тяжёлый удар даёт оружие: для стоп-кадра, отброса и звука.
func _impact_force(source: StringName) -> float:
	return float(Balance.IMPACT_FORCE.get(source, 1.0))


## Вид импакта по оружию: пуля не должна выглядеть как сюрикен, а швабра - как выстрел.
func _impact_kind(source: StringName) -> StringName:
	match source:
		&"mosin":
			return &"bullet"
		&"pipe_gun":
			return &"pellet"
		&"crossbow", &"syringe":
			return &"pierce"
		&"laser_pointer", &"turret":
			return &"beam"
		&"slingshot", &"bottle", &"condensed_milk":
			return &"stone"
		&"mop", &"frying_pan", &"rolling_pin", &"plunger", &"shiv", &"shovel":
			return &"slash"
		&"lighter", &"spray_can", &"blowtorch":
			return &"fire"
		&"extension_cord":
			return &"electric"
		&"sock", &"rotten_cheese":
			return &"stink"
		&"slipper", &"tin_bomb", &"cart_mortar", &"ult":
			return &"explosive"
		&"pets", &"thorns":
			return &"claw"
		&"dash":
			return &"slash"
	return &"bullet"


## Вес цели: мелкая муха отлетает, грузчик и босс почти стоят.
func _compute_mass(stats: Dictionary) -> float:
	var radius: float = float(stats.get("radius", BASE_RADIUS))
	var hp: float = float(stats.get("hp", 20.0))
	return clampf(0.55 + radius / 10.0 + hp / 450.0, 0.55, 6.0)


## Текущее и максимальное здоровье (для полоски элиты/босса в HUD).
func health_pair() -> Vector2:
	return Vector2(_health.current_health, _health.max_health)


func is_alive() -> bool:
	return not _dead


## Инициализировать (или заново инициализировать при выдаче из пула).
func setup(target: Node2D, spawn_position: Vector2, id: StringName = &"squid_gopnik", hp_mult: float = 1.0) -> void:
	enemy_id = id
	var stats: Dictionary = Balance.ENEMIES[enemy_id]
	_flash.white_gap_sec = Balance.HIT_WHITE_GAP_BIG_SEC if stats.has("anim_rows") else Balance.HIT_WHITE_GAP_SEC
	_mass = float(stats.get("mass", _compute_mass(stats)))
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
	if not stats.has("anim_rows") and not _neutral:
		_anim.fps *= 1.0 + randf_range(-Balance.ENEMY_ANIM_SPEED_JITTER, Balance.ENEMY_ANIM_SPEED_JITTER)
		_anim.randomize_phase()
	var mod_size: float = WaveRules.mod_f("enemy_size", 1.0) if not _neutral and not stats.has("anim_rows") else 1.0   # боссов не трогаем
	var vis: float = mod_size * (Balance.ENEMY_VISUAL_SCALE if not stats.has("anim_rows") else Balance.BOSS_VISUAL_SCALE)
	var size_jitter: float = 1.0 + randf_range(-Balance.ENEMY_SIZE_JITTER, Balance.ENEMY_SIZE_JITTER) if not stats.has("anim_rows") and not _neutral else 1.0
	_sprite.scale = Vector2.ONE * vis * tex_scale * size_jitter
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
	bare = false
	_number = null
	modulate = Color.WHITE
	var variant_color: Vector3 = Vector3(0.0, 1.0, 1.0)
	if ArtStyle.is_hd() and not stats.has("anim_rows") and not _neutral:
		variant_color = Balance.ENEMY_VARIANTS[0] if randf() < Balance.ENEMY_VARIANT_BASE_CHANCE else Balance.ENEMY_VARIANTS[randi_range(1, Balance.ENEMY_VARIANTS.size() - 1)]
		variant_color.x += randf_range(-Balance.ENEMY_VARIANT_JITTER_HUE, Balance.ENEMY_VARIANT_JITTER_HUE)
		variant_color.z *= 1.0 + randf_range(-Balance.ENEMY_VARIANT_JITTER_VAL, Balance.ENEMY_VARIANT_JITTER_VAL)
		variant_color = Vector3(variant_color.x * Balance.ENEMY_MUTE_HUE, variant_color.y * Balance.ENEMY_MUTE_SAT, variant_color.z)
	_sprite.set_instance_shader_parameter(&"hue_shift", variant_color.x)
	_sprite.set_instance_shader_parameter(&"sat_mul", variant_color.y)
	_sprite.set_instance_shader_parameter(&"val_mul", variant_color.z)
	if stats.has("anim_rows") and ArtStyle.is_hd():   # элита и боссы светятся тревожным красным: видно, кто опасен
		ArtStyle.add_halo(_sprite, Color(1.0, 0.1, 0.15), 70.0)
	if not _neutral:
		_pop_in()
	_bounce_t = randf() * TAU
	# летающие проходят сквозь наземных (и наоборот): тело на своём слое, сталкивается только со стеной
	collision_layer = Balance.FLYER_BODY_LAYER if stats.get("flying", false) else Balance.GROUND_BODY_LAYER
	collision_mask = Balance.FLYER_BODY_MASK if stats.get("flying", false) else Balance.GROUND_BODY_MASK
	_speed = stats["speed"] * (Balance.ELITE_SPEED_MULT if stats.has("anim_rows") else 1.0) * WaveRules.speed_mult(GameState.wave, stats.get("speed_growth_max", Balance.WAVE_SPEED_MAX_MULT)) * Balance.ENEMY_SPEED_GLOBAL
	speed_mult = 1.0
	_flank_sign = 1.0 if randf() < 0.5 else -1.0
	_flank_phase = randf() * TAU
	_can_lunge = GameState.wave >= Balance.ENEMY_LUNGE_FROM_WAVE and enemy_id in Balance.ENEMY_LUNGE and bool(stats.get("contact", true))
	_lunge_cd = randf_range(0.6, 1.8)
	_lunge_windup = 0.0
	_lunge_dir = Vector2.ZERO
	if _lunge_token:
		EnemyDirector.release_lunge()
		_lunge_token = false
	_lunge_dashing = false
	_lunge_hit = false
	_burn_left = 0.0
	_slow_left = 0.0
	extra_velocity = Vector2.ZERO
	_push = Vector2.ZERO
	forced_sec = 0.0
	_health.setup(stats["hp"] * hp_mult)
	_hitbox.damage = stats["damage"] * WaveRules.damage_mult(GameState.wave)
	_hitbox.source_id = id
	_target = target
	_target_body = null
	if target is CharacterBody2D:
		_target_body = target
	if _brain != null:
		_brain.queue_free()
		_brain = null
	if stats.has("brain"):
		_brain = (load(stats["brain"]) as GDScript).new() as BossBrain
		add_child(_brain)
		_brain.setup(self, target)
	if _brain != null:
		_can_lunge = false
	_dead = false
	_knockback = Vector2.ZERO
	_pending_push = Vector2.ZERO
	_death_force = 1.0
	_stop_fire()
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
	_tick_lunge(delta)
	if forced_sec > 0.0:
		forced_sec -= delta
		velocity = forced_velocity
		if _lunge_dashing and forced_sec <= 0.0:
			_finish_lunge()
	else:
		var aim: Vector2 = _smart_target() if _brain == null else _target.global_position
		velocity = global_position.direction_to(aim) * _speed * speed_mult * (_slow_factor if _slow_left > 0.0 else 1.0) + extra_velocity
	_knockback = _knockback.move_toward(Vector2.ZERO, Balance.KNOCKBACK_DECAY * delta)
	if (Engine.get_physics_frames() + _sep_turn) % Balance.SEPARATION_EVERY == 0:
		_push = _separation()
	velocity += _knockback + _push
	if velocity.x != 0.0:
		_sprite.flip_h = velocity.x < 0.0
	_advance(delta)
	_keep_distance_from_target()
	if WaveRules.mod_fx("bounce", false):   # дискотека: враги подпрыгивают в такт
		_bounce_t += delta * 9.0
		_sprite.position.y = -absf(sin(_bounce_t)) * 4.0
	elif _sprite.position.y != 0.0:
		_sprite.position.y = 0.0


func _target_velocity() -> Vector2:
	if _target_body != null and is_instance_valid(_target_body):
		return _target_body.velocity
	return Vector2.ZERO


## Цель не «в игрока», а на перехват и сбоку: толпа окружает, а не stack'ается в точку.
func _smart_target() -> Vector2:
	var aim: Vector2 = _target.global_position + _target_velocity() * Balance.ENEMY_LEAD_SEC
	var offset: Vector2 = aim - global_position
	var dist: float = offset.length()
	if dist > Balance.ENEMY_FLANK_DIST:
		var side: Vector2 = offset.normalized().orthogonal() * _flank_sign
		aim += side * Balance.ENEMY_FLANK_DIST * clampf(dist / 220.0, 0.25, 1.0)
	return aim


## Короткий выпад с телеграфом: рядовой враг не просто идёт, а угрожает окном атаки.
func _tick_lunge(delta: float) -> void:
	if _lunge_windup > 0.0:
		_lunge_windup -= delta
		speed_mult = 0.0
		if _lunge_windup <= 0.0:
			forced_velocity = _lunge_dir * _speed * Balance.ENEMY_LUNGE_SPEED_MULT
			forced_sec = Balance.ENEMY_LUNGE_DASH_SEC
			_lunge_dashing = true
			speed_mult = 1.0
			if _hd_rows.has("attack"):
				play_hd(&"attack")
		return
	if not _can_lunge or _brain != null:
		return
	_lunge_cd -= delta
	if forced_sec > 0.0 or _lunge_cd > 0.0:
		return
	var dist: float = global_position.distance_to(_target.global_position)
	if dist < 34.0 or dist > 110.0:
		return
	if not EnemyDirector.request_lunge():
		_lunge_cd = 0.4
		return
	_lunge_token = true
	_lunge_cd = Balance.ENEMY_LUNGE_COOLDOWN_SEC * randf_range(0.85, 1.25)
	_lunge_windup = Balance.ENEMY_LUNGE_WINDUP_SEC
	_lunge_origin = global_position
	_lunge_hit = false
	var aim_at: Vector2 = _target.global_position + _target_velocity() * Balance.ENEMY_LEAD_SEC - global_position
	_lunge_dir = aim_at.normalized() if aim_at.length_squared() > 0.01 else global_position.direction_to(_target.global_position)
	_lunge_dir = _lunge_dir.rotated(EnemyDirector.aim_turn())
	flash(Color(1.0, 0.12, 0.08))
	if _hd_rows.has("attack"):
		play_hd(&"attack")
	Telegraph.line(get_tree(), global_position, _lunge_dir, 64.0, 3.0, Balance.ENEMY_LUNGE_WINDUP_SEC, self)


func _finish_lunge() -> void:
	_lunge_dashing = false
	var side: float = 0.0
	if is_instance_valid(_target):
		var to_target: Vector2 = _target.global_position - _lunge_origin
		side = signf(_lunge_dir.cross(to_target))
	EnemyDirector.observe_lunge(side, _lunge_hit)
	if _lunge_token:
		EnemyDirector.release_lunge()
		_lunge_token = false


func _abort_lunge() -> void:
	_lunge_dashing = false
	_lunge_windup = 0.0
	if _lunge_token:
		EnemyDirector.release_lunge()
		_lunge_token = false


func _advance(delta: float) -> void:
	if _open.has_point(global_position):
		global_position += velocity * delta
		return
	move_and_slide()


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
			if not node is EnemyBase:
				continue
			var e: EnemyBase = node
			if not e._dead:
				var c: Vector2i = _sep_cell(e.global_position)
				var bucket: Array = _sep_grid.get(c, [])
				if not _sep_grid.has(c):
					_sep_grid[c] = bucket
				bucket.append(e)
	var push: Vector2 = Vector2.ZERO
	var me: Vector2i = _sep_cell(global_position)
	for dx: int in range(-1, 2):
		for dy: int in range(-1, 2):
			var key: Vector2i = me + Vector2i(dx, dy)
			if not _sep_grid.has(key):
				continue
			for other: EnemyBase in _sep_grid[key]:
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
	_abort_lunge()
	_stop_fire()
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
	_start_fire()


## Огонь над горящим врагом: живёт, пока горит; в стиле 0 эффектов его нет.
func _start_fire() -> void:
	if _fire != null or _dead or Settings.impact <= 0 or get_tree().get_nodes_in_group(&"fires").size() >= Balance.FIRE_FX_LIMIT:
		return
	_fire = FIRE_FX.new()
	_fire.add_to_group(&"fires")
	add_child(_fire)
	_fire.set(&"z_index", 3)
	_fire.position = Vector2(0.0, -5.0)
	_fire.call(&"setup", clampf(_sep_radius / 7.0, 0.8, 2.3))


func _stop_fire() -> void:
	if _fire != null:
		_fire.queue_free()
		_fire = null


## Замедлить: множитель скорости на несколько секунд.
func slow(factor: float, sec: float) -> void:
	_slow_factor = factor
	_slow_left = maxf(_slow_left, sec)


func _tick_status(delta: float) -> void:
	if _slow_left > 0.0:
		_slow_left -= delta
	if _burn_left <= 0.0:
		_stop_fire()
		return
	_burn_left -= delta
	_burn_tick -= delta
	if Settings.impact > 0 and _fire == null:
		_start_fire()
	if _burn_tick <= 0.0:
		_burn_tick = 0.25
		HitFx.burst(get_tree(), global_position + Vector2(0.0, -4.0), Color(1.0, 0.45, 0.0), 3, 30.0, 2.0, 0.4, true, true)
		HitFx.burst(get_tree(), global_position + Vector2(0.0, -6.0), Color(1.0, 0.9, 0.2), 2, 24.0, 2.0, 0.35, true, true)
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
	_stop_fire()
	HitFx.burst(get_tree(), global_position, Color(0.968627, 1.0, 0.0), 10, 80.0, 3.0, 0.5)
	fell.emit(Vector2.ZERO)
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
	if _dead:
		return
	cued.emit(row_name)
	if not _hd_rows.has(row_name):
		return
	_anim.play_once(int(_hd_rows[row_name][0]), int(_hd_rows[row_name][1]))


func cue(cue_name: StringName) -> void:
	cued.emit(cue_name)


func anim_row() -> int:
	return _anim.row


func actor_action() -> String:
	return _brain.actor_action() if _brain != null else ""


func action_seconds(fallback: float) -> float:
	return _brain.action_seconds(fallback) if _brain != null else fallback


func flash(color: Color) -> void:
	_flash.flash(color)


func health_fraction() -> float:
	return _health.current_health / maxf(_health.max_health, 1.0)


static func _texture_for(id: StringName) -> Texture2D:
	if not _textures.has(id):
		_textures[id] = load("res://assets/sprites/enemy_%s.png" % id) as Texture2D
	return _textures[id]


## Цвет ошмётков конкретного врага: средний цвет его спрайта, сдвинутый в мясо.
## Считается один раз на тип, а не на каждого убитого.
func _gore_color() -> Color:
	if _gore_colors.is_empty():   # таблица посчитана заранее (tools/paint): чтение текстуры с видеокарты на первом ударе давало рывок
		var table: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/hd/gore_colors.json")) if FileAccess.file_exists("res://assets/hd/gore_colors.json") else {}
		if table is Dictionary:
			for key: String in table:
				var c: Array = table[key]
				_gore_colors[StringName(key)] = Color(float(c[0]), float(c[1]), float(c[2]))
		_gore_colors[&"__loaded"] = Color.WHITE
	return _gore_colors.get(enemy_id, Color(0.6, 0.04, 0.06))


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
	_sep_radius = (body_radius if body_radius > 0.0 else radius) * Balance.SEPARATION_SPACING
	(body.shape as CircleShape2D).radius = radius   # твёрдое тело маленькое (стены); друг от друга - мягкое расталкивание по _sep_radius
	(hurt_shape.shape as RectangleShape2D).size = Vector2.ONE * maxf(14.0 * k, frame_w * 0.6)
	(hit_shape.shape as RectangleShape2D).size = Vector2(12.0, 12.0) * k


## Удар оружием игрока: урон и (опционально) своя скорость отбрасывания.
func hit_by_weapon(damage: float, push: Vector2 = Vector2.ZERO, source: StringName = &"") -> void:
	if _dead:
		return
	var force: float = _impact_force(source)
	var k: float = maxf(pow(_mass, -Balance.KNOCKBACK_MASS_POWER), Balance.KNOCKBACK_MASS_MIN)
	var applied: Vector2 = Vector2.ZERO
	if push != Vector2.ZERO:
		applied = push * k * force
	elif is_instance_valid(_target):
		# Выстрел не передаёт push, но мощное оружие всё равно отбрасывает цель.
		var dir: Vector2 = _target.global_position.direction_to(global_position)
		applied = dir * maxf(Balance.ENEMY_KNOCKBACK_SPEED * force / pow(_mass, Balance.KNOCKBACK_MASS_POWER), 6.0)
	_pending_push = applied
	_pending_frame = Engine.get_physics_frames()
	if source != &"":
		GameState.hit_source = source
	var landed: bool = _hurtbox.receive_hit(damage)
	if not landed:
		_pending_push = Vector2.ZERO
		return
	if not _dead:
		_knockback = applied
		_pending_push = Vector2.ZERO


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
		var k: float = maxf(pow(_mass, -Balance.KNOCKBACK_MASS_POWER), Balance.KNOCKBACK_MASS_MIN)
		_knockback = push * k


func _on_hurt(damage: float) -> void:
	if _dead:
		return
	if _brain != null:
		damage = _brain.filter_damage(damage)
		if damage <= 0.0:
			return
	_flash.burn_white()
	play_hd(&"hurt")
	_squash(Vector2(1.45, 0.7))   # сильнее сплющивает - видно, что попал
	var crit: bool = GameState.is_crit_damage(damage)
	var force: float = _impact_force(GameState.hit_source)
	_death_force = force
	var gore: Color = _gore_color()
	if _neutral:
		_bin_hit_fx(false)
	if is_instance_valid(_target) and not _neutral:
		_knockback = _target.global_position.direction_to(global_position) * maxf(Balance.ENEMY_KNOCKBACK_SPEED * force / pow(_mass, Balance.KNOCKBACK_MASS_POWER), 6.0)
	if not _neutral:
		var hit_dir: Vector2 = _knockback.normalized() if _knockback != Vector2.ZERO else Vector2.RIGHT
		_last_impact = _impact_kind(GameState.hit_source)
		var impact_color: Color = gore.lightened(0.35)
		match _last_impact:
			&"bullet", &"pellet", &"pierce", &"beam":
				impact_color = Color(1.0, 0.86, 0.35)   # порох: золотая искра, не цвет врага
			&"slash":
				impact_color = Color(0.78, 0.94, 1.0)   # взмах - холодная сталь, чтобы не читался как огонь
			&"fire":
				impact_color = Color(1.0, 0.48, 0.05)
			&"electric":
				impact_color = Color(0.6, 0.95, 1.0)
			&"stink":
				impact_color = Color(0.35, 1.0, 0.15)
			&"explosive":
				impact_color = Color(1.0, 0.72, 0.18)
			&"stone":
				impact_color = Color(0.72, 0.66, 0.55)
		HitFx.impact(get_tree(), global_position - hit_dir * 4.0, hit_dir, crit or force >= 1.5, impact_color, _last_impact)
		HitFx.burst(get_tree(), global_position, gore, 8 if crit else 5, 95.0 if crit else 70.0, 2.5, 0.4, false, true)
		if GameState.hit_source in Balance.MEAT_WEAPONS:
			HitFx.meat(get_tree(), global_position, gore, hit_dir, maxi(roundi(force * 5.0), 2) + (3 if crit else 0))
		if _mass >= 2.2:
			HitFx.dust(get_tree(), global_position + Vector2(0.0, 5.0), 3, true)
		_item_hit_effects()
		EventBus.enemy_hurt.emit(crit, _mass * force)
		var stop: float = Balance.HITSTOP_HIT_SEC * clampf(_mass / 1.3, 0.55, 2.4) * force
		if crit:
			stop = maxf(stop, Balance.HITSTOP_CRIT_SEC)
			HitFx.crit_ring(get_tree(), global_position, gore.lightened(0.5))
		if crit or force >= Balance.HITSTOP_HEAVY_FORCE:   # стоп-кадр только на крит и тяжёлое оружие: на каждое попадание игра заикалась
			HitFx.hitstop(get_tree(), stop)
	_show_damage(damage, crit)
	if not _neutral:
		GameState.record_damage(minf(damage, _health.current_health))
	_health.take_damage(damage)


func _show_damage(damage: float, crit: bool) -> void:
	if Settings.damage_numbers < (1 if crit else 2):
		return
	var at: Vector2 = global_position + Vector2(0.0, -Balance.DMG_NUMBER_LIFT)
	if is_instance_valid(_number) and _number.merge(at, damage, crit):
		return
	_number = DamageNumber.spawn(get_tree(), at, damage, crit)


## Эффекты предметов на попадание: поджог (зажигалка) и сильный отброс (лом).
func _item_hit_effects() -> void:
	if GameState.ink_percent > 0.0 and randf() * 100.0 < GameState.ink_percent:   # кальмар: чернила
		slow(0.5, 1.5)
	if GameState.steal_percent > 0.0 and randf() * 100.0 < GameState.steal_percent:   # крыс: ворюга
		GameState.hit_coin()
	if GameState.burn_percent > 0.0 and randf() * 100.0 < GameState.burn_percent:
		ignite(Balance.ITEM_BURN_DPS, Balance.ITEM_BURN_SEC)
	if GameState.bash_percent > 0.0 and randf() * 100.0 < GameState.bash_percent and is_instance_valid(_target):
		var k: float = maxf(pow(_mass, -Balance.KNOCKBACK_MASS_POWER), Balance.KNOCKBACK_MASS_MIN)
		_knockback = _target.global_position.direction_to(global_position) * Balance.ITEM_BASH_PUSH * k


var _revived: bool = false
var _open: Rect2 = Rect2(Vector2.ONE * Balance.ENEMY_OPEN_MARGIN, Vector2.ONE * (Balance.ARENA_SIZE - Balance.ENEMY_OPEN_MARGIN * 2.0))
var _base_scale: Vector2 = Vector2.ONE


## Появление: враг вырастает из точки с отскоком и коротко белеет, а не включается сразу.
func _pop_in() -> void:
	if _squash_tween != null:
		_squash_tween.kill()
	_sprite.scale = _base_scale * 0.25
	_flash.flash(Color.WHITE)
	_squash_tween = create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_squash_tween.tween_property(_sprite, "scale", _base_scale, Balance.SPAWN_POP_SEC)
	if Settings.impact >= 1:
		HitFx.dust(get_tree(), global_position + Vector2(0.0, 5.0), 4)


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
	var target_scale: Vector2 = Vector2.ONE
	splat.add_to_group(&"splats")
	splat.modulate.a = Balance.SPLAT_ALPHA
	ground.add_child(splat)
	if hd_decals.is_empty():
		splat.texture = SPLAT
		splat.hframes = 4
		splat.frame = randi() % 4
		splat.flip_h = randf() < 0.5
		splat.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		target_scale = _base_scale
	else:   # детальный стиль: лужа крови из листа декалей (первые ячейки - кровь)
		var k: float = ArtStyle.apply(splat, HD_DECALS)
		var roll: float = randf()   # смерть оставляет кровь, чаще всего; иногда блевотину, а то и кучку
		splat.frame = randi() % int(hd_decals.get("blood", 1)) if roll < 0.68 else (int(hd_decals["blood"]) + randi() % 2 if roll < 0.86 else int(hd_decals["blood"]) + 2 + randi() % 3)
		splat.rotation = randf() * TAU
		target_scale = Vector2.ONE * k * Balance.HD_SPLAT_SCALE
	splat.global_position = global_position + Vector2(0.0, 4.0)
	splat.scale = target_scale * 0.22   # лужа расползается из точки, а не появляется готовой
	var tw: Tween = splat.create_tween()
	tw.tween_property(splat, "scale", target_scale, Balance.SPLAT_GROW_SEC).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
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
	_abort_lunge()
	_stop_fire()
	if _neutral:
		_bin_hit_fx(true)
	else:
		var big: bool = Balance.ENEMIES[enemy_id].has("anim_rows")
		DeathBurst.spawn(get_tree(), global_position, big)
		if big:
			HitFx.hitstop(get_tree(), Balance.HITSTOP_BIG_KILL_SEC)
			HitFx.fireworks(get_tree(), global_position)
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
	var fresh: bool = Engine.get_physics_frames() - _pending_frame <= 2   # толчок добивающего удара, а не залежавшийся от прошлого
	var corpse_push: Vector2 = _pending_push if (_pending_push != Vector2.ZERO and fresh) else _knockback
	if _death_force < Balance.CORPSE_FLY_FORCE:
		corpse_push = Vector2.ZERO   # обычная смерть: тело не должно улетать, как от взрыва
	if not fell.get_connections().is_empty():
		fell.emit(corpse_push)
	elif _hd_rows.has("death"):   # детальный стиль: тело доигрывает смерть и тает
		HdCorpse.spawn(get_parent(), _sprite, global_position, int(_hd_rows["death"][0]), int(_hd_rows["death"][1]), _anim.fps, corpse_push)
	if bare:
		EventBus.bare_kill.emit()
	EventBus.enemy_died.emit(enemy_id, global_position)
	if _brain != null:
		_brain.on_death()
	PoolManager.release(self)
