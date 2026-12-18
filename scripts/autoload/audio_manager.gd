extends Node
## Звуки и музыка. Autoload: AudioManager. Звуки - assets/sfx/<имя>.wav, музыка - assets/music/<имя>.wav (луп).
## Слушает EventBus (смерти, урон, волны, уровни...) - системы сами звук не дёргают.
## Против звуковой каши: один и тот же звук не чаще MIN_GAP, лимит одновременных голосов, лёгкий разброс высоты.
## У частых звуков есть варианты (<имя>_2.wav, <имя>_3.wav) - берётся случайный, чтобы не долбило одно и то же.
## Музыка: боевые треки сменяются от волны к волне, у элиты и боссов свой трек, в меню и на кладбище - свой.

const VOICES: int = 16
const CLASS_WINDOW_SEC: float = 1.0
const CLASS_OF: Dictionary = {&"hit": &"impact", &"hit_crit": &"impact", &"wet_hit": &"impact", &"bone_crack": &"impact", &"weapon": &"weapon", &"shoot": &"weapon", &"swing": &"weapon",
		&"pickup": &"pickup", &"enemy_death": &"death", &"kill_note": &"death", &"gore_burst": &"death", &"fart": &"gross", &"burp": &"gross", &"puke": &"gross", &"poop_splat": &"gross", &"hiccup": &"gross", &"explosion": &"boom"}
const CLASS_CAP: Dictionary = {&"impact": 5, &"weapon": 8, &"pickup": 7, &"death": 6, &"gross": 2, &"boom": 4}   # звуков класса за секунду: больше - каша, лишние отбрасываем
const PRIO_HIGH: Array[StringName] = [&"player_hurt", &"level_up", &"wave_horn", &"death", &"win", &"boss_roar", &"buy", &"combo", &"streak_break", &"warn", &"ui_select", &"ui_move", &"dash"]
const PRIO_LOW: Array[StringName] = [&"hit", &"hit_crit", &"wet_hit", &"bone_crack", &"pickup", &"fart", &"burp", &"puke", &"poop_splat", &"hiccup", &"gore_burst"]
const GORE_GAP_SEC: float = 0.2
const GROSS_GAP_SEC: float = 1.5
const MIN_GAP: Dictionary = {&"weapon": 0.08, &"w_mosin": 0.25, &"w_frying_pan": 0.15, &"w_shovel": 0.15, &"enemy_death": 0.05, &"kill_note": 0.045, &"hit": 0.09, &"hit_crit": 0.1, &"shoot": 0.05, &"swing": 0.07, &"pickup": 0.035, &"warn": 0.15}
const DEFAULT_GAP: float = 0.03
const VOLUME_DB: Dictionary = {&"fart": -12.0, &"burp": -12.0, &"puke": -11.0, &"poop_splat": -12.0, &"hiccup": -13.0, &"wet_hit": -13.0, &"bone_crack": -11.0, &"gore_burst": -11.0, &"kill_note": -8.0, &"pickup": -13.0, &"hit": -10.0, &"hit_crit": -12.0, &"shoot": -14.0, &"swing": -12.0, &"enemy_death": -7.0,
		&"ui_move": -10.0, &"ui_select": -8.0, &"warn": -8.0, &"player_hurt": -5.0, &"explosion": -6.0, &"truck_horn": -8.0, &"wave_horn": -4.0,
		&"weapon": -12.0, &"w_mosin": -5.0, &"w_pipe_gun": -8.0, &"w_frying_pan": -9.0, &"w_shovel": -9.0, &"w_spray_can": -16.0, &"w_blowtorch": -16.0, &"w_laser_pointer": -17.0}
const MUSIC_FADE_SEC: float = 0.8
const BATTLE_TRACKS: Array[StringName] = [&"battle_a", &"battle_b", &"battle_c", &"battle_d", &"battle_e"]
const DUMP_TRACKS: Array[StringName] = [&"dump_a", &"dump_b", &"dump_c"]   # новая рисовка: «помойный оркестр» (пердящий бас, кости, отрыжки в аккорд)
const TUNED: Array[StringName] = []   # настроены в ре минор: высоту меняем только по ладу
const TUNED_STEPS: Array[int] = [0, 0, 3, 5, 7, -5, 12]   # полутона минорной пентатоники: любой сдвиг остаётся в тональности
const KILL_SCALE: Array[int] = [0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24]   # серия убийств поднимается по пентатонике - бойня играет арпеджио
const KILL_CHAIN_SEC: float = 0.9
const SHOP_TRACKS: Array[StringName] = [&"shop", &"shop_b", &"shop_c"]   # Ларёк: случайный, не тот же подряд
const PICKUP_SCALE: Array[int] = [-12, -9, -7, -5, -2, 0, 3, 5, 7]   # подбор подряд - вверх по минорной пентатонике (тон меню), как в Brotato
const PICKUP_CHAIN_SEC: float = 0.45

