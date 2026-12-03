extends "res://scripts/actors3d/prop.gd"

const RED: Color = Color(1.0, 0.04, 0.14)
const ORANGE: Color = Color(1.0, 0.48, 0.02)
const YELLOW: Color = Color(1.0, 0.92, 0.05)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const GREEN: Color = Color(0.25, 0.98, 0.08)
const GREEN_DARK: Color = Color(0.1, 0.5, 0.12)
const MINT: Color = Color(0.6, 1.0, 0.72)
const ICE: Color = Color(0.72, 0.87, 1.0)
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


func m_item_energy_can() -> void:
	tube(self, DARK, Vector3.ZERO, 0.29, 0.29, 0.76)
	tube(self, STEEL, Vector3(0.0, 0.4, 0.0), 0.22, 0.29, 0.07)
	zigzag(Vector3(0.0, 0.0, 0.29), GREEN, 0.8)
	ball(self, GREEN, Vector3(0.16, -0.4, 0.16), Vector3(0.36, 0.18, 0.32), {"glow": 0.6})
	capsule(self, GREEN, Vector3(0.2, -0.22, 0.21), 0.045, 0.34, {"glow": 0.6})


func m_item_gas_can() -> void:
	box(self, RED, Vector3(0.0, -0.1, 0.0), Vector3(0.7, 0.62, 0.34))
	ring(self, paint(RED.darkened(0.3)), Vector3(-0.1, 0.29, 0.0), 0.12, 0.19, Vector3(90.0, 0.0, 0.0), Vector3(1.0, 1.0, 0.8))
	capsule(self, YELLOW, Vector3(0.34, 0.31, 0.0), 0.055, 0.36, {}, Vector3(0.0, 0.0, -42.0))
	box(self, YELLOW, Vector3(0.0, -0.08, 0.175), Vector3(0.44, 0.28, 0.02), Vector3.ZERO, {}, 0)
	var sign: PrismMesh = PrismMesh.new()
	sign.size = Vector3(0.22, 0.19, 0.02)
	part(self, sign, paint(DARK, {}, 0), Vector3(0.0, -0.08, 0.19))
	ball(self, BROWN, Vector3(0.15, -0.32, 0.17), Vector3(0.2, 0.13, 0.04), {}, 0)


func m_item_ghost_drunk() -> void:
	_ghost(MINT)
	for side: float in [-1.0, 1.0]:
		ball(self, DARK, Vector3(0.13 * side, 0.18 + 0.03 * side, 0.31), Vector3(0.14, 0.17 if side < 0.0 else 0.11, 0.06), {}, 0)
	ball(self, DARK, Vector3(0.02, -0.04, 0.33), Vector3(0.16, 0.08, 0.05), {}, 0)
	ball(self, RED, Vector3(-0.3, 0.25, 0.18), Vector3.ONE * 0.12, {"glow": 0.7}, 1)
	flask(Vector3(0.42, -0.1, 0.14), GREEN, CLOTH, 0.45)


func m_item_ghost_granny() -> void:
	_ghost(ICE)
	ball(self, BLUE, Vector3(0.0, 0.32, -0.03), Vector3(0.72, 0.42, 0.68))
	for i: int in 6:
		cross(Vector3(sin(i * 2.3) * 0.2, 0.38 + cos(i * 1.7) * 0.08, 0.29), CLOTH, 0.075)
	for side: float in [-1.0, 1.0]:
		ball(self, DARK, Vector3(0.12 * side, 0.1, 0.32), Vector3(0.1, 0.11, 0.05), {}, 0)
	box(self, DARK, Vector3(0.0, -0.08, 0.33), Vector3(0.26, 0.045, 0.03), Vector3.ZERO, {}, 0)
	for i: int in 3:
		box(self, CLOTH, Vector3(-0.07 + i * 0.07, -0.08, 0.35), Vector3(0.03, 0.035, 0.01), Vector3.ZERO, {}, 0)


