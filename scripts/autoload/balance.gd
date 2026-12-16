extends Node
## Все балансные числа игры (источник: GDD.md, CONVENTIONS.md, TASKS.md).
## Autoload: Balance. Числа не хардкодить в сценах — брать отсюда.

# --- Арена (Шаг 1) ---
const ARENA_SIZE: float = 1400.0        # квадрат ARENA_SIZE x ARENA_SIZE, старт в центре

# --- Игрок (Шаг 1; в GDD чисел нет — стартовые значения) ---
const PLAYER_MOVE_SPEED: float = 125.0
const PLAYER_MAX_HP: float = 18.0
const PLAYER_HURT_COOLDOWN_SEC: float = 0.9  # неуязвимость после попадания

# --- Спавн врагов (Шаг 1: простой хардкод-спавнер) ---

# --- Автоатака (Шаг 1) ---
const WEAPON_TARGET_RANGE: float = 180.0
const PROJECTILE_SPEED: float = 220.0
const PROJECTILE_LIFETIME_SEC: float = 1.2

# --- Подбор XP и перки (Шаг 2) ---
const PICKUP_RADIUS_BASE: float = 36.0       # радиус притягивания XP
const XP_PICKUP_START_SPEED: float = 60.0
const XP_PICKUP_ACCELERATION: float = 500.0
const XP_RUSH_START_SPEED: float = 380.0
const XP_RUSH_ACCELERATION: float = 2200.0
const WAVE_END_STEP_SEC: float = 0.1
const WAVE_END_FORCE_SEC: float = 3.0
const WAVE_END_CHAIN_LINES: int = 24
const XP_COLLECT_DISTANCE: float = 5.0
const XP_PICKUP_SCALE: float = 0.65
const XP_HEAP_OVER: int = 5
const XP_HEAP_RADIUS: float = 70.0
const XP_HEAP_LINK: float = 32.0
const XP_HEAP_CHECK_SEC: float = 0.3
const XP_HEAP_SCALE: float = 1.75
const XP_HEAP_SCALE_STEP: float = 0.15
const XP_HEAP_SCALE_MAX: float = 3.0
const XP_HEAP_SPOTS: Array[Vector3] = [Vector3(-0.42, 0.12, 0.8), Vector3(0.44, 0.15, 0.75), Vector3(-0.2, -0.24, 0.8), Vector3(0.24, -0.2, 0.7), Vector3(0.02, -0.42, 0.6)]
const XP_DROP_SCATTER: float = 4.0           # разброс места падения XP
const PERK_DOUBLE_SHOT_SPREAD_DEG: float = 10.0

# --- Волны (как в Brotato, см. docs/BROTATO_REFERENCE.md) ---
const WAVE_COUNT: int = 15
const WAVE_DURATION_FIRST_SEC: float = 20.0
const WAVE_DURATION_STEP_SEC: float = 5.0
const WAVE_DURATION_MAX_SEC: float = 60.0
const WAVE_DURATION_FINAL_SEC: float = 90.0       # последняя волна (боссы)
var WAVE_ENEMIES_BASE: int = 36   # врагов за 1-ю волну (баланс по Brotato: старт спокойный)
var WAVE_ENEMIES_PER_WAVE: int = 32   # + столько за каждую следующую (толпа плотнее в 1.4 раза)
const SPAWN_PER_FRAME: int = 3                          # сколько врагов за кадр выходит из-под красных крестов (пачка в 25 штук тормозила кадр)
const SPAWN_POOL_WARM: int = 80                          # врагов создаётся заранее по одному за кадр в начале забега
const PREWARM_WAVES_AHEAD: int = 2
const MAX_ALIVE_ENEMIES: int = 260                    # потолок врагов на карте — как в Brotato
const WAVE_MIN_GROUPS: int = 3                       # минимум групп за волну
const WAVE_GROUP_SIZE_BASE: int = 3               # размер группы = BASE + (волна-1)/STEP (±1, +1)
const WAVE_GROUP_SIZE_WAVES_PER_STEP: int = 3
const WAVE_MAX_GAP_SEC: float = 4.0               # максимум секунд между группами врагов (минимум групп = длительность / это)
const WAVE_FIRST_GROUP_SEC: float = 0.5
const WAVE_SPAWN_END_SEC: float = 2.5
const WAVE_FIELD_MIN: int = 5
const WAVE_FIELD_FILL_FROM_SEC: float = 2.0
const CAMP_WAIT_SEC: float = 2.5                  # стоишь дольше — начинается облава
const CAMP_RAID_PERIOD_SEC: float = 1.4          # как часто облава подкидывает группу рядом с тобой
const CAMP_RAID_DISTANCE: float = 95.0
const SPAWN_MARKER_SEC: float = 1.0               # красный крест за секунду до появления
const SPAWN_MIN_DISTANCE_FROM_PLAYER: float = 75.0
const SPAWN_ARENA_MARGIN: float = 40.0
const SPAWN_GROUP_SPREAD: float = 28.0
const SPECIAL_WAVE_WINDOWS: Array = [[7, 8], [10, 11], [13, 14]]  # в каждом окне — элита или орда (последнее всегда элита)
const ELITE_CHANCE: float = 1.0
const ELITE_WAVE_COUNT_FROM_WAVE: int = 10
const ELITE_WAVE_COUNT_MULT: float = 0.75
const HORDE_GROUP_MULT: float = 2.0
const ELITE_REWARD_XP_DROPS: int = 6                 # за убийство элиты: куча говна + бесплатный предмет
const ELITE_REWARD_XP_VALUE: int = 14
const ELITE_REWARD_COINS: int = 25                   # плюс говно прямо в карман
const ELITE_SPAWN_SEC: float = 2.0
const FINAL_BOSS_SPAWN_SEC: float = 1.5
const WAVE_END_BONUS_XP_BASE: int = 6          # «копание в помойке» в конце волны (аналог Harvesting в Brotato)
const WAVE_END_BONUS_XP_PER_WAVE: int = 2
const WAVE_END_COLLECT_SEC: float = 0.9           # время на авто-сбор материалов после волны
const WAVE_END_LEFTOVER_BASE: float = 0.35
const WAVE_END_LEFTOVER_GAIN: float = 0.15
const WAVE_END_LEFTOVER_MAX: float = 0.70
var WAVE_EARLY_HP: Array[float] = [0.52, 0.50, 0.50, 0.52, 0.56, 0.66, 0.80, 1.08, 1.2, 1.25, 1.3, 1.35, 1.38, 1.42, 1.35]
var ENEMY_HP_MULT: float = 0.42                 # общий множитель HP врагов (под Brotato: на 1-й волне 1-2 удара; было 0.8 - на 5-й волне кальмар 120 ХП против зажигалки 9)
# Поздние волны растут быстрее (как в Brotato: к 10-й волне экран уже забит, к 15-й это настоящая орда).
const WAVE_LATE_START: int = 7
var WAVE_ENEMIES_LATE: float = 4.2        # + это * (волна - LATE_START)^2 врагов за волну
var WAVE_HP_QUAD: float = 0.15           # + это * (волна-1)^2 к множителю HP
var WAVE_DAMAGE_QUAD: float = 0.065       # + это * (волна-1)^2 к множителю урона
var BOSS_CURVE_BASE: float = 0.45
var BOSS_CURVE_GROWTH: float = 0.85
var BOSS_CURVE_QUAD: float = 0.65
var BOSS_HP_MULT: float = 4.4
var BOSS_SOLO_HP_MULT: float = 1.7
var ELITE_HP_MULT: float = 2.6
const ELITE_HP_BY_WAVE: Array[float] = [1.2, 1.2, 1.2, 1.2, 1.2, 1.2, 1.3, 1.6, 2.2, 3.0, 2.7, 2.2, 1.95, 1.8, 1.8]
var ENEMY_SPEED_GLOBAL: float = 1.4
# --- Умное давление рядовых врагов (не только цифры) ---
const ENEMY_LEAD_SEC: float = 0.18              # перехват: целятся туда, куда игрок бежит
const ENEMY_FLANK_DIST: float = 46.0            # обход сбоку, чтобы не лезть в одну точку
const ENEMY_LUNGE: Array[StringName] = [&"squid_gopnik", &"cockroach", &"npc_bot", &"bruiser"]
const ENEMY_LUNGE_FROM_WAVE: int = 3
const ENEMY_LUNGE_WINDUP_SEC: float = 0.28      # короткий, но читаемый замах
const ENEMY_LUNGE_DASH_SEC: float = 0.22
const ENEMY_LUNGE_SPEED_MULT: float = 2.8
const ENEMY_LUNGE_COOLDOWN_SEC: float = 2.2
const ELITE_SPEED_MULT: float = 1.45            # элиты не должны плестись за игроком
const PURSUIT_FROM_WAVE: int = 4
const PURSUIT_GROUP_SEC: float = 8.0            # группа по ходу бега, чтобы прямой кайт не был бесплатным
const PURSUIT_DISTANCE: float = 110.0
const PURSUIT_PRESSURE_SHARE: float = 0.8
const REGEN_OFFER_SKIP: float = 0.6               # шанс выкинуть «заживление» из предложений (раньше падало слишком часто)
var WAVE_HP_GROWTH: float = 0.55  # рост HP врагов за волну
const PLAYER_MAX_HIT_FRACTION: float = 0.22   # один удар не снимает больше этой доли максимума HP (нет быстрых убийств тремя ударами)
const HP_PER_LEVEL: float = 1.0
const HEAVY_HIT_FRACTION: float = 0.15
const HITSTOP_HEAVY_SEC: float = 0.12
const HIT_VIGNETTE_LAYER: int = 65
const HIT_VIGNETTE_GAIN: float = 3.0
const HIT_VIGNETTE_MIN: float = 0.3
const HIT_VIGNETTE_FADE: float = 1.6
const LOW_HP_WARN_FRACTION: float = 0.35
const LOW_HP_VIGNETTE_MAX: float = 0.6
const KILL_DROP_BY_WAVE: Array[float] = [0.9, 0.59, 0.54, 0.46, 0.4, 0.46, 0.43, 0.58]
const COIN_LATE_START: int = 5
const COIN_LATE_DECAY: float = 0.075
const COIN_LATE_MIN: float = 0.35
var WAVE_EARLY_DAMAGE: Array[float] = [1.15, 1.2, 1.0, 1.0, 1.15, 1.08, 1.25, 1.45, 1.5, 1.5, 1.55, 1.55, 1.5, 1.6, 1.45]
var WAVE_EARLY_COUNT: Array[float] = [1.2, 1.2, 1.05, 1.05, 1.15, 1.06, 1.05]
var WAVE_DAMAGE_GROWTH: float = 0.36  # рост урона врагов за волну
const WAVE_SPEED_GROWTH: float = 0.055       # +5.5% скорости за волну: враги должны догонять бегущего героя
const WAVE_SPEED_MAX_MULT: float = 1.7
const GROUND_BODY_LAYER: int = 2                 # тела наземных врагов толкаются друг с другом и со стеной
const PROP_BODY_LAYER: int = 128                       # слой 8: твёрдые декорации арены (новая рисовка), стоят на пути героя и наземных врагов
const GROUND_BODY_MASK: int = 160   # только стена: друг друга враги мягко расталкивают (жёсткие тела вставали пробкой)
const FLYER_BODY_LAYER: int = 64                 # летающие: свой слой, сталкиваются только со стеной (бит 6)
const FLYER_BODY_MASK: int = 32
var ENEMY_DAMAGE_MULT: float = 1.45   # общий множитель урона врагов по игроку
const WAVE_ENEMY_UNLOCK: Dictionary = {     # с какой волны тип может выпасть (15 волн)
	&"squid_gopnik": 1, &"chaser": 2, &"microbe": 2, &"charger": 3, &"npc_bot": 3, &"spitter": 3,
	&"looter": 4, &"cockroach": 4, &"bruiser": 5, &"wifi_ghost": 5,
	&"healer": 4, &"glutton": 5, &"egg": 6, &"mamka": 8,
	&"blinker": 6, &"shield_bearer": 7, &"mirror": 8,
}
const WAVE_ENEMY_WEIGHTS: Dictionary = {    # вес в взвешенном рандоме
	&"squid_gopnik": 12, &"chaser": 9, &"microbe": 6, &"charger": 12, &"npc_bot": 5, &"spitter": 9,
	&"looter": 1, &"cockroach": 5, &"bruiser": 6, &"wifi_ghost": 4,
	&"healer": 4, &"glutton": 4, &"egg": 3, &"mamka": 3,
	&"blinker": 5, &"shield_bearer": 5, &"mirror": 4,
}
const ENEMY_ALIVE_CAPS: Dictionary = {
	&"charger": {"from_wave": 4, "from": 3, "to_wave": 11, "to": 6},
	&"spitter": {"from_wave": 3, "from": 3, "to_wave": 13, "to": 8},
	&"healer": {"from_wave": 1, "from": 4, "to_wave": 1, "to": 4},
}
const ENEMY_PICK_ATTEMPTS: int = 6
const FINAL_BOSS_POOL: Array[StringName] = [&"boss_zakhar", &"boss_minion", &"boss_blue_whale", &"boss_trash_golem", &"boss_pigeon_papa", &"boss_mother_in_law", &"boss_uk"]
const ELITE_POOL: Array[StringName] = [&"boss_mega_hamster", &"boss_rat_queen", &"boss_roach_king"]   # элита окна - одна из них
const FINAL_BOSS_MAX: int = 2      # одновременно в финале не больше стольких боссов (на ТРУПНЯКЕ+ - всегда столько)  # боссы 20-й волны: один или оба
const ELITE_ID: StringName = &"boss_mega_hamster"                           # элита на волнах 11–12, 14–15, 17–18
const BOSS_NAMES: Dictionary = {
	&"boss_mega_hamster": "МЕГА-ХОМЯК",
	&"boss_zakhar": "ЗАХАР ИЗ МОРКОВСКА",
	&"boss_minion": "МИНЬОН-ПСИХ",
	&"boss_rat_queen": "КОРОЛЕВА КРЫС",
	&"boss_blue_whale": "СИНИЙ КИТ",
	&"boss_roach_king": "ТАРАКАН-КАЧОК",
	&"boss_trash_golem": "МУСОРНЫЙ ГОЛЕМ",
	&"boss_pigeon_papa": "ГОЛУБИНЫЙ ПАПА",
	&"boss_mother_in_law": "ТЁЩА",
	&"boss_uk": "УПРАВЛЯЮЩАЯ КОМПАНИЯ",
}
# --- Таракан-качок (элита) ---
const ROACH_KING_ATTACK_INTERVAL_SEC: float = 2.6
const ROACH_KING_CAST_SEC: float = 0.55
const ROACH_KING_DASHES: int = 3
const ROACH_KING_DASH_WINDUP: float = 0.45
const ROACH_KING_DASH_SPEED: float = 300.0
const ROACH_KING_DASH_SEC: float = 0.75
const ROACH_KING_EGGS: int = 2
const ROACH_KING_STOMP_RADIUS: float = 50.0
const ROACH_KING_STOMP_DAMAGE: float = 6.0
# --- Мусорный голем (финал) ---
const GOLEM_ATTACK_INTERVAL_SEC: float = 2.5
const GOLEM_CAST_SEC: float = 0.6
const GOLEM_BAG_SPEED: float = 150.0
const GOLEM_BAG_RADIUS: float = 22.0
const GOLEM_POUND_RADIUS: float = 56.0
const GOLEM_POUND_DAMAGE: float = 12.0
const GOLEM_DEBRIS: int = 14
const GOLEM_DEBRIS_SPEED: float = 110.0
const GOLEM_DEBRIS_DAMAGE: float = 7.0
const GOLEM_SUMMON: int = 3
# --- Голубиный папа (финал) ---
const UK_ATTACK_INTERVAL_SEC: float = 2.5    # Н25 управляющая компания
const UK_MINES: int = 4
const UK_MINE_RADIUS: float = 14.0
const UK_MINE_DELAY: float = 1.3
const UK_MINE_DAMAGE: float = 5.5
const UK_CALL_COUNT: int = 2
const UK_BILLS: int = 5
const UK_BILL_SPEED: float = 120.0
const UK_BILL_DAMAGE: float = 4.0
const UK_LUNCH_EVERY_SEC: float = 11.0
const UK_LUNCH_SEC: float = 2.5
const MIL_ATTACK_INTERVAL_SEC: float = 2.4   # Н24 тёща
const MIL_CAST_SEC: float = 0.6
const MIL_WORD_SPEED: float = 95.0           # слово летит медленно - читаешь и уворачиваешься
const MIL_RING_SPEED: float = 80.0
const MIL_LETTER_DAMAGE: float = 4.0
const MIL_CHARGE_SPEED: float = 280.0
const MIL_CHARGE_SEC: float = 0.95
const PIGEON_PAPA_ATTACK_INTERVAL_SEC: float = 2.3
const PIGEON_PAPA_CAST_SEC: float = 0.55
const PIGEON_PAPA_DIVE_SPEED: float = 340.0
const PIGEON_PAPA_DIVE_SEC: float = 1.0
const PIGEON_PAPA_BOMBS: int = 6
const PIGEON_PAPA_BOMB_DAMAGE: float = 9.0
const PIGEON_PAPA_FEATHERS: int = 9
const PIGEON_PAPA_FEATHER_SPEED: float = 130.0
const PIGEON_PAPA_FEATHER_DAMAGE: float = 7.0
# --- Королева крыс (элита) ---
const RAT_QUEEN_ATTACK_INTERVAL_SEC: float = 2.0
const RAT_QUEEN_CAST_SEC: float = 0.5
const RAT_QUEEN_SUMMON: int = 5
const RAT_QUEEN_CHARGE_SPEED: float = 260.0
const RAT_QUEEN_CHARGE_SEC: float = 1.2
const RAT_QUEEN_TAIL_RADIUS: float = 44.0
const RAT_QUEEN_TAIL_DAMAGE: float = 7.0
# --- Синий кит (финал) ---
const WHALE_ATTACK_INTERVAL_SEC: float = 2.4
const WHALE_CAST_SEC: float = 0.6
const WHALE_TEAR_COUNT: int = 7
const WHALE_TEAR_FAN_DEG: float = 30.0
const WHALE_TEAR_SPEED: float = 120.0
const WHALE_TEAR_DAMAGE: float = 8.5
const WHALE_FLOP_SEC: float = 0.6
const WHALE_FLOP_RADIUS: float = 36.0
const WHALE_FLOP_DAMAGE: float = 14.0
const WHALE_FLOP_RING: int = 12
const WHALE_SPOUTS: int = 3
const WHALE_SPOUT_RADIUS: float = 16.0
const WHALE_SPOUT_DAMAGE: float = 10.0

# --- Боссы: Захар из Морковска ---
const ZAKHAR_ATTACK_INTERVAL_SEC: float = 2.2   # пауза между атаками (в ярости ×0.65 — на <50% HP)
const ZAKHAR_CARROT_DAMAGE: float = 10.0
const ZAKHAR_CARROT_SPEED: float = 140.0
const ZAKHAR_CARROT_FAN_DEG: float = 18.0       # в ярости — веер из трёх
# --- Уровни опасности (как в Brotato): открываются победой на предыдущем. Множители к врагам, шанс модификаторов,
# both_bosses - в финале всегда оба босса, early_elite - элита ещё и на этой волне.
const DANGER_LEVELS: Array = [
	{"name": "ПОМОЙКА", "hp": 1.0, "dmg": 1.0, "speed": 1.0, "mod_add": 0.0, "both_bosses": false, "early_elite": 0,
			"text": "ДЛЯ НОВИЧКОВ. И ДЛЯ ТЕХ, КТО ЛЮБИТ ПОНЮХАТЬ"},
	{"name": "ВОНЮЧКА", "hp": 1.12, "dmg": 1.12, "speed": 1.0, "mod_add": 0.05, "both_bosses": false, "early_elite": 0,
			"text": "ВРАГИ ЗЛЕЕ НА 12%. ПАХНЕТ ХУЖЕ"},
	{"name": "ГНИЛЬ", "hp": 1.25, "dmg": 1.25, "speed": 1.04, "mod_add": 0.1, "both_bosses": false, "early_elite": 0,
			"text": "+25% ВРАГАМ, МОДИФИКАТОРЫ ЧАЩЕ"},
	{"name": "ТРУПНЯК", "hp": 1.4, "dmg": 1.4, "speed": 1.07, "mod_add": 0.15, "both_bosses": true, "early_elite": 0,
			"text": "+40% ВРАГАМ. В ФИНАЛЕ ОБА БОССА. ВСЕГДА"},
	{"name": "АД КАНАЛИЗАЦИИ", "hp": 1.6, "dmg": 1.6, "speed": 1.1, "mod_add": 0.2, "both_bosses": true, "early_elite": 5,
			"text": "+60% ВРАГАМ, ЭЛИТА УЖЕ НА 5-Й ВОЛНЕ"},
	{"name": "ДНО ДНА", "hp": 1.85, "dmg": 1.85, "speed": 1.14, "mod_add": 0.3, "both_bosses": true, "early_elite": 5,
			"text": "НИЖЕ ПАДАТЬ НЕКУДА. НО ТЫ ПОПРОБУЙ"},
]