var _silent_run: bool = false
var _players: Array[AudioStreamPlayer] = []
var _next: int = 0
var _last_play: Dictionary = {}
var _cache: Dictionary = {}
var _music: AudioStreamPlayer = null
var _music_name: StringName = &""
var _variants: Dictionary = {}   # имя звука -> сколько вариантов лежит в assets/sfx
var _pickup_step: int = 0
var _class_times: Dictionary = {}
var _voice_prio: Array[int] = []
var _gore_last: float = -10.0
var _gross_last: float = -10.0
var stats: Dictionary = {"played": {}, "capped": {}, "stolen": 0, "dropped": 0}
var _pickup_last: float = -10.0
var _kill_step: int = 0
var _kill_last: float = -10.0


func _ready() -> void:
	_silent_run = DisplayServer.get_name() == "headless" and AudioServer.get_driver_name() == "Dummy"
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i: int in VOICES:
		var p: AudioStreamPlayer = AudioStreamPlayer.new()
		add_child(p)
		_players.append(p)
		_voice_prio.append(0)
	_music = AudioStreamPlayer.new()
	add_child(_music)
	_amb = AudioStreamPlayer.new()   # новый стиль: фон ужаса поверх музыки (гул, ветер, редкие удары)
	add_child(_amb)
	_scare = AudioStreamPlayer.new()
	add_child(_scare)
	_beat = AudioStreamPlayer.new()
	add_child(_beat)
	_scare_timer = Timer.new()
	_scare_timer.one_shot = true
	_scare_timer.timeout.connect(_on_scare_timer)
	add_child(_scare_timer)
	EventBus.run_started.connect(_horror_start)
	EventBus.player_died.connect(_horror_stop)
	EventBus.run_won.connect(_horror_stop)
	EventBus.enemy_died.connect(func(id: StringName, _at: Vector2) -> void:
		if Balance.ENEMIES.get(id, {}).has("anim_rows"):   # босс: взрыв и его собственный рёв
			play_sfx(&"explosion")
			play_sfx_or(StringName("r_" + String(id)), &"boss_roar", 0.0)
		else:
			play_sfx(&"enemy_death")
			var now_s: float = Time.get_ticks_msec() / 1000.0
			if randf() < 0.07 and now_s - _gross_last >= 1.2:   # изредка: помойка отзывается пердежом, отрыжкой, шлепком
				_gross_last = now_s
				play_sfx([&"fart", &"burp", &"poop_splat"][randi() % 3], 0.05))
	EventBus.player_hit.connect(func(_d: float) -> void: play_sfx(&"player_hurt"))
	EventBus.xp_collected.connect(func(_a: int) -> void: _play_pickup())
	EventBus.melee_hit.connect(func(weapon_id: StringName, _hits: int) -> void:
		play_sfx_or(StringName("w_" + String(weapon_id)), &"hit_crit", 0.06)
		if weapon_id in Balance.MEAT_WEAPONS:   # мясной слой: звонкий удар + мокрый хруст
			play_sfx(&"wet_hit", 0.12))
	EventBus.enemy_hurt.connect(func(crit: bool, weight: float) -> void:
		play_sfx(&"hit_crit" if crit else &"hit", 0.08)
		if weight >= 2.0:   # тяжёлая цель: низкий слой под ударом
			play_sfx(&"wet_hit", 0.0, 0.72))
	EventBus.player_leveled_up.connect(func(_l: int) -> void: play_sfx(&"level_up"))
	EventBus.wave_started.connect(_on_wave_started)
	EventBus.wave_ended.connect(func(_w: int) -> void: play_music(_shop_track()))
	EventBus.boss_spawned.connect(func(id: StringName) -> void:
		_end_silence()
		play_sfx(&"warn", 0.0)
		play_sfx_or(StringName("r_" + String(id)), &"boss_roar", 0.0))
	EventBus.dash_used.connect(func(_at: Vector2) -> void: play_sfx(&"dash"))
	EventBus.player_died.connect(func() -> void:
		stop_music()
		play_sfx(&"death"))
	EventBus.run_won.connect(func() -> void:
		stop_music()
		play_sfx(&"win"))
	EventBus.item_combo.connect(func(_c: StringName) -> void: play_sfx(&"combo"))
	EventBus.perk_chosen.connect(func(_p: StringName) -> void: play_sfx(&"buy"))
	EventBus.streak_changed.connect(func(_t: int, _b: float, broken: bool) -> void:
		if broken:
			play_sfx(&"streak_break"))
	EventBus.weapon_fired.connect(func(kind: StringName, weapon_id: StringName) -> void:   # у каждого оружия свой звук
		play_sfx_or(StringName("w_" + String(weapon_id)), kind, 0.08) if weapon_id != &"" else play_sfx(kind, 0.12))
	EventBus.telegraph_shown.connect(func() -> void: play_sfx(&"warn"))
	Settings.changed.connect(_apply_music_volume)
	get_viewport().gui_focus_changed.connect(func(_c: Control) -> void: play_sfx(&"ui_move"))


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		AudioServer.set_bus_mute(0, true)
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		AudioServer.set_bus_mute(0, false)


