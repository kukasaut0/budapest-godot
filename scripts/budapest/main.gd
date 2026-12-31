## Budapest viewer: fly camera, landmark shortcuts, day/night.
extends Node3D

const VIEWS := [   # name, camera position offset from the landmark, look-at height
	["Parliament", Vector3(-430, 95, 130), 35.0], ["Buda Castle", Vector3(420, 70, 190), 25.0],
	["Chain Bridge", Vector3(-160, 60, 300), 12.0], ["Fisherman's Bastion", Vector3(190, 45, 110), 18.0],
	["St Stephen's Basilica", Vector3(-230, 90, 40), 35.0], ["Gellert Hill", Vector3(330, 60, 330), 0.0],
	["Heroes' Square", Vector3(-170, 60, 110), 10.0], ["Liberty Bridge", Vector3(-60, 50, 270), 10.0],
	["Opera", Vector3(-110, 60, 120), 12.0], ["Elizabeth Lookout", Vector3(85, 34, 75), 10.0],
	["XII. Hegyvidék", Vector3(1500, 520, 900), 0.0]]
const WATER_ASL := 97.0      # metres above sea level at y = 0, as in build_data.py
var meta := {"marks": {}}
var city: CityTiles
var cam: Camera3D
var weather: Weather
var sound: CitySound
var map: CityMap
var names: PlaceNames
var photos: PhotoMode
var note: Label
var photo_dir := ""      # empty: Budapest in the folder for pictures
var sun: DirectionalLight3D
var env: Environment
var sky: ShaderMaterial
var info: Label
var hour := 15.5
var auto_time := false
var speed := 90.0
var yaw := 0.0
var pitch := 0.0
var fly: Tween
var ultra := true
var detail: FacadeDetail
var nature: Nature
var painter: CloudPainter
var traffic: Traffic
const NearCars := preload("res://scripts/budapest/nearcars.gd")
var parked: Node3D
var attrs: CameraAttributesPractical
var walker: Walker
const Avatar := preload("res://scripts/budapest/avatar.gd")
var avatar: Avatar      # seen from behind: on foot or on the scooter
var finder: Finder
var lamps: NightLight
var floods: Array[OmniLight3D] = []
const FLOODS := [   # x, z, height above ground, range, energy: the golden riverside illumination
	[-800, -1160, 14, 130, 9], [-800, -1070, 16, 140, 10], [-800, -980, 14, 130, 9], [-600, -1070, 30, 120, 5], [-700, -1068, 85, 70, 6],
	[-1030, 160, 10, 130, 8], [-1010, 250, 10, 130, 8], [-1120, 60, 14, 110, 6], [-1097, 190, 62, 45, 5],
	[-135, -385, 16, 90, 7], [-82, -330, 45, 80, 5], [-82, -430, 45, 80, 5], [-1480, -505, 10, 90, 7], [-1550, -470, 30, 80, 5],
	[-625, 1175, 12, 50, 6], [1690, -1920, 10, 80, 6]]


## A message while the city loads. Nothing is drawn by itself during _ready, so it goes straight to the renderer; it stays until the first real pictures.
var drawn := 0      # pictures since the start, up to 100
var _notice := []
func _loading(t: String) -> void:
	if DisplayServer.get_name() == "headless": return
	if _notice.is_empty():
		_notice = [RenderingServer.canvas_create(), RenderingServer.canvas_item_create()]; RenderingServer.viewport_attach_canvas(get_viewport().get_viewport_rid(), _notice[0]); RenderingServer.viewport_set_canvas_stacking(get_viewport().get_viewport_rid(), _notice[0], 100, 0); RenderingServer.canvas_item_set_parent(_notice[1], _notice[0])
	var ci: RID = _notice[1]; var r := get_viewport().get_visible_rect(); var f := ThemeDB.fallback_font; var y := r.size.y * 0.5; RenderingServer.canvas_item_clear(ci); RenderingServer.canvas_item_add_rect(ci, r, Color(0.10, 0.16, 0.22))
	f.draw_string(ci, Vector2(0, y - 16), "Budapest", HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 44, Color.WHITE); f.draw_string(ci, Vector2(0, y + 24), t, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 18, Color(0.75, 0.83, 0.90)); RenderingServer.force_draw()


func _exit_tree() -> void:
	for r: RID in _notice: RenderingServer.free_rid(r)
	_notice = []


