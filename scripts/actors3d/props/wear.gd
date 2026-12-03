extends "res://scripts/actors3d/prop.gd"

const RUSTY: Color = Color(0.68, 0.28, 0.08)
const STAIN: Color = Color(0.3, 0.14, 0.05)
const STEEL: Color = Color(0.6, 0.63, 0.72)
const FOIL: Color = Color(0.82, 0.86, 0.95)
const GOLD: Color = Color(1.0, 0.8, 0.08)
const FUR: Color = Color(0.46, 0.25, 0.09)
const FUR_LIGHT: Color = Color(0.75, 0.46, 0.2)
const YELLOW: Color = Color(1.0, 0.9, 0.04)
const ORANGE: Color = Color(1.0, 0.48, 0.02)
const RED: Color = Color(1.0, 0.04, 0.14)
const CYAN: Color = Color(0.05, 0.9, 0.98)
const PINK: Color = Color(1.0, 0.08, 0.84)
const PURPLE: Color = Color(0.6, 0.12, 0.9)
const PAPER: Color = Color(0.94, 0.92, 0.84)
const ROCK: Color = Color(0.55, 0.56, 0.62)
const ICE: Color = Color(0.75, 0.93, 1.0)
const LENS: Color = Color(0.25, 0.13, 0.06)
const FISH: Color = Color(0.82, 0.66, 0.35)


func m_pot() -> void:
	tube(self, RUSTY, Vector3(0.0, 0.24, 0.0), 0.46, 0.48, 0.46)
	tube(self, STEEL, Vector3(0.0, 0.49, 0.0), 0.5, 0.5, 0.07)
	tube(self, RUSTY.darkened(0.25), Vector3(0.0, 0.02, 0.0), 0.52, 0.52, 0.07)
	capsule(self, STEEL.darkened(0.3), Vector3(0.68, 0.3, 0.0), 0.055, 0.46, {}, Vector3(0.0, 0.0, 78.0))
	ball(self, STAIN, Vector3(0.14, 0.22, 0.43), Vector3(0.28, 0.24, 0.1), {}, 0)


func m_foil_hat() -> void:
	tube(self, FOIL, Vector3(0.0, 0.42, 0.0), 0.02, 0.55, 0.84, {"stripes": 9.0, "stripe": FOIL.darkened(0.3)})
	tube(self, STEEL, Vector3(0.06, 0.94, 0.0), 0.018, 0.018, 0.24, {}, Vector3(0.0, 0.0, -28.0))
	ball(self, RED, Vector3(0.12, 1.07, 0.0), Vector3.ONE * 0.15, {"glow": 0.6})


func m_golden_toilet() -> void:
	tube(self, GOLD, Vector3(0.0, 0.12, 0.04), 0.4, 0.28, 0.26, {"glow": 0.15})
	ring(self, paint(GOLD, {"glow": 0.15}), Vector3(0.0, 0.28, 0.06), 0.28, 0.46)
	box(self, GOLD, Vector3(0.0, 0.52, -0.38), Vector3(0.7, 0.52, 0.24), Vector3.ZERO, {"glow": 0.15})
	ball(self, STAIN, Vector3(0.0, 0.28, 0.06), Vector3(0.56, 0.2, 0.56))
	ball(self, STAIN, Vector3(0.02, 0.42, 0.06), Vector3(0.24, 0.18, 0.24), {}, 1)
	box(self, WHITE, Vector3(-0.22, 0.7, -0.255), Vector3(0.13, 0.06, 0.02), Vector3.ZERO, {"glow": 0.8}, 0)


func m_ushanka() -> void:
	ball(self, FUR, Vector3(0.0, 0.2, 0.0), Vector3(1.04, 0.62, 0.98), {"dots": 16.0, "stripe": FUR.darkened(0.35)})
	box(self, FUR_LIGHT, Vector3(0.0, 0.22, 0.45), Vector3(0.68, 0.24, 0.12), Vector3(-10.0, 0.0, 0.0))
	for side: float in [-1.0, 1.0]:
		ball(self, FUR_LIGHT, Vector3(0.52 * side, -0.1, 0.0), Vector3(0.22, 0.56, 0.44), {"dots": 18.0, "stripe": FUR})
		tube(self, PAPER, Vector3(0.52 * side, -0.46, 0.0), 0.014, 0.014, 0.2)
	for angle: float in [0.0, 60.0, 120.0]:
		box(self, YELLOW, Vector3(0.0, 0.23, 0.52), Vector3(0.24, 0.055, 0.03), Vector3(-10.0, 0.0, angle + 30.0), {"glow": 0.4}, 0)


