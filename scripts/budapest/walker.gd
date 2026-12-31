## Going on foot. What stands within reach is solid as it is drawn: ground, streets, walls, stairs, bridges, fences, monuments. Their
## triangles are sorted into squares on a worker thread when a mesh comes near, and only the squares round the walker become collision
## shapes: large shapes take the physics engine up to 0.1 s. Trunks, posts, benches, kiosks and parked cars within a few steps are solid
## too, as cylinders and boxes. Gates and shelters stand open; bushes, moving cars and people are not solid.
class_name Walker
extends CharacterBody3D

const EYE := 1.68
const STEP := 0.5          # highest step the foot climbs; the body floats this far above the ground
const CELL := 25.0
const AHEAD := 45.0          # meshes are read this far ahead, one per frame
const DROP := 110.0
const PASS := ["names", "plates", "lanes", "wire", "cornice", "shops", "horizon", "outblock", "outhouse", "dist"]      # drawn, but not in the way
const OPEN := ["blooms", "xm_", "shelter", "gate", "boomup", "hide", "pavilion", "metrostair", "stall", "cyclegate", "cafe", "wirelamp", "polelamp", "catmast", "gant", "pylon", "chimney", "dormer", "vent", "lift", "turret", "fan", "waycross"]      # to walk through or under, or on roofs
const NEAR_BY := 9.0
var city: CityTiles
var on := false
var fall := 0.0
var standing := false
var shapes := {}           # [mesh instance id, square] -> StaticBody3D
var soups := {}            # mesh instance id -> {task, cells: square -> triangles}
var spent := 0             # longest time a shape took, microseconds
var full := Vector3(INF, 0, INF)
var posts := {}            # place in centimetres -> StaticBody3D
var sizes := {}            # kind -> box round its part between 0.2 and 1.9 m, or one without volume
var looked := Vector3(INF, 0, INF)


func setup(c: CityTiles) -> void:
	city = c; motion_mode = MOTION_MODE_FLOATING; collision_layer = 0; collision_mask = 6; top_level = true
	var cs := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = 0.3; cap.height = 1.3; cs.shape = cap; cs.position.y = STEP + 0.65; add_child(cs)


## Puts the walker on the highest floor under p.
func enter(p: Vector3) -> void:
	on = true; fall = 0.0; global_position = p; _gather(p, true); await get_tree().physics_frame; await get_tree().physics_frame
	global_position.y = floor_at(Vector3(p.x, p.y, p.z), 2000.0); standing = true
func leave() -> void:
	on = false
	for k: Array in shapes: shapes[k].queue_free()
	for id: int in soups: _wait(soups[id])
	shapes.clear(); soups.clear(); full = Vector3(INF, 0, INF)
	for k: Vector3i in posts: posts[k].queue_free()
	posts.clear(); looked = full


static func is_solid(node: String) -> bool:
	return node.ends_with("_0") and not OPEN.any(func(k: String) -> bool: return node.begins_with(k) and not node.begins_with("liftout"))
static func sort_in(kit: Dictionary, kind: String, m: Mesh, r: PackedFloat32Array) -> void:      # on a loading thread
	# of: [kind, mesh, rows of 16 numbers]; at: square of 9 m -> which of them, where in its rows, and so on. A list for every lamp and car took 200 bytes instead of 8.
	if kit.is_empty(): kit.of = []; kit.at = {}
	var at: Dictionary = kit.at; var n: int = kit.of.size(); kit.of.push_back([kind, m, r])
	for i in range(0, r.size(), 16):
		var k := Vector2i(floori(r[i + 3] / NEAR_BY), floori(r[i + 11] / NEAR_BY))
		if not at.has(k): at[k] = PackedInt32Array()
		at[k].push_back(n); at[k].push_back(i)
## What of a model is at the height of a body.
static func _slice(m: Mesh) -> AABB:
	var f := m.get_faces(); var lo := Vector3.ONE * INF; var hi := -lo; const A := 0.2; const B := 1.9
	for i in f.size():
		var p := f[i]; var q := f[i + 1 if i % 3 < 2 else i - 2]
		if maxf(p.y, q.y) < A or minf(p.y, q.y) > B: continue
		for y: float in [clampf(p.y, A, B), clampf(q.y, A, B)]:
			var r := p.lerp(q, (y - p.y) / (q.y - p.y)) if absf(q.y - p.y) > 0.001 else p
			lo = lo.min(r); hi = hi.max(r)
	return AABB(lo, hi - lo) if hi.x > lo.x else AABB()
