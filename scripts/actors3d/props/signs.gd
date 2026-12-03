extends "res://scripts/actors3d/prop.gd"

const RED: Color = Color(1.0, 0.04, 0.14)
const ORANGE: Color = Color(1.0, 0.48, 0.02)
const YELLOW: Color = Color(1.0, 0.92, 0.05)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const GREEN: Color = Color(0.25, 0.98, 0.08)
const GREEN_DARK: Color = Color(0.2, 0.55, 0.12)
const CYAN: Color = Color(0.05, 0.9, 0.98)
const BLUE: Color = Color(0.13, 0.18, 0.92)
const PINK: Color = Color(1.0, 0.08, 0.84)
const STEEL: Color = Color(0.6, 0.63, 0.73)
const IRON: Color = Color(0.28, 0.29, 0.37)
const WOOD: Color = Color(0.48, 0.26, 0.07)
const TAN: Color = Color(0.96, 0.68, 0.5)
const CREAM: Color = Color(0.96, 0.9, 0.7)
const CLOTH: Color = Color(0.92, 0.92, 0.9)
const BROWN: Color = Color(0.42, 0.22, 0.07)
const DARK: Color = Color(0.13, 0.11, 0.17)


func m_stat_armor() -> void:
	box(self, STEEL, Vector3(0.0, 0.14, 0.0), Vector3(0.76, 0.52, 0.18))
	var low: PrismMesh = PrismMesh.new()
	low.size = Vector3(0.76, 0.42, 0.18)
	part(self, low, paint(STEEL), Vector3(0.0, -0.33, 0.0), Vector3.ONE, Vector3(180.0, 0.0, 0.0))
	box(self, IRON, Vector3(0.0, 0.0, 0.1), Vector3(0.08, 0.76, 0.03), Vector3.ZERO, {}, 1)
	box(self, IRON, Vector3(0.0, 0.12, 0.1), Vector3(0.72, 0.08, 0.03), Vector3.ZERO, {}, 1)
	cross(Vector3(-0.19, 0.27, 0.11), CLOTH, 0.13)
	ball(self, BROWN, Vector3(0.2, -0.09, 0.1), Vector3(0.16, 0.13, 0.04), {}, 0)


func m_stat_attack_speed() -> void:
	tube(self, CLOTH, Vector3(0.0, -0.05, 0.0), 0.43, 0.43, 0.22, {}, Vector3(90.0, 0.0, 0.0))
	ring(self, paint(STEEL), Vector3(0.0, -0.05, 0.1), 0.38, 0.47, Vector3(90.0, 0.0, 0.0))
	box(self, STEEL, Vector3(0.0, 0.45, 0.0), Vector3(0.18, 0.13, 0.16))
	for i: int in 8:
		var angle: float = TAU * i / 8.0
		box(self, DARK, Vector3(cos(angle) * 0.31, -0.05 + sin(angle) * 0.31, 0.12), Vector3(0.09, 0.025, 0.01), Vector3(0.0, 0.0, rad_to_deg(angle)), {}, 0)
	zigzag(Vector3(0.0, -0.05, 0.18), YELLOW, 0.9)


func m_stat_crit() -> void:
	spikes(Vector3.ZERO, RED, 7, 0.34, 0.12)
	ball(self, RED, Vector3.ZERO, Vector3(0.62, 0.62, 0.32), {"glow": 0.3})
	box(self, YELLOW, Vector3(0.0, 0.1, 0.17), Vector3(0.13, 0.3, 0.07), Vector3.ZERO, {"glow": 0.8})
	box(self, YELLOW, Vector3(0.0, -0.17, 0.17), Vector3(0.13, 0.12, 0.07), Vector3.ZERO, {"glow": 0.8})


func m_stat_damage() -> void:
	capsule(self, WOOD, Vector3(-0.17, -0.2, 0.0), 0.065, 0.76, {}, Vector3(0.0, 0.0, -44.0))
	var head: Node3D = joint(self, Vector3(0.17, 0.19, 0.0))
	head.rotation.z = -0.77
	box(head, STEEL, Vector3(0.09, 0.0, 0.0), Vector3(0.54, 0.34, 0.17))
	box(head, CLOTH, Vector3(0.38, 0.0, 0.0), Vector3(0.08, 0.42, 0.1), Vector3.ZERO, {"glow": 0.3})
	ball(head, RED, Vector3(0.28, -0.1, 0.09), Vector3(0.24, 0.2, 0.05), {"glow": 0.2}, 0)
	capsule(head, RED, Vector3(0.34, -0.3, 0.07), 0.035, 0.22, {"glow": 0.2})
	ball(head, DARK, Vector3(-0.07, 0.07, 0.09), Vector3.ONE * 0.1, {}, 0)


