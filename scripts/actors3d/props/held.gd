extends "res://scripts/actors3d/prop.gd"

const RED: Color = Color(1.0, 0.04, 0.14)
const ORANGE: Color = Color(1.0, 0.48, 0.02)
const YELLOW: Color = Color(1.0, 0.92, 0.05)
const GREEN: Color = Color(0.25, 0.98, 0.08)
const CYAN: Color = Color(0.05, 0.9, 0.98)
const BLUE: Color = Color(0.13, 0.18, 0.92)
const PINK: Color = Color(1.0, 0.08, 0.84)
const STEEL: Color = Color(0.6, 0.63, 0.73)
const IRON: Color = Color(0.28, 0.29, 0.37)
const BLADE: Color = Color(0.82, 0.86, 0.96)
const WOOD: Color = Color(0.48, 0.26, 0.07)
const WOOD_LIGHT: Color = Color(0.78, 0.47, 0.19)
const CREAM: Color = Color(0.96, 0.9, 0.7)
const CLOTH: Color = Color(0.92, 0.92, 0.9)
const DIRT: Color = Color(0.45, 0.25, 0.07)
const FLESH: Color = Color(0.96, 0.68, 0.52)
const ALONG: Vector3 = Vector3(90.0, 0.0, 0.0)


func m_held_blowtorch() -> void:
	tube(self, ORANGE, Vector3(0.0, -0.02, -0.28), 0.19, 0.19, 0.42, {}, ALONG)
	ball(self, ORANGE, Vector3(0.0, -0.02, -0.5), Vector3(0.38, 0.38, 0.16))
	box(self, CLOTH, Vector3(0.0, 0.1, -0.28), Vector3(0.2, 0.17, 0.2), Vector3.ZERO, {}, 1)
	box(self, WOOD, Vector3(0.0, -0.24, -0.1), Vector3(0.1, 0.22, 0.12))
	tube(self, STEEL, Vector3(0.0, 0.0, 0.05), 0.075, 0.075, 0.24, {}, ALONG)
	tube(self, IRON, Vector3(0.0, 0.0, 0.2), 0.12, 0.12, 0.09, {}, ALONG)
	flame(Vector3(0.0, 0.0, 0.32), CYAN, 0.2)
	flame(Vector3(0.0, 0.0, 0.47), YELLOW, 0.14)


func m_held_bottle() -> void:
	tube(self, GREEN, Vector3(0.0, 0.0, -0.14), 0.22, 0.22, 0.52, {}, ALONG)
	ball(self, GREEN, Vector3(0.0, 0.0, 0.13), Vector3(0.44, 0.44, 0.24))
	tube(self, GREEN.darkened(0.2), Vector3(0.0, 0.0, 0.32), 0.09, 0.11, 0.26, {}, ALONG)
	tube(self, YELLOW, Vector3(0.0, 0.0, 0.47), 0.1, 0.1, 0.09, {"glow": 0.3}, ALONG)
	tube(self, CREAM, Vector3(0.0, 0.0, -0.16), 0.227, 0.227, 0.24, {}, ALONG, 0)
	box(self, RED, Vector3(0.0, 0.22, -0.16), Vector3(0.14, 0.03, 0.1), Vector3.ZERO, {}, 0)


func m_held_condensed_milk() -> void:
	tube(self, CLOTH, Vector3.ZERO, 0.28, 0.28, 0.46)
	tube(self, BLUE, Vector3(0.0, 0.17, 0.0), 0.286, 0.286, 0.11, {}, Vector3.ZERO, 0)
	tube(self, BLUE, Vector3(0.0, -0.17, 0.0), 0.286, 0.286, 0.11, {}, Vector3.ZERO, 0)
	tube(self, STEEL, Vector3(0.0, 0.24, 0.0), 0.29, 0.29, 0.04)
	ball(self, RED, Vector3(0.0, 0.0, 0.27), Vector3(0.17, 0.15, 0.04), {}, 0)
	box(self, STEEL, Vector3(0.0, 0.32, -0.2), Vector3(0.34, 0.03, 0.3), Vector3(48.0, 0.0, 0.0))
	capsule(self, CREAM, Vector3(0.1, 0.4, 0.12), 0.025, 0.4, {}, Vector3(48.0, 0.0, -22.0))
	flame(Vector3(0.02, -0.02, 0.29), CREAM, 0.1)
	ball(self, CREAM, Vector3(0.02, -0.18, 0.29), Vector3(0.08, 0.15, 0.06))


