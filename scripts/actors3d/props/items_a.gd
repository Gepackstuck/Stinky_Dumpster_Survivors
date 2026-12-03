extends "res://scripts/actors3d/prop.gd"

const RED: Color = Color(1.0, 0.04, 0.14)
const ORANGE: Color = Color(1.0, 0.48, 0.02)
const YELLOW: Color = Color(1.0, 0.92, 0.05)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const GREEN: Color = Color(0.25, 0.98, 0.08)
const GREEN_DARK: Color = Color(0.1, 0.5, 0.12)
const CYAN: Color = Color(0.05, 0.9, 0.98)
const BLUE: Color = Color(0.13, 0.18, 0.92)
const PINK: Color = Color(1.0, 0.08, 0.84)
const PURPLE: Color = Color(0.62, 0.12, 0.9)
const STEEL: Color = Color(0.6, 0.63, 0.73)
const IRON: Color = Color(0.28, 0.29, 0.37)
const WOOD: Color = Color(0.48, 0.26, 0.07)
const TAN: Color = Color(0.8, 0.5, 0.22)
const CREAM: Color = Color(0.96, 0.9, 0.7)
const CLOTH: Color = Color(0.92, 0.92, 0.9)
const BROWN: Color = Color(0.42, 0.22, 0.07)
const DARK: Color = Color(0.13, 0.11, 0.17)
const FLESH: Color = Color(0.96, 0.68, 0.52)
const GLASS: Color = Color(0.72, 0.95, 0.74)


func m_item_bandage() -> void:
	tube(self, CREAM, Vector3.ZERO, 0.42, 0.42, 0.38, {"stripes": 13.0, "stripe": TAN}, Vector3(90.0, 0.0, 0.0))
	tube(self, BROWN, Vector3(0.0, 0.0, 0.195), 0.13, 0.13, 0.02, {}, Vector3(90.0, 0.0, 0.0), 0)
	box(self, CREAM, Vector3(0.34, -0.34, 0.0), Vector3(0.34, 0.2, 0.3), Vector3(0.0, 0.0, -42.0))
	ball(self, RED, Vector3(0.14, 0.24, 0.19), Vector3(0.2, 0.18, 0.05), {}, 0)
	ball(self, YELLOW, Vector3(-0.22, -0.16, 0.19), Vector3(0.18, 0.13, 0.05), {}, 0)


func m_item_barbed_wire() -> void:
	for i: int in 3:
		ring(self, paint(BROWN if i != 1 else STEEL), Vector3(i * 0.03 - 0.03, i * 0.04 - 0.04, i * 0.09 - 0.09), 0.37, 0.44, Vector3(90.0 + i * 14.0 - 14.0, i * 11.0, 0.0))
	for i: int in 12:
		var angle: float = TAU * i / 12.0
		box(self, STEEL, Vector3(cos(angle) * 0.41, sin(angle) * 0.41, 0.0), Vector3(0.18, 0.03, 0.03), Vector3(0.0, 0.0, rad_to_deg(angle) + 55.0), {}, 1)
	for at: Vector3 in [Vector3(0.28, 0.3, 0.1), Vector3(-0.2, -0.37, 0.08), Vector3(0.4, -0.1, 0.1)]:
		ball(self, RED, at, Vector3.ONE * 0.13, {"glow": 0.2})


func m_item_battery() -> void:
	tube(self, DARK, Vector3.ZERO, 0.27, 0.27, 0.72)
	tube(self, ORANGE, Vector3(0.0, 0.25, 0.0), 0.28, 0.28, 0.22, {}, Vector3.ZERO, 0)
	tube(self, ORANGE, Vector3(0.0, -0.27, 0.0), 0.28, 0.28, 0.18, {}, Vector3.ZERO, 0)
	tube(self, STEEL, Vector3(0.0, 0.41, 0.0), 0.12, 0.12, 0.1)
	cross(Vector3(0.0, 0.02, 0.28), CLOTH, 0.2)
	ball(self, GREEN, Vector3(0.08, 0.46, 0.05), Vector3(0.26, 0.16, 0.24), {"glow": 0.5})
	ball(self, GREEN, Vector3(0.17, -0.42, 0.12), Vector3(0.28, 0.14, 0.24), {"glow": 0.5})
	capsule(self, CYAN, Vector3(0.0, -0.1, 0.275), 0.025, 0.46, {}, Vector3(0.0, 0.0, 83.0))


