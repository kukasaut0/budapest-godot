## Bakes one region into tiles that city_tiles.gd loads by distance:
##   godot --headless --path . -s scripts/budapest/bake_city.gd [-- <data folder> <city folder>]
## Without arguments the core, data/ into city/core/; with them a block of blocks.py. Written files:
##   base.scn       always loaded: horizon, bridges, water, and a coarse stand-in ("dist") for each tile
##   <i>_<j>.mid.scn   1 km tile: ground, streets, walls, roofs, distant trees; loaded within a few kilometres
##   <i>_<j>.near.scn  what is only drawn close by, with wall records, trees and walks as metadata
##   region.res     heights.   pics.res: a block's pictures of the ground and of its signs, loaded only near it (1.8 GB for all).   city/kit/ holds the models all tiles share.
extends SceneTree

const CHUNK := 500.0
const TILE := 1000.0
const NEAR := 1000.0      # what is drawn no further than this goes into the near tile; city_tiles.gd loads those a little earlier
var meta: Dictionary
var hgt: PackedFloat32Array
var windows := []      # the same with heights, for region.res
var surf := {}      # "layer|chunk" -> {v, c, uv, uv2}
var ready := {}     # "layer|chunk" -> [finished meshes]
var roots := {}     # "base", "<i>_<j>.mid", "<i>_<j>.near" -> Node3D
var core := true
var data := "res://data/"
var out := "res://city/core/"
var fine := {}      # name of a window with finer ground -> its rectangle; the coarse ground is left out there
var kits := {}      # model name -> mesh saved in city/kit


func _init() -> void:
	var t0 := Time.get_ticks_msec(); var args := OS.get_cmdline_user_args()
	if args.size() > 1: core = false; data = args[0].trim_suffix("/") + "/"; out = args[1].trim_suffix("/") + "/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out)); DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://city/kit"))
	meta = _json("meta"); hgt = _bin("height").to_float32_array(); _root("base")
	if core: for e: Dictionary in Stream.windows(): var j: Dictionary = _json(e.name); fine[e.name] = Rect2(j.x0, j.z0, j.x1 - j.x0, j.z1 - j.z0)
	_terrain(); _buildings(); print("buildings %d ms" % (Time.get_ticks_msec() - t0))
	if core:
		for f: String in fine: _hill(f)
		_outskirts(); _outhouses(); _raw("villas", "props"); _raw("villas_small", "props#small"); _raw("villas_coarse", "props#coarse"); _raw("villas_thin", "props#thin"); _raw("villafine", "props#near"); _raw("outblock", "outblock#base")
	_roads(); _rails(); _packed("street", "road", false)
	if core: _packed("lanes", "road", false)      # small ways and platforms; in a block they are part of the street mesh
	_packed("fence", "fence", true); _packed("shops", "shops", false); _packed("names", "names", false); _skins(); _instances(); _cables(); _raw("props", "props#base"); _raw("monuments", "props"); for n: String in ["props", "monuments"]: _raw(n + "_small", "props#small"); _raw(n + "_coarse", "props#coarse")
	_raw("flyover", "props"); _raw("grounds", "props#near"); _raw("streams", "props"); _raw("subways", "props"); _raw("subrails", "props#thin"); _raw("solar", "props"); _raw("murals", "props"); _raw("crags", "props"); _raw("passages", "props"); _raw("monuments_thin", "props#thin"); _raw("monfine", "props#near"); _raw("lakes", "water#base"); _trees(); _walks()
	_flush(); quit(_save(t0))


func _save(t0: int) -> int:
	var dir := ProjectSettings.globalize_path(out); var err := OK; var n := 0; var tiles := {}
	for k: String in roots: if k != "base": var id := k.get_slice(".", 0); tiles[id] = tiles.get(id, 0) | (1 if k.ends_with("mid") else 2)
	for f in DirAccess.get_files_at(dir): if f.ends_with(".scn") and not roots.has(f.trim_suffix(".scn")): DirAccess.remove_absolute(dir + f)      # tiles of an earlier bake
	for k: String in roots:
		var ps := PackedScene.new(); err = maxi(err, ps.pack(roots[k])); err = maxi(err, ResourceSaver.save(ps, out + k + ".scn", ResourceSaver.FLAG_COMPRESS)); n += roots[k].get_child_count(); roots[k].free()
	var r := Resource.new(); r.set_meta("h", hgt); r.set_meta("info", meta); r.set_meta("tiles", tiles); r.set_meta("windows", windows)
	if beyond.size(): r.set_meta("beyond", beyond)
	if not core:
		var pics := Resource.new()
		for f: String in ["ground", "names", "plates"]:
			var im := Image.load_from_file(_path(f + ".png")); im.convert(Image.FORMAT_RGBA8 if f == "ground" else Image.FORMAT_L8)
			if f == "ground": var small: Image = im.duplicate(); small.resize(maxi(im.get_width() / 4, 1), maxi(im.get_height() / 4, 1), Image.INTERPOLATE_TRILINEAR); small.generate_mipmaps(); r.set_meta("ground_far", small)
			im.generate_mipmaps(); pics.set_meta(f, im)
		err = maxi(err, ResourceSaver.save(pics, out + "pics.res", ResourceSaver.FLAG_COMPRESS))
	err = maxi(err, ResourceSaver.save(r, out + "region.res", ResourceSaver.FLAG_COMPRESS))
	if core:
		FileAccess.open("res://city/meta.json", FileAccess.WRITE).store_string(JSON.stringify(meta))
	if lost: print("polygons that could not be filled ", lost)
	print("saved err=%d nodes=%d files=%d %d ms" % [err, n, roots.size() + 1, Time.get_ticks_msec() - t0]); return err


func _root(k: String) -> Node3D:
	if not roots.has(k): roots[k] = Node3D.new(); roots[k].name = "T"
	return roots[k]
func _id(x: float, z: float) -> String: return "%d_%d" % [floori(x / TILE), floori(z / TILE)]
func _own(n: Node3D, level: String, x := 0.0, z := 0.0) -> void:      # level: base, mid or near
	var t := _root("base" if level == "base" else _id(x, z) + "." + level); t.add_child(n); n.owner = t


## Models are saved once, not again in every tile. The core makes all of its own anew; what stands only in blocks is made anew when a script that draws models is younger.
var drawn := 0      # when those scripts were last changed
func _kit(n: String, make: Callable) -> Mesh:
	if not kits.has(n):
		var f := "res://city/kit/%s.res" % n
		if drawn == 0: for s: String in ["prop_kit", "vehicle_kit", "tree_kit", "bake_city"]: drawn = maxi(drawn, FileAccess.get_modified_time("res://scripts/budapest/%s.gd" % s))
		if core or not ResourceLoader.exists(f) or FileAccess.get_modified_time(f) < drawn: var m: Mesh = make.call(); ResourceSaver.save(m, f, ResourceSaver.FLAG_COMPRESS); m.take_over_path(f); kits[n] = m
		else: kits[n] = load(f)
	return kits[n]


func _path(n: String) -> String: return ProjectSettings.globalize_path(data + n)
func _json(n: String) -> Variant: return JSON.parse_string(FileAccess.get_file_as_string(_path(n + ".json")))
func _bin(n: String) -> PackedByteArray:      # plain, or packed by meshio.py
	var b := FileAccess.get_file_as_bytes(_path(n + ".bin"))
	if b.size() > 12 and b.decode_u32(0) == 0x315A5042 and b.decode_u64(4) == 0: return PackedByteArray()      # nothing of this kind in the block
	return b.slice(12).decompress(b.decode_u64(4), FileAccess.COMPRESSION_DEFLATE) if b.size() > 12 and b.decode_u32(0) == 0x315A5042 else b
func _mat(n: String) -> Material: return load("res://assets/budapest/%s.tres" % n)


## The sights with photographs have up to 170,000 triangles and are seen from all over the city; railings, yards, rocks and hills are drawn far, too: the engine then draws fewer of them by itself, the farther away the fewer.
func _lighter(m: Mesh) -> Mesh:
	if not m is ArrayMesh or m.get_surface_count() == 0 or m.surface_get_array_index_len(0) < 3000: return m
	var im := ImporterMesh.new()
	for i in m.get_surface_count(): im.add_surface(m.surface_get_primitive_type(i), m.surface_get_arrays(i), [], {}, null, "", m.surface_get_format(i) & ~0x7FFFFFF)
	im.generate_lods(60.0, 25.0, []); var x := im.get_mesh(); x.custom_aabb = (m as ArrayMesh).custom_aabb; return x


var spans_at := {}      # bounds of the small pieces of a square of 250 m: near and far version share them, so that they change places at the same distance
func _node(m: Mesh, mat: String, nm: String, shadow := true, level := "mid", vis := 0.0, from := 0.0) -> void:
	if mat.begins_with("skin_") or mat == "props" or fine.has(mat): m = _lighter(m)
	var mi := MeshInstance3D.new()
	mi.mesh = m; mi.name = nm; mi.material_override = _mat(mat)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_STATIC if mat in ["facade", "roof", "terrain", "road", "props"] or mat.begins_with("skin_") or fine.has(mat) else GeometryInstance3D.GI_MODE_DYNAMIC
	if vis > 0.0: mi.visibility_range_end = vis
	if from > 0.0: mi.visibility_range_begin = from
	if "_small_" in nm or "_coarse_" in nm: mi.custom_aabb = spans_at[nm.get_slice("_", 2) + "_" + nm.get_slice("_", 3)]
	var c := m.get_aabb().get_center(); var ks := nm.split("_")
	if ks.size() >= 3 and mat not in ["terrain", "horizon"] and not fine.has(mat): c = (Vector3(int(ks[-2]), 0, int(ks[-1])) + Vector3(0.5, 0, 0.5)) * (CHUNK * 0.5 if mat == "shops" or "_near_" in nm or "_eaves_" in nm or "_small_" in nm or "_coarse_" in nm else CHUNK)      # by its chunk, not by what sticks out of it
	_own(mi, level, c.x, c.z)
	if vis > 0.0 or from > 0.0: return
	for e: Array in Coarse.levels(m, mat):      # what takes over farther away
		if mi.visibility_range_end == 0.0: mi.visibility_range_end = e[1]
		var q := MeshInstance3D.new(); q.mesh = e[0]; q.name = "afar%d_%s" % [int(e[1]), nm]; q.material_override = mi.material_override; q.cast_shadow = mi.cast_shadow if e[1] < 1600.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.gi_mode = mi.gi_mode; q.visibility_range_begin = e[1]; q.visibility_range_end = e[2]; _own(q, level, c.x, c.z)


func _s(layer: String, p: Vector3) -> Dictionary:
	var k := "%s|%d_%d" % [layer, floori(p.x / CHUNK), floori(p.z / CHUNK)]
	if not surf.has(k):
		surf[k] = {"v": PackedVector3Array(), "c": PackedColorArray(), "uv": PackedVector2Array(), "uv2": PackedVector2Array()}
	return surf[k]


func _flush() -> void:
	for k: String in surf:
		var o: Dictionary = surf[k]
		if o.v.is_empty(): continue
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = o.v
		if o.c.size(): a[Mesh.ARRAY_COLOR] = o.c
		if o.uv.size():
			a[Mesh.ARRAY_TEX_UV] = o.uv
			if o.uv2.size(): a[Mesh.ARRAY_TEX_UV2] = o.uv2
		var st := SurfaceTool.new(); st.create_from_arrays(a); st.index(); st.optimize_indices_for_cache(); _layer(k, st.commit())      # share vertices
	for k: String in ready:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for m: Mesh in ready[k]: st.append_from(m, 0, Transform3D.IDENTITY)
		st.optimize_indices_for_cache(); _layer(k, st.commit())


func _layer(k: String, m: Mesh) -> void:
	var layer := k.get_slice("|", 0); var nm := k.replace("|", "_").replace("#", "_")
	if layer.ends_with("#near"): _node(m, layer.get_slice("#", 0), nm, false, "near", 440.0); return      # small pieces of monuments
	if layer.ends_with("#eaves"): _node(m, layer.get_slice("#", 0), nm, true, "near", 480.0); return
	if layer.ends_with("#yard"): _node(m, layer.get_slice("#", 0), nm, true, "near", 900.0); return      # galleries
	if layer.ends_with("#thin"): _node(m, layer.get_slice("#", 0), nm, true, "near", 820.0); return      # slivers of monuments and villas
	if layer.ends_with("#small"): _node(m, layer.get_slice("#", 0), nm, true, "near", 800.0); return      # pieces under 1.5 m, meshio.py
	if layer.ends_with("#coarse"): _node(m, layer.get_slice("#", 0), nm, false, "mid", 0.0, 800.0); return      # and what stands for them farther away
	if layer.ends_with("#base"): layer = layer.get_slice("#", 0); _node(m, layer, nm, layer == "props", "base"); return
	_node(m, layer, nm, layer in ["roof", "props"])