func m_held_crossbow() -> void:
	box(self, WOOD, Vector3(0.0, -0.04, -0.06), Vector3(0.13, 0.13, 0.8))
	box(self, WOOD, Vector3(0.0, -0.18, -0.24), Vector3(0.09, 0.18, 0.11))
	for side: float in [-1.0, 1.0]:
		capsule(self, WOOD.darkened(0.3), Vector3(0.2 * side, 0.03, 0.22), 0.045, 0.46, {}, Vector3(0.0, 40.0 * side, 90.0))
		capsule(self, CLOTH, Vector3(0.2 * side, 0.05, -0.02), 0.012, 0.52, {}, Vector3(0.0, -50.0 * side, 90.0))
	tube(self, STEEL, Vector3(0.0, 0.07, 0.08), 0.025, 0.025, 0.72, {}, ALONG, 1)
	tube(self, BLADE, Vector3(0.0, 0.07, 0.49), 0.075, 0.0, 0.14, {}, Vector3(-90.0, 0.0, 0.0))
	box(self, RED, Vector3(0.0, 0.07, -0.02), Vector3(0.06, 0.05, 0.1), Vector3.ZERO, {}, 0)


func m_held_extension_cord() -> void:
	var coil: Vector3 = Vector3(0.0, 0.0, -0.18)
	ring(self, paint(ORANGE), coil, 0.15, 0.3, Vector3(0.0, 0.0, 90.0))
	ring(self, paint(ORANGE.darkened(0.2)), coil + Vector3(0.06, 0.0, 0.03), 0.13, 0.25, Vector3(0.0, 12.0, 90.0))
	box(self, CLOTH, Vector3(0.0, 0.0, 0.16), Vector3(0.2, 0.18, 0.24))
	for side: float in [-1.0, 1.0]:
		box(self, IRON, Vector3(0.045 * side, 0.0, 0.31), Vector3(0.035, 0.05, 0.09), Vector3.ZERO, {}, 1)
	for entry: Array in [[Vector3(0.04, 0.1, 0.39), 38.0], [Vector3(-0.02, 0.0, 0.46), -36.0], [Vector3(0.05, -0.09, 0.52), 40.0]]:
		flicker(box(self, YELLOW, entry[0], Vector3(0.045, 0.17, 0.05), Vector3(0.0, 0.0, entry[1]), {"glow": 1.0}, 1))


func m_held_frying_pan() -> void:
	box(self, WOOD, Vector3(0.0, 0.0, -0.33), Vector3(0.1, 0.07, 0.38))
	tube(self, IRON, Vector3(0.0, 0.0, 0.17), 0.35, 0.28, 0.14)
	tube(self, STEEL, Vector3(0.0, 0.075, 0.17), 0.27, 0.27, 0.02, {}, Vector3.ZERO, 0)
	ball(self, DIRT, Vector3(0.07, 0.09, 0.2), Vector3(0.14, 0.04, 0.17), {}, 0)
	ball(self, WHITE, Vector3(-0.1, 0.09, 0.11), Vector3(0.11, 0.03, 0.08), {}, 0)


func m_held_laser_pointer() -> void:
	box(self, STEEL, Vector3(0.0, 0.0, -0.08), Vector3(0.24, 0.22, 0.62))
	box(self, IRON, Vector3(0.0, 0.0, -0.06), Vector3(0.255, 0.1, 0.26), Vector3.ZERO, {}, 1)
	ball(self, RED, Vector3(0.0, 0.12, -0.06), Vector3(0.11, 0.08, 0.11), {"glow": 0.5}, 1)
	tube(self, IRON, Vector3(0.0, 0.0, 0.27), 0.085, 0.085, 0.1, {}, ALONG)
	tube(self, RED, Vector3(0.0, 0.0, 0.39), 0.035, 0.035, 0.15, {"glow": 0.9}, ALONG, 1)
	flame(Vector3(0.0, 0.0, 0.5), RED, 0.12)


func m_held_lighter() -> void:
	box(self, RED, Vector3(0.0, -0.03, -0.15), Vector3(0.24, 0.36, 0.5))
	box(self, YELLOW, Vector3(0.0, -0.07, -0.17), Vector3(0.255, 0.15, 0.3), Vector3.ZERO, {}, 0)
	box(self, STEEL, Vector3(0.0, 0.01, 0.16), Vector3(0.23, 0.28, 0.15))
	tube(self, IRON, Vector3(0.0, 0.18, 0.14), 0.08, 0.08, 0.14, {"stripes": 14.0, "stripe": STEEL}, Vector3(0.0, 0.0, 90.0))
	flame(Vector3(0.0, 0.07, 0.33), ORANGE, 0.24)
	flame(Vector3(0.0, 0.05, 0.37), YELLOW, 0.14)
	flame(Vector3(0.02, 0.2, 0.38), ORANGE, 0.1)


