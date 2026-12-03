extends "res://scripts/actors3d/prop.gd"

const RED: Color = Color(1.0, 0.04, 0.14)
const ORANGE: Color = Color(1.0, 0.48, 0.02)
const YELLOW: Color = Color(1.0, 0.92, 0.05)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const GREEN: Color = Color(0.25, 0.98, 0.08)
const LIME: Color = Color(0.62, 0.9, 0.45)
const GREEN_DARK: Color = Color(0.2, 0.55, 0.12)
const CYAN: Color = Color(0.05, 0.9, 0.98)
const ICE: Color = Color(0.7, 0.9, 1.0)
const BLUE: Color = Color(0.13, 0.18, 0.92)
const PINK: Color = Color(1.0, 0.08, 0.84)
const PURPLE: Color = Color(0.55, 0.15, 0.8)
const STEEL: Color = Color(0.6, 0.63, 0.73)
const IRON: Color = Color(0.28, 0.29, 0.37)
const WOOD: Color = Color(0.72, 0.42, 0.16)
const SACK: Color = Color(0.78, 0.55, 0.28)
const CREAM: Color = Color(0.96, 0.9, 0.7)
const CLOTH: Color = Color(0.92, 0.92, 0.9)
const BROWN: Color = Color(0.45, 0.24, 0.07)
const DARK: Color = Color(0.11, 0.09, 0.15)
const FLESH: Color = Color(0.96, 0.68, 0.52)


func m_mod_acid_rain() -> void:
	cloud(Vector3(0.0, 0.24, 0.0), STEEL, 0.95)
	peepers(Vector3(0.0, 0.24, 0.29), 0.13, 0.14)
	for i: int in 4:
		capsule(self, GREEN, Vector3(-0.3 + i * 0.2, -0.13 - 0.1 * (i % 2), 0.0), 0.045, 0.18, {"glow": 0.7})
	ball(self, GREEN, Vector3(0.0, -0.45, 0.0), Vector3(0.82, 0.12, 0.5), {"glow": 0.5})


func m_mod_airdrop() -> void:
	box(self, BROWN, Vector3(0.0, -0.27, 0.0), Vector3(0.46, 0.38, 0.4))
	cross(Vector3(0.0, -0.27, 0.21), RED, 0.24)
	ball(self, CLOTH, Vector3(0.0, 0.27, 0.0), Vector3(0.9, 0.46, 0.7), {"stripes": 8.0, "stripe": CREAM})
	for side: float in [-1.0, 1.0]:
		capsule(self, STEEL, Vector3(0.26 * side, 0.05, 0.0), 0.012, 0.38, {}, Vector3(0.0, 0.0, 28.0 * side))


func m_mod_crooked() -> void:
	box(self, STEEL, Vector3(-0.17, 0.12, 0.0), Vector3(0.5, 0.21, 0.19), Vector3(0.0, 0.0, 6.0))
	box(self, STEEL, Vector3(0.03, 0.2, 0.0), Vector3(0.18, 0.28, 0.2), Vector3(0.0, 0.0, 14.0))
	box(self, WOOD, Vector3(-0.31, -0.21, 0.0), Vector3(0.19, 0.46, 0.18), Vector3(0.0, 0.0, 6.0))
	for at: Vector3 in [Vector3(0.24, 0.42, 0.0), Vector3(0.42, 0.14, 0.1), Vector3(0.3, -0.16, -0.1), Vector3(0.5, -0.38, 0.0)]:
		ball(self, YELLOW, at, Vector3.ONE * 0.12, {"glow": 0.7})


func m_mod_darkness() -> void:
	box(self, DARK, Vector3(0.0, 0.0, -0.16), Vector3(0.92, 0.92, 0.1))
	ball(self, CREAM.darkened(0.3), Vector3(0.0, 0.1, 0.0), Vector3(0.44, 0.5, 0.4))
	tube(self, STEEL, Vector3(0.0, -0.23, 0.0), 0.13, 0.11, 0.2, {"stripes": 3.0, "stripe": IRON})
	box(self, DARK, Vector3(0.02, 0.12, 0.2), Vector3(0.035, 0.34, 0.02), Vector3(0.0, 0.0, 26.0), {}, 0)
	for at: Vector3 in [Vector3(0.31, 0.3, -0.06), Vector3(-0.31, -0.27, -0.06), Vector3(0.3, -0.24, -0.06)]:
		peepers(at, 0.05, 0.075)


