class_name ShopLibrary
extends RefCounted
## Витрина Ларька (Brotato): 4 слота с оружием и перками, цены растут с волной и тиром, заморозка, реролл.
## Предложение — словарь {kind: weapon|perk, id, tier, price, locked, sold}.


static func perk_id_of(weapon_id: StringName) -> StringName:
	return StringName("w_" + String(weapon_id))


static func base_price(kind: StringName, id: StringName) -> float:
	if kind == &"weapon":
		return float(Balance.WEAPON_PRICE.get(id, 20))
	return float(Balance.PERK_PRICE.get(id, 15))


static func price(kind: StringName, id: StringName, tier: int, wave: int) -> int:
	var raw: float = float(Balance.ITEMS[id]["price"]) if kind == &"item" else base_price(kind, id) * Balance.SHOP_PRICE_TIER_MULT[tier - 1]
	if id == ItemLibrary.TICKET and Balance.TICKET_PRICE_FIXED:
		return int(raw)   # билет всегда 5 говна
	raw *= 1.0 + Balance.SHOP_PRICE_WAVE_GROWTH * wave + Balance.SHOP_PRICE_WAVE_QUAD * wave * wave
	return maxi(roundi(raw * (1.0 - (GameState.discount_percent + GameState.card_discount) / 100.0)), 1)


## Пересчитать цены уже лежащих на витрине товаров (после покупки талона бомжа).
static func reprice(offers: Array[Dictionary], wave: int) -> void:
	for offer: Dictionary in offers:
		if not offer["sold"]:
			offer["price"] = price(offer["kind"], offer["id"], offer["tier"], wave)


static func roll_tier(wave: int) -> int:
	var c2: float = clampf((wave - 1) * Balance.SHOP_TIER2_PER_WAVE, 0.0, 0.5)
	var c3: float = clampf((wave - 3) * Balance.SHOP_TIER3_PER_WAVE, 0.0, 0.35)
	var c4: float = clampf((wave - 7) * Balance.SHOP_TIER4_PER_WAVE, 0.0, 0.2)
	var roll: float = randf()
	if roll < c4:
		return 4
	if roll < c4 + c3:
		return 3
	if roll < c4 + c3 + c2:
		return 2
	return 1


static func new_offer(wave: int) -> Dictionary:
	var perk_pool: Array[StringName] = []
	for perk_id: StringName in PerkLibrary.ALL:
		if perk_id in PerkLibrary.WEAPON_PERKS:
			continue
		var cap: int = PerkLibrary.max_stacks(perk_id)
		if cap == 0 or GameState.get_perk_stacks(perk_id) < cap:
			perk_pool.append(perk_id)
	var offer: Dictionary = {"locked": false, "sold": false}
	var roll: float = randf()
	if roll >= Balance.SHOP_WEAPON_CHANCE and roll < Balance.SHOP_WEAPON_CHANCE + Balance.SHOP_ITEM_CHANCE:
		var cursed: Array[StringName] = ItemLibrary.cursed_pool()
		if wave >= Balance.CURSED_FROM_WAVE and not cursed.is_empty() and randf() < Balance.CURSED_SHOP_CHANCE:
			offer["kind"] = &"item"
			offer["id"] = cursed[randi() % cursed.size()]
			offer["tier"] = ItemLibrary.tier(offer["id"])
			offer["price"] = price(&"item", offer["id"], offer["tier"], wave)
			return offer
		var item_tier: int = roll_tier(wave)
		var candidates: Array[StringName] = []
		for t: int in range(item_tier, 0, -1):  # нет такого тира — берём ниже
			candidates = ItemLibrary.pool(t)
			if not candidates.is_empty():
				item_tier = t
				break
		if not candidates.is_empty():
			offer["kind"] = &"item"
			offer["id"] = candidates[randi() % candidates.size()]
			offer["tier"] = item_tier
			offer["price"] = price(&"item", offer["id"], item_tier, wave)
			return offer
	if roll < Balance.SHOP_WEAPON_CHANCE or perk_pool.is_empty():
		var open_weapons: Array[StringName] = []
		for candidate: StringName in PerkLibrary.WEAPON_PERKS:
			if Profile.is_weapon_unlocked(StringName(String(candidate).trim_prefix("w_"))):
				open_weapons.append(candidate)
		var weapon_perk: StringName = open_weapons[randi() % open_weapons.size()]
		offer["kind"] = &"weapon"
		offer["id"] = StringName(String(weapon_perk).trim_prefix("w_"))
		offer["tier"] = roll_tier(wave)
	else:
		offer["kind"] = &"perk"
		offer["id"] = perk_pool[randi() % perk_pool.size()]
		offer["tier"] = 1
	offer["price"] = price(offer["kind"], offer["id"], offer["tier"], wave)
	return offer