func _ready() -> void:
	_loading("Loading the city …")
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://city/meta.json"))
	city = CityTiles.new(); add_child(city); city.setup()
	var river := MeshInstance3D.new()
	var pm := PlaneMesh.new(); pm.size = Vector2(70000, 70000); river.mesh = pm
	river.material_override = load("res://assets/budapest/water.tres")
	river.position = Vector3((meta.x0 + meta.x1) * 0.5, 0, (meta.z0 + meta.z1) * 0.5); add_child(river)
	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 1000.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.shadow_bias = 0.06; sun.shadow_normal_bias = 1.5
	add_child(sun)
	env = Environment.new(); env.background_mode = Environment.BG_SKY
	sky = ShaderMaterial.new(); sky.shader = load("res://assets/budapest/sky.gdshader"); painter = CloudPainter.new(); add_child(painter); painter.use_photo(true); sky.set_shader_parameter("clouds", painter.texture()); painter.done.connect(func() -> void: sky.set_shader_parameter("painted", 1.0 - float(sky.get_shader_parameter("painted") if sky.get_shader_parameter("painted") != null else 0.0))); RenderingServer.global_shader_parameter_set("cloud_map", painter.ground_vp.get_texture())
	env.sky = Sky.new(); env.sky.sky_material = sky; env.sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.ssao_enabled = true; env.ssao_radius = 3.0; env.ssao_intensity = 1.6
	env.glow_enabled = true; env.glow_intensity = 0.5; env.glow_hdr_threshold = 1.1
	env.fog_enabled = true; env.fog_density = 0.000045; env.fog_sky_affect = 0.0; env.fog_aerial_perspective = 0.35
	env.ssil_radius = 6.0; env.ssil_intensity = 1.0; env.ssr_max_steps = 72; env.ssr_fade_in = 0.1; env.ssr_fade_out = 1.6; env.ssr_depth_tolerance = 0.6
	# SDFGI is left off on purpose: it turned shaded trees and facades black. Sky light plus a warm fill looks better.
	env.ambient_light_color = Color(0.84, 0.87, 0.70); env.ambient_light_sky_contribution = 0.56
	env.volumetric_fog_density = 0.0; env.volumetric_fog_length = 900.0; env.volumetric_fog_detail_spread = 2.0; env.volumetric_fog_anisotropy = 0.55
	env.adjustment_enabled = true; env.adjustment_contrast = 1.06; env.adjustment_saturation = 1.10
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	cam = Camera3D.new(); cam.far = 42000.0; cam.near = 0.5; cam.fov = 58.0; add_child(cam)
	attrs = CameraAttributesPractical.new(); attrs.auto_exposure_enabled = true; attrs.auto_exposure_scale = 0.30; attrs.auto_exposure_speed = 1.5
	attrs.auto_exposure_min_sensitivity = 60.0; attrs.auto_exposure_max_sensitivity = 260.0; cam.attributes = attrs
	for f: Array in FLOODS:
		var l := OmniLight3D.new()
		l.position = Vector3(f[0], ground(f[0], f[1]) + f[2], f[1]); l.omni_range = f[3]; l.light_energy = f[4]; l.omni_attenuation = 0.8
		l.light_color = Color(1.0, 0.70, 0.36); l.light_specular = 0.0; add_child(l); floods.append(l)
	detail = FacadeDetail.new(); add_child(detail); detail.setup()
	nature = Nature.new(); add_child(nature); nature.setup(load("res://city/kit/trees.res"), ground, city.ground_at); city.pictured.connect(func() -> void: nature.grass_at = Vector3(INF, 0, INF))
	traffic = Traffic.new(); add_child(traffic); traffic.setup(); traffic.height = ground; city.detail = detail; city.nature = nature; city.traffic = traffic
	for n in city.sparse: n.material_override = nature.fars[-1]
	weather = Weather.new(); add_child(weather); weather.setup(self, painter.texture()); var hz := (load("res://assets/budapest/water.tres") as ShaderMaterial).get_shader_parameter("shore_rect") as Vector4; RenderingServer.global_shader_parameter_set("mist_rect", hz)
	lamps = NightLight.new(); add_child(lamps); lamps.setup(); lamps.use(traffic.mat); traffic.walkers.map(lamps.use); lamps.use(nature.mid_mat); city.night = lamps; parked = NearCars.new(); add_child(parked); parked.setup(city)
	for m: ShaderMaterial in nature.fars.slice(1): lamps.use(m)
	for o: Dictionary in city.regions: if o.has("far"): lamps.use(o.far)
	walker = Walker.new(); add_child(walker); walker.setup(city); avatar = Avatar.new(); add_child(avatar); avatar.setup(self)
	_loading("Preparing the picture … the first start after switching on the computer takes longer, up to half a minute")
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true); _ui(); sound = CitySound.new(); add_child(sound); sound.setup(self); birds = Birds.new(); add_child(birds); birds.setup(self); set_hour(hour); set_quality(true); go(0, true); city.update(cam.position, true); started = true


## Ultra is for looks; Normal drops the heavy screen-space and GI passes for smooth flying.
## Ultra draws shadows at 8192, which costs 2 to 6 ms more than 4096. A Mac that has warmed up can no longer hold 30 pictures a second with that
## in the heaviest places, so after two slow seconds the shadows get coarser, and sharp again after five easy ones. keep_quality: for picture tests.
var keep_quality := false
var coarse := 0      # 1 coarser shadows, 2 also drawn a little smaller, 3 also shorter ranges for full trees, 4 smaller still
var _wait := 5.0      # so many easy seconds before a step back; longer after one that had to be taken back at once
var _rose := -100.0      # when the last step back was
var _pace := 0.0
var _slow := 0.0
var _easy := 0.0
## In the street the aim is 60 pictures a second, from the air 30. With 60 a second the wait for the screen hides how much time is left, so a step back is decided by the time the graphics card itself takes.
func _adapt(dt: float) -> void:
	if not ultra or keep_quality or dt > 0.25: return      # one long wait says nothing
	var card := RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()); var ms := maxf(card, 0.0 if street else dt * 1000.0)
	_pace = lerpf(_pace, ms, 0.05); _slow = _slow + dt if _pace > (16.1 if street else 32.5) else 0.0; _easy = _easy + dt if _pace < (14.0 if street else 25.0) else 0.0
	var step := 1 if _slow > (1.0 if street else 2.0) and coarse < 4 else -1 if _easy > _wait and coarse > 0 else 0
	if step == 0: return
	coarse += step; _slow = 0.0; _easy = 0.0; var now := Time.get_ticks_msec() / 1000.0
	if step < 0: _rose = now
	elif now - _rose < 12.0: _wait = minf(_wait * 2.0, 80.0)
	if street: _street_step(); _was_step = coarse
	else: _air_step()


## Steps from the air: reflections, light from wall to wall and fine shadows (6 ms), then small things and shadows less far, then two shadow maps instead of four and fewer full trees; the number of pixels last.
func _air_step() -> void:
	_atlas(); _effects(); _shadows([1600.0, 1600.0, 900.0, 500.0, 500.0][coarse], coarse < 3); city.set_nearness(1.0 if coarse < 2 else 0.6)
	nature.set_ranges(120.0 if coarse < 3 else 85.0, 330.0 if coarse < 3 else 230.0, 42.0); detail.set_radius(210.0 if coarse < 2 else 120.0); traffic.most = 480 if coarse < 2 else 300; get_viewport().scaling_3d_scale = 0.67 if coarse < 4 else 0.6; get_viewport().mesh_lod_threshold = 0.5 if coarse < 1 else 2.0