func m_item_bloody_rag() -> void:
	for entry: Array in [[Vector3(-0.28, -0.05, 0.0), 28.0], [Vector3(0.0, 0.06, 0.03), -16.0], [Vector3(0.28, -0.02, -0.02), 30.0]]:
		box(self, CREAM.darkened(0.25), entry[0], Vector3(0.42, 0.28, 0.1), Vector3(0.0, 0.0, entry[1]))
	ball(self, RED, Vector3(-0.1, 0.06, 0.09), Vector3(0.28, 0.2, 0.07), {}, 0)
	ball(self, RED, Vector3(0.26, 0.24, 0.05), Vector3(0.24, 0.22, 0.12), {}, 1)
	capsule(self, RED, Vector3(-0.08, -0.22, 0.08), 0.045, 0.34)


func m_item_bomber_pigeon() -> void:
	ball(self, STEEL, Vector3(0.0, 0.12, 0.0), Vector3(0.72, 0.5, 0.5))
	ball(self, STEEL, Vector3(0.34, 0.36, 0.06), Vector3(0.34, 0.32, 0.32))
	ball(self, IRON, Vector3(-0.1, 0.2, 0.22), Vector3(0.46, 0.28, 0.16))
	box(self, BLUE, Vector3(0.34, 0.53, 0.06), Vector3(0.3, 0.1, 0.3))
	ball(self, RED, Vector3(0.44, 0.38, 0.19), Vector3.ONE * 0.1, {"glow": 0.7}, 1)
	tube(self, ORANGE, Vector3(0.55, 0.32, 0.1), 0.0, 0.07, 0.16, {}, Vector3(0.0, 0.0, -98.0))
	ball(self, DARK, Vector3(0.04, -0.3, 0.08), Vector3.ONE * 0.44)
	ball(self, CLOTH, Vector3(-0.05, -0.22, 0.28), Vector3.ONE * 0.09, {}, 0)
	flame(Vector3(0.25, -0.1, 0.16), YELLOW, 0.14)


func m_item_bone_club() -> void:
	capsule(self, CREAM, Vector3.ZERO, 0.11, 0.9, {}, Vector3(0.0, 0.0, -42.0))
	for end: float in [-1.0, 1.0]:
		var at: Vector3 = Vector3(0.28, 0.31, 0.0) * end
		ball(self, CREAM, at + Vector3(0.1, -0.05, 0.0), Vector3.ONE * (0.25 if end > 0.0 else 0.19))
		ball(self, CREAM, at + Vector3(-0.06, 0.1, 0.0), Vector3.ONE * (0.25 if end > 0.0 else 0.19))
	for i: int in 3:
		capsule(self, STEEL, Vector3(0.02 + i * 0.1, 0.02 + i * 0.1, 0.1), 0.02, 0.36, {}, Vector3(30.0 * (i - 1), 0.0, 48.0))
	ball(self, RED, Vector3(0.3, 0.36, 0.12), Vector3(0.17, 0.14, 0.08), {"glow": 0.2}, 0)
	ball(self, RED, Vector3(0.02, 0.05, 0.11), Vector3(0.13, 0.16, 0.06), {"glow": 0.2}, 0)


func m_item_bottle_cap() -> void:
	tube(self, BROWN, Vector3.ZERO, 0.46, 0.46, 0.16, {"stripes": 21.0, "stripe": ORANGE}, Vector3(90.0, 0.0, 0.0))
	spikes(Vector3.ZERO, BROWN, 14, 0.46, 0.065)
	tube(self, GOLD, Vector3(0.0, 0.0, 0.09), 0.34, 0.34, 0.04, {}, Vector3(90.0, 0.0, 0.0))
	ball(self, RED, Vector3(0.0, 0.0, 0.11), Vector3(0.42, 0.42, 0.1), {"glow": 0.3})
	ball(self, CLOTH, Vector3(-0.1, 0.12, 0.17), Vector3(0.13, 0.08, 0.03), {"glow": 0.8}, 0)


