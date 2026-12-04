class_name RoomKit
extends "res://scripts/actors3d/rig.gd"

const PX: float = 0.02
const WOOD: Color = Color(0.55, 0.36, 0.18)
const WOOD_DARK: Color = Color(0.3, 0.18, 0.1)
const SHELL: Color = Color(0.62, 0.6, 0.55)
const DARK: Color = Color(0.09, 0.08, 0.11)
const METAL: Color = Color(0.7, 0.69, 0.66)
const YELLOW: Color = Color(0.96, 0.84, 0.22)
const CYAN: Color = Color(0.3, 0.78, 0.9)
const RED: Color = Color(0.82, 0.1, 0.12)
const GREEN: Color = Color(0.4, 1.0, 0.62)
const BONE: Color = Color(0.92, 0.88, 0.72)
const TAPE: Color = Color(0.33, 0.18, 0.09)
const GLASS: Color = Color(0.36, 0.55, 0.34)
const FLESH: Color = Color(0.82, 0.42, 0.48)
const CLOTH: Color = Color(0.55, 0.5, 0.42)
const STRIPE: Color = Color(0.32, 0.34, 0.5)
const BAG: Color = Color(0.13, 0.15, 0.14)
const PAPER: Color = Color(0.75, 0.7, 0.55)

var tone: Vector3 = Vector3.ONE
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _init() -> void:
	prepare()
	_rng.seed = 11


func paint(color: Color, extra: Dictionary = {}, outline: int = 2) -> ShaderMaterial:
	var own: Dictionary = extra.merged({"rim_scale": 0.0})
	return super(color, own if tone == Vector3.ONE else own.merged({"tone": tone}), outline)


func slab(px: float, py: float, wide: float, tall: float, color: Color, z: float = 0.0, deep: float = 18.0, turn: float = 0.0, extra: Dictionary = {}, outline: int = 2) -> MeshInstance3D:
	return box(self, color, spot(px, py, z), Vector3(wide, tall, deep) * PX, Vector3(0.0, 0.0, turn), extra, outline)


func blob(px: float, py: float, wide: float, tall: float, color: Color, z: float = 0.0, deep: float = 18.0, extra: Dictionary = {}, outline: int = 2) -> MeshInstance3D:
	return ball(self, color, spot(px, py, z), Vector3(wide, tall, deep) * PX, extra, outline)


func rod(px: float, py: float, top: float, bottom: float, tall: float, color: Color, z: float = 0.0, turn: Vector3 = Vector3.ZERO, extra: Dictionary = {}, outline: int = 2) -> MeshInstance3D:
	return tube(self, color, spot(px, py, z), top * PX, bottom * PX, tall * PX, extra, turn, outline)


func spot(px: float, py: float, z: float) -> Vector3:
	return Vector3(px, -py, z) * PX


func console(state: StringName, step: int) -> void:
	var chewing: bool = state == &"chew"
	var bob: float = (2.0 if step % 2 == 0 else -1.0) if chewing else 0.0
	slab(0.0, -30.0, 124.0, 60.0, WOOD, 0.0, 44.0)
	for index: int in 5:
		slab(-48.0 + index * 24.0, -30.0, 2.0, 56.0, WOOD_DARK, 23.0, 1.0, 0.0, {}, 0)
	slab(0.0, -57.0, 126.0, 6.0, WOOD_DARK, 2.0, 46.0)
	slab(-3.0, -90.0 + bob, 114.0, 58.0, SHELL, 2.0, 34.0, bob * 0.8)
	slab(34.0, -90.0 + bob, 6.0, 58.0, METAL, 19.0, 2.0, 0.0, {}, 0)
	rod(-44.0, -108.0 + bob, 6.5, 6.5, 4.0, DARK, 20.0, Vector3(90.0, 0.0, 0.0))
	slab(-20.0, -109.0 + bob, 20.0, 9.0, YELLOW, 20.0, 1.0, 0.0, {}, 0)
	slab(0.0, -109.0 + bob, 17.0, 9.0, CYAN, 20.0, 1.0, 0.0, {}, 0)
	rod(46.0, -104.0 + bob, 7.0, 7.5, 7.0, RED, 21.0, Vector3(90.0, 0.0, 0.0))
	for index: int in 4:
		slab(-46.0 + index * 6.0, -69.0 + bob, 3.0, 8.0, DARK, 20.0, 1.0, 0.0, {}, 0)
	var open: float = 15.0 if chewing else 11.0
	slab(-6.0, -78.0 + bob, 60.0, open, DARK, 20.0, 2.0)
	if state == &"loading":
		slab(-6.0, -80.0, 56.0, 6.0, GREEN if step % 2 == 0 else GREEN.darkened(0.4), 21.5, 2.0, 0.0, {"glow": 0.9}, 0)
	if chewing:
		for index: int in 8:
			var upper: bool = index % 2 == 0
			rod(-31.0 + index * 7.4, -82.5 + bob if upper else -73.5 + bob, 0.2 if not upper else 3.0, 3.0 if not upper else 0.2, 6.5, BONE, 23.0, Vector3.ZERO, {}, 1)
		var hang: float = 14.0 + step * 6.0
		slab(-20.0 + step % 3 * 2.0, -72.0 + hang * 0.5, 4.0, hang, TAPE, 25.0, 1.0, 5.0 - step * 2.0, {}, 1)
		slab(-17.0, -70.0 + hang, 7.0, 7.0, TAPE, 26.0, 1.0, 40.0, {}, 1)
	for index: int in 3:
		slab(58.0 + index * 3.0, -100.0 + index * 15.0, 2.0, 34.0, DARK, 6.0 - index * 5.0, 2.0, 22.0 - index * 24.0, {}, 0)