func m_mod_disco() -> void:
	ball(self, CLOTH, Vector3(0.0, 0.07, 0.0), Vector3.ONE * 0.66, {"dots": 15.0, "stripe": CYAN})
	for i: int in 3:
		ring(self, paint(STEEL, {}, 0), Vector3(0.0, 0.07, 0.0), 0.325, 0.337, Vector3(0.0 if i == 0 else 90.0, 0.0, i * 60.0))
	capsule(self, IRON, Vector3(0.0, 0.47, 0.0), 0.025, 0.18)
	capsule(self, PINK, Vector3(-0.34, -0.33, 0.0), 0.022, 0.36, {"glow": 0.9}, Vector3(0.0, 0.0, -50.0))
	capsule(self, YELLOW, Vector3(0.0, -0.41, 0.0), 0.022, 0.3, {"glow": 0.9})
	capsule(self, GREEN, Vector3(0.34, -0.33, 0.0), 0.022, 0.36, {"glow": 0.9}, Vector3(0.0, 0.0, 50.0))


func m_mod_dwarfs() -> void:
	var colors: Array[Color] = [RED, PINK, ORANGE, GREEN, CYAN, RED, YELLOW]
	var spots: Array[Vector3] = [Vector3(-0.26, 0.34, 0.0), Vector3(0.12, 0.36, -0.1), Vector3(-0.1, 0.05, 0.1), Vector3(0.28, 0.1, 0.0), Vector3(-0.36, -0.27, 0.0), Vector3(0.02, -0.3, 0.1), Vector3(0.36, -0.26, -0.05)]
	for i: int in spots.size():
		ball(self, colors[i], spots[i], Vector3.ONE * 0.24)
		peepers(spots[i] + Vector3(0.0, 0.02, 0.11), 0.045, 0.065)


func m_mod_explosive() -> void:
	ball(self, DARK.lightened(0.12), Vector3(-0.04, -0.08, 0.0), Vector3.ONE * 0.72)
	peepers(Vector3(-0.04, -0.03, 0.33), 0.12, 0.15)
	box(self, ORANGE, Vector3(-0.04, -0.24, 0.32), Vector3(0.24, 0.07, 0.04), Vector3.ZERO, {}, 0)
	tube(self, STEEL, Vector3(0.19, 0.25, 0.0), 0.11, 0.11, 0.12, {}, Vector3(0.0, 0.0, -36.0))
	capsule(self, BROWN, Vector3(0.29, 0.39, 0.0), 0.022, 0.2, {}, Vector3(0.0, 0.0, -36.0))
	flame(Vector3(0.37, 0.49, 0.0), YELLOW, 0.18)


func m_mod_fast_forward() -> void:
	for i: int in 2:
		var arrow: PrismMesh = PrismMesh.new()
		arrow.size = Vector3(0.66, 0.34, 0.24)
		part(self, arrow, paint(YELLOW, {"glow": 0.4}), Vector3(-0.31 + i * 0.37, 0.0, 0.0), Vector3.ONE, Vector3(0.0, 0.0, -90.0))
	box(self, YELLOW, Vector3(0.45, 0.0, 0.0), Vector3(0.13, 0.66, 0.24), Vector3.ZERO, {"glow": 0.4})


func m_mod_few_fat() -> void:
	ball(self, PINK, Vector3(0.0, -0.02, 0.0), Vector3(0.9, 0.8, 0.72), {"dots": 10.0, "stripe": PINK.darkened(0.25)})
	ball(self, PINK, Vector3(0.0, -0.33, 0.0), Vector3(1.0, 0.3, 0.76))
	peepers(Vector3(0.0, 0.14, 0.34), 0.12, 0.13)
	ball(self, DARK, Vector3(0.0, -0.1, 0.36), Vector3(0.22, 0.17, 0.05), {}, 0)