func m_item_bottle_mine() -> void:
	tube(self, STEEL, Vector3(0.0, -0.1, 0.0), 0.44, 0.54, 0.3)
	tube(self, IRON, Vector3(0.0, 0.1, 0.0), 0.34, 0.42, 0.12)
	for i: int in 8:
		var angle: float = TAU * i / 8.0
		tube(self, [RED, YELLOW, CYAN, PINK][i % 4], Vector3(cos(angle) * 0.36, 0.2, sin(angle) * 0.36), 0.09, 0.09, 0.07)
	ball(self, RED, Vector3(0.0, 0.22, 0.0), Vector3(0.26, 0.2, 0.26), {"glow": 0.8})
	ball(self, CLOTH, Vector3(0.0, -0.1, 0.5), Vector3(0.2, 0.12, 0.05), {}, 0)


func m_item_bottle_silencer() -> void:
	tube(self, GLASS.darkened(0.2), Vector3.ZERO, 0.24, 0.24, 0.72, {}, Vector3(0.0, 0.0, 90.0))
	tube(self, CYAN, Vector3(-0.2, 0.0, 0.0), 0.255, 0.255, 0.17, {"stripes": 5.0, "stripe": CYAN.darkened(0.4)}, Vector3(0.0, 0.0, 90.0))
	tube(self, GLASS, Vector3(0.45, 0.0, 0.0), 0.12, 0.2, 0.18, {}, Vector3(0.0, 0.0, -90.0))
	tube(self, DARK, Vector3(-0.42, 0.0, 0.0), 0.15, 0.15, 0.14, {}, Vector3(0.0, 0.0, 90.0))
	box(self, CLOTH, Vector3(0.12, 0.02, 0.24), Vector3(0.24, 0.17, 0.03), Vector3.ZERO, {}, 1)
	box(self, DARK, Vector3(0.12, 0.02, 0.26), Vector3(0.14, 0.03, 0.01), Vector3.ZERO, {}, 0)


func m_item_bucket_turret() -> void:
	tube(self, BROWN, Vector3(0.0, -0.1, 0.0), 0.4, 0.28, 0.56, {"dots": 12.0, "stripe": ORANGE.darkened(0.3)})
	tube(self, STEEL, Vector3(0.0, 0.2, 0.0), 0.45, 0.45, 0.08)
	ring(self, paint(IRON), Vector3(0.0, 0.26, 0.0), 0.36, 0.4, Vector3(62.0, 0.0, 0.0))
	box(self, IRON, Vector3(0.44, -0.06, 0.1), Vector3(0.34, 0.2, 0.2))
	tube(self, DARK, Vector3(0.64, -0.06, 0.1), 0.07, 0.07, 0.06, {}, Vector3(0.0, 0.0, 90.0), 0)
	tube(self, IRON, Vector3(0.05, 0.32, 0.0), 0.04, 0.04, 0.16)
	ball(self, RED, Vector3(0.05, 0.45, 0.0), Vector3.ONE * 0.17, {"glow": 0.9})
	ball(self, DARK, Vector3(0.04, -0.14, 0.34), Vector3.ONE * 0.13, {}, 0)


func m_item_cart_mortar() -> void:
	box(self, STEEL, Vector3(0.0, 0.02, 0.0), Vector3(0.72, 0.36, 0.46), Vector3.ZERO, {"stripes": 20.0, "stripe": IRON})
	box(self, BROWN, Vector3(0.0, -0.17, 0.0), Vector3(0.7, 0.07, 0.44))
	for side: float in [-1.0, 1.0]:
		tube(self, DARK, Vector3(0.24 * side, -0.34, 0.2), 0.12, 0.12, 0.09, {}, Vector3(90.0, 0.0, 0.0))
		tube(self, DARK, Vector3(0.24 * side, -0.34, -0.2), 0.12, 0.12, 0.09, {}, Vector3(90.0, 0.0, 0.0))
	capsule(self, RED, Vector3(-0.46, 0.26, 0.0), 0.035, 0.3, {}, Vector3(0.0, 0.0, 28.0))
	tube(self, IRON, Vector3(0.18, 0.32, 0.0), 0.11, 0.13, 0.62, {}, Vector3(0.0, 0.0, -36.0))
	flame(Vector3(0.4, 0.62, 0.0), ORANGE, 0.17)