## A window with finer ground: the mesh in blocks, and rock faces if there are any.
func _hill(f: String) -> void:
	var j: Dictionary = _json(f); var nx := int(j.nx); var nz := int(j.nz); var c := float(j.cell); var h := _bin(f + "_h").to_float32_array(); const N := 100
	windows.push_back({"name": f, "info": j, "h": h})
	for cz in range(0, nz - 1, N):
		for cx in range(0, nx - 1, N):
			var w := mini(N, nx - 1 - cx); var d := mini(N, nz - 1 - cz); var v := PackedVector3Array(); var nn := PackedVector3Array(); var idx := PackedInt32Array(); var col := PackedColorArray()
			for z in d + 1:
				for x in w + 1:
					var gx := cx + x; var gz := cz + z; var x0 := maxi(gx - 1, 0); var x1 := mini(gx + 1, nx - 1); var z0 := maxi(gz - 1, 0); var z1 := mini(gz + 1, nz - 1)
					v.push_back(Vector3(j.x0 + gx * c, h[gz * nx + gx], j.z0 + gz * c)); nn.push_back(Vector3((h[gz * nx + x0] - h[gz * nx + x1]) / (x1 - x0), c, (h[z0 * nx + gx] - h[z1 * nx + gx]) / (z1 - z0)).normalized()); col.push_back(Color(0.7, 0.7, 0.7, 0.0))
			for z in d:
				for x in w: var a := z * (w + 1) + x; idx.append_array([a, a + 1, a + w + 1, a + 1, a + w + 2, a + w + 1])
			var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = nn; arr[Mesh.ARRAY_INDEX] = idx; arr[Mesh.ARRAY_COLOR] = col
			var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); _node(m, f, f + "_%d_%d" % [cx, cz])
	if not FileAccess.file_exists(_path(f + "_rock_v.bin")): return
	var rv := _bin(f + "_rock_v").to_float32_array(); var rc := _bin(f + "_rock_c").to_float32_array(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in rv.size() / 3: st.set_smooth_group(0); st.set_color(Color(rc[i * 4], rc[i * 4 + 1], rc[i * 4 + 2], rc[i * 4 + 3])); st.add_vertex(Vector3(rv[i * 3], rv[i * 3 + 1], rv[i * 3 + 2]))
	st.generate_normals(); st.index(); _node(st.commit(), f, f + "_rock")


var cut_cells := {}      # ground cells opened for underpasses, dips.py
var cut_open: Array[PackedVector2Array] = []
func _cuts() -> void:
	var q := _json("cuts") as Dictionary
	for e: Array in q.cells: cut_cells[Vector2i(int(e[0]), int(e[1]))] = true
	for e: Array in q.open:
		var p := PackedVector2Array()
		for i in range(0, e.size(), 2): p.push_back(Vector2(e[i], e[i + 1]))
		cut_open.push_back(p)
	var t: Array = q.tri; var by := {}; var c := float(meta.cell)
	for i in range(0, t.size(), 9):
		var k := Vector2i(floori((t[i] + t[i + 3] + t[i + 6]) / 3.0 / CHUNK), floori((t[i + 2] + t[i + 5] + t[i + 8]) / 3.0 / CHUNK)); var st: SurfaceTool = by.get(k)
		if not st: st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); by[k] = st
		for j in range(i, i + 9, 3): st.set_normal(Vector3(_ground(t[j] - c, t[j + 2]) - _ground(t[j] + c, t[j + 2]), 2.0 * c, _ground(t[j], t[j + 2] - c) - _ground(t[j], t[j + 2] + c)).normalized()); st.add_vertex(Vector3(t[j], t[j + 1], t[j + 2]))
	for k: Vector2i in by: by[k].index(); _node(by[k].commit(), "terrain", "terrain_cut_%d_%d" % [k.x, k.y])
## A piece of a road surface cut along the grid of the ground where that bends, or it would show through (drape.py does the same for pavements).
func _drape(q: PackedVector2Array, parts: Array) -> Array:
	var y := [_ground(q[0].x, q[0].y), _ground(q[1].x, q[1].y), _ground(q[2].x, q[2].y), _ground(q[3].x, q[3].y)]; var bent := false
	for t: Array in [[1, 2, 0.5, 0.01], [1, 2, 0.25, 0.01], [1, 2, 0.75, 0.01], [3, 0, 0.5, 0.01], [3, 0, 0.25, 0.01], [3, 0, 0.75, 0.01], [0, 1, 0.5, 0.05], [2, 3, 0.5, 0.05], [0, 2, 0.5, 0.05], [0, 2, 0.25, 0.05], [0, 2, 0.75, 0.05]]:      # strict at the ends, where the next piece must do the same
		var p := q[t[0]].lerp(q[t[1]], t[2]); bent = bent or absf(_ground(p.x, p.y) - lerpf(y[t[0]], y[t[1]], t[2])) > t[3]
	if not bent: return parts
	var lo := q[0]; var hi := q[0]; var out := []; var c: float = meta.cell; var o := Vector2(meta.x0, meta.z0)
	for v in q: lo = lo.min(v); hi = hi.max(v)
	for j in range(floori((lo.y - o.y) / c), floori((hi.y - o.y) / c) + 1):
		for i in range(floori((lo.x - o.x) / c), floori((hi.x - o.x) / c) + 1):
			var a := o + Vector2(i, j) * c; var b := a + Vector2(c, 0); var d := a + Vector2(0, c)
			for half: PackedVector2Array in [PackedVector2Array([a, b, d]), PackedVector2Array([a + Vector2(c, c), d, b])]:
				for p: PackedVector2Array in parts: out.append_array(Geometry2D.intersect_polygons(p, half))
	return out
## Corners of the triangles of a polygon, counted from its first point: thousands of metres from the middle of the city the products of the coordinates
## have no digits left for a few square metres, and Godot finds no area and gives nothing back - a hole in the street.
var lost := 0
func _tris(q: PackedVector2Array) -> PackedInt32Array:
	var p := PackedVector2Array(); var area := 0.0
	for v in q: p.push_back(v - q[0])
	var t := Geometry2D.triangulate_polygon(p)
	if t.is_empty() and p.size() > 2:
		for i in p.size(): area += p[i].cross(p[(i + 1) % p.size()]) * 0.5
		if absf(area) > 0.001: lost += 1
	return t
func _uncut(q: PackedVector2Array) -> Array:      # what the openings leave of a polygon
	var left := [q]; var lo := q[0]; var hi := q[0]
	for v in q: lo = lo.min(v); hi = hi.max(v)
	for p in cut_open:
		var a := p[0]; var b := p[0]
		for v in p: a = a.min(v); b = b.max(v)
		if a.x > hi.x or b.x < lo.x or a.y > hi.y or b.y < lo.y: continue
		var next := []
		for l: PackedVector2Array in left:
			var rest := Geometry2D.clip_polygons(l, p)
			if rest.any(func(r: PackedVector2Array) -> bool: return Geometry2D.is_polygon_clockwise(r) != Geometry2D.is_polygon_clockwise(rest[0])):      # the opening lies wholly inside: cut the piece in two through it
				var m := (a.x + b.x) * 0.5
				for h: PackedVector2Array in [PackedVector2Array([Vector2(lo.x - 1, lo.y - 1), Vector2(m, lo.y - 1), Vector2(m, hi.y + 1), Vector2(lo.x - 1, hi.y + 1)]), PackedVector2Array([Vector2(m, lo.y - 1), Vector2(hi.x + 1, lo.y - 1), Vector2(hi.x + 1, hi.y + 1), Vector2(m, hi.y + 1)])]:
					for part in Geometry2D.intersect_polygons(l, h): next.append_array(Geometry2D.clip_polygons(part, p))
			else: next.append_array(rest)
		left = next
	return left