func m_helmet() -> void:
	ball(self, YELLOW, Vector3(0.0, 0.14, 0.0), Vector3(1.0, 0.76, 0.98))
	tube(self, ORANGE, Vector3(0.0, 0.06, 0.04), 0.57, 0.6, 0.08)
	box(self, ORANGE, Vector3(0.0, 0.5, 0.0), Vector3(0.15, 0.1, 0.82), Vector3.ZERO, {}, 1)
	ball(self, RED, Vector3(-0.28, 0.24, 0.39), Vector3(0.16, 0.18, 0.08), {}, 0)
	ball(self, RED, Vector3(0.3, 0.15, 0.4), Vector3(0.11, 0.1, 0.07), {}, 0)
	box(self, BLACK, Vector3(0.19, 0.38, 0.36), Vector3(0.025, 0.28, 0.02), Vector3(-30.0, 0.0, 32.0), {}, 0)


func m_crown() -> void:
	tube(self, STEEL, Vector3(0.0, 0.14, 0.0), 0.44, 0.42, 0.28)
	for i: int in 6:
		var angle: float = TAU * i / 6.0
		var at: Vector3 = Vector3(sin(angle) * 0.4, 0.43, cos(angle) * 0.4)
		tube(self, STEEL, at, 0.0, 0.12, 0.32)
		ball(self, RUSTY, at + Vector3(0.0, 0.19, 0.0), Vector3.ONE * 0.11)
	for i: int in 3:
		var angle: float = -0.8 + i * 0.8
		ball(self, [RED, YELLOW, CYAN][i], Vector3(sin(angle) * 0.44, 0.13, cos(angle) * 0.44), Vector3(0.16, 0.15, 0.08), {"glow": 0.5}, 1)


func m_combo_double_head() -> void:
	var left: Node3D = joint(self, Vector3(-0.2, 0.0, 0.0))
	left.scale = Vector3.ONE * 0.74
	left.rotation.z = 0.28
	tube(left, RUSTY, Vector3(0.0, 0.26, 0.0), 0.44, 0.46, 0.46)
	tube(left, STEEL, Vector3(0.0, 0.52, 0.0), 0.48, 0.48, 0.07)
	capsule(left, STEEL.darkened(0.3), Vector3(-0.64, 0.32, 0.0), 0.055, 0.42, {}, Vector3(0.0, 0.0, -78.0))
	ball(self, YELLOW, Vector3(0.28, 0.2, 0.06), Vector3(0.68, 0.58, 0.72))
	tube(self, ORANGE, Vector3(0.28, 0.1, 0.08), 0.39, 0.42, 0.07)
	box(self, ORANGE, Vector3(0.28, 0.47, 0.06), Vector3(0.11, 0.08, 0.56), Vector3.ZERO, {}, 1)


func m_combo_russian_winter() -> void:
	m_ushanka()
	ball(self, WHITE, Vector3(0.0, 0.52, 0.0), Vector3(0.72, 0.24, 0.68))
	for i: int in 5:
		tube(self, ICE, Vector3(-0.28 + i * 0.14, -0.04 - 0.03 * (i % 2), 0.5), 0.035, 0.0, 0.2 + 0.07 * (i % 2), {"glow": 0.4}, Vector3.ZERO, 1)


func m_cursed_rat_crown() -> void:
	tube(self, GOLD, Vector3(0.0, 0.12, 0.0), 0.45, 0.43, 0.24, {"glow": 0.2})
	ring(self, paint(PURPLE, {"glow": 0.9}, 0), Vector3(0.0, 0.01, 0.0), 0.44, 0.5)
	for i: int in 5:
		var angle: float = TAU * i / 5.0
		var out: Vector3 = Vector3(sin(angle), 0.0, cos(angle))
		tube(self, GOLD, out * 0.4 + Vector3(0.0, 0.42, 0.0), 0.0, 0.12, 0.4, {"glow": 0.2})
		var skull: Node3D = joint(self, out * 0.46 + Vector3(0.0, 0.12, 0.0))
		skull.rotation.y = angle
		ball(skull, PAPER, Vector3.ZERO, Vector3(0.2, 0.18, 0.12), {}, 1)
		for side: float in [-1.0, 1.0]:
			ball(skull, BLACK, Vector3(0.045 * side, 0.015, 0.06), Vector3.ONE * 0.05, {}, 0)
		capsule(skull, PINK, Vector3(0.03, -0.19, 0.01), 0.022, 0.2, {}, Vector3(0.0, 0.0, 22.0))


func m_trophy_hat_0() -> void:
	var cone: PrismMesh = PrismMesh.new()
	cone.size = Vector3(1.1, 0.55, 0.6)
	part(self, cone, paint(PAPER), Vector3(0.0, 0.28, 0.0))
	for i: int in 3:
		box(self, STEEL, Vector3(-0.2 + i * 0.2, 0.15, 0.27), Vector3(0.12, 0.04, 0.02), Vector3(-12.0, 0.0, 0.0), {}, 0)