func m_held_mop() -> void:
	capsule(self, WOOD, Vector3(0.0, 0.0, -0.24), 0.045, 0.72, {}, ALONG)
	box(self, CYAN, Vector3(0.0, 0.0, 0.15), Vector3(0.28, 0.16, 0.13))
	box(self, BLUE, Vector3(0.0, 0.0, 0.15), Vector3(0.07, 0.17, 0.14), Vector3.ZERO, {}, 0)
	for i: int in 11:
		var spread: float = (i % 4 - 1.5) * 0.085
		var drop: float = (i / 4 - 1.0) * 0.08
		capsule(self, CLOTH if i % 3 != 0 else STEEL, Vector3(spread * 1.35, drop - 0.02, 0.36), 0.038, 0.32, {}, Vector3(90.0 - drop * 140.0, spread * 130.0, 0.0))
	ball(self, DIRT, Vector3(0.1, -0.02, 0.45), Vector3(0.15, 0.12, 0.15), {}, 1)
	ball(self, WHITE, Vector3(-0.08, 0.1, 0.38), Vector3.ONE * 0.12)
	ball(self, BLACK, Vector3(-0.08, 0.12, 0.44), Vector3.ONE * 0.055, {}, 0)


func m_held_mosin() -> void:
	box(self, WOOD, Vector3(0.0, -0.03, -0.2), Vector3(0.11, 0.17, 0.5), Vector3(-6.0, 0.0, 0.0))
	box(self, WOOD.darkened(0.15), Vector3(0.0, -0.1, -0.43), Vector3(0.11, 0.2, 0.16))
	box(self, WOOD_LIGHT, Vector3(0.0, 0.01, 0.11), Vector3(0.09, 0.09, 0.3))
	tube(self, STEEL, Vector3(0.0, 0.05, 0.28), 0.034, 0.038, 0.52, {}, ALONG)
	tube(self, IRON, Vector3(0.0, 0.05, 0.55), 0.05, 0.05, 0.05, {}, ALONG, 1)
	capsule(self, STEEL, Vector3(0.1, 0.07, -0.1), 0.027, 0.17, {}, Vector3(0.0, 0.0, 70.0))
	ball(self, STEEL, Vector3(0.19, 0.1, -0.1), Vector3.ONE * 0.075, {}, 1)
	capsule(self, RED, Vector3(0.06, -0.11, 0.0), 0.016, 0.52, {}, Vector3(86.0, 0.0, 0.0))
	box(self, YELLOW, Vector3(0.0, -0.1, -0.52), Vector3(0.115, 0.17, 0.035), Vector3.ZERO, {}, 1)


func m_held_pipe_gun() -> void:
	box(self, WOOD, Vector3(0.0, -0.19, -0.27), Vector3(0.14, 0.34, 0.19), Vector3(18.0, 0.0, 0.0))
	box(self, WOOD, Vector3(0.0, -0.04, -0.14), Vector3(0.17, 0.15, 0.36))
	tube(self, STEEL, Vector3(0.0, 0.09, 0.14), 0.14, 0.14, 0.62, {}, ALONG)
	tube(self, BLACK, Vector3(0.0, 0.09, 0.455), 0.1, 0.1, 0.02, {}, ALONG, 0)
	tube(self, CYAN, Vector3(0.0, 0.09, 0.0), 0.152, 0.152, 0.15, {"stripes": 7.0, "stripe": CYAN.darkened(0.35)}, ALONG, 1)
	box(self, IRON, Vector3(0.0, 0.24, 0.06), Vector3(0.08, 0.07, 0.17), Vector3.ZERO, {}, 1)


func m_held_plunger() -> void:
	capsule(self, WOOD, Vector3(0.0, 0.0, -0.18), 0.055, 0.72, {}, ALONG)
	tube(self, RED, Vector3(0.0, 0.0, 0.32), 0.33, 0.14, 0.32, {}, ALONG)
	ring(self, paint(RED.darkened(0.25)), Vector3(0.0, 0.0, 0.48), 0.25, 0.35, ALONG)
	ball(self, DIRT, Vector3(0.12, 0.1, 0.46), Vector3(0.17, 0.14, 0.09), {}, 1)