## Товар, который уже нельзя взять (перк на максимуме, предмет на пределе): закреплённым не остаётся.
static func _is_capped(offer: Dictionary) -> bool:
	if offer["kind"] == &"perk":
		var cap: int = PerkLibrary.max_stacks(offer["id"])
		return cap > 0 and GameState.get_perk_stacks(offer["id"]) >= cap
	if offer["kind"] == &"item":
		return ItemLibrary.at_limit(offer["id"])
	return false


## Заполнить витрину: замороженные и непроданные остаются, остальное — новое (реролл и новая волна).
static func fill_offers(existing: Array[Dictionary], wave: int, keep_unlocked: bool = false) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var fresh: Array[int] = []
	for i: int in Balance.SHOP_SLOTS:
		if i < existing.size() and existing[i]["locked"] and not existing[i]["sold"] and not _is_capped(existing[i]):
			result.append(existing[i])
		elif keep_unlocked and i < existing.size() and not existing[i]["sold"]:
			result.append(existing[i])
		else:
			var fresh_offer: Dictionary = new_offer(wave)
			for attempt: int in Balance.SHOP_DUPLICATE_REROLLS:
				if _same_count(result, fresh_offer) < Balance.SHOP_MAX_SAME:
					break
				fresh_offer = new_offer(wave)
			result.append(fresh_offer)
			fresh.append(i)
	_place_shoes(result, fresh, wave)
	_place_ticket(result, fresh, wave)
	return result


static func _same_count(offers: Array[Dictionary], offer: Dictionary) -> int:
	var count: int = 0
	for other: Dictionary in offers:
		if other["kind"] == offer["kind"] and other["id"] == offer["id"]:
			count += 1
	return count


## Н12: лотерейный билет иногда лежит на витрине (не на месте обуви).
static func _place_ticket(offers: Array[Dictionary], fresh: Array[int], wave: int) -> void:
	if wave < Balance.TICKET_FROM_WAVE or fresh.size() < 2 or randf() >= Balance.TICKET_SHOP_CHANCE:
		return
	for offer: Dictionary in offers:
		if offer.get("id", &"") == ItemLibrary.TICKET and not offer["sold"]:
			return
	var slot: int = fresh[fresh.size() - 1]
	if offers[slot].get("id", &"") == ItemLibrary.SHOES:
		return
	offers[slot] = {"locked": false, "sold": false, "kind": &"item", "id": ItemLibrary.TICKET, "tier": 1,
			"price": price(&"item", ItemLibrary.TICKET, 1, wave)}


## Обувь героя (= рывок): первая пара - с шансом SHOES_FIRST_CHANCE, вторая - с шансом SHOES_SHOP_CHANCE.
static func _place_shoes(offers: Array[Dictionary], fresh: Array[int], wave: int) -> void:
	if fresh.is_empty() or not ItemLibrary.shoes_wanted():
		return
	for offer: Dictionary in offers:
		if offer.get("id", &"") == ItemLibrary.SHOES and not offer["sold"]:
			return
	var chance: float = Balance.SHOES_SHOP_CHANCE if GameState.item_count(ItemLibrary.SHOES) > 0 else Balance.SHOES_FIRST_CHANCE
	if randf() >= chance:
		return
	var slot: int = fresh[0]
	offers[slot] = {"locked": false, "sold": false, "kind": &"item", "id": ItemLibrary.SHOES, "tier": 1,
			"price": price(&"item", ItemLibrary.SHOES, 1, wave)}