func m_trophy_hat_1() -> void:
	ball(self, RUSTY.lightened(0.15), Vector3(0.0, 0.16, 0.0), Vector3(1.05, 0.42, 0.9))
	box(self, YELLOW, Vector3(0.0, 0.37, 0.0), Vector3(0.7, 0.05, 0.12), Vector3.ZERO, {}, 1)
	for i: int in 3:
		box(self, YELLOW, Vector3(-0.22 + i * 0.22, 0.37, 0.0), Vector3(0.07, 0.07, 0.38), Vector3.ZERO, {}, 1)


func m_trophy_hat_2() -> void:
	tube(self, RED, Vector3(0.0, 0.26, 0.0), 0.43, 0.46, 0.5)
	tube(self, STEEL, Vector3(0.0, 0.52, 0.0), 0.45, 0.45, 0.07)
	box(self, WHITE, Vector3(-0.2, 0.2, 0.42), Vector3(0.11, 0.11, 0.04), Vector3(0.0, -24.0, 0.0), {}, 0)


func m_trophy_hat_3() -> void:
	tube(self, FUR_LIGHT, Vector3(-0.04, 0.38, 0.0), 0.28, 0.32, 0.6)
	ball(self, FUR_LIGHT, Vector3(0.2, 0.13, 0.1), Vector3(0.9, 0.3, 0.62))
	tube(self, STAIN, Vector3(-0.04, 0.69, 0.0), 0.3, 0.3, 0.06)
	ball(self, CYAN, Vector3(0.6, 0.12, 0.2), Vector3.ONE * 0.12, {"glow": 0.4}, 1)


func m_trophy_hat_4() -> void:
	ball(self, PAPER, Vector3(0.0, 0.18, 0.0), Vector3(0.95, 0.46, 0.78), {"dots": 14.0, "stripe": STEEL})
	ball(self, PAPER, Vector3(0.48, 0.2, 0.1), Vector3(0.32, 0.28, 0.3))
	ball(self, BLACK, Vector3(0.6, 0.23, 0.2), Vector3.ONE * 0.07, {}, 0)


func m_trophy_hat_5() -> void:
	tube(self, WHITE, Vector3(0.0, 0.17, 0.0), 0.44, 0.42, 0.32, {"glow": 0.25})
	tube(self, GOLD, Vector3(0.0, 0.05, 0.0), 0.46, 0.46, 0.12, {"glow": 0.4})
	for i: int in 5:
		var angle: float = TAU * i / 5.0
		tube(self, GOLD, Vector3(sin(angle) * 0.38, 0.47, cos(angle) * 0.38), 0.0, 0.09, 0.28, {"glow": 0.4})
	box(self, CYAN, Vector3(0.0, 0.2, 0.44), Vector3(0.34, 0.07, 0.04), Vector3.ZERO, {"glow": 0.8}, 0)
	box(self, CYAN, Vector3(0.0, 0.2, 0.44), Vector3(0.07, 0.24, 0.04), Vector3.ZERO, {"glow": 0.8}, 0)


func m_cigarette() -> void:
	tube(self, PAPER, Vector3(0.12, 0.0, 0.2), 0.06, 0.06, 0.52, {}, Vector3(0.0, -34.0, 90.0))
	tube(self, FUR_LIGHT, Vector3(-0.07, 0.0, 0.07), 0.064, 0.064, 0.16, {}, Vector3(0.0, -34.0, 90.0), 1)
	ball(self, ORANGE, Vector3(0.34, 0.0, 0.35), Vector3.ONE * 0.13, {"glow": 1.0}, 1)
	ball(self, ROCK, Vector3(0.42, 0.14, 0.4), Vector3.ONE * 0.11, {}, 1)
	ball(self, ROCK.lightened(0.2), Vector3(0.47, 0.31, 0.42), Vector3.ONE * 0.15, {}, 1)


func m_dirty_glasses() -> void:
	for side: float in [-1.0, 1.0]:
		ring(self, paint(BLACK), Vector3(0.24 * side, 0.0, 0.0), 0.15, 0.22, Vector3(90.0, 0.0, 0.0))
		ball(self, CYAN if side < 0.0 else LENS, Vector3(0.24 * side, 0.0, 0.0), Vector3(0.32, 0.32, 0.05), {"glow": 0.3}, 0)
		capsule(self, BLACK, Vector3(0.45 * side, 0.03, -0.2), 0.03, 0.42, {}, Vector3(90.0, 0.0, 0.0))
	box(self, PAPER, Vector3.ZERO, Vector3(0.14, 0.07, 0.07), Vector3.ZERO, {}, 1)
	box(self, WHITE, Vector3(-0.28, 0.06, 0.04), Vector3(0.13, 0.025, 0.02), Vector3(0.0, 0.0, 42.0), {"glow": 0.9}, 0)