func _shadows(far: float, four: bool) -> void:
	if is_equal_approx(far, sun.directional_shadow_max_distance) and four == (sun.directional_shadow_mode == DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS): return
	sun.directional_shadow_max_distance = far; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if four else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1 = 80.0 / far; _split()
	for m: ShaderMaterial in nature.fars: m.set_shader_parameter("shadow_end", far)


## Steps in the street: triangles go first, for pixels are cheap (from 0.77 to 0.67 of the size saves 0.9 of 16 ms) and everybody sees a blurred picture. 1 mouldings and trees nearer, by day no glow, 2 coarse houses
## and shadows less far, 3 fewer pixels, 4 smaller shadow maps. The next walk begins with the step the last one ended with.
var _was_step := 0
func _street_step() -> void:
	_atlas(); get_viewport().scaling_3d_scale = 0.77 if coarse < 3 else 0.67; traffic.most = [280, 240, 200, 200, 180][coarse]; _shadows(350.0 if coarse < 2 else 250.0, false)
	env.glow_enabled = coarse < 1 or SkyClock.sun(date, hour).y < 0.12
	detail.set_radius(95.0 if coarse < 1 else 75.0); nature.set_ranges(50.0 if coarse < 1 else 35.0, [150.0, 110.0, 110.0, 100.0, 90.0][coarse], 25.0 if coarse < 4 else 0.0)


## Shade in corners, light from wall to wall and reflections in the picture reach some 200 m. Higher up nothing of them can be seen, but they make the graphics card go over all houses once more (4 ms).
var _low := true
## From high up the coarser shadows cannot be told from the fine ones, and save 2 ms.
var _atlas_now := 0
func _atlas() -> void:
	var size := 2048 if street and coarse > 2 else 8192 if ultra and not street and coarse == 0 and detail._casts else 4096
	if size != _atlas_now: _atlas_now = size; RenderingServer.directional_shadow_atlas_set_size(size, true)
func _near_effects(up: float) -> void:
	detail.cast(up < (80.0 if detail._casts else 72.0)); _atlas()
	if up > (38.0 if detail.above else 45.0) != detail.above: detail.from_above(not detail.above); _effects()
	if up > (130.0 if _low else 110.0) != _low: return
	_low = not _low; _effects()


## From above the roofs (45 m) neither contact shadows nor light from wall to wall can be made out: 1.1 ms. Reflections on the river can, up to 130 m.
func _effects() -> void:
	var fine := ultra and not street; env.ssao_enabled = not detail.above and fine; env.ssil_enabled = not detail.above and fine and coarse == 0; env.ssr_enabled = _low and fine and coarse == 0


## Three sets of values: Ultra from the air, Street on foot and on the scooter while Ultra is chosen, Normal (key G) everywhere.
var street := false
var street_on_foot := true      # tests: Ultra on foot as well
func _set_street() -> void:
	if ultra and not keep_quality and (walker.on and street_on_foot) != street: set_quality(true)


func set_quality(on: bool) -> void:
	ultra = on; street = on and walker.on and street_on_foot and not keep_quality; on = on and not street
	coarse = 0; _slow = 0.0; _easy = 0.0; _wait = 5.0
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_MEDIUM if on else RenderingServer.ENV_SSAO_QUALITY_LOW, true, 0.5, 2, 50.0, 300.0)      # only reaches 300 m from the camera
	_effects(); env.volumetric_fog_enabled = on
	sun.light_angular_distance = 0.0      # a sun with a width shades open ground by mistake: 0.5 by 15 % up to 800 m away, 0.05 still by 8 % at 17:00
	sun.directional_shadow_max_distance = 1600.0 if on else 350.0 if street else 500.0; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if on else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS      # Normal: two maps, 80 and 500 m, 2 ms
	sun.directional_shadow_split_1 = 80.0 / sun.directional_shadow_max_distance; sun.directional_shadow_split_2 = 0.15; sun.directional_shadow_split_3 = 0.45; _split()      # the first map reaches 80 m, not 160: ledges and sills cast shadows, at no cost (28 December, ab.gd)
	for m: ShaderMaterial in nature.fars: m.set_shader_parameter("shadow_end", sun.directional_shadow_max_distance)
	_atlas_now = 0; _atlas()
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM if on else RenderingServer.SHADOW_QUALITY_SOFT_LOW)
	var vp := get_viewport(); vp.use_taa = false; vp.msaa_3d = Viewport.MSAA_DISABLED; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED      # the upscaler smooths edges itself
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_METALFX_TEMPORAL if RenderingServer.get_current_rendering_driver_name() == "metal" else Viewport.SCALING_3D_MODE_FSR2; vp.scaling_3d_scale = 0.77 if street else 0.67      # of 1920 x 1080. In the street pixels are cheap and triangles dear
	vp.mesh_lod_threshold = 0.5 if on else 1.5
	detail.set_radius(210.0 if on else 95.0); nature.set_ranges(120.0 if on else 50.0, 330.0 if on else 150.0, 42.0 if on else 25.0 if street else 0.0)
	city.set_sooner(300.0 if street else 0.0); city.set_nearness(1.0 if on else 0.6); city.mid_r = 6000.0 if on else 1800.0 if street else 4500.0; city.checked = Vector3(INF, 0, INF)
	traffic.street = street; traffic.most = 480 if on else 280 if street else 400; parked.set_reach(42.0 if on else 25.0, 110.0 if on else 60.0); nature.thin_from = 1000.0 if on else 500.0; nature.thin_now()
	env.glow_enabled = true
	if street and _was_step > 0: coarse = _was_step; _street_step()
	set_hour(hour)


