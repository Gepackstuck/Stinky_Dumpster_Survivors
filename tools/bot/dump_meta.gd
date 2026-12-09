extends SceneTree

const SKILL_FX: Array[StringName] = [&"pets", &"turrets", &"dogs", &"pigeons", &"mines", &"lamps", &"mortars", &"ghost_granny", &"ghost_drunk", &"dash", &"ult", &"dash_cost", &"dash_charges", &"puddle", &"cloud", &"ink", &"drunk"]


func _initialize() -> void:
	await process_frame
	var balance: Node = root.get_node("Balance")
	var manual_items: Array = []
	for id: Variant in balance.ITEMS.keys():
		var fx: Dictionary = balance.ITEMS[id].get("fx", {})
		if fx.keys().any(func(k: Variant) -> bool: return SKILL_FX.has(StringName(k))):
			manual_items.append(String(id))
	var manual_weapons: Array = []
	for id: Variant in balance.WEAPONS.keys():
		if balance.WEAPONS[id].get("structure", false):
			manual_weapons.append(String(id))
	var meta: Dictionary = {"manual_items": manual_items, "manual_weapons": manual_weapons, "heroes": balance.CHARACTERS.keys().map(func(k: Variant) -> String: return String(k)),
			"items": balance.ITEMS.keys().map(func(k: Variant) -> String: return String(k)), "weapons": balance.WEAPONS.keys().map(func(k: Variant) -> String: return String(k))}
	var file: FileAccess = FileAccess.open("res://tools/bot/meta.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(meta, "\t"))
	file.close()
	print("META ", manual_items.size(), " ", manual_weapons.size())
	quit()