func m_mod_garbage_truck() -> void:
	box(self, GREEN, Vector3(0.0, 0.03, 0.0), Vector3(0.78, 0.66, 0.5), Vector3.ZERO, {"dots": 12.0, "stripe": GREEN_DARK})
	box(self, CYAN, Vector3(0.0, 0.17, 0.26), Vector3(0.6, 0.23, 0.02), Vector3.ZERO, {"glow": 0.4}, 1)
	peepers(Vector3(0.0, 0.17, 0.28), 0.13, 0.13)
	box(self, DARK, Vector3(0.0, -0.14, 0.26), Vector3(0.56, 0.17, 0.03), Vector3.ZERO, {}, 0)
	for i: int in 6:
		box(self, CLOTH, Vector3(-0.2 + i * 0.08, -0.09, 0.285), Vector3(0.045, 0.065, 0.015), Vector3.ZERO, {}, 0)
	for side: float in [-1.0, 1.0]:
		tube(self, DARK, Vector3(0.29 * side, -0.36, 0.14), 0.13, 0.13, 0.14, {}, Vector3(0.0, 0.0, 90.0))
	ball(self, BROWN, Vector3(0.2, 0.42, 0.0), Vector3(0.28, 0.2, 0.24))


func m_mod_giants() -> void:
	ball(self, RED, Vector3(0.08, 0.07, 0.0), Vector3(0.84, 0.8, 0.7), {"dots": 11.0, "stripe": RED.darkened(0.35)})
	peepers(Vector3(0.08, 0.19, 0.33), 0.14, 0.16)
	box(self, DARK, Vector3(0.08, -0.08, 0.35), Vector3(0.42, 0.14, 0.04), Vector3.ZERO, {}, 0)
	for i: int in 5:
		box(self, CLOTH, Vector3(-0.08 + i * 0.08, -0.04, 0.38), Vector3(0.045, 0.05, 0.015), Vector3.ZERO, {}, 0)
	ball(self, FLESH, Vector3(-0.43, -0.29, 0.32), Vector3.ONE * 0.14)
	box(self, BLUE, Vector3(-0.43, -0.45, 0.32), Vector3(0.13, 0.19, 0.11))


func m_mod_hangover() -> void:
	ball(self, LIME, Vector3(-0.1, 0.02, 0.0), Vector3(0.68, 0.72, 0.6), {"dots": 11.0, "stripe": GREEN_DARK})
	peepers(Vector3(-0.1, 0.1, 0.28), 0.12, 0.15)
	box(self, DARK, Vector3(-0.12, -0.17, 0.29), Vector3(0.27, 0.045, 0.03), Vector3(0.0, 0.0, -9.0), {}, 0)
	flask(Vector3(0.36, -0.16, 0.14), GREEN, CLOTH, 0.62)
	for i: int in 3:
		cross(Vector3(-0.42 + i * 0.13, 0.42 + 0.06 * (i % 2), 0.0), PINK, 0.1)


func m_mod_ice() -> void:
	ball(self, ICE, Vector3(0.0, -0.27, 0.0), Vector3(0.96, 0.26, 0.66), {"glow": 0.25})
	ball(self, CLOTH, Vector3(-0.16, -0.17, 0.2), Vector3(0.28, 0.07, 0.15), {"glow": 0.9}, 0)
	var shoe: Node3D = boot(Vector3(0.06, 0.19, 0.0), BROWN, CREAM, 0.62)
	shoe.rotation.z = 0.5
	for at: Vector3 in [Vector3(-0.4, 0.2, 0.0), Vector3(-0.32, 0.36, 0.0)]:
		flame(at, CLOTH, 0.08)