func _ghost(color: Color) -> void:
	ball(self, color, Vector3(0.0, 0.14, 0.0), Vector3(0.66, 0.66, 0.6), {"glow": 0.25})
	tube(self, color, Vector3(0.0, -0.12, 0.0), 0.33, 0.34, 0.44, {"glow": 0.25})
	for i: int in 6:
		var angle: float = TAU * i / 6.0
		tube(self, color, Vector3(cos(angle) * 0.24, -0.4, sin(angle) * 0.22), 0.13, 0.0, 0.22, {"glow": 0.25})


func m_item_holey_sock() -> void:
	capsule(self, STEEL, Vector3(-0.12, 0.06, 0.0), 0.19, 0.64)
	tube(self, CLOTH, Vector3(-0.12, 0.32, 0.0), 0.205, 0.205, 0.17)
	tube(self, IRON, Vector3(-0.12, 0.21, 0.0), 0.2, 0.2, 0.05, {}, Vector3.ZERO, 0)
	capsule(self, STEEL, Vector3(0.12, -0.22, 0.0), 0.19, 0.64, {}, Vector3(0.0, 0.0, 90.0))
	for at: Vector3 in [Vector3(-0.14, -0.04, 0.18), Vector3(-0.2, -0.22, 0.18), Vector3(0.16, -0.32, 0.17)]:
		ball(self, DARK, at, Vector3(0.13, 0.12, 0.05), {}, 0)
	ball(self, FLESH, Vector3(0.12, -0.18, 0.19), Vector3(0.17, 0.15, 0.1), {}, 1)
	for i: int in 3:
		flame(Vector3(-0.24 + i * 0.12, 0.54 + 0.05 * (i % 2), 0.0), GREEN, 0.08)


func m_item_hot_dog() -> void:
	capsule(self, TAN, Vector3(0.0, -0.1, -0.05), 0.2, 0.96, {}, Vector3(0.0, 0.0, 90.0))
	capsule(self, RED.darkened(0.2), Vector3(0.0, 0.09, 0.05), 0.12, 1.06, {}, Vector3(0.0, 0.0, 90.0))
	for i: int in 7:
		capsule(self, YELLOW, Vector3(-0.33 + i * 0.11, 0.2, 0.1), 0.028, 0.16, {"glow": 0.3}, Vector3(0.0, 0.0, 52.0 if i % 2 == 0 else -52.0))
	for at: Vector3 in [Vector3(-0.22, -0.16, 0.15), Vector3(0.18, -0.19, 0.15), Vector3(0.06, 0.31, 0.04)]:
		ball(self, GREEN_DARK, at, Vector3(0.17, 0.11, 0.1), {"dots": 22.0, "stripe": GREEN}, 1)
	capsule(self, CREAM, Vector3(0.5, -0.16, 0.14), 0.025, 0.2, {}, Vector3(0.0, 0.0, 66.0))


func m_item_junk_backpack() -> void:
	ball(self, RED.darkened(0.15), Vector3(0.0, -0.1, 0.0), Vector3(0.72, 0.68, 0.46), {"dots": 11.0, "stripe": BROWN})
	box(self, RED.darkened(0.35), Vector3(0.0, 0.07, 0.2), Vector3(0.6, 0.2, 0.1))
	box(self, YELLOW, Vector3(0.0, 0.03, 0.27), Vector3(0.11, 0.16, 0.025), Vector3.ZERO, {}, 1)
	ball(self, BROWN, Vector3(0.03, -0.24, 0.23), Vector3(0.28, 0.17, 0.07), {}, 0)
	capsule(self, CREAM, Vector3(-0.02, 0.34, -0.03), 0.05, 0.4, {}, Vector3(0.0, 0.0, 8.0))
	box(self, GREEN, Vector3(-0.25, 0.36, 0.0), Vector3(0.15, 0.3, 0.14), Vector3(0.0, 0.0, 22.0))
	box(self, WOOD, Vector3(0.27, 0.33, -0.03), Vector3(0.25, 0.22, 0.16), Vector3(0.0, 0.0, -28.0))