func _in_cut(x: float, z: float) -> bool: return cut_open.any(func(p: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(Vector2(x, z), p))


func _terrain() -> void:
	_cuts()
	var c := float(meta.cell); var W: Array = [meta.x0, meta.z0, meta.x0 + (int(meta.nx) - 1) * c, meta.z0 + (int(meta.nz) - 1) * c] if core else meta.world; var xs := _lines(W[0], W[2], meta.x0, c); var zs := _lines(W[1], W[3], meta.z0, c); const N := 50
	for cz in range(0, zs.size() - 1, N):
		for cx in range(0, xs.size() - 1, N):
			var x := xs.slice(cx, cx + N + 1); var z := zs.slice(cz, cz + N + 1); var nm := "terrain_%d_%d" % [cx, cz]; var m := _patch(x, z, 0.0, true)
			if m: _node(m, "terrain", nm)
			var mid := Vector2((x[0] + x[-1]) * 0.5, (z[0] + z[-1]) * 0.5); _dist(_patch(_half(x), _half(z), 14.0), "terrain", nm, mid.x, mid.y)
func _lines(a: float, b: float, o: float, c: float) -> PackedFloat64Array:      # grid lines between a and b, and both ends
	var l := PackedFloat64Array([a]); var k := floori((a - o) / c + 0.001) + 1
	while o + k * c < b - 0.01: l.push_back(o + k * c); k += 1
	l.push_back(b); return l
func _half(l: PackedFloat64Array) -> PackedFloat64Array:
	var h := PackedFloat64Array()
	for i in l.size(): if i % 2 == 0 or i == l.size() - 1: h.push_back(l[i])
	return h
func _patch(xs: PackedFloat64Array, zs: PackedFloat64Array, skirt: float, cut := false) -> ArrayMesh:      # skirt: an apron down all round, to hide the step to a finer neighbour
	var v := PackedVector3Array(); var nn := PackedVector3Array(); var idx := PackedInt32Array(); var W := xs.size(); var D := zs.size(); var c := float(meta.cell)
	for z in zs:
		for x in xs: v.push_back(Vector3(x, _ground(x, z), z)); nn.push_back(Vector3(_ground(x - c, z) - _ground(x + c, z), 2.0 * c, _ground(x, z - c) - _ground(x, z + c)).normalized())
	for j in D - 1:
		for i in W - 1:
			var a := j * W + i
			if cut and cut_cells.has(Vector2i(floori(((xs[i] + xs[i + 1]) * 0.5 - meta.x0) / c), floori(((zs[j] + zs[j + 1]) * 0.5 - meta.z0) / c))): continue
			if cut and fine.values().any(func(r: Rect2) -> bool: return r.has_point(Vector2((xs[i] + xs[i + 1]) * 0.5, (zs[j] + zs[j + 1]) * 0.5))): continue
			idx.append_array([a, a + 1, a + W, a + 1, a + W + 1, a + W])
	if idx.is_empty(): return null
	if skirt > 0.0:
		var ring := PackedInt32Array()
		for i in W: ring.push_back(i)
		for j in range(1, D): ring.push_back(j * W + W - 1)
		for i in range(W - 2, -1, -1): ring.push_back((D - 1) * W + i)
		for j in range(D - 2, -1, -1): ring.push_back(j * W)
		var o := v.size()
		for k in ring: v.push_back(v[k] - Vector3(0, skirt, 0)); nn.push_back(nn[k])
		for k in ring.size() - 1: idx.append_array([ring[k], o + k, ring[k + 1], ring[k + 1], o + k, o + k + 1])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = nn; arr[Mesh.ARRAY_INDEX] = idx; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return m


## A stand-in in the base scene, shown while the middle tile at x, z is not loaded.
func _dist(m: Mesh, mat: String, nm: String, x: float, z: float) -> void:
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.name = "dist_" + nm; mi.material_override = _mat(mat); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.set_meta("tile", _id(x, z)); _own(mi, "base")


## A house for the stand-in: simplified outline, walls and a flat top at mean roof height. Colour alpha 1 = roof.
var shells := {}
func _shell(pts: PackedVector2Array, y: float, h: float, wall: Color, roof: Color, c: Vector2) -> void:
	var k := _id((floorf(c.x / CHUNK) + 0.5) * CHUNK, (floorf(c.y / CHUNK) + 0.5) * CHUNK); var o: Dictionary = shells.get_or_add(k, {"v": PackedVector3Array(), "c": PackedColorArray(), "i": PackedInt32Array()}); var p := PackedVector2Array(); var n := pts.size()
	for i in n:      # leave out corners that lie nearly on the line
		var a := p[-1] if p.size() else pts[n - 1]; var e := Geometry2D.get_closest_point_to_segment(pts[i], a, pts[(i + 1) % n])
		if e.distance_to(pts[i]) > 0.8: p.push_back(pts[i])
	if p.size() < 3: p = pts
	var tri := _tris(p)
	if tri.is_empty(): p = pts; tri = _tris(p)
	var b: int = o.v.size(); n = p.size(); wall.a = 0.0; roof.a = 1.0
	for q in p: o.v.push_back(Vector3(q.x, y, q.y)); o.c.push_back(wall)
	for q in p: o.v.push_back(Vector3(q.x, y + h, q.y)); o.c.push_back(wall)
	for q in p: o.v.push_back(Vector3(q.x, y + h, q.y)); o.c.push_back(roof)
	for i in n: var j := (i + 1) % n; o.i.append_array([b + i, b + n + i, b + n + j, b + i, b + n + j, b + j])
	for i in tri: o.i.push_back(b + 2 * n + i)


var beyond := []      # its heights, for the camera
## Land beyond the city (horizon.py): a 100 m grid with holes for the core and the blocks, then a coarse grid to 25 km.
func _outskirts() -> void:
	var j := _json("horizon") as Dictionary; var h := _bin("horizon").to_float32_array(); var xs := PackedFloat32Array(j.xs); var zs := PackedFloat32Array(j.zs); var mask := _bin("horizon_mask"); var W := xs.size() - 1
	beyond = [xs, zs, h, j.bx]
	_grid(xs, zs, h, 0, "horizon_a", func(x: int, z: int) -> bool: return mask[z * W + x] > 0)
	var c := PackedFloat32Array(); var H: Array = j.hole
	for i in int(j.bx[2]): c.push_back(j.bx[0] + i * j.bx[1])
	_grid(c, c, h, xs.size() * zs.size(), "horizon_b", func(x: int, z: int) -> bool: return c[x] > H[0] and c[x + 1] < H[2] and c[z] > H[1] and c[z + 1] < H[3])
	var s := _bin("horizon_skirt").to_float32_array(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_normal(Vector3.UP)      # closes the edge of the city, seen from both sides
	for i in range(0, s.size(), 6):
		var a := Vector3(s[i], s[i + 1], s[i + 2]); var b := Vector3(s[i + 3], s[i + 4], s[i + 5]); var d := Vector3(0, 9, 0)
		for p: Vector3 in [a, b, b - d, a, b - d, a - d, a, b - d, b, a, a - d, b - d]: st.add_vertex(p)
	_node(st.commit(), "horizon", "horizon_skirt", false, "base")


func _grid(xs: PackedFloat32Array, zs: PackedFloat32Array, h: PackedFloat32Array, o: int, nm: String, skip: Callable) -> void:
	var W := xs.size(); var D := zs.size(); var hgt_at := func(x: int, z: int) -> float: return h[o + clampi(z, 0, D - 1) * W + clampi(x, 0, W - 1)]
	const Q := 4      # tiles, so that the part behind the camera is not drawn
	for tz in Q:
		for tx in Q:
			var x0 := (W - 1) * tx / Q; var x1 := (W - 1) * (tx + 1) / Q; var z0 := (D - 1) * tz / Q; var z1 := (D - 1) * (tz + 1) / Q; var v := PackedVector3Array(); var nn := PackedVector3Array(); var id := PackedInt32Array(); var at := {}
			for z in range(z0, z1):
				for x in range(x0, x1):
					if skip.call(x, z): continue
					var k := PackedInt32Array()
					for e: Vector2i in [Vector2i(x, z), Vector2i(x + 1, z), Vector2i(x, z + 1), Vector2i(x + 1, z + 1)]:
						if not at.has(e):
							at[e] = v.size(); v.push_back(Vector3(xs[e.x], hgt_at.call(e.x, e.y), zs[e.y])); var xa := maxi(e.x - 1, 0); var xb := mini(e.x + 1, W - 1); var za := maxi(e.y - 1, 0); var zb := mini(e.y + 1, D - 1)
							nn.push_back(Vector3((hgt_at.call(xa, e.y) - hgt_at.call(xb, e.y)) / (xs[xb] - xs[xa]), 1.0, (hgt_at.call(e.x, za) - hgt_at.call(e.x, zb)) / (zs[zb] - zs[za])).normalized())
						k.push_back(at[e])
					id.append_array([k[0], k[1], k[2], k[1], k[3], k[2]])
			if v.is_empty(): continue
			var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = nn; a[Mesh.ARRAY_INDEX] = id; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); _node(m, "horizon", "%s_%d_%d" % [nm, tx, tz], false, "base")


## Houses by squares of 60 m with the colour of their walls, so that neighbours do not look the same.
var _doors := {}
func _next_door(box: Rect2, col: Color) -> void:
	var k := Vector2i((box.get_center() / 60.0).floor()); _doors.get_or_add(k, []).push_back([box.grow(2.0), col.linear_to_srgb()])
func _beside(box: Rect2) -> Array[Color]:
	var out: Array[Color] = []; var k := Vector2i((box.get_center() / 60.0).floor())
	for x in range(-1, 2):
		for z in range(-1, 2):
			for q: Array in _doors.get(k + Vector2i(x, z), []): if (q[0] as Rect2).intersects(box): out.push_back(q[1])
	return out
func _alike(col: Color, others: Array[Color]) -> bool:
	var c := col.linear_to_srgb()
	for q in others: if Vector3(c.r - q.r, c.g - q.g, c.b - q.b).length() < 0.075: return true
	return false


func _h(a: float, b: float) -> float: return fposmod(absf(sin(a * 12.9898 + b * 78.233) * 43758.5453), 1.0)


func _buildings() -> void:
	var recs: Array = _json("buildings")
	var rv := _bin("roof_v").to_float32_array()
	var geo := GeoJsonProjector.new(); var dist := DhakaDistricts.new(); dist.setup(geo)
	var mats := BuildingMaterial.new(); var comp := MassingComposer.new(); var host := CityHost.new(); host.set_cuts(_bin("passages").to_float32_array()); host.ground = _ground
	var occ := {}
	# in the shares of the 760 pitched roofs whose colour is mapped: 8 of 20 red, 2 salmon, 4 brown, 2 maroon, 4 grey (3 slate or fibre cement, 1 near black)
	const TILES := [0x84503C, 0x8E5E46, 0x7A4A3A, 0x945C46, 0x605E5C, 0x7E5642, 0x88543F, 0x8C5843, 0xA47A62, 0x9A7058, 0x6A4E40, 0x5E4A42, 0x73583F, 0x665044, 0x663C35, 0x5C3631, 0x7E7C78, 0x8C8A85, 0x6C6B69, 0x413E3C]
	const PANEL_GREY := [0xB5AFA3, 0xA8A49A, 0xBDB5A4, 0xB0A898]; const PANEL_NEW := [0xE6DCC2, 0xE2CF9C, 0xD5DCC6, 0xE3C3A8, 0xE4E1D8, 0xD9C8B0, 0xC9D3D6]
	# render of family houses in the shares of the 853 whose colour is mapped: 8 white, 7 cream, 4 yellow, 3 ochre, 3 red and brown, 1 pink, 2 green, 1 blue; and 5 of old cement render, which nobody maps but every photograph shows
	const HOUSE := [0xE8E3D5, 0xE4DECF, 0xEAE6DC, 0xDFDBD0, 0xE6E2D6, 0xD8D4C9, 0xECE8DE, 0xE2DCCB, 0xECE2C7, 0xE6D9B8, 0xE9DFB4, 0xD9C9A4, 0xE9DCC4, 0xE0D2B0, 0xEAD9BE, 0xE2C97C, 0xE3CC94, 0xEDD18F, 0xD9BC72, 0xCF9865, 0xD9B77E, 0xE0A57E, 0xA8594A, 0xB5705A, 0x8A5648, 0xD3A79C, 0xAAB98E, 0xB9C4A2, 0xB3C1C8, 0xA79C8B, 0xA8A59D, 0x9A9184, 0xB7AC9A, 0xC3BEB2]
	# coverings of flat roofs, kinds as in flatroofs.py: felt, gravel, plants, plastic sheets, ribbed metal
	const FLAT := [[0x6E6C68, 0x7C7973, 0x615F5C, 0x8A867E, 0x74716B, 0xA6A6A2], [0x9C968A, 0xA8A194, 0x908B82], [0x73804C, 0x7F8455, 0x6A7746], [0xC4C5C1, 0xB4B6B4, 0xA5A8A8, 0xD0CFC8], [0xB4B8B8, 0x9CA2A3, 0xC2BFB2, 0x82625A, 0x74848C, 0x8B9A90, 0xA9ABA6, 0xBCC0BE]]
	for b: Dictionary in recs:
		if b.has("own"): continue      # built piece by piece elsewhere
		var rings := []
		for r: Array in b.r:
			var pts := PackedVector2Array()
			for i in range(0, r.size(), 2): pts.push_back(Vector2(r[i], r[i + 1]))
			rings.append(pts)
		var pts: PackedVector2Array = rings[0]
		var o := pts[0]
		var c := MassingComposer.footprint_center(pts)
		var rk := (floorf(_h(o.x, o.y) * 255.0) + 0.1) / 255.0      # a mesh cuts the colour off to a byte; facade_detail.gd must read the same number, or its frames sit on other bays than the painted windows
		var r10 := _h(o.x * 1.37, o.y * 0.71); var r11 := _h(o.y * 1.91, o.x * 0.43); var rf := _h(o.x * 0.33, o.y * 2.17)
		var d := dist.district_at(c); var lv := dist.land_value(d)
		var style := int(b.s); var historic := style == 1 or style == 5
		var box := Rect2(o, Vector2.ZERO); for q in pts: box = box.expand(q)
		var beside: Array[Color] = _beside(box)      # colours of the houses next door that are already built
		var era := 0 if historic else (3 if b.yr >= 1990 or style == 3 else 1)
		# storey module: pick the family whose floor height divides the real wall height best
		var cls := 5 if historic else (4 if style == 3 else (3 if style == 2 else (8 if style == 6 else 2)))
		var h := float(b.h); var fam := 0; var best := INF
		for f: int in (RhythmTable.HOUSE_FAMILIES if b.has("hs") else RhythmTable.CLASS_FAMILIES[cls]):
			var fh0 := RhythmTable.floor_h(RhythmTable.slot(f, 0)); var n := maxf(roundf(h / fh0), 1.0)
			var e := absf(h / fh0 - n) + _h(o.x + f, o.y) * (0.05 if b.has("hs") else 0.12)
			if e < best: best = e; fam = f
		if b.has("th"): fam = RhythmTable.TENEMENT_FAMILIES[int(_h(o.x * 0.73, o.y * 1.61) * 3.99)]      # high storeys, the rest is the wall of the attic
		var slot := BuildingRhythm.ring_slot(fam, false); var fh := RhythmTable.floor_h(slot)
		var flat: bool = b.shape == "flat"
		var arch := BuildingKit.ARCH_MOTIJHEEL_SLAB if style == 2 or style == 3 else BuildingKit.ARCH_NARROW_WALKUP   # prisms: keep real footprints
		var weather := clampf(dist.building_weather(d, r11) * (1.0 if historic else 0.7), 0.05, 0.8)
		var col := dist.building_color(d, style, rk, r10, -1)
		if b.c != null:
			col = _calm(Color(b.c[0], b.c[1], b.c[2])).srgb_to_linear(); col.a = rk
		elif style == 1:      # old tenements after photographs: brown with soot, faded, or painted anew; the more run-down the district, the more of the first
			var age := _h(o.y * 0.57, o.x * 1.13); var pick := _h(o.x * 0.91, o.y * 1.37); var dirt := clampf(0.06 + 0.7 * dist.building_weather(d, 0.5), 0.15, 0.5) * (1.0 if b.f >= 3.0 else 0.6)
			if (b.e[0] as Array).has(5.0) or (b.e[0] as Array).has(5): dirt = minf(dirt * 1.35, 0.55)      # beside a main road
			var pal: Array = SOOT if age < dirt else AGED if age < dirt + (1.0 - dirt) * 0.4 else FRESH
			var own := col
			for t in pal.size():      # not the colour of the house next door
				col = Color.hex((int(pal[(int(pick * 97.0) + t * 4) % pal.size()]) << 8) | 255).srgb_to_linear().lerp(own, 0.10) * (0.93 + 0.14 * r11); col.a = rk
				if not _alike(col, beside): break
			weather = minf(weather + 0.24, 0.8) if age < dirt else minf(weather + 0.1, 0.8) if pal == AGED else weather * 0.35
		elif historic:      # paint of different ages: freshly painted, faded, or grey with soot
			var age := _h(o.y * 0.57, o.x * 1.13); var g := col.get_luminance()
			if age < 0.22: col = Color(g, g, g).lerp(col, 1.25) * 1.12; weather *= 0.35
			elif age > 0.84: col = Color(g, g, g).lerp(col, 0.40) * 0.66; weather = minf(weather + 0.35, 0.9)
			elif age > 0.60: col = Color(g, g, g).lerp(col, 0.62) * 0.92; weather = minf(weather + 0.12, 0.85)
			col = Color(clampf(col.r, 0.0, 0.85), clampf(col.g, 0.0, 0.85), clampf(col.b, 0.0, 0.85), rk)
		var skey := (int(floor(c.x / 40.0)) * 73856093) ^ (int(floor(c.y / 40.0)) * 19349663)
		var mfam := mats.assign(3 if style != 6 else 6, era, style, float(b.f), float(b.a), true, lv, c.x, c.y, skey, rf)
		if b.c != null or (historic and b.part): mfam = MaterialTable.FAM_PLASTER_PAINTED
		if style in [0, 1, 5] and not mfam in [MaterialTable.FAM_PLASTER_PAINTED, MaterialTable.FAM_PLASTER_LIME, MaterialTable.FAM_BRICK_EXPOSED, MaterialTable.FAM_STONE_CLAD]: mfam = MaterialTable.FAM_PLASTER_LIME      # no ribbed sheets, tiles or raw concrete on dwellings unless mapped
		if b.has("hs"): mfam = MaterialTable.FAM_PLASTER_PAINTED if rf < 0.88 else MaterialTable.FAM_PLASTER_LIME      # rendered, like nearly all small houses here
		var paint: bool = b.has("hs") and b.c == null
		var shed: bool = (b.a < 38 or h < 3.2) and not b.part and not b.m and not b.has("pe") and String(b.t) not in NO_SHED
		if shed:      # plain render, bare brick or grey concrete, not the paint of a street front
			mfam = MaterialTable.FAM_BRICK_EXPOSED if rf < 0.16 else MaterialTable.FAM_PLASTER_LIME
			if b.c == null: col = Color(0.30, 0.13, 0.085, rk) if rf < 0.16 else Color.hex((int(SHED[int(_h(o.y * 0.83, o.x * 0.29) * (SHED.size() - 0.01))]) << 8) | 255).srgb_to_linear(); col.a = rk
		if paint:      # one colour for wall and gable; the shader keeps it
			var hi := int(_h(o.y * 0.83, o.x * 0.29) * 33.99); if c.x < -1300.0 and _h(o.x * 0.47, o.y * 0.61) < 0.28: hi = hi % 8      # white are 45 % in Buda, 23 % elsewhere
			var own := col
			for t in 6:
				var hp := Color.hex((int(HOUSE[hi]) << 8) | 255).srgb_to_linear(); col = hp.lerp(own, 0.10); col.a = rk
				if hi < 8 or not _alike(col, beside): break      # white beside white is common
				hi = 8 + (hi + 5) % 26
			if hi >= 29: weather = minf(weather + 0.2, 0.8)
		if b.has("pn"):      # panels: washed concrete, or insulated and painted in recent years
			mfam = MaterialTable.FAM_AGGREGATE if rf < 0.42 else MaterialTable.FAM_PLASTER_PAINTED
			if b.c == null: col = Color.hex((int(PANEL_GREY[int(r11 * 3.99)] if rf < 0.42 else PANEL_NEW[int(r11 * 6.99)]) << 8) | 255).srgb_to_linear(); col.a = rk; weather *= 1.0 if rf < 0.42 else 0.4
		if not b.part: _next_door(box, col)
		match String(b.bm):      # wall material mapped in OSM
			"brick": mfam = MaterialTable.FAM_BRICK_EXPOSED; col = Color(0.30, 0.13, 0.085, rk) if b.c == null else Color(col.r, minf(col.g / 0.69, 1.0), minf(col.b / 0.58, 1.0), rk)      # the shader reddens brick; a mapped colour is already the seen one
			"concrete", "cement_block": mfam = MaterialTable.FAM_CONCRETE_RAW
			"stone", "limestone", "marble": mfam = MaterialTable.FAM_STONE_CLAD
		var roles := PackedByteArray(); var codes := PackedInt32Array()
		var ctx := (0 if b.has("pn") else 1) if b.c != null or paint or shed or style == 1 else (3 if b.has("pn") else 2)      # 0 and 1: the shader keeps the mapped colour; 0 and 3: concrete panels
		var shops := false      # real ones only: shops.py builds a front for every mapped shop
		for e: float in b.e[0]:
			var role := 0 if e == 5 else int(e)
			roles.push_back(role)
			codes.push_back(BuildingArchitecture.facade_code(style, shops and (e == 5 or (e == 0 and r11 < 0.3)), (e == 0 or e == 5) and not b.has("hs"), b.has("hs"), role, arch, false, mfam, ctx))
		var small: bool = b.a < 38 or h < 3.2
		if small:
			for i in codes.size(): codes[i] = BuildingArchitecture.facade_code(style, false, false, false, 2, arch, false, mfam, 1 if b.c != null or shed else 2)
			for i in roles.size(): roles[i] = 2
		if shed: _shed(pts, b.e[0], String(b.t), float(b.a), float(b.y), h, flat)
		host.key = Vector2i(floori(c.x / CHUNK), floori(c.y / CHUNK)); host.base_y = b.y; host.top_h = h; host.historic = historic and not small and not b.part and not b.has("pe")
		var prm := {"h": h, "fh": fh, "pp": 0.8 if flat and not small and not b.part else 0.0, "col": col, "style": style, "area": float(b.a),
			"weather": weather, "arch": arch, "floors": minf(b.f, 11.0), "hint": {}, "lv": lv, "r10": r10, "r11": r11, "rk": rk, "rf": rf,
			"era": era, "roles": roles, "pts": pts, "nverts": pts.size(), "shops": shops, "bare": false, "construction": false, "d": d,
			"mat_fam": mfam, "ctx": ctx, "mat_crown": mfam, "rh_slot": slot, "rh_podium_slot": slot, "btype": b.t}
		comp.build(host, pts, prm, dist, codes, {})
		for ri in range(1, rings.size()):
			var hc := PackedInt32Array()
			for e: float in b.e[ri]: hc.push_back(BuildingArchitecture.facade_code(style, false, false, false, int(e) if e != 5 else 4, arch, false, mfam, 1 if b.c != null else 2))
			host._add_wall_ring(rings[ri], 0.0, h, 0.0, h, col, hc, 0, weather, slot)
		if b.has("tb") and h > fh * 2.0 + 2.0: for t: Array in b.tb: _corner_bay(host, Vector2(t[0], t[1]), pts, h, fh, slot, col, BuildingArchitecture.facade_code(style, false, true, false, 0, arch, false, mfam, ctx), BuildingArchitecture.facade_code(style, false, false, false, 2, arch, false, mfam, ctx), weather)
		if b.has("gl"): _galleries(b.gl, float(b.y), h, fh, c, rk, r11, col)
		if historic and not flat and not small and h > 6.0 and not b.has("pe"):      # pe: dressed by villas.py
			var trim := col.lightened(0.18 if col.get_luminance() > 0.2 else 0.06); trim.a = rk
			host.band(pts, h - 0.55, h + 0.02, 0.45, trim, style, weather, roles)
			if h > 11.0: host.band(pts, fh - 0.2, fh + 0.05, 0.16, trim, style, weather, roles)
		elif style == 1 and not flat and not small and h > 3.4 and h <= 6.0 and not b.has("pe"): var edge := col.lightened(0.18 if col.get_luminance() > 0.2 else 0.06); edge.a = rk; host.band(pts, h - 0.36, h - 0.02, 0.20, edge, style, weather, roles)      # old one-storey houses
		if h > 9.0 and b.a > 220.0 and not b.part:      # solid blocks hide what stands behind them at street level
			if not occ.has(host.key): occ[host.key] = [PackedVector3Array(), PackedInt32Array()]
			var O: Array = occ[host.key]
			for i in pts.size():
				var p := pts[i]; var q := pts[(i + 1) % pts.size()]; var n0: int = O[0].size()
				if p.distance_to(q) < 4.0 or host.openings(p, q).size(): continue      # one looks through a passage
				for v: Vector2 in [p, q]: O[0].push_back(Vector3(v.x, b.y, v.y)); O[0].push_back(Vector3(v.x, b.y + h - 0.8, v.y))
				O[1].append_array([n0, n0 + 1, n0 + 3, n0, n0 + 3, n0 + 2])
		# crown
		var rc: Color; var code := int(b.get("rk", 0)); var kind := 0 if code < 60 else 1 if code == 60 else 2 if code == 61 else 3 if code < 124 else 4
		if b.has("rs"): rc = Color(b.rs[0], b.rs[1], b.rs[2]).linear_to_srgb()      # measured from above
		elif b.rc != null: rc = _calm(Color(b.rc[0], b.rc[1], b.rc[2]))
		elif b.shape in ["dome", "onion"]: rc = Color(0.36, 0.52, 0.45)
		elif flat or code == 252: var pal: Array = FLAT[kind]; rc = Color.hex((int(pal[int(rk * 97.0) % pal.size()]) << 8) | 255).darkened([0.11, 0.12, 0.0, 0.20, 0.27][kind])      # the palettes were brighter than measured roofs
		elif String(b.mat) in ["metal", "copper", "slate"] or b.part: rc = Color(0.30, 0.31, 0.31)
		else: rc = Color.hex((int(TILES[int(_h(o.x * 0.71, o.y * 1.93) * 20.0) % 20]) << 8) | 255).srgb_to_linear(); var l := rc.get_luminance(); rc = Color(lerpf(l, rc.r, 0.78) * 0.88, lerpf(l, rc.g, 0.78) * 0.88, lerpf(l, rc.b, 0.78) * 0.88).linear_to_srgb()      # as pale and dark as measured roofs, satroofs.py
		rc = rc.srgb_to_linear(); rc.a = (code + 0.3) / 255.0 if flat or code == 252 else 1.0      # the mesh cuts it to a byte: covering and direction of its strips
		if not flat: _roof_note(pts, rc)
		var s := _s("roof", Vector3(c.x, 0, c.y)); var y := float(b.y) + h; var ends := (int(b.r0) + int(b.rn) - int(b.get("gn", 0))) * 3
		for i in range(int(b.r0) * 3, (int(b.r0) + int(b.rn)) * 3, 3):
			s.v.push_back(Vector3(rv[i], rv[i + 1] + y, rv[i + 2])); s.c.push_back(rc if i < ends else Color(col.r, col.g, col.b, 0.25))      # end walls under a gable: 0.25 is plaster
		if not flat and not b.part and not b.m and (not historic or h < 6.0) and not b.has("pe") and not b.has("ne") and b.shape in ["gabled", "hipped", "half-hipped", "saltbox"] and pts.size() < 60: _eaves(pts, b.e[0], rv, int(b.r0) * 3, ends, y, rc, float(b.a), style == 6 and String(b.bm) == "brick")
		if b.a > 45.0 and h > 2.2 and not (b.part and h < 9.0): _shell(pts, b.y - 1.0, h + 1.0 + float(b.rh if b.rh else 0.0) * 0.45, col, rc, c)
	for k: String in shells:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = shells[k].v; a[Mesh.ARRAY_COLOR] = shells[k].c; a[Mesh.ARRAY_INDEX] = shells[k].i; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var q := k.split("_"); _dist(m, "dist", "shell_" + k, (int(q[0]) + 0.5) * TILE, (int(q[1]) + 0.5) * TILE)
	for k: Vector2i in host.chunks: _node(host.mesh(host.chunks[k]), "facade", "facade_%d_%d" % [k.x, k.y])
	for k: Vector2i in host.trims:      # cornices stand out 12-45 cm: under a pixel beyond this range
		_node(host.mesh(host.trims[k]), "facade", "cornice_%d_%d" % [k.x, k.y], false, "near", 820.0)
	for k: Vector2i in occ:
		var at := _root(_id((k.x + 0.5) * CHUNK, (k.y + 0.5) * CHUNK) + ".near"); var l: Array = at.get_meta("occluders", []); l.push_back(occ[k]); at.set_meta("occluders", l)      # made by city_tiles.gd: Godot's occlusion culling breaks when they are made on several threads
	_wall_records(host.walls, host.gaps)
	print("composer recipes: ", comp.stats)


## Garages, sheds and other small buildings without windows of their own: a garage door towards a street, else a door of boards
## with a small window beside it, and the edge of the flat roof. Real: place, size, and which walls are free. Guessed: everything on them.
const NO_SHED := ["greenhouse", "church", "chapel", "construction", "kiosk", "roof", "carport", "container", "ruins", "tent", "static_caravan", "transformer_tower", "apartments"]
const SHED := [0xD8D3C6, 0xCFC9BB, 0xC4BFB2, 0xB4AFA5, 0xA39F97, 0xDDD2B8, 0xD2C3A0, 0xBFB49C, 0x9C978E, 0xCBC7BE, 0xB9AE9A, 0x8F877A]
const GATES := [0xD9D8D2, 0xC9C8C2, 0x5B4433, 0x6B4A35, 0x3F5A48, 0x4A4E52, 0x7A7F82, 0x8A5A3C, 0x39536B]
const DOORS := [0x5B4433, 0x6F5138, 0x7C6248, 0x3F5A48, 0x8A8D8C, 0x4A3A2E, 0xCFCBC0]
var doored := {}
func _shed(pts: PackedVector2Array, roles: Array, type: String, area: float, y: float, h: float, flat: bool) -> void:
	var n := pts.size(); var o := pts[0]; var r := _h(o.x * 0.51, o.y * 0.77); var r2 := _h(o.y * 0.39, o.x * 1.21); var L := PackedFloat32Array(); var N := PackedVector2Array(); var to := _cell("props#eaves", Vector3(o.x, 0, o.y))
	for k in n: var e := pts[(k + 1) % n] - pts[k]; L.push_back(e.length()); N.push_back(Vector2(e.y, -e.x) / maxf(e.length(), 0.001))
	var paint := func(l: Array, x: float) -> Color: var c := Color.hex((int(l[int(x * (l.size() - 0.01))]) << 8) | 255).srgb_to_linear(); c.a = 0.05; return c
	# a plate on wall k: from u0 to u1 along it, v0 to v1 above b0, d in front of it; with sides when it stands out
	var plate := func(k: int, u0: float, u1: float, v0: float, v1: float, d: float, c: Color, sides: bool) -> void:
		var t := (pts[(k + 1) % n] - pts[k]) / L[k]; var a := pts[k] + t * u0 + N[k] * d; var b := pts[k] + t * u1 + N[k] * d; var i := N[k] * d
		_low(to, Vector3(a.x, v0, a.y), Vector3(b.x, v0, b.y), Vector3(b.x, v1, b.y), Vector3(a.x, v1, a.y), c)
		if sides:
			for p: Vector2 in [a, b]: _low(to, Vector3(p.x, v0, p.y), Vector3(p.x - i.x, v0, p.y - i.y), Vector3(p.x - i.x, v1, p.y - i.y), Vector3(p.x, v1, p.y), c)
			_low(to, Vector3(a.x, v1, a.y), Vector3(b.x, v1, b.y), Vector3(b.x - i.x, v1, b.y - i.y), Vector3(a.x - i.x, v1, a.y - i.y), c)
	if flat:      # sheet or felt over the edge
		var trim: Color = BOARDS[int(r2 * 3.99)]
		for k in n:
			if L[k] > 0.3 and int(roles[k]) != 2: plate.call(k, -0.08, L[k] + 0.08, y + h - 0.13, y + h + 0.03, 0.08, trim, true)
	if doored.is_empty():      # doors that are mapped or that doors.py put on garages
		var sp := _bin("door_spans").to_float32_array(); doored[Vector2i(1 << 30, 0)] = []
		for i in range(0, sp.size(), 5): var m := Vector2(sp[i] + sp[i + 2], sp[i + 1] + sp[i + 3]) * 0.5; doored.get_or_add(Vector2i((m / 16.0).floor()), []).push_back(m)
	for gx in range(-1, 2):
		for gz in range(-1, 2):
			for m: Vector2 in doored.get(Vector2i((o / 16.0).floor()) + Vector2i(gx, gz), []):
				for k in n: if m.distance_to(Geometry2D.get_closest_point_to_segment(m, pts[k], pts[(k + 1) % n])) < 0.3: return
	if type in ["garage", "garages"]: return
	var gate := type in ["yes", "industrial", "service"] and area >= 13.0 and r < 0.42
	var best := -1; var score := 0.0
	for k in n:
		if int(roles[k]) == 2 or L[k] < 1.2: continue
		var s := L[k] + ((6.0 if gate else 1.5) if int(roles[k]) in [0, 5] else 0.0)
		if gate and L[k] < 2.9: s *= 0.2
		if s > score: score = s; best = k
	if best < 0: return
	for k: int in [best]:      # `continue` leaves
		var t := (pts[(k + 1) % n] - pts[k]) / L[k]
		var foot := func(u: float) -> float: var p := pts[k] + t * u + N[k] * 0.3; return maxf(_ground(p.x, p.y), y) + 0.02
		if gate and L[k] >= 2.9 and h > 2.1:
			var m := L[k] * 0.5; var w := minf(L[k] - 0.45, 2.45) * 0.5; var f: float = foot.call(m); var top := minf(f + 2.08, y + h - 0.2)
			if top - f < 1.6: continue
			var c: Color = paint.call(GATES, _h(o.x, o.y * 0.61)); var dark := Color(c.r * 0.45, c.g * 0.45, c.b * 0.45, 0.05); var kind := _h(o.y, o.x * 0.47)
			plate.call(k, m - w - 0.07, m + w + 0.07, f, top + 0.07, 0.03, dark, false); plate.call(k, m - w, m + w, f + 0.03, top, 0.05, c, false)
			if kind < 0.6:      # up and over, or rolled: ribs across
				for j in range(1, 5): var v := lerpf(f, top, j / 5.0); plate.call(k, m - w, m + w, v - 0.012, v + 0.012, 0.056, dark, false)
			else:      # two leaves of boards
				for j in range(1, 8): var u := lerpf(m - w, m + w, j / 8.0); plate.call(k, u - (0.02 if j == 4 else 0.008), u + (0.02 if j == 4 else 0.008), f + 0.03, top, 0.056, dark, false)
			plate.call(k, m - 0.09, m + 0.09, f + 0.93, f + 0.97, 0.09, Color(0.25, 0.25, 0.25, 0.05), false)
			continue
		var m := clampf(L[k] * (0.28 if r2 < 0.5 else 0.72), 0.62, L[k] - 0.62); var f: float = foot.call(m); var top := minf(f + 1.95, y + h - 0.18)
		if top - f < 1.5: continue
		var c: Color = paint.call(DOORS, _h(o.x * 1.9, o.y * 0.23)); var dark := Color(c.r * 0.5, c.g * 0.5, c.b * 0.5, 0.05)
		plate.call(k, m - 0.50, m + 0.50, f, top + 0.07, 0.03, dark, false); plate.call(k, m - 0.43, m + 0.43, f + 0.02, top, 0.05, c, false)
		for j in range(1, 6): var u := m - 0.43 + 0.86 * j / 6.0; plate.call(k, u - 0.007, u + 0.007, f + 0.02, top, 0.055, dark, false)
		plate.call(k, m + 0.30, m + 0.36, f + 0.92, f + 1.04, 0.09, Color(0.22, 0.22, 0.22, 0.05), false)
		var u := m + (1.35 if m < L[k] * 0.5 else -1.35)      # a small window where there is room
		if u > 0.5 and u < L[k] - 0.5 and h > 2.1 and r > 0.25:
			var frame: Color = Color(0.62, 0.61, 0.57, 0.05) if r < 0.7 else c; var v := minf(f + 1.15, y + h - 0.85)
			plate.call(k, u - 0.38, u + 0.38, v, v + 0.60, 0.035, frame, true); plate.call(k, u - 0.32, u + 0.32, v + 0.06, v + 0.54, 0.04, Color(0.035, 0.045, 0.055, 0.05), false); plate.call(k, u - 0.015, u + 0.015, v + 0.06, v + 0.54, 0.045, frame, false)


## The roof goes on beyond the wall: eaves with a gutter, and boards along the sloping edges of a gable. Every edge of the roof that lies on a free wall is
## carried on in its own plane. Real: outline and shape of the roof where the map has it. Guessed: 45 cm at the eaves (less on steep roofs), 25 cm at gables, colours.
const BOARDS := [Color(0.10, 0.055, 0.03, 0.05), Color(0.55, 0.54, 0.51, 0.05), Color(0.20, 0.11, 0.06, 0.05), Color(0.30, 0.30, 0.29, 0.05)]
const GUTTERS := [Color(0.27, 0.28, 0.285, 0.05), Color(0.12, 0.065, 0.04, 0.05), Color(0.50, 0.50, 0.48, 0.05), Color(0.27, 0.28, 0.285, 0.05)]
func _eaves(pts: PackedVector2Array, roles: Array, rv: PackedFloat32Array, from: int, to: int, y: float, rc: Color, area: float, gables_up: bool) -> void:
	var n := pts.size(); var N := PackedVector2Array(); var L := PackedFloat32Array(); var segs := []; var w0 := PackedFloat32Array(); var w1 := PackedFloat32Array()
	for k in n:
		var e := pts[(k + 1) % n] - pts[k]; L.push_back(e.length()); N.push_back(Vector2(e.y, -e.x) / maxf(L[k], 0.001)); segs.push_back([]); w0.push_back(0.0); w1.push_back(0.0)
	var big := 1.0 if area > 60.0 else 0.6
	for i in range(from, to, 9):
		var T := [Vector3(rv[i], rv[i + 1], rv[i + 2]), Vector3(rv[i + 3], rv[i + 4], rv[i + 5]), Vector3(rv[i + 6], rv[i + 7], rv[i + 8])]; var m: Vector3 = (T[1] - T[0]).cross(T[2] - T[0])
		if absf(m.y) < 0.001: continue
		var g := Vector2(-m.x / m.y, -m.z / m.y)
		for j in 3:
			var a: Vector3 = T[j]; var b: Vector3 = T[(j + 1) % 3]; var a2 := Vector2(a.x, a.z); var b2 := Vector2(b.x, b.z)
			for k in n:
				if L[k] < 0.4 or int(roles[k]) == 2: continue
				var p := pts[k]
				if absf((a2 - p).dot(N[k])) > 0.04 or absf((b2 - p).dot(N[k])) > 0.04: continue
				var d := Vector2(-N[k].y, N[k].x); var ua := (a2 - p).dot(d); var ub := (b2 - p).dot(d)
				if minf(ua, ub) < -0.05 or maxf(ua, ub) > L[k] + 0.05 or absf(ua - ub) < 0.05: continue
				var out := g.dot(N[k]); var w := 0.0
				if out < -1.6: continue      # nearly upright: the end of a roof, not its eaves
				if out < -0.05: w = minf(0.45, 0.30 / -out) * big
				elif out < 0.05 and not gables_up: w = 0.25 * big
				if w < 0.05: continue
				if ua > ub: var s := a; a = b; b = s; var u := ua; ua = ub; ub = u
				segs[k].push_back([ua, ub, a, b, g, w, out < -0.05])
				if ua < 0.06: w0[k] = w
				if ub > L[k] - 0.06: w1[k] = w
				break
	var pick := int(_h(pts[0].x * 1.7, pts[0].y * 0.9) * 3.99); var board: Color = BOARDS[pick]; var pipe: Color = GUTTERS[int(_h(pts[0].y * 1.3, pts[0].x * 2.1) * 3.99)]; var at := Vector3(pts[0].x, 0, pts[0].y); var top := {}; var low := {}
	for k in n:
		for s: Array in segs[k]:
			var w: float = s[5]; var ma := N[k] * w; var mb := ma
			if s[0] < 0.06: ma = _mitre(N[k], w, N[(k + n - 1) % n], w1[(k + n - 1) % n])
			if s[1] > L[k] - 0.06: mb = _mitre(N[k], w, N[(k + 1) % n], w0[(k + 1) % n])
			if top.is_empty(): top = _cell("roof#eaves", at); low = _cell("props#eaves", at)
			var g: Vector2 = s[4]; var a: Vector3 = s[2] + Vector3(0, y + 0.015, 0); var b: Vector3 = s[3] + Vector3(0, y + 0.015, 0); var c := b + Vector3(mb.x, g.dot(mb), mb.y); var d := a + Vector3(ma.x, g.dot(ma), ma.y)
			for v: Vector3 in ([a, b, c, a, c, d] if (b - a).cross(c - a).y < 0.0 else [a, c, b, a, d, c]): top.v.push_back(v); top.c.push_back(rc)
			var t := Vector3(0, -0.13, 0); _low(low, a + t, b + t, c + t, d + t, board)
			if s[6]:      # gutter: its front and its bottom
				var q := Vector3(N[k].x, 0, N[k].y) * 0.11; var hi := Vector3(0, 0.0, 0); _low(low, d + q + hi, c + q + hi, c + q + t, d + q + t, pipe); _low(low, d + t, c + t, c + q + t, d + q + t, pipe)
			else: _low(low, d, c, c + t, d + t, board)
func _cell(layer: String, p: Vector3) -> Dictionary:      # like _s, in pieces of half the size
	var k := "%s|%d_%d" % [layer, floori(p.x / CHUNK * 2.0), floori(p.z / CHUNK * 2.0)]
	if not surf.has(k): surf[k] = {"v": PackedVector3Array(), "c": PackedColorArray(), "uv": PackedVector2Array(), "uv2": PackedVector2Array()}
	return surf[k]
func _low(s: Dictionary, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	for v: Vector3 in [a, b, c, a, c, d]: s.v.push_back(v); s.c.push_back(col)
func _mitre(n0: Vector2, a: float, n1: Vector2, b: float) -> Vector2:      # where two edges of a roof meet, moved out by a and by b
	var x := n0.cross(n1)
	if absf(x) < 0.2: return n0 * a
	return (Vector2(a * n1.y - b * n0.y, b * n0.x - a * n1.x) / x).limit_length(0.9)


## A round bay on the corner of an old house, from the first floor to the eaves, under the turret that streets.py put there.
func _corner_bay(host: CityHost, at: Vector2, pts: PackedVector2Array, h: float, fh: float, slot: int, col: Color, code: int, blind: int, weather: float) -> void:
	const R := 2.3; const N := 16; var ring := PackedVector2Array(); var codes := PackedInt32Array(); var trim := col.lightened(0.18 if col.get_luminance() > 0.2 else 0.06); trim.a = col.a
	for i in N: ring.push_back(at + Vector2.from_angle(TAU * i / N) * R)
	for i in N: codes.push_back(blind if Geometry2D.is_point_in_polygon((ring[i] + ring[(i + 1) % N]) * 0.5, pts) else code)
	host._add_wall_ring(ring, fh, h, fh, h, col, codes, 0, weather, slot)
	host.band(ring, fh - 0.12, fh + 0.16, 0.14, trim, 1, weather); host.band(ring, h - 0.5, h + 0.02, 0.28, trim, 1, weather); host.trim = true
	var P := [[1.05, -1.15], [1.45, -0.95], [1.95, -0.55], [R, -0.12]]; var uv2 := Vector2(1.0, BuildingRhythm.uv2_y(weather, 0, 0))      # the foot curves back into the corner
	for i in N:
		if codes[i] == blind: continue
		var d := Vector2.from_angle(TAU * i / N); var e := Vector2.from_angle(TAU * (i + 1) / N)
		for j in P.size() - 1:
			var r0: float = P[j][0]; var r1: float = P[j + 1][0]; var y0: float = fh + P[j][1]; var y1: float = fh + P[j + 1][1]; var m := (d + e).normalized() * (y1 - y0); var n := Vector3(m.x, -(r1 - r0), m.y).normalized(); var a := at + e * r0; var b := at + e * r1; var c := at + d * r1; var f := at + d * r0
			host._quad(Vector3(a.x, y0, a.y), Vector3(b.x, y1, b.y), Vector3(c.x, y1, c.y), Vector3(f.x, y0, f.y), n, trim, Vector2(0.4, y0), Vector2(0.4, y1), Vector2.ZERO + Vector2(0, y1), Vector2(0, y0), uv2)
	host.trim = false


## Open walks along the walls of a yard, on every floor above the ground (galleries.py): gl = [triangles, railings, stretches of wall, width].
var walks_on := PackedFloat32Array()      # those stretches for facade_detail.gd: x z, x z, 8 + a tenth of the width
func _galleries(gl: Array, base: float, h: float, fh: float, c: Vector2, rk: float, r: float, wall: Color) -> void:
	if int((h + 0.02) / fh) < 2 or h - fh - 0.02 < 2.1: return      # no floor high enough: a mesh group must not be opened and left empty
	var at := Vector3(c.x, 0, c.y); var s := _s("props#yard", at); var f := _s("fence#near", at); var stone := Color(0.33, 0.31, 0.27).lerp(Color(wall.r, wall.g, wall.b), 0.35) * (0.70 + 0.35 * r); stone.a = 0.05; var under := stone * 0.8; under.a = 0.05; var paint := fmod(rk * 7.0, 1.0) * 0.62
	for i in range(0, gl[2].size(), 4): walks_on.append_array([gl[2][i], gl[2][i + 1], gl[2][i + 2], gl[2][i + 3], 8.0 + float(gl[3][i / 4]) * 0.1])
	for k in range(1, int((h + 0.02) / fh)):
		var y := base + k * fh + 0.02
		if base + h - y < 2.1: break
		for low: float in [0.0, 0.15]: for i in range(0, gl[0].size(), 2): s.v.push_back(Vector3(gl[0][i], y - low, gl[0][i + 1])); s.c.push_back(stone if low == 0.0 else under)
		var u := 0.0
		for i in range(0, gl[1].size(), 4):
			var p := Vector3(gl[1][i], y, gl[1][i + 1]); var q := Vector3(gl[1][i + 2], y, gl[1][i + 3]); var l := p.distance_to(q); var d := Vector3(0, 0.17, 0)
			for v: Vector3 in [p, q, q - d, p, q - d, p - d]: s.v.push_back(v); s.c.push_back(stone)
			var t := Vector3(0, 1.06, 0)
			for v: Array in [[p, u, 0.0], [q, u + l, 0.0], [q + t, u + l, 1.06], [p, u, 0.0], [q + t, u + l, 1.06], [p + t, u, 1.06]]: f.v.push_back(v[0]); f.uv.push_back(Vector2(v[1], v[2] + 0.12)); f.uv2.push_back(Vector2(paint, 1.24))
			u += l


## Records of FacadeDetail for each near tile: "walls", "spans" with indices into them, "wcells": cell of the detail grid -> records.
func _wall_records(w: PackedFloat32Array, gaps: Dictionary) -> void:
	var spans := _spans(w); var by := {}; const C := FacadeDetail.CELL
	for i: int in gaps: var l: PackedFloat32Array = spans.get(i, PackedFloat32Array()); l.append_array(gaps[i]); spans[i] = l
	for i in range(0, w.size(), 16):
		if ((int(w[i + 8]) >> BuildingArchitecture.ROLE_SHIFT) & BuildingArchitecture.ROLE_MASK) == BuildingArchitecture.EdgeRole.PARTY:
			var sp: PackedFloat32Array = spans.get(i, PackedFloat32Array())
			if not range(2, sp.size(), 3).any(func(j: int) -> bool: return sp[j] >= 2.0 and sp[j] < 6.0): continue
		var x := (w[i] + w[i + 2]) * 0.5; var z := (w[i + 1] + w[i + 3]) * 0.5; var o: Dictionary = by.get_or_add(_id(x, z), {"w": PackedFloat32Array(), "s": {}, "g": {}}); var at: int = o.w.size(); var g := Vector2i(floori(x / C), floori(z / C))
		o.w.append_array(w.slice(i, i + 16))
		if spans.has(i): o.s[at] = spans[i]
		if not o.g.has(g): o.g[g] = PackedInt32Array()
		o.g[g].push_back(at)
	for k: String in by: var t := _root(k + ".near"); t.set_meta("walls", by[k].w); t.set_meta("spans", by[k].s); t.set_meta("wcells", by[k].g)
	print("wall records ", w.size() / 16)
	plate_walls = w; plate_spans = spans; plate_grid = _wall_grid(w); _packed("plates", "plates", false); print("plates moved off a window ", plate_moved, ", none free ", plate_stuck); plate_walls = PackedFloat32Array(); plate_spans = {}; plate_grid = {}


var plate_walls: PackedFloat32Array
var plate_spans := {}
var plate_grid := {}
var plate_held := {}      # wall record -> [from, to, lowest, highest] of openings, shopfronts and plates
var plate_moved := 0
var plate_stuck := 0
## Plates and plaques that plates.py hung on a wall (UV2.y = 1) without knowing its windows: each goes to the nearest free place on the same wall, up to 3.4 m along, else a little higher or lower.
func _off_windows(v: PackedVector3Array, m: PackedVector2Array, ix: PackedInt32Array) -> PackedVector3Array:
	var at := 0
	while at < ix.size() - 5:
		var t := at; var q := {}
		for j in 6: q[ix[t + j]] = true
		if q.size() != 4: at += 3; continue      # its other half lies beyond the edge of the tile
		at += 6
		var lo := Vector3.INF; var hi := -Vector3.INF; var c := Vector3.ZERO; var flag := 1.0
		for j: int in q: lo = lo.min(v[j]); hi = hi.max(v[j]); c += v[j] * 0.25; flag = minf(flag, m[j].y)
		if flag < 0.5: continue
		var i := _wall_at(plate_walls, plate_grid, Vector2(c.x, c.z), Vector2(c.x, c.z), 0.22)
		if i < 0: continue
		var w := plate_walls; var a := Vector2(w[i], w[i + 1]); var d := Vector2(w[i + 2], w[i + 3]) - a; var l := d.length(); d /= l; var u := (Vector2(c.x, c.z) - a).dot(d); var hw := Vector2(hi.x - lo.x, hi.z - lo.z).length() * 0.5 + 0.04; var y0 := lo.y - w[i + 7] - 0.05; var y1 := hi.y - w[i + 7] + 0.05
		if not plate_held.has(i):
			var h := []
			for e: FacadeGrid.Cell in FacadeDetail.openings(w, i): h.push_back([e.u - e.w * 0.5 - 0.15, e.u + e.w * 0.5 + 0.15, e.y - e.h * 0.5 - 0.17, e.y + e.h * 0.5 + 0.15])
			var s: PackedFloat32Array = plate_spans.get(i, PackedFloat32Array()); var code := int(w[i + 8]); var role := (code >> BuildingArchitecture.ROLE_SHIFT) & BuildingArchitecture.ROLE_MASK; var gate := (int(w[i + 11]) / 2 + 0.5) * RhythmTable.bay_w(int(w[i + 10])) - w[i + 4]; var auto := w[i + 15] > 0.5 and role != 3 and role != 4 and (code & 16) != 0 and l > 9.0
			for k in range(0, s.size(), 3):
				if s[k + 2] < 0.5: h.push_back([s[k] - 0.05, s[k + 1] + 0.05, -99.0, FacadeDetail.SHOP_TOP - s[k + 2]]); auto = false
				elif s[k + 2] < 1.5: h.push_back([s[k] - 0.1, s[k + 1] + 0.1, -99.0, 4.4]); auto = false
				elif s[k + 2] > 150.0: pass      # windows covered by the ground
				elif s[k + 2] > 50.0: h.push_back([s[k] - 0.1, s[k + 1] + 0.1, -99.0, s[k + 2] - 100.0])
				elif s[k + 2] > 7.5: continue      # a gallery
				else:
					var up := (s[k + 2] - int(s[k + 2])) * 10.0; h.push_back([s[k] - 0.12, s[k + 1] + 0.12, up - 0.2, up + 2.55])
					if int(s[k + 2]) == 2 and auto: gate = (s[k] + s[k + 1]) * 0.5
			if auto: h.push_back([gate - 1.7, gate + 1.7, -99.0, 4.4])
			plate_held[i] = h
		var held: Array = plate_held[i]; var best := Vector2(INF, 0.0); var mid := (y0 + y1) * 0.5; var hh := (y1 - y0) * 0.5; var size := 1.0
		for sc: float in [1.0, 0.75, 0.55]:      # smaller where the pier between two windows is narrow
			for dy: float in [0.0, 0.35, -0.35, 0.7, 1.05, 1.4]:
				for k in 28:
					var du := 0.125 * ((k + 1) / 2) * (1 if k % 2 else -1) if k < 17 else 0.25 * ((k + 1) / 2 - 4) * (1 if k % 2 else -1); var x := u + du; var a0 := x - hw * sc; var a1 := x + hw * sc; var b0 := mid + dy - hh * sc; var b1 := mid + dy + hh * sc
					if a0 < 0.02 or a1 > l - 0.02 or b1 > w[i + 6] or b0 < 0.9: continue
					if held.any(func(e: Array) -> bool: return a1 > e[0] and a0 < e[1] and b1 > e[2] and b0 < e[3]): continue
					best = Vector2(du, dy); size = sc; break
				if best.x < INF: break
			if best.x < INF: break
		if best.x == INF: plate_stuck += 1; best = Vector2.ZERO
		elif best != Vector2.ZERO: plate_moved += 1
		held.push_back([u + best.x - hw * size - 0.04, u + best.x + hw * size + 0.04, mid + best.y - hh * size, mid + best.y + hh * size])
		for j: int in q: v[j] = c + (v[j] - c) * size + Vector3(d.x * best.x, best.y, d.y * best.x)
	return v


## Walls that reach the ground, by cells of 10 m.
func _wall_grid(w: PackedFloat32Array) -> Dictionary:
	var grid := {}
	for i in range(0, w.size(), 16):
		if w[i + 5] > 0.1: continue
		var a := Vector2(w[i], w[i + 1]); var b := Vector2(w[i + 2], w[i + 3]); var n := int(a.distance_to(b) / 8.0) + 1
		for k in n + 1:
			var p := a.lerp(b, float(k) / n); var c := Vector2i(floori(p.x / 10.0), floori(p.y / 10.0)); var l: Array = grid.get_or_add(c, [])
			if l.is_empty() or l[-1] != i: l.push_back(i)
	return grid


func _wall_at(w: PackedFloat32Array, grid: Dictionary, p: Vector2, q: Vector2, far: float) -> int:
	var m := (p + q) * 0.5; var best := -1; var bd := far
	for x in range(-1, 2):
		for z in range(-1, 2):
			for i: int in grid.get(Vector2i(floori(m.x / 10.0) + x, floori(m.y / 10.0) + z), []):
				var a := Vector2(w[i], w[i + 1]); var b := Vector2(w[i + 2], w[i + 3]); var d := maxf(Geometry2D.get_closest_point_to_segment(p, a, b).distance_to(p), Geometry2D.get_closest_point_to_segment(q, a, b).distance_to(q))
				if d < bd: bd = d; best = i
	return best


## Walking stretches: [points, kind] for traffic.gd.
func _walks() -> void:
	var by := {}
	for w: Dictionary in (_json("traffic").walks if core else _json("walks")):
		var p := PackedVector3Array()
		for i in range(0, w.p.size(), 3): p.push_back(Vector3(w.p[i], w.p[i + 1], w.p[i + 2]))
		var q := p[p.size() / 2]; by.get_or_add(_id(q.x, q.z), []).push_back([p, int(w.k)])
	for k: String in by: _root(k + ".near").set_meta("walks", by[k])


func _roads() -> void:
	var roads: Array = _json("roads")
	for r: Dictionary in roads:
		var pts := PackedVector3Array()
		for i in r.y.size(): pts.push_back(Vector3(r.p[i * 2], r.y[i], r.p[i * 2 + 1]))
		var kind: String = r.k; var hw := float(r.w) * 0.5
		if kind != "tram" or not (r.has("rl") or r.has("bed")): _ribbon(pts, hw, 0.28 if kind == "tram" else (0.17 if kind == "ped" else (0.23 if kind == "main" else 0.20)), 6.0 if String(r.sf) in ["sett", "cobblestone", "unhewn_cobblestone"] else 2.0 if kind == "minor" and String(r.sf).begins_with("paving_stones") else {"main": 0.0, "minor": 1.0, "ped": 2.0, "tram": 4.0}[kind], r, "road")
		if kind == "tram" and not r.has("ng"): _wire(pts)      # the children's railway runs on diesel


func _rails() -> void:      # railways.py: gravel, sleepers and rails; concrete panels (rl = 0) in a street
	for n: String in ["rails", "trambed"]:      # trambed: tram tracks on the ground; "one" stands for setts there
		if not FileAccess.file_exists(_path(n + ".json")): continue
		for r: Dictionary in _json(n):
			var pts := PackedVector3Array()
			for i in r.y.size(): pts.push_back(Vector3(r.p[i * 2], r.y[i], r.p[i * 2 + 1]))
			_ribbon(pts, float(r.w) * 0.5, 0.29, 4.0, r, "road")
			if r.wire: _wire(pts)


func _wire_at(p: Vector3) -> float: return 6.05 - 1.2 * clampf((_ground(p.x, p.z) - p.y) / 5.0, 0.0, 1.0)      # lower in an underpass
func _wire(p: PackedVector3Array) -> void:      # overhead contact line
	for i in p.size() - 1: _cable(p[i] + Vector3(0, _wire_at(p[i]), 0), p[i + 1] + Vector3(0, _wire_at(p[i + 1]), 0), 0.012, "close")
var cables := {}
func _cable(a: Vector3, b: Vector3, r: float, reach: String) -> void:      # a ribbon that wire.gdshader turns to the camera
	if a.distance_squared_to(b) < 1e-4: return
	var k := "wire_%s_%d_%d" % [reach, floori((a.x + b.x) * 0.5 / CHUNK), floori((a.z + b.z) * 0.5 / CHUNK)]; if not cables.has(k): cables[k] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "uv": PackedVector2Array()}
	var o: Dictionary = cables[k]; var t := (b - a).normalized()
	for e: Array in [[a, -1.0], [b, -1.0], [b, 1.0], [a, -1.0], [b, 1.0], [a, 1.0]]: o.v.push_back(e[0]); o.n.push_back(t); o.uv.push_back(Vector2(e[1], r))
func _cables() -> void:      # with the power lines of skyline.py: x y z, x y z, half the thickness, 1 = high voltage, seen from afar
	var w := _bin("wires").to_float32_array()
	for i in range(0, w.size(), 8): _cable(Vector3(w[i], w[i + 1], w[i + 2]), Vector3(w[i + 3], w[i + 4], w[i + 5]), w[i + 6], "far" if w[i + 7] > 0.5 else "close")
	for k: String in cables:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = cables[k].v; a[Mesh.ARRAY_NORMAL] = cables[k].n; a[Mesh.ARRAY_TEX_UV] = cables[k].uv
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var far := k.begins_with("wire_far"); _node(m, "wire", k, false, "mid" if far else "near", 2400.0 if far else 820.0)


## Sights with photographs on them (tools/hybrid): each has its own atlas and so its own material.
func _skins() -> void:
	if not DirAccess.dir_exists_absolute(_path("skins")): return      # only the core has photo skins
	for f: String in DirAccess.get_files_at(_path("skins")):
		if f.ends_with(".bin"): _packed("skins/" + f.get_basename(), "skin_" + f.get_basename(), true)


## Pre-indexed chunk meshes written by streets.py.
func _packed(n: String, mat: String, shadow: bool) -> void:
	var b := _bin(n)
	for e: Array in _json(n):
		var o := int(e[2]); var nv := int(e[3]); var ni := int(e[4]); var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = b.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		a[Mesh.ARRAY_TEX_UV] = b.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
		a[Mesh.ARRAY_TEX_UV2] = b.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
		a[Mesh.ARRAY_COLOR] = b.slice(o, o + nv * 16).to_color_array(); o += nv * 16
		a[Mesh.ARRAY_INDEX] = b.slice(o, o + ni * 4).to_int32_array()
		if n == "plates": a[Mesh.ARRAY_VERTEX] = _off_windows(a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_TEX_UV2], a[Mesh.ARRAY_INDEX])
		var nr := PackedVector3Array(); nr.resize(nv); nr.fill(Vector3.UP); a[Mesh.ARRAY_NORMAL] = nr
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var vis: float = {"fence": 700.0, "plates": 420.0, "shops": 560.0, "names": 560.0}.get(mat, 0.0); _node(m, mat, "%s_%d_%d" % [n.get_file(), e[0], e[1]], shadow, "near" if vis > 0.0 else "mid", vis)