func crate() -> void:
	slab(0.0, -26.0, 90.0, 52.0, WOOD, 0.0, 46.0)
	for index: int in 3:
		slab(0.0, -10.0 - index * 17.0, 94.0, 5.0, WOOD_DARK, 24.0, 2.0, _rng.randf_range(-2.0, 2.0), {}, 1)
	for side: float in [-43.0, 43.0]:
		slab(side, -28.0, 7.0, 58.0, WOOD_DARK, 24.0, 4.0)
	var tints: Array[Color] = [RED, CYAN, YELLOW, DARK, FLESH, GREEN.darkened(0.5), SHELL]
	for index: int in 7:
		var tall: float = _rng.randf_range(28.0, 46.0)
		slab(-33.0 + index * 11.0, -50.0 - tall * 0.35, 9.0, tall, tints[index], _rng.randf_range(-8.0, 8.0), 28.0, _rng.randf_range(-13.0, 13.0))
		slab(-33.0 + index * 11.0, -54.0 - tall * 0.35, 6.0, 9.0, PAPER, 16.0, 1.0, 0.0, {}, 0)
	slab(4.0, -34.0, 40.0, 15.0, PAPER, 26.0, 1.0, -4.0, {}, 1)
	slab(0.0, -34.0, 22.0, 3.0, DARK, 27.0, 1.0, -4.0, {}, 0)


func junk() -> void:
	blob(-38.0, -17.0, 44.0, 38.0, BAG, -6.0, 36.0, {"grime": 0.6})
	blob(-36.0, -37.0, 11.0, 12.0, BAG, -4.0, 10.0)
	blob(28.0, -12.0, 52.0, 28.0, BAG.lightened(0.07), -10.0, 36.0)
	rod(-8.0, -22.0, 7.0, 8.0, 34.0, GLASS, 8.0, Vector3(0.0, 0.0, 6.0))
	rod(-10.0, -44.0, 2.5, 4.0, 11.0, GLASS, 8.0, Vector3(0.0, 0.0, 6.0))
	rod(10.0, -8.0, 7.0, 7.0, 24.0, RED, 14.0, Vector3(0.0, 0.0, 82.0))
	rod(10.0, -8.0, 7.4, 7.4, 9.0, PAPER, 14.0, Vector3(0.0, 0.0, 82.0), {}, 0)
	rod(46.0, -10.0, 8.0, 8.0, 20.0, METAL, 8.0, Vector3(0.0, 0.0, -8.0))
	slab(30.0, -5.0, 38.0, 8.0, PAPER, 18.0, 22.0, 7.0)
	for index: int in 3:
		slab(28.0, -3.0 - index * 2.6, 26.0, 1.0, DARK, 30.0, 1.0, 7.0, {}, 0)
	blob(-54.0, -5.0, 14.0, 9.0, FLESH, 16.0, 12.0)


func remote() -> void:
	slab(0.0, -9.0, 52.0, 15.0, DARK, 0.0, 22.0, 4.0)
	for index: int in 6:
		rod(-17.0 + index * 7.0, -10.0 + index * 0.45, 2.4, 2.4, 3.0, RED if index == 0 else SHELL, 12.0, Vector3(90.0, 0.0, 0.0), {}, 0)
	slab(18.0, -8.0, 7.0, 19.0, PAPER, 12.0, 1.0, 12.0, {}, 1)