func _posts(p: Vector3) -> void:
	if p.distance_squared_to(looked) < 2.25: return
	looked = p
	for k: Vector3i in posts.keys(): if Vector3(k).distance_to(p * 100.0) > (NEAR_BY + 5.0) * 100.0: posts[k].queue_free(); posts.erase(k)
	var mid := Vector2i(floori(p.x / NEAR_BY), floori(p.z / NEAR_BY)); var fresh := false
	for l: Dictionary in city.kits.values():
		if l.is_empty(): continue
		for n in 9:
			var a: PackedInt32Array = l.at.get(mid + Vector2i(n % 3 - 1, n / 3 - 1), PackedInt32Array())
			for j in range(0, a.size(), 2):
				var e: Array = l.of[a[j]]; var r: PackedFloat32Array = e[2]; var i := a[j + 1]
				if absf(r[i + 3] - p.x) > NEAR_BY or absf(r[i + 11] - p.z) > NEAR_BY or absf(r[i + 7] - p.y) > 2.5: continue
				if r[i + 15] >= 1.0 and VehicleKit.away(r[i + 15]): continue
				if not sizes.has(e[0]):      # measuring a model takes some milliseconds: one a frame
					if fresh: looked = Vector3(INF, 0, INF); continue
					sizes[e[0]] = _slice(e[1]); fresh = true
				if sizes[e[0]].size != Vector3.ZERO: _post(p, Transform3D(Basis(Vector3(r[i], r[i + 4], r[i + 8]), Vector3(r[i + 1], r[i + 5], r[i + 9]), Vector3(r[i + 2], r[i + 6], r[i + 10])), Vector3(r[i + 3], r[i + 7], r[i + 11])), sizes[e[0]])
	var nat := city.nature; var c := Vector2i(floori(p.x / nat.cell), floori(p.z / nat.cell)); var s := ceili(NEAR_BY / nat.cell)
	for t: Dictionary in nat.tiles.values():
		for x in range(c.x - s, c.x + s + 1):
			for y in range(c.y - s, c.y + s + 1):
				var r: PackedFloat32Array = t.get(Vector2i(x, y), PackedFloat32Array())
				for i in range(0, r.size(), 16):
					var sp := int(r[i + 12] + 0.5) / TreeKit.SHAPES
					if sp == TreeKit.SHRUB or absf(r[i + 3] - p.x) > NEAR_BY or absf(r[i + 11] - p.z) > NEAR_BY: continue
					var w: float = TreeKit.SPECIES[sp][5] * r[i + 5] * 1.1; _post(p, Transform3D(Basis.IDENTITY, Vector3(r[i + 3], r[i + 7], r[i + 11])), AABB(Vector3(-w, 0.2, -w), Vector3(2.0 * w, 1.7, 2.0 * w)))
func _post(p: Vector3, at: Transform3D, z: AABB) -> void:
	var k := Vector3i(at.origin * 100.0)
	if posts.has(k): return
	var big := at.basis.get_scale().x; var size := z.size * big; size.y = maxf(z.end.y * big, 1.0); var mid := z.get_center() * big; mid.y = size.y * 0.5; var turn := at.basis.orthonormalized(); var here := turn.inverse() * (p - at.origin) - mid
	if absf(here.x) < size.x * 0.5 + 0.35 and absf(here.z) < size.z * 0.5 + 0.35: return      # one stands in it: solid as soon as one has stepped out
	var cs := CollisionShape3D.new()
	if maxf(size.x, size.z) < 0.7: var cy := CylinderShape3D.new(); cy.radius = maxf(maxf(size.x, size.z) * 0.5, 0.05); cy.height = size.y; cs.shape = cy
	else: var bx := BoxShape3D.new(); bx.size = size.max(Vector3.ONE * 0.08); cs.shape = bx
	var body := StaticBody3D.new(); body.collision_layer = 4; body.collision_mask = 0; body.add_child(cs); add_sibling(body); body.global_transform = Transform3D(turn, at.origin + turn * mid); posts[k] = body


func _wait(o: Dictionary) -> void:
	if o.task >= 0: WorkerThreadPool.wait_for_task_completion(o.task); o.task = -1
static func _sort(f: PackedVector3Array, o: Dictionary) -> void:      # on a worker thread
	var cells := {}
	for i in range(0, f.size(), 3):
		var lo := f[i].min(f[i + 1]).min(f[i + 2]); var hi := f[i].max(f[i + 1]).max(f[i + 2])
		for x in range(floori(lo.x / CELL), floori(hi.x / CELL) + 1):
			for z in range(floori(lo.z / CELL), floori(hi.z / CELL) + 1):
				var k := Vector2i(x, z)
				if not cells.has(k): cells[k] = PackedVector3Array()
				cells[k].append(f[i]); cells[k].append(f[i + 1]); cells[k].append(f[i + 2])
	o.cells = cells