func photo() -> void:
	var vp := get_viewport(); var soft := attrs.dof_blur_amount; attrs.dof_blur_amount = minf(soft * 2.0 / vp.scaling_3d_scale, 1.0)      # blur counts in pixels drawn
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS      # the game draws 1920 x 1080 also in full screen; a photograph gets every pixel of the screen
	info.get_parent().visible = false; vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR; vp.scaling_3d_scale = 2.0; vp.use_taa = true; vp.msaa_3d = Viewport.MSAA_4X; RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
	for i in 24: await get_tree().process_frame
	var dir := photo_dir if photo_dir else OS.get_system_dir(OS.SYSTEM_DIR_PICTURES).path_join("Budapest"); DirAccess.make_dir_recursive_absolute(dir)
	var f := dir.path_join("budapest_%s.png" % Time.get_datetime_string_from_system().replace(":", "-")); vp.get_texture().get_image().save_png(f)
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT; attrs.dof_blur_amount = soft; vp.scaling_3d_scale = 1.0; set_quality(ultra); show_writing(not photos.on); print("saved ", f); say("Saved: " + f)


func ground(x: float, z: float) -> float:
	return city.height(x, z)


func show_writing(yes: bool) -> void: info.get_parent().visible = yes
## A short message in the middle of the screen.
func say(t: String) -> void:
	note.text = t; note.modulate.a = 1.0; var w := note.create_tween(); w.tween_interval(2.0); w.tween_property(note, "modulate:a", 0.0, 0.6)


func _ui() -> void:
	var cl := CanvasLayer.new(); add_child(cl); map = CityMap.new(); cl.add_child(map); map.setup(self); map.chosen.connect(visit); names = PlaceNames.new(); cl.add_child(names); cl.move_child(names, 0); names.setup(self)
	var top := CanvasLayer.new(); top.layer = 2; add_child(top); photos = PhotoMode.new(); top.add_child(photos); photos.setup(self); note = Label.new(); note.modulate.a = 0.0; note.add_theme_font_size_override("font_size", 20); note.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7)); note.add_theme_constant_override("outline_size", 6)
	note.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 70); note.grow_horizontal = Control.GROW_DIRECTION_BOTH; note.grow_vertical = Control.GROW_DIRECTION_BEGIN; top.add_child(note)
	info = Label.new(); info.position = Vector2(18, 14); info.add_theme_font_size_override("font_size", 19)
	info.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7)); info.add_theme_constant_override("outline_size", 5); cl.add_child(info)
	finder = Finder.new(); cl.add_child(finder); finder.setup(); finder.chosen.connect(visit)
	var credit := Label.new(); credit.text = "Map data © OpenStreetMap contributors (ODbL)  ·  Generation: godot-osm-city (MIT)"
	credit.add_theme_font_size_override("font_size", 14); credit.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 12)
	credit.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7)); credit.add_theme_constant_override("outline_size", 4); cl.add_child(credit)


func view_transform(i: int) -> Transform3D:
	var t: Vector3
	var m: Array = meta.marks[VIEWS[i][0]]; t = Vector3(m[0], m[1], m[2])
	return Transform3D(Basis(), t + VIEWS[i][1]).looking_at(t + Vector3(0, VIEWS[i][2], 0))


func go(i: int, instant := false) -> void:
	set_walking(false)
	var x := view_transform(i); var e := x.basis.get_euler()
	if fly: fly.kill()
	if instant:
		cam.position = x.origin; yaw = e.y; pitch = e.x; _apply(); return
	fly = create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	fly.tween_property(self, "yaw", yaw + wrapf(e.y - yaw, -PI, PI), 2.5); fly.tween_property(self, "pitch", e.x, 2.5)
	fly.tween_property(cam, "position", x.origin, 2.5)


## On foot or in the air. Going on foot lands on whatever is below the camera: a street, a bridge, a roof.
func set_walking(yes: bool) -> void:
	if yes == walker.on: return
	if fly: fly.kill()
	cam.near = 0.12 if yes else 0.5
	if yes:
		var p := cam.position; city.update(Vector3(p.x, ground(p.x, p.z) + EYE_LEVEL, p.z), true); pitch = clampf(pitch, -0.5, 0.4); avatar.facing = yaw + PI; await walker.enter(p); avatar.was = walker.global_position
	else: walker.leave(); avatar.ride(false); avatar.visible = false
	_set_street()
const EYE_LEVEL := 1.7


## One key: on the scooter, or off it and on foot.
func set_riding(yes: bool) -> void:
	if not walker.on: avatar.ride(yes); await set_walking(true)
	else: avatar.ride(yes)


## To a place found by name: on foot straight onto the street, otherwise to a look at it from the air.
func visit(p: Array) -> void:
	var y := ground(p[2], p[3]); var t := deg_to_rad(p[4]); var walking := walker.on
	if fly: fly.kill()
	if walking: walker.leave(); avatar.speed = 0.0; avatar.visible = false; cam.position = Vector3(p[2], y + (40.0 if (p[1] as String).begins_with("bridge") else 4.0), p[3]); yaw = t; pitch = 0.0; avatar.facing = t + PI; await set_walking(true); return
	var high := 1500.0 if p[1] == "district" else 170.0; var x := Transform3D(Basis(), Vector3(p[2], y + high, p[3]) + Basis(Vector3.UP, t) * Vector3(0, 0, high * 1.3)).looking_at(Vector3(p[2], y, p[3])); var e := x.basis.get_euler()
	cam.position = x.origin; yaw = e.y; pitch = e.x; _apply()