# --- Модификаторы волн (сюрприз в начале обычной волны) ---
const WAVE_MOD_FROM: int = 3                 # не раньше этой волны
const WAVE_MOD_CHANCE: float = 0.45          # (устарело: модификатор теперь только через кучу-лотерею)
# Куча-лотерея: редкая светящаяся куча говна посреди волны. Вступил - после Ларька рулетка модификатора на следующую волну.
# Расчёт: 11 подходящих волн (4..14) x шанс 0.2 -> в среднем ~2 кучи, ни одной - ~9% забегов, больше 3 - нельзя.
const PILE_FROM_WAVE: int = 4
const PILE_CHANCE: float = 0.2
const PILE_MAX_PER_RUN: int = 3
const PILE_APPEAR_FRACTION: Vector2 = Vector2(0.15, 0.55)   # когда появляется (доля волны)
const PILE_MIN_DIST: float = 140.0          # от героя: надо сходить
const PILE_RADIUS: float = 26.0            # встань в круг - куча начнёт заполняться
const PILE_HOLD_SEC: float = 0.7           # сколько стоять в круге на куче
const PILE_SOUND_DIST: float = 320.0        # дальше - не слышно мух
const ROULETTE_SPIN_SEC: float = 2.6
const ROULETTE_FLIP_FIRST_SEC: float = 0.07
const ROULETTE_FLIP_SLOWDOWN: float = 1.13
const ROULETTE_LAND_SEC: float = 0.6
const ROULETTE_SHOW_SEC: float = 4.0
const ROULETTE_SKIP_AFTER_SEC: float = 1.0
const TV_CHANNEL_BACK: Color = Color(0.06, 0.08, 0.2)
const TV_STATIC_SEC: float = 0.05
const TV_STATIC_SPECKS: int = 340
const DEMO_FLOOR: Color = Color(0.13, 0.11, 0.17)
# Модификаторы: title/line - объявление; fx - эффекты (множители к врагам/игроку, спавнеры, фильтры экрана, эффекты при смерти).
# Ключи fx: enemy_speed, enemy_hp, enemy_damage, enemy_size, enemy_count, coin, player_speed, player_damage, attack_speed,
#   pickup, time_scale, spawn_near (множитель мин. дистанции спавна), spread (разброс выстрелов, град),
#   spawner (acid|truck|lightning|slippers|pigeons|crates|roaches|smoke), overlay (darkness|disco|sewer|hangover),
#   on_death (puddle|explode|revive|jackpot), ice, wind, bounce.
const WAVE_MOD_DATA: Dictionary = {
	&"acid_rain": {"title": "КИСЛОТНЫЙ ДОЖДЬ", "line": "С НЕБА ЛЬЁТ КИСЛОТА. СМОТРИ ПОД НОГИ", "fx": {"spawner": &"acid"}},
	&"darkness": {"title": "ОТРУБИЛИ СВЕТ", "line": "СВЕТ ОТРУБИЛИ ЗА НЕУПЛАТУ. ТВОЮ", "fx": {"overlay": &"darkness"}},
	&"garbage_truck": {"title": "МУСОРОВОЗ", "line": "МУСОРОВОЗ НЕ ТОРМОЗИТ. ТЫ ТОЖЕ МУСОР", "fx": {"spawner": &"truck"}},
	&"ice": {"title": "ЖИРНЫЙ ПОЛ", "line": "КТО-ТО РАЗЛИЛ ЖИР. СКОЛЬЗИ, ПОКА ЖИВ", "fx": {"ice": true}},
	&"payday": {"title": "ДЕНЬ ЗАРПЛАТЫ", "line": "ГОВНА ВДВОЕ БОЛЬШЕ. ВРАГИ ТОЖЕ ЗЛЕЕ", "fx": {"coin": 2.0, "enemy_speed": 1.25}},
	&"pigeon_raid": {"title": "ГОЛУБИНЫЙ НАЛЁТ", "line": "ГОЛУБИ ПРИЛЕТЕЛИ ОТОМСТИТЬ ЗА СЕМЕЧКИ", "fx": {"spawner": &"pigeons"}},
	&"sewer_flood": {"title": "ПРОРВАЛО КАНАЛИЗАЦИЮ", "line": "ПО КОЛЕНО В ЖИЖЕ. ВСЕ. И ТЫ ТОЖЕ", "fx": {"overlay": &"sewer", "player_speed": 0.8, "enemy_speed": 0.8}},
	&"wind": {"title": "ВЕТЕР С ПОМОЙКИ", "line": "СДУВАЕТ, КАК ПАКЕТ. ТЫ И ЕСТЬ ПАКЕТ", "fx": {"wind": true}},
	&"hangover": {"title": "ПОХМЕЛЬЕ", "line": "ДВОИТСЯ В ГЛАЗАХ. ЗАТО ЗЛОЙ КАК СОБАКА", "fx": {"overlay": &"hangover", "player_damage": 1.25}},
	&"giants": {"title": "ГИГАНТИЗМ", "line": "ВРАГИ ОТЪЕЛИСЬ НА ПОМОЙКЕ. ТЫ НЕТ", "fx": {"enemy_size": 1.5, "enemy_hp": 1.6, "enemy_speed": 0.8, "coin": 1.4}},
	&"dwarfs": {"title": "КАРЛИКИ", "line": "МЕЛКИЕ, БЫСТРЫЕ И ИХ ДОФИГА", "fx": {"enemy_size": 0.6, "enemy_hp": 0.55, "enemy_speed": 1.35, "enemy_count": 1.5}},
	&"poop_death": {"title": "ОБОСРАННЫЕ ВРАГИ", "line": "ДОХНУТ И ГАДЯТ НАПОСЛЕДОК", "fx": {"on_death": &"puddle"}},
	&"disco": {"title": "ДИСКОТЕКА 90-Х", "line": "ВСЕ ТАНЦУЮТ. ТЫ ТОЖЕ, ИНАЧЕ СДОХНЕШЬ", "fx": {"overlay": &"disco", "bounce": true, "attack_speed": 1.25}},
	&"airdrop": {"title": "ГУМАНИТАРКА", "line": "С НЕБА ПАДАЮТ ЯЩИКИ. ИНОГДА НА ГОЛОВУ", "fx": {"spawner": &"crates"}},
	&"slipper_storm": {"title": "ТАПКОПАД", "line": "МАМКИ ВСЕГО РАЙОНА КИДАЮТ ТАПКИ", "fx": {"spawner": &"slippers"}},
	&"magnet": {"title": "МАГНИТНАЯ БУРЯ", "line": "ГОВНО САМО ЛЕТИТ К ТЕБЕ. РОДСТВЕННОЕ", "fx": {"pickup": 4.0, "enemy_speed": 1.1}},
	&"explosive": {"title": "ВЗРЫВООПАСНО", "line": "ВРАГИ НАЖРАЛИСЬ ГОРОХА. ДЕРЖИСЬ ПОДАЛЬШЕ", "fx": {"on_death": &"explode"}},
	&"zombies": {"title": "ЗОМБИ-ВЫХОДНОЙ", "line": "ДОХЛЫЕ ВСТАЮТ. ОНИ ТОЖЕ НЕ ХОТЯТ НА РАБОТУ", "fx": {"on_death": &"revive"}},
	&"smoke_break": {"title": "ПЕРЕКУР", "line": "ВСЯ ПОМОЙКА ВЫШЛА ПОКУРИТЬ", "fx": {"spawner": &"smoke"}},
	&"slowmo": {"title": "ЗАМЕДЛЕННАЯ СЪЁМКА", "line": "КАК В КИНО. ТОЛЬКО ТЫ НЕ ГЕРОЙ", "fx": {"time_scale": 0.75}},
	&"fast_forward": {"title": "ПЕРЕМОТКА", "line": "КТО-ТО НАЖАЛ x1.3. ГОВНА ТОЖЕ БОЛЬШЕ", "fx": {"time_scale": 1.3, "coin": 1.3}},
	&"manholes": {"title": "ОТКРЫТЫЕ ЛЮКИ", "line": "ЛЕЗУТ ИЗ КАНАЛИЗАЦИИ ПРЯМО ПОД НОГАМИ", "fx": {"spawn_near": 0.5}},
	&"lottery": {"title": "ЛОТЕРЕЯ", "line": "У КОГО-ТО ИЗ НИХ В КАРМАНЕ ДЖЕКПОТ", "fx": {"on_death": &"jackpot"}},
	&"thunder": {"title": "ГРОЗА НАД СВАЛКОЙ", "line": "МОЛНИЯ БЬЁТ В САМОЕ ВЫСОКОЕ. ПРИГНИСЬ", "fx": {"spawner": &"lightning"}},
	&"crooked": {"title": "КРИВЫЕ РУКИ", "line": "МАЖЕШЬ, НО ЕСЛИ ПОПАЛ - БОЛЬНО", "fx": {"spread": 18.0, "player_damage": 1.35}},
	&"roach_exodus": {"title": "ТАРАКАНИЙ ИСХОД", "line": "ТАРАКАНЫ ПЕРЕЕЗЖАЮТ. ЧЕРЕЗ ТЕБЯ", "fx": {"spawner": &"roaches", "coin": 1.3}},
	&"few_fat": {"title": "МАЛО, НО ЖИРНО", "line": "ИХ МЕНЬШЕ. ЗАТО КАЖДЫЙ - ШКАФ", "fx": {"enemy_count": 0.5, "enemy_hp": 2.2, "enemy_size": 1.25, "coin": 1.4}},
}
const WAVE_MODS: Array = [&"acid_rain", &"darkness", &"garbage_truck", &"ice", &"payday", &"pigeon_raid", &"sewer_flood", &"wind",
		&"hangover", &"giants", &"dwarfs", &"poop_death", &"disco", &"airdrop", &"slipper_storm", &"magnet", &"explosive",
		&"zombies", &"smoke_break", &"slowmo", &"fast_forward", &"manholes", &"lottery", &"thunder", &"crooked", &"roach_exodus", &"few_fat"]
const LIGHTNING_INTERVAL_SEC: float = 0.9
const LIGHTNING_WARN_SEC: float = 0.8
const LIGHTNING_RADIUS: float = 14.0
const LIGHTNING_DAMAGE: float = 5.0          # × сила волны^0.7; врагам - втрое больше
const SLIPPER_INTERVAL_SEC: float = 0.8
const SLIPPER_SPEED: float = 150.0
const SLIPPER_DAMAGE: float = 2.0
const PIGEON_RAID_INTERVAL_SEC: float = 5.0
const PIGEON_RAID_SPEED: float = 150.0
const PIGEON_RAID_DROP_EVERY_PX: float = 40.0
const CRATE_INTERVAL_SEC: float = 3.0
const CRATE_WARN_SEC: float = 1.2
const CRATE_DAMAGE: float = 4.0
const CRATE_XP_DROPS: int = 6
const ROACH_INTERVAL_SEC: float = 4.0
const ROACH_GROUP: int = 10
const SMOKE_INTERVAL_SEC: float = 2.0
const SMOKE_RADIUS: float = 34.0
const SMOKE_SEC: float = 7.0
const WIND_FORCE: float = 45.0              # px/с снос героя
const WIND_CHANGE_SEC: float = 5.0
const EXPLODE_ON_DEATH_RADIUS: float = 30.0
const EXPLODE_ON_DEATH_DAMAGE: float = 3.0  # по герою, × сила волны^0.7; врагам - 20
const REVIVE_CHANCE: float = 0.35
const JACKPOT_CHANCE: float = 0.03
const JACKPOT_DROPS: int = 12
const DEATH_PUDDLE_CHANCE: float = 0.45
const DEATH_PUDDLE_DAMAGE: float = 1.5      # × сила волны^0.7
const ACID_DROP_INTERVAL_SEC: float = 1.0
const ACID_DROP_WARN_SEC: float = 1.0
const ACID_DROP_RADIUS: float = 16.0
const ACID_DROP_NEAR_PLAYER: float = 0.55      # доля капель рядом с игроком (в радиусе 90)
const ACID_PUDDLE_DAMAGE: float = 2.0          # × сила волны^0.7
const ACID_PUDDLE_SEC: float = 3.5
const DARKNESS_RADIUS: float = 70.0            # px вокруг героя видно
const TRUCK_INTERVAL_SEC: float = 6.5
const TRUCK_WARN_SEC: float = 1.3
const TRUCK_SPEED: float = 380.0
const TRUCK_HALF_WIDTH: float = 24.0
const TRUCK_DAMAGE: float = 6.0                # × сила волны^0.7
const ICE_ACCEL: float = 3.0                   # чем меньше, тем дольше разгон и торможение

# --- Режимы: бесконечный (после победы) и ежедневка
const ENDLESS_ELITE_EVERY: int = 3      # после 15-й: каждая 3-я волна - элита
const ENDLESS_BOSS_EVERY: int = 5       # каждая 5-я - боссы
const ENDLESS_FACTOR_GROWTH: float = 0.02
const ENDLESS_ACCELERATE_AFTER: int = 15 # ускорение через 15 волн после финала
const ENDLESS_ACCELERATION: float = 0.1
const ENDLESS_HP_FACTOR: float = 0.25  # поверх уже существующего квадратичного роста
const ENDLESS_DAMAGE_FACTOR: float = 0.10
const DAILY_DANGER: int = 2
const SCORE_PER_WAVE: int = 500
const SCORE_PER_CLEAN_WAVE: int = 300
const SCORE_WIN: int = 10000

# --- Советчик за хреновый билд (BuildAdvisor)
const ADVISOR_SLOTS_WAVE: int = 5       # с этой волны пустые слоты - позор
const ADVISOR_LOW_HP: float = 25.0
const ADVISOR_HP_WAVE: int = 6
const ADVISOR_HOARD_COINS: int = 150

# --- Фишки героев (fx в CHARACTERS): параметры
const HERO_RUSH_SEC: float = 5.0        # курьер: ускорение в начале волны
const RUSH_CELLS: int = 10
const RUSH_COLOR: Color = Color(1.0, 0.86, 0.1)
const RUSH_DUST_SEC: float = 0.12
const HERO_POST_SEC: float = 1.0        # саныч: стоять столько, чтобы включился «пост»
const HERO_TRICK_SEC: float = 2.0       # скейтер: бонус урона после рывка
const HERO_HYPE_MAX: float = 30.0       # блогер: потолок хайпа, %
const HERO_SLIME_RADIUS: float = 16.0   # слизень: враги вплотную вязнут
const HERO_SLIME_SEC: float = 1.0

# --- Награда за скилл: чистая волна и серия без урона ---
const CLEAN_WAVE_BONUS_BASE: int = 6          # говна за волну без единого попадания
const CLEAN_WAVE_BONUS_PER_WAVE: int = 2      # + за номер волны
const NOHIT_STREAK_TIERS: Array = [[10.0, 0.05], [20.0, 0.15], [40.0, 0.30], [60.0, 0.50]]   # [сек без урона, + доля говна с дропа]

# --- Рывок (у всех героев, у каждого свой): dist - px, sec - длительность, cd - перезарядка, charges - зарядов,
# fx - фишка: knock (отпихнуть вокруг в конце), sweep (урон по пути), slow (тормозит врагов у старта), trail (тормозит по пути),
# blink (телепорт), drunk (кривой, но дольше неуязвим), heal (+ХП), fly (неуязвим весь полёт и чуть дольше).
# Рывок по возрасту и сложению: старики (бомж, дворник, дядя Витя, бабка, охранник, дачник) - короткий и тяжёлый (44-56, 0.22 с, иногда пердят вместо рывка);
# обычные взрослые 52-82; молодые и ловкие (курьер, скейтер, кот, голубь, плумбер) 90-100 и короче перезарядка.
const DASH_BASE: Dictionary = {"dist": 70.0, "sec": 0.16, "cd": 1.5, "charges": 1, "iframe_extra": 0.08, "fx": &""}
const SHOES_FIRST_CHANCE: float = 0.35    # шанс первой пары на витрине (раньше лежала всегда)
const SHOES_SHOP_CHANCE: float = 0.15     # шанс второй пары на витрине (первая лежит всегда, пока герой босой)
const SHOES_NAMES: Dictionary = {        # как называется обувь героя в Ларьке
	&"hobo": "РВАНЫЕ БОТИНКИ", &"squid": "РОЗОВЫЕ КАЛОШИ", &"clerk": "ЛАКОВЫЕ ТУФЛИ", &"janitor": "РАБОЧИЕ САПОГИ",
	&"uncle_vitya": "ШЛЁПКИ+НОСКИ", &"blogger": "НЕОНОВЫЕ КРОССЫ", &"granny": "ВАЛЕНКИ", &"courier": "КРОССЫ КУРЬЕРА",
	&"pigeon": "КЕДЫ НА ЛАПКИ", &"punk": "БЕРЦЫ", &"shawarma": "ТАПКИ ИЗ ФОЛЬГИ", &"guard": "КИРЗАЧИ",
	&"student": "КЕДЫ ИЗ ПЕРЕХОДА", &"plumber": "РЕЗИНОВЫЕ САПОГИ", &"dacha": "КАЛОШИ", &"skater": "КЕДЫ СКЕЙТЕРА", &"slime": "КРОКСЫ",
	&"gopnik_jock": "КРОССЫ С РЫНКА", &"cat": "САПОГИ КОТА",
}
const DASH_FX_RADIUS: float = 40.0
const DASH_FX_SLOW: float = 0.4          # множитель скорости врага
const DASH_FX_SLOW_SEC: float = 2.0
const DASH_FX_KNOCK: float = 300.0
const DASH_RAM_MULT: float = 2.0       # таран Жоры бьёт вдвое сильнее обычного рывка
const DASH_FX_DAMAGE: float = 12.0       # урон рывка по пути (растёт с уроном героя)
const DASH_FX_HEAL: float = 1.0
const DASH_DRUNK_DEG: float = 30.0
const DASH_FART_RADIUS: float = 38.0     # старики: вместо рывка иногда пердят (old, fart - шанс)
const DASH_FART_DAMAGE: float = 7.0      # x урон героя
const DASH_FART_KNOCK: float = 280.0
const DASH_FART_CD_MULT: float = 1.8     # надорвался: перезарядка дольше
const DASH_PIPE_SEC: float = 0.32        # сантехник: сколько сидит в трубе (неуязвим, ни во что не упирается)
const DASH_BLOCK_PAD: float = 5.0        # рывок упирается во врага, если тот ближе (его радиус + это) прямо по курсу
const DASH_BLOCK_DOT: float = 0.45       # «по курсу»: косинус угла между рывком и направлением на врага
const HERO_DASH: Dictionary = {
	&"hobo": {"name": "ПЕРЕКАТ ПО ЛУЖЕ", "dist": 66.0, "sec": 0.22, "old": true, "fart": 0.25, "cd": 1.8, "fx": &"slow"},
	&"squid": {"name": "ЧЕРНИЛЬНЫЙ ПСИХ", "dist": 88.0, "cd": 1.4, "fx": &"slow"},
	&"clerk": {"name": "НА ПЛАНЁРКУ", "dist": 76.0, "cd": 2.2, "charges": 2},
	&"janitor": {"name": "РАЗМАХ МЕТЛОЙ", "dist": 64.0, "sec": 0.22, "old": true, "fart": 0.25, "cd": 1.8, "fx": &"sweep"},
	&"uncle_vitya": {"name": "ПЬЯНЫЙ КУВЫРОК", "dist": 70.0, "sec": 0.22, "old": true, "fart": 0.3, "cd": 1.7, "fx": &"drunk"},
	&"blogger": {"name": "ДЛЯ КОНТЕНТА", "dist": 92.0, "cd": 1.3},
	&"granny": {"name": "КЛЮКОЙ ПО ХРЕБТУ", "dist": 60.0, "sec": 0.24, "old": true, "fart": 0.3, "cd": 2.2, "fx": &"knock"},
	&"courier": {"name": "ОПАЗДЫВАЮ", "dist": 106.0, "cd": 1.1},
	&"pigeon": {"name": "ВСПОРХ", "dist": 106.0, "sec": 0.3, "cd": 2.0, "fx": &"fly"},
	&"punk": {"name": "ШМЫГ", "dist": 66.0, "cd": 0.9, "charges": 2},
	&"shawarma": {"name": "ЖИРНЫЙ СКОЛЬЗ", "dist": 74.0, "cd": 1.7, "fx": &"trail"},
	&"guard": {"name": "ТАРАН", "dist": 68.0, "sec": 0.2, "old": true, "fart": 0.2, "cd": 1.9, "fx": &"sweep"},
	&"student": {"name": "ПРОГУЛ", "dist": 94.0, "cd": 1.2},
	&"plumber": {"name": "ПО ТРУБАМ", "dist": 106.0, "cd": 2.2, "fx": &"pipe"},
	&"dacha": {"name": "ГРЯДКА ЛЕЧИТ", "dist": 62.0, "sec": 0.22, "old": true, "fart": 0.25, "cd": 2.0, "fx": &"heal"},
	&"skater": {"name": "ОЛЛИ", "dist": 116.0, "sec": 0.2, "cd": 1.6, "charges": 2},
	&"slime": {"name": "ПОЛЗОК", "dist": 74.0, "cd": 1.5, "fx": &"trail"},
	&"gopnik_jock": {"name": "ТАРАН", "dist": 84.0, "cd": 1.4, "fx": &"ram"},
	&"cat": {"name": "ПРЫЖОК С БАКА", "dist": 102.0, "sec": 0.25, "cd": 1.0, "charges": 2, "fx": &"fly"},
}

# --- События между волнами (WaveEvent) и пари
const EVENT_FROM_WAVE: int = 3
const EVENT_CHANCE: float = 0.25
const EVENT_FORTUNE_PRICE: int = 15
const EVENT_BRIBE_FRACTION: float = 0.15
const EVENT_COP_TAKE: float = 0.3
const EVENT_BET_STAKE: int = 15
const BET_WIN_MULT: int = 3

# --- Заначка-контейнер: постой рядом STASH_OPEN_SEC под огнём - откроется (предмет или говно)
const STASH_FROM_WAVE: int = 2
const STASH_CHANCE: float = 0.3
const STASH_OPEN_SEC: float = 1.0
const STASH_RADIUS: float = 28.0
const STASH_COINS: int = 25                 # если предмета не выпало: + это x номер волны / 3
const PRIZE_CHOICES: int = 3
const PRIZE_ROLL_TRIES: int = 40
const PRIZE_WAVE_BONUS: int = 4
const PRIZE_TIER_BONUS: int = 2
const PRIZE_TIER_MAX: int = 4
const PRIZE_ARM_SEC: float = 0.6
const PRIZE_LAYER: int = 6
const PRIZE_CARD_GAP: int = 8
const HUD_PRIZE_AT: Vector2 = Vector2(18.0, 50.0)
const HUD_PRIZE_COUNT_AT: Vector2 = Vector2(14.0, -1.0)
const HUD_PRIZE_ICON: String = "item_junk_backpack"
const HUD_PRIZE_ICON_SIZE: float = 30.0
const HUD_PRIZE_POP: float = 1.8
const HUD_PRIZE_POP_SEC: float = 0.35
const PRIZE_SHADE: Color = Color(0.03, 0.02, 0.06, 0.86)
# --- Пол пачкается: пятна не исчезают полностью
const SPLAT_ALPHA: float = 0.6
const SPLAT_KEEP_ALPHA: float = 0.35
const SPLAT_KEEP_MAX: int = 320
# --- Комментатор-бомж
const COMMENT_GAP_SEC: float = 12.0
const COMMENT_SHOW_SEC: float = 2.6

