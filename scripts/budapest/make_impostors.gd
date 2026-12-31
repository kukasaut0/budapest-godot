## Photographs every TreeKit model from three heights into assets/budapest/impostor.res for the distant trees.
## Needs a window, after make_materials.gd:  godot --path . -s scripts/budapest/make_impostors.gd
extends SceneTree
const SIZE := 256
const ELEV := [4.0, 32.0, 66.0]      # degrees; tree_far.gdshader uses the same three


func _init() -> void: _go.call_deferred()
func _go() -> void:
	var vp := SubViewport.new(); vp.size = Vector2i(SIZE, SIZE) * 3; vp.transparent_bg = true; vp.own_world_3d = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(vp)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.background_mode = Environment.BG_COLOR; we.environment.background_color = Color(0, 0, 0, 0); we.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR; vp.add_child(we)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.near = 0.1; cam.far = 100.0; vp.add_child(cam)
	var mi := MultiMeshInstance3D.new(); vp.add_child(mi); var mat: ShaderMaterial = load("res://assets/budapest/tree.tres").duplicate(); mat.shader = load("res://assets/budapest/tree_capture.gdshader"); mi.material_override = mat
	var kit := TreeKit.new(); var im: Array[Image] = []
	for bare in [false, true]:      # in leaf, then without
		mat.set_shader_parameter("bare", bare)
		for v in TreeKit.count():
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = kit.make(v, 0); mm.instance_count = 1
			mm.set_instance_transform(0, Transform3D.IDENTITY); mm.set_instance_custom_data(0, Color(v, 0.5, 0, 0)); mi.multimesh = mm
			var e := TreeKit.extent(v); cam.size = e * 2.0; var mid := Vector3(0, e * 0.94, 0)
			for el: float in ELEV:
				var a := deg_to_rad(el); cam.position = mid + Vector3(0, sin(a), cos(a)) * 40.0; cam.look_at(mid)
				for k in 3:
					await process_frame
					RenderingServer.force_draw(false)
				var t := vp.get_texture().get_image(); t.convert(Image.FORMAT_RGBA8); im.push_back(_finish(t))
	var sheet := Image.create(SIZE * 24, SIZE * 12, false, Image.FORMAT_RGBA8)
	for i in im.size(): sheet.blit_rect(im[i], Rect2i(0, 0, SIZE, SIZE), Vector2i(i % 24, i / 24) * SIZE)
	sheet.save_png(OS.get_cmdline_user_args()[0]) if OS.get_cmdline_user_args().size() else null
	for t in im: t.generate_mipmaps(); _coverage(t); t.compress_from_channels(Image.COMPRESS_S3TC, Image.USED_CHANNELS_RGBA)
	var arr := Texture2DArray.new(); var err := arr.create_from_images(im); ResourceSaver.save(arr, "res://assets/budapest/impostor.res", ResourceSaver.FLAG_COMPRESS)
	var m: ShaderMaterial = load("res://assets/budapest/tree_far.tres"); arr.take_over_path("res://assets/budapest/impostor.res"); m.set_shader_parameter("impostor", arr); ResourceSaver.save(m, "res://assets/budapest/tree_far.tres")
	print("impostors ok err=", err, " layers ", im.size()); quit()


## Shrink with correct colour (no dark fringe) and fill the empty pixels with the tree's own mean colour.
func _finish(t: Image) -> Image:
	var o := Image.create(SIZE, SIZE, false, Image.FORMAT_RGBA8); var sum := Vector3.ZERO; var w := 0.0; var cells := []
	for y in SIZE:
		for x in SIZE:
			var c := Vector3.ZERO; var a := 0.0
			for j in 3:
				for i in 3: var p := t.get_pixel(x * 3 + i, y * 3 + j); c += Vector3(p.r, p.g, p.b) * p.a; a += p.a
			cells.push_back([c, a]); sum += c; w += a
	sum /= maxf(w, 0.001)
	for i in cells.size(): var c: Vector3 = (cells[i][0] + sum * 0.05) / (cells[i][1] + 0.05); o.set_pixel(i % SIZE, i / SIZE, Color(c.x, c.y, c.z, cells[i][1] / 9.0))
	return o


## Mip levels average the gaps in; scale alpha so each level still covers the same share at the 0.5 cut.
func _coverage(t: Image) -> void:
	var data := t.get_data(); var want := -1.0
	for m in t.get_mipmap_count() + 1:
		var from := t.get_mipmap_offset(m); var n := maxi(SIZE >> m, 1); n *= n; var hist := PackedInt32Array(); hist.resize(256)
		for i in n: hist[data[from + i * 4 + 3]] += 1
		var acc := 0; var cut := 255
		if want < 0.0:
			for v in range(128, 256): acc += hist[v]
			want = float(acc) / n; continue
		while cut > 8 and float(acc) / n < want: acc += hist[cut]; cut -= 1
		var k := 128.0 / maxf(cut, 8.0)
		for i in n: data[from + i * 4 + 3] = mini(255, int(data[from + i * 4 + 3] * k))
	t.set_data(SIZE, SIZE, true, Image.FORMAT_RGBA8, data)