func m_mod_lottery() -> void:
	box(self, CREAM, Vector3(0.0, 0.12, 0.0), Vector3(0.94, 0.52, 0.16))
	box(self, RED, Vector3(0.0, 0.35, 0.09), Vector3(0.94, 0.07, 0.02), Vector3.ZERO, {}, 0)
	for i: int in 3:
		var x: float = -0.28 + i * 0.28
		box(self, RED, Vector3(x, 0.23, 0.1), Vector3(0.17, 0.06, 0.03), Vector3.ZERO, {"glow": 0.4}, 0)
		box(self, RED, Vector3(x + 0.02, 0.09, 0.1), Vector3(0.06, 0.28, 0.03), Vector3(0.0, 0.0, -24.0), {"glow": 0.4}, 0)
		ball(self, YELLOW if i != 1 else BROWN, Vector3(x, -0.32, 0.05), Vector3.ONE * 0.22, {"glow": 0.4})


func m_mod_magnet() -> void:
	for i: int in 7:
		var angle: float = PI + PI * i / 6.0
		box(self, RED, Vector3(-0.14 + cos(angle) * 0.25, -0.12 + sin(angle) * 0.25, 0.0), Vector3(0.21, 0.19, 0.2), Vector3(0.0, 0.0, rad_to_deg(angle)))
	for side: float in [-1.0, 1.0]:
		box(self, RED, Vector3(-0.14 + 0.25 * side, 0.09, 0.0), Vector3(0.21, 0.4, 0.2))
		box(self, CLOTH, Vector3(-0.14 + 0.25 * side, 0.36, 0.0), Vector3(0.22, 0.18, 0.21))
	for at: Vector3 in [Vector3(0.4, 0.36, 0.0), Vector3(0.44, 0.08, 0.1), Vector3(0.38, -0.22, 0.0)]:
		ball(self, BROWN, at, Vector3(0.2, 0.15, 0.18))
		box(self, CYAN, at + Vector3(0.15, 0.02, 0.0), Vector3(0.1, 0.025, 0.025), Vector3.ZERO, {"glow": 0.8}, 0)


func m_mod_manholes() -> void:
	ball(self, DARK, Vector3(0.0, -0.18, 0.0), Vector3(0.92, 0.5, 0.74))
	peepers(Vector3(0.0, -0.1, 0.34), 0.13, 0.15)
	for side: float in [-1.0, 1.0]:
		capsule(self, LIME, Vector3(0.28 * side, 0.18, 0.05), 0.06, 0.42, {}, Vector3(0.0, 0.0, -10.0 * side))
		ball(self, LIME, Vector3(0.31 * side, 0.4, 0.05), Vector3(0.17, 0.13, 0.12))
	tube(self, STEEL, Vector3(0.42, 0.44, -0.1), 0.27, 0.27, 0.08, {"dots": 12.0, "stripe": IRON}, Vector3(64.0, 0.0, -22.0))


func m_mod_payday() -> void:
	ball(self, SACK, Vector3(0.0, -0.12, 0.0), Vector3(0.74, 0.68, 0.58), {"dots": 14.0, "stripe": BROWN})
	tube(self, SACK, Vector3(0.0, 0.3, 0.0), 0.2, 0.13, 0.22)
	tube(self, RED, Vector3(0.0, 0.2, 0.0), 0.16, 0.16, 0.08)
	box(self, YELLOW, Vector3(0.0, -0.13, 0.29), Vector3(0.1, 0.4, 0.04), Vector3.ZERO, {"glow": 0.7}, 1)
	for i: int in 3:
		box(self, YELLOW, Vector3(0.0, 0.0 - i * 0.13, 0.3), Vector3(0.24, 0.06, 0.03), Vector3.ZERO, {"glow": 0.7}, 0)
	for at: Vector3 in [Vector3(-0.44, 0.3, 0.0), Vector3(0.45, -0.3, 0.1)]:
		peepers(at, 0.06, 0.08)


func m_mod_pigeon_raid() -> void:
	ball(self, STEEL, Vector3(-0.04, 0.2, 0.0), Vector3(0.62, 0.4, 0.42))
	ball(self, PURPLE, Vector3(0.28, 0.34, 0.07), Vector3(0.32, 0.3, 0.3))
	ball(self, RED, Vector3(0.38, 0.37, 0.2), Vector3.ONE * 0.1, {"glow": 0.8}, 1)
	tube(self, ORANGE, Vector3(0.48, 0.3, 0.1), 0.0, 0.065, 0.15, {}, Vector3(0.0, 0.0, -100.0))
	for side: float in [-1.0, 1.0]:
		ball(self, CLOTH, Vector3(-0.2, 0.34, 0.25 * side), Vector3(0.5, 0.13, 0.28))
	for i: int in 3:
		ball(self, BROWN, Vector3(-0.04 + sin(i * 2.4) * 0.06, -0.13 - i * 0.16, 0.0), Vector3.ONE * (0.2 + i * 0.05))


