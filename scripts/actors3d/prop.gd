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
