class_name TiltStandins
extends Node3D

const AURA_SHADER: Shader = preload("res://assets/shaders/tilt_aura.gdshader")
const BEAM_SHADER: Shader = preload("res://assets/shaders/tilt_beam.gdshader")
const GROUPS: Array[StringName] = [&"neutrals", &"stash", &"mod_pile"]

var _made: Dictionary = {}
var _ring_material: ShaderMaterial = ShaderMaterial.new()
var _beam_material: ShaderMaterial = ShaderMaterial.new()
var _quad: QuadMesh = QuadMesh.new()
var _tube: CylinderMesh = CylinderMesh.new()
var _view: TiltView = null


static func kind_of(root: Node) -> String:
	if root is StashDumpster:
		return "stash"
	if root is ModPile:
		return "poop_pile"
	if root is EnemyBase and root.enemy_id == &"trash_bin":
		return "trash_bin"
	return ""


static func replaces(root: Node2D, sprite: Sprite2D) -> bool:
	if kind_of(root) in ["", "trash_bin"]:
		return false
	return sprite == root or sprite.get_parent() == root and sprite.name != &"HdShadow" and (sprite.name == &"Sprite2D" or not root is EnemyBase)


func setup(view: TiltView = null) -> void:
	_view = view
	_ring_material.shader = AURA_SHADER
	_ring_material.render_priority = 1
	_beam_material.shader = BEAM_SHADER
	_beam_material.render_priority = 4
	_tube.cap_top = false
	_tube.cap_bottom = false
	_tube.radial_segments = 20


func _process(_delta: float) -> void:
	var seen: Dictionary = {}
	for group: StringName in GROUPS:
		for node: Node in get_tree().get_nodes_in_group(group):
			var kind: String = kind_of(node)
			if kind == "" or not node is Node2D or not node.visible:
				continue
			var id: int = node.get_instance_id()
			seen[id] = true
			if _made.has(id) and _made[id]["kind"] != kind:
				_drop(id)
			if not _made.has(id):
				_made[id] = _build(node, kind)
			_follow(_made[id], node)
	for id: int in _made.keys():
		if not seen.has(id):
			_drop(id)


func _build(node: Node2D, kind: String) -> Dictionary:
	var entry: Dictionary = {"kind": kind, "variant": -1, "solid": null, "holder": Node3D.new()}
	var color: Color = Balance.TILT_AURA_BIN
	var width: float = Balance.TILT_BIN_WIDTH
	if kind == "stash":
		color = Balance.TILT_AURA_STASH
		width = Balance.TILT_STASH_WIDTH
	elif kind == "poop_pile":
		color = Balance.TILT_AURA_PILE
		width = Balance.TILT_PILE_WIDTH
	entry["width"] = width
	var holder: Node3D = entry["holder"]
	add_child(holder)
	var ring: MeshInstance3D = _card(holder, _quad, _ring_material, color)
	ring.transform = Transform3D(Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3.ONE * width * 2.2 * Balance.TILT_UNIT), Vector3(0.0, 0.014, 0.0))
	var beam: MeshInstance3D = _card(holder, _tube, _beam_material, color)
	beam.transform = Transform3D(Basis.from_scale(Vector3(width * 1.45, width * 1.15, width * 1.45) * Balance.TILT_UNIT), Vector3(0.0, width * 0.575 * Balance.TILT_UNIT, 0.0))
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = color
	light.light_energy = Balance.TILT_AURA_ENERGY
	light.light_specular = 0.3
	light.omni_range = width * 3.6 * Balance.TILT_UNIT
	light.position = Vector3(0.0, 0.28, 0.22)
	holder.add_child(light)
	entry["light"] = light
	return entry


func _card(holder: Node3D, mesh: Mesh, material: ShaderMaterial, color: Color) -> MeshInstance3D:
	var made: MeshInstance3D = MeshInstance3D.new()
	made.mesh = mesh
	made.material_override = material
	made.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(made)
	made.set_instance_shader_parameter(&"tint", Vector4(color.r, color.g, color.b, color.a))
	made.set_instance_shader_parameter(&"phase", randf() * 6.0)
	return made


func _follow(entry: Dictionary, node: Node2D) -> void:
	var kind: String = entry["kind"]
	var sprite: Sprite2D = null
	for child: Node in node.get_children():
		if child is Sprite2D and child.name != &"HdShadow" and sprite == null:
			sprite = child
	if kind == "trash_bin":
		sprite = node.get_node(^"Sprite2D")
	var variant: int = node.get_instance_id() % 3
	var size: float = 1.0
	var shake: Vector2 = Vector2.ZERO
	var tint: Color = Color(Color.WHITE * 0.92, node.modulate.a)
	if kind == "stash":
		variant = 1 if sprite != null and sprite.frame == 1 else 0
	elif sprite != null and kind == "poop_pile":
		size = sprite.scale.x * absf(node.scale.x)
	elif sprite != null:
		shake = Vector2(sprite.position.x, 0.0)
		if sprite.material is ShaderMaterial:
			var amount: Variant = sprite.material.get_shader_parameter(&"amount")
			if amount != null:
				tint = tint.lerp(Color(3.0, 3.0, 2.6, tint.a), clampf(float(amount) * 3.0, 0.0, 1.0))
	var at: Vector2 = node.global_position + Vector2(0.0, Balance.TILT_STANDIN_FOOT[kind]) + shake
	if kind == "trash_bin":
		var marker: Node3D = entry["holder"]
		marker.position = TiltSprite.ground_point(node.global_position + Vector2(0.0, Balance.TILT_STANDIN_FOOT[kind]))
		marker.visible = node.modulate.a > 0.5 and _visible_at(at)
		return
	if entry["variant"] != variant:
		if entry["solid"] != null:
			entry["solid"].free_parts()
		entry["variant"] = variant
		entry["solid"] = TiltSolid.prop(self, "%s_%d" % [kind, variant], at, entry["width"], false, tint)
	var solid: TiltSolid = entry["solid"]
	solid.pose(at, size)
	solid.paint(tint)
	var holder: Node3D = entry["holder"]
	holder.position = TiltSprite.ground_point(at)
	holder.visible = node.modulate.a > 0.5 and _visible_at(at)


func _visible_at(at: Vector2) -> bool:
	return _view == null or _view.in_view(at, Balance.TILT_OFFSCREEN_MARGIN)


func _drop(id: int) -> void:
	var entry: Dictionary = _made[id]
	if entry["solid"] != null:
		entry["solid"].free_parts()
	entry["holder"].queue_free()
	_made.erase(id)