func _apply() -> void: cam.basis = Basis.from_euler(Vector3(pitch, yaw, 0)); _split()
## The sun has four shadow maps, one behind the other. Things that only stand close by need not be drawn into the second to fourth: night.gdshaderinc, FAR_SHADOW, tells the maps apart by their width.
var _step := 0.0
func _split() -> void:
	var first := sun.directional_shadow_max_distance * sun.directional_shadow_split_1; var a := get_viewport().get_visible_rect().size.aspect(); var w := 2.8 * first * tan(deg_to_rad(cam.fov * 0.5)) * sqrt(1.0 + a * a)
	if absf(w - _step) > 0.01 * _step: _step = w; RenderingServer.global_shader_parameter_set("shadow_step", w); traffic.mat.set_shader_parameter("first_map", first * 0.7)


## Share of lit windows by the hours since noon, a guess: homes go dark towards midnight, offices empty after six.
const HOMES: Array[Vector2] = [Vector2(4, 0.5), Vector2(7, 1.0), Vector2(9.5, 1.0), Vector2(11, 0.62), Vector2(12.5, 0.25), Vector2(14, 0.09), Vector2(16, 0.07), Vector2(18, 0.45), Vector2(20, 0.6)]
const OFFICES: Array[Vector2] = [Vector2(4, 1.6), Vector2(6, 1.4), Vector2(8, 0.6), Vector2(10, 0.25), Vector2(12, 0.12), Vector2(17, 0.12), Vector2(19.5, 1.2)]
func _curve(c: Array[Vector2], t: float) -> float:
	if t <= c[0].x: return c[0].y
	for i in range(1, c.size()):
		if t < c[i].x: return lerpf(c[i - 1].y, c[i].y, (t - c[i - 1].x) / (c[i].x - c[i - 1].x))
	return c[-1].y


## The clear sky by the height of the sun in degrees: colour overhead, and at the horizon away from the sun. After sunset the light comes through the ozone layer: the blue hour.
const HEAVEN := [[-15.0, Color(0.012, 0.018, 0.045), Color(0.075, 0.062, 0.062)], [-10.0, Color(0.020, 0.050, 0.155), Color(0.100, 0.115, 0.185)], [-7.0, Color(0.040, 0.110, 0.310), Color(0.180, 0.240, 0.390)], [-4.0, Color(0.085, 0.205, 0.450), Color(0.360, 0.425, 0.565)],
	[0.0, Color(0.150, 0.305, 0.565), Color(0.600, 0.610, 0.680)], [6.0, Color(0.135, 0.340, 0.640), Color(0.640, 0.715, 0.790)], [20.0, Color(0.105, 0.345, 0.700), Color(0.575, 0.735, 0.875)]]
func _heaven(deg: float, k: int) -> Color:
	for i in range(1, HEAVEN.size()):
		if deg < HEAVEN[i][0]: return (HEAVEN[i - 1][k] as Color).lerp(HEAVEN[i][k], clampf((deg - HEAVEN[i - 1][0]) / (HEAVEN[i][0] - HEAVEN[i - 1][0]), 0.0, 1.0))
	return HEAVEN[-1][k]