## Colours of pitched roofs by place, for the dormers on them.
const RCELL := 40.0
var roofs := {}
func _roof_note(p: PackedVector2Array, c: Color) -> void:
	var r := Rect2(p[0], Vector2.ZERO)
	for q in p: r = r.expand(q)
	for i in range(floori(r.position.x / RCELL), floori(r.end.x / RCELL) + 1):
		for j in range(floori(r.position.y / RCELL), floori(r.end.y / RCELL) + 1):
			var k := Vector2i(i, j)
			if not roofs.has(k): roofs[k] = []
			roofs[k].push_back([p, c])
func _roof_colour(p: Vector3) -> Color:      # as dark as roof.gdshader makes its tiles
	var q := Vector2(p.x, p.z)
	for r: Array in roofs.get(Vector2i(floori(q.x / RCELL), floori(q.y / RCELL)), []):
		if Geometry2D.is_point_in_polygon(q, r[0]): return Color(r[1].r * 0.55, r[1].g * 0.55, r[1].b * 0.55)
	return Color(0.16, 0.07, 0.045)


## Mapped colours are often plain words such as "red"; bring them into the range of real paint and roof tiles.
func _calm(c: Color) -> Color:
	return Color.from_hsv(c.h, minf(c.s, 0.58), minf(c.v, 0.86 if c.s < 0.35 else 0.70)) if c.s > 0.5 or c.v > 0.92 else c


