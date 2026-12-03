extends "res://scripts/actors3d/creature.gd"

const BLUE: Color = Color(0.13, 0.17, 0.94)
const BLUE_DARK: Color = Color(0.07, 0.08, 0.55)
const BELLY: Color = Color(0.06, 0.88, 0.97)
const MAW: Color = Color(0.1, 0.02, 0.09)
const BALEEN: Color = Color(0.95, 0.92, 0.82)
const TEAR: Color = Color(0.45, 0.97, 1.0)
const WOOD: Color = Color(0.46, 0.24, 0.07)
const STEEL: Color = Color(0.6, 0.64, 0.74)
const BARNACLE: Color = Color(0.92, 0.9, 0.86)
const BAG: Color = Color(0.17, 0.15, 0.21)
const TIRE: Color = Color(0.1, 0.09, 0.11)
const SLUDGE: Color = Color(0.5, 0.31, 0.07)
const ANIMS: Array[Dictionary] = [
	{"id": "walk", "title": "ПОЛЗЁТ НА БРЮХЕ", "length": 1.4},
	{"id": "tears", "title": "ПЛАЧЕТ ЗАЛПОМ", "length": 1.4},
	{"id": "flop", "title": "ПЛЮХАЕТСЯ", "length": 1.8, "turn": 30.0},
	{"id": "spout", "title": "БЬЁТ ФОНТАНЫ", "length": 1.6},
	{"id": "rage", "title": "ЯРОСТЬ", "length": 1.0},
	{"id": "hurt", "title": "ПОЛУЧИЛ", "length": 0.7},
	{"id": "death", "title": "СМЕРТЬ", "length": 3.0},
]