static func title(offer: Dictionary) -> String:
	if offer["kind"] == &"item":
		return ItemLibrary.title(offer["id"])
	if offer["kind"] == &"weapon":
		return PerkLibrary.title(perk_id_of(offer["id"]))
	return PerkLibrary.title(offer["id"])


static func icon(offer: Dictionary) -> Texture2D:
	if offer["kind"] == &"item":
		return ItemLibrary.icon(offer["id"])
	if offer["kind"] == &"weapon":
		return PerkLibrary.icon(perk_id_of(offer["id"]))
	return PerkLibrary.icon(offer["id"])


static func description(offer: Dictionary) -> String:
	var text: String = ""
	if offer["kind"] == &"item":
		if ItemLibrary.is_cursed(offer["id"]):
			pass   # проклятое видно по фиолетовому названию и рамке; строка «зловонное» съедала место под описание
		var class_line: String = ItemLibrary.class_line(offer["id"])
		if class_line != "":
			text += class_line + "\n"
		text += ItemLibrary.description(offer["id"])
		var evo_name: String = WeaponLibrary.evolution_by_item(offer["id"])
		if evo_name != "":
			text += "\n" + TranslationServer.translate("ЭВОЛЮЦИЯ: %s!") % evo_name
		var combo: StringName = ItemLibrary.combo_with_owned(offer["id"])
		if combo != &"":
			text += "\nКОМБО: %s!" % ItemLibrary.title(combo) if combo in Profile.combos_found else "\nЧТО-ТО ЗАШЕВЕЛИЛОСЬ..."
	elif offer["kind"] == &"weapon":
		var stats: Dictionary = Balance.WEAPONS[offer["id"]]
		var tier: int = offer["tier"]
		var lines: Array[String] = [WeaponLibrary.classes_line(offer["id"]), "УРОН %d / %.2f С" % [roundi(stats["damage"] * Balance.WEAPON_TIER_DAMAGE[tier - 1]), stats["cooldown"] * Balance.WEAPON_TIER_COOLDOWN[tier - 1]]]
		var props: Array[String] = WeaponLibrary.tier_props_lines(offer["id"], tier)
		lines.append(props[0] if not props.is_empty() else String(stats.get("tag", "ОРУЖИЕ")))
		text += "\n".join(lines)
	else:
		text += PerkLibrary.description(offer["id"])
	if offer["locked"]:
		text += "\n\n- ЗАМОРОЖЕНО -"
	return text


## Пустая строка — можно купить, иначе причина отказа (жёсткая фраза).
static func why_not(offer: Dictionary) -> String:
	if offer["sold"]:
		return "УЖЕ КУПЛЕНО."
	if GameState.coins < offer["price"]:
		return "НЕ ХВАТАЕТ ГОВНА."
	if offer["kind"] == &"item":
		if ItemLibrary.at_limit(offer["id"]):
			return "БОЛЬШЕ ТАКОГО НЕ ВЛЕЗЕТ."
	elif offer["kind"] == &"weapon":
		if GameState.weapons.size() >= Balance.WEAPON_SLOTS and GameState.find_weapon(offer["id"], offer["tier"]) < 0:
			return "СЛОТЫ ЗАБИТЫ. ПЕРЕРАБОТАЙ ХЛАМ."
	else:
		var cap: int = PerkLibrary.max_stacks(offer["id"])
		if cap > 0 and GameState.get_perk_stacks(offer["id"]) >= cap:
			return "ЭТО УЖЕ НА МАКСИМУМЕ."
	return ""


static func buy(offer: Dictionary) -> void:
	GameState.coins -= offer["price"]
	GameState.card_spend(offer["price"])
	offer["sold"] = true
	if offer["id"] == ItemLibrary.TICKET:
		GameState.lottery_tickets += 1
	elif offer["kind"] == &"item":
		GameState.add_item(offer["id"])
		reprice(GameState.shop_offers, GameState.wave + 1)
	elif offer["kind"] == &"weapon":
		if GameState.weapons.size() < Balance.WEAPON_SLOTS:
			GameState.add_weapon(offer["id"], offer["tier"])
		else:
			var index: int = GameState.find_weapon(offer["id"], offer["tier"])
			GameState.weapons[index]["tier"] += 1
			EventBus.weapons_changed.emit()
	else:
		GameState.apply_perk(offer["id"])