const SOOT := [0x746B60, 0x6C655D, 0x857766, 0x7C7368, 0x8F826F, 0x958979, 0x827562, 0x9F917B, 0x938468, 0x7E7971]
const AGED := [0xC2A76E, 0xB89C6A, 0xB7A68A, 0xA9A08C, 0xBFAE90, 0xB58F6A, 0xA8A594, 0xC4B48F]
const FRESH := [0xE0C27A, 0xDAB565, 0xE4D3A8, 0xE8E0CC, 0xD8B48C, 0xC9946F, 0xD7A58C, 0xBAC3A2, 0xCFCBC0, 0xD9C9A4, 0xE2CF9A, 0xC6B7A0, 0xECE8DD, 0xE3DFD4, 0xC4C2BC]
const PAINTS := [0xE4E3DF, 0xD8D9D8, 0xDADBD9, 0xE0DFDA, 0xCFD1D1, 0x8E9193, 0x989B9D, 0x85888B, 0x7C7F83, 0x54575A, 0x46494C, 0x626568, 0x3A3D40, 0x1B1C1E, 0x232528, 0x18191B, 0x26282B, 0x1D2B45, 0x27416B, 0x4A6079, 0x7A1414, 0x941C1A, 0x2F4636, 0x5E5243]      # so many of each as on Hungarian roads, from memory: a fifth white, a third silver and grey, a sixth black, then blue, red, green, brown
const PARKED := {"car": 3, "hatch": 4, "van": 2}      # so many models in one square of 250 m: all of them in every square would be too many things to draw
## A model for a parked car: first the square chooses its few models by how common they are in Hungary (cars_hu.json), then the car one of these.
## The models of a square stand evenly spaced in the list of shares: each keeps its share in the city, and none comes twice in one square.
var fleet := {}
func _model_of(kind: String, sq: Vector2i, r: float) -> String:
	if fleet.is_empty(): fleet = JSON.parse_string(FileAccess.get_file_as_string("res://assets/budapest/cars_hu.json"))
	var slot := int(r * PARKED[kind]); var h := fposmod(_h(sq.x * 7.0 + kind.length() * 3.0, sq.y * 11.0) + slot / float(PARKED[kind]), 1.0); var F: Dictionary = fleet[kind]; var t := 0.0
	for k: String in F: t += F[k]
	h *= t
	for k: String in F:
		h -= F[k]
		if h <= 0.0: return k
	return F.keys()[0]