## Трек волны: элита и боссы - свой, остальные боевые по кругу (каждая волна - следующий).
func battle_track() -> StringName:
	if GameState.wave_kind in [&"boss", &"elite"] or GameState.wave == Balance.WAVE_COUNT:
		return &"dump_boss" if ArtStyle.is_hd() and _stream(&"dump_boss", "music") != null else &"boss"
	if ArtStyle.is_hd() and _stream(DUMP_TRACKS[0], "music") != null:
		return DUMP_TRACKS[maxi(GameState.wave - 1, 0) % DUMP_TRACKS.size()]
	return BATTLE_TRACKS[maxi(GameState.wave - 1, 0) % BATTLE_TRACKS.size()]


var _last_shop: StringName = &""
var _silenced: bool = false          # тишина перед боссом: музыка ушла, остаются только важные звуки
var _silence_token: int = 0


func _shop_track() -> StringName:
	var pool: Array = SHOP_TRACKS.filter(func(t: StringName) -> bool: return t != _last_shop)
	_last_shop = pool[randi() % pool.size()]
	return _last_shop


func _play_pickup() -> void:
	var now: float = Time.get_ticks_msec() / 1000.0
	_pickup_last = now
	play_sfx(&"pickup", 0.08)   # без мелодии: мягкий «плюх», лёгкий разброс высоты


## Новая рисовка: каждое убийство - нота костяной маримбы; убийства подряд идут вверх по ладу, пауза - серия начинается с тоники.
func _play_kill_note() -> void:
	var now: float = Time.get_ticks_msec() / 1000.0
	_kill_step = (_kill_step + 1) % KILL_SCALE.size() if now - _kill_last < KILL_CHAIN_SEC else 0
	_kill_last = now
	play_sfx(&"kill_note", 0.0, pow(2.0, KILL_SCALE[_kill_step] / 12.0))


## Семья звука для громкости и интервала: e_* - смерть врага (один общий интервал, иначе толпа умирает какофонией),
## w_* - оружие (у каждого свой интервал).
func _family(sfx_name: StringName) -> StringName:
	if String(sfx_name).begins_with("e_"):
		return &"enemy_death"
	if String(sfx_name).begins_with("w_"):
		return &"weapon"
	return sfx_name


func _tuned(sfx_name: StringName) -> bool:
	for t: StringName in TUNED:
		if String(sfx_name).begins_with(String(t)):
			return true
	return false


func _variant(sfx_name: StringName) -> StringName:
	if not _variants.has(sfx_name):
		var count: int = 1
		while ResourceLoader.exists("res://assets/sfx/%s_%d.wav" % [sfx_name, count + 1]):
			count += 1
		_variants[sfx_name] = count
	var k: int = randi() % int(_variants[sfx_name])
	return sfx_name if k == 0 else StringName("%s_%d" % [sfx_name, k + 1])


func _stream(sfx_name: StringName, folder: String) -> AudioStream:
	var key: String = folder + String(sfx_name)
	if not _cache.has(key):
		var path: String = "res://assets/%s/%s.wav" % [folder, sfx_name]
		_cache[key] = load(path) if ResourceLoader.exists(path) else null
	return _cache[key]