func m_gum() -> void:
	ball(self, PINK, Vector3(0.0, 0.0, 0.18), Vector3(0.46, 0.44, 0.4), {"glow": 0.2})
	ball(self, PINK, Vector3(0.17, 0.13, 0.12), Vector3(0.24, 0.22, 0.2), {"glow": 0.2})
	ball(self, WHITE, Vector3(-0.09, 0.1, 0.38), Vector3(0.1, 0.08, 0.04), {"glow": 0.9}, 0)


func m_binoculars() -> void:
	for side: float in [-1.0, 1.0]:
		tube(self, RUSTY, Vector3(0.23 * side, 0.0, 0.16), 0.19, 0.17, 0.46, {}, Vector3(90.0, 0.0, 0.0))
		ball(self, CYAN, Vector3(0.23 * side, 0.0, 0.4), Vector3(0.3, 0.3, 0.07), {"glow": 0.6}, 1)
		tube(self, YELLOW, Vector3(0.23 * side, 0.0, 0.04), 0.2, 0.2, 0.08, {}, Vector3(90.0, 0.0, 0.0), 1)
	box(self, STEEL, Vector3(0.0, 0.05, 0.14), Vector3(0.2, 0.09, 0.14))


func m_dried_fish() -> void:
	ball(self, FISH, Vector3(0.0, 0.0, 0.16), Vector3(0.66, 0.28, 0.18), {"stripes": 8.0, "stripe": FISH.darkened(0.3)})
	var fin: PrismMesh = PrismMesh.new()
	fin.size = Vector3(0.28, 0.26, 0.06)
	part(self, fin, paint(RUSTY), Vector3(0.44, 0.0, 0.14), Vector3.ONE, Vector3(0.0, 0.0, 90.0))
	ball(self, WHITE, Vector3(-0.18, 0.04, 0.24), Vector3.ONE * 0.12, {}, 1)
	ball(self, BLACK, Vector3(-0.18, 0.04, 0.3), Vector3.ONE * 0.055, {}, 0)
	for i: int in 3:
		tube(self, WHITE, Vector3(-0.28 + i * 0.05, -0.09, 0.22), 0.022, 0.0, 0.07, {}, Vector3.ZERO, 0)


func m_gold_tooth() -> void:
	box(self, GOLD, Vector3(0.0, 0.05, 0.12), Vector3(0.28, 0.24, 0.14), Vector3.ZERO, {"glow": 0.45})
	for side: float in [-1.0, 1.0]:
		tube(self, GOLD, Vector3(0.075 * side, -0.14, 0.12), 0.07, 0.015, 0.2, {"glow": 0.45}, Vector3(0.0, 0.0, 12.0 * side))
		ball(self, RED, Vector3(0.1 * side, -0.24, 0.12), Vector3.ONE * 0.07, {}, 1)
	box(self, WHITE, Vector3(-0.06, 0.11, 0.2), Vector3(0.09, 0.035, 0.015), Vector3(0.0, 0.0, 30.0), {"glow": 1.0}, 0)


func m_cursed_mirror() -> void:
	tube(self, PURPLE, Vector3(0.22, 0.04, 0.1), 0.3, 0.3, 0.06, {"glow": 0.6}, Vector3(90.0, 0.0, 0.0))
	tube(self, ICE, Vector3(0.22, 0.04, 0.14), 0.25, 0.25, 0.05, {"glow": 0.3}, Vector3(90.0, 0.0, 0.0), 1)
	for side: float in [-1.0, 1.0]:
		ball(self, PURPLE.darkened(0.6), Vector3(0.22 + 0.07 * side, 0.09, 0.17), Vector3(0.08, 0.1, 0.02), {}, 0)
	ball(self, PURPLE.darkened(0.6), Vector3(0.22, -0.07, 0.17), Vector3(0.1, 0.13, 0.02), {}, 0)
	box(self, WHITE, Vector3(0.3, 0.1, 0.18), Vector3(0.24, 0.018, 0.01), Vector3(0.0, 0.0, 38.0), {"glow": 0.8}, 0)


func m_combo_smoke() -> void:
	m_cigarette()
	ball(self, ROCK.lightened(0.35), Vector3(0.34, 0.5, 0.42), Vector3.ONE * 0.2, {}, 1)
	box(self, RED, Vector3(-0.34, -0.12, 0.14), Vector3(0.17, 0.3, 0.12))
	box(self, STEEL, Vector3(-0.34, 0.07, 0.14), Vector3(0.18, 0.09, 0.13))
	tube(self, ORANGE, Vector3(-0.34, 0.2, 0.14), 0.0, 0.065, 0.17, {"glow": 1.0}, Vector3.ZERO, 1)