func m_mod_poop_death() -> void:
	ball(self, CLOTH, Vector3(0.0, 0.19, 0.0), Vector3(0.54, 0.5, 0.46))
	box(self, CLOTH, Vector3(0.0, -0.06, 0.04), Vector3(0.3, 0.2, 0.3))
	for side: float in [-1.0, 1.0]:
		ball(self, DARK, Vector3(0.11 * side, 0.18, 0.21), Vector3(0.15, 0.18, 0.07), {}, 0)
		box(self, DARK, Vector3(0.06 * side, -0.07, 0.2), Vector3(0.03, 0.13, 0.015), Vector3.ZERO, {}, 0)
	ball(self, BROWN, Vector3(0.0, -0.31, 0.0), Vector3(0.98, 0.3, 0.7))
	ball(self, GREEN, Vector3(0.4, -0.14, 0.22), Vector3.ONE * 0.08, {"glow": 0.8}, 1)


func m_mod_roach_exodus() -> void:
	for i: int in 3:
		var at: Vector3 = Vector3(-0.3 + i * 0.3, 0.26 - i * 0.26, 0.0)
		ball(self, BROWN, at, Vector3(0.34, 0.24, 0.27))
		ball(self, RED, at + Vector3(0.0, 0.18, 0.04), Vector3(0.2, 0.16, 0.18))
		for side: float in [-1.0, 1.0]:
			capsule(self, DARK, at + Vector3(0.18 * side, -0.07, 0.07), 0.022, 0.2, {}, Vector3(0.0, 0.0, 62.0 * side))
			capsule(self, DARK, at + Vector3(0.08 * side, 0.31, 0.04), 0.012, 0.15, {}, Vector3(0.0, 0.0, -34.0 * side))


func m_mod_sewer_flood() -> void:
	ball(self, GREEN_DARK, Vector3(0.0, -0.25, 0.0), Vector3(0.98, 0.38, 0.72), {"dots": 11.0, "stripe": BROWN})
	tube(self, IRON, Vector3(0.0, -0.05, 0.0), 0.31, 0.35, 0.1)
	capsule(self, LIME, Vector3(0.0, 0.2, 0.0), 0.2, 0.54)
	for i: int in 3:
		box(self, DARK, Vector3(-0.09 + i * 0.09, 0.28, 0.19), Vector3(0.045, 0.17, 0.02), Vector3.ZERO, {}, 0)
	ball(self, BROWN, Vector3(0.3, -0.32, 0.31), Vector3.ONE * 0.12)


func m_mod_slipper_storm() -> void:
	var colors: Array[Color] = [PINK, BLUE, RED]
	for i: int in 3:
		var at: Vector3 = Vector3(-0.16 + (i % 2) * 0.32, 0.3 - i * 0.3, 0.0)
		var shoe: Node3D = joint(self, at)
		shoe.rotation = Vector3(0.3, 0.0, 0.18 - i * 0.16)
		ball(shoe, colors[i], Vector3.ZERO, Vector3(0.58, 0.14, 0.28))
		ball(shoe, colors[i].lightened(0.2), Vector3(0.1, 0.08, 0.0), Vector3(0.28, 0.17, 0.27))
		box(shoe, CLOTH, Vector3(0.1, 0.16, 0.0), Vector3(0.08, 0.025, 0.24), Vector3.ZERO, {}, 0)
		box(self, STEEL, at + Vector3(-0.42, 0.02, 0.0), Vector3(0.18, 0.025, 0.025), Vector3.ZERO, {"glow": 0.7}, 0)