var cloud_turn := Vector3(0, 0.8, 0)      # direction and height of the sun that the photographed clouds are turned to: in steps, and never while the clock merely runs, or they would jump
var cloud_at := Vector2.ZERO      # the clouds are painted as they are seen from here; they do not shift while one moves about, only after a leap
func set_hour(h: float) -> void:
	if cam and Vector2(cam.position.x, cam.position.z).distance_to(cloud_at) > 1500.0 and not _softly: cloud_at = Vector2(cam.position.x, cam.position.z)
	hour = fposmod(h, 24.0); var free := (int(date) + 2) % 7 > 4; VehicleKit.fill(hour, free)
	if traffic: traffic.weekend = free
	var wn: Dictionary = weather.now; if lamps: weather.arm(snow > 0.0 or wn.mist > 0.00002 or wn.valley > 0.0 or wn.river > 0.0 or wn.wet > 0.0)
	var toward := SkyClock.sun(date, hour); var moon := SkyClock.moon(date, hour); var up := toward.y; var full := SkyClock.phase(date, hour); var w: Dictionary = weather.now; var veil: float = w.veil
	var day := smoothstep(-0.24, 0.14, up); var sunny := smoothstep(-0.04, 0.22, up); var night := 1.0 - smoothstep(-0.12, 0.12, up); var dusk := clampf(1.0 - absf(up) / 0.35, 0, 1)
	if not _softly: cloud_turn = Vector3(snappedf(atan2(toward.z, toward.x), PI / 4), clampf(snappedf(asin(clampf(up, -1.0, 1.0)), 0.25), 0.1, 1.1), 0.0)
	var moonlit := smoothstep(0.03, 0.2, moon.y); var dir := toward if up > -0.08 else (moon if moon.y > 0.06 else Vector3(-0.4, 0.75, 0.4).normalized())
	sun.look_at_from_position(Vector3.ZERO, -dir)
	sun.light_specular = pow(1.0 - veil, 2.0)      # nothing mirrors a sun behind clouds
	sun.light_energy = lerpf(0.018 + 0.045 * full * moonlit, 2.3, sunny) * (1.0 - 0.94 * veil); sun.light_color = Color(0.62, 0.72, 1.0).lerp(Color(1.0, 0.95, 0.86).lerp(Color(1.0, 0.58, 0.30), dusk), 1.0 - night)
	env.ambient_light_color = Color(0.84, 0.87, 0.70).lerp(Color(0.86, 0.87, 0.875), maxf(veil, snow * 0.7)); env.ambient_light_energy = lerpf(0.75, 1.15, day) * (1.0 + 0.15 * veil); env.ambient_light_sky_contribution = lerpf(1.0, 0.56, day); var deg := rad_to_deg(asin(clampf(up, -1.0, 1.0))); env.fog_light_color = Color(0.035, 0.032, 0.04).lerp(_heaven(deg, 2).lerp(Color(0.62, 0.70, 0.80), smoothstep(2.0, 16.0, deg)), smoothstep(-13.0, -5.0, deg))
	env.fog_light_energy = lerpf(0.5, 0.9, day); env.glow_intensity = lerpf(0.75, 0.5, day)
	for i in 7: env.set_glow_level(i, lerpf([0.0, 0.7, 0.6, 0.5, 0.45, 0.35, 0.2][i], [0.0, 0.8, 0.4, 0.1, 0.0, 0.0, 0.0][i], day))      # at night lamps have halos, as in night photographs
	env.glow_hdr_threshold = lerpf(1.1, 3.0, day)      # by day only the sun and what mirrors it glows, not a white wall
	sky.set_shader_parameter("sky_top_c", _heaven(deg, 1))
	sky.set_shader_parameter("sky_horizon_c", _heaven(deg, 2)); sky.set_shader_parameter("belt", Vector4(0.16, 0.055, 0.075, 0.0) * smoothstep(-6.0, -2.0, deg) * (1.0 - smoothstep(-0.5, 2.5, deg)) * (1.0 - veil) + Vector4(0, 0, 0, 0.05 + maxf(-up, 0.0) * 1.5))      # belt: the pink band above the shadow of the earth, opposite the sunset; w = its height
	sky.set_shader_parameter("ground_horizon_c", Color(0.03, 0.03, 0.05).lerp(Color(0.62, 0.70, 0.80), day)); sky.set_shader_parameter("ground_bottom_c", Color(0.03, 0.03, 0.05).lerp(Color(0.50, 0.56, 0.62), day));
	for n: String in ["facade", "props", "water", "outhouse", "outblock", "dist", "kit", "shops", "xmas"] + Array(DirAccess.get_files_at("res://assets/budapest")).filter(func(f: String) -> bool: return f.begins_with("skin_") and f.ends_with(".tres")).map(func(f: String) -> String: return f.get_basename()):
		(load("res://assets/budapest/%s.tres" % n) as ShaderMaterial).set_shader_parameter("night", night)
	sky.set_shader_parameter("sun_dir", toward); var sc := sun.light_color.srgb_to_linear() * lerpf(0.0, 2.3, smoothstep(-0.05, 0.22, up)) * pow(1.0 - veil, 2.0); sky.set_shader_parameter("sun_col", Vector3(sc.r, sc.g, sc.b))
	sky.set_shader_parameter("moon_dir", moon); sky.set_shader_parameter("moon_e", lerpf(0.55, 1.6, night) * (1.0 - veil) * smoothstep(-0.01, 0.05, moon.y)); var rc := Vector3(0.95, 0.40, 0.12) * 0.42 * smoothstep(-0.19, 0.0, up) * (1.0 - smoothstep(0.02, 0.28, up)) * (1.0 - veil); sky.set_shader_parameter("rise_c", rc)
	var late := fposmod(hour - 12.0, 24.0)      # hours since noon
	(load("res://assets/budapest/facade.tres") as ShaderMaterial).set_shader_parameter("lit_hours", Vector2(_curve(HOMES, late), _curve(OFFICES, late)))
	for l in floods: l.visible = up < -0.05
	traffic.set_night(night); lamps.set_night(1.0 - smoothstep(-0.085, -0.045, up))
	traffic.foul = w.rain > 0.2 or w.snow > 0.2; traffic.rain = w.rain > 0.2
	if not auto_time: traffic.set_hour(hour)      # in time-lapse the trams keep their pace
	weather.stars.visible = night > 0.02 and veil < 0.9; weather.stars.basis = SkyClock.turn(SkyClock.epoch(date, hour)); (weather.stars.material_override as ShaderMaterial).set_shader_parameter("strength", (1.0 - smoothstep(-0.20, -0.09, up)) * (1.0 - veil) * (1.0 - 0.35 * full * moonlit))
	for k: String in ["sky_top_c", "sky_horizon_c", "ground_horizon_c"]:      # a closed cover takes the colour out
		var c: Color = sky.get_shader_parameter(k); sky.set_shader_parameter(k, c.lerp(Color(0.085, 0.070, 0.062).lerp(Color(0.522, 0.536, 0.552) if k == "sky_top_c" else Color(0.638, 0.648, 0.660), day), veil))
	var top: Color = (sky.get_shader_parameter("sky_top_c") as Color).srgb_to_linear(); var hor: Color = (sky.get_shader_parameter("sky_horizon_c") as Color).srgb_to_linear(); var am := hor.lerp(top, 0.6); var sl := sun.light_color.srgb_to_linear() * sun.light_energy
	painter.paint({"sun_dir": dir, "sun_light": Vector3(sl.r, sl.g, sl.b) * lerpf(1.0, 0.35, night), "amb": Vector3(am.r, am.g, am.b), "haze_c": Vector3(hor.r, hor.g, hor.b), "city_under": night * 0.026, "coverage": w.cover, "toward": cloud_turn, "veil": veil, "drift": cloud_at}, _softly)
	# what the sky alone gives, for places in the shadow of a cloud (mist.gdshaderinc): the same mixture as the engine's own ambient light
	var share := env.ambient_light_sky_contribution; var flat := env.ambient_light_color.srgb_to_linear() * env.ambient_light_energy; var low := (sky.get_shader_parameter("ground_horizon_c") as Color).srgb_to_linear().lerp((sky.get_shader_parameter("ground_bottom_c") as Color).srgb_to_linear(), 0.6)
	var above := flat.lerp(hor.lerp(top, 0.62), share); var beside := flat.lerp(hor.lerp(top, 0.35).lerp(low, 0.5), share); var below := flat.lerp(low, share); var slope := Vector2(dir.x, dir.z) / maxf(dir.y, 0.1)
	above *= 0.96; beside *= 0.96; below *= 0.96      # measured against the engine with the sun switched off
	RenderingServer.global_shader_parameter_set("cloud_up", Vector4(above.r, above.g, above.b, (1.0 - veil) * smoothstep(0.05, 0.16, up))); RenderingServer.global_shader_parameter_set("cloud_side", Vector4(beside.r, beside.g, beside.b, slope.x)); RenderingServer.global_shader_parameter_set("cloud_down", Vector4(below.r, below.g, below.b, slope.y))
	var mc := Color(hor.r, hor.g, hor.b).lerp(Color(am.r, am.g, am.b), 0.25) * lerpf(1.0, 0.86, day); var ms := sl * 0.16 * sunny * (1.0 - veil)
	RenderingServer.global_shader_parameter_set("mist", Vector4(w.mist, w.valley, w.deep, w.river)); RenderingServer.global_shader_parameter_set("mist_c", Vector3(mc.r, mc.g, mc.b)); RenderingServer.global_shader_parameter_set("mist_sun", Vector3(ms.r, ms.g, ms.b)); RenderingServer.global_shader_parameter_set("mist_dir", toward); RenderingServer.global_shader_parameter_set("wet", w.wet)
	(weather.drops.material_override as ShaderMaterial).set_shader_parameter("light", Vector3(mc.r, mc.g, mc.b) * 1.25)
	env.volumetric_fog_albedo = Color(0.9, 0.93, 1.0); env.volumetric_fog_density = lerpf(0.00006, 0.0003, maxf(dusk * day, night * 0.6))
	(load("res://assets/budapest/facade.tres") as ShaderMaterial).set_shader_parameter("sun_dir", -dir)


