extends "res://scripts/actors3d/rig.gd"

var _flickers: Array[MeshInstance3D] = []
var _bases: Array[Vector3] = []


func flicker(piece: MeshInstance3D) -> void:
	_flickers.append(piece)
	_bases.append(piece.scale)


func flame(at: Vector3, color: Color, size: float) -> void:
	flicker(ball(self, color, at, Vector3(size, size * 1.25, size), {"glow": 0.85}, 1))


func tick(time: float) -> void:
	for i: int in _flickers.size():
		var beat: float = sin(time * (13.0 + i * 2.7) + i * 1.9)
		_flickers[i].scale = _bases[i] * Vector3(1.0 - beat * 0.12, 1.0 + beat * 0.24, 1.0 - beat * 0.12)


func heart(at: Vector3, color: Color, size: float, extra: Dictionary = {}) -> void:
	for side: float in [-1.0, 1.0]:
		ball(self, color, at + Vector3(0.21 * side, 0.12, 0.0) * size, Vector3(0.56, 0.54, 0.34) * size, extra)
	tube(self, color, at + Vector3(0.0, -0.2, 0.0) * size, 0.4 * size, 0.0, 0.42 * size, extra)


func zigzag(at: Vector3, color: Color, size: float) -> void:
	for entry: Array in [[Vector3(0.07, 0.26, 0.0), 32.0], [Vector3(0.0, 0.01, 0.0), -62.0], [Vector3(-0.07, -0.25, 0.0), 32.0]]:
		box(self, color, at + entry[0] * size, Vector3(0.15, 0.34, 0.09) * size, Vector3(0.0, 0.0, entry[1]), {"glow": 0.7})


func peepers(at: Vector3, spread: float, size: float) -> void:
	for side: float in [-1.0, 1.0]:
		ball(self, WHITE, at + Vector3(spread * side, 0.0, 0.0), Vector3(size, size * (1.1 if side < 0.0 else 0.85), size * 0.6))
		ball(self, BLACK, at + Vector3(spread * side, 0.0, size * 0.3), Vector3.ONE * size * 0.42, {}, 0)


func cloud(at: Vector3, color: Color, size: float) -> void:
	for entry: Array in [[Vector3.ZERO, 0.6], [Vector3(-0.3, -0.07, 0.03), 0.42], [Vector3(0.31, -0.06, -0.02), 0.46], [Vector3(0.09, 0.17, -0.04), 0.4]]:
		ball(self, color, at + entry[0] * size, Vector3.ONE * entry[1] * size)


func cross(at: Vector3, color: Color, size: float) -> void:
	box(self, color, at, Vector3(size, size * 0.34, size * 0.22), Vector3.ZERO, {"glow": 0.4})
	box(self, color, at, Vector3(size * 0.34, size, size * 0.22), Vector3.ZERO, {"glow": 0.4})


func flask(at: Vector3, glass: Color, label: Color, size: float) -> Node3D:
	var holder: Node3D = joint(self, at)
	holder.scale = Vector3.ONE * size
	tube(holder, glass, Vector3.ZERO, 0.19, 0.2, 0.56)
	ball(holder, glass, Vector3(0.0, 0.29, 0.0), Vector3(0.39, 0.2, 0.39))
	tube(holder, glass, Vector3(0.0, 0.45, 0.0), 0.075, 0.09, 0.22)
	tube(holder, Color(0.72, 0.45, 0.2), Vector3(0.0, 0.59, 0.0), 0.095, 0.085, 0.1)
	tube(holder, label, Vector3(0.0, -0.04, 0.0), 0.207, 0.207, 0.22, {}, Vector3.ZERO, 0)
	return holder


func boot(at: Vector3, color: Color, trim: Color, size: float) -> Node3D:
	var holder: Node3D = joint(self, at)
	holder.scale = Vector3.ONE * size
	tube(holder, color, Vector3(-0.12, 0.18, 0.0), 0.2, 0.22, 0.52)
	ball(holder, color, Vector3(0.13, -0.14, 0.0), Vector3(0.74, 0.34, 0.46))
	tube(holder, trim, Vector3(-0.12, 0.45, 0.0), 0.22, 0.22, 0.09)
	box(holder, trim, Vector3(0.08, -0.31, 0.0), Vector3(0.74, 0.08, 0.44))
	return holder


func spikes(at: Vector3, color: Color, count: int, reach: float, size: float) -> void:
	for i: int in count:
		var angle: float = TAU * i / count
		var spike: MeshInstance3D = tube(self, color, at + Vector3(cos(angle), sin(angle), 0.0) * reach, 0.0, size, size * 2.4, {"glow": 0.3})
		spike.rotation.z = angle - PI * 0.5
