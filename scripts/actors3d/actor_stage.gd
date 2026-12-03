class_name ActorStage
extends SubViewport

const DISTANCE: float = 20.0

var actor: Node3D
var pivot: Vector2 = Vector2.ZERO


static func create(id: StringName, ppu: float, frame: Vector2i, center: float) -> ActorStage:
	var stage: ActorStage = ActorStage.new()
	stage.size = frame
	stage.transparent_bg = true
	stage.own_world_3d = true
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	stage.process_mode = Node.PROCESS_MODE_ALWAYS
	var angle: float = deg_to_rad(Balance.TILT_PITCH_DEG)
	var camera: Camera3D = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = frame.y / ppu
	camera.position = Vector3(0.0, center, 0.0) + Vector3(0.0, sin(angle), cos(angle)) * DISTANCE
	camera.rotation = Vector3(-angle, 0.0, 0.0)
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	stage.add_child(camera)
	stage.actor = ActorBook.make(id)
	stage.add_child(stage.actor)
	stage.pivot = Vector2(frame.x * 0.5, frame.y * 0.5 + center * cos(angle) * ppu)
	return stage


static func from_page(id: StringName, detail: float = 1.0) -> ActorStage:
	var entry: Dictionary = ActorBook.page(id)
	return create(id, entry["ppu"] * detail, Vector2i(Vector2(entry["frame"][0], entry["frame"][1]) * detail), entry["center"])


func show_pose(anim: String, time: float, length: float, yaw: float) -> void:
	actor.rotation_degrees.y = yaw
	actor.pose(anim, time, length)
