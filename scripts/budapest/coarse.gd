## Coarser versions of large meshes for far away (bake_city.gd): corners of one kind within a cell become one, faces that shrink to a line go.
## Four fifths of all triangles in a picture from the air lie beyond 700 m, where a pixel is wider than 0.6 m.
class_name Coarse
extends RefCounted

const FROM := [650.0, 2300.0]      # metres from the nearest point of a mesh
const CELLS := {"road": [1.0, 3.0], "roof": [1.0, 3.0], "props": [0.5, 1.0]}      # props: finer, for bridges hang on thin cables


static func mesh(a: Array, cell: float) -> Array:
	var P: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var C: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray(); var U: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2] if a[Mesh.ARRAY_TEX_UV2] != null else PackedVector2Array()
	var d := {}; var to := PackedInt32Array(); to.resize(P.size()); var keep := PackedInt32Array(); var f := 1.0 / cell; var by_kind := not U.is_empty(); var by_colour := not C.is_empty()
	for i in P.size():
		var p := P[i] * f; var q := 0
		if by_kind: q = int(U[i].y) * 64 + int(U[i].x * 2.0)
		elif by_colour: var c := C[i]; q = (int(c.r * 12.0) * 16 + int(c.g * 12.0)) * 16 + int(c.b * 12.0)
		var k := Vector4i(roundi(p.x), roundi(p.y), roundi(p.z), q); var at: int = d.get(k, -1)
		if at < 0: at = keep.size(); d[k] = at; keep.push_back(i)
		to[i] = at
	var out := PackedInt32Array(); var seen := {}
	for i in range(0, I.size(), 3):
		var x := to[I[i]]; var y := to[I[i + 1]]; var z := to[I[i + 2]]
		if x == y or y == z or x == z: continue
		var lo := mini(x, mini(y, z)); var hi := maxi(x, maxi(y, z)); var t := Vector3i(lo, x + y + z - lo - hi, hi)
		if not seen.has(t): seen[t] = true; out.push_back(x); out.push_back(y); out.push_back(z)
	var b := []; b.resize(Mesh.ARRAY_MAX)
	for j in Mesh.ARRAY_INDEX:
		if a[j] == null: continue
		var src: Variant = a[j]; var w := int(src.size() / P.size()); var dst: Variant = src.duplicate(); dst.resize(keep.size() * w)
		for i in keep.size(): for l in w: dst[i * w + l] = src[keep[i] * w + l]
		b[j] = dst
	b[Mesh.ARRAY_INDEX] = out; return b


## [[mesh, from, to (0: for ever)], …] that take over from m, whose own end is the first `from`; empty if it is not worth it. half: from the middle of its box to a corner
static func levels(m: Mesh, mat: String) -> Array:
	if not CELLS.has(mat) or not m is ArrayMesh or m.get_surface_count() != 1: return []
	var a := m.surface_get_arrays(0); if a[Mesh.ARRAY_INDEX] == null or a[Mesh.ARRAY_INDEX].size() < 900: return []
	var s := m.get_aabb().size; var half := Vector2(s.x, s.z).length() * 0.5; var n: int = a[Mesh.ARRAY_INDEX].size(); var out := []
	for i in 2:
		var b := mesh(a, CELLS[mat][i]); var k: int = b[Mesh.ARRAY_INDEX].size()
		if k > 0.8 * n or k == 0: continue
		var x := ArrayMesh.new(); x.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, m.surface_get_format(0) & ~0x7FFFFFF); a = b; n = k
		if out.size(): out[-1][2] = FROM[i] + half
		out.push_back([x, FROM[i] + half, 0.0])
	return out