func m_mod_slowmo() -> void:
	ball(self, LIME, Vector3(-0.05, -0.33, 0.0), Vector3(0.96, 0.22, 0.34))
	capsule(self, LIME, Vector3(-0.45, -0.18, 0.0), 0.08, 0.34, {}, Vector3(0.0, 0.0, 14.0))
	peepers(Vector3(-0.49, 0.04, 0.07), 0.06, 0.09)
	tube(self, ORANGE, Vector3(0.12, 0.11, 0.0), 0.38, 0.38, 0.28, {}, Vector3(90.0, 0.0, 0.0))
	tube(self, CLOTH, Vector3(0.12, 0.11, 0.14), 0.28, 0.28, 0.03, {}, Vector3(90.0, 0.0, 0.0))
	box(self, DARK, Vector3(0.12, 0.2, 0.17), Vector3(0.04, 0.2, 0.012), Vector3.ZERO, {}, 0)
	box(self, DARK, Vector3(0.2, 0.11, 0.17), Vector3(0.17, 0.04, 0.012), Vector3.ZERO, {}, 0)


func m_mod_smoke_break() -> void:
	tube(self, CLOTH, Vector3(-0.1, -0.35, 0.0), 0.085, 0.085, 0.76, {}, Vector3(0.0, 0.0, 90.0))
	tube(self, ORANGE, Vector3(0.34, -0.35, 0.0), 0.09, 0.09, 0.15, {"glow": 0.8}, Vector3(0.0, 0.0, 90.0))
	for entry: Array in [[Vector3(0.3, -0.12, 0.0), 0.2], [Vector3(0.17, 0.06, 0.04), 0.27], [Vector3(0.25, 0.27, 0.0), 0.32], [Vector3(0.05, 0.4, -0.04), 0.27]]:
		ball(self, STEEL.lightened(0.2), entry[0], Vector3.ONE * entry[1])


func m_mod_thunder() -> void:
	cloud(Vector3(0.0, 0.3, 0.0), STEEL.darkened(0.2), 0.92)
	zigzag(Vector3(-0.1, -0.14, 0.05), YELLOW, 0.9)
	box(self, GREEN, Vector3(0.3, -0.33, 0.0), Vector3(0.3, 0.28, 0.24), Vector3.ZERO, {"dots": 14.0, "stripe": GREEN_DARK})
	for side: float in [-1.0, 1.0]:
		tube(self, CLOTH, Vector3(0.3 + 0.08 * side, -0.15, 0.0), 0.025, 0.025, 0.09)


func m_mod_wind() -> void:
	ball(self, CLOTH, Vector3(0.19, 0.0, 0.0), Vector3(0.58, 0.64, 0.5), {"dots": 13.0, "stripe": STEEL})
	peepers(Vector3(0.19, 0.08, 0.22), 0.1, 0.11)
	ball(self, DARK, Vector3(-0.09, -0.12, 0.1), Vector3(0.12, 0.13, 0.12), {}, 0)
	for i: int in 3:
		capsule(self, CLOTH, Vector3(-0.35 - 0.06 * (i % 2), 0.25 - i * 0.25, 0.0), 0.03, 0.4, {"glow": 0.6}, Vector3(0.0, 0.0, 90.0))


func m_mod_zombies() -> void:
	box(self, BROWN, Vector3(0.0, -0.39, 0.0), Vector3(0.96, 0.2, 0.6), Vector3.ZERO, {"dots": 13.0, "stripe": BROWN.darkened(0.4)})
	capsule(self, LIME, Vector3(0.0, -0.08, 0.0), 0.13, 0.56)
	tube(self, PURPLE, Vector3(0.0, -0.14, 0.0), 0.15, 0.15, 0.14)
	ball(self, LIME, Vector3(0.0, 0.2, 0.0), Vector3(0.34, 0.24, 0.2))
	for i: int in 4:
		capsule(self, LIME, Vector3(-0.135 + i * 0.09, 0.39 - absf(i - 1.5) * 0.02, 0.0), 0.04, 0.26, {}, Vector3(0.0, 0.0, (1.5 - i) * 8.0))
	capsule(self, LIME, Vector3(0.21, 0.2, 0.0), 0.04, 0.18, {}, Vector3(0.0, 0.0, -54.0))
