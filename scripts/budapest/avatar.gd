## The one who is seen from behind: on foot, or riding the scooter. Moving is Walker's work (walls, stairs, kerbs, bridges); here are the
## figure (one of people_kit.gd), the scooter, how it drives and where the camera stands.

extends Node3D

const PeopleKit := preload("res://scripts/budapest/people_kit.gd")
const Rider := preload("res://scripts/budapest/rider.gd")
const MODEL := "res://assets/budapest/scooter.glb"      # CC-BY, see scooter_credits.txt
const PAINT := Color(0.55, 0.05, 0.04)
const LONG := 1.75          # length of the scooter, m
const TOP := 13.9           # m/s: 50 km/h, with Shift 80
const FAST := 22.2

var main: Node3D
var walker: Walker
var riding := false
var speed := 0.0            # of the scooter, m/s; below 0 backwards
var facing := 0.0           # where the figure or the scooter points; 0 = towards +z
var dist := 1.0             # the wheel: camera nearer or farther
var looked := 0.0           # seconds since the mouse last turned the camera
var lean := 0.0
var tilt := 0.0
var figure := MultiMeshInstance3D.new()
var skin: ShaderMaterial
var stands: ArrayMesh
var sits: ArrayMesh
var scooter := Node3D.new()
var was := Vector3.ZERO


func setup(m: Node3D) -> void:
	main = m; walker = m.walker; top_level = true
	for p: Array in PeopleKit.all():
		if p[0] != "jacket": continue
		skin = p[4]; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; stands = p[2]; sits = Rider.pose(stands, skin.get_shader_parameter("high"), skin.get_shader_parameter("deep")); mm.mesh = stands; mm.instance_count = 1
		mm.set_instance_transform(0, Transform3D.IDENTITY); figure.multimesh = mm; figure.material_override = skin; main.lamps.use(skin); add_child(figure)
	_scooter(); add_child(scooter); visible = false


func _scooter() -> void:
	var doc := GLTFDocument.new(); var state := GLTFState.new()
	if doc.append_from_file(MODEL, state) != OK: push_error("no scooter model at " + MODEL); return
	var model: Node3D = doc.generate_scene(state); var box := AABB(); var first := true
	for n: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var t := n.transform; var up := n.get_parent()
		while up != model and up is Node3D: t = (up as Node3D).transform * t; up = up.get_parent()
		var b := t * n.get_aabb(); box = b if first else box.merge(b); first = false
		var most: BaseMaterial3D; var area := 0      # the body is the largest light part
		for i in n.mesh.get_surface_count():
			var mat := n.mesh.surface_get_material(i) as BaseMaterial3D; var size := (n.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
			if mat and mat.albedo_color.get_luminance() > 0.25 and size > area: most = mat; area = size
		if most: most.albedo_color = PAINT; most.roughness = 0.35
	var k := LONG / box.size.z; var mid := box.get_center()
	model.scale *= k; model.position = -Vector3(mid.x, box.position.y, mid.z) * k; scooter.add_child(model)


## On or off the scooter.
func ride(yes: bool) -> void:
	riding = yes; speed = 0.0; lean = 0.0; tilt = 0.0; looked = 9.0
	if yes: facing = main.yaw + PI


## Moves and draws. keys: x = right, z = back, as typed.
func step(keys: Vector3, fast: bool, space: bool, dt: float) -> void:
	dt = minf(dt, 0.1); looked += dt
	if walker.standing or walker.fall != 0.0:
		if riding: _drive(-keys.z, keys.x, fast, space, dt)
		else:
			var wish := Basis(Vector3.UP, main.yaw) * keys.limit_length() * (6.0 if fast else 1.7)
			walker.walk(wish, space, dt)
			if wish.length_squared() > 0.1: facing = lerp_angle(facing, atan2(wish.x, wish.z), minf(1.0, dt * 12.0))
	_draw(dt); was = walker.global_position; _camera(dt)


func _drive(gas: float, side: float, fast: bool, space: bool, dt: float) -> void:
	var top := FAST if fast else TOP
	if space: speed = move_toward(speed, 0.0, 10.0 * dt)
	elif gas > 0.0: speed = move_toward(speed, 0.0, 9.0 * dt) if speed < 0.0 else move_toward(speed, top, (4.5 if speed < top else 3.0) * dt)
	elif gas < 0.0: speed = move_toward(speed, 0.0, 9.0 * dt) if speed > 0.0 else move_toward(speed, -2.0, 2.0 * dt)
	else: speed = move_toward(speed, 0.0, (0.4 + absf(speed) * 0.08) * dt)
	var turn := -side * 2.0 * clampf(speed / 3.0, -1.0, 1.0) * (1.0 - 0.6 * clampf(absf(speed) / FAST, 0.0, 1.0))
	facing = wrapf(facing + turn * dt, -PI, PI); lean = lerpf(lean, clampf(-atan(speed * turn / 9.8), -0.6, 0.6), minf(1.0, dt * 6.0))
	var way := Vector3(sin(facing), 0, cos(facing)); var old := walker.global_position
	if absf(speed) > 0.1 and _ahead(way * signf(speed), 0.95): speed = 0.0
	walker.walk(way * speed, false, dt)
	var got := (walker.global_position - old).dot(way) / dt
	if absf(speed) > 1.0 and absf(got) < absf(speed) * 0.5: speed = got      # ran into something
	if looked > 1.2 and absf(speed) > 1.0: main.yaw = lerp_angle(main.yaw, facing + PI, minf(1.0, dt * 3.0))


## Whether something upright is so near in front of the middle: the body of the walker is much shorter than the scooter.
func _ahead(way: Vector3, far: float) -> bool:
	var a := walker.global_position + Vector3(0, 0.65, 0)
	var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + way * far, 6))
	return not h.is_empty() and absf(h.normal.y) < 0.5