## Key B: name, day of the year, snow.
const SEASONS := [["late summer", 244.0, 0.0], ["today", 0.0, 0.0], ["autumn", 296.0, 0.0], ["Christmas", 358.0, 0.0], ["winter", 20.0, 0.0], ["snow", 25.0, 1.0], ["spring", 103.0, 0.0], ["May", 137.0, 0.0], ["midsummer", 172.0, 0.0]]
var season_no := 0
var birds: Birds
var _ticked := 0.0
var _softly := false
var date := 244.0
## Day of the year by the clock of the computer.
func _today() -> float: var t := Time.get_date_dict_from_system(); return float((Time.get_unix_time_from_datetime_dict({"year": t.year, "month": t.month, "day": t.day}) - Time.get_unix_time_from_datetime_dict({"year": t.year, "month": 1, "day": 1})) / 86400 + 1)
var snow := 0.0
func set_date(day: float, white: float) -> void: date = fposmod(day - 1.0, 365.0) + 1.0; snow = white; lamps.set_season(date, white); traffic.dress(date); city.flowers(date > 76.0 and date < 306.0); city.christmas(date > 318.0 or date < 70.0); set_hour(hour)


## Eyes open up in the shade of a street although sky and sunlit fronts are bright; the automatic exposure would do the opposite.
const EXPOSURE := 0.30
var _dim := 0.0
const DAY_DARK := 112.0
var _dark_to := 60.0
var _dim_to := 0.0
var _looks := 0
func _eyes(dt: float) -> void:
	_looks += 1
	if _looks % 12 == 1:
		var day: float = smoothstep(0.10, 0.45, SkyClock.sun(date, hour).y) * (1.0 - 0.8 * weather.now.veil) * (0.0 if cam.position.y < ground(cam.position.x, cam.position.z) - 1.0 else 1.0); _dark_to = lerpf(60.0, DAY_DARK, day)      # by day the shade under trees stays darker than the sun; not in tunnels
		var sunny: float = smoothstep(0.02, 0.15, sun.global_basis.z.y) * (1.0 - weather.now.veil); var gy := ground(cam.position.x, cam.position.z); var low := 1.0 - smoothstep(14.0, 40.0, cam.position.y - gy); var n := 0; _dim_to = 0.0
		if sunny * low > 0.01:
			var ahead := Vector3(-sin(yaw), 0, -cos(yaw))
			for i in 5: var p := cam.position + ahead * (i * 7.0); p.y = ground(p.x, p.z) + 1.2; n += int(detail.shaded(p, sun.global_basis.z))
			_dim_to = sunny * low * n / 5.0
	_dim = _dim_to if keep_quality else move_toward(_dim, _dim_to, dt * 0.6); attrs.auto_exposure_scale = EXPOSURE * (1.0 + 0.30 * _dim); attrs.auto_exposure_min_sensitivity = _dark_to if keep_quality else move_toward(attrs.auto_exposure_min_sensitivity, _dark_to, dt * 60.0)