func tape() -> void:
	slab(-12.0, -8.0, 34.0, 13.0, DARK, 0.0, 22.0, -5.0)
	slab(-12.0, -9.0, 24.0, 6.0, PAPER, 12.0, 1.0, -5.0, {}, 0)
	for index: int in 3:
		ring(self, paint(TAPE, {}, 1), spot(8.0 + index * 8.0, -4.0 - index % 2 * 3.0, 6.0 - index * 5.0), (5.0 + index) * PX, (6.6 + index) * PX, Vector3(62.0, 0.0, index * 31.0))


func lamp() -> void:
	slab(0.0, 30.0, 3.0, 62.0, DARK, 0.0, 3.0, 0.0, {}, 0)
	rod(0.0, 64.0, 6.0, 8.0, 12.0, DARK, 0.0)
	rod(0.0, 73.0, 11.0, 30.0, 17.0, GLASS.darkened(0.3), 0.0)
	rod(0.0, 82.0, 30.5, 31.0, 3.0, METAL.darkened(0.3), 0.0)
	blob(0.0, 88.0, 17.0, 20.0, YELLOW.lightened(0.55), 4.0, 17.0, {"glow": 1.0}, 1)
	blob(1.0, 90.0, 7.0, 8.0, Color.WHITE, 13.0, 6.0, {"glow": 1.0}, 0)


func mattress() -> void:
	slab(0.0, -7.0, 78.0, 12.0, CLOTH, 0.0, 40.0, 0.0, {"grime": 1.0})
	for index: int in 7:
		slab(-33.0 + index * 11.0, -7.0, 4.0, 12.5, STRIPE, 20.5, 1.0, 0.0, {}, 0)
	blob(-8.0, -13.0, 26.0, 4.0, TAPE.darkened(0.2), 8.0, 20.0, {}, 0)
	ring(self, paint(METAL, {}, 1), spot(24.0, -15.0, 10.0), 3.0 * PX, 4.4 * PX, Vector3(30.0, 0.0, 20.0))


func jar() -> void:
	rod(0.0, -18.0, 12.0, 13.0, 32.0, GLASS.lightened(0.15), 0.0)
	rod(0.0, -36.0, 10.0, 10.0, 6.0, METAL.darkened(0.2), 0.0)
	blob(0.0, -16.0, 15.0, 15.0, BONE, 10.0, 10.0, {}, 1)
	blob(2.0, -15.0, 6.5, 6.5, GREEN.darkened(0.3), 15.5, 4.0, {}, 0)
	blob(2.5, -15.0, 3.0, 3.0, DARK, 17.5, 2.0, {}, 0)
	slab(-7.0, -24.0, 2.0, 12.0, Color.WHITE, 14.0, 1.0, 0.0, {"glow": 0.5}, 0)


func slipper() -> void:
	slab(0.0, -4.0, 46.0, 6.0, WOOD_DARK, 0.0, 24.0)
	blob(-8.0, -9.0, 28.0, 15.0, FLESH, 0.0, 24.0)
	blob(-15.0, -15.0, 8.0, 7.0, FLESH.lightened(0.25), 8.0, 7.0, {}, 1)
	blob(-6.0, -17.0, 7.0, 6.0, FLESH.lightened(0.25), 8.0, 6.0, {}, 1)
	blob(13.0, -8.0, 13.0, 7.0, DARK, 6.0, 14.0, {}, 0)


func midges(step: int) -> void:
	var turn: float = TAU * step / 4.0
	for index: int in 3:
		var around: Vector2 = Vector2.from_angle(turn + index * 2.3) * Vector2(8.0, 5.0) + Vector2(-7.0 + index * 7.0, -13.0 + (index % 2) * 5.0 - 3.0)
		blob(around.x, around.y, 5.0, 4.0, DARK, 0.0, 4.0, {}, 0)
		var lift: float = 3.5 if (step + index) % 2 == 0 else 1.0
		for side: float in [-3.0, 3.0]:
			blob(around.x + side, around.y - lift, 5.0, 2.5, Color.WHITE, 2.0, 2.0, {"glow": 0.4}, 0)
		blob(around.x + 1.5, around.y, 2.0, 2.0, RED, 3.0, 2.0, {"glow": 0.8}, 0)
