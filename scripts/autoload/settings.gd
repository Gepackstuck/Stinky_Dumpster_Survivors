extends Node
## Настройки игрока (user://settings.cfg): громкость звуков и музыки, полный экран, тряска экрана.
## Autoload: Settings. Сигнал changed - применить (AudioManager, камера).

signal changed

const PATH: String = "user://settings.cfg"
const BALANCE: GDScript = preload("res://scripts/autoload/balance.gd")
const ZOOM_KEY: String = "tilt_view_zoom"
const DISPLAY_OVERRIDE: String = "user://display.cfg"
const RETINA_DPI: int = 170
const TOOL_SCENES: String = "res://tools/"

var sfx_volume: float = 0.8     # 0..1
var music_volume: float = 0.6
var fullscreen: bool = true
var screen_shake: bool = true
var victory_cutscene: bool = true
var damage_numbers: int = 2         # цифры урона: 0 - нет, 1 - только криты, 2 - все   # ролик победы за воротами (можно выключить)
var fx_quality: int = 2             # эффекты: 0 низкое, 1 среднее, 2 высокое (постобработка, bloom, размытие, лучи)
var impact: int = 1                 # импакт боя: 0 выкл, 1 обычный, 2 максимум (частицы, стоп-кадры, пыль, хвосты)
var jelly: bool = true
var show_fps: bool = true        # счётчик FPS в углу экрана (F3 - вкл/выкл)
var fps_limit: int = 90
const FPS_LIMITS: Array[int] = [0, 90, 60]
var art_style: String = "new"   # new - рабочая HD-рисовка; pixel - старая классика, заморожена и будет удалена
const ART_STYLES: Array[String] = ["pixel", "new"]
var tilt_view: bool = OS.get_environment("FLAT") == ""
var tilt_zoom: float = BALANCE.TILT_ZOOM_DEFAULT
var language: String = "ru"     # ru / en (строки - translations/ui.csv, через tr())
const LANGUAGES: Array[String] = ["ru", "en"]


func _ready() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	if cfg.load(PATH) == OK:
		sfx_volume = float(cfg.get_value("audio", "sfx", sfx_volume))
		music_volume = float(cfg.get_value("audio", "music", music_volume))
		fullscreen = bool(cfg.get_value("video", "fullscreen", fullscreen))
		screen_shake = bool(cfg.get_value("video", "shake", screen_shake))
		victory_cutscene = bool(cfg.get_value("video", "victory_cutscene", victory_cutscene))
		damage_numbers = int(cfg.get_value("video", "damage_numbers", damage_numbers))
		show_fps = bool(cfg.get_value("video", "show_fps", show_fps))
		fps_limit = int(cfg.get_value("video", "fps_limit", fps_limit))
		jelly = bool(cfg.get_value("video", "jelly", jelly))
		fx_quality = clampi(int(cfg.get_value("video", "fx_quality", fx_quality)), 0, 2)
		impact = clampi(int(cfg.get_value("video", "impact", impact)), 0, 2)
		language = str(cfg.get_value("general", "language", language))
		tilt_zoom = clampf(float(cfg.get_value("video", ZOOM_KEY, tilt_zoom)), BALANCE.TILT_ZOOM_MIN, BALANCE.TILT_ZOOM_MAX)
		art_style = str(cfg.get_value("video", "art_style", art_style))
		if art_style == "real":   # старое имя убранного реалистичного стиля
			art_style = "new"
	TranslationServer.set_locale(language)
	_apply_window()
	_apply_fps_limit()
	_tune_display()


func save() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	cfg.set_value("audio", "sfx", sfx_volume)
	cfg.set_value("audio", "music", music_volume)
	cfg.set_value("video", "fullscreen", fullscreen)
	cfg.set_value("video", "shake", screen_shake)
	cfg.set_value("video", "victory_cutscene", victory_cutscene)
	cfg.set_value("video", "damage_numbers", damage_numbers)
	cfg.set_value("video", "show_fps", show_fps)
	cfg.set_value("video", "fps_limit", fps_limit)
	cfg.set_value("video", "jelly", jelly)
	cfg.set_value("video", "fx_quality", fx_quality)
	cfg.set_value("video", "impact", impact)
	cfg.set_value("video", ZOOM_KEY, tilt_zoom)
	cfg.set_value("general", "language", language)
	cfg.set_value("video", "art_style", art_style)
	TranslationServer.set_locale(language)
	cfg.save(PATH)
	_apply_window()
	_apply_fps_limit()
	changed.emit()


func change_zoom(direction: int) -> void:
	tilt_zoom = clampf(snappedf(tilt_zoom + Balance.TILT_ZOOM_STEP * direction, 0.01), Balance.TILT_ZOOM_MIN, Balance.TILT_ZOOM_MAX)
	save()


func _apply_fps_limit() -> void:
	if DisplayServer.get_name() == "headless" or _is_tool_run():
		return
	var refresh: float = DisplayServer.screen_get_refresh_rate(DisplayServer.window_get_current_screen())
	var capped: bool = fps_limit > 0 and (refresh <= 0.0 or float(fps_limit) < refresh - 0.5)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED if capped else DisplayServer.VSYNC_ENABLED)
	Engine.max_fps = fps_limit if capped else 0


func _is_tool_run() -> bool:
	return Array(OS.get_cmdline_args()).any(func(arg: String) -> bool: return arg.begins_with(TOOL_SCENES))


func _tune_display() -> void:
	if OS.get_name() != "macOS" or DisplayServer.get_name() == "headless" or _is_tool_run():
		return
	var screen: int = DisplayServer.window_get_current_screen()
	var wanted: bool = DisplayServer.screen_get_dpi(screen) >= RETINA_DPI
	if ProjectSettings.get_setting("display/window/dpi/allow_hidpi", true):
		wanted = DisplayServer.screen_get_scale(screen) >= DisplayServer.screen_get_max_scale()
	var cfg: ConfigFile = ConfigFile.new()
	cfg.set_value("display", "window/dpi/allow_hidpi", wanted)
	cfg.save(DISPLAY_OVERRIDE)


func _apply_window() -> void:
	if DisplayServer.get_name() == "headless" or OS.get_cmdline_args().has("--windowed"):
		return   # тесты и бот: окно не трогаем
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