# --- Парирование: рывок, когда вражеский снаряд вот-вот попадёт, отбивает его обратно
const PARRY_RADIUS: float = 24.0
const PARRY_DAMAGE_MULT: float = 3.0       # отбитый снаряд бьёт втрое сильнее (минимум PARRY_MIN_DAMAGE)
const PARRY_MIN_DAMAGE: float = 15.0
const PARRY_SPEED: float = 260.0
# --- Ульта героя: копится от убийств (ULT_KILLS на полную), кнопка Q / геймпад Y
const ULT_KILLS: float = 70.0
const ULT_NUKE_RADIUS: float = 95.0
const ULT_NUKE_DAMAGE: float = 40.0         # x (1 + 0.3 x волна) x урон героя
const ULT_FREEZE_SEC: float = 2.5
const ULT_BARRAGE_COUNT: int = 18
const ULT_BARRAGE_DAMAGE: float = 18.0      # x (1 + 0.3 x волна)
const ULT_HEAL_FRACTION: float = 0.5
const ULT_RAGE_SEC: float = 5.0
const ULT_RAGE_BONUS: float = 1.0           # +100% скорости атаки
const HERO_ULT: Dictionary = {
	&"hobo": ["БУТЫЛКА В ТОЛПУ", &"nuke"], &"squid": ["ЧЕРНИЛЬНАЯ ТУЧА", &"freeze"], &"clerk": ["СОВЕЩАНИЕ", &"freeze"],
	&"janitor": ["ГЕНЕРАЛЬНАЯ УБОРКА", &"nuke"], &"uncle_vitya": ["ПЕРЕГАР", &"nuke"], &"blogger": ["СТРИМ НА МИЛЛИОН", &"rage"],
	&"granny": ["ТАПКОПАД", &"barrage"], &"courier": ["ДЕДЛАЙН", &"rage"], &"pigeon": ["ПОМЁТНАЯ БУРЯ", &"barrage"],
	&"punk": ["ПАНК-РОК", &"rage"], &"shawarma": ["ДВОЙНАЯ ШАУРМА", &"heal"], &"guard": ["СТОЯТЬ, БОЯТЬСЯ", &"freeze"],
	&"student": ["ТРИ ЭНЕРГЕТИКА", &"rage"], &"plumber": ["ПРОРЫВ ТРУБЫ", &"nuke"], &"dacha": ["УРОЖАЙ", &"heal"],
	&"skater": ["КИКФЛИП", &"barrage"], &"slime": ["СЛИЗНЯК-БОМБА", &"nuke"],
	&"gopnik_jock": ["НА РАЙОН!", &"rage"], &"cat": ["МАРТОВСКИЙ ОР", &"freeze"],
}

# --- Телеграфы атак (замах виден заранее: зона + наползающая заливка) ---
const CHARGER_WINDUP_SEC: float = 0.65       # тележка стоит и показывает путь рывка
const CHARGER_DASH_SEC: float = 1.05
const CHARGER_DASH_SPEED: float = 340.0
const SPITTER_WINDUP_SEC: float = 0.45       # плевун надувается и показывает линию плевка
const SPITTER_AIM_LENGTH: float = 60.0
const SPITTER_INTERVAL_SEC: float = 0.9
const SPITTER_SHOT_SPEED: float = 175.0
const SPITTER_FAN: Array[Vector2i] = [Vector2i(11, 5), Vector2i(6, 3)]
const SPITTER_FAN_STEP_DEG: float = 14.0
const ENEMY_SHOT_BOUNCES: int = 3
const ENEMY_SHOT_MAX: int = 140
const ENEMY_SHOT_BOUNCE_SPARKS: int = 4
const ENEMY_SHOT_BOUNCE_COLOR: Color = Color(1.0, 0.3, 0.3)
const SPITTER_DAMAGE: float = 1.15           # плевок больнее касания: от него можно увернуться (скилл решает)
const SPITTER_LEAD_SEC: float = 0.22         # ведёт цель по движению: стоять на месте нельзя
const SPITTER_STRAFE_SPEED: float = 42.0     # смещается вбок, чтобы его не зажали в углу
const SPITTER_LATE_WEIGHT_PER_WAVE: float = 0.05  # с 6-й волны плевунов всё больше: +10% веса за волну
const HAMSTER_SLAM_TELE_RADIUS: float = 60.0
const MINION_WHIRL_TELE_RADIUS: float = 60.0
const TELEGRAPH_PATH_EDGE: Color = Color(1.0, 0.86, 0.2)
const TELEGRAPH_GOAL_SKULL: float = 1.6
const TELEGRAPH_SHOT_LENGTH: float = 110.0  # длина линии/конуса для бросков боссов
const ZAKHAR_FART_RADIUS: float = 26.0
const ZAKHAR_FART_DAMAGE: float = 4.0           # за каждый удар (с кулдауном неуязвимости игрока)
const ZAKHAR_FART_LIFETIME_SEC: float = 3.5
const ZAKHAR_KICK_RANGE: float = 70.0
const ZAKHAR_KICK_WINDUP_SEC: float = 0.5       # замах = цикл анимации — мигает жёлтым
const ZAKHAR_CAST_SEC: float = 0.5              # замах броска/пука (цикл анимации)
const ZAKHAR_KICK_SPEED: float = 300.0
const ZAKHAR_KICK_DURATION_SEC: float = 0.5

# --- Боссы: Миньон-псих ---
const MINION_WRENCH_INTERVAL_SEC: float = 1.8
const MINION_WRENCH_DAMAGE: float = 9.0
const MINION_WRENCH_SPEED: float = 150.0
const MINION_WRENCH_FAN_DEG: float = 14.0
const MINION_WRENCH_SPIN: float = 14.0          # рад/с
const MINION_POOP_INTERVAL_SEC: float = 3.2
const MINION_POOP_SPEED: float = 110.0
const MINION_PUDDLE_RADIUS: float = 22.0
const MINION_PUDDLE_DAMAGE: float = 4.0
const MINION_PUDDLE_LIFETIME_SEC: float = 4.0
const MINION_STRAFE_SPEED: float = 45.0         # «психованные» дёрганья в стороны
const MINION_CAST_SEC: float = 0.5               # замах броска (цикл анимации)
const MINION_WHIRL_INTERVAL_SEC: float = 6.0     # вихрь булавой (только в ярости <50% HP)
const MINION_WHIRL_WRENCHES: int = 8
const MINION_ENRAGE_MULT: float = 0.7            # в ярости кулдауны ×0.7
const PROJECTILE_BOSS_LIFETIME_SEC: float = 3.0

# --- Отдача от попаданий ---
const HITSTOP_MELEE_SEC: float = 0.035      # стоп-кадр при попадании ближним оружием
const HITSTOP_HIT_SEC: float = 0.018        # базовый стоп-кадр на любом попадании (умножается на вес цели)
const HITSTOP_CRIT_SEC: float = 0.028
const HITSTOP_PLAYER_SEC: float = 0.055     # герой получил удар: короткая заморозка, чтобы удар «дошёл»
const HITSTOP_BIG_KILL_SEC: float = 0.12    # убил элиту или босса
const HITSTOP_HEAVY_FORCE: float = 1.5      # от такой силы оружия стоп-кадр даже без крита
const FIRE_FX_LIMIT: int = 14              # одновременно горящих врагов с рисованным огнём
const BURST_NODE_LIMIT: int = 70           # живых узлов-разлётов частиц (кроме бюджета самих частиц)
const SHAPE_FX_LIMIT: int = 80             # короткие вспышки/звёзды удара: не больше одновременно
const HITSTOP_GAP_SEC: float = 0.22          # стоп-кадры не чаще (иначе игра «заикается»)
const HITSTOP_TIME_SCALE: float = 0.05
const SHAKE_RECOIL_HEAVY: float = 1.1
const SHAKE_MELEE_HIT: float = 1.2
const ENEMY_OPEN_MARGIN: float = 70.0
const ENEMY_KNOCKBACK_SPEED: float = 165.0   # импульс, который враг получает от попадания
const KNOCKBACK_MASS_POWER: float = 0.68     # тяжёлый враг отлетает меньше: push / mass^это
const KNOCKBACK_MASS_MIN: float = 0.18       # даже босса чуть-чуть, но сдвигает
## Насколько сильно оружие толкает и «стоп-кадрит»: мосинка и взрыв - тяжело, шило и луч - почти ничего.
const IMPACT_FORCE: Dictionary = {
	&"mosin": 1.8, &"pipe_gun": 1.3, &"crossbow": 1.15, &"slingshot": 0.9, &"bottle": 1.25,
	&"condensed_milk": 0.6, &"syringe": 0.5, &"laser_pointer": 0.35, &"spray_can": 0.35,
	&"lighter": 0.5, &"blowtorch": 0.35, &"extension_cord": 0.7,
	&"mop": 1.15, &"frying_pan": 1.25, &"rolling_pin": 0.75, &"plunger": 1.1, &"shiv": 0.45, &"shovel": 1.35,
	&"sock": 0.7, &"rotten_cheese": 0.7, &"slipper": 1.6, &"tin_bomb": 1.8, &"cart_mortar": 1.8,
	&"turret": 0.6, &"pets": 0.6, &"thorns": 0.5, &"dash": 1.1, &"ult": 2.0, &"parry": 1.2,
}
const KNOCKBACK_DECAY: float = 600.0         # px/с² — как быстро гаснет отдача
const SHAKE_EXPLOSION: float = 2.5
const SHAKE_BOSS_SLAM: float = 5.0
const SHAKE_LIGHTNING: float = 3.0
const SPLAT_MAX: int = 30                     # пятен от смертей на полу одновременно (больше - каша)
const SPLAT_FADE_SEC: float = 14.0
const PLAYER_HIT_SHAKE: float = 4.0          # px — тряска камеры при уроне по игроку
const CAMERA_SMOOTH_SPEED: float = 9.0          # плавное следование камеры за героем
const CAMERA_LOOKAHEAD: float = 22.0             # камера чуть вырывается вперёд по ходу движения (мировые единицы)
const CAMERA_LOOKAHEAD_RATE: float = 3.0         # как быстро камера уходит вперёд и возвращается
const SPAWN_POP_SEC: float = 0.22                # враг появляется из точки с отскоком, а не включается сразу
const CORPSE_SLIDE_FRICTION: float = 520.0       # трупы отлетают по удару и тормозят (px/с²)
const CORPSE_FLY_FORCE: float = 1.2             # от такой силы оружия тело выбивает из кадра
const CORPSE_PLAY_SPEED: float = 4.5
const CORPSE_TINT: Color = Color(0.42, 0.32, 0.36)
const HD_CORPSE_PLAY_SPEED: float = 1.8
const CORPSE_START_SHARE: float = 0.32
const HIT_WHITE_SEC: float = 0.08
const HIT_WHITE_GAP_SEC: float = 0.1
const HIT_WHITE_GAP_BIG_SEC: float = 0.3
const DEATH_BURST_RADIUS: float = 26.0
const DEATH_BURST_SEC: float = 0.35
const DEATH_BURST_BIG_SCALE: float = 2.4
const DEATH_BURST_BIG_SEC: float = 0.5
const DEATH_BURST_NEEDLES: int = 7
const DEATH_BURST_CHUNKS: int = 6
const DEATH_BURST_CORE_SHARE: float = 0.3
const DEATH_BURST_LIMIT: int = 60
const DEATH_CHUNK_COLOR: Color = Color(0.56, 0.03, 0.06)
const MELEE_SIGHT: float = 1.1
const MELEE_ARC_ALPHA: float = 0.45
const SHOT_BULLET_SCALE: Dictionary = {"projectile.png": 1.0, "proj_pellet.png": 0.65, "proj_slug.png": 1.35, "proj_stone.png": 0.8, "proj_bolt.png": 1.2}
const SHOT_OWN_SCALE: float = 1.6
const SHOT_OWN_HALO: Color = Color(1.0, 0.82, 0.1)
const SHOT_OWN_HALO_SIZE: float = 1.9
const ENEMY_SHOT_HALO: Color = Color(1.0, 0.08, 0.12)
const ENEMY_SHOT_HALO_SIZE: float = 1.8
const ENEMY_SHOT_LETTER_PREFIX: String = "proj_letter_"
const ENEMY_SHOT_LETTER_ORB: float = 1.6
const ENEMY_SHOT_PULSE: float = 0.16
const ENEMY_SHOT_PULSE_HZ: float = 3.5
const SHAKE_DECAY: float = 28.0              # px/с — затухание тряски

# --- Арена и камера ---
const ARENA_BORDER_THICKNESS: float = 160.0  # проволока (16) + зона декораций (144) за краем арены; камера видит её целиком
const BORDER_DECOR_ROWS: int = 3                 # сколько раз на ячейку стороны пробуем поставить декорацию (глубина зоны большая)
const BORDER_DECOR_CHANCE: float = 0.5   # шанс декорации на каждые 48 px границы
const WIRE_SHOCK_DAMAGE: float = 5.0     # удар током/огнём от проволоки
const ENEMY_PLAYER_MIN_DISTANCE: float = 10.0  # ближе враг не подходит — игрок его расталкивает
const BOSS_VISUAL_SCALE: float = 0.9        # боссы и элиты чуть мельче, но остаются крупными
const ENEMY_VISUAL_SCALE: float = 0.8      # враги мельче (плейтест: меньше, но больше; читаемость)
const SEPARATION_EVERY: int = 2
const SEPARATION_CELL: float = 24.0        # клетка сетки поиска соседей
const SEPARATION_SPACING: float = 1.3
const SEPARATION_SPEED: float = 200.0       # скорость разъезда налезших врагов (px/с при полном наложении)
const ENEMY_BODY_FILL: float = 0.36        # тело врага = такая доля ширины кадра: соседи не залезают друг в друга
const ENEMY_VARIANTS: Array[Vector3] = [Vector3(0.0, 0.85, 1.0), Vector3(0.025, 0.85, 1.0), Vector3(-0.025, 0.85, 1.0), Vector3(0.0, 0.59, 1.05), Vector3(0.035, 0.88, 0.85), Vector3(-0.035, 0.72, 1.05), Vector3(0.06, 0.85, 1.0), Vector3(-0.06, 0.85, 1.0), Vector3(0.1, 0.77, 1.05), Vector3(-0.1, 0.87, 0.9), Vector3(0.165, 0.68, 1.0), Vector3(0.25, 0.85, 0.9), Vector3(-0.15, 0.64, 1.05), Vector3(0.0, 0.34, 1.05), Vector3(0.05, 0.91, 0.7), Vector3(-0.05, 0.51, 0.85)]
const ENEMY_VARIANT_BASE_CHANCE: float = 0.08
const ENEMY_MUTE_SAT: float = 0.62
const ENEMY_MUTE_HUE: float = 0.35
const ENEMY_VARIANT_JITTER_HUE: float = 0.035
const ENEMY_VARIANT_JITTER_VAL: float = 0.12
const ENEMY_SIZE_JITTER: float = 0.1
const ENEMY_ANIM_SPEED_JITTER: float = 0.3
const GROUND_DECAL_AREA_PX2: float = 16000.0  # одна декаль пола на столько px² арены
const CAMERA_ZOOM: float = 0.8  # камера дальше (видно больше арены). Рендер в полном разрешении экрана (stretch canvas_items) - дробный зум не рвёт пиксели

# --- Предметы (рюкзак Ларька): плюсы/минусы к статам + особые эффекты ---
# «Обосранные портки Supreme»: шанс, что враг в контакте шарахается от вони и не подходит.
const ITEM_STINKY_PANTS_REPEL_CHANCE: float = 15.0
const SHOP_COMPANION_WEIGHT: int = 4               # питомцы и структуры выпадают в 4 раза чаще обычных предметов
const SHOP_ITEM_CHANCE: float = 0.4                 # шанс, что слот витрины — предмет
const ITEM_REPEL_MAX_PERCENT: float = 35.0
const ITEM_REPEL_RADIUS: float = 46.0               # враги в этом радиусе отлетают от вони
const ITEM_REPEL_PUSH: float = 320.0
const ITEM_THORNS_RADIUS: float = 34.0
const ITEM_EXPLODE_RADIUS: float = 44.0
const ITEM_EXPLODE_DAMAGE: float = 22.0             # * множитель урона
const ITEM_LIFESTEAL_HP: float = 1.0
const ITEM_BURN_DPS: float = 5.0                    # зажигалка: урон в секунду от поджога
const ITEM_BURN_SEC: float = 3.0
const ITEM_BASH_PUSH: float = 360.0                 # лом: сила отбрасывания
const ITEM_STILL_REGEN_SEC: float = 2.0             # бинт: раз в столько секунд на месте лечит
const ITEM_DRUNK_SEC: float = 5.0                   # палёнка: длительность пьянки
const ITEM_DRUNK_ATTACK_BONUS: float = 0.3          # +30% скорости атаки во время пьянки
const ITEM_COMBO_SEC: float = 3.0                   # батарейка: серия живёт столько секунд после убийства
const ITEM_COMBO_MAX_STACKS: int = 6
const ITEM_SLOW_RADIUS: float = 40.0                # доска: враги рядом с бегущим замедляются
const ITEM_SLOW_TICK_SEC: float = 0.25
const ITEM_SLOW_SEC: float = 1.0
const ITEM_STILL_WAIT_SEC: float = 0.4              # сколько надо постоять, чтобы бинт заработал
# tier: 1-4 (цвет рамки), price: цена в говне до роста по волнам, limit: макс. штук (0 — без лимита),
# mods: статы (как у карточек уровня; можно с минусом), fx: coin_bonus/repel/thorns/explode/lifesteal/discount (на штуку)
# --- Комбо предметов: два предмета у героя сливаются в третий при покупке (скрытые, открываются в профиле).
const ITEM_COMBOS: Dictionary = {
	&"combo_smoke": [&"cigarette", &"lighter"],
	&"combo_rotten_lunch": [&"sandwich", &"old_milk"],
	&"combo_stink_set": [&"holey_sock", &"stinky_pants"],
	&"combo_double_head": [&"helmet", &"pot"],
	&"combo_golden_poop": [&"gold_tooth", &"poop_wallet"],
	&"combo_russian_winter": [&"vodka", &"ushanka"],
	&"combo_dacha_defense": [&"bucket_turret", &"bottle_mine"],
	&"combo_friendship": [&"dead_rat", &"stray_dog"],
}
const CURSED_FROM_WAVE: int = 4
const CURSED_SHOP_CHANCE: float = 0.12       # шанс, что товар-предмет в Ларьке - проклятый
const CURSED_HP_DRAIN_SEC: float = 8.0       # портсигар: -1 ХП раз в столько секунд боя