func m_item_junk_magnet() -> void:
	for i: int in 9:
		var angle: float = PI * i / 8.0
		box(self, RED, Vector3(cos(angle) * 0.32, 0.1 + sin(angle) * 0.32, 0.0), Vector3(0.22, 0.19, 0.2), Vector3(0.0, 0.0, rad_to_deg(angle)), {}, 2)
	for side: float in [-1.0, 1.0]:
		box(self, RED, Vector3(0.32 * side, -0.06, 0.0), Vector3(0.22, 0.34, 0.2))
		box(self, CLOTH, Vector3(0.32 * side, -0.31, 0.0), Vector3(0.23, 0.18, 0.21))
	box(self, BROWN, Vector3(-0.4, -0.47, 0.08), Vector3(0.13, 0.13, 0.1), Vector3(0.0, 0.0, 30.0))
	tube(self, GOLD, Vector3(0.24, -0.46, 0.07), 0.08, 0.08, 0.04, {"glow": 0.4}, Vector3(90.0, 0.0, 0.0))
	capsule(self, STEEL, Vector3(0.44, -0.46, 0.0), 0.025, 0.2, {}, Vector3(0.0, 0.0, 55.0))


func m_item_lighter() -> void:
	box(self, RED, Vector3(0.0, -0.16, 0.0), Vector3(0.44, 0.62, 0.24))
	box(self, STEEL, Vector3(0.0, 0.2, 0.0), Vector3(0.45, 0.13, 0.25))
	ball(self, BROWN, Vector3(0.02, -0.22, 0.12), Vector3(0.26, 0.28, 0.05), {}, 0)
	box(self, CLOTH, Vector3(-0.15, -0.14, 0.125), Vector3(0.035, 0.44, 0.012), Vector3.ZERO, {"glow": 0.7}, 0)
	flame(Vector3(0.07, 0.42, 0.0), ORANGE, 0.23)
	flame(Vector3(0.07, 0.38, 0.07), YELLOW, 0.13)
	box(self, YELLOW, Vector3(-0.13, 0.32, 0.0), Vector3(0.13, 0.12, 0.13))


func m_item_lottery_ticket() -> void:
	box(self, CREAM, Vector3.ZERO, Vector3(0.88, 0.64, 0.07), Vector3(0.0, 0.0, -9.0))
	box(self, RED, Vector3(0.04, 0.24, 0.045), Vector3(0.84, 0.17, 0.015), Vector3(0.0, 0.0, -9.0), {}, 0)
	for i: int in 3:
		box(self, GOLD, Vector3(-0.24 + i * 0.24, -0.01 - i * 0.037, 0.045), Vector3(0.17, 0.17, 0.015), Vector3(0.0, 0.0, -9.0), {"glow": 0.6}, 1)
	ball(self, BROWN, Vector3(-0.2, -0.24, 0.05), Vector3(0.4, 0.2, 0.06), {}, 0)
	ball(self, BROWN, Vector3(0.14, -0.28, 0.05), Vector3(0.2, 0.17, 0.06), {}, 0)


func m_item_nail_knuckles() -> void:
	box(self, TAN, Vector3(0.0, -0.1, 0.0), Vector3(0.86, 0.34, 0.3), Vector3.ZERO, {"stripes": 7.0, "stripe": BROWN})
	box(self, BROWN, Vector3(0.0, -0.1, 0.155), Vector3(0.86, 0.05, 0.015), Vector3.ZERO, {}, 0)
	for i: int in 4:
		var x: float = -0.3 + i * 0.2
		ball(self, DARK, Vector3(x, -0.31, 0.04), Vector3(0.18, 0.18, 0.18))
		capsule(self, BROWN, Vector3(x, 0.23, 0.0), 0.028, 0.38, {}, Vector3(0.0, 0.0, sin(i * 3.0) * 12.0))
		tube(self, STEEL, Vector3(x - sin(sin(i * 3.0) * 0.21) * 0.2, 0.46, 0.0), 0.0, 0.035, 0.11)
	ball(self, RED, Vector3(-0.02, -0.12, 0.16), Vector3(0.26, 0.14, 0.04), {}, 0)