func _draw(dt: float) -> void:
	visible = walker.standing or walker.fall != 0.0 or visible
	var at := walker.global_position; var way := Vector3(sin(facing), 0, cos(facing))
	var moved := Vector2(at.x - was.x, at.z - was.z).length() > 0.2 * dt
	var slope := 0.0
	if riding:
		var f := walker.floor_at(at + way * 0.6 + Vector3(0, 0.6, 0), 2.0); var b := walker.floor_at(at - way * 0.6 + Vector3(0, 0.6, 0), 2.0)
		if f > -INF and b > -INF: slope = clampf(atan((f - b) / 1.2), -0.3, 0.3)
	tilt = lerpf(tilt, slope, minf(1.0, dt * 10.0))
	var base := Basis(Vector3.UP, facing) * Basis(Vector3.RIGHT, -tilt) * Basis(Vector3.BACK, lean if riding else 0.0)
	scooter.visible = riding; scooter.global_transform = Transform3D(base, at)
	figure.global_transform = Transform3D(base, at)
	var pace := 1.0 if Vector2(at.x - was.x, at.z - was.z).length() < 3.0 * dt else 1.7
	skin.set_shader_parameter("pace", pace); skin.set_shader_parameter("grip", 1.0 if riding else 0.0); skin.set_shader_parameter("cap", 0.0 if riding else 1.0)
	var now := sits if riding else stands
	if figure.multimesh.mesh != now: figure.multimesh.mesh = now
	figure.multimesh.set_instance_custom_data(0, Color(19.0, 0.0, 0.02 if moved and not riding else 0.0, 0.0))
	if main.traffic.walkers.size(): skin.set_shader_parameter("night", main.traffic.walkers[0].get_shader_parameter("night"))


func _camera(_dt: float) -> void:
	var cam: Camera3D = main.cam
	var pivot := walker.global_position + Vector3(0, 1.65 if riding else 1.55, 0)
	var want := pivot + cam.basis * Vector3(0, 0.25, (5.0 + absf(speed) * 0.06 if riding else 3.4) * dist)
	var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pivot, want, 2))
	if h: want = pivot + (h.position - pivot) * maxf(0.0, 1.0 - 0.25 / maxf(pivot.distance_to(h.position), 0.01))
	cam.position = want