var ITEMS: Dictionary = {
	# Обувь героя = рывок: герой начинает босиком, рывок покупается в Ларьке (у каждого своя пара).
	# limit считает ItemLibrary.max_count: заряды рывка героя (HERO_DASH charges, обычно 1, у шустрых 2).
	&"dash_shoes": {"tier": 1, "price": 16, "limit": 1, "fx": {&"dash": 1.0}},
	# Н12: лотерейный билет - не в рюкзак, стирается в начале следующего Ларька (GameState.scratch_tickets).
	&"lottery_ticket": {"tier": 1, "price": 5, "limit": 0, "fx": {&"lottery": 1.0}},
	&"cigarette": {"tier": 1, "price": 13, "limit": 0, "mods": {&"speed": 8.0, &"max_hp": -2.0}},
	&"sandwich": {"tier": 1, "price": 18, "limit": 0, "mods": {&"max_hp": 8.0, &"dodge": -3.0}},
	&"holey_sock": {"tier": 1, "price": 13, "limit": 0, "mods": {&"dodge": 8.0, &"armor": -1.0}},
	&"pot": {"tier": 1, "price": 16, "limit": 0, "mods": {&"armor": 2.0, &"speed": -3.0}},
	&"energy_can": {"tier": 1, "price": 16, "limit": 0, "mods": {&"attack_speed": 10.0, &"max_hp": -4.0}},
	&"poop_wallet": {"tier": 1, "price": 18, "limit": 0, "fx": {&"coin_bonus": 10.0}},
	&"old_milk": {"tier": 2, "price": 24, "limit": 0, "mods": {&"regen": 4.0, &"damage": -3.0}},
	&"nail_knuckles": {"tier": 2, "price": 28, "limit": 0, "mods": {&"damage": 10.0, &"dodge": -4.0}},
	&"dirty_glasses": {"tier": 2, "price": 24, "limit": 0, "mods": {&"crit": 9.0, &"armor": -1.0}},
	&"junk_magnet": {"tier": 2, "price": 18, "limit": 0, "mods": {&"pickup": 60.0, &"damage": -1.0}},
	&"stinky_pants": {"tier": 2, "price": 30, "limit": 4, "fx": {&"repel": ITEM_STINKY_PANTS_REPEL_CHANCE}},
	&"foil_hat": {"tier": 3, "price": 32, "limit": 0, "mods": {&"dodge": 14.0, &"attack_speed": -4.0}},
	&"shawarma": {"tier": 3, "price": 42, "limit": 0, "mods": {&"max_hp": 14.0, &"regen": 2.0, &"speed": -6.0}},
	&"coupon": {"tier": 3, "price": 28, "limit": 5, "fx": {&"discount": 8.0}},
	&"barbed_wire": {"tier": 3, "price": 30, "limit": 0, "fx": {&"thorns": 10.0}, "mods": {&"armor": 1.0}},
	&"diarrhea": {"tier": 4, "price": 50, "limit": 3, "fx": {&"explode": 24.0}},
	&"bloody_rag": {"tier": 4, "price": 52, "limit": 4, "fx": {&"lifesteal": 9.0}},
	&"dead_rat": {"tier": 1, "price": 28, "limit": 3, "fx": {&"pets": 1.0}},
	&"bucket_turret": {"tier": 2, "price": 36, "limit": 3, "fx": {&"turrets": 1.0}},
	&"ghost_drunk": {"tier": 2, "price": 34, "limit": 2, "fx": {&"ghost_drunk": 1.0}},
	&"ghost_granny": {"tier": 2, "price": 36, "limit": 2, "fx": {&"ghost_granny": 1.0}},
	&"golden_toilet": {"tier": 4, "price": 80, "limit": 1, "mods": {&"damage": 14.0, &"crit": 8.0, &"armor": 2.0, &"speed": -8.0}},
	&"bottle_cap": {"tier": 1, "price": 10, "limit": 0, "mods": {&"armor": 1.0, &"dodge": -1.0}},
	&"gum": {"tier": 1, "price": 11, "limit": 0, "mods": {&"pickup": 35.0, &"speed": -1.0}},
	&"ushanka": {"tier": 1, "price": 15, "limit": 0, "mods": {&"max_hp": 6.0, &"speed": -3.0}},
	&"lighter": {"tier": 1, "price": 20, "limit": 0, "mods": {&"damage": 6.0, &"max_hp": -3.0}, "fx": {&"burn": 15.0}},
	&"plastic_bag": {"tier": 1, "price": 12, "limit": 0, "mods": {&"pickup": 30.0, &"speed": 3.0, &"armor": -1.0}},
	&"rubber_boot": {"tier": 1, "price": 13, "limit": 0, "mods": {&"speed": 8.0, &"dodge": -2.0}},
	&"vodka": {"tier": 2, "price": 26, "limit": 0, "mods": {&"damage": 9.0, &"dodge": -5.0}, "fx": {&"drunk": 6.0}},
	&"hot_dog": {"tier": 2, "price": 25, "limit": 0, "mods": {&"max_hp": 10.0, &"attack_speed": -4.0}},
	&"binoculars": {"tier": 2, "price": 24, "limit": 0, "mods": {&"crit": 9.0, &"speed": -3.0}},
	&"scarf": {"tier": 2, "price": 26, "limit": 0, "mods": {&"armor": 3.0, &"attack_speed": -4.0}},
	&"skateboard": {"tier": 2, "price": 28, "limit": 4, "mods": {&"speed": 10.0, &"armor": -1.0}, "fx": {&"slow_field": 1.0}},
	&"dried_fish": {"tier": 2, "price": 22, "limit": 0, "mods": {&"attack_speed": 10.0, &"dodge": -2.0}},
	&"helmet": {"tier": 3, "price": 40, "limit": 3, "mods": {&"armor": 3.0, &"speed": -5.0}, "fx": {&"block": 1.0}},
	&"bandage": {"tier": 3, "price": 32, "limit": 0, "mods": {&"regen": 4.0, &"damage": -5.0}, "fx": {&"still_regen": 1.0}},
	&"crowbar": {"tier": 3, "price": 42, "limit": 0, "mods": {&"damage": 14.0, &"speed": -6.0}, "fx": {&"bash": 12.0}},
	&"gold_tooth": {"tier": 3, "price": 40, "limit": 0, "mods": {&"crit": 10.0, &"max_hp": -5.0}, "fx": {&"crit_coin": 30.0}},
	&"battery": {"tier": 3, "price": 40, "limit": 0, "mods": {&"attack_speed": 15.0, &"armor": -2.0}, "fx": {&"combo": 4.0}},
	&"crown": {"tier": 4, "price": 75, "limit": 1, "mods": {&"max_hp": 12.0, &"damage": 8.0, &"armor": 1.0, &"dodge": -5.0}, "fx": {&"crown": 15.0}},
	&"junk_backpack": {"tier": 4, "price": 72, "limit": 0, "mods": {&"pickup": 60.0, &"max_hp": 10.0, &"speed": -6.0}, "fx": {&"stash": 30.0}},
	&"bone_club": {"tier": 4, "price": 70, "limit": 0, "mods": {&"damage": 20.0, &"attack_speed": 8.0, &"speed": -10.0}},
	&"stray_dog": {"tier": 2, "price": 34, "limit": 3, "fx": {&"dogs": 1.0}},
	&"bomber_pigeon": {"tier": 2, "price": 36, "limit": 3, "fx": {&"pigeons": 1.0}},
	&"bottle_mine": {"tier": 1, "price": 20, "limit": 4, "fx": {&"mines": 2.0}},
	&"stink_lamp": {"tier": 3, "price": 42, "limit": 2, "fx": {&"lamps": 1.0}},
	&"cart_mortar": {"tier": 3, "price": 46, "limit": 2, "fx": {&"mortars": 1.0}},
	# --- Партия 3: синергии с классами оружия (set_<класс> - считается как ещё одно оружие класса в наборе) и компаньоны.
	&"chef_apron": {"tier": 2, "price": 28, "limit": 2, "mods": {&"max_hp": 3.0}, "fx": {&"set_kitchen": 1.0}},
	&"work_gloves": {"tier": 2, "price": 28, "limit": 2, "mods": {&"armor": 1.0}, "fx": {&"set_household": 1.0}},
	&"bottle_silencer": {"tier": 2, "price": 28, "limit": 2, "mods": {&"crit": 3.0}, "fx": {&"set_guns": 1.0}},
	&"gas_can": {"tier": 2, "price": 26, "limit": 2, "fx": {&"set_fire": 1.0, &"burn": 8.0}},
	&"week_socks": {"tier": 2, "price": 26, "limit": 2, "fx": {&"set_stinky": 1.0, &"repel": 6.0}},
	&"prison_tattoo": {"tier": 2, "price": 28, "limit": 2, "fx": {&"set_prison": 1.0, &"lifesteal": 2.0}},
	&"pigeon_loft": {"tier": 3, "price": 60, "limit": 1, "fx": {&"pigeons": 2.0}},
	&"dog_house": {"tier": 3, "price": 60, "limit": 1, "fx": {&"dogs": 2.0}},
	# --- Проклятые: огромный плюс и мерзкий минус. В Ларьке отдельным шансом с CURSED_FROM_WAVE.
	&"cursed_cigcase": {"tier": 3, "price": 44, "limit": 1, "cursed": true, "mods": {&"damage": 30.0}, "fx": {&"hp_drain": 1.0}},
	&"cursed_teeth": {"tier": 3, "price": 40, "limit": 1, "cursed": true, "mods": {&"attack_speed": 35.0}, "fx": {&"enemy_haste": 15.0}},
	&"cursed_chain": {"tier": 2, "price": 30, "limit": 1, "cursed": true, "mods": {&"armor": 8.0, &"speed": -25.0}},
	&"cursed_wallet": {"tier": 2, "price": 30, "limit": 1, "cursed": true, "mods": {&"max_hp": -8.0}, "fx": {&"coin_bonus": 45.0}},
	&"cursed_voodoo": {"tier": 3, "price": 28, "limit": 1, "cursed": true, "fx": {&"thorns": 22.0, &"dash_cost": 1.0}},
	&"cursed_shawarma": {"tier": 2, "price": 30, "limit": 1, "cursed": true, "mods": {&"max_hp": 20.0}, "fx": {&"no_regen": 1.0}},
	&"cursed_mirror": {"tier": 3, "price": 36, "limit": 1, "cursed": true, "mods": {&"crit": 25.0, &"dodge": -15.0}},
	&"cursed_rat_crown": {"tier": 3, "price": 42, "limit": 1, "cursed": true, "mods": {&"damage": -15.0, &"max_hp": -5.0}, "fx": {&"pets": 3.0}},
	# --- Комбо: не продаются, получаются слиянием двух предметов (Balance.ITEM_COMBOS).
	&"combo_smoke": {"tier": 4, "price": 0, "limit": 1, "combo": true, "mods": {&"damage": 15.0, &"speed": 5.0}, "fx": {&"burn": 25.0}},
	&"combo_rotten_lunch": {"tier": 4, "price": 0, "limit": 1, "combo": true, "mods": {&"max_hp": 20.0, &"regen": 3.0}, "fx": {&"explode": 10.0}},
	&"combo_stink_set": {"tier": 4, "price": 0, "limit": 1, "combo": true, "fx": {&"repel": 35.0, &"thorns": 8.0}},
	&"combo_double_head": {"tier": 4, "price": 0, "limit": 1, "combo": true, "mods": {&"armor": 6.0}, "fx": {&"block": 2.0}},
	&"combo_golden_poop": {"tier": 4, "price": 0, "limit": 1, "combo": true, "fx": {&"coin_bonus": 50.0, &"crit_coin": 40.0}},
	&"combo_russian_winter": {"tier": 4, "price": 0, "limit": 1, "combo": true, "mods": {&"max_hp": 10.0, &"dodge": 10.0}, "fx": {&"drunk": 20.0}},
	&"combo_dacha_defense": {"tier": 4, "price": 0, "limit": 1, "combo": true, "fx": {&"turrets": 2.0, &"mines": 2.0}},
	&"combo_friendship": {"tier": 4, "price": 0, "limit": 1, "combo": true, "mods": {&"damage": 5.0}, "fx": {&"pets": 2.0, &"dogs": 1.0}},
}

# --- Забег ---
const MAX_ENEMIES_ON_SCREEN: int = 500  # CONVENTIONS.md

# --- XP / уровни ---
const XP_LEVEL_FACTOR: float = 1.3      # XP до следующего уровня = FACTOR * (уровень + 3)^2 (как в Brotato, масштаб под наши дропы)
const OUTLINE_ALPHA: float = 0.45                 # прозрачность обводки персонажей (тоньше на вид)
const OUTLINE_LOW_HP_COLOR: Color = Color(1.0, 0.93, 0.0)   # мало ХП — моча
const OUTLINE_FULL_HP_COLOR: Color = Color(1.0, 0.0, 0.2)   # полное ХП — красный
const OUTLINE_HP_CURVE: float = 2.0
const LEVEL_UP_CHOICES: int = 4
# Статы при повышении уровня (Brotato): значения по тирам I-IV.
var STAT_VALUES: Dictionary = {
	&"max_hp": [3.0, 6.0, 9.0, 12.0],
	&"regen": [2.0, 3.0, 4.0, 5.0],
	&"damage": [5.0, 8.0, 12.0, 16.0],
	&"attack_speed": [5.0, 10.0, 15.0, 20.0],
	&"speed": [3.0, 6.0, 9.0, 12.0],
	&"armor": [1.0, 2.0, 3.0, 4.0],
	&"dodge": [3.0, 6.0, 9.0, 12.0],
	&"pickup": [15.0, 30.0, 45.0, 60.0],
	&"crit": [3.0, 5.0, 7.0, 9.0],
}
const STAT_TIER2_CHANCE_PER_LEVEL: float = 0.04    # шанс II-тира на карточку = (ур-1)*это, до 0.5
const STAT_TIER3_CHANCE_PER_LEVEL: float = 0.025   # III-тир = (ур-5)*это, до 0.3
const STAT_TIER4_CHANCE_PER_LEVEL: float = 0.01    # IV-тир = (ур-15)*это, до 0.1
const STAT_GUARANTEED_TIER: Dictionary = {5: 2, 10: 3, 15: 3, 20: 3}  # гарантированный минимум тира по уровню; с 25-го каждый 5-й — IV
# --- Оружие и Ларёк (Brotato) ---
# Открытие оружия (как в Brotato): без записи - доступно сразу. kind - счётчик профиля, need - порог, text - подсказка.
const WEAPON_UNLOCK: Dictionary = {
	&"frying_pan": {"kind": &"deaths", "need": 1},
	&"bottle": {"kind": &"deaths", "need": 2},
	&"rolling_pin": {"kind": &"coins", "need": 300},
	&"pipe_gun": {"kind": &"kills", "need": 400},
	&"spray_can": {"kind": &"kills", "need": 1000},
	&"rotten_cheese": {"kind": &"wins", "need": 1},
	&"crossbow": {"kind": &"coins", "need": 1500},
	&"mosin": {"kind": &"wins", "need": 2},
	&"shiv": {"kind": &"deaths", "need": 4},
	&"shovel": {"kind": &"wins", "need": 3},
	&"blowtorch": {"kind": &"coins", "need": 3000},
	&"syringe": {"kind": &"kills", "need": 2000},
	&"tin_bomb": {"kind": &"coins", "need": 6000},
	&"extension_cord": {"kind": &"kills", "need": 3000},
}
const WEAPON_SLOTS: int = 6
const WEAPON_TIER_DAMAGE: Array[float] = [1.0, 1.35, 1.7, 2.15, 2.7]      # множитель урона по тирам I-IV, 5 = ЭВОЛЮЦИЯ
const WEAPON_TIER_COOLDOWN: Array[float] = [1.0, 0.92, 0.85, 0.75, 0.65]  # множитель паузы между атаками
# Эволюции: оружие IV тира + предмет в рюкзаке = эволюция (тир 5, золото, своё имя, прибавки к свойствам поверх IV).
const WEAPON_EVOLUTIONS: Dictionary = {
	&"mop": {"item": &"week_socks", "name": "ВОНЮЧИЙ ТАЙФУН", "props": {"arc_deg": 175.0, "reach": 10.0}},
	&"slingshot": {"item": &"bottle_cap", "name": "ПУЛЕМЁТ КРЫШЕК", "props": {"ricochets": 2}},
	&"lighter": {"item": &"gas_can", "name": "ОГНЕМЁТ ИЗ ЗАЖИГАЛКИ", "props": {"burn_duration": 3.0, "pellets": 2}},
	&"sock": {"item": &"holey_sock", "name": "НОСОК СМЕРТИ", "props": {"radius": 40.0}},
	&"mosin": {"item": &"binoculars", "name": "СНАЙПЕР С ПОМОЙКИ", "props": {"pierce": 5}},
	&"extension_cord": {"item": &"battery", "name": "ЛЭП", "props": {"chain_jumps": 6}},
}
# Классы оружия (как в Brotato): у оружия 1-2 класса. За 2..6 оружий одного класса в слотах - бонус набора (копии считаются).
const WEAPON_CLASSES: Dictionary = {
	&"lighter": [&"fire"], &"sock": [&"stinky"], &"slingshot": [&"guns"], &"laser_pointer": [&"guns"],
	&"mop": [&"household", &"stinky"], &"slipper": [&"fire"], &"condensed_milk": [&"kitchen"],
	&"pipe_gun": [&"guns"], &"crossbow": [&"guns"], &"frying_pan": [&"kitchen"], &"rolling_pin": [&"kitchen"],
	&"rotten_cheese": [&"stinky", &"kitchen"], &"spray_can": [&"fire", &"stinky"], &"bottle": [&"prison", &"guns"],
	&"mosin": [&"guns"], &"plunger": [&"household", &"stinky"], &"shiv": [&"prison"], &"shovel": [&"household"],
	&"blowtorch": [&"fire", &"household"], &"syringe": [&"prison"], &"tin_bomb": [&"fire", &"household"],
	&"extension_cord": [&"household", &"fire"],
}
# Бонус набора: "mod" - стат (как у предметов) или "fx" - эффект; values - за 2, 3, 4, 5, 6 оружий класса.
const WEAPON_CLASS_BONUS: Dictionary = {
	&"kitchen": {"mod": &"max_hp", "values": [2.0, 4.0, 6.0, 9.0, 12.0]},
	&"household": {"mod": &"armor", "values": [1.0, 1.0, 2.0, 3.0, 4.0]},
	&"guns": {"mod": &"crit", "values": [7.0, 12.0, 17.0, 22.0, 28.0]},
	&"fire": {"fx": &"burn", "values": [5.0, 10.0, 15.0, 20.0, 25.0]},
	&"stinky": {"fx": &"repel", "values": [3.0, 6.0, 9.0, 12.0, 15.0]},
	&"prison": {"fx": &"lifesteal", "values": [3.0, 6.0, 9.0, 12.0, 15.0]},
}
# Тир меняет не только урон и паузу: прибавка к свойству оружия на тирах I-IV (к значению из WEAPONS).
const WEAPON_TIER_PROPS: Dictionary = {
	&"lighter": {"burn_duration": [0.0, 0.5, 1.0, 1.5]},
	&"sock": {"radius": [0.0, 8.0, 16.0, 26.0]},
	&"slingshot": {"ricochets": [0, 1, 1, 2]},
	&"laser_pointer": {"beam_half_width": [0.0, 1.0, 2.0, 3.0]},
	&"mop": {"arc_deg": [0.0, 15.0, 30.0, 45.0], "reach": [0.0, 4.0, 8.0, 12.0]},
	&"slipper": {"aoe_radius": [0.0, 6.0, 12.0, 20.0]},
	&"condensed_milk": {"slow_duration": [0.0, 0.5, 1.0, 1.5], "pierce": [0, 0, 1, 1]},
	&"pipe_gun": {"pellets": [0, 1, 2, 3]},
	&"crossbow": {"pierce": [0, 1, 2, 3]},
	&"frying_pan": {"knockback": [0.0, 60.0, 120.0, 200.0], "arc_deg": [0.0, 10.0, 20.0, 30.0]},
	&"rolling_pin": {"reach": [0.0, 4.0, 8.0, 12.0]},
	&"rotten_cheese": {"radius": [0.0, 8.0, 16.0, 26.0]},
	&"spray_can": {"proj_life": [0.0, 0.04, 0.08, 0.12]},
	&"bottle": {"ricochets": [0, 1, 2, 3]},
	&"mosin": {"pierce": [0, 1, 2, 4]},
	&"plunger": {"knockback": [0.0, 60.0, 120.0, 200.0]},
	&"shiv": {"arc_deg": [0.0, 10.0, 20.0, 30.0]},
	&"shovel": {"arc_deg": [0.0, 15.0, 30.0, 45.0]},
	&"blowtorch": {"pierce": [0, 1, 1, 2]},
	&"syringe": {"burn_duration": [0.0, 1.0, 2.0, 3.0], "pierce": [0, 0, 1, 1]},
	&"tin_bomb": {"aoe_radius": [0.0, 6.0, 12.0, 20.0]},
	&"extension_cord": {"chain_jumps": [0, 1, 2, 3]},
}
var WEAPON_PRICE: Dictionary = {&"lighter": 22, &"sock": 24, &"slingshot": 22, &"mop": 26, &"laser_pointer": 24, &"slipper": 30, &"condensed_milk": 22,
		&"pipe_gun": 26, &"crossbow": 30, &"frying_pan": 24, &"rolling_pin": 20, &"rotten_cheese": 26, &"spray_can": 24, &"bottle": 22, &"mosin": 31,
		&"plunger": 22, &"shiv": 18, &"shovel": 30, &"blowtorch": 28, &"syringe": 24, &"tin_bomb": 30, &"extension_cord": 28}