func m_item_old_milk() -> void:
	tube(self, CLOTH, Vector3(0.0, -0.1, 0.0), 0.34, 0.34, 0.6)
	tube(self, BLUE, Vector3(0.0, -0.31, 0.0), 0.346, 0.346, 0.18, {}, Vector3.ZERO, 0)
	tube(self, BLUE, Vector3(0.0, 0.13, 0.0), 0.346, 0.346, 0.12, {}, Vector3.ZERO, 0)
	tube(self, STEEL, Vector3(0.0, 0.22, 0.0), 0.35, 0.35, 0.05)
	ball(self, RED, Vector3(0.0, -0.08, 0.33), Vector3(0.24, 0.16, 0.05), {}, 0)
	ball(self, YELLOW, Vector3(0.0, 0.25, 0.04), Vector3(0.56, 0.13, 0.52), {"glow": 0.2})
	capsule(self, YELLOW, Vector3(0.22, 0.04, 0.27), 0.055, 0.42, {"glow": 0.2})
	capsule(self, STEEL, Vector3(0.18, 0.42, -0.06), 0.035, 0.46, {}, Vector3(0.0, 0.0, -52.0))
	ball(self, STEEL, Vector3(0.38, 0.57, -0.06), Vector3(0.18, 0.12, 0.1))