var started := false      # keys and clicks come in while the city still loads, before map, sound and photo mode exist
func _unhandled_input(ev: InputEvent) -> void:
	if not started: return
	if city.waited == Engine.get_process_frames() and not ev is InputEventMouseButton: return
	if photos.on and photos.take(ev): return
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_RIGHT or ev.button_index == MOUSE_BUTTON_LEFT:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if ev.pressed else Input.MOUSE_MODE_VISIBLE
		elif ev.pressed and walker.on and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: avatar.dist = clampf(avatar.dist * (0.87 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else 1.15), 0.5, 3.0)
		elif ev.pressed and ev.button_index == MOUSE_BUTTON_WHEEL_UP: speed = minf(speed * 1.2, 900.0)
		elif ev.pressed and ev.button_index == MOUSE_BUTTON_WHEEL_DOWN: speed = maxf(speed / 1.2, 4.0)
	elif ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if fly: fly.kill()
		avatar.looked = 0.0; yaw -= ev.relative.x * 0.0028; pitch = clampf(pitch - ev.relative.y * 0.0028, -1.55, 0.6 if walker.on else 1.55)
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode >= KEY_1 and ev.keycode <= KEY_9: go(ev.keycode - KEY_1)
		elif ev.keycode == KEY_X: go(10)
		elif ev.keycode == KEY_N: set_hour(21.5 if SkyClock.sun(date, hour).y > 0.0 else (15.5 if date > 87 and date < 304 else 13.5))
		elif ev.keycode == KEY_C: weather.next()
		elif ev.keycode == KEY_L: sound.set_on(not sound.on)
		elif ev.keycode in [KEY_LEFT, KEY_RIGHT]: set_hour(hour + (0.25 if ev.keycode == KEY_RIGHT else -0.25))
		elif ev.keycode in [KEY_UP, KEY_DOWN]: set_date(date + (5.0 if ev.keycode == KEY_UP else -5.0), snow)
		elif ev.keycode == KEY_B: season_no = (season_no + 1) % SEASONS.size(); set_date(SEASONS[season_no][1] if SEASONS[season_no][1] > 0.0 else _today(), SEASONS[season_no][2])
		elif ev.keycode == KEY_T: auto_time = not auto_time
		elif ev.keycode == KEY_M: traffic.set_enabled(not traffic.enabled)
		elif ev.keycode == KEY_G: set_quality(not ultra)
		elif ev.keycode == KEY_P: photos.set_on(true)
		elif ev.keycode == KEY_TAB: map.toggle()
		elif ev.keycode == KEY_K: map.shown = not map.shown; map.queue_redraw()
		elif ev.keycode == KEY_O: names.set_on(not names.on)
		elif ev.keycode >= KEY_F1 and ev.keycode <= KEY_F9: (map.keep if ev.shift_pressed else map.recall).call(ev.keycode - KEY_F1 + 1)
		elif ev.keycode == KEY_V: set_walking(not walker.on)
		elif ev.keycode == KEY_R: set_riding(not (walker.on and avatar.riding))
		elif ev.keycode == KEY_F: finder.open(); get_viewport().set_input_as_handled()
		elif ev.keycode == KEY_H: info.visible = not info.visible
		elif ev.keycode == KEY_ESCAPE and map.large: map.toggle()
		elif ev.keycode == KEY_ESCAPE: get_tree().quit()


func _process(dt: float) -> void:
	drawn = mini(drawn + 1, 100); _adapt(dt); _eyes(dt)
	if Engine.get_process_frames() % 30 == 1 or not street and city.far_view < 9000.0: city.set_far_view(16000.0 if not street or ground(cam.position.x, cam.position.z) > (90.0 if city.far_view > 9000.0 else 100.0) else 4500.0 if coarse < 2 else 3000.0)      # metres over the Danube
	if drawn > 3: _exit_tree()
	if auto_time: if hour + dt * 0.4 >= 24.0: set_date(date + 1.0, snow)
	if auto_time: set_hour(hour + dt * 0.4)
	elif not keep_quality:      # the clock runs; the light follows every half minute
		_ticked += dt
		if _ticked > 30.0: _softly = true; set_hour(hour + _ticked / 3600.0); _softly = false; _ticked = 0.0
	var k := func(a: Key, b: Key) -> float: return 0.0 if finder.visible else float(Input.is_physical_key_pressed(a)) - float(Input.is_physical_key_pressed(b))
	var mv := Vector3(k.call(KEY_D, KEY_A), 0, k.call(KEY_S, KEY_W)); var lift: float = k.call(KEY_E, KEY_Q)
	get_viewport().use_occlusion_culling = cam.position.y < ground(cam.position.x, cam.position.z) + 45.0      # no use from the air
	_apply(); lamps.follow(cam.position); Stream.follow(cam.position); city.update(cam.position); detail.update(cam.position); _near_effects(cam.position.y - ground(cam.position.x, cam.position.z)); nature.update(cam.position); traffic.look = Vector2(-sin(yaw), -cos(yaw)) if pitch > -0.8 else Vector2.ZERO; traffic.update(cam.position, dt); parked.update(cam.position, dt); birds.update(cam.position, hour * 3600.0 + _ticked)
	if walker.on:
		avatar.step(mv, Input.is_physical_key_pressed(KEY_SHIFT), Input.is_physical_key_pressed(KEY_SPACE) and not finder.visible, dt)
	elif mv != Vector3.ZERO or lift != 0.0:
		if fly: fly.kill()
		cam.position += (cam.basis * mv + Vector3.UP * lift) * speed * dt * (4.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0)
		cam.position.y = maxf(cam.position.y, ground(cam.position.x, cam.position.z) + 1.7)
	var gy := ground(cam.position.x, cam.position.z); var lat := 47.4975 - rad_to_deg(cam.position.z / 6378137.0); var lon := 19.055 + rad_to_deg(cam.position.x / (6378137.0 * cos(deg_to_rad(47.4975))))
	info.text = "BUDAPEST   %s   %02d:%02d   %s   %d fps\nground %.1f m, camera %.0f m above sea level   (%.5f, %.5f)\n%s · drag to look\n1-9 landmarks · X XII. district · N day/night · B season (%s) · C weather · L sound · T time-lapse · arrows time and date · M movement · G quality (%s)\nP photo mode · Tab map · K small map · O names · F1-F9 kept views (Shift keeps) · V walk or fly · R scooter · F find · H hide" % [SkyClock.date_name(date), int(hour), int(fposmod(hour, 1.0) * 60), weather.kind, Engine.get_frames_per_second(), gy + WATER_ASL, cam.position.y + WATER_ASL, lat, lon, ("%d km/h · W/S throttle and brake · A/D steer · Space brake · Shift faster · R get off" % roundi(absf(avatar.speed) * 3.6) if avatar.riding else "WASD walk · Shift run · Space jump") if walker.on else "WASD + Q/E fly · Shift faster · wheel speed", SEASONS[season_no][0], "ultra" if ultra else "normal"]