func m_item_chef_apron() -> void:
	box(self, CLOTH, Vector3(0.0, -0.1, 0.0), Vector3(0.66, 0.62, 0.1))
	box(self, CLOTH, Vector3(0.0, 0.3, 0.0), Vector3(0.38, 0.26, 0.1))
	for side: float in [-1.0, 1.0]:
		capsule(self, STEEL, Vector3(0.24 * side, 0.46, 0.0), 0.022, 0.3, {}, Vector3(0.0, 0.0, 55.0 * side))
	for entry: Array in [[RED, Vector3(-0.1, 0.18, 0.06), 0.18], [BROWN, Vector3(0.15, -0.24, 0.06), 0.22], [YELLOW, Vector3(-0.2, -0.3, 0.06), 0.14], [RED, Vector3(0.12, -0.02, 0.06), 0.11]]:
		ball(self, entry[0], entry[1], Vector3(entry[2], entry[2] * 0.8, 0.05), {}, 0)
	capsule(self, RED, Vector3(-0.08, 0.02, 0.06), 0.018, 0.24, {}, Vector3(0.0, 0.0, 8.0))


func m_item_combo_dacha_defense() -> void:
	tube(self, WOOD, Vector3(0.0, -0.3, 0.0), 0.05, 0.05, 0.54)
	box(self, IRON, Vector3(0.0, -0.3, 0.0), Vector3(0.54, 0.08, 0.1))
	for side: float in [-1.0, 1.0]:
		box(self, STEEL, Vector3(0.23 * side, -0.12, 0.0), Vector3(0.08, 0.32, 0.08))
	tube(self, BROWN, Vector3(0.0, 0.22, 0.0), 0.36, 0.28, 0.44)
	tube(self, STEEL, Vector3(0.0, 0.47, 0.0), 0.43, 0.43, 0.08)
	peepers(Vector3(0.0, 0.27, 0.32), 0.12, 0.13)
	box(self, DARK, Vector3(0.03, 0.12, 0.33), Vector3(0.2, 0.035, 0.03), Vector3(0.0, 0.0, -9.0), {}, 0)


func m_item_combo_friendship() -> void:
	for side: float in [-1.0, 1.0]:
		var one: Node3D = flask(Vector3(0.23 * side, -0.12, 0.0), GREEN_DARK if side < 0.0 else BLUE, CLOTH, 0.85)
		one.rotation.z = 0.36 * side
	for i: int in 5:
		var angle: float = -0.2 + i * 0.85
		flame(Vector3(cos(angle) * 0.2, 0.45 + sin(angle) * 0.18, 0.0), YELLOW, 0.09)
	flame(Vector3(0.0, 0.44, 0.0), CLOTH, 0.15)


func m_item_combo_golden_poop() -> void:
	tube(self, CLOTH, Vector3(0.0, -0.36, 0.0), 0.54, 0.42, 0.09)
	for i: int in 4:
		ball(self, GOLD, Vector3(sin(i * 1.7) * 0.04, -0.24 + i * 0.19, cos(i * 1.7) * 0.03), Vector3(0.72 - i * 0.16, 0.28, 0.66 - i * 0.15), {"glow": 0.2})
	tube(self, GOLD, Vector3(0.06, 0.48, 0.0), 0.0, 0.1, 0.22, {"glow": 0.2}, Vector3(0.0, 0.0, -24.0))
	for at: Vector3 in [Vector3(-0.46, 0.26, 0.1), Vector3(0.44, 0.1, 0.2), Vector3(-0.38, -0.05, 0.3)]:
		flame(at, CLOTH, 0.07)


func m_item_combo_rotten_lunch() -> void:
	box(self, BLUE, Vector3(0.0, -0.18, 0.0), Vector3(0.82, 0.38, 0.48))
	box(self, CYAN, Vector3(0.0, 0.18, -0.24), Vector3(0.82, 0.4, 0.09), Vector3(-14.0, 0.0, 0.0))
	ring(self, paint(IRON), Vector3(0.0, 0.42, -0.28), 0.12, 0.17, Vector3(76.0, 0.0, 0.0))
	ball(self, TAN, Vector3(0.18, 0.06, 0.02), Vector3(0.36, 0.22, 0.3))
	ball(self, GREEN, Vector3(-0.17, 0.08, 0.03), Vector3(0.32, 0.2, 0.28), {"dots": 20.0, "stripe": GREEN_DARK})
	ball(self, PINK, Vector3(-0.2, -0.2, 0.25), Vector3(0.2, 0.14, 0.05), {}, 0)
	ball(self, DARK, Vector3(0.04, 0.36, 0.14), Vector3.ONE * 0.1)
	ball(self, CLOTH, Vector3(0.1, 0.42, 0.14), Vector3(0.12, 0.05, 0.08), {}, 0)