func _gather(p: Vector3, all := false) -> void:
	var t := Time.get_ticks_usec()
	if all or p.distance_squared_to(full) > 9.0: _read(p, all)
	var mid := Vector2i(floori(p.x / CELL), floori(p.z / CELL)); var made := 0
	for k: Array in shapes.keys(): if not soups.has(k[0]) or maxi(absi(k[1].x - mid.x), absi(k[1].y - mid.y)) > 2: shapes[k].queue_free(); shapes.erase(k)
	for r in 2:      # the walker's own square first
		for id: int in soups:
			var o: Dictionary = soups[id]
			if o.task >= 0:
				if not all and not WorkerThreadPool.is_task_completed(o.task): continue
				_wait(o)
			for x in range(-r, r + 1):
				for z in range(-r, r + 1):
					var c := mid + Vector2i(x, z); var k := [id, c]
					if shapes.has(k) or not o.cells.has(c): continue
					if not all and r > 0 and made >= 2: continue
					var sh := ConcavePolygonShape3D.new(); sh.set_faces(o.cells[c]); sh.backface_collision = true; made += 1
					var body := StaticBody3D.new(); body.collision_layer = 2; body.collision_mask = 0; var cs := CollisionShape3D.new(); cs.shape = sh; body.add_child(cs); add_sibling(body); shapes[k] = body
	if not all: spent = maxi(spent, Time.get_ticks_usec() - t)


func _read(p: Vector3, all: bool) -> void:
	var q := Vector2(p.x, p.z); var want := []; var keep := {}
	for region in city.get_children():
		if not region is Node3D or not region.visible: continue
		for m in region.get_children():
			if not m is MeshInstance3D or not m.visible or m.visibility_range_begin > 0.0 or m.mesh == null or (m.name as String).get_slice("_", 0).rstrip("0123456789") in PASS: continue
			var b: AABB = m.global_transform * m.get_aabb(); var lo := Vector2(b.position.x, b.position.z); var d := q.distance_to(q.clamp(lo, lo + Vector2(b.size.x, b.size.z))); var id: int = m.get_instance_id()
			if d < DROP: keep[id] = true
			if d < AHEAD and not soups.has(id): want.push_back([d, m])
	for id: int in soups.keys(): if not keep.has(id): _wait(soups[id]); soups.erase(id)
	want.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for i in (want.size() if all else mini(1, want.size())):
		var m: MeshInstance3D = want[i][1]; var f: PackedVector3Array = m.global_transform * m.mesh.get_faces(); var o := {"cells": {}, "task": -1}; soups[m.get_instance_id()] = o; o.task = WorkerThreadPool.add_task(_sort.bind(f, o), false, "solid ground")
	if want.size() <= 1: full = p


func _exit_tree() -> void:
	for id: int in soups: _wait(soups[id])


## Height of the floor under a place, looked for from `p.y` down; the bare ground where nothing is drawn.
func floor_at(p: Vector3, deep := 3.0) -> float:
	var best := -INF; var space := get_world_3d().direct_space_state
	for o: Vector2 in [Vector2.ZERO, Vector2(0.18, 0), Vector2(-0.18, 0), Vector2(0, 0.18), Vector2(0, -0.18)]:
		var a := p + Vector3(o.x, 0, o.y); var h := space.intersect_ray(PhysicsRayQueryParameters3D.create(a, a - Vector3(0, deep, 0), 2))
		if h: best = maxf(best, h.position.y)
	var g := city.height(p.x, p.z)
	return best if best > -INF else (g if g <= p.y + STEP else -INF)


## wish: direction and speed over the ground, metres per second. Returns where the eyes are.
func walk(wish: Vector3, jump: bool, dt: float) -> Vector3:
	dt = minf(dt, 0.1); _gather(global_position); _posts(global_position); var old := global_position
	var way := Vector3(wish.x, 0, wish.z) * dt
	for i in 4:      # along the wall when one is in the way
		var c := move_and_collide(way)
		if c == null: break
		var n := c.get_normal(); n.y = 0.0; way = c.get_remainder()
		if n.length() > 0.05: way = way.slide(n.normalized())
		way.y = 0.0
	global_position.y = old.y
	var under := floor_at(global_position + Vector3(0, STEP + 0.05, 0), STEP + 3.0)
	if under < 0.05 and under > -INF: global_position = old; under = floor_at(old + Vector3(0, STEP + 0.05, 0), STEP + 3.0)      # the river
	if standing and jump: fall = 3.4; standing = false
	if standing and under > old.y - STEP: global_position.y = lerpf(old.y, under, minf(1.0, dt * 14.0)) if absf(under - old.y) > 0.04 else under      # steps are taken smoothly
	else:
		fall -= 9.8 * dt; global_position.y += fall * dt; standing = false
		if under > -INF and global_position.y <= under: global_position.y = under; fall = 0.0; standing = true
		elif global_position.y < city.height(global_position.x, global_position.z) - 12.0: global_position.y = city.height(global_position.x, global_position.z); fall = 0.0; standing = true      # fell through a gap
	return global_position + Vector3(0, EYE, 0)