## Свой звук (w_/e_/r_...), а если его нет - общий.
func play_sfx_or(sfx_name: StringName, fallback: StringName, pitch_var: float = 0.05) -> void:
	if _silent_run or Profile.sandbox or Settings.sfx_volume <= 0.0:
		return
	play_sfx(sfx_name if _stream(sfx_name, "sfx") != null else fallback, pitch_var)   # _stream кеширует и «нет файла»


## Проиграть короткий звук по имени (pitch_var - разброс высоты, чтобы повторы не резали ухо).
func play_sfx(sfx_name: StringName, pitch_var: float = 0.05, pitch: float = 1.0) -> void:
	if _silent_run or Settings.sfx_volume <= 0.0 or Profile.sandbox:   # тесты и боты - без звука
		return
	if _silenced and sfx_name not in PRIO_HIGH and sfx_name != &"boss_roar":
		return
	var now: float = Time.get_ticks_msec() / 1000.0
	var family: StringName = _family(sfx_name)
	var gap_key: StringName = &"enemy_death" if family == &"enemy_death" else sfx_name
	if now - float(_last_play.get(gap_key, -1.0)) < float(MIN_GAP.get(sfx_name, MIN_GAP.get(family, DEFAULT_GAP))):
		return
	var stream: AudioStream = _stream(_variant(sfx_name), "sfx")
	if stream == null:
		return
	var cls: StringName = CLASS_OF.get(sfx_name, CLASS_OF.get(family, &""))
	if cls != &"":
		var times: Array = _class_times.get(cls, [])
		while not times.is_empty() and now - float(times[0]) > CLASS_WINDOW_SEC:
			times.pop_front()
		if times.size() >= int(CLASS_CAP[cls]):
			stats["capped"][cls] = int(stats["capped"].get(cls, 0)) + 1
			_class_times[cls] = times
			return
		times.append(now)
		_class_times[cls] = times
	var prio: int = 2 if sfx_name in PRIO_HIGH else (0 if sfx_name in PRIO_LOW or cls == &"weapon" else 1)
	var idx: int = _free_voice(prio)
	if idx < 0:
		stats["dropped"] = int(stats["dropped"]) + 1
		return
	_last_play[gap_key] = now
	stats["played"][cls if cls != &"" else sfx_name] = int(stats["played"].get(cls if cls != &"" else sfx_name, 0)) + 1
	var p: AudioStreamPlayer = _players[idx]
	_voice_prio[idx] = prio
	p.stream = stream
	if ArtStyle.is_hd() and _tuned(sfx_name):
		p.pitch_scale = pitch * pow(2.0, TUNED_STEPS[randi() % TUNED_STEPS.size()] / 12.0)
	else:
		p.pitch_scale = pitch * randf_range(1.0 - pitch_var, 1.0 + pitch_var)
	p.volume_db = linear_to_db(Settings.sfx_volume) + float(VOLUME_DB.get(sfx_name, VOLUME_DB.get(family, 0.0)))
	p.play()


## Свободный голос; если все заняты - перебиваем самый тихий по важности, но только ниже по приоритету, и не новее 0.15 с.
func _free_voice(prio: int) -> int:
	for k: int in _players.size():
		var i: int = (_next + k) % _players.size()
		if not _players[i].playing:
			_next = (i + 1) % _players.size()
			return i
	var best: int = -1
	var best_pos: float = 0.15
	for i: int in _players.size():
		if _voice_prio[i] < prio and _players[i].get_playback_position() > best_pos:
			best = i
			best_pos = _players[i].get_playback_position()
	if best >= 0:
		stats["stolen"] = int(stats["stolen"]) + 1
	return best


## Счётчики звука за прошедший интервал (для журнала забега).
func take_stats() -> Dictionary:
	var out: Dictionary = stats.duplicate(true)
	stats = {"played": {}, "capped": {}, "stolen": 0, "dropped": 0}
	var busy: int = 0
	for p: AudioStreamPlayer in _players:
		if p.playing:
			busy += 1
	out["busy"] = busy
	return out


## Тишина перед боссом: музыка гаснет, лишние звуки замолкают. Длится не дольше BOSS_SILENCE_SEC,
## а если босс вышел раньше - _end_silence() вернёт звук сразу.
func silence_pre_boss(sec: float) -> void:
	if Settings.impact <= 0 or Profile.sandbox:
		return
	_silenced = true
	_silence_token += 1
	var token: int = _silence_token
	var tw: Tween = create_tween()
	tw.tween_property(_music, "volume_db", -40.0, 0.2)
	await get_tree().create_timer(sec, true, false, true).timeout
	if token == _silence_token:
		_end_silence()