func m_stat_dodge() -> void:
	ball(self, YELLOW, Vector3(0.04, -0.17, 0.0), Vector3(0.74, 0.34, 0.46))
	ball(self, BROWN, Vector3(0.04, -0.27, 0.1), Vector3(0.28, 0.1, 0.3), {}, 0)
	for side: float in [-1.0, 1.0]:
		tube(self, YELLOW, Vector3(0.04 + 0.33 * side, 0.08, 0.0), 0.0, 0.12, 0.4, {}, Vector3(0.0, 0.0, -38.0 * side))
	tube(self, CREAM, Vector3(0.04, 0.17, 0.0), 0.0, 0.09, 0.5)
	for i: int in 3:
		box(self, CYAN, Vector3(-0.52 - 0.05 * (i % 2), 0.14 - i * 0.17, 0.0), Vector3(0.28, 0.04, 0.04), Vector3.ZERO, {"glow": 0.8}, 1)


func m_stat_max_hp() -> void:
	heart(Vector3.ZERO, RED, 1.0, {"glow": 0.15})
	capsule(self, BROWN.darkened(0.4), Vector3(0.02, -0.04, 0.2), 0.016, 0.52, {}, Vector3(0.0, 0.0, 9.0))
	for i: int in 3:
		box(self, CREAM, Vector3(0.05 - i * 0.03, 0.12 - i * 0.17, 0.21), Vector3(0.18, 0.035, 0.03), Vector3(0.0, 0.0, 9.0), {}, 1)
	ball(self, CLOTH, Vector3(-0.26, 0.24, 0.18), Vector3(0.15, 0.08, 0.04), {"glow": 0.8}, 0)


func m_stat_pickup() -> void:
	capsule(self, STEEL, Vector3(0.0, 0.3, 0.0), 0.06, 0.48)
	box(self, IRON, Vector3(0.0, 0.05, 0.0), Vector3(0.34, 0.13, 0.22))
	for side: float in [-1.0, 1.0]:
		capsule(self, STEEL, Vector3(0.21 * side, -0.09, 0.0), 0.045, 0.28, {}, Vector3(0.0, 0.0, 40.0 * side))
		capsule(self, STEEL, Vector3(0.24 * side, -0.3, 0.0), 0.04, 0.24, {}, Vector3(0.0, 0.0, -32.0 * side))
	capsule(self, STEEL, Vector3(0.0, -0.2, -0.19), 0.04, 0.34, {}, Vector3(32.0, 0.0, 0.0))
	ball(self, GOLD, Vector3(0.0, -0.35, 0.0), Vector3.ONE * 0.3, {"glow": 0.3, "dots": 16.0, "stripe": ORANGE})


func m_stat_regen() -> void:
	var strip: Node3D = joint(self, Vector3.ZERO)
	strip.rotation.z = -0.72
	capsule(strip, TAN, Vector3.ZERO, 0.19, 1.0)
	box(strip, CLOTH, Vector3(0.0, 0.0, 0.17), Vector3(0.32, 0.34, 0.07))
	for end: float in [-1.0, 1.0]:
		for i: int in 3:
			ball(strip, TAN.darkened(0.35), Vector3(-0.07 + i * 0.07, 0.3 * end + 0.03 * (i % 2), 0.185), Vector3.ONE * 0.04, {}, 0)
	cross(Vector3(0.4, 0.32, 0.12), GREEN, 0.24)
	cross(Vector3(-0.4, -0.32, 0.12), GREEN, 0.19)


func m_stat_speed() -> void:
	boot(Vector3(0.07, 0.0, 0.0), CYAN, CLOTH, 0.9)
	for i: int in 3:
		var wing: PrismMesh = PrismMesh.new()
		wing.size = Vector3(0.15, 0.36 - i * 0.07, 0.08)
		part(self, wing, paint(CLOTH), Vector3(-0.38 - i * 0.04, 0.24 - i * 0.14, 0.0), Vector3.ONE, Vector3(0.0, 0.0, 70.0 + i * 16.0))


