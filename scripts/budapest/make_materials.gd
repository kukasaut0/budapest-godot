## Creates assets/budapest/*.tres and the texture arrays from data/tex. Run once before baking, WITH a window
## (headless Godot cannot save texture arrays):  godot --path . -s scripts/budapest/make_materials.gd
extends SceneTree
const SURF := ["rooftile", "roofslate", "asphalt", "asphalt2", "slab", "sett", "cobble", "grass", "forest", "soil", "plaster", "bark"]
const OUT := "res://assets/budapest/"

func _img(n: String, size: int, src := Image.COMPRESS_SOURCE_GENERIC) -> Image:
	var i := Image.load_from_file(ProjectSettings.globalize_path("res://data/tex/%s.png" % n))
	if i.get_width() != size: i.resize(size, size, Image.INTERPOLATE_LANCZOS)
	if src == Image.COMPRESS_SOURCE_NORMAL: i.convert(Image.FORMAT_RGB8)
	i.generate_mipmaps(src == Image.COMPRESS_SOURCE_NORMAL)
	i.compress_from_channels(Image.COMPRESS_S3TC, Image.USED_CHANNELS_RG if src == Image.COMPRESS_SOURCE_NORMAL else (Image.USED_CHANNELS_RGBA if i.get_format() == Image.FORMAT_RGBA8 else Image.USED_CHANNELS_RGB)); return i

func _array(names: Array, size: int, file: String, src := Image.COMPRESS_SOURCE_GENERIC) -> Texture2DArray:
	var im: Array[Image] = []
	for n: String in names: im.push_back(_img(n, size, src))
	var t := Texture2DArray.new(); var err := t.create_from_images(im); assert(err == OK, file)
	ResourceSaver.save(t, OUT + file, ResourceSaver.FLAG_COMPRESS); t.take_over_path(OUT + file); return t

func _tex(im: Image, file: String) -> ImageTexture:
	var t := ImageTexture.create_from_image(im); ResourceSaver.save(t, OUT + file, ResourceSaver.FLAG_COMPRESS); t.take_over_path(OUT + file); return t