func m_item_pigeon_loft() -> void:
	box(self, TAN, Vector3(0.0, -0.14, 0.0), Vector3(0.74, 0.54, 0.52), Vector3.ZERO, {"stripes": 15.0, "stripe": BROWN})
	var roof: PrismMesh = PrismMesh.new()
	roof.size = Vector3(0.94, 0.3, 0.66)
	part(self, roof, paint(RED, {"dots": 9.0, "stripe": PINK}), Vector3(0.0, 0.28, 0.0))
	ball(self, DARK, Vector3(-0.02, -0.08, 0.26), Vector3(0.27, 0.29, 0.05), {}, 0)
	ball(self, CLOTH, Vector3(0.22, -0.32, 0.27), Vector3.ONE * 0.08, {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(self, STEEL, Vector3(0.3 * side, 0.36, 0.2), Vector3(0.27, 0.2, 0.2))
		ball(self, STEEL, Vector3(0.38 * side, 0.48, 0.22), Vector3.ONE * 0.13)
		ball(self, ORANGE, Vector3(0.43 * side, 0.47, 0.27), Vector3.ONE * 0.05, {}, 0)


func m_item_plastic_bag() -> void:
	ball(self, CLOTH, Vector3(0.0, -0.14, 0.0), Vector3(0.74, 0.62, 0.56), {"dots": 13.0, "stripe": STEEL})
	tube(self, STEEL, Vector3(0.0, 0.21, 0.0), 0.08, 0.18, 0.15)
	for side: float in [-1.0, 1.0]:
		var ear: PrismMesh = PrismMesh.new()
		ear.size = Vector3(0.16, 0.34, 0.08)
		part(self, ear, paint(CLOTH), Vector3(0.14 * side, 0.4, 0.0), Vector3.ONE, Vector3(0.0, 0.0, -36.0 * side))
	ball(self, RED, Vector3(-0.15, -0.1, 0.27), Vector3(0.18, 0.18, 0.05), {}, 0)
	box(self, BROWN, Vector3(0.17, -0.16, 0.27), Vector3(0.14, 0.17, 0.03), Vector3(0.0, 0.0, 12.0), {}, 0)
	ball(self, GREEN, Vector3(0.02, -0.46, 0.14), Vector3(0.24, 0.17, 0.2), {"glow": 0.5})


func m_item_poop_wallet() -> void:
	box(self, BROWN, Vector3(0.0, -0.08, 0.0), Vector3(0.84, 0.56, 0.28))
	box(self, BROWN.darkened(0.3), Vector3(0.0, 0.07, 0.145), Vector3(0.84, 0.06, 0.02), Vector3.ZERO, {}, 0)
	box(self, GOLD, Vector3(0.28, -0.05, 0.16), Vector3(0.15, 0.15, 0.04), Vector3.ZERO, {"glow": 0.5}, 1)
	ball(self, TAN.darkened(0.3), Vector3(-0.06, 0.27, 0.0), Vector3(0.56, 0.27, 0.34))
	ball(self, TAN.darkened(0.3), Vector3(-0.02, 0.44, 0.0), Vector3(0.32, 0.22, 0.24))
	ball(self, TAN.darkened(0.3), Vector3(-0.2, -0.38, 0.1), Vector3(0.36, 0.17, 0.22))
	ball(self, TAN.darkened(0.3), Vector3(0.24, -0.38, 0.1), Vector3(0.28, 0.14, 0.2))


func m_item_prison_tattoo() -> void:
	box(self, FLESH, Vector3.ZERO, Vector3(0.88, 0.66, 0.1), Vector3(0.0, 0.0, -5.0))
	heart(Vector3(0.0, 0.03, 0.04), BLUE, 0.55)
	capsule(self, STEEL, Vector3(0.0, 0.0, 0.17), 0.03, 0.78, {}, Vector3(0.0, 0.0, -50.0))
	box(self, DARK, Vector3(-0.28, -0.23, 0.17), Vector3(0.17, 0.065, 0.065), Vector3(0.0, 0.0, -50.0), {}, 1)
	capsule(self, RED, Vector3(0.12, -0.03, 0.19), 0.025, 0.18, {"glow": 0.3})
	box(self, BLUE, Vector3(0.02, -0.3, 0.056), Vector3(0.58, 0.035, 0.012), Vector3(0.0, 0.0, -5.0), {}, 0)


func m_item_rubber_boot() -> void:
	boot(Vector3.ZERO, GREEN, GREEN_DARK, 0.95)
	box(self, BROWN, Vector3(0.07, -0.35, 0.0), Vector3(0.76, 0.1, 0.46))
	ball(self, GREEN, Vector3(-0.1, 0.46, 0.0), Vector3(0.32, 0.13, 0.32), {"dots": 16.0, "stripe": TAN, "glow": 0.3})
	ball(self, DARK, Vector3(0.3, -0.14, 0.2), Vector3(0.17, 0.15, 0.06), {}, 0)
	ball(self, FLESH, Vector3(0.31, -0.15, 0.23), Vector3(0.11, 0.1, 0.09), {}, 1)


func m_item_sandwich() -> void:
	ball(self, TAN, Vector3(0.0, -0.22, 0.0), Vector3(0.86, 0.24, 0.62))
	ball(self, PINK, Vector3(0.0, -0.08, 0.02), Vector3(0.92, 0.14, 0.66), {"dots": 14.0, "stripe": RED})
	ball(self, GREEN, Vector3(0.0, 0.02, 0.0), Vector3(0.96, 0.12, 0.7), {"dots": 18.0, "stripe": GREEN_DARK})
	ball(self, TAN, Vector3(0.0, 0.19, -0.02), Vector3(0.84, 0.36, 0.6))
	for i: int in 6:
		ball(self, GREEN_DARK, Vector3(sin(i * 2.4) * 0.26, 0.31 + cos(i * 1.9) * 0.025, cos(i * 2.4) * 0.17), Vector3(0.12, 0.06, 0.12), {}, 0)
	ball(self, DARK, Vector3(0.36, 0.42, 0.1), Vector3.ONE * 0.085)


func m_item_scarf() -> void:
	ring(self, paint(PURPLE), Vector3(0.0, 0.22, 0.0), 0.15, 0.36, Vector3(24.0, 0.0, 0.0))
	box(self, PINK, Vector3(-0.15, -0.16, 0.24), Vector3(0.23, 0.56, 0.12), Vector3(0.0, 0.0, -9.0), {"stripes": 3.0, "stripe": PURPLE})
	box(self, GREEN_DARK, Vector3(0.16, -0.2, 0.2), Vector3(0.22, 0.6, 0.12), Vector3(0.0, 0.0, 11.0), {"dots": 14.0, "stripe": GREEN})
	for i: int in 3:
		capsule(self, PINK, Vector3(-0.26 + i * 0.07, -0.49, 0.24), 0.022, 0.17)
		capsule(self, GREEN, Vector3(0.16 + i * 0.07, -0.55, 0.2), 0.022, 0.17)


func m_item_shawarma() -> void:
	tube(self, CREAM, Vector3(0.0, -0.05, 0.0), 0.33, 0.19, 0.74, {"dots": 15.0, "stripe": TAN}, Vector3(0.0, 0.0, -16.0))
	tube(self, BROWN, Vector3(-0.08, -0.31, 0.0), 0.25, 0.2, 0.26, {}, Vector3(0.0, 0.0, -16.0))
	for entry: Array in [[GREEN, Vector3(0.08, 0.34, 0.1)], [PINK, Vector3(0.2, 0.32, -0.06)], [BROWN, Vector3(0.1, 0.38, -0.08)], [GREEN, Vector3(0.24, 0.29, 0.1)]]:
		ball(self, entry[0], entry[1], Vector3.ONE * 0.19, {}, 1)
	capsule(self, PINK, Vector3(-0.28, -0.45, 0.06), 0.035, 0.34, {}, Vector3(0.0, 0.0, 55.0))


func m_item_skateboard() -> void:
	box(self, YELLOW, Vector3.ZERO, Vector3(0.78, 0.08, 0.36), Vector3.ZERO, {})
	for side: float in [-1.0, 1.0]:
		box(self, YELLOW, Vector3(0.47 * side, 0.07, 0.0), Vector3(0.24, 0.08, 0.34), Vector3(0.0, 0.0, 32.0 * side))
		box(self, STEEL, Vector3(0.28 * side, -0.08, 0.0), Vector3(0.08, 0.09, 0.34), Vector3.ZERO, {}, 1)
		for depth: float in [-1.0, 1.0]:
			tube(self, PINK if side < 0.0 else CYAN, Vector3(0.28 * side, -0.17, 0.2 * depth), 0.12, 0.12, 0.1, {}, Vector3(90.0, 0.0, 0.0))
	box(self, DARK, Vector3(0.0, 0.05, 0.0), Vector3(0.26, 0.03, 0.24), Vector3.ZERO, {}, 0)
	peepers(Vector3(0.0, 0.0, 0.19), 0.07, 0.08)


func m_item_stink_lamp() -> void:
	tube(self, BROWN, Vector3(0.0, -0.18, 0.0), 0.06, 0.08, 0.62)
	tube(self, BROWN, Vector3(0.0, -0.49, 0.0), 0.24, 0.28, 0.08)
	box(self, GREEN, Vector3(0.0, 0.21, 0.0), Vector3(0.28, 0.24, 0.28), Vector3.ZERO, {"glow": 0.6})
	ball(self, YELLOW, Vector3(0.0, 0.21, 0.14), Vector3(0.18, 0.14, 0.05), {"glow": 1.0}, 0)
	tube(self, BROWN, Vector3(0.0, 0.4, 0.0), 0.08, 0.34, 0.14)
	for at: Vector3 in [Vector3(-0.38, 0.16, 0.0), Vector3(0.37, 0.26, 0.08), Vector3(0.33, -0.08, 0.0), Vector3(-0.3, -0.18, 0.1)]:
		flame(at, GREEN, 0.14)


func m_item_stinky_pants() -> void:
	box(self, BROWN, Vector3(0.0, 0.16, 0.0), Vector3(0.62, 0.34, 0.28))
	box(self, BROWN.darkened(0.35), Vector3(0.0, 0.34, 0.0), Vector3(0.64, 0.09, 0.3))
	for side: float in [-1.0, 1.0]:
		box(self, BROWN, Vector3(0.18 * side, -0.21, 0.0), Vector3(0.27, 0.46, 0.26), Vector3(0.0, 0.0, 7.0 * side))
	box(self, YELLOW, Vector3(0.0, 0.33, 0.16), Vector3(0.07, 0.07, 0.02), Vector3.ZERO, {}, 0)
	ball(self, TAN.darkened(0.35), Vector3(0.04, -0.06, 0.14), Vector3(0.38, 0.3, 0.05), {}, 0)
	for i: int in 3:
		flame(Vector3(-0.18 + i * 0.18, 0.53 + 0.06 * (i % 2), 0.0), GREEN, 0.085)


func m_item_stray_dog() -> void:
	ball(self, TAN, Vector3(-0.06, -0.1, 0.0), Vector3(0.64, 0.4, 0.4), {"dots": 11.0, "stripe": BROWN})
	ball(self, TAN, Vector3(0.28, 0.2, 0.04), Vector3(0.4, 0.38, 0.36))
	ball(self, CREAM, Vector3(0.45, 0.13, 0.1), Vector3(0.24, 0.18, 0.2))
	ball(self, DARK, Vector3(0.56, 0.17, 0.12), Vector3.ONE * 0.08)
	ball(self, BROWN, Vector3(0.15, 0.38, 0.12), Vector3(0.16, 0.27, 0.1))
	peepers(Vector3(0.35, 0.28, 0.19), 0.075, 0.1)
	for i: int in 4:
		capsule(self, BROWN, Vector3(-0.26 + (i / 2) * 0.4, -0.34, 0.14 if i % 2 == 0 else -0.14), 0.055, 0.26)
	capsule(self, TAN, Vector3(-0.42, 0.1, 0.0), 0.045, 0.34, {}, Vector3(0.0, 0.0, 42.0))
	capsule(self, CREAM, Vector3(0.5, 0.05, 0.18), 0.03, 0.26, {}, Vector3(0.0, 0.0, 85.0))


func m_item_vodka() -> void:
	flask(Vector3(0.0, -0.08, 0.0), MINT.lightened(0.35), CLOTH, 1.05)
	for i: int in 2:
		box(self, DARK, Vector3(0.0, -0.09 - i * 0.09, 0.22), Vector3(0.24, 0.028, 0.012), Vector3.ZERO, {}, 0)
	ball(self, GREEN_DARK.lightened(0.35), Vector3(0.02, -0.31, 0.19), Vector3(0.24, 0.1, 0.05), {}, 0)


func m_item_week_socks() -> void:
	for i: int in 7:
		var x: float = -0.38 + i * 0.127
		var color: Color = [RED, YELLOW, GREEN, CYAN, PINK, STEEL, PURPLE][i]
		capsule(self, color, Vector3(x, 0.0, sin(i * 2.0) * 0.05), 0.075, 0.66, {"dots": 18.0, "stripe": color.darkened(0.4)}, Vector3(0.0, 0.0, sin(i * 3.0) * 7.0))
		flame(Vector3(x, 0.46 + 0.05 * (i % 2), 0.0), GREEN, 0.055)
	box(self, BROWN, Vector3(0.0, 0.06, 0.12), Vector3(0.96, 0.09, 0.06))
	box(self, CLOTH, Vector3(0.0, 0.06, 0.17), Vector3(0.22, 0.14, 0.02), Vector3.ZERO, {}, 1)
	box(self, DARK, Vector3(0.0, 0.06, 0.19), Vector3(0.13, 0.03, 0.008), Vector3.ZERO, {}, 0)


func m_item_work_gloves() -> void:
	for side: float in [-1.0, 1.0]:
		var hand: Node3D = joint(self, Vector3(0.25 * side, 0.0, 0.03 * side))
		hand.rotation.z = -0.14 * side
		ball(hand, TAN, Vector3(0.0, -0.04, 0.0), Vector3(0.38, 0.44, 0.22))
		for i: int in 3:
			capsule(hand, TAN, Vector3(-0.11 + i * 0.11, 0.25, 0.0), 0.055, 0.3)
		capsule(hand, TAN, Vector3(0.2 * side, 0.02, 0.0), 0.06, 0.26, {}, Vector3(0.0, 0.0, -52.0 * side))
		box(hand, BROWN, Vector3(0.0, -0.31, 0.0), Vector3(0.34, 0.18, 0.23))
		ball(hand, RED, Vector3(0.03 * side, -0.06, 0.11), Vector3(0.18, 0.13, 0.04), {}, 0)
