## Hands instance buffers to the graphics card without a hitch: the buffer only ever grows, and the batch has fixed
## bounds, because otherwise Godot works out the bounds of every instance on the main thread at each hand-over.
class_name Stream
extends RefCounted

const WORLD := AABB(Vector3(-12000, -50, -9000), Vector3(24000, 900, 18000))


static var batches: Array[WeakRef] = []; static var moved := Vector3.ZERO
static func fixed(mm: MultiMesh) -> MultiMesh: mm.custom_aabb = AABB(WORLD.position + moved, WORLD.size); batches.push_back(weakref(mm)); return mm
static func holder(mi: MultiMeshInstance3D) -> MultiMeshInstance3D: mi.custom_aabb = AABB(WORLD.position + moved, WORLD.size); batches.push_back(weakref(mi)); return mi


## The bounds go along with the camera in big steps, so that they hold for the whole city.
static func follow(cam: Vector3) -> void:
	var m := Vector3(snappedf(cam.x, 16000.0), 0, snappedf(cam.z, 12000.0))
	if m == moved: return
	moved = m
	for w in batches: if w.get_ref(): w.get_ref().custom_aabb = AABB(WORLD.position + m, WORLD.size)


## Places with finer ground than the 12.5 m grid (tools/budapest/windows.json). Each has data/<name>.json (x0, z0, x1, z1 on lines of the
## coarse grid, nx, nz, cell), <name>_h.bin, <name>.png and, if there is rock, <name>_rock_v.bin and _rock_c.bin.
static func windows() -> Array: return JSON.parse_string(FileAccess.get_file_as_string("res://tools/budapest/windows.json"))


## Height on a grid of ground levels: m has x0, z0, cell, nx, nz.
static func grid(m: Dictionary, h: PackedFloat32Array, x: float, z: float) -> float:
	var nx := int(m.nx); var u := clampf((x - m.x0) / m.cell, 0, nx - 1.001); var v := clampf((z - m.z0) / m.cell, 0, m.nz - 1.001)
	var i := int(u); var j := int(v); u -= i; v -= j; var a := h[j * nx + i]; var b := h[j * nx + i + 1]; var c := h[(j + 1) * nx + i]; var d := h[(j + 1) * nx + i + 1]
	return a + (b - a) * u + (c - a) * v if u + v <= 1.0 else d + (c - d) * (1.0 - u) + (b - d) * (1.0 - v)


static func give(mm: MultiMesh, b: PackedFloat32Array) -> void:
	var n := b.size() / 16
	if n == 0: mm.visible_instance_count = 0; return
	if mm.instance_count < n: mm.instance_count = int(n * 1.25) + 64
	b.resize(mm.instance_count * 16); mm.buffer = b; mm.visible_instance_count = n
