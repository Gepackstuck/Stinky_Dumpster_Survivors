extends Node

const CHARS: GDScript = preload("res://scripts/systems/character_library.gd")
const ITEMS_LIB: GDScript = preload("res://scripts/systems/item_library.gd")
const PERKS: GDScript = preload("res://scripts/systems/perk_library.gd")
const ENEMY_NAMES: GDScript = preload("res://scripts/systems/enemy_names.gd")


func _ready() -> void:
	var balance: Node = get_node("/root/Balance")
	var out: Dictionary = {"heroes": {}, "items": {}, "weapons": {}, "perks": {}, "enemies": {}, "stats": {}, "danger": []}
	for id: Variant in balance.CHARACTERS.keys():
		out["heroes"][String(id)] = CHARS.title(id)
	for id: Variant in balance.ITEMS.keys():
		if ITEMS_LIB._TITLES.has(id):
			out["items"][String(id)] = ITEMS_LIB.title(id)
	for id: Variant in balance.WEAPONS.keys():
		var key: StringName = StringName("w_" + String(id))
		if PERKS._TITLES.has(key):
			out["weapons"][String(id)] = PERKS.title(key)
		elif ITEMS_LIB._TITLES.has(id):
			out["weapons"][String(id)] = ITEMS_LIB.title(id)
	for id: StringName in [&"speed", &"regen", &"double_shot", &"loot_goblin"]:
		out["perks"][String(id)] = PERKS.title(id)
	for id: Variant in balance.ENEMIES.keys():
		out["enemies"][String(id)] = {"name": ENEMY_NAMES.title(id), "rows": int(balance.ENEMIES[id].get("anim_rows", 1))}
	for k: Variant in ITEMS_LIB._STAT_LABELS.keys():
		out["stats"][String(k)] = ITEMS_LIB._STAT_LABELS[k]
	for d: Dictionary in balance.DANGER_LEVELS:
		out["danger"].append(d["name"])
	var file: FileAccess = FileAccess.open("res://tools/bot/names.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(out, "\t"))
	file.close()
	print("NAMES ", out["items"].size(), " ", out["weapons"].size())
	get_tree().quit()