const PERK_PRICE: Dictionary = {&"speed": 14, &"regen": 16, &"double_shot": 30, &"loot_goblin": 12}
const SHOP_MAX_SAME: int = 2
const SHOP_DUPLICATE_REROLLS: int = 6
const SHOP_SLOTS: int = 4
const SHOP_PRICE_TIER_MULT: Array[float] = [1.0, 1.8, 3.8, 6.8, 10.0]
var COIN_PER_XP: float = 0.5   # (плейтест 2: на 0.5 и толстых врагах к 5-й волне 1 предмет)  сколько говна даёт 1 XP (было 1.3 -> 0.6 -> 0.5: к 15-й волне копилось 8000 - скупал всё)
const SHOP_PRICE_WAVE_QUAD: float = 0.0035     # + это * волна^2: поздно доход 800+/волну (плейтест 4) - цены догоняют
const SHOP_PRICE_WAVE_GROWTH: float = 0.09   # (плейтест 3: при 0.25 рогатка II на 4-й волне стоила 88 при доходе ~45 за волну)          # цена *(1 + это * волна)
const SHOP_WEAPON_CHANCE: float = 0.45              # шанс, что слот — оружие (предмет — SHOP_ITEM_CHANCE, иначе перк)
const SHOP_TIER2_PER_WAVE: float = 0.05             # II-тир: (волна-1)*это, до 0.5
const SHOP_TIER3_PER_WAVE: float = 0.03             # III-тир: (волна-3)*это, до 0.35
const SHOP_TIER4_PER_WAVE: float = 0.015            # IV-тир: (волна-7)*это, до 0.2
const RECYCLE_FRACTION: float = 0.35                # возврат говна за переработку
const REROLL_BASE_COST: int = 3
const REROLL_WAVE_FACTOR: float = 0.6               # + волна * это
const REROLL_STEP_COST: int = 2                     # + за каждый реролл в эту волну
const ARMOR_MIN_FACTOR: float = 0.45                # броня режет урон не больше чем на 55%
const ARMOR_K: float = 15.0                         # урон *= K/(K+броня)
const DODGE_MAX_PERCENT: float = 60.0
const AFTER_RUN_SPEED_MULT: float = 1.0     # после победы к воротам - базовая скорость, без статов и погоды
const MOVE_SPEED_MIN_MULT: float = 0.45     # скорость героя не ниже 45% от базовой, как ни обвешайся
const COIN_BONUS_MAX: float = 0.5           # бонусы «+% говна» вместе не больше +50%
const HIT_COINS_WAVE_BASE: int = 5          # говно с попаданий (крит-зуб, ворюга): за волну не больше BASE + PER_WAVE * волна
const HIT_COINS_PER_WAVE: int = 1
const CRIT_MAX_PERCENT: float = 100.0       # больше 100% крита не бывает
const ITEM_LIMIT_DEFAULT: int = 4           # предмет без своего предела - не больше стольких штук
const ITEM_LIMIT_COMPANION: int = 3         # компаньоны (крысы, псы, голуби, турели, мины...) - не больше стольких
const PERK_DOUBLE_SHOT_MAX_STACKS: int = 2   # было 3: +3 снаряда к каждому из 6 стволов = дождь из пуль, ничего не видно
## Сколько компаньонов каждого вида может быть на поле, из всех источников вместе (предметы, комбо, проклятые).
## Плейтест: 9 крыс, 5 псов, 3 турели и 2 миномёта - экран превратился в кашу.
const COMPANION_CAPS: Dictionary = {&"pets": 3, &"dogs": 2, &"pigeons": 2, &"mines": 3, &"lamps": 2, &"mortars": 2, &"turrets": 2, &"ghost_drunk": 2}
const LOOT_GOBLIN_MAX_STACKS: int = 3
const PARTICLE_CROWD: int = 30             # врагов больше - брызги и ошмётки вдвое реже
const PARTICLE_LIMIT: int = 300            # потолок живых частиц на экране (ползунок «Импакт» его не поднимает)
const SPLAT_GROW_SEC: float = 0.22          # лужа расползается, а не появляется готовым пятном
# Серия убийств живёт, пока не получил урон (или KILL_CHAIN_WINDOW секунд без убийств). Ступени: [убийств, +урон, +говно, враги сильнее (хп; скорость и урон вдвое меньше)].
# Чем длиннее серия, тем выгоднее и тем злее враги: иногда стоит подставиться и сбросить её.
const KILL_CHAIN_TIERS: Array = [[10, 0.10, 0.0, 0.08], [25, 0.20, 0.10, 0.18], [50, 0.35, 0.20, 0.32], [100, 0.50, 0.30, 0.50]]
const CHAIN_EXTRA_GROUP_FROM_TIER: int = 2   # со 2-й ступени (25+) на поле лезет дополнительная группа
const CHAIN_EXTRA_GROUP_SEC: float = 7.0
const WAVE_INTRA_HP: float = 0.30           # к концу волны враги на 30% крепче, чем в начале (усложнение внутри волны)
const WAVE_INTRA_SPEED: float = 0.10
const KILL_CHAIN_WINDOW: float = 8.0      # убийства в этом окне складываются в серию с надписями
const MEAT_WEAPONS: Array[StringName] = [&"mop", &"frying_pan", &"rolling_pin", &"plunger", &"shiv", &"shovel"]
const BOSS_SILENCE_SEC: float = 1.15       # тишина перед выходом босса: музыка уходит, остаётся только рёв
const BOSS_ALARM_SEC: float = 1.0           # красная тревога по краям экрана при выходе элиты/босса
const PICKUP_ARC_STRENGTH: float = 0.85     # насколько сильно XP уходит в сторону дугой перед героем
const FIRE_LOOP_SEC: float = 2.0
const FIRE_FPS: float = 60.0
const FIRE_CELL: Vector2i = Vector2i(16, 24)
const FIRE_PIVOT: Vector2 = Vector2(8.0, 20.0)
const FIRE_SHEET_COLS: int = 20
const FIRE_FLICKER_TURNS: int = 6
const FIRE_WIDTH_TURNS: int = 7
const FIRE_LEAN_TURNS: int = 4
const FIRE_SMOKE_TURNS: int = 1
const FIRE_SPARK_TURNS: int = 4
const CHATTER_GAP_SEC: float = 1.2          # мелкие реплики в мире - не чаще
const CHATTER_MAX_ENEMIES: int = 12        # больше врагов на поле - мелкие реплики молчат
const DMG_NUMBER_MAX: int = 10
const DMG_NUMBER_MAX_CRIT: int = 5
const DMG_NUMBER_SIZE: int = 19
const DMG_NUMBER_CRIT_SIZE: int = 20
const DMG_NUMBER_OUTLINE: int = 7
const DMG_NUMBER_COLOR: Color = Color(1.0, 1.0, 1.0)
const DMG_NUMBER_CRIT_COLOR: Color = Color(1.0, 0.9, 0.12)
const DMG_NUMBER_CRIT_OUTLINE: Color = Color(0.2, 0.0, 0.02)
const DMG_NUMBER_BURST_HEIGHT: float = 3.0
const DMG_NUMBER_BURST_GRID: Vector2i = Vector2i(4, 4)
const DMG_NUMBER_BURST_ALPHA: float = 0.65
const DMG_NUMBER_ALPHA: float = 0.375
const DMG_NUMBER_CRIT_ALPHA: float = 0.375
const DMG_NUMBER_BURST_PRIORITY: int = 18
const DMG_NUMBER_CLUSTER: float = 24.0
const DMG_NUMBER_CRIT_CLUSTER: float = 56.0
const DMG_NUMBER_EDGE_FADE: float = 0.5
const DMG_NUMBER_LIFT: float = 26.0
const DMG_NUMBER_SPREAD: float = 5.0
const DMG_NUMBER_RISE: float = 13.0
const DMG_NUMBER_SEC: float = 0.55
const DMG_NUMBER_CRIT_SEC: float = 0.75
const DMG_NUMBER_POP: float = 1.3
const DMG_NUMBER_CRIT_POP: float = 1.4
const DMG_NUMBER_POP_SEC: float = 0.16
const DMG_NUMBER_MERGE_MS: int = 300
const POPUP_MAX_ALIVE: int = 14             # цифр урона на экране одновременно (было 45 - врагов не видно)
const CRIT_DAMAGE_MULT: float = 2.0
const REGEN_HP_PER_POINT: float = 0.6               # хп за интервал на 1 очко регена
const BIN_COUNT_BASE: int = 2                       # мусорных баков на волну
const BIN_COUNT_WAVES_PER_EXTRA: int = 4            # +1 бак за столько волн
const BIN_VARIANTS: int = 4                         # видов бака с разной начинкой
const BIN_LEVEL_CHANCE: float = 0.15
const BIN_LEVEL_DROPS: int = 8
const BIN_LEVEL_DROP_VALUE: int = 3
const BIN_LEVEL_SCATTER: float = 30.0
const BIN_HEAL_CHANCE: float = 0.45
const BIN_HEAL_HP: float = 5.0
const WORLD_BAR_SIZE: Vector2 = Vector2(48.0, 8.0)
const WORLD_BAR_NOTCHES: int = 5
const WORLD_BAR_FONT: int = 16
const WORLD_BAR_DEPTH: int = 30
const BIN_BAR_LIFT: float = 56.0
const BIN_BAR_COLOR: Color = Color(0.86, 0.12, 0.1)
const STASH_BAR_LIFT: float = 46.0
const STASH_BAR_COLOR: Color = Color(0.97, 0.86, 0.1)
const PILE_BAR_LIFT: float = 46.0
const PILE_BAR_COLOR: Color = Color(0.3, 0.92, 0.12)
const HEALER_RADIUS: float = 60.0
const HEALER_INTERVAL_SEC: float = 2.5
const HEALER_FRACTION: float = 0.15
const EGG_HATCH_SEC: float = 5.0
const MAMKA_SPAWN_COUNT: int = 3
const GLUTTON_EAT_RADIUS: float = 140.0
const GLUTTON_GROW_STEP: float = 0.08
const GLUTTON_MAX_SCALE: float = 1.9