const PYLONS := ["pylon1", "pylon2", "pylon3"]
const ROOFTOP := ["chimney", "chimney_flue", "dormer"]      # most numerous: smaller chunks and a simple distant version
const VIS := {"chimney_flue": 1800.0, "avl_w": 6000.0, "avl_b": 2500.0, "avl_y": 2500.0, "avl_r": 6000.0, "liftout": 350.0, "liftout2": 600.0, "cave": 220.0, "memstone": 260.0, "stele": 300.0, "warmem": 500.0, "obelisk": 600.0, "kopjafa": 260.0, "flagmem": 700.0, "sculp_a": 350.0, "sculp_b": 300.0, "sculp_c": 320.0, "stolper": 40.0, "szekely": 450.0, "shoes1": 90.0, "shoes2": 90.0, "boulder": 200.0, "memcross": 420.0, "zerokm": 400.0, "taxi": 650.0, "stall1": 350.0, "stall2": 350.0, "car": 650.0, "hatch": 650.0, "van": 650.0, "bench": 220.0, "bin": 200.0, "bike": 200.0, "bollard": 180.0, "shelter": 500.0, "signal": 350.0, "fountain": 500.0, "statue": 500.0, "st_stand": 500.0, "st_orator": 500.0, "st_rider": 700.0, "st_seat": 500.0, "st_bust": 260.0, "st_eagle": 700.0, "st_animal": 400.0, "sts_stand": 500.0, "sts_orator": 500.0, "sts_rider": 700.0, "sts_seat": 500.0, "sts_bust": 260.0, "sts_eagle": 700.0, "sts_animal": 400.0, "chimney": 1800.0, "dormer": 2600.0, "vent": 1000.0, "lift": 3000.0, "rooflight": 1500.0, "roofdome": 900.0, "hvac": 1400.0, "fan": 700.0, "stack": 800.0, "aerial": 450.0, "tpole": 500.0, "spanpole": 500.0, "lamp": 450.0, "mast": 520.0, "armlamp": 420.0, "polelamp": 420.0, "wirelamp": 320.0, "parklamp": 300.1, "turret": 6000.0, "cafe": 260.0, "column": 450.0, "grate": 90.0,
	"ticket": 220.0, "postbox": 220.0, "phone": 260.0, "recycle": 300.0, "water": 160.0, "clock": 350.0, "locker": 300.0, "charger": 180.0, "busstop": 260.0, "busstopb": 260.0, "tramstop": 260.0, "cabinet": 220.0, "flagpole": 700.0, "info": 220.0, "planter": 200.0, "block": 200.0,
	"pole": 520.0, "catmast": 480.0, "totem": 500.0, "speedcam": 300.0, "speeddisp": 260.0, "gritbin": 220.0, "trolleys": 260.0, "repairst": 200.0, "cyclegate": 220.0, "firepit": 160.0, "fuelpump": 300.0, "trpole": 520.0, "lvpole": 420.0, "lvwood": 420.0, "lvsteel": 420.0, "polelat": 520.0, "portal": 900.0, "gantry": 480.0, "ganthang": 300.0, "citylight": 350.0, "billboard": 700.0, "bikeshare": 260.0, "yield": 260.0, "stop": 260.0, "zebra": 260.0, "zebrab": 300.0, "stake": 200.0, "hydrant": 160.0, "lid": 60.0, "metro": 450.0, "metrostair": 300.0, "metrosign": 350.0, "metrolift": 500.0, "pigeon": 70.0, "grave_a": 260.0, "grave_b": 260.0, "grave_c": 260.0, "grave_d": 260.0, "xcross": 350.0, "gate1": 160.0, "gate1c": 160.0, "gate2": 260.0, "gate2c": 260.0, "boom": 260.0, "boomup": 260.0, "picnic": 200.0, "mirror": 260.0, "waycross": 350.0, "bstone": 160.0, "ventshaft": 400.0, "hide": 500.0, "pavilion": 450.0, "xsaltire": 300.0, "xarm": 400.0, "railsig": 500.0, "raildwarf": 200.0, "buffer": 300.0, "kmstone": 160.0, "signpost": 200.0}