func _init() -> void:
	var fn := FastNoiseLite.new(); fn.frequency = 0.02; fn.fractal_octaves = 5
	var img := fn.get_seamless_image(512, 512); img.convert(Image.FORMAT_L8); img.generate_mipmaps(); var noise := _tex(img, "noise.res")
	var g := Image.load_from_file(ProjectSettings.globalize_path("res://data/ground.png")); g.generate_mipmaps(); var gt := _tex(g, "ground.res")
	var gr := Image.load_from_file(ProjectSettings.globalize_path("res://data/tex/grime.png")); gr.generate_mipmaps(); var grime := _tex(gr, "grime.res")
	var cov := Image.load_from_file(ProjectSettings.globalize_path("res://data/horizon.png")); cov.generate_mipmaps()
	var sho := Image.load_from_file(ProjectSettings.globalize_path("res://data/shore.png")); sho.convert(Image.FORMAT_L8); sho.generate_mipmaps(); var hz: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://data/horizon.json")))
	var fa := []; var fnm := []; var fo := []
	for i in 11: fa.push_back("f%02d_a" % i); fnm.push_back("f%02d_n" % i); fo.push_back("f%02d_o" % i)
	var N := Image.COMPRESS_SOURCE_NORMAL
	var a1 := _array(fa, 1024, "facade_a.res"); var a2 := _array(fnm, 1024, "facade_n.res", N); var a3 := _array(fo, 512, "facade_o.res")
	var s1 := _array(SURF.map(func(n: String) -> String: return "s_%s_a" % n), 1024, "surf_a.res"); var s2 := _array(SURF.map(func(n: String) -> String: return "s_%s_n" % n), 1024, "surf_n.res", N)
	var lf := _array(range(14).map(func(i: int) -> String: return "leaf%d" % i), 512, "leaf.res")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://data/meta.json")))
	var rect := Vector4(meta.x0, meta.z0, meta.x1 - meta.x0, meta.z1 - meta.z0)
	var wins := {}
	for e: Dictionary in Stream.windows(): wins[e.name] = e
	var skins: Array = []
	for f: String in DirAccess.get_files_at(ProjectSettings.globalize_path("res://data/skins")):
		if f.ends_with(".bin"): skins.append("skin_" + f.get_basename())
	for n: String in ["terrain", "roof", "props", "water", "road", "tree", "tree_far", "facade", "lamp", "trim", "kit", "fence", "wire", "grass", "crop", "bloom", "xmas", "horizon", "vehicle", "outhouse", "outblock", "dist", "plates", "shops", "names"] + wins.keys() + skins:
		var m := ShaderMaterial.new()
		m.shader = load({"facade": "res://assets/shaders/building_facade.gdshader", "outblock": OUT + "outhouse.gdshader"}.get(n, OUT + ("hill" if wins.has(n) else "skin" if n in skins else n) + ".gdshader"))
		if n in ["terrain", "roof", "water", "road", "props", "trim", "fence", "tree"] or wins.has(n) or n in skins:
			m.set_shader_parameter("noise_tex", noise); m.set_shader_parameter("surf_a", s1); m.set_shader_parameter("surf_n", s2)
		if n == "horizon": m.set_shader_parameter("noise_tex", noise); m.set_shader_parameter("cover", _tex(cov, "cover.res"))
		if n in ["water", "horizon"]:
			m.set_shader_parameter("shore_tex", _tex(sho, "shore.res")); m.set_shader_parameter("shore_rect", Vector4(hz.shore[0], hz.shore[1], hz.shore[2], hz.shore[3])); if n == "horizon": m.set_shader_parameter("known", Vector4(hz.known[0], hz.known[1], hz.known[2], hz.known[3]))
		if n == "terrain": m.set_shader_parameter("ground", gt); m.set_shader_parameter("rect", rect)
		if wins.has(n):      # a place with finer ground
			var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://data/%s.json" % n))); var hi := Image.load_from_file(ProjectSettings.globalize_path("res://data/%s.png" % n)); hi.generate_mipmaps()
			m.set_shader_parameter("rect", Vector4(j.x0, j.z0, j.x1 - j.x0, j.z1 - j.z0)); m.set_shader_parameter("ground", _tex(hi, n + ".res")); m.set_shader_parameter("dolomite", wins[n].get("dolomite", 0.0))
		if n == "facade":
			var sg := Image.load_from_file(ProjectSettings.globalize_path("res://assets/budapest/signs.png")); sg.generate_mipmaps(); var sr := ImageTexture.create_from_image(sg); ResourceSaver.save(sr, OUT + "signs.res"); m.set_shader_parameter("sign_tex", load(OUT + "signs.res"))
			for kv: Array in [["grain_tex", noise], ["grime_tex", grime], ["use_grime", true], ["use_detail", true], ["detail_albedo", a1], ["detail_normal", a2], ["detail_orm", a3], ["emission_intensity", 2.3]]: m.set_shader_parameter(kv[0], kv[1])
		if n in ["kit", "plates", "names"]:      # pictures and lettering made by details.py
			var f := n if n in ["plates", "names"] else "details"; var pi := Image.load_from_file(ProjectSettings.globalize_path("res://data/%s.png" % f)); pi.generate_mipmaps(); m.set_shader_parameter("plates" if n in ["plates", "names"] else "sheet", _tex(pi, f + ".res"))
		if n in skins:      # photographs, made by tools/hybrid
			var pa := Image.load_from_file(ProjectSettings.globalize_path("res://data/skins/%s.png" % n.trim_prefix("skin_"))); pa.generate_mipmaps(); pa.compress(Image.COMPRESS_S3TC); m.set_shader_parameter("sheet", _tex(pa, n + ".res"))
			var at: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://data/skins/%s.atlas.json" % n.trim_prefix("skin_")))); var tl: Dictionary = at.tiles
			m.set_shader_parameter("texel", 1.0 / at.size)
			for t: String in tl: m.set_shader_parameter(t + "_rect", Vector4(tl[t].rect[0], tl[t].rect[1], tl[t].rect[2], tl[t].rect[3]) / float(at.size))
		if n == "shops":
			var si := Image.load_from_file(ProjectSettings.globalize_path("res://data/shops.png")); si.fix_alpha_edges(); si.generate_mipmaps(); si.compress(Image.COMPRESS_S3TC); m.set_shader_parameter("sheet", _tex(si, "shops.res"))
		if n in ["tree", "tree_far", "fence"]: m.set_shader_parameter("leaf_tex", lf)
		if n == "dist": m.set_shader_parameter("noise_tex", noise)
		if n in ["outhouse", "outblock"]: m.set_shader_parameter("noise_tex", noise); m.set_shader_parameter("block", n == "outblock")
		ResourceSaver.save(m, OUT + n + ".tres")
	var pole := StandardMaterial3D.new(); pole.albedo_color = Color(0.13, 0.16, 0.14); ResourceSaver.save(pole, OUT + "pole.tres")
	print("materials ok"); quit()