func m_held_rolling_pin() -> void:
	tube(self, WOOD_LIGHT, Vector3.ZERO, 0.2, 0.2, 0.58, {}, ALONG)
	for end: float in [-1.0, 1.0]:
		tube(self, WOOD, Vector3(0.0, 0.0, 0.4 * end), 0.075, 0.075, 0.24, {}, ALONG)
	ball(self, RED, Vector3(0.03, 0.19, 0.06), Vector3(0.17, 0.05, 0.2), {}, 0)
	box(self, CREAM, Vector3(-0.06, 0.2, -0.13), Vector3(0.09, 0.015, 0.25), Vector3.ZERO, {}, 0)


func m_held_rotten_cheese() -> void:
	var wedge: PrismMesh = PrismMesh.new()
	wedge.size = Vector3(0.82, 0.46, 0.32)
	part(self, wedge, paint(YELLOW), Vector3.ZERO, Vector3.ONE, Vector3(0.0, 90.0, 0.0))
	for entry: Array in [[Vector3(0.13, -0.08, 0.15), 0.12, DIRT], [Vector3(0.14, -0.1, -0.18), 0.17, GREEN], [Vector3(-0.14, -0.06, 0.02), 0.14, DIRT], [Vector3(0.06, 0.12, 0.0), 0.11, GREEN]]:
		ball(self, entry[2], entry[0], Vector3.ONE * entry[1], {}, 0)
	for i: int in 3:
		flame(Vector3(-0.08 + i * 0.1, 0.34 + 0.08 * (i % 2), -0.15 + i * 0.16), GREEN, 0.08)


func m_held_shiv() -> void:
	box(self, CREAM, Vector3(0.0, 0.0, -0.3), Vector3(0.15, 0.13, 0.34), Vector3.ZERO, {"stripes": 6.0, "stripe": WOOD_LIGHT})
	for i: int in 3:
		box(self, WOOD_LIGHT, Vector3(0.0, 0.0, -0.4 + i * 0.1), Vector3(0.165, 0.145, 0.03), Vector3.ZERO, {}, 0)
	box(self, STEEL, Vector3(0.0, 0.0, 0.09), Vector3(0.07, 0.16, 0.44))
	var tip: PrismMesh = PrismMesh.new()
	tip.size = Vector3(0.16, 0.22, 0.07)
	part(self, tip, paint(BLADE, {"glow": 0.2}), Vector3(0.0, 0.0, 0.42), Vector3.ONE, Vector3(90.0, 0.0, 90.0))
	for i: int in 3:
		ball(self, RED, Vector3(0.04, -0.07 - 0.03 * (i % 2), 0.02 + i * 0.12), Vector3(0.06, 0.1, 0.07), {"glow": 0.2}, 0)


func m_held_shovel() -> void:
	box(self, WOOD, Vector3(0.0, 0.0, -0.49), Vector3(0.26, 0.07, 0.07))
	capsule(self, WOOD_LIGHT, Vector3(0.0, 0.0, -0.2), 0.045, 0.6, {}, ALONG)
	box(self, IRON, Vector3(0.0, 0.0, 0.14), Vector3(0.18, 0.09, 0.15))
	box(self, STEEL, Vector3(0.0, 0.0, 0.29), Vector3(0.38, 0.06, 0.26))
	var tip: PrismMesh = PrismMesh.new()
	tip.size = Vector3(0.38, 0.17, 0.06)
	part(self, tip, paint(BLADE), Vector3(0.0, 0.0, 0.5), Vector3.ONE, Vector3(90.0, 0.0, 0.0))
	ball(self, DIRT, Vector3(0.08, 0.05, 0.37), Vector3(0.18, 0.06, 0.17), {}, 0)


func m_held_slingshot() -> void:
	capsule(self, CYAN, Vector3(0.0, 0.0, -0.33), 0.065, 0.28, {}, ALONG)
	capsule(self, WOOD, Vector3(0.0, 0.0, -0.1), 0.055, 0.34, {}, ALONG)
	for side: float in [-1.0, 1.0]:
		capsule(self, WOOD, Vector3(0.15 * side, 0.0, 0.19), 0.05, 0.42, {}, Vector3(90.0, 38.0 * side, 0.0))
		capsule(self, PINK, Vector3(0.14 * side, 0.04, 0.17), 0.024, 0.42, {}, Vector3(90.0, -38.0 * side, 0.0))
	ball(self, STEEL, Vector3(0.0, 0.05, 0.02), Vector3(0.14, 0.12, 0.14))


