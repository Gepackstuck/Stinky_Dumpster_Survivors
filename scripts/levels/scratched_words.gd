class_name ScratchedWords
extends Sprite2D

const FONT_THEME: Theme = preload("res://assets/ui/theme.tres")

var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func carve(text: String, tint: Color) -> void:
	_rng.seed = hash(text)
	var page: SubViewport = SubViewport.new()
	page.disable_3d = true
	page.transparent_bg = true
	page.size = Balance.SCRATCH_PAGE
	page.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(page)
	var label: Label = Label.new()
	label.theme = FONT_THEME
	label.text = text
	label.size = Vector2(Balance.SCRATCH_PAGE)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override(&"font_size", Balance.SCRATCH_FONT)
	label.add_theme_color_override(&"font_color", Color.WHITE)
	page.add_child(label)
	await RenderingServer.frame_post_draw
	if not is_inside_tree():
		return
	var drawn: Image = page.get_texture().get_image()
	page.queue_free()
	if drawn == null or drawn.is_empty():
		return
	texture = ImageTexture.create_from_image(_gouge(drawn, Balance.SCRATCH_STONE.lerp(tint, Balance.SCRATCH_TINT)))


func _gouge(drawn: Image, stone: Color) -> Image:
	var grow: int = Balance.SCRATCH_GROW
	var wide: int = drawn.get_width() * grow
	var tall: int = drawn.get_height() * grow
	var wobble: PackedInt32Array = PackedInt32Array()
	for index: int in wide + tall:
		wobble.append(_rng.randi_range(-1, 1) if index % 2 == 0 or _rng.randf() < 0.5 else 0)
	var cut: PackedByteArray = PackedByteArray()
	cut.resize(wide * tall)
	for y: int in tall:
		for x: int in wide:
			var from_x: int = clampi((x + wobble[y]) / grow, 0, drawn.get_width() - 1)
			var from_y: int = clampi((y + wobble[tall + x]) / grow, 0, drawn.get_height() - 1)
			cut[y * wide + x] = 1 if drawn.get_pixel(from_x, from_y).a > 0.5 and _rng.randf() > Balance.SCRATCH_SKIP else 0
	var made: Image = Image.create(wide, tall, false, Image.FORMAT_RGBA8)
	var reach: int = Balance.SCRATCH_LIP
	for y: int in tall:
		for x: int in wide:
			var inside: bool = cut[y * wide + x] == 1
			var above: bool = x >= reach and y >= reach and cut[(y - reach) * wide + x - reach] == 1
			var below: bool = x < wide - reach and y < tall - reach and cut[(y + reach) * wide + x + reach] == 1
			if inside and not above:
				made.set_pixel(x, y, Balance.SCRATCH_SHADOW)
			elif inside:
				made.set_pixel(x, y, Color(stone.darkened(_rng.randf() * 0.35), stone.a))
			elif above and not below:
				made.set_pixel(x, y, Color(stone.lightened(0.25), stone.a * 0.8))
	for index: int in Balance.SCRATCH_HAIRS:
		var at: Vector2 = Vector2(_rng.randi_range(0, wide - 1), _rng.randi_range(0, tall - 1))
		if cut[int(at.y) * wide + int(at.x)] == 0:
			continue
		var step: Vector2 = Vector2.from_angle(_rng.randf_range(-0.9, 0.2))
		at -= step * _rng.randf_range(2.0, 9.0)
		for length: int in _rng.randi_range(8, 24):
			var spot: Vector2i = Vector2i(at + step * length)
			if spot.x >= 0 and spot.y >= 0 and spot.x < wide and spot.y < tall:
				made.set_pixel(spot.x, spot.y, Color(stone, stone.a * 0.75))
	return made
