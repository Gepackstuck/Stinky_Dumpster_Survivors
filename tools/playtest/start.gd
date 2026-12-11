extends Node
## Ручная игра с зафиксированным балансом фермы; обучение не запускается.

const BALANCE_PATH: String = "res://tools/playtest/balance.json"
const BALANCE_SHA256: String = "99e148422340770ad0a9e17ea2fb8797b55ffc13f23bc4f8c95753d6270b0e94"
const MENU_PATH: String = "res://scenes/ui/main_menu.tscn"


func _ready() -> void:
	var text: String = FileAccess.get_file_as_string(BALANCE_PATH)
	if text.sha256_text() != BALANCE_SHA256:
		push_error("Playtest balance checksum mismatch")
		get_tree().quit(1)
		return
	var values: Variant = JSON.parse_string(text)
	if not values is Dictionary:
		push_error("Invalid playtest balance")
		get_tree().quit(1)
		return
	Balance.apply_overrides(values)
	Settings.art_style = "new"
	Settings.tilt_view = true
	Engine.max_fps = Settings.fps_limit
	ArtStyle.apply_ui()
	DisplayServer.window_set_title("Помойка Survivors — баланс frozen1")
	print("PLAYTEST balance=frozen1 sha256=%s hp_mult=%s damage_mult=%s early_count=%s" % [
		BALANCE_SHA256, Balance.ENEMY_HP_MULT, Balance.ENEMY_DAMAGE_MULT, Balance.WAVE_EARLY_COUNT])
	_open_menu.call_deferred()


func _open_menu() -> void:
	var error: Error = get_tree().change_scene_to_file(MENU_PATH)
	if error != OK:
		push_error("Cannot open playtest menu: %s" % error_string(error))
		get_tree().quit(1)
