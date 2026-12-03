extends RefCounted

var texture: Texture2D
var hframes: int = 1
var vframes: int = 1
var frame: int = 0
var pos: Vector2 = Vector2.ZERO
var scale: float = 1.0
var foot: float = 0.0
var width: float = 16.0
var flip: bool = false
var tint: Color = Color.WHITE
var hero: bool = false
var fps: float = 0.0
var row: int = 0
var row_frames: int = 1
var phase: float = 0.0
var speed: float = 0.0
var has_light: bool = false
var light_color: Color = Color.WHITE
var light_energy: float = 0.0
var light_radius: float = 0.0
var light_height: float = 0.0