func m_item_combo_stink_set() -> void:
	box(self, PINK, Vector3(0.0, -0.18, 0.0), Vector3(0.7, 0.44, 0.52))
	box(self, PINK.darkened(0.2), Vector3(0.0, 0.1, 0.0), Vector3(0.8, 0.15, 0.6))
	box(self, YELLOW, Vector3(0.0, -0.06, 0.0), Vector3(0.13, 0.7, 0.62), Vector3.ZERO, {}, 1)
	for side: float in [-1.0, 1.0]:
		ball(self, YELLOW, Vector3(0.14 * side, 0.27, 0.0), Vector3(0.27, 0.2, 0.2))
		flame(Vector3(0.2 * side, 0.5, 0.0), GREEN, 0.09)
	flame(Vector3(0.0, 0.58, 0.0), GREEN, 0.1)
	ball(self, BROWN, Vector3(-0.22, -0.22, 0.27), Vector3(0.18, 0.24, 0.05), {}, 0)


func m_item_coupon() -> void:
	box(self, CREAM, Vector3.ZERO, Vector3(0.9, 0.62, 0.07), Vector3(0.0, 0.0, 6.0))
	box(self, GREEN, Vector3(-0.025, 0.22, 0.045), Vector3(0.86, 0.15, 0.015), Vector3(0.0, 0.0, 6.0), {}, 0)
	for i: int in 3:
		box(self, STEEL, Vector3(-0.17, 0.04 - i * 0.12, 0.045), Vector3(0.42, 0.035, 0.012), Vector3(0.0, 0.0, 6.0), {}, 0)
	ring(self, paint(RED, {}, 0), Vector3(0.22, -0.08, 0.045), 0.1, 0.15, Vector3(90.0, 0.0, 0.0))
	ball(self, BROWN, Vector3(-0.3, -0.24, 0.04), Vector3(0.2, 0.15, 0.04), {}, 0)


func m_item_crowbar() -> void:
	capsule(self, BROWN, Vector3.ZERO, 0.065, 1.0, {}, Vector3(0.0, 0.0, -40.0))
	capsule(self, BROWN, Vector3(0.28, 0.43, 0.0), 0.065, 0.28, {}, Vector3(0.0, 0.0, 62.0))
	ball(self, RED, Vector3(0.19, 0.47, 0.02), Vector3(0.18, 0.15, 0.15), {"glow": 0.2})
	box(self, STEEL, Vector3(-0.36, -0.43, 0.0), Vector3(0.22, 0.07, 0.1), Vector3(0.0, 0.0, 22.0))
	capsule(self, IRON, Vector3(-0.06, -0.07, 0.065), 0.012, 0.6, {}, Vector3(0.0, 0.0, -40.0))


func m_item_cursed_chain() -> void:
	for i: int in 4:
		ring(self, paint(BROWN), Vector3(-0.42 + i * 0.2, 0.3 - i * 0.15, 0.0), 0.09, 0.15, Vector3(90.0 if i % 2 == 0 else 18.0, 0.0, -36.0))
	box(self, GOLD, Vector3(0.28, -0.22, 0.0), Vector3(0.38, 0.34, 0.2))
	ring(self, paint(PURPLE, {"glow": 0.8}), Vector3(0.28, -0.03, 0.0), 0.09, 0.14, Vector3(90.0, 0.0, 0.0))
	box(self, DARK, Vector3(0.28, -0.25, 0.11), Vector3(0.07, 0.14, 0.02), Vector3.ZERO, {}, 0)


func m_item_cursed_cigcase() -> void:
	box(self, STEEL, Vector3.ZERO, Vector3(0.9, 0.64, 0.18))
	ring(self, paint(PURPLE, {"glow": 0.9}, 0), Vector3.ZERO, 0.55, 0.58, Vector3(90.0, 0.0, 0.0), Vector3(1.0, 1.0, 0.72))
	box(self, IRON, Vector3(0.0, -0.06, 0.1), Vector3(0.9, 0.09, 0.015), Vector3.ZERO, {}, 0)
	ball(self, CLOTH, Vector3(-0.02, 0.13, 0.1), Vector3(0.27, 0.25, 0.08))
	for side: float in [-1.0, 1.0]:
		ball(self, DARK, Vector3(-0.02 + 0.06 * side, 0.14, 0.14), Vector3.ONE * 0.075, {}, 0)
	box(self, PURPLE, Vector3(0.05, -0.2, 0.1), Vector3(0.46, 0.09, 0.02), Vector3.ZERO, {"glow": 0.6}, 0)
	ball(self, RED, Vector3(0.34, -0.2, 0.1), Vector3.ONE * 0.1, {"glow": 0.7}, 1)