# --- Враги: hp, damage, speed, xp, coins (GDD) ---
var ENEMIES: Dictionary = {
	&"squid_gopnik": {"hp": 40.0, "damage": 2.0, "speed": 68.0, "xp": 2, "coins": 1},
	&"microbe": {"hp": 60.0, "damage": 1.2, "speed": 40.0, "xp": 3, "coins": 1},
	&"npc_bot": {"hp": 32.0, "damage": 1.6, "speed": 50.0, "xp": 2, "coins": 1},
	&"cockroach": {"hp": 9.0, "damage": 1.2, "speed": 100.0, "xp": 1, "coins": 2},
	&"wifi_ghost": {"hp": 50.0, "damage": 2.4, "speed": 70.0, "xp": 4, "coins": 2, "flying": true},
	# Враги Шага 4 (поведение как в Brotato): group_mult — множитель размера группы.
	&"chaser": {"hp": 8.0, "damage": 0.8, "speed": 70.0, "speed_growth_max": 1.18, "xp": 1, "coins": 1, "radius": 5.0, "group_mult": 1.0, "flying": true},
	&"charger": {"hp": 50.0, "damage": 2.0, "speed": 70.0, "xp": 3, "coins": 1, "radius": 15.0, "group_mult": 0.7,
			"brain": "res://scripts/enemies/brains/charger_brain.gd"},
	&"spitter": {"hp": 34.0, "damage": 2.0, "speed": 60.0, "xp": 3, "coins": 1, "radius": 7.0, "group_mult": 1.0,
			"brain": "res://scripts/enemies/brains/spitter_brain.gd"},
	&"bruiser": {"hp": 170.0, "damage": 2.5, "speed": 55.0, "xp": 8, "coins": 3, "radius": 13.0, "group_mult": 0.3},
	&"looter": {"hp": 90.0, "damage": 1.0, "speed": 85.0, "xp": 25, "coins": 10, "radius": 7.0, "group_mult": 0.0,
			"brain": "res://scripts/enemies/brains/looter_brain.gd"},
	# Враги Шага 4б (Brotato: healer, slasher egg, spawner, gobbler, tree).
	&"healer": {"hp": 36.0, "damage": 1.0, "speed": 55.0, "xp": 4, "coins": 1, "radius": 7.0, "group_mult": 0.4,
			"brain": "res://scripts/enemies/brains/healer_brain.gd"},
	&"egg": {"hp": 24.0, "damage": 0.0, "speed": 0.0, "xp": 2, "coins": 0, "radius": 6.0, "group_mult": 0.3, "contact": false,
			"brain": "res://scripts/enemies/brains/egg_brain.gd"},
	&"mamka": {"hp": 140.0, "damage": 1.6, "speed": 45.0, "xp": 6, "coins": 2, "radius": 12.0, "group_mult": 0.25,
			"brain": "res://scripts/enemies/brains/mamka_brain.gd"},
	&"glutton": {"hp": 60.0, "damage": 1.6, "speed": 70.0, "xp": 5, "coins": 2, "radius": 8.0, "group_mult": 0.4,
			"brain": "res://scripts/enemies/brains/glutton_brain.gd"},
	# Хитрые враги (идея 5): телепорт, щит, зеркало.
	&"blinker": {"hp": 30.0, "damage": 1.6, "speed": 62.0, "xp": 4, "coins": 1, "radius": 7.0, "group_mult": 0.35,
			"brain": "res://scripts/enemies/brains/blinker_brain.gd"},
	&"shield_bearer": {"hp": 70.0, "damage": 2.0, "speed": 52.0, "xp": 5, "coins": 2, "radius": 8.0, "group_mult": 0.3,
			"brain": "res://scripts/enemies/brains/shield_brain.gd"},
	&"mirror": {"hp": 55.0, "damage": 1.6, "speed": 45.0, "xp": 5, "coins": 2, "radius": 9.0, "group_mult": 0.2,
			"brain": "res://scripts/enemies/brains/mirror_brain.gd"},
	&"thief": {"hp": 26.0, "damage": 0.0, "speed": 78.0, "xp": 2, "coins": 1, "radius": 7.0, "group_mult": 0.0, "contact": false,
			"brain": "res://scripts/enemies/brains/thief_brain.gd"},
	&"trash_bin": {"hp": 40.0, "damage": 0.0, "speed": 0.0, "xp": 6, "coins": 0, "radius": 18.0, "group_mult": 0.0,
			"contact": false, "neutral": true, "brain": "res://scripts/enemies/brains/bin_brain.gd"},
	# Босс-заглушка Шага 3 (особое поведение — позже); radius — размер тела в px.
	&"boss_mega_hamster": {"hp": 600.0, "damage": 5.0, "speed": 35.0, "xp": 30, "coins": 20, "radius": 28.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_hamster_brain.gd"},
	&"boss_zakhar": {"hp": 900.0, "damage": 4.0, "speed": 45.0, "xp": 40, "coins": 25, "radius": 30.0, "anim_rows": 6,
			"brain": "res://scripts/enemies/brains/boss_zakhar_brain.gd"},
	&"boss_rat_queen": {"hp": 650.0, "damage": 5.0, "speed": 45.0, "xp": 30, "coins": 20, "radius": 26.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_rat_queen_brain.gd"},
	&"boss_roach_king": {"hp": 620.0, "damage": 5.0, "speed": 50.0, "xp": 30, "coins": 20, "radius": 24.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_roach_brain.gd"},
	&"boss_trash_golem": {"hp": 1100.0, "damage": 6.0, "speed": 32.0, "xp": 40, "coins": 25, "radius": 34.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_golem_brain.gd"},
	&"boss_pigeon_papa": {"hp": 850.0, "damage": 5.0, "speed": 48.0, "xp": 40, "coins": 25, "radius": 28.0, "anim_rows": 5, "flying": true,
			"brain": "res://scripts/enemies/brains/boss_pigeon_brain.gd"},
	&"boss_mother_in_law": {"hp": 900.0, "damage": 5.0, "speed": 40.0, "xp": 40, "coins": 25, "radius": 26.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_mil_brain.gd"},
	&"boss_uk": {"hp": 950.0, "damage": 4.0, "speed": 34.0, "xp": 40, "coins": 25, "radius": 28.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_uk_brain.gd"},
	&"boss_blue_whale": {"hp": 1000.0, "damage": 5.0, "speed": 30.0, "xp": 40, "coins": 25, "radius": 34.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_whale_brain.gd"},
	&"boss_minion": {"hp": 700.0, "damage": 3.0, "speed": 70.0, "xp": 40, "coins": 25, "radius": 22.0, "anim_rows": 5,
			"brain": "res://scripts/enemies/brains/boss_minion_brain.gd"},
}

# --- Погода волны (идея 6): модификатор, который выпадает сам (без кучи и рулетки) и уходит в конце волны ---
# tint - цвет пола; fx - частицы; остальное - множители (1.0 = как обычно). Всё в меру: погода про настроение, не про смерть.
const SEASON_ORDER: Array[StringName] = [&"summer", &"autumn", &"winter", &"spring"]
const SEASONS: Dictionary = {
	&"summer": {"name": "ЛЕТО: ЖАРИЩА", "line": "ВСЕ ПЛАВЯТСЯ И ТЕРЯЮТ ХП. ТЫ ТОЖЕ",
			"tint": Color(1.14, 0.95, 0.74), "fx": "heat", "world": Color(1.0, 0.92, 0.78), "enemy_speed": 0.93, "player_speed": 0.94},
	&"autumn": {"name": "ОСЕНЬ: СЛЯКОТЬ", "line": "ЛЬЁТ ДОЖДЬ, В ЛУЖАХ ВСЕ ВЯЗНУТ",
			"tint": Color(1.0, 0.84, 0.66), "fx": "rain", "world": Color(0.9, 0.9, 0.92)},
	&"winter": {"name": "ЗИМА: ДУБАК", "line": "СНЕГ И СУГРОБЫ. ВРАГИ В ШУБАХ - ТОЛЩЕ",
			"tint": Color(0.78, 0.9, 1.18), "fx": "snow", "world": Color(0.82, 0.9, 1.0), "enemy_hp": 1.06},
	&"spring": {"name": "ВЕСНА: ВСЁ ТАЕТ", "line": "ВЫТАЯЛИ ПОДСНЕЖНИКИ. ВРАГИ ОТ ГОРМОНОВ ЗЛЕЕ",
			"tint": Color(0.84, 1.0, 0.88), "fx": "petal", "world": Color(0.9, 0.98, 0.9), "enemy_damage": 1.08},
}
const SEASON_WAVE_CHANCE: float = 0.22   # шанс погоды на обычной волне
const SEASON_FROM_WAVE: int = 2           # с какой волны может выпасть
# Помехи погоды на поле (WeatherHazards)
const PUDDLE_EVERY_SEC: float = 2.2      # осень: новая лужа
const PUDDLE_MAX: int = 14
const PUDDLE_RADIUS: float = 14.0
const PUDDLE_SLOW: float = 0.7           # множитель скорости в луже (герой и враги)
const DRIFT_EVERY_SEC: float = 2.6       # зима: новый сугроб (растёт 3 с)
const DRIFT_MAX: int = 12
const DRIFT_RADIUS: float = 13.0
const DRIFT_SLOW: float = 0.45           # в сугробе еле ползёшь
const DRIFT_GROW_SEC: float = 3.0
const HEAT_TICK_SEC: float = 5.0         # лето: раз в столько жара кусает
const HEAT_PLAYER_DAMAGE: float = 1.0    # героя - на 1 ХП, но не ниже HEAT_PLAYER_MIN_HP
const HEAT_PLAYER_MIN_HP: float = 5.0
const HEAT_ENEMY_FRACTION: float = 0.04  # врагов - долю макс. ХП (не добивает)
const SNOWDROP_EVERY_SEC: float = 6.0    # весна: вытаял подснежник
const SNOWDROP_MAX: int = 4
const SNOWDROP_COINS: int = 4
const SNOWDROP_HEAL: float = 3.0
const SNOWDROP_PICK_RADIUS: float = 12.0
const SEASON_FX_MAX: int = 55          # частиц погоды на экране одновременно (мало - чтобы не каша)
const SEASON_FX_ALPHA: float = 0.75

# --- Живое кладбище (идея 11): что вырастает на могиле героя по числу его смертей ---
const GRAVE_MUSHROOM_DEATHS: Array[int] = [1, 3, 6, 10]   # по грибу за каждый порог
const GRAVE_FLY_DEATHS: Array[int] = [5, 12, 25]           # по мухе
const GRAVE_MONUMENT_MIN: int = 5                          # памятник из говна - самому дохлому, если сдох хотя бы столько

# --- Н7: бутылки-гранаты на поле (пнул на ходу - бахнула) ---
const BOTTLE_FROM_WAVE: int = 2
const BOTTLE_EVERY_SEC: float = 9.0
const BOTTLE_MAX: int = 3
const BOTTLE_KICK_RADIUS: float = 9.0
const BOTTLE_KICK_SPEED: float = 230.0
const BOTTLE_FLY_SEC: float = 0.6
const BOTTLE_DAMAGE: float = 22.0
const BOTTLE_DAMAGE_PER_WAVE: float = 0.12   # +12% урона за волну
const BOTTLE_RADIUS: float = 34.0
const BOTTLE_SELF_RADIUS: float = 18.0       # стоял ближе - автогол
const BOTTLE_SELF_DAMAGE: float = 3.0

# --- Н12: лотерея. Шансы исходов: пусто / мелочь / предмет / джекпот ---
const TICKET_FROM_WAVE: int = 2
const TICKET_SHOP_CHANCE: float = 0.07
const TICKET_PRICE_FIXED: bool = true         # цена 5 говна не растёт с волной
const TICKET_ODDS: Array[float] = [0.62, 0.30, 0.07, 0.01]   # пусто, мелочь, предмет, джекпот (было 60% пусто - игрок не видел толку)
const TICKET_SMALL: Vector2i = Vector2i(5, 15)
const TICKET_JACKPOT: int = 100

# --- Н13: карта «Помойка+»: штамп за каждые CARD_STAMP_COINS потраченного говна, полная карта -
# следующий Ларёк с бесплатным рероллом и скидкой CARD_DISCOUNT ---
const CARD_STAMP_COINS: int = 40
const CARD_STAMPS: int = 5
const CARD_DISCOUNT: float = 10.0

# --- Н21: щипач (в меру: не больше одного за волну) ---
const THIEF_FROM_WAVE: int = 4
const THIEF_CHANCE: float = 0.35         # шанс, что в обычной волне придёт щипач
const THIEF_SPAWN_AT: Vector2 = Vector2(8.0, 20.0)   # секунда волны, когда появится
const THIEF_STEAL_SEC: float = 12.0       # сколько ворует, потом удирает
const THIEF_MAX_STEAL: int = 15           # полный мешок - удирает раньше
const THIEF_SEE_RADIUS: float = 220.0

# --- Н30: граффити о прошлых смертях на краю арены ---
const GRAFFITI_ALPHA: float = 0.45  # одно бледное граффити на месте прошлой смерти
const GRAFFITI_KEEP: int = 20      # сколько хранится в профиле

# --- Режимы (Н32, Н33) ---
const MODE_ENDLESS_ELITE_FROM: int = 6       # бесконечная помойка: элита каждую 3-ю волну с этой
const CLOSED_WEAPON_EVERY: int = 3           # ларёк закрыт: каждая 3-я волна - оружие в подарок
const CLOSED_STASH_MULT: float = 3.0         # ларёк закрыт: заначек втрое больше
const DUEL_WAVES: int = 5                    # битва героев: столько волн в раунде у каждого игрока

# --- Н16: пёс-спутник ---
const STRAY_FROM_WAVE: int = 5
const STRAY_CHANCE: float = 0.05         # шанс встретить бездомного пса за волну (пока пса нет)
const STRAY_ADOPT_SEC: float = 3.0       # постой рядом - пойдёт за тобой
const KENNEL_DOG_HEIGHT: float = 76.0
const KENNEL_DOG_AT: Vector2 = Vector2(176.0, 188.0)
const DOG_MAX_LEVEL: int = 10
const DOG_FEED_BASE: int = 3             # цена уровня в костях: BASE + уровень * STEP
const DOG_FEED_STEP: int = 2
const DOG_LEVEL_DAMAGE: float = 0.15     # +15% укуса за уровень
const DOG_LEVEL_SPEED: float = 0.04
const DOG_BONE_SEC: float = 24.0         # раз в столько (минус 5% за уровень) пёс приносит кость
const DOG_WEAR_DROP_CHANCE: float = 0.4  # шанс шмотки для пса после победы
const DOG_WEAR: Array[String] = ["collar", "bandana", "cap", "cloak", "glasses", "bow"]
const DOG_WEAR_NAMES: Dictionary = {"collar": "ОШЕЙНИК С ШИПАМИ", "bandana": "БАНДАНА", "cap": "КЕПКА НАЗАД",
		"cloak": "ПЛАЩ СУПЕРПСА", "glasses": "ТЁМНЫЕ ОЧКИ", "bow": "БАНТИК"}
const DOG_NAMES: Array[String] = ["ШАРИК", "БУБЛИК", "ГОВНОХВОСТ", "ТУЗИК", "ПОМОЕЧНИК", "БОБИК", "ЖУЧКА", "КОТЛЕТА", "ДРУЖОК", "ВОНЮЧКА"]

# --- Н17: записки от бомжей ---
const QUEST_COUNT: int = 3

# --- Хитрые враги ---
const BLINKER_INTERVAL_SEC: float = 3.2      # как часто глючный бомж прыгает
const BLINKER_WARN_SEC: float = 0.6          # метка на земле до прыжка (успеть отойти)
const BLINKER_RANGE: float = 150.0           # прыгает, только если игрок ближе
const BLINKER_LAND_DIST: Vector2 = Vector2(34.0, 52.0)   # куда приземлиться: столько от игрока
const SHIELD_TURN_DEG: float = 75.0          # скорость поворота крышки, град/с (обойди сбоку - и он твой)
const SHIELD_ARC_DEG: float = 55.0           # полуугол, в котором крышка держит удар
const SHIELD_BLOCK: float = 0.2              # доля урона, проходящая через крышку
const MIRROR_OFF_SEC: float = 2.6            # зеркало мутное (бей)
const MIRROR_ON_SEC: float = 1.4             # зеркало блестит: урон не проходит, отражает осколки
const MIRROR_WARN_SEC: float = 0.35          # мигает перед блеском
const MIRROR_SHARD_DAMAGE: float = 2.5
const MIRROR_SHARD_SPEED: float = 110.0
const MIRROR_SHARD_GAP_SEC: float = 0.3      # не чаще осколка за столько

# --- Боссы (GDD) ---
const BOSS_MEGA_HAMSTER_SPAWN_SEC: float = 300.0
const BOSS_MEGA_HAMSTER_SPLIT_COUNT: int = 8  # микробов при смерти
const HAMSTER_ATTACK_INTERVAL_SEC: float = 2.2   # пауза между атаками (в ярости ×0.65 — на <50% HP)
const HAMSTER_CAST_SEC: float = 0.5              # замах = один цикл анимации (4 кадра по 8 fps)
const HAMSTER_SEED_DAMAGE: float = 7.5
const HAMSTER_SEED_SPEED: float = 130.0
const HAMSTER_SEED_FAN_DEG: float = 20.0         # веер из пяти семечек
const HAMSTER_SLAM_SEEDS: int = 12               # ударная волна: кольцо семечек
const HAMSTER_SLAM_SPEED: float = 95.0
const HAMSTER_ROLL_SPEED: float = 230.0
const HAMSTER_ROLL_SEC: float = 1.4
const BOSS_UNCLE_VITYA_SPAWN_SEC: float = 600.0
const BOSS_UNCLE_VITYA_AURA_RADIUS: float = 100.0
const BOSS_UNCLE_VITYA_AURA_DPS: float = 2.0
const BOSS_BLUE_WHALE_SPAWN_SEC: float = 900.0
const BOSS_BLUE_WHALE_TEARS_COUNT: int = 5  # веер снарядов

# --- Оружие: damage, cooldown (GDD) ---
var WEAPONS: Dictionary = {
	&"lighter": {"projectile": "res://assets/sprites/proj_spark.png", "damage": 12.0, "cooldown": 0.35, "burn_dps": 2.0, "burn_duration": 3.0, "pierce": 1, "tag": "ПОДЖИГАЕТ"},
	&"sock": {"damage": 9.0, "cooldown": 1.0, "radius": 66.0, "tag": "ВОНЬ ВОКРУГ"},
	&"slingshot": {"damage": 14.0, "cooldown": 0.55, "ricochets": 2, "ricochet_range": 110.0, "tag": "ОТСКОКИ"},
	&"laser_pointer": {"damage": 3.8, "cooldown": 0.2, "beam_half_width": 5.0, "tag": "ПРОБИВАЕТ"},
	&"mop": {"damage": 15.0, "cooldown": 0.8, "knockback": 240.0, "reach": 100.0, "arc_deg": 140.0, "tag": "ОТБРОС"},
	&"slipper": {"damage": 27.0, "cooldown": 2.5, "aoe_radius": 40.0, "flight_sec": 0.5, "tag": "ВЗРЫВ"},
	&"condensed_milk": {"damage": 14.0, "cooldown": 0.45, "slow_factor": 0.5, "slow_duration": 2.0,
			"projectile": "res://assets/sprites/proj_milk.png", "pierce": 2, "tag": "ЗАМЕДЛЯЕТ"},
	&"turret": {"damage": 7.0, "cooldown": 0.9, "tag": "ТУРЕЛЬ", "structure": true},
	&"stink_lamp": {"damage": 4.0, "cooldown": 0.5, "radius": 70.0, "tag": "ЛАМПА", "structure": true},
	&"cart_mortar": {"damage": 24.0, "cooldown": 2.4, "aoe_radius": 42.0, "flight_sec": 0.6, "range": 230.0,
			"projectile": "res://assets/sprites/proj_tin_bomb.png", "tag": "МИНОМЁТ", "structure": true},   # структура: стоит на месте, стреляет сама
	# --- Пачка 2: pellets/spread_deg/jitter_deg/proj_speed/proj_life/pierce - у стрелков; reach/arc_deg/knockback - у ближних; radius - у аур
	&"pipe_gun": {"projectile": "res://assets/sprites/proj_pellet.png", "damage": 8.0, "cooldown": 1.0, "pellets": 5, "spread_deg": 9.0, "proj_life": 0.45, "pierce": 1, "tag": "ДРОБЬ"},
	&"crossbow": {"projectile": "res://assets/sprites/proj_bolt.png", "damage": 26.0, "cooldown": 1.0, "pierce": 4, "proj_speed": 300.0, "tag": "ПРОБИВАЕТ"},
	&"frying_pan": {"damage": 32.0, "cooldown": 0.95, "knockback": 420.0, "reach": 68.0, "arc_deg": 100.0, "tag": "ОТБРОС"},
	&"rolling_pin": {"damage": 7.2, "cooldown": 0.3, "knockback": 90.0, "reach": 72.0, "arc_deg": 90.0, "tag": "БЫСТРАЯ"},
	&"rotten_cheese": {"damage": 3.8, "cooldown": 0.5, "radius": 85.0, "tag": "ВОНЬ ВОКРУГ"},
	&"spray_can": {"projectile": "res://assets/sprites/proj_paint.png", "damage": 3.5, "cooldown": 0.1, "jitter_deg": 12.0, "proj_life": 0.32, "burn_dps": 3.0, "burn_duration": 2.0, "pierce": 1, "tag": "ПОДЖИГАЕТ"},
	&"bottle": {"damage": 18.0, "cooldown": 0.8, "ricochets": 4, "ricochet_range": 140.0, "projectile": "res://assets/sprites/proj_bottle.png", "tag": "ОТСКОКИ"},
	&"mosin": {"projectile": "res://assets/sprites/proj_slug.png", "damage": 62.0, "cooldown": 1.9, "pierce": 2, "proj_speed": 520.0, "proj_life": 1.2, "tag": "СНАЙПЕР"},
	# --- Пачка 3: range - дальность прицела (меньше общей), chain_* - цепная молния
	&"plunger": {"damage": 23.0, "cooldown": 0.8, "knockback": 340.0, "reach": 80.0, "arc_deg": 90.0, "tag": "ОТБРОС"},
	&"shiv": {"damage": 6.3, "cooldown": 0.2, "knockback": 40.0, "reach": 54.0, "arc_deg": 70.0, "tag": "ОЧЕНЬ БЫСТРАЯ"},
	&"shovel": {"damage": 30.0, "cooldown": 1.35, "knockback": 220.0, "reach": 86.0, "arc_deg": 120.0, "tag": "ТЯЖЁЛАЯ"},
	&"blowtorch": {"damage": 3.0, "cooldown": 0.11, "jitter_deg": 9.0, "proj_speed": 300.0, "proj_life": 0.3, "pierce": 2, "range": 95.0,
			"burn_dps": 3.0, "burn_duration": 2.5, "projectile": "res://assets/sprites/proj_flame.png", "tag": "ПОДЖИГАЕТ"},
	&"syringe": {"damage": 11.0, "cooldown": 0.5, "proj_speed": 380.0, "pierce": 2, "burn_dps": 6.0, "burn_duration": 4.0,
			"projectile": "res://assets/sprites/proj_poison.png", "tag": "ЯД"},
	&"tin_bomb": {"damage": 26.0, "cooldown": 2.3, "aoe_radius": 46.0, "flight_sec": 0.55, "projectile": "res://assets/sprites/proj_tin_bomb.png", "tag": "ВЗРЫВ"},
	&"extension_cord": {"damage": 18.0, "cooldown": 0.8, "chain_jumps": 4, "chain_range": 80.0, "chain_falloff": 0.85, "tag": "ЦЕПНАЯ МОЛНИЯ"},
}

# --- Структуры и питомцы (появляются в начале волны, пропадают в конце) ---
const TURRET_WINDUP_SEC: float = 0.35            # ствол набухает перед выстрелом
const TURRET_MUZZLE_DIST: float = 12.0           # откуда вылетает снаряд (от центра ведра)
const STRUCTURE_SPAWN_MIN_DIST: float = 28.0      # от игрока
const STRUCTURE_SPAWN_MAX_DIST: float = 90.0
const PET_DAMAGE: float = 6.0
const PET_BITE_SEC: float = 0.55
const PET_SPEED: float = 120.0
const PET_AGGRO_RANGE: float = 110.0              # от игрока: дальше крыса не бегает за врагом
const GHOST_ALPHA: float = 0.32                    # призраки почти прозрачные, не отвлекают
const GHOST_THROW_RANGE: float = 150.0
const GHOST_THROW_SPEED: float = 190.0
const GHOST_DRUNK_DAMAGE: float = 14.0           # призрак друга-алкаша швыряет бутылки
const GHOST_DRUNK_THROW_SEC: float = 1.0
const GHOST_DRUNK_SPEED: float = 60.0
const GHOST_DRUNK_WOBBLE: float = 45.0             # px/с боковой «болтанки»
const GHOST_GRANNY_ACT_SEC: float = 1.4            # бабка-повитуха: раз в столько секунд...
const GHOST_GRANNY_HEAL_CHANCE: float = 0.3        # ...с таким шансом лечит, иначе кидает тапок
const GHOST_GRANNY_HEAL: float = 1.0
const GHOST_GRANNY_SLIPPER_DAMAGE: float = 9.0
const DOG_DAMAGE: float = 9.0                     # пёс: кусает сильнее и чаще крысы
const DOG_BITE_SEC: float = 0.45
const DOG_SPEED: float = 155.0
const DOG_AGGRO_RANGE: float = 130.0
const PIGEON_BOMB_SEC: float = 2.2                # голубь-бомбардир
const PIGEON_BOMB_DAMAGE: float = 14.0
const PIGEON_BOMB_RADIUS: float = 34.0
const PIGEON_RANGE: float = 150.0
const PIGEON_SPEED: float = 95.0
const PIGEON_ORBIT_DIST: float = 32.0
const MINE_DAMAGE: float = 32.0                   # мина из крышек
const MINE_RADIUS: float = 44.0
const MINE_TRIGGER_DIST: float = 20.0
const MINE_SPAWN_MIN_DIST: float = 40.0
const MINE_SPAWN_MAX_DIST: float = 130.0
const LAMP_SLOW_FACTOR: float = 0.45              # лампа-вонялка
const PET_LEASH_DIST: float = 38.0                # где ходит рядом с игроком без цели

# --- Перки (GDD) ---
const PERK_CAFFEINE_ATTACK_SPEED_MULT: float = 1.5
const PERK_CAFFEINE_MAX_HP_MULT: float = 0.8
const PERK_TOXIC_POSITIVITY_DAMAGE: float = 10.0
const PERK_TOXIC_POSITIVITY_RADIUS: float = 30.0
const PERK_LOOT_GOBLIN_PICKUP_RADIUS_MULT: float = 2.0
const PERK_LOOT_GOBLIN_MOVE_SPEED_MULT: float = 0.9
const PERK_CRINGE_AURA_SLOW_FACTOR: float = 0.3
const PERK_CRINGE_AURA_RADIUS: float = 80.0
const PERK_SECOND_WIND_CHANCE: float = 0.2
const PERK_SECOND_WIND_DAMAGE: float = 15.0
const PERK_SECOND_WIND_RADIUS: float = 100.0
const PERK_DOUBLE_SHOT_EXTRA_PROJECTILES: int = 1
const PERK_DOUBLE_SHOT_DAMAGE_MULT: float = 0.72
const PERK_SPEED_BONUS: float = 0.1
const PERK_SPEED_MAX_STACKS: int = 5
const PERK_REGEN_HP: float = 1.0
const PERK_REGEN_INTERVAL_SEC: float = 5.0

# --- Мета-прогрессия, цены в ₽ (GDD, пост-MVP) ---
var SHOP_PRICES: Dictionary = {
	&"max_hp_10": 50,
	&"move_speed_5": 40,
	&"start_weapon_level": 100,
	&"unlock_weapon": 150,
	&"reroll": 80,
}


# --- Персонажи кладбища (Шаг 8). mods/fx - как у предметов; weapon - стартовое оружие (пусто - выбор в начале).
# unlock: open | kills | coins | deaths | wins (накопительные счётчики профиля).
const CHARACTER_ORDER: Array[StringName] = [&"hobo", &"squid", &"clerk", &"janitor", &"uncle_vitya", &"blogger", &"granny", &"courier", &"pigeon", &"punk", &"shawarma", &"guard", &"student", &"plumber", &"dacha", &"skater", &"slime", &"gopnik_jock", &"cat"]
var CHARACTERS: Dictionary = {
	&"hobo": {"weapon": &"", "mods": {&"max_hp": 4.0, &"pickup": 15.0}, "fx": {&"stash": 30.0}, "unlock": &"open", "need": 0, "tint": Color(1.0, 1.0, 1.0), "hat": &"ushanka"},
	&"squid": {"weapon": &"mop", "mods": {&"damage": 15.0, &"speed": 8.0, &"max_hp": -3.0}, "fx": {&"ink": 12.0}, "unlock": &"open", "need": 0, "tint": Color(0.65, 0.85, 1.0), "hat": &"cigarette"},
	&"clerk": {"weapon": &"slingshot", "mods": {&"crit": 7.0, &"attack_speed": 10.0, &"max_hp": -3.0}, "fx": {&"salary": 3.0}, "unlock": &"open", "need": 0, "tint": Color(0.85, 0.85, 1.0), "hat": &"dirty_glasses"},
	&"janitor": {"weapon": &"sock", "mods": {&"armor": 3.0, &"max_hp": 6.0, &"damage": 3.0, &"pickup": 20.0}, "fx": {&"clean_heal": 25.0}, "unlock": &"kills", "need": 300, "tint": Color(1.0, 0.85, 0.6), "hat": &"helmet"},
	&"uncle_vitya": {"weapon": &"lighter", "mods": {&"dodge": 9.0, &"damage": -8.0}, "fx": {&"drunk": 25.0, &"burn": 20.0}, "unlock": &"deaths", "need": 1, "tint": Color(1.0, 0.7, 0.7), "hat": &"vodka"},
	&"blogger": {"weapon": &"laser_pointer", "mods": {&"damage": -12.0, &"crit": 6.0}, "fx": {&"hype": 50.0, &"coin_bonus": 40.0}, "unlock": &"coins", "need": 600, "tint": Color(0.8, 1.0, 0.8), "hat": &"gold_tooth"},
	&"granny": {"weapon": &"slipper", "mods": {&"max_hp": 6.0, &"armor": 2.0, &"damage": 6.0}, "fx": {&"pies": 3.0, &"thorns": 3.0}, "unlock": &"kills", "need": 600, "tint": Color(1, 1, 1), "hat": &"scarf"},
	&"courier": {"weapon": &"spray_can", "mods": {&"speed": 16.0, &"attack_speed": 6.0, &"max_hp": -4.0}, "fx": {&"rush": 40.0, &"coin_bonus": 15.0}, "unlock": &"coins", "need": 1000, "tint": Color(1, 1, 1), "hat": &"bottle_cap"},
	&"pigeon": {"weapon": &"condensed_milk", "mods": {&"dodge": 10.0, &"speed": 10.0, &"max_hp": -5.0}, "fx": {&"pigeons": 1.0, &"lifesteal": 3.0}, "unlock": &"deaths", "need": 5, "tint": Color(1, 1, 1), "hat": &"dried_fish"},
	&"punk": {"weapon": &"frying_pan", "mods": {&"damage": 16.0, &"max_hp": 6.0, &"speed": 6.0, &"armor": 1.0}, "fx": {&"steal": 4.0, &"pets": 1.0}, "unlock": &"wins", "need": 1, "tint": Color(1, 1, 1), "hat": &"crowbar"},
	&"shawarma": {"weapon": &"rolling_pin", "mods": {&"max_hp": 10.0, &"damage": 10.0, &"armor": 1.0, &"attack_speed": 6.0}, "fx": {&"regen_mult": 100.0, &"coin_bonus": 15.0}, "unlock": &"coins", "need": 2500, "tint": Color(1, 1, 1), "hat": &"shawarma"},
	&"guard": {"weapon": &"mosin", "mods": {&"armor": 1.0, &"crit": 6.0, &"speed": -10.0}, "fx": {&"post": 25.0}, "unlock": &"kills", "need": 2000, "tint": Color(1, 1, 1), "hat": &"binoculars"},
	&"student": {"weapon": &"bottle", "mods": {&"attack_speed": 6.0, &"max_hp": -4.0, &"speed": 8.0}, "fx": {&"xp_bonus": 8.0}, "unlock": &"deaths", "need": 10, "tint": Color(1, 1, 1), "hat": &"energy_can"},
	&"plumber": {"weapon": &"pipe_gun", "mods": {&"damage": 16.0, &"armor": 2.0, &"attack_speed": 8.0}, "fx": {&"bash": 15.0}, "unlock": &"kills", "need": 3500, "tint": Color(1, 1, 1), "hat": &"pot"},
	&"dacha": {"weapon": &"rotten_cheese", "mods": {&"max_hp": 5.0, &"speed": -12.0, &"pickup": 20.0}, "fx": {&"turrets": 1.0}, "unlock": &"coins", "need": 4000, "tint": Color(1, 1, 1), "hat": &"plastic_bag"},
	&"skater": {"weapon": &"crossbow", "mods": {&"speed": 25.0, &"dodge": 10.0, &"max_hp": -5.0}, "fx": {&"trick": 25.0}, "unlock": &"deaths", "need": 15, "tint": Color(1, 1, 1), "hat": &"skateboard"},
	# Н18: открываются достижениями (unlock = &"ach", ach = id достижения).
	&"gopnik_jock": {"weapon": &"shiv", "mods": {&"damage": 25.0, &"max_hp": 12.0, &"armor": 2.0}, "fx": {&"bash": 20.0}, "unlock": &"ach", "ach": &"bump_100", "need": 1, "tint": Color(1, 1, 1), "hat": &"nail_knuckles"},
	&"cat": {"weapon": &"tin_bomb", "mods": {&"speed": 8.0, &"dodge": 4.0, &"pickup": 10.0}, "fx": {&"nine_lives": 9.0}, "unlock": &"ach", "ach": &"deaths_50", "need": 1, "tint": Color(1, 1, 1), "hat": &"old_milk"},
	&"slime": {"weapon": &"plunger", "mods": {&"max_hp": 20.0, &"speed": 6.0, &"damage": 14.0, &"armor": 2.0, &"pickup": 10.0, &"attack_speed": 8.0}, "fx": {&"slime_touch": 40.0, &"thorns": 2.0}, "unlock": &"kills", "need": 5000, "tint": Color(1, 1, 1), "hat": &"rubber_boot"},
}


# --- Реалистичный стиль (ArtStyle "real"): свет и воздух ---
const HD_AMBIENT: Color = Color(0.74, 0.72, 0.8)            # тьма вокруг: что не освещено, видно тускло
const HD_PLAYER_LIGHT_RADIUS: float = 230.0                  # радиус света героя, мировые единицы
const HD_PLAYER_LIGHT_COLOR: Color = Color(1.0, 0.74, 0.5)
const HD_PLAYER_LIGHT_ENERGY: float = 0.5
const HD_FLASH_RADIUS: float = 150.0                         # вспышка от выстрела
const HD_FLASH_COLOR: Color = Color(1.0, 0.7, 0.35)
const HD_FLASH_ENERGY: float = 0.6
const HD_FLASH_SEC: float = 0.08
const HD_VIGNETTE: float = 0.5
const HD_GRAIN: float = 0.05
const HD_FOG: float = 0.12
const HD_CORPSE_FADE_SEC: float = 0.12                      # тело после анимации смерти тает
const HD_SPLAT_SCALE: float = 0.75                           # лужа крови от убитого врага относительно декали пола
const HD_DECAL_AREA_PX2: float = 40000.0                     # одна декаль (кровь, потроха) на столько квадратных единиц арены
const HD_DECAL_ALPHA: float = 0.6
const HD_DROP_SCALE: float = 0.075                          # размер капли-частицы в детальном стиле (текстура 16 px)
const HD_SHADOW_WIDTH: float = 1.15                          # ширина тени относительно ширины тела
const HD_SHADOW_ALPHA: float = 0.6
const HD_MOON_COLOR: Color = Color(0.55, 0.7, 0.9)          # холодный «лунный» свет сбоку: рельеф виден везде, не только у героя
const HD_MOON_ENERGY: float = 0.12
const HD_MOON_HEIGHT: float = 0.45                           # 0 - свет стелется по земле, 1 - прямо сверху
const HD_MOON_ANGLE_DEG: float = -35.0
const HD_PLAYER_LIGHT_HEIGHT: float = 26.0                   # высота фонаря героя над землёй (рельеф от него)
const HD_FLASH_AMOUNT: float = 0.22                           # сила цветовой вспышки спрайта в новом стиле (1 - сплошная заливка)
const HD_PLAYER_RIM_COLOR: Color = Color(0.45, 1.0, 0.2, 0.55)   # обводка героя в новом стиле (читается в толпе)
const HD_HERO_RING_COLOR: Color = Color(0.45, 1.0, 0.2)         # кольцо под героем
const HD_HERO_RING_ALPHA: float = 0.5
const HD_HELD_SCALE: float = 0.58                              # оружие в руках у Paint-героев (картинка 32 px)
const HD_HERO_RING_WIDTH: float = 50.0
const HD_HERO_AURA_SIZE: float = 86.0                          # мягкое свечение вокруг героя
const HD_HERO_AURA_ALPHA: float = 0.16
const HD_HERO_RING_Z: int = -1                                  # кольцо под врагами (они у слоя 0)
const HD_HERO_Z: int = 4                                        # герой рисуется выше врагов и декораций
const HD_SHOE_SCALE: float = 1.15                             # ботинки на Paint-героях (картинка 8x6 px слишком мала для кадра героя)
const TILT_PITCH_DEG: float = 41.0
const TILT_ZOOM_DEFAULT: float = 0.8
const TILT_FOV_DEG: float = 42.0
const TILT_UNIT: float = 0.01
const TILT_GROUND_LIFT: Color = Color(1.55, 1.5, 1.45)
const TILT_AMBIENT_ENERGY: float = 0.95
const TILT_LAMP_ENERGY: float = 7.5
const TILT_HERO_LIGHT_ENERGY: float = 1.7
const TILT_HERO_LIGHT_RANGE: float = 200.0
const TILT_HERO_LIGHT_HEIGHT: float = 60.0
const TILT_LIGHT_MIN_HEIGHT: float = 30.0
const TILT_LIGHT_ATTENUATION: float = 1.2
const TILT_LIGHT_FOCUS_RANGE: float = 900.0
const TILT_FOG_COLOR: Color = Color(0.02, 0.012, 0.025)
const TILT_FOG_BEGIN: float = 1.08
const TILT_FOG_END: float = 1.95
const TILT_FOG_CURVE: float = 1.4
const TILT_SHADOW_DIR: Vector2 = Vector2(1.75, 0.8)
const TILT_SHADOW_COLOR: Color = Color(0.0, 0.0, 0.0, 0.62)
const TILT_FLOOR_SCALE: float = 1.5
const TILT_FLOOR_SETTLE_SEC: float = 1.3
const TILT_FOCUS_MARGIN: float = 200.0
const TILT_OUTSKIRTS_DEPTH: float = 960.0
const TILT_OUTSKIRTS_CELL: float = 96.0
const TILT_OUTSKIRTS_FILL: float = 0.78
const TILT_OUTSKIRTS_BIG_SHARE: float = 0.22
const TILT_OUTSKIRTS_TINT: Color = Color(0.82, 0.79, 0.86)
const TILT_OUTSKIRTS_GROUND: Color = Color(2.1, 2.0, 2.0)
const TILT_OUTSKIRTS_LIGHT_STEP: float = 380.0
const TILT_OUTSKIRTS_LIGHT_DEPTH: Vector2 = Vector2(200.0, 330.0)
const TILT_OUTSKIRTS_GAP: float = 0.7
const TILT_FADE_ALPHA: float = 0.4
const TILT_FADE_SPEED: float = 5.0
const TILT_ZOOM_MIN: float = 0.8
const TILT_ZOOM_MAX: float = 1.7
const TILT_ZOOM_STEP: float = 0.05
const TILT_ZOOM_OSD_SEC: float = 1.8
const TILT_ENTITY_REACH: float = 120.0
const TILT_AIR_FOOT: float = 18.0
const ICON_TURN_FPS: float = 14.0
const ICON_BOOK_PX: float = 18.0
const ICON_WHEEL_PX: float = 18.0
const ACTOR_DENSITY: float = 2.0
const ACTOR_PORTRAIT_DETAIL: float = 2.0
const ACTOR_PORTRAIT_ACT_CHANCE: float = 0.55
const ACTOR_PORTRAIT_MARGIN: float = 6.0
const HELD_RING_RADIUS: float = 27.0
const HELD_RING_TURN: float = 5.0
const HELD_AIM_TURN: float = 16.0
const HELD_AIM_HOLD: float = 0.22
const HELD_MODEL_LENGTH: float = 17.0
const HELD_MODEL_KICK: float = 0.35
const HELD_MODEL_LUNGE: float = 5.0
const ACTOR_HAT_WIDTH: float = 0.92
const ACTOR_HAT_SINK: float = 0.2
const ACTOR_HEAD_MAX: float = 0.62
const ACTOR_FACE_WIDTH: float = 0.7
const ACTOR_REST_YAW: float = 18.0
const GATE_PEEK_SEC: float = 2.0
const GATE_PEEK_SPEED: float = 4.5
const GATE_GLOW_COLOR: Color = Color(0.8, 1.0, 0.25)
const GATE_LIGHT_RANGE: float = 190.0
const GATE_LIGHT_HEIGHT: float = 34.0
const GATE_LIGHT_ENERGY: float = 3.2
const GATE_PULSE: float = 3.4
const GATE_BEAMS: Array[Vector3] = [Vector3(0.0, 30.0, 260.0), Vector3(-13.0, 7.0, 190.0), Vector3(12.0, 10.0, 220.0)]
const GATE_BEAM_ALPHA: float = 0.42
const GATE_ARROW_INSET: float = 34.0
const GATE_ARROW_ABOVE: float = 62.0
const GATE_ARROW_SWING: float = 9.0
const GATE_ARROW_BEAT: float = 5.0
const GATE_ARROW_SCALE: float = 0.3
const EXIT_KEEP_BAND: float = 26.0
const EXIT_FLAT: float = 6.0
const EXIT_THICKET_CELL: float = 40.0
const EXIT_PATH_HALF: float = 62.0
const EXIT_TREE_NEAR: Vector2 = Vector2(30.0, 62.0)
const EXIT_TREE_FAR: Vector2 = Vector2(60.0, 140.0)
const EXIT_TREE_SHINE: Vector2 = Vector2(0.45, 1.0)
const EXIT_WALK_SEC: float = 3.4
const EXIT_RISE_SEC: float = 3.2
const EXIT_HOLD_SEC: float = 0.5
const EXIT_WALK_SPEED: float = 36.0
const EXIT_STEER: float = 2.0
const EXIT_LOW: Vector3 = Vector3(34.0, 70.0, 215.0)
const EXIT_HIGH: Vector3 = Vector3(60.0, 1150.0, 760.0)
const EXIT_LOOK_HEIGHT: float = 18.0
const EXIT_FAR_LOOK: float = -240.0
const EXIT_FOG_REACH: float = 3.2
const EXIT_SHOT_SEC: float = 0.16
const EXIT_SHOT_SIZE: Vector2i = Vector2i(746, 420)
const EXIT_SOUNDS: Array[StringName] = [&"creak", &"whisper", &"moan"]
const EXIT_SOUND_AT: Array[float] = [0.1, 1.7, 4.2]
const EXIT_EYES: Array[Vector3] = [Vector3(-190.0, 30.0, 1560.0), Vector3(210.0, 46.0, 1610.0), Vector3(-90.0, 22.0, 1690.0), Vector3(330.0, 64.0, 1500.0), Vector3(-380.0, 52.0, 1720.0), Vector3(120.0, 38.0, 1780.0)]
const ENDING_PULL_AT: float = 0.35
const ENDING_REWIND_AT: float = 2.6
const ENDING_STOP_AT: float = 5.0
const ENDING_DECK_AT: float = 6.1
const ENDING_EJECT_AT: float = 6.8
const ENDING_WINDOW_AT: float = 8.0
const ENDING_EYES_AT: float = 9.9
const ENDING_GRIN_AT: float = 11.1
const ENDING_CUT_AT: float = 12.2
const ENDING_END_AT: float = 13.2
const ENDING_SHOTS: Array = [[0.35, Vector3(0.0, 0.0, 1.0), Vector3(0.0, 0.0, 0.0)], [2.6, Vector3(-3.0, 1.0, 1.5), Vector3(-2.0, -1.0, 0.0)], [5.2, Vector3(-1.5, 0.6, 1.33), Vector3(-1.0, -0.6, 0.0)]]
const ENDING_WINDOW_EYE: Vector3 = Vector3(3.5, -0.6, 19.0)
const ENDING_WINDOW_CLOSE: Vector3 = Vector3(0.5, -0.1, 9.5)
const ENDING_TAPE_PUSH: Vector3 = Vector3(-2.2, 6.0, 5.0)
const ENDING_TAPE_FALL: float = 13.0
const ENDING_SLIDE_SEC: float = 0.45
const ENDING_DECK_EYE: Vector3 = Vector3(-5.0, 2.8, 15.0)
const ENDING_DECK_LOOK: Vector3 = Vector3(-0.8, -1.0, 0.0)
const ENDING_TAPE_SPIN: Vector3 = Vector3(310.0, 140.0, 210.0)
const ENDING_ROOM_DIM: float = 0.45
const ENDING_LINES_AT: Array[float] = [0.9, 5.2, 9.2]
const ENDING_SOUNDS: Array = [[2.6, &"tape_rewind"], [5.0, &"tape_stop"], [6.8, &"tape_eject"], [8.4, &"creak"], [9.9, &"whisper"], [11.1, &"moan"], [12.2, &"tape_stop"]]
const BOSS_INTRO_HEIGHT: float = 118.0
const BOSS_INTRO_FEET_Y: float = 172.0
const BOSS_INTRO_GROW_FROM: float = 0.4
const BOSS_INTRO_SOLO_X: float = 240.0
const BOSS_INTRO_SOLO_TITLE: float = 1.6
const BOSS_INTRO_DUEL_X: Array[float] = [126.0, 354.0]
const BOSS_INTRO_DUEL_YAW: Array[float] = [55.0, -55.0]
const BOSS_INTRO_DUEL_WIDTH: float = 200.0
const BOSS_INTRO_DUEL_TITLE: float = 1.3
const BOSS_INTRO_DUEL_HEIGHT: float = 104.0
const BOSS_INTRO_DUEL_FEET_Y: float = 154.0
const ACTOR_TURN_SPEED: float = 9.0
const ACTOR_WALK_SPEED: float = 6.0
const ACTOR_WALK_PACE: float = 55.0
const ACTOR_HERO_STRIDE: float = 1.9
const ACTOR_HERO_PACE: Vector2 = Vector2(0.75, 1.5)
const ACTOR_COMPANION_STEP: float = 0.15
const ACTOR_HURT_SEC: float = 0.35
const ACTOR_DASH_SEC: float = 0.45
const ACTOR_LAST_SHARE: float = 0.999
const ACTOR_CAST_SHARE: float = 0.5
const ACTOR_HOLD_SHARE: float = 0.9
const ACTOR_CUE_SEC: Dictionary = {"attack": 0.7, "heal": 1.0, "steal": 0.6, "eat": 0.8, "block": 0.45}
const ACTOR_LOOP_ACTIONS: Array[String] = ["rage", "flee", "dash"]
const ACTOR_HEADING_ACTIONS: Array[String] = ["dash", "flee", "roll", "kick", "charge", "dive"]
const ACTOR_HERO_BASE: Array[String] = ["idle", "walk", "dash", "hurt", "death"]
const ACTOR_BOSS_ROWS: Dictionary = {
	&"boss_mega_hamster": ["walk", "spit", "slam", "roll", "rage"],
	&"boss_zakhar": ["walk", "throw", "fart", "kick", "rage", "fan"],
	&"boss_rat_queen": ["walk", "summon", "charge", "tail", "rage"],
	&"boss_roach_king": ["walk", "dash", "eggs", "stomp", "rage"],
	&"boss_trash_golem": ["walk", "throw", "pound", "summon", "rage"],
	&"boss_pigeon_papa": ["walk", "dive", "bomb", "feathers", "rage"],
	&"boss_mother_in_law": ["walk", "shout", "charge", "nag", "rage"],
	&"boss_uk": ["walk", "stamp", "phone", "bills", "lunch"],
	&"boss_blue_whale": ["walk", "tears", "flop", "spout", "rage"],
	&"boss_minion": ["walk", "wrench", "poop", "rage", "whirl"],
}
const ACTOR_PROBE_YAW: float = 18.0
const ACTOR_CENTER: float = 0.85
const ACTOR_EXTENT: Dictionary = {"heroes": Vector2(3.6, 3.4), "enemies": Vector2(4.4, 4.0), "bosses": Vector2(4.8, 4.2), "companions": Vector2(4.0, 3.8)}
const ACTOR_WORN: Dictionary = {"heroes": 0.0, "enemies": 1.0, "bosses": 0.85, "companions": 0.4}
const ACTOR_SIZE_MULT: Dictionary = {"chaser": 0.65, "charger": 2.1, "trash_bin": 1.6, "pet_dog": 1.35, "pet_rat": 1.35, "pet_pigeon": 1.15, "structure_turret": 0.4, "structure_lamp": 1.15, "structure_mine": 1.1, "structure_mortar": 1.2, "buddy_dog": 1.35, "buddy_dog_bandana": 1.35, "buddy_dog_bow": 1.35, "buddy_dog_cap": 1.35, "buddy_dog_cloak": 1.35, "buddy_dog_collar": 1.35, "buddy_dog_glasses": 1.35}
const ACTOR_BAKE_YAWS: int = 8
const ACTOR_BAKE_DEATH_YAWS: int = 4
const ACTOR_BAKE_FRAMES_DEFAULT: int = 10
const ACTOR_BAKE_FRAMES: Dictionary = {"walk": 8, "idle": 8, "hurt": 4, "death": 12, "dash": 6, "flee": 6}
const TILT_BIG_SPRITE: float = 40.0
const TILT_BIG_FOOT: float = 0.45
const TILT_PART_DEPTH: float = 0.12
const TILT_FX_SPAN: Vector2 = Vector2(2200.0, 1700.0)
const TILT_FX_SHIFT: float = -320.0
const TILT_FX_SCALE: float = 1.0
const TILT_GROUND_FX_HEIGHT: float = 0.4
const TILT_FLASH_ENERGY: float = 2.4
const TILT_SNAP_DISTANCE: float = 40.0
const TILT_LABEL_ALPHA_STEP: float = 0.125
const TILT_LABEL_SIZE_STEP: float = 0.05
const TILT_ENTITY_TINT: Color = Color(0.84, 0.82, 0.88)
const TILT_RING_SORTING: float = -4.0
const TILT_SORT_STEP: float = 0.05
const TILT_TOP_SORTING: float = 20.0
const TILT_GLOW_BACK: float = 1.5
const TILT_GLOW_MAX: float = 170.0
const TILT_NIGHT: Dictionary = {"ambient": Color(0.46, 0.52, 0.72), "sky": Color(0.012, 0.014, 0.026), "ground": Color(1.02, 1.0, 1.04), "outer": Color(1.05, 1.05, 1.2), "moon": Color(0.56, 0.66, 0.95), "patch": Color(0.12, 0.16, 0.28), "body": Color(0.03, 0.032, 0.05), "rim": Color(0.22, 0.28, 0.46), "eyes": Color(1.0, 0.84, 0.24), "mote": Color(0.72, 0.72, 0.66), "shade": Color(0.1, 0.13, 0.27), "shine": Color(1.0, 0.9, 0.7), "wash": Color(1.0, 1.0, 1.0)}
const TILT_RIGS: Array[String] = ["lamps", "searchlight", "bonfires", "moon", "headlights"]
const TILT_RIG_MARGIN: float = 90.0
const TILT_RIG_CLEAR: float = 110.0
const TILT_RIG_METAL: Color = Color(0.13, 0.12, 0.12)
const TILT_POLE_COUNT: int = 9
const TILT_POLE_HEIGHT: float = 62.0
const TILT_POLE_RANGE: float = 190.0
const TILT_POLE_ENERGY: float = 3.2
const TILT_POLE_COLOR: Color = Color(1.0, 0.82, 0.46)
const TILT_POLE_BROKEN_SHARE: float = 0.35
const TILT_POLE_BLINK: float = 4.5
const TILT_POLE_OFF: float = 0.06
const TILT_BONFIRE_COUNT: int = 9
const TILT_BONFIRE_SIZE: Vector2 = Vector2(13.0, 19.0)
const TILT_SEARCH_GLOW: float = 0.34
const TILT_SEARCH_COUNT: int = 2
const TILT_SEARCH_ENERGY: float = 26.0
const TILT_SEARCH_HEIGHT: float = 240.0
const TILT_SEARCH_ANGLE: float = 22.0
const TILT_SEARCH_POOL: float = 230.0
const TILT_SEARCH_SPEED: float = 0.32
const TILT_SEARCH_REACH: float = 0.34
const TILT_SEARCH_COLOR: Color = Color(0.82, 0.93, 1.0)
const TILT_CAR_COUNT: int = 6
const TILT_CAR_PAINT: Color = Color(0.2, 0.09, 0.07)
const TILT_CAR_LIGHT: Color = Color(1.0, 0.94, 0.72)
const TILT_CAR_ENERGY: float = 13.0
const TILT_CAR_RANGE: float = 420.0
const TILT_CAR_ANGLE: float = 24.0
const TILT_CAR_POOLS: int = 3
const TILT_BRIGHT_MOON_ENERGY: float = 3.0
const TILT_BRIGHT_MOON_COLOR: Color = Color(0.68, 0.8, 1.0)
const TILT_SIGN_COLORS: Array[Color] = [Color(1.0, 0.16, 0.55), Color(0.12, 0.86, 1.0), Color(1.0, 0.62, 0.1)]
const TILT_SIREN_COLOR: Color = Color(1.0, 0.04, 0.02)
const TILT_SIREN_SPEED: float = 7.0
const TILT_MOON_ENERGY: float = 0.34
const TILT_MOON_ANGLE: Vector2 = Vector2(-38.0, -42.0)
const TILT_SOLID_SELF_LIGHT: float = 0.32
const TILT_FLOOR_PATCH: float = 0.55
const TILT_FIRE_LIGHT_MAX: int = 56
const TILT_FIRE_LIGHT_SIZE: float = 4.0
const TILT_FIRE_ENERGY: float = 2.6
const TILT_FIRE_RANGE: float = 15.0
const TILT_FIRE_EMBERS_SIZE: float = 9.0
const TILT_FIRE_FLOOR_ALPHA: float = 0.1
const TILT_SOURCE_GLOW_ALPHA: float = 0.18
const TILT_FIRE_COLOR: Color = Color(1.0, 0.52, 0.14)
const TILT_FIRE_GLOW: Color = Color(1.0, 0.42, 0.08, 0.2)
const TILT_MODEL_GLOW_ENERGY: float = 0.9
const TILT_MODEL_GLOW_RANGE: float = 120.0
const TILT_DYNAMIC_LIGHTS: int = 20
const TILT_BURST_SEC: float = 0.45
const TILT_BURST_ENERGY: float = 3.0
const TILT_BURST_RANGE: float = 150.0
const TILT_SHOT_ENERGY: float = 1.5
const TILT_SHOT_RANGE: float = 70.0
const TILT_BURN_ENERGY: float = 1.7
const TILT_BURN_RANGE: float = 80.0
const TILT_ENEMY_SHOT_COLOR: Color = Color(1.0, 0.12, 0.16)
const TILT_AURA_ENERGY: float = 0.6
const TILT_AURA_BIN: Color = Color(1.0, 0.86, 0.12, 1.0)
const TILT_AURA_STASH: Color = Color(1.0, 0.7, 0.1, 1.0)
const TILT_AURA_PILE: Color = Color(0.5, 1.0, 0.12, 1.0)
const TILT_BIN_WIDTH: float = 50.0
const TILT_STASH_WIDTH: float = 50.0
const TILT_PILE_WIDTH: float = 42.0
const TILT_STANDIN_FOOT: Dictionary = {"trash_bin": 16.0, "stash": 8.0, "poop_pile": 6.0}
const TILT_STINK_MAX: int = 700
const TILT_PICKUP_FOOT: float = 7.0
const TILT_STINK_RING: float = 23.0
const TILT_STINK_FUME: Vector2 = Vector2(19.0, 27.0)
const TILT_DEBRIS_CELL: float = 74.0
const TILT_DEBRIS_FILL: float = 0.58
const TILT_DEBRIS_SCALE: Vector2 = Vector2(0.55, 1.05)
const TILT_DEBRIS_TINT: Color = Color(0.66, 0.62, 0.72)
const TILT_NEW_SHARE: float = 0.75
const TILT_NEW_EXTRA: int = 64
const TILT_NEW_INNER_WIDTH: float = 27.0
const TILT_NEW_EDGE_BAND: float = 110.0
const TILT_NEW_SIZE: Vector2 = Vector2(0.85, 1.15)
const TILT_NEW_GAP: float = 40.0
const TILT_NEW_OUTSKIRTS_SHARE: float = 0.65
const TILT_THICKET_CELL: float = 50.0
const TILT_THICKET_NEAR: float = 150.0
const TILT_THICKET_NEAR_HEIGHT: Vector2 = Vector2(18.0, 36.0)
const TILT_THICKET_FAR_HEIGHT: Vector2 = Vector2(55.0, 135.0)
const TILT_THICKET_FRONT_BAND: float = 230.0
const TILT_THICKET_FILL: float = 0.8
const TILT_THICKET_TUFT_STEP: float = 30.0
const TILT_THICKET_LOW_CELLS: Array[int] = [7, 2, 11]
const TILT_TORCH_STEP: float = 185.0
const TILT_TORCH_DEPTH: Vector2 = Vector2(24.0, 46.0)
const TILT_ACCENT_STEP: float = 270.0
const TILT_ACCENT_DEPTH: Vector2 = Vector2(70.0, 380.0)
const TILT_ACCENT_ENERGY: float = 1.0
const TILT_ACCENT_RANGE: float = 210.0
const TILT_MOTES: int = 150
const TILT_MOTE_BOX: Vector3 = Vector3(8.0, 0.9, 5.5)
const TILT_MOTE_SIZE: float = 0.035
const TILT_REFRESH_FRAMES: int = 24
const TILT_OFFSCREEN_MARGIN: float = 64.0
const TILT_LABEL_CULL_MARGIN: float = 200.0
const TILT_PROP_YAW_DEG: float = 24.0
const TILT_LYING: Array[String] = ["bones", "corpse", "mannequin"]
const TILT_LYING_DEPTH: float = 3.0
const TILT_LYING_ASPECT: float = 2.4
const TILT_THICKNESS: Dictionary = {"gravestone": 4.0, "trash_pile": 5.0, "mailbox": 3.0, "lamp": 2.0, "sign_post": 2.0, "bush_dead": 2.0}
const TILT_THICKNESS_DEFAULT: float = 4.0
const TILT_BORDER_DEPTH_SHARE: float = 0.16
const TILT_BORDER_DEPTH: Vector2 = Vector2(3.0, 30.0)
const TILT_CAR_DEPTH: float = 18.0
const TILT_SOLID_CIRCLE: int = 12
const XP_HALO_COLOR: Color = Color(1.0, 0.68, 0.22)
const XP_HALO_SIZE: float = 1.2
const TILT_SOLID_TINT: Color = Color(0.7, 0.68, 0.76)
const TILT_DEMO_ENEMIES: int = 26
const TILT_DEMO_SPEED: float = 24.0
const TILT_DEMO_RING: Vector2 = Vector2(60.0, 260.0)
const HD_ZOOM_MULT: float = 0.52                             # камера в новом стиле дальше (спрайты крупнее)
const CRT_BARREL: float = 0.03
const CRT_BARREL_FREE: float = 0.62
const CRT_BARREL_GAIN: float = 2.0
const CRT_BARREL_GAIN_FLAT: float = 1.0
const CRT_SCAN_ALPHA: float = 0.08
const CRT_SCAN_LINES: float = 270.0
const CRT_FLAT_SEC: float = 0.25
const CRT_ROLL_PERIOD: float = 12.0
const CRT_ROLL_SEC: float = 2.5
const CRT_FLICKER: float = 0.01
const CRT_GLARE: float = 0.035
const TV_BODY_SIZE: Vector2 = Vector2(1936.0, 928.0)
const TV_MAIN_RECT: Rect2 = Rect2(44.0, 44.0, 1492.0, 840.0)
const TV_MONITOR_VIEW: Vector2i = Vector2i(192, 108)
const TV_TOP_RECT: Rect2 = Rect2(1592.0, 56.0, 288.0, 160.0)
const TV_BOTTOM_RECT: Rect2 = Rect2(1592.0, 288.0, 288.0, 160.0)
const TV_SCALE_RECT: Rect2 = Rect2(1584.0, 520.0, 304.0, 40.0)
const TV_SCALE_VIEW: Vector2i = Vector2i(152, 20)
const UI_INPUT_GRACE_SEC: float = 0.3
const TV_ZOOM_SEC: float = 0.75
const TV_DOCK_DELAY_SEC: float = 0.3
const TV_DOCK_HOLD_SEC: float = 0.12
const TV_MONITOR_OFF_SEC: float = 0.35
const TV_POWER_ON_SEC: float = 0.9
const TV_HIT_SFX_GAP: float = 0.25
const TV_DEATH_OFF_SEC: float = 0.55
const TV_DEATH_CHEW_SEC: float = 0.7
const TV_DEATH_HOLD_SEC: float = 0.3
const TV_HUM_DB: float = -16.0
const RUN_START_SEC: float = 1.0
const TV_POWER_FLASH_AT: float = 0.45
const RUN_FLASH_SEC: float = 0.25
const RUN_FLASH_WHITE: float = 3.0
const SAFE_BASE_SIZE: Vector2 = Vector2(480.0, 270.0)
const WIDE_ASPECT_EPS: float = 0.02
const ROOM_PROPS_LAYER: int = 121
const ROOM_IMAGE_SIZE: Vector2 = Vector2(3840.0, 1080.0)
const ROOM_IMAGE_MARGIN: float = 1.2
const TV_HUM_FULL_VIEW: float = 0.98
const TV_HUM_WIDE: float = 1.15
const ROOM_LAMP_SWING_DEG: float = 6.0
const ROOM_LAMP_PERIOD: float = 3.2
const CASSETTE_GRID_COLS: int = 5
const CASSETTE_SCALE: float = 0.465
const SCRATCH_AT: Vector2 = Vector2(30.0, 22.0)
const SCRATCH_PAGE: Vector2i = Vector2i(200, 44)
const SCRATCH_FONT: int = 16
const SCRATCH_GROW: int = 3
const SCRATCH_SIZE: float = 0.84
const SCRATCH_STRETCH: float = 1.3
const SCRATCH_LIP: int = 2
const SCRATCH_SKIP: float = 0.04
const SCRATCH_HAIRS: int = 260
const SCRATCH_TINT: float = 0.2
const SCRATCH_STONE: Color = Color(0.6, 0.57, 0.6, 0.9)
const SCRATCH_SHADOW: Color = Color(0.02, 0.015, 0.03, 0.95)
const GRAVE_MODEL: String = "gravestone_0"
const GRAVE_CANDLE_SCALE: float = 1.0
const GRAVE_AT: Vector2 = Vector2(30.0, -20.0)
const GRAVE_WIDTH: float = 38.0
const GRAVE_CANDLES: Array[Vector2] = [Vector2(6.0, -15.0), Vector2(56.0, -17.0)]
const GRAVE_KEEP: Rect2 = Rect2(-55.0, -70.0, 175.0, 155.0)
const GRAVE_MARGIN: Vector2 = Vector2(70.0, 80.0)
const GRAVE_FAR_MARGIN: Vector2 = Vector2(130.0, 60.0)
const SHELF_EYE: Vector3 = Vector3(-12.2, -4.1, 16.1)
const SHELF_Z: float = -3.0
const SHELF_BOX: Rect2 = Rect2(4.0, 22.0, 232.0, 190.0)
const SHELF_GRID: Vector2 = Vector2(10.0, 31.0)
const SHELF_STEP: Vector2 = Vector2(45.0, 45.0)
const SHELF_GAP: float = 4.5
const SHELF_BACK: float = 1.0
const SHELF_BOARD: float = 0.55
const SHELF_DRAWER: float = 40.0
const SHELF_TONE: float = 0.85
const BOARD_BEAT: float = 5.0
const BOARD_PULSE: float = 0.14
const PICK_ASK_SEC: float = 0.85
const PICK_ASK_STATIC: float = 0.25
const SKULL_VIEW: Vector2 = Vector2(960.0, 540.0)
const SKULL_EYE: float = 19.9
const OSD_GRAIN: float = 0.12
const SKULL_AT: Vector3 = Vector3(0.0, 0.05, 0.0)
const SKULL_SIZES: Array[float] = [0.58, 0.68, 0.72, 0.76, 0.72, 0.8]
const OSD_INSET: float = 10.0
const OSD_SIDE: float = 0.2
const OSD_SCREEN_COLOR: Color = Color(0.03, 0.06, 0.32)
const SKULL_SIDE_X: float = 5.4
const SKULL_SIDE_BACK: float = 0.7
const SKULL_SIDE_SCALE: float = 0.52
const SKULL_SLIDE_SPEED: float = 12.0
const SKULL_APPEARS: float = 0.55
const SKULL_GONE: float = 0.12
const SKULL_ZAP_SEC: float = 0.28
const SKULL_SHAKE: float = 0.09
const SKULL_LUNGE: float = 3.2
const SKULL_LOCKED: Color = Color(0.02, 0.012, 0.03)
const TUNE_RISE_SHARE: float = 0.8
const ARRIVE_CLEAR_SEC: float = 1.1
const ARRIVE_HOLD_SEC: float = 0.35
const ARRIVE_SEC: float = 1.35
const ARRIVE_LAND_SEC: float = 0.85
const ARRIVE_DROP: float = 190.0
const ARRIVE_DROP_SEC: float = 0.55
const TAPE_THICK: float = 0.2
const PICK_FADE_SEC: float = 0.25
const PICK_ARC: float = 1.4
const PICK_LEAN_DEG: float = 8.0
const PICK_TURN_DEG: float = 9.0
const PICK_DECK_WIDE: float = 2.72
const TV_FLAP_DEG: float = 108.0
const PICK_LOOK_SEC: float = 0.25
const PICK_PAN_SEC: float = 0.9
const PICK_SEAT_SEC: float = 1.9
const PICK_EJECT_SEC: float = 1.7
const PICK_DIVE_AT: float = 2.15
const PICK_DIVE_SEC: float = 1.0
const PICK_FLIGHT_END: float = 0.58
const PICK_SLIDE_END: float = 0.84
const PICK_DOOR: Vector4 = Vector4(0.3, 0.52, 0.85, 0.96)
const PICK_LEAVE: Vector2 = Vector2(0.04, 0.5)
const PICK_PEEK: Vector2 = Vector2(0.14, 0.6)
const PICK_DECK_EYE: Vector3 = Vector3(-4.2, 3.4, 11.0)
const PICK_MOUTH: float = 1.3
const PICK_INSIDE: float = -1.15
const PICK_JAM_DOOR: float = 0.4
const PICK_LIFT: float = 1.2
const PICK_GROW: float = 1.2
const PICK_SWING_DEG: float = 34.0
const PICK_SWING_SPEED: float = 2.2
const PICK_SPIN_SEC: float = 0.45
const PICK_TONE: Vector3 = Vector3(1.0, 0.96, 0.98)
const PICK_ROOM_LIGHT: float = 0.85
const PICK_STATIC: Vector2 = Vector2(0.12, 0.75)
const PICK_SCREEN_COLOR: Color = Color(0.03, 0.06, 0.07)
const PICK_ZOOM_FILL: float = 0.9
const PICK_SURFACE_SEC: float = 0.9
const CASSETTE_BOB_PX: float = 1.0
const CASSETTE_BOB_PERIOD: float = 1.2
const CASSETTE_RETURN_DEATH_SEC: float = 1.2
const CASSETTE_RETURN_WIN_SEC: float = 1.6
const HD_HEARTBEAT_HP: float = 0.35                          # ниже этой доли здоровья слышно сердцебиение (новый стиль)
const HD_TURN_SEC: float = 0.12                              # разворот героя влево-вправо
const HD_PROPS_WALKABLE: Array = ["corpse", "bones"]          # лежат на полу: можно наступать
const HD_PROPS_DEPTH: Dictionary = {"container": 26.0, "car_wreck": 24.0, "fence": 5.0, "lamp": 5.0, "barrel_fire": 9.0, "toilet": 8.0, "gravestone": 7.0, "fridge": 9.0, "tires": 12.0}
const HD_PROPS_DEPTH_DEFAULT: float = 14.0
const HD_PROPS_FOOT_WIDTH: float = 0.82                      # ширина преграды относительно ширины картинки
const HD_PROPS_LAMP_POLE: float = 5.0
const HD_PROPS_SCALE: float = 0.6                            # декорации мельче: игрок и враги крупнее фона
const HD_PROPS_TINT: Color = Color(0.56, 0.55, 0.62)           # приглушены и холодные: сразу видно, что это фон, а не враг
const HD_PROPS_FADE_MIN_H: float = 30.0                      # выше этого декорация просвечивает, когда герой за ней
const HD_PROPS_FADE_ALPHA: float = 0.4
const HD_PROPS_FADE_BELOW: float = 4.0
const HD_HALO_ALPHA: float = 0.22                           # сила ореола вокруг снарядов и XP
const HD_ABERRATION_HIT: float = 0.006                       # хроматическая вспышка при уроне
const HD_PROPS_BIG: Array = ["container", "car_wreck", "mattress", "sofa", "bathtub", "fridge"]   # огромное и броское на арену не ставим
const HD_PROPS_JUNK_SHARE: float = 0.7                       # доля мелкого мусора среди декораций
const HD_LIGHT_CULL_DIST: float = 330.0                       # фонари дальше этого от героя не светят (их всё равно не видно)
const HD_PROPS_EDGE: int = 90                                 # декораций по периметру арены (новая рисовка)
const HD_PROPS_EDGE_DEPTH: float = 46.0                      # насколько вглубь от края
const HD_PROPS_INNER: int = 55                               # декораций внутри
const HD_PROPS_CLEAR_RADIUS: float = 130.0                   # вокруг центра (старт героя) пусто
const HD_PROPS_LIGHTS: int = 7                               # фонарей и бочек с огнём на арене
const HD_ZONE_GRID: int = 6
const HD_FLAT_GRID: int = 12
const HD_PROPS_INNER_GRID: int = 8
const HD_ZONE_SIZE_MIN: float = 0.6
const HD_ZONE_SIZE_MAX: float = 1.1
const HD_PROPS_FLAT: int = 150
const HD_FLAT_SIZE_MIN: float = 0.45
const HD_FLAT_SIZE_MAX: float = 0.85
const HD_FLAT_ALPHA: float = 0.85
const HD_PROPS_SIZE_MIN: float = 0.7
const HD_PROPS_SIZE_MAX: float = 1.5
const HD_PROPS_MIN_GAP: float = 24.0                         # минимальное расстояние между декорациями
const HD_DEATH_GROSS_CHANCE: float = 0.22                    # шанс, что смерть врага сопровождается пердежом, отрыжкой, рвотой или хлюпом (новый стиль)

const INTRO_CREEP_SEC: float = 3.4
const INTRO_RISE_SEC: float = 2.4
const INTRO_CLEAR_NEAR: float = 1.9
const INTRO_CLEAR_AFTER_FRAMES: int = 4
const INTRO_PATH_MARGIN: float = 90.0
const INTRO_TALL: float = 75.0
const INTRO_WIDE: float = 600.0
const INTRO_ARM_SEC: float = 0.4
const INTRO_SKIP_TAIL_SEC: float = 0.35
const INTRO_FROM: Vector3 = Vector3(-230.0, 30.0, 1860.0)
const INTRO_EDGE: Vector3 = Vector3(-60.0, 44.0, 1420.0)
const INTRO_LOOK: Vector3 = Vector3(0.0, 40.0, 700.0)
const INTRO_FOG: Vector2 = Vector2(1.6, 15.0)
const INTRO_FOG_LIFT: float = 2.2
const INTRO_STEP_SPEED: float = 4.2
const INTRO_BOB: float = 3.0
const INTRO_SWAY_SPEED: float = 1.3
const INTRO_SWAY: float = 34.0
const INTRO_SOUNDS: Array[StringName] = [&"whisper", &"creak", &"moan"]
const INTRO_SOUND_AT: Array[float] = [0.3, 1.7, 3.0]
const INTRO_EYES: Array[Vector3] = [Vector3(-330.0, 34.0, 1640.0), Vector3(-40.0, 22.0, 1540.0), Vector3(-250.0, 58.0, 1420.0), Vector3(150.0, 30.0, 1330.0), Vector3(-420.0, 40.0, 1250.0)]
const INTRO_EYE_COLOR: Color = Color(1.0, 0.86, 0.1)
const INTRO_EYE_SIZE: float = 5.0
const INTRO_EYE_ODD: float = 1.45
const INTRO_EYE_GAP: float = 6.0
const INTRO_EYE_FLEE: float = 170.0
const INTRO_BLINK_SPEED: float = 2.6
const INTRO_BLINK_AT: float = 0.92

const JELLY_STIFFNESS: float = 120.0
const JELLY_DAMPING: float = 9.0
const JELLY_SLICE: float = 0.008
const JELLY_MAX_DELTA: float = 0.05
const JELLY_LIMIT: float = 1.5
const JELLY_HUD: float = 1.1
const JELLY_LAYERS: Array[NodePath] = [^"Hud", ^"WaveBanner"]

const LAUNCH_LAYER: int = 130
const LAUNCH_FOV: float = 24.0
const LAUNCH_PIXEL: float = 2.0
const LAUNCH_ROOM_DIM: float = 0.62
const LAUNCH_FADE_SEC: float = 1.0
const LAUNCH_WALK_SEC: float = 2.7
const LAUNCH_SIT_SEC: float = 0.75
const LAUNCH_LEAN_SEC: float = 0.75
const LAUNCH_CLICK_AT: float = 4.3
const LAUNCH_END_SEC: float = 4.5
const LAUNCH_ARM_SEC: float = 0.35
const LAUNCH_OUT_SEC: float = 0.22
const LAUNCH_MAX_DELTA: float = 0.05
const LAUNCH_STEP_SEC: float = 0.46
const LAUNCH_BOB: float = 0.85
const LAUNCH_ROLL: float = 1.6
const LAUNCH_DIP: float = 1.1
const LAUNCH_SEAT: float = 1.12
const LAUNCH_FROM: Vector3 = Vector3(-19.0, 7.0, 72.0)
const LAUNCH_NEAR: Vector3 = Vector3(-3.0, 5.0, 13.0)
const LAUNCH_LOOK: Vector3 = Vector3(0.0, -1.8, 0.0)
const LAUNCH_WALL_Z: float = -5.0
const LAUNCH_FLOOR_Y: float = -9.6
const LAUNCH_WALL_TONE: Vector3 = Vector3(0.5, 0.47, 0.54)
const LAUNCH_PROP_TONE: Vector3 = Vector3(0.78, 0.74, 0.78)
const LAUNCH_LAMP_AT: Vector3 = Vector3(12.4, 11.0, 1.5)
const LAUNCH_LAMP_SCALE: float = 3.2
const LAUNCH_GLOW: float = 0.55
const LAUNCH_GLOW_SIZE: float = 12.0
const LAUNCH_PROPS: Array = [["crate", Vector3(13.4, -9.6, 3.6), 2.3, -22.0], ["junk", Vector3(-16.5, -9.6, 17.0), 2.6, 15.0], ["junk", Vector3(17.5, -9.6, 29.0), 2.4, -35.0], ["jar", Vector3(9.4, -9.6, 7.0), 2.2, -8.0], ["slipper", Vector3(5.0, -9.5, 15.0), 2.4, 30.0], ["slipper", Vector3(2.2, -9.5, 17.5), 2.4, -50.0], ["mattress", Vector3(17.0, -9.5, 15.0), 3.0, -68.0], ["remote", Vector3(-5.5, -9.5, 15.5), 2.2, 40.0], ["tape", Vector3(-9.0, -9.5, 24.0), 2.4, -20.0], ["junk", Vector3(-22.0, -9.6, 44.0), 2.8, 40.0]]


const TUNABLE: Array[StringName] = [
	&"ENEMY_HP_MULT",
	&"WAVE_HP_GROWTH",
	&"WAVE_HP_QUAD",
	&"WAVE_DAMAGE_GROWTH",
	&"WAVE_DAMAGE_QUAD",
	&"BOSS_HP_MULT",
	&"BOSS_SOLO_HP_MULT",
	&"ELITE_HP_MULT",
	&"BOSS_CURVE_BASE",
	&"BOSS_CURVE_GROWTH",
	&"BOSS_CURVE_QUAD",
	&"ENEMY_SPEED_GLOBAL",
	&"WAVE_ENEMIES_BASE",
	&"WAVE_ENEMIES_PER_WAVE",
	&"WAVE_ENEMIES_LATE",
	&"ENEMY_DAMAGE_MULT",
	&"WAVE_EARLY_HP",
	&"WAVE_EARLY_DAMAGE",
	&"WAVE_EARLY_COUNT",
	&"COIN_PER_XP",
]


func apply_overrides(values: Dictionary) -> void:
	for key: String in values:
		var value: Variant = values[key]
		if key == "_scale":
			_apply_scales(value)
		elif key == "_hero_scale":
			_apply_hero_scales(value)
		elif TUNABLE.has(StringName(key)):
			_apply_tunable(key, value)


func _apply_tunable(key: String, value: Variant) -> void:
	var current: Variant = get(key)
	if current is Array:
		var target: Array = current
		if value is Dictionary and value.has("mul_list"):
			var factors: Array = value["mul_list"]
			for i: int in mini(target.size(), factors.size()):
				target[i] = target[i] * float(factors[i])
		else:
			target.assign(value)
	elif value is Dictionary and value.has("mul"):
		set(key, type_convert(float(current) * float(value["mul"]), typeof(current)))
	else:
		set(key, type_convert(value, typeof(current)))


func _scale_numbers(data: Variant, factor: float, skip: Array[String]) -> void:
	if data is Dictionary:
		var table: Dictionary = data
		for k: Variant in table.keys():
			if skip.has(String(k)):
				continue
			var v: Variant = table[k]
			if v is Dictionary:
				_scale_numbers(v, factor, skip)
			elif v is float:
				table[k] = v * factor
			elif v is int:
				table[k] = roundi(float(v) * factor)


func _apply_scales(groups: Dictionary) -> void:
	for group: String in groups:
		var table: Dictionary = get(group)
		var factors: Dictionary = groups[group]
		for id: Variant in table.keys():
			if not factors.has(String(id)):
				continue
			var entry: Dictionary = table[id]
			var factor: float = float(factors[String(id)])
			if group == "ITEMS":
				for part: String in ["mods", "fx"]:
					if entry.has(part):
						_scale_numbers(entry[part], factor, [])
			elif group == "WEAPONS":
				if entry.has("damage"):
					entry["damage"] = float(entry["damage"]) * factor


func _apply_hero_scales(factors: Dictionary) -> void:
	for id: Variant in CHARACTERS.keys():
		if not factors.has(String(id)):
			continue
		var mods: Dictionary = CHARACTERS[id].get("mods", {})
		var factor: float = float(factors[String(id)])
		for stat: Variant in mods.keys():
			if float(mods[stat]) > 0.0:
				mods[stat] = float(mods[stat]) * factor