const TINY := ["lid", "pigeon", "grate", "stolper", "shoes1", "shoes2", "avl_w", "avl_b", "avl_y", "avl_r"]      # small chunks, no shadow
func _instances() -> void:
	var a := _bin("inst").to_float32_array(); var kinds: Array = _json("inst_kinds"); var extra := _bin("detail").to_float32_array(); var base := kinds.size()      # details.py: mapped street furniture
	kinds = kinds + (_json("detail_kinds") as Array)
	for i in range(0, extra.size(), 8): extra[i] += base
	a.append_array(extra)
	var kit := PropKit.new(); var by := {}; var afar := {}
	for i in range(0, a.size(), 8):
		if not cut_open.is_empty() and absf(a[i + 2] - _ground(a[i + 1], a[i + 3])) < 0.6 and _in_cut(a[i + 1], a[i + 3]): continue
		var k := int(a[i]); var n: String = kinds[k]; var g: float = 100.0 if n == "blooms" else CHUNK * 0.5 if n in ROOFTOP or n in PARKED or n.begins_with("xm_") or VehicleKit.is_car(n) or VIS.get(n, 999.0) <= 300.0 else CHUNK      # small things: small chunks, or they switch off while still close
		var lean := 0.0; var size := a[i + 6]
		if n == "chimney" and _h(floorf(a[i + 1] / 17.0), floorf(a[i + 3] / 17.0)) < 0.30: n = "chimney_flue"      # a house has them or not
		if n in PARKED: var f := _model_of(n, Vector2i(floori(a[i + 1] / g), floori(a[i + 3] / g)), fposmod(a[i + 7] * 97.0, 1.0)); n = "%s_mid:%s" % [f, n] if f.begins_with("c_") else f; lean = size - 1.0; size = 1.0      # parked half on the kerb (streets.py)
		var key := "%s|%d|%d" % [n, floori(a[i + 1] / g), floori(a[i + 3] / g)]
		if not by.has(key): by[key] = PackedFloat32Array()
		var b := Basis.from_euler(Vector3(-a[i + 5], a[i + 4], lean)).scaled(Vector3.ONE * size); var p := Vector3(a[i + 1], a[i + 2], a[i + 3]); var c := Color.hex((int(PAINTS[int(fposmod(a[i + 7], 1.0) * PAINTS.size()) % PAINTS.size()]) << 8) | 255).srgb_to_linear()
		if n == "dormer": c = _roof_colour(p)
		if n in ["van", "c_ducato_mid:van", "c_sprinter_mid:van", "c_lorry_mid:van"] and _h(p.x, p.z) < 0.68: c = Color(0.62, 0.63, 0.63)      # most vans are white
		by[key].append_array([b.x.x, b.y.x, b.z.x, p.x, b.x.y, b.y.y, b.z.y, p.y, b.x.z, b.y.z, b.z.z, p.z, c.r, c.g, c.b, a[i + 7]])
	var vk := VehicleKit.new()
	var mesh := func(n: String) -> Mesh:
		return _kit(n, func() -> Mesh: return vk.vehicle(n) if VehicleKit.is_car(n) else kit.make(n))
	for key: String in by:
		var n := key.get_slice("|", 0); var k := Vector2i(int(key.get_slice("|", 1)), int(key.get_slice("|", 2)))
		if n.contains(":"): var far := n.get_slice(":", 1); n = n.get_slice(":", 0); _mm(by[key], mesh.call(n), "vehicle", n, k, 0.0, 420.0, true, CHUNK * 0.5); var fk := "%s|%d|%d" % [far + "_far", k.x, k.y]; var fb: PackedFloat32Array = afar.get(fk, PackedFloat32Array()); fb.append_array(by[key]); afar[fk] = fb      # close by nearcars.gd shows the light and the full model
		elif n in VehicleKit.CARS:
			_mm(by[key], mesh.call(n), "vehicle", n, k, 0.0, 330.0, true, CHUNK * 0.5); _mm(by[key], mesh.call({"sedan": "car_far", "estate": "car_far", "van": "van_far", "taxi": "taxi_far"}.get(n, "hatch_far")), "kit", n + "far", k, 330.0, 800.0, false, CHUNK * 0.5)
		elif n == "blooms": _mm(by[key], mesh.call(n), "bloom", n, k, 0.0, 120.0, false, 100.0); _mm(by[key], mesh.call("blooms_far"), "bloom", "blooms_far", k, 120.0, 420.0, false, 100.0)
		elif n.begins_with("xm_"): _mm(by[key], mesh.call(n), "xmas", n, k, 0.0, 900.0 if n in ["xm_tree", "xm_star"] else 600.0, n == "xm_hut" or n == "xm_tree", CHUNK * 0.5) if not n.begins_with("xm_ice") else _mm(by[key], mesh.call(n), "xmas", n, k, 0.0, 2500.0, false, CHUNK * 0.5)
		elif n in ROOFTOP: _mm(by[key], mesh.call(n), "kit", n, k, 0.0, 480.0, true, CHUNK * 0.5); _mm(by[key], mesh.call(n + "_far"), "kit", n + "far", k, 480.0, VIS[n], false, CHUNK * 0.5)
		elif n in PYLONS: _mm(by[key], mesh.call(n), "kit", n, k, 0.0, 650.0, true); _mm(by[key], mesh.call(n + "_far"), "kit", n + "far", k, 650.0, 5000.0, false)
		elif VIS[n] <= 300.0: _mm(by[key], mesh.call(n), "kit", n, k, 0.0, minf(VIS[n], 200.0) + CHUNK * 0.36, n not in TINY and n not in ["bin", "bollard", "hydrant", "water", "zebra", "zebrab", "yield", "stop"], CHUNK * 0.5)
		else: _mm(by[key], mesh.call(n), "kit", n, k, 0.0, VIS[n], n not in TINY)
	for key: String in afar: var n := key.get_slice("|", 0); _mm(afar[key], mesh.call(n), "kit", n + "all", Vector2i(int(key.get_slice("|", 1)), int(key.get_slice("|", 2))), 420.0, 900.0, false, CHUNK * 0.5)      # far away all models of one form are one node


func _mm(buf: PackedFloat32Array, m: Mesh, mat: String, nm: String, k: Vector2i, from: float, to: float, shadow: bool, size := CHUNK, level := "") -> void:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = m; var lo := INF; var hi := -INF
	for i in range(7, buf.size(), 16): lo = minf(lo, buf[i]); hi = maxf(hi, buf[i])
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.name = "%s_%d_%d_%d" % [nm, k.x, k.y, int(from)]; mi.material_override = _mat(mat); mi.set_meta("instances", buf)
	mi.custom_aabb = AABB(Vector3(k.x * size - 6.0, lo - 2.0, k.y * size - 6.0), Vector3(size + 12.0, hi - lo + (80.0 if nm.begins_with("pylon") else 18.0), size + 12.0)); mi.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
	# visibility range is measured to the chunk centre, so pad it by the chunk radius
	mi.visibility_range_begin = from; mi.visibility_range_end = to; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_own(mi, level if level else ("near" if to <= NEAR else "mid"), (k.x + 0.5) * size, (k.y + 0.5) * size)


func _ribbon(p: PackedVector3Array, hw: float, lift: float, kind: float, r: Dictionary, layer: String) -> void:
	var total := 0.0
	for i in range(1, p.size()): total += p[i].distance_to(p[i - 1])
	var s := 0.0; var L := PackedVector3Array(); var Rr := PackedVector3Array(); var S := PackedFloat32Array()
	var flare: Array = r.get("tp", [hw, hw]); var ua := PackedFloat32Array(); var ub := PackedFloat32Array(); var mitre: Array = r.get("mt", [null, null]); var reach := maxf(minf(20.0, total * (0.5 if minf(flare[0], flare[1]) > hw else 1.0)), 1.0); var wide := PackedFloat32Array()      # widening towards a wider street (lanes.py): the lines spread with the road
	for i in p.size():
		if i: s += p[i].distance_to(p[i - 1])
		var a := p[maxi(i - 1, 0)]; var b := p[mini(i + 1, p.size() - 1)]
		if r.has("h"): ua.push_back(r.a[i]); ub.push_back(r.b[i])      # as planned (roadplan.py): the lines run straight on where a lane opens
		else: ua.push_back(-hw); ub.push_back(hw)
		wide.push_back(float(r.h[i]) if r.has("h") else hw + maxf((flare[0] - hw) * clampf(1.0 - s / reach, 0.0, 1.0), (flare[1] - hw) * clampf(1.0 - (total - s) / reach, 0.0, 1.0)))
		var t := Vector2(b.x - a.x, b.z - a.z).normalized(); var n := Vector3(-t.y, 0, t.x) * wide[i]
		var m: Variant = mitre[0] if i == 0 else mitre[1] if i == p.size() - 1 else null
		if m != null: n = Vector3(m[0], 0, m[1]) * wide[i] / maxf(m[0] * -t.y + m[1] * t.x, 0.5)      # one edge with the next street
		var l := p[i] - n; var q := p[i] + n
		if not r.br: l.y = _ground(l.x, l.z); q.y = _ground(q.x, q.z)
		L.push_back(l + Vector3(0, lift, 0)); Rr.push_back(q + Vector3(0, lift, 0)); S.push_back(s)
	var cut: Array = r.get("cut", [0, 0]); var o := _s(layer, p[0]); var u2 := Vector2(hw, kind + (8.0 if r.one else 0.0) + (16.0 * r.lf + 128.0 * r.lb + 1024.0 * r.mk if r.has("lf") else 0.0)); var jd: Array = r.get("jd", [])      # lanes.py
	if r.has("cy"): u2 += Vector2(32.0 * r.cy[0] + 1024.0 * r.cy[1], 4096.0 * r.cy[2])
	if r.has("bus"): u2.y += 65536.0 * r.bus
	u2.y += 524288.0 * r.get("sr", 0) + 2097152.0 * r.get("sl", 0)      # slip lanes of a fast road (lanes.py)
	if r.has("so"): u2.y = 1.0 + (8.0 if r.one else 0.0) + 112.0 + 128.0 * float(r.so)      # unpaved (kerbs.py)
	for i in p.size() - 1:
		var whole := PackedVector2Array([Vector2(L[i].x, L[i].z), Vector2(L[i + 1].x, L[i + 1].z), Vector2(Rr[i + 1].x, Rr[i + 1].z), Vector2(Rr[i].x, Rr[i].z)]); var left: Array = _uncut(whole) if r.has("gap") else [whole]
		if not r.br: left = _drape(whole, left)
		var ends := func(d: float) -> float: return minf(INF if cut[0] else d, INF if cut[1] else total - d)      # a street cut at the edge of a block does not end there
		var e0: float = ends.call(S[i]) if jd.is_empty() else float(jd[i]); var e1: float = ends.call(S[i + 1]) if jd.is_empty() else float(jd[i + 1]); var ahead := 0.4 if e1 < e0 else 0.0
		if left != [whole]:      # a stair to an underpass opens in it: the rest of the piece, point by point
			var ma := (L[i] + Rr[i]) * 0.5; var mb := (L[i + 1] + Rr[i + 1]) * 0.5; var d := Vector2(mb.x - ma.x, mb.z - ma.z); var len := maxf(d.length(), 0.01); d /= len
			for q: PackedVector2Array in left:
				var tris := _tris(q)
				if tris.size() and ((q[tris[1]] - q[tris[0]]).cross(q[tris[2]] - q[tris[0]]) > 0) != ((whole[1] - whole[0]).cross(whole[2] - whole[0]) > 0): tris.reverse()
				for j in tris:
					var v := q[j] - Vector2(ma.x, ma.z); var at := clampf(v.dot(d) / len, 0.0, 1.0)
					o.v.push_back(Vector3(q[j].x, lerpf(ma.y, mb.y, at) if r.br else _ground(q[j].x, q[j].y) + lift, q[j].y)); o.uv.push_back(Vector2(lerpf(lerpf(ua[i], ua[i + 1], at), lerpf(ub[i], ub[i + 1], at), clampf(v.dot(Vector2(-d.y, d.x)) / lerpf(wide[i], wide[i + 1], at) * 0.5 + 0.5, 0.0, 1.0)), lerpf(S[i], S[i + 1], at))); o.uv2.push_back(u2); o.c.push_back(Color(clampf(lerpf(e0, e1, at) / 20.0, 0, 1), 0, float(r.get("rl", 0)) if jd.is_empty() else ahead))
			continue
		o.v.append_array([L[i], L[i + 1], Rr[i + 1], L[i], Rr[i + 1], Rr[i]])
		for t: Array in [[ua[i], S[i], e0], [ua[i + 1], S[i + 1], e1], [ub[i + 1], S[i + 1], e1], [ua[i], S[i], e0], [ub[i + 1], S[i + 1], e1], [ub[i], S[i], e0]]:
			o.uv.push_back(Vector2(t[0], t[1])); o.uv2.push_back(u2); o.c.push_back(Color(clampf(t[2] / 20.0, 0, 1), 0, float(r.get("rl", 0)) if jd.is_empty() else ahead))
	for end: int in [0, p.size() - 1]:            # round caps close the joints between ways
		if cut[int(end > 0)] or mitre[int(end > 0)] != null: continue
		var c := p[end] + Vector3(0, lift - 0.005, 0)
		var rim := wide[end]
		for k in 10:
			var a0 := TAU * k / 10.0; var a1 := TAU * (k + 1) / 10.0
			var fan: Array[Vector3] = [c, c + Vector3(cos(a0), 0, sin(a0)) * rim, c + Vector3(cos(a1), 0, sin(a1)) * rim]
			if r.has("gap"):
				var flat := PackedVector2Array([Vector2(fan[0].x, fan[0].z), Vector2(fan[1].x, fan[1].z), Vector2(fan[2].x, fan[2].z)])
				if _uncut(flat) != [flat]: continue
			for v: Vector3 in fan:
				if not r.br: v.y = _ground(v.x, v.z) + lift - 0.005
				o.v.push_back(v); o.uv.push_back(Vector2.ZERO); o.uv2.push_back(Vector2(hw, kind if kind != 4.0 else 5.0)); o.c.push_back(Color(0, 0, 0))