func m_item_cursed_shawarma() -> void:
	tube(self, CREAM, Vector3(0.0, -0.06, 0.0), 0.34, 0.18, 0.76, {"dots": 15.0, "stripe": TAN}, Vector3(0.0, 0.0, -20.0))
	tube(self, BROWN, Vector3(-0.09, -0.3, 0.0), 0.25, 0.2, 0.28, {}, Vector3(0.0, 0.0, -20.0))
	for entry: Array in [[GREEN, Vector3(0.1, 0.34, 0.1)], [PINK, Vector3(0.22, 0.32, -0.06)], [GREEN_DARK, Vector3(0.0, 0.37, -0.1)], [PURPLE, Vector3(0.28, 0.27, 0.1)]]:
		ball(self, entry[0], entry[1], Vector3.ONE * 0.2, {}, 1)
	capsule(self, PINK, Vector3(-0.3, -0.45, 0.06), 0.035, 0.36, {}, Vector3(0.0, 0.0, 58.0))
	ring(self, paint(PURPLE, {"glow": 0.9}, 0), Vector3(0.05, 0.03, 0.0), 0.5, 0.53, Vector3(68.0, 0.0, -18.0))


func m_item_cursed_teeth() -> void:
	for row: float in [-1.0, 1.0]:
		ball(self, PINK, Vector3(0.0, 0.21 * row, -0.04), Vector3(0.88, 0.26, 0.4))
		for i: int in 6:
			var x: float = -0.29 + i * 0.116
			box(self, GOLD if (i == 3 and row > 0.0) or (i == 4 and row < 0.0) else CLOTH, Vector3(x, 0.07 * row, 0.17 - x * x * 0.5), Vector3(0.1, 0.16, 0.07), Vector3.ZERO, {"glow": 0.2}, 1)
	ring(self, paint(PURPLE, {"glow": 0.9}, 0), Vector3(0.0, 0.0, -0.05), 0.54, 0.57, Vector3(80.0, 0.0, 12.0))


func m_item_cursed_voodoo() -> void:
	ball(self, TAN, Vector3(0.0, 0.28, 0.0), Vector3(0.4, 0.38, 0.3), {"stripes": 15.0, "stripe": BROWN})
	capsule(self, TAN, Vector3(0.0, -0.08, 0.0), 0.15, 0.46, {"stripes": 15.0, "stripe": BROWN})
	for side: float in [-1.0, 1.0]:
		capsule(self, TAN, Vector3(0.27 * side, 0.0, 0.0), 0.08, 0.36, {}, Vector3(0.0, 0.0, 78.0 * side))
		capsule(self, TAN, Vector3(0.14 * side, -0.37, 0.0), 0.085, 0.34, {}, Vector3(0.0, 0.0, 24.0 * side))
		ball(self, DARK, Vector3(0.08 * side, 0.31, 0.14), Vector3.ONE * 0.09, {}, 0)
	for entry: Array in [[Vector3(0.18, 0.04, 0.2), -60.0], [Vector3(-0.2, 0.2, 0.18), 52.0], [Vector3(0.0, -0.22, 0.22), 8.0]]:
		capsule(self, STEEL, entry[0], 0.014, 0.32, {}, Vector3(44.0, 0.0, entry[1]))
		ball(self, RED, entry[0] + Vector3(-sin(deg_to_rad(entry[1])) * 0.12, cos(deg_to_rad(entry[1])) * 0.11, 0.11), Vector3.ONE * 0.1, {"glow": 0.6}, 1)
	ring(self, paint(PURPLE, {"glow": 0.9}, 0), Vector3(0.0, -0.02, 0.0), 0.53, 0.56, Vector3(72.0, 0.0, -10.0))