func m_held_slipper() -> void:
	ball(self, BLUE, Vector3(0.0, -0.1, 0.0), Vector3(0.5, 0.17, 0.92))
	ball(self, PINK, Vector3(0.0, 0.05, 0.14), Vector3(0.48, 0.34, 0.54), {"stripes": 12.0, "stripe": CLOTH})
	ball(self, PINK, Vector3(0.0, 0.03, -0.32), Vector3(0.3, 0.14, 0.24), {}, 1)
	ball(self, BLACK, Vector3(0.0, 0.13, -0.09), Vector3(0.26, 0.16, 0.12), {}, 0)
	ball(self, DIRT, Vector3(0.15, 0.17, 0.2), Vector3(0.13, 0.08, 0.15), {}, 0)


func m_held_sock() -> void:
	capsule(self, CLOTH, Vector3(0.0, 0.1, -0.14), 0.15, 0.52)
	tube(self, RED, Vector3(0.0, 0.32, -0.14), 0.16, 0.16, 0.13)
	capsule(self, CLOTH, Vector3(0.0, -0.14, 0.12), 0.15, 0.56, {}, ALONG)
	ball(self, DIRT, Vector3(0.1, -0.12, 0.1), Vector3(0.17, 0.17, 0.2), {}, 0)
	ball(self, FLESH, Vector3(0.0, -0.14, 0.4), Vector3(0.14, 0.16, 0.09), {}, 1)
	for i: int in 3:
		flame(Vector3(-0.11 + i * 0.11, 0.52 + 0.07 * (i % 2), -0.14), GREEN, 0.08)


func m_held_spray_can() -> void:
	tube(self, PINK, Vector3(0.0, -0.06, -0.14), 0.21, 0.21, 0.56)
	tube(self, CLOTH, Vector3(0.0, -0.06, -0.14), 0.218, 0.218, 0.26, {}, Vector3.ZERO, 0)
	tube(self, CYAN, Vector3(0.0, 0.17, -0.14), 0.218, 0.218, 0.05, {}, Vector3.ZERO, 0)
	tube(self, STEEL, Vector3(0.0, 0.27, -0.14), 0.09, 0.19, 0.11)
	box(self, RED, Vector3(0.0, 0.36, -0.09), Vector3(0.09, 0.09, 0.15))
	ball(self, RED, Vector3(0.0, -0.02, 0.08), Vector3(0.12, 0.14, 0.04), {}, 0)
	for i: int in 4:
		flame(Vector3((i % 2) * 0.1 - 0.05, 0.36 + (i / 2) * 0.09 - 0.04, 0.12 + i * 0.1), PINK, 0.08 + i * 0.025)


func m_held_syringe() -> void:
	tube(self, STEEL, Vector3(0.0, 0.0, -0.46), 0.17, 0.17, 0.06, {}, ALONG)
	tube(self, STEEL, Vector3(0.0, 0.0, -0.37), 0.05, 0.05, 0.14, {}, ALONG)
	tube(self, CLOTH, Vector3(0.0, 0.0, -0.06), 0.14, 0.14, 0.5, {}, ALONG)
	tube(self, GREEN, Vector3(0.0, 0.0, 0.03), 0.147, 0.147, 0.3, {"glow": 0.5}, ALONG, 0)
	for i: int in 4:
		box(self, BLACK, Vector3(0.0, 0.145, -0.25 + i * 0.11), Vector3(0.09, 0.012, 0.022), Vector3.ZERO, {}, 0)
	tube(self, IRON, Vector3(0.0, 0.0, 0.23), 0.17, 0.17, 0.07, {}, ALONG)
	tube(self, BLADE, Vector3(0.0, 0.0, 0.4), 0.02, 0.025, 0.3, {}, ALONG, 1)
	flame(Vector3(0.0, 0.0, 0.57), GREEN, 0.08)


func m_held_tin_bomb() -> void:
	tube(self, STEEL, Vector3.ZERO, 0.3, 0.3, 0.46)
	tube(self, RED, Vector3.ZERO, 0.307, 0.307, 0.27, {}, Vector3.ZERO, 0)
	ball(self, CLOTH, Vector3(0.0, 0.01, 0.3), Vector3(0.19, 0.19, 0.04), {}, 0)
	for side: float in [-1.0, 1.0]:
		ball(self, BLACK, Vector3(0.04 * side, 0.035, 0.32), Vector3.ONE * 0.045, {}, 0)
	capsule(self, WOOD, Vector3(0.05, 0.33, 0.0), 0.025, 0.22, {}, Vector3(0.0, 0.0, -34.0))
	flame(Vector3(0.15, 0.45, 0.0), YELLOW, 0.17)