func _ground(x: float, z: float) -> float:
	var nx := int(meta.nx); var u := clampf((x - meta.x0) / meta.cell, 0, nx - 1.001); var v := clampf((z - meta.z0) / meta.cell, 0, meta.nz - 1.001)
	var i := int(u); var j := int(v); u -= i; v -= j
	var a := hgt[j * nx + i]; var b := hgt[j * nx + i + 1]; var c := hgt[(j + 1) * nx + i]; var d := hgt[(j + 1) * nx + i + 1]
	return a + (b - a) * u + (c - a) * v if u + v <= 1.0 else d + (c - d) * (1.0 - u) + (b - d) * (1.0 - v)


## Finished chunks written by meshio.py; the ones that share a layer are joined in _flush.
func _raw(n: String, mat: String) -> void:
	var f := FileAccess.get_file_as_bytes(_path(n + ".mesh")); assert(f.decode_u32(0) == 0x314D5042, n); var o := 8 + f.decode_u32(4)
	for e: Array in JSON.parse_string(f.slice(8, o).get_string_from_utf8()):
		var nv := int(e[2]); var ni := int(e[3]); var b := f.slice(o + int(e[4]), o + int(e[4]) + int(e[5])).decompress(nv * 20 + ni * 4, FileAccess.COMPRESSION_DEFLATE); var a := []; a.resize(Mesh.ARRAY_MAX)
		var im := Image.create_from_data(nv, 1, false, Image.FORMAT_RGBAH, b.slice(nv * 12, nv * 20)) if nv <= 16384 else null; var col := PackedColorArray()
		if im: im.convert(Image.FORMAT_RGBAF); col = im.get_data().to_color_array()
		else:      # pictures are at most 16384 wide
			var w := 4096; var rows := ceili(float(nv) / w); var q := b.slice(nv * 12, nv * 20); q.resize(w * rows * 8); im = Image.create_from_data(w, rows, false, Image.FORMAT_RGBAH, q); im.convert(Image.FORMAT_RGBAF); col = im.get_data().to_color_array(); col.resize(nv)
		a[Mesh.ARRAY_VERTEX] = b.slice(0, nv * 12).to_vector3_array(); a[Mesh.ARRAY_COLOR] = col; a[Mesh.ARRAY_INDEX] = b.slice(nv * 20).to_int32_array()
		if e.size() > 6: var at := "%d_%d" % [e[0], e[1]]; var bb := AABB(Vector3(e[6], e[7], e[8]), Vector3(e[9] - e[6], e[10] - e[7], e[11] - e[8])); spans_at[at] = (spans_at[at] as AABB).merge(bb) if spans_at.has(at) else bb
		var k := "%s|%d_%d" % [mat, e[0], e[1]]; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); ready.get_or_add(k, []).push_back(m)


## Real buildings around the mapped square (outskirts.py): one model, stretched to each footprint.
func _outhouses() -> void:
	var h := _bin("outhouse").to_float32_array(); var by := {}; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); const E := 0.52
	var q := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
		for v: Vector3 in [a, b, c, a, c, d]: st.add_vertex(v)
	for s: float in [-0.5, 0.5]:
		q.call(Vector3(-0.5, 0, s), Vector3(0.5, 0, s), Vector3(0.5, 1, s), Vector3(-0.5, 1, s)); q.call(Vector3(s, 0, -0.5), Vector3(s, 0, 0.5), Vector3(s, 1, 0.5), Vector3(s, 1, -0.5))
		q.call(Vector3(-E, 1, s * E * 2.0), Vector3(E, 1, s * E * 2.0), Vector3(E, 2, 0), Vector3(-E, 2, 0)); q.call(Vector3(s, 1, -0.5), Vector3(s, 1, 0.5), Vector3(s, 2, 0), Vector3(s, 2, 0))
	var m := st.commit()
	for i in range(0, h.size(), 9):
		var c := cos(h[i + 6]); var s := sin(h[i + 6]); var L := h[i + 3]; var H := h[i + 4]; var W := h[i + 5]; var k := Vector2i(floori(h[i] / 1000.0), floori(h[i + 2] / 1000.0))
		if not by.has(k): by[k] = PackedFloat32Array()
		by[k].append_array([c * L, 0.0, s * W, h[i], 0.0, H, 0.0, h[i + 1], -s * L, 0.0, c * W, h[i + 2], h[i + 8], h[i + 7], 0.0, 0.0])
	for k: Vector2i in by: _mm(by[k], m, "outhouse", "outhouse", k, 0.0, 14000.0, false, 1000.0, "base")
	print("outer houses ", h.size() / 9)


func _multi(pos: PackedVector3Array, m: Mesh, mat: String, dy: float, custom: bool, vis: float, scale := PackedFloat32Array(), from := 0.0) -> void:
	var by := {}
	for i in pos.size():
		var k := Vector2i(floori(pos[i].x / CHUNK), floori(pos[i].z / CHUNK))
		if not by.has(k): by[k] = PackedInt32Array()
		by[k].push_back(i)
	for k: Vector2i in by:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = custom; mm.mesh = m
		var buf := PackedFloat32Array(); var lo := INF; var hi := -INF
		for j in by[k].size():
			var i: int = by[k][j]; var p := pos[i]; var s := scale[i] if scale.size() else 1.0
			lo = minf(lo, p.y); hi = maxf(hi, p.y)
			var b := Basis(Vector3.UP, p.x * 3.1).scaled(Vector3.ONE * s)
			if mat == "pool" and absf(p.y - _ground(p.x, p.z)) < 0.6:      # lies along the slope
				var n := Vector3(_ground(p.x - 7, p.z) - _ground(p.x + 7, p.z), 14, _ground(p.x, p.z - 7) - _ground(p.x, p.z + 7)).normalized(); b = Basis(Quaternion(Vector3.UP, n)) * b
			buf.append_array([b.x.x, b.y.x, b.z.x, p.x, b.x.y, b.y.y, b.z.y, p.y + dy, b.x.z, b.y.z, b.z.z, p.z])
			if custom: buf.append_array([0.85 + 0.3 * _h(p.x, p.z), 0.0, 0.0, _h(p.z, p.x)])
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.name = "%s%s_%d_%d" % [mat, "far" if from > 0.0 else "", k.x, k.y]; mi.material_override = _mat(mat)
		# headless Godot drops MultiMesh buffers when saving, so main.gd uploads them on load
		mi.set_meta("instances", buf); mi.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
		mi.custom_aabb = AABB(Vector3(k.x * CHUNK, lo - 2.0, k.y * CHUNK), Vector3(CHUNK, hi - lo + 16.0, CHUNK))
		mi.visibility_range_begin = from; mi.visibility_range_end = vis; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if mat == "tree" and from == 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_own(mi, "mid", (k.x + 0.5) * CHUNK, (k.y + 0.5) * CHUNK)


const TCELL := 125.0      # detailed trees are streamed by nature.gd from these cells
func _species(x: float, y: float, z: float) -> int:
	var block := _h(floorf(x / 60.0), floorf(z / 60.0)); var r := _h(x * 0.7, z * 1.3)      # neighbours mostly share a species
	if y > 90.0: return TreeKit.SPRUCE if r < 0.12 else (TreeKit.PLANE if r < 0.62 else TreeKit.LIME)
	if r > 0.80: block = _h(z, x * 0.3)
	return TreeKit.LIME if block < 0.42 else (TreeKit.PLANE if block < 0.68 else (TreeKit.LOCUST if block < 0.94 else TreeKit.POPLAR))


func _trees() -> void:
	var t := _bin("trees").to_float32_array(); var sh := _bin("shrubs").to_float32_array(); var near := {}; var far := {}; var nb := t.size(); t.append_array(_bin("outtrees").to_float32_array() if core else PackedFloat32Array()); var nt := t.size(); t.append_array(sh)
	for i in range(0, t.size(), 4):
		var x := t[i]; var y := t[i + 1]; var z := t[i + 2]; var sc := absf(t[i + 3]); var code := int(sc / 8.0) if i < nb else -1; if i < nb: sc -= code * 8.0      # type and size, treekinds.py
		var yaw := _h(x, z) * TAU; var fr := sc * 50.0 - floorf(sc * 50.0); var sy := sc * (0.7 + 0.7 * clampf((fr - 0.05) / 0.9, 0.0, 1.0) if fr > 0.03 and fr < 0.97 else 0.85 + 0.35 * _h(z, x))      # measured trees tell how much taller than wide they are, treekinds.py
		var v := (TreeKit.SHRUB if i >= nt else (code if code >= 0 else _species(x, y, z))) * TreeKit.SHAPES + int(_h(x * 2.3, z * 0.9) * 2.999); var cx := cos(yaw) * sc; var sx := sin(yaw) * sc
		var row := [cx, 0.0, sx, x, 0.0, sy, 0.0, y, -sx, 0.0, cx, z, float(v), _h(x * 0.31, z * 0.77), TreeKit.extent(v), _h(z, x * 1.7)]
		var a := Vector2i(floori(x / TCELL), floori(z / TCELL)); var b := Vector3i(int(i >= nt), floori(x / CHUNK), floori(z / CHUNK))
		if not near.has(a): near[a] = PackedFloat32Array()
		if not far.has(b): far[b] = PackedFloat32Array()
		near[a].append_array(row); far[b].append_array(row)
	for k: Vector2i in near: var tk := _root(_id((k.x + 0.5) * TCELL, (k.y + 0.5) * TCELL) + ".near"); var d: Dictionary = tk.get_meta("trees", {}); d[k] = near[k]; tk.set_meta("trees", d)
	if core:
		var kit := TreeKit.new(); var models := []
		for d in 2: models.push_back(range(TreeKit.count()).map(func(v: int) -> Mesh: return kit.make(v, d)))
		var r := Resource.new(); r.set_meta("cell", TCELL); r.set_meta("models", models); ResourceSaver.save(r, "res://city/kit/trees.res", ResourceSaver.FLAG_COMPRESS)
	var q := QuadMesh.new(); q.size = Vector2.ONE; var rng := RandomNumberGenerator.new(); rng.seed = 3
	for k: Vector3i in far:      # random order, so nature.gd can draw only the first part of a distant chunk
		var f: PackedFloat32Array = far[k]; var n := f.size() / 16
		for i in range(n - 1, 0, -1):
			var j := rng.randi_range(0, i)
			for c in 16: var x := f[i * 16 + c]; f[i * 16 + c] = f[j * 16 + c]; f[j * 16 + c] = x
		far[k] = f
	var quad := _kit("tree_quad", func() -> Mesh: return q); var thin := {}
	for k: Vector3i in far:
		_mm(far[k], quad, "tree_far", "far%d" % k.x, Vector2i(k.y, k.z), 0.0, 1000.0 if k.x else 13000.0, false)
		if k.x == 0: var id := Vector2i(floori(k.y * 0.5), floori(k.z * 0.5)); var row: PackedFloat32Array = thin.get(id, PackedFloat32Array()); row.append_array(far[k].slice(0, ceili(far[k].size() / 16 * 0.2) * 16)); thin[id] = row
	for k: Vector2i in thin: _mm(thin[k], quad, "tree_far", "dist_trees", k, 0.0, 16000.0, false, TILE, "base"); roots.base.get_child(-1).set_meta("tile", "%d_%d" % [k.x, k.y])      # a fifth of the trees, as nature.gd draws them this far away
	print("trees ", nt / 4, " shrubs ", sh.size() / 4)


## Which stretch of which wall record a shopfront takes, or keeps free for the house gate: {record: [from, to, 1 for a gate, 2-5 a door (doors.py), or minus the height of the shop over the foot of the wall, ...]}
func _spans(w: PackedFloat32Array) -> Dictionary:
	var sp := _bin("shop_spans").to_float32_array(); sp.append_array(_bin("monument_spans").to_float32_array()); sp.append_array(_bin("door_spans").to_float32_array()); sp.append_array(walks_on); var grid := _wall_grid(w); var out := {}; var lost := 0
	for j in range(0, sp.size(), 5):
		var p := Vector2(sp[j], sp[j + 1]); var q := Vector2(sp[j + 2], sp[j + 3]); var best := _wall_at(w, grid, p, q, 0.12)
		if best < 0: lost += 1; continue
		var a := Vector2(w[best], w[best + 1]); var u0 := a.distance_to(p); var u1 := a.distance_to(q); var l: PackedFloat32Array = out.get(best, PackedFloat32Array()); l.append_array([minf(u0, u1), maxf(u0, u1), sp[j + 4] if sp[j + 4] > -500.0 else minf(w[best + 7] - (-sp[j + 4] - 1000.0), 0.0)]); out[best] = l
	print("shop stretches ", sp.size() / 5, " on ", out.size(), " walls, without a wall ", lost); return out