func m_item_cursed_wallet() -> void:
	box(self, GREEN_DARK.darkened(0.45), Vector3.ZERO, Vector3(0.86, 0.62, 0.26), Vector3.ZERO, {"dots": 14.0, "stripe": GREEN_DARK})
	box(self, DARK, Vector3(0.0, 0.17, 0.135), Vector3(0.86, 0.04, 0.015), Vector3.ZERO, {}, 0)
	ball(self, BROWN, Vector3(-0.14, 0.32, 0.05), Vector3(0.38, 0.2, 0.22))
	ball(self, GREEN_DARK, Vector3(0.12, -0.04, 0.13), Vector3(0.26, 0.2, 0.06), {}, 0)
	ball(self, GOLD, Vector3(0.28, 0.06, 0.14), Vector3.ONE * 0.12, {"glow": 0.4}, 1)
	capsule(self, PINK, Vector3(0.02, -0.38, 0.08), 0.05, 0.26, {}, Vector3(0.0, 0.0, 40.0))
	ring(self, paint(PURPLE, {"glow": 0.9}, 0), Vector3.ZERO, 0.56, 0.59, Vector3(74.0, 0.0, 15.0))


func m_item_dead_rat() -> void:
	ball(self, STEEL, Vector3(-0.04, -0.04, 0.0), Vector3(0.66, 0.36, 0.36))
	ball(self, STEEL, Vector3(0.33, 0.04, 0.0), Vector3(0.32, 0.28, 0.28))
	ball(self, PINK, Vector3(0.5, 0.0, 0.0), Vector3.ONE * 0.09)
	ball(self, PINK, Vector3(0.27, 0.2, 0.08), Vector3(0.16, 0.17, 0.05))
	for angle: float in [45.0, -45.0]:
		box(self, DARK, Vector3(0.37, 0.07, 0.145), Vector3(0.12, 0.025, 0.015), Vector3(0.0, 0.0, angle), {}, 0)
	for i: int in 4:
		capsule(self, PINK, Vector3(-0.26 + i * 0.15, -0.27, 0.08 if i % 2 == 0 else -0.08), 0.025, 0.24, {}, Vector3(0.0, 0.0, 12.0 - i * 8.0))
	capsule(self, PINK, Vector3(-0.48, -0.05, 0.0), 0.022, 0.4, {}, Vector3(0.0, 0.0, 68.0))
	tube(self, YELLOW, Vector3(0.33, 0.37, 0.0), 0.0, 0.1, 0.26, {"stripes": 6.0, "stripe": PINK}, Vector3(0.0, 0.0, -18.0))


func m_item_diarrhea() -> void:
	ball(self, CLOTH, Vector3(0.0, -0.08, 0.0), Vector3.ONE * 0.62, {"dots": 17.0, "stripe": BROWN})
	ball(self, BROWN, Vector3(0.0, -0.08, 0.1), Vector3(0.44, 0.44, 0.46), {}, 0)
	capsule(self, BROWN, Vector3(0.12, 0.3, 0.0), 0.025, 0.24, {}, Vector3(0.0, 0.0, -34.0))
	flame(Vector3(0.22, 0.43, 0.0), YELLOW, 0.16)
	for at: Vector3 in [Vector3(-0.4, 0.28, 0.0), Vector3(0.43, 0.02, 0.1), Vector3(0.36, -0.38, 0.0), Vector3(-0.38, -0.34, 0.1)]:
		ball(self, BROWN, at, Vector3(0.24, 0.19, 0.2))


func m_item_dog_house() -> void:
	box(self, WOOD, Vector3(0.0, -0.18, 0.0), Vector3(0.72, 0.46, 0.6), Vector3.ZERO, {"stripes": 12.0, "stripe": BROWN})
	var roof: PrismMesh = PrismMesh.new()
	roof.size = Vector3(0.9, 0.4, 0.72)
	part(self, roof, paint(BLUE), Vector3(0.0, 0.25, 0.0))
	ball(self, DARK, Vector3(0.0, -0.2, 0.3), Vector3(0.34, 0.42, 0.05), {}, 0)
	box(self, DARK, Vector3(0.0, -0.31, 0.3), Vector3(0.34, 0.2, 0.05), Vector3.ZERO, {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(self, CLOTH, Vector3(0.065 * side, -0.16, 0.335), Vector3.ONE * 0.07, {"glow": 0.8}, 0)
	capsule(self, CREAM, Vector3(-0.42, -0.39, 0.32), 0.035, 0.24, {}, Vector3(0.0, 0.0, 90.0))
	tube(self, STEEL, Vector3(0.4, -0.39, 0.34), 0.14, 0.1, 0.08)
