class_name TiltSprite
extends RefCounted

var body: Sprite3D
var shadow: Sprite3D = null
var _yaw: float = 0.0
var _lift: float = 0.0
var _standing: bool = true


static func standing(parent: Node3D) -> TiltSprite:
	var made: TiltSprite = TiltSprite.new()
	made.body = _make(parent)
	made.body.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	made.body.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	made.shadow = _make(parent)
	made.shadow.double_sided = true
	made.shadow.modulate = Balance.TILT_SHADOW_COLOR
	return made


static func wall(parent: Node3D, yaw: float, lift: float) -> TiltSprite:
	var made: TiltSprite = TiltSprite.new()
	made._standing = false
	made._yaw = yaw
	made._lift = lift
	made.body = _make(parent)
	made.body.double_sided = true
	made.body.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	return made


static func ground_point(at: Vector2) -> Vector3:
	return Vector3(at.x * Balance.TILT_UNIT, 0.0, at.y * Balance.TILT_UNIT)


static func _make(parent: Node3D) -> Sprite3D:
	var sprite: Sprite3D = Sprite3D.new()
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.shaded = false
	parent.add_child(sprite)
	return sprite


static func plain(texture: Texture2D) -> Texture2D:
	if texture is CanvasTexture:
		var canvas: CanvasTexture = texture
		return canvas.diffuse_texture
	return texture


func copy(source: Sprite2D, sole: Vector2, foot: float, tint: Color) -> void:
	var size: float = absf(source.global_scale.x)
	var texture: Texture2D = plain(source.texture)
	var parts: Array[Sprite3D] = [body]
	if shadow != null:
		parts.append(shadow)
	for part: Sprite3D in parts:
		if part.texture != texture:
			part.texture = texture
		part.region_enabled = source.region_enabled
		if source.region_enabled:
			part.region_rect = source.region_rect
		else:
			part.hframes = source.hframes
			part.vframes = source.vframes
			part.frame = source.frame
		part.flip_h = source.flip_h
		part.pixel_size = size * Balance.TILT_UNIT
		part.offset = Vector2(0.0, (foot + _lift) / size)
	body.modulate = tint
	var at: Vector3 = ground_point(sole)
	if _standing:
		body.position = at
		var cast: Vector3 = Vector3(Balance.TILT_SHADOW_DIR.x, 0.0, Balance.TILT_SHADOW_DIR.y)
		shadow.modulate.a = Balance.TILT_SHADOW_COLOR.a * tint.a
		shadow.transform = Transform3D(Basis(Vector3.RIGHT, cast, Vector3.UP), at + Vector3(0.0, 0.004, 0.0))
	else:
		body.position = at
		body.rotation = Vector3(0.0, _yaw, 0.0)


func dress(texture: Texture2D, region: Rect2, size: float) -> void:
	body.texture = texture
	body.region_enabled = true
	body.region_rect = region
	body.offset = Vector2(0.0, region.size.y * 0.5 + _lift / size)


func let_fade() -> void:
	body.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS


func free_parts() -> void:
	body.queue_free()
	if shadow != null:
		shadow.queue_free()