var _whale: Node3D
var _jaw: Node3D
var _tail: Node3D
var _flukes: Node3D
var _fins: Array[Node3D] = []
var _eyes: Array[Dictionary] = []
var _brows: Array[MeshInstance3D] = []
var _tears: Array[MeshInstance3D] = []
var _water: Array[MeshInstance3D] = []
var _ring: MeshInstance3D
var _splash: Array[MeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []


func _dress() -> void:
	_pool_color = SLUDGE
	_pool_width = 0.95
	for entry: Array in [[Vector3(-0.48, 0.1, 0.3), BAG, 0.4], [Vector3(0.52, 0.09, -0.2), BAG, 0.36], [Vector3(-0.45, 0.08, -0.45), BAG, 0.3]]:
		ball(self, entry[1], entry[0], Vector3(entry[2], entry[2] * 0.55, entry[2]))
	for at: Vector3 in [Vector3(0.52, 0.09, 0.4), Vector3(-0.55, 0.08, -0.05)]:
		var tire: TorusMesh = TorusMesh.new()
		tire.inner_radius = 0.09
		tire.outer_radius = 0.19
		part(self, tire, paint(TIRE), at)
	_whale = joint(_body, Vector3(0.0, 0.52, 0.0))
	ball(_whale, BLUE, Vector3(0.0, 0.08, 0.12), Vector3(0.98, 0.82, 1.14), {"dots": 8.0, "stripe": BLUE_DARK})
	ball(_whale, BELLY, Vector3(0.0, -0.17, 0.22), Vector3(0.9, 0.5, 1.02), {"stripes": 22.0, "stripe": BELLY.darkened(0.3)})
	for entry: Array in [[Vector3(-0.2, 0.46, 0.18), 0.09], [Vector3(0.23, 0.45, -0.05), 0.07], [Vector3(0.38, 0.3, 0.3), 0.06], [Vector3(-0.4, 0.27, -0.16), 0.085]]:
		ball(_whale, BARNACLE, entry[0], Vector3(entry[1], entry[1] * 0.7, entry[1]), {}, 1)
	box(_whale, BALEEN, Vector3(-0.12, 0.48, -0.15), Vector3(0.15, 0.03, 0.12), Vector3(8.0, 30.0, 14.0), {}, 1)
	var harpoon: Node3D = joint(_whale, Vector3(0.16, 0.45, -0.22))
	harpoon.rotation = Vector3(-0.45, 0.0, -0.4)
	tube(harpoon, WOOD, Vector3(0.0, 0.28, 0.0), 0.028, 0.028, 0.54)
	tube(harpoon, STEEL, Vector3(0.0, 0.57, 0.0), 0.0, 0.045, 0.12, {}, Vector3(180.0, 0.0, 0.0), 1)
	var rope: TorusMesh = TorusMesh.new()
	rope.inner_radius = 0.03
	rope.outer_radius = 0.065
	part(harpoon, rope, paint(BALEEN, {}, 1), Vector3(0.0, 0.5, 0.0))
	ball(_whale, MAW, Vector3(0.0, 0.52, 0.22), Vector3(0.13, 0.04, 0.12), {}, 0)
	for side: float in [-1.0, 1.0]:
		var entry: Dictionary = eye(_whale, Vector3(0.27 * side, 0.2, 0.6), 0.2 if side < 0.0 else 0.17)
		_eyes.append(entry)
		var holder: Node3D = entry["open"]
		holder.get_parent_node_3d().rotation.y = side * 0.4
		var brow: BoxMesh = BoxMesh.new()
		brow.size = Vector3(0.22, 0.045, 0.06)
		_brows.append(part(_whale, brow, paint(BLUE_DARK), Vector3(0.27 * side, 0.36, 0.62), Vector3.ONE, Vector3(0.0, side * 22.0, -22.0 * side)))
		var fin: Node3D = joint(_whale, Vector3(0.45 * side, -0.14, 0.2))
		ball(fin, BLUE, Vector3(0.2 * side, -0.07, -0.04), Vector3(0.46, 0.09, 0.27))
		_fins.append(fin)
	ball(_whale, MAW, Vector3(0.0, -0.01, 0.66), Vector3(0.6, 0.2, 0.18), {}, 0)
	for i: int in 8:
		var x: float = -0.23 + i * 0.066
		box(_whale, BALEEN, Vector3(x, 0.035, 0.755 - x * x * 1.2), Vector3(0.038, 0.1 - 0.02 * (i % 2), 0.018), Vector3.ZERO, {}, 1)
	_jaw = joint(_whale, Vector3(0.0, -0.11, 0.38))
	ball(_jaw, BELLY, Vector3(0.0, -0.055, 0.22), Vector3(0.66, 0.2, 0.44))
	ball(_jaw, MAW, Vector3(0.0, 0.025, 0.26), Vector3(0.54, 0.06, 0.34), {}, 0)
	var cart: Node3D = joint(_jaw, Vector3(0.09, 0.08, 0.38))
	cart.rotation = Vector3(0.25, 0.35, 0.28)
	box(cart, STEEL, Vector3(0.0, -0.05, 0.0), Vector3(0.22, 0.025, 0.16), Vector3.ZERO, {}, 1)
	for i: int in 4:
		box(cart, STEEL, Vector3(-0.09 + i * 0.06, 0.025, 0.08), Vector3(0.018, 0.15, 0.018), Vector3.ZERO, {}, 1)
	box(cart, STEEL, Vector3(0.0, 0.1, 0.08), Vector3(0.23, 0.022, 0.022), Vector3.ZERO, {}, 1)
	ball(cart, TIRE, Vector3(0.09, -0.09, 0.05), Vector3.ONE * 0.06, {}, 1)
	_tail = joint(_whale, Vector3(0.0, 0.02, -0.34))
	ball(_tail, BLUE, Vector3(0.0, 0.0, -0.19), Vector3(0.6, 0.48, 0.6), {"dots": 9.0, "stripe": BLUE_DARK})
	ball(_tail, BLUE, Vector3(0.0, 0.03, -0.5), Vector3(0.3, 0.25, 0.42))
	_flukes = joint(_tail, Vector3(0.0, 0.06, -0.67))
	for side: float in [-1.0, 1.0]:
		ball(_flukes, BLUE, Vector3(0.23 * side, 0.03, -0.11), Vector3(0.5, 0.09, 0.26), {}, 2).rotation_degrees = Vector3(0.0, 28.0 * side, 11.0 * side)
	_tears = swarm(18, TEAR, 0.075, {"glow": 0.5})
	_water = swarm(16, SLUDGE, 0.1)
	var torus: TorusMesh = TorusMesh.new()
	torus.inner_radius = 0.9
	torus.outer_radius = 1.0
	_ring = part(self, torus, paint(TEAR, {"glow": 1.0}, 0), Vector3(0.0, 0.04, 0.0))
	_splash = swarm(14, TEAR, 0.15, {"glow": 0.3})
	_steam = swarm(8, WHITE, 0.1)


func _reset(_anim: String, t: float, _time: float) -> void:
	var wave: float = sin(t * TAU)
	_whale.position = Vector3(0.0, 0.52, 0.0)
	_whale.rotation = Vector3.ZERO
	_whale.scale = Vector3(1.0 + wave * 0.015, 1.0 - wave * 0.015, 1.0)
	_jaw.rotation = Vector3(0.12 + sin(t * TAU) * 0.07, 0.0, 0.0)
	_tail.rotation = Vector3(0.06 + sin(t * TAU) * 0.12, 0.0, 0.0)
	_flukes.rotation = Vector3(sin(t * TAU - 1.0) * 0.28, 0.0, 0.0)
	for i: int in _fins.size():
		var side: float = -1.0 if i == 0 else 1.0
		_fins[i].rotation = Vector3(0.0, 0.0, side * (-0.15 + wave * 0.14))
	for i: int in _brows.size():
		_brows[i].rotation_degrees.z = -22.0 * (-1.0 if i == 0 else 1.0)
	look(_eyes, 0.28 + blink(t * 2.0, 1.6) * 0.7, false, Vector2(0.0, -0.4))
	_ring.visible = false
	hide_all(_water)
	hide_all(_splash)
	hide_all(_steam)


func _weep(t: float, speed: float) -> void:
	for i: int in 4:
		var side: float = -1.0 if i % 2 == 0 else 1.0
		var life: float = fmod(t * speed + i * 0.27, 1.0)
		_tears[i].visible = true
		_tears[i].position = _body.position + Vector3(side * (0.29 + life * 0.1), 0.64 - life * life * 0.55, 0.72 + life * 0.1)
		_tears[i].scale = Vector3(0.065, 0.1, 0.065) * (1.0 - pow(life, 5.0))


func _fountain(at: Vector3, height: float, amount: float, t: float) -> void:
	for i: int in _water.size():
		var life: float = fmod(t * 4.0 + i * 0.0625, 1.0)
		var angle: float = i * 2.4
		_water[i].visible = amount > 0.05
		_water[i].position = at + Vector3(cos(angle) * life * life * 0.5, sin(minf(life * 1.25, 1.0) * PI * 0.62) * height, sin(angle) * life * life * 0.4)
		_water[i].scale = Vector3.ONE * (0.07 + life * 0.1) * amount


func _act(anim: String, t: float, time: float) -> void:
	for i: int in range(4, _tears.size()):
		_tears[i].visible = false
	var weep: float = 1.0
	var gush: float = 0.35
	if anim == "walk":
		var crawl: float = sin(t * TAU)
		_body.position.z = crawl * 0.07
		_whale.position.y = 0.52 + maxf(sin(t * TAU + 1.5), 0.0) * 0.1
		_whale.rotation = Vector3(-cos(t * TAU) * 0.08, 0.0, sin(t * TAU) * 0.05)
		_tail.rotation.x = 0.06 + sin(t * TAU) * 0.3
		for i: int in _fins.size():
			var side: float = -1.0 if i == 0 else 1.0
			_fins[i].rotation = Vector3(0.0, side * crawl * 0.5, side * (-0.2 - maxf(cos(t * TAU), 0.0) * 0.35))
	elif anim == "tears":
		var gather: float = ease_out(t / 0.42) * (1.0 - gate(0.46, t))
		var burst: float = (t - 0.46) / 0.5
		_whale.rotation.x = -gather * 0.2 + swell(t, 0.46, 0.7) * 0.25
		_whale.scale = Vector3.ONE * (1.0 + gather * 0.09)
		_jaw.rotation.x = 0.12 + swell(t, 0.42, 0.85) * 0.5
		look(_eyes, 0.75 * gather, false)
		weep = 3.0
		if burst > 0.0 and burst < 1.0:
			for i: int in 14:
				var angle: float = (i - 6.5) * 0.13
				var own: float = clampf(burst * 1.2 - (i % 3) * 0.07, 0.0, 1.0)
				_tears[4 + i].visible = own > 0.0 and own < 1.0
				_tears[4 + i].position = Vector3(sin(angle) * (0.4 + own * 1.8), 0.65 + sin(own * PI) * 0.35 - own * 0.35, 0.75 + cos(angle) * own * 1.35)
				_tears[4 + i].scale = Vector3(0.1, 0.1, 0.15)
	elif anim == "flop":
		var crouch: float = ease_out(t / 0.3) * (1.0 - gate(0.33, t))
		var air: float = clampf((t - 0.33) / 0.3, 0.0, 1.0)
		var flat: float = (1.0 - ease_out((t - 0.63) / 0.32)) * gate(0.63, t)
		_body.position = Vector3(0.0, sin(air * PI) * 1.0, sin(air * PI) * 0.25)
		_whale.position.y = 0.52 - crouch * 0.12 - flat * 0.2
		_whale.scale = Vector3(1.0 + crouch * 0.12 + flat * 0.32, 1.0 - crouch * 0.2 - flat * 0.36, 1.0 + flat * 0.12)
		_whale.rotation.x = -sin(air * PI * 2.0) * 0.45
		_tail.rotation.x = crouch * 0.5 - sin(air * PI) * 0.6 + flat * 0.4
		_jaw.rotation.x = 0.12 + flat * 0.45
		weep = 0.0
		var wave_out: float = (t - 0.63) / 0.33
		if wave_out > 0.0 and wave_out < 1.0:
			_ring.visible = wave_out < 0.75
			_ring.scale = Vector3(1.0, 0.3 * (1.0 - wave_out), 1.0) * (0.7 + ease_out(wave_out) * 1.3)
			for i: int in _splash.size():
				var angle: float = TAU * i / _splash.size()
				_splash[i].visible = true
				_splash[i].position = Vector3(cos(angle) * (0.8 + ease_out(wave_out) * 0.9), 0.08 + sin(wave_out * PI) * 0.45, sin(angle) * (0.75 + ease_out(wave_out) * 0.8))
				_splash[i].scale = Vector3.ONE * 0.2 * (1.0 - wave_out)
	elif anim == "spout":
		var strain: float = ease_out(t / 0.4) * (1.0 - gate(0.45, t))
		var blow: float = window(t, 0.45, 0.82, 0.12)
		_whale.scale = Vector3(1.0 + strain * 0.14, 1.0 + strain * 0.1 - blow * 0.1, 1.0)
		_body.position.x = sin(t * 80.0) * 0.025 * (strain + blow * 0.5)
		_jaw.rotation.x = 0.12 - strain * 0.1 + blow * 0.2
		look(_eyes, 0.8 * strain, false)
		gush = 0.25 + blow * 1.2
		var landing: float = (t - 0.62) / 0.35
		if landing > 0.0 and landing < 1.0:
			for i: int in _splash.size():
				var spot: Vector3 = Vector3(((i % 3) - 1) * 0.95, 0.08, 0.5 if i % 3 != 1 else 1.15)
				var angle: float = i * 1.9
				_splash[i].visible = true
				_splash[i].position = spot + Vector3(cos(angle) * landing * 0.22, sin(landing * PI) * (0.2 + 0.2 * (i / 3)), sin(angle) * landing * 0.2)
				_splash[i].scale = Vector3.ONE * 0.15 * (1.0 - landing * 0.6)
	elif anim == "rage":
		_body.position.x = sin(t * TAU * 7.0) * 0.035
		_whale.position.y = 0.52 + absf(sin(t * TAU * 2.0)) * 0.12
		_whale.rotation.z = sin(t * TAU * 2.0) * 0.1
		_jaw.rotation.x = 0.45 + sin(t * TAU * 4.0) * 0.15
		_tail.rotation.x = sin(t * TAU * 2.0) * 0.45
		for i: int in _brows.size():
			_brows[i].rotation_degrees.z = 26.0 * (-1.0 if i == 0 else 1.0)
		for entry: Dictionary in _eyes:
			var open: Node3D = entry["open"]
			open.scale = Vector3.ONE * 1.18
		fume(_steam, Vector3(0.0, 1.25, 0.35), 0.45, t)
		weep = 4.0
		gush = 1.0
	elif anim == "hurt":
		var hit: float = knock(t)
		_whale.scale = Vector3(1.0 + sin(t * 30.0) * 0.1 * hit, 1.0 - sin(t * 30.0) * 0.12 * hit, 1.0)
		_jaw.rotation.x = 0.12 + hit * 0.5
		look(_eyes, 0.85 * hit, false)
		weep = 3.0
		spray(_splash, Vector3(0.0, 0.8, 0.5), 1.0, t * 1.4, 0.13)
	elif anim == "death":
		var roll: float = ease_out((time - 0.45) / 0.9)
		flash(1.0 if time < 0.09 else 0.0)
		_body.position.x = sin(time * 38.0) * 0.05 * (1.0 - gate(0.45, time))
		_whale.rotation.z = roll * 1.35
		_whale.position.y = 0.52 - roll * 0.06 + swell(time, 1.2, 1.5) * 0.08
		_jaw.rotation.x = 0.12 + roll * 0.5
		_tail.rotation.x = sin(time * 14.0) * 0.4 * clampf(2.2 - time, 0.0, 1.0)
		look(_eyes, 0.0, time > 0.3)
		weep = 0.0
		gush = clampf(2.3 - time, 0.0, 1.0)
		spill(time, 1.1)
		_pool.scale *= Vector3(1.2, 1.0, 1.2)
	if weep > 0.0:
		_weep(t, weep)
	else:
		for i: int in 4:
			_tears[i].visible = false
	var hole: Vector3 = _whale.global_transform * Vector3(0.0, 0.55, 0.22) if is_inside_tree() else Vector3(0.0, 1.07, 0.22)
	_fountain(global_transform.affine_inverse() * hole, 0.3 + gush * 0.65, minf(gush + 0.2, 1.0) if gush > 0.05 else 0.0, t)
