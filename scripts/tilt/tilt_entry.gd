class_name TiltEntry
extends RefCounted

var node: CanvasItem
var sprite: Sprite2D = null
var copy: GeometryInstance3D
var body: MeshInstance3D = null
var shadow: MeshInstance3D = null
var backing: Sprite3D = null
var root: Node2D = null
var shade: Sprite2D = null
var flash_source: ShaderMaterial = null
var flat: bool = false
var shrink: float = 1.0
var replaced: bool = false
var hero: bool = false
var added: bool = false
var bright: bool = false
var top: bool = false
var casts: bool = false
var shown: bool = false
var fresh: bool = true
var order: float = 0.0
var foot: float = 0.0
var age: int = 0
var texture: Texture2D = null
var plain: Texture2D = null
var cell: Vector2 = Vector2.ZERO
var shape: Transform2D = Transform2D.IDENTITY
var slide: Vector2 = Vector2.ZERO
var tint: Color = Color.WHITE
var frame: int = -1
var uv_rect: Vector4
var region: Rect2 = Rect2()
var flip: bool = false
var flip_v: bool = false
var flash: Vector4 = Vector4.ZERO
var look: Array = []
var place_valid: bool = false
var place_key: Vector4 = Vector4.ZERO
var place_offset: Vector3 = Vector3.ZERO
var place_basis: Basis = Basis.IDENTITY
var mid: Vector2 = Vector2.ZERO
var tint_nodes: Array = []