func m_perk_double_shot() -> void:
	for side: float in [-1.0, 1.0]:
		tube(self, GOLD, Vector3(0.23 * side, -0.14, 0.0), 0.16, 0.16, 0.5)
		tube(self, ORANGE, Vector3(0.23 * side, -0.34, 0.0), 0.172, 0.172, 0.09)
		tube(self, STEEL, Vector3(0.23 * side, 0.28, 0.0), 0.0, 0.158, 0.36)
		box(self, CLOTH, Vector3(0.23 * side - 0.07, -0.08, 0.155), Vector3(0.025, 0.26, 0.012), Vector3.ZERO, {"glow": 0.8}, 0)


func m_perk_loot_goblin() -> void:
	ball(self, GREEN_DARK, Vector3(0.0, -0.1, 0.0), Vector3(0.7, 0.62, 0.58), {"dots": 12.0, "stripe": GREEN})
	peepers(Vector3(0.0, -0.03, 0.27), 0.14, 0.18)
	box(self, DARK, Vector3(0.0, -0.25, 0.27), Vector3(0.32, 0.07, 0.04), Vector3.ZERO, {}, 0)
	for i: int in 3:
		box(self, CLOTH, Vector3(-0.08 + i * 0.08, -0.24, 0.29), Vector3(0.05, 0.055, 0.015), Vector3.ZERO, {}, 0)
	tube(self, GREEN_DARK.darkened(0.2), Vector3(0.0, 0.31, 0.0), 0.15, 0.26, 0.26)
	tube(self, RED, Vector3(0.0, 0.22, 0.0), 0.262, 0.272, 0.08)
	for at: Vector3 in [Vector3(-0.47, 0.27, 0.0), Vector3(0.43, 0.34, 0.1), Vector3(0.52, 0.13, 0.0)]:
		tube(self, GOLD, at, 0.1, 0.1, 0.05, {"glow": 0.6}, Vector3(70.0, 0.0, 20.0))


func m_perk_regen() -> void:
	heart(Vector3(0.0, 0.07, 0.0), PINK, 0.95, {"glow": 0.15})
	cross(Vector3(0.0, 0.1, 0.22), GREEN, 0.36)
	for i: int in 3:
		capsule(self, GREEN, Vector3(-0.18 + i * 0.18, -0.46, 0.03), 0.045, 0.2, {"glow": 0.6})


func m_perk_speed() -> void:
	boot(Vector3(0.1, 0.0, 0.0), RED, CLOTH, 0.9)
	for entry: Array in [[Vector3(-0.38, -0.2, 0.0), 0.26], [Vector3(-0.48, -0.02, 0.05), 0.2], [Vector3(-0.54, -0.28, -0.05), 0.15]]:
		flame(entry[0], GREEN, entry[1])


func m_shoes_clerk() -> void:
	_pair(DARK, STEEL)


func m_shoes_hobo() -> void:
	_pair(BROWN, CLOTH)


func m_shoes_squid() -> void:
	_pair(DARK, CLOTH)


func m_shoes_janitor() -> void:
	_pair(DARK, BROWN)


func m_shoes_uncle_vitya() -> void:
	_pair(BROWN.lightened(0.2), BROWN)


func m_shoes_blogger() -> void:
	_pair(CLOTH, PINK)


func m_shoes_granny() -> void:
	_pair(IRON.lightened(0.2), PINK)


func m_shoes_courier() -> void:
	_pair(CLOTH, GREEN)


func m_shoes_pigeon() -> void:
	_pair(PINK, GOLD)


func m_shoes_punk() -> void:
	_pair(DARK, RED)


func m_shoes_shawarma() -> void:
	_pair(BROWN.darkened(0.3), CREAM)


func m_shoes_guard() -> void:
	_pair(DARK, GOLD)


func m_shoes_student() -> void:
	_pair(RED, CLOTH)


func m_shoes_plumber() -> void:
	_pair(BROWN.darkened(0.35), ORANGE)


func m_shoes_dacha() -> void:
	_pair(BROWN, GREEN)


func m_shoes_skater() -> void:
	_pair(CLOTH, RED)


func m_shoes_gopnik_jock() -> void:
	_pair(DARK, CYAN)


func m_shoes_cat() -> void:
	_pair(BROWN, TAN)


func m_shoes_slime() -> void:
	_pair(BROWN, GREEN)


func _pair(color: Color, trim: Color) -> void:
	var back: Node3D = boot(Vector3(-0.12, 0.13, -0.24), color, trim, 0.72)
	back.rotation.y = 0.18
	boot(Vector3(0.12, -0.12, 0.24), color, trim, 0.72)