func _end_silence() -> void:
	if not _silenced:
		return
	_silenced = false
	_silence_token += 1
	if _music.playing:
		_music.volume_db = _music_db()


func _on_wave_started(wave: int) -> void:
	if wave == 1 and TiltIntro.active != null:
		play_music(&"menu")
		await TiltIntro.active.finished
	play_sfx(&"wave_horn")
	play_music(battle_track())


## Запустить музыкальный луп по имени (тот же - не перезапускает).
func play_music(music_name: StringName) -> void:
	if _silent_run or Profile.sandbox or _silenced:
		return
	if music_name == _music_name and _music.playing:
		return
	var stream: AudioStreamWAV = _stream(music_name, "music") as AudioStreamWAV
	if stream == null:
		return
	stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	stream.loop_end = int(stream.get_length() * stream.mix_rate)
	_music_name = music_name
	var tw: Tween = create_tween()
	if _music.playing:
		tw.tween_property(_music, "volume_db", -40.0, MUSIC_FADE_SEC * 0.5)
	tw.tween_callback(func() -> void:
		_music.stream = stream
		_music.volume_db = -40.0
		_music.play())
	tw.tween_property(_music, "volume_db", _music_db(), MUSIC_FADE_SEC)


func stop_music() -> void:
	_music_name = &""
	var tw: Tween = create_tween()
	tw.tween_property(_music, "volume_db", -40.0, MUSIC_FADE_SEC * 0.5)
	tw.tween_callback(_music.stop)


func _music_db() -> float:
	return linear_to_db(maxf(Settings.music_volume, 0.001)) - 6.0


func _apply_music_volume() -> void:
	if _music.playing:
		_music.volume_db = _music_db()


# --- Звук ужаса (новый стиль): фон-лупа, шёпот, скрипы, стоны, сердцебиение при малом здоровье ---
var _amb: AudioStreamPlayer
var _scare: AudioStreamPlayer
var _beat: AudioStreamPlayer
var _scare_timer: Timer
const SCARES: Array[StringName] = [&"fart", &"fart_2", &"fart_3", &"fart_4", &"fart_5", &"burp", &"burp_2", &"burp_3", &"puke", &"puke_2", &"hiccup", &"hiccup_2", &"drunk_moan", &"drunk_moan_2", &"bottle_clink", &"whisper", &"creak", &"moan"]   # случайный «фон помойки»: отрыжки, пердёж, рвота, икота, звон бутылок, редкий шёпот


func _horror_start() -> void:
	return   # фоновых шорохов, шёпота и сердцебиения больше нет: только музыка и чистые звуки, как в Brotato
	if Profile.sandbox or not ArtStyle.is_hd():
		return
	var stream: AudioStreamWAV = (_stream(&"amb_dump", "music") if _stream(&"amb_dump", "music") != null else _stream(&"amb_horror", "music")) as AudioStreamWAV
	if stream != null:
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_end = int(stream.get_length() * stream.mix_rate)
		_amb.stream = stream
		_amb.volume_db = linear_to_db(maxf(Settings.music_volume, 0.001)) - 14.0
		_amb.play()
	_scare_timer.start(randf_range(5.0, 9.0))


func _horror_stop() -> void:
	_amb.stop()
	_beat.stop()
	_scare_timer.stop()


func _on_scare_timer() -> void:
	if not ArtStyle.is_hd() or not _amb.playing:
		return
	var name: StringName = SCARES[randi() % SCARES.size()]
	var stream: AudioStream = _stream(name, "sfx")
	if stream != null and not get_tree().paused:
		_scare.stream = stream
		_scare.pitch_scale = pow(2.0, TUNED_STEPS[randi() % TUNED_STEPS.size()] / 12.0) if _tuned(name) else randf_range(0.85, 1.1)
		_scare.volume_db = linear_to_db(Settings.sfx_volume) - randf_range(8.0, 15.0)
		_scare.play()
	_scare_timer.start(randf_range(6.0, 16.0))


## Сердцебиение: громче и чаще, когда здоровья мало (вызывает игрок).
func heartbeat(strength: float) -> void:
	return
	if not ArtStyle.is_hd() or strength <= 0.0:
		return
	if not _beat.playing:
		_beat.stream = _stream(&"heartbeat", "sfx")
		_beat.volume_db = linear_to_db(Settings.sfx_volume) - 12.0 + 10.0 * strength
		_beat.pitch_scale = 0.9 + 0.5 * strength
		_beat.play()
