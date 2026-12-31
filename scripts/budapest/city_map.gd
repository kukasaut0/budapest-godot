## The map: small in the corner (key K: on and off), large with key Tab: drag and wheel move it, a click goes there. North is up. Pins are the
## kept views: Shift+F1..F9 keeps the present one (place, date, hour, weather), F1..F9 returns to it; they lie in user://views.json.
class_name CityMap
extends Control

signal chosen(place: Array)
const SMALL := 230.0
# kind of place (places.json) -> [seen from this many pixels a metre on, letter size, colour]
const KINDS := {"district": [0.0, 20, Color(0.45, 0.25, 0.45)], "neighbourhood": [0.05, 14, Color(0.35, 0.33, 0.40)], "station": [0.06, 13, Color(0.15, 0.25, 0.55)], "metro station": [0.10, 12, Color(0.10, 0.35, 0.60)],
	"bridge": [0.06, 13, Color(0.20, 0.35, 0.50)], "summit": [0.08, 12, Color(0.40, 0.28, 0.15)], "sight": [0.16, 12, Color(0.55, 0.20, 0.10)], "square": [0.20, 12, Color(0.30, 0.30, 0.30)], "park": [0.16, 12, Color(0.15, 0.40, 0.15)], "church": [0.30, 11, Color(0.45, 0.30, 0.20)],
	"museum": [0.26, 11, Color(0.50, 0.25, 0.15)], "theatre": [0.30, 11, Color(0.50, 0.25, 0.15)], "baths": [0.22, 11, Color(0.10, 0.40, 0.50)], "street": [0.55, 11, Color(0.30, 0.30, 0.32)]}
var main: Node
var tex: Texture2D
var info := {}
var large := false
var shown := true
var centre := Vector2.ZERO      # metres
var zoom := 0.1      # pixels a metre
var views := {}
var file := "user://views.json"
var _coming := false      # the picture is being read in the background
var places := []
var _drag := Vector2.INF
var _moved := 0.0


func setup(m: Node) -> void:
	main = m; set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE; clip_contents = true
	if ResourceLoader.exists("res://city/map.res") and FileAccess.file_exists("res://city/map.json"): info = JSON.parse_string(FileAccess.get_file_as_string("res://city/map.json")); _coming = ResourceLoader.load_threaded_request("res://city/map.res") == OK
	if FileAccess.file_exists(file): var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(file)); if v is Dictionary: views = v


func toggle() -> void:
	if tex == null: return
	large = not large; mouse_filter = Control.MOUSE_FILTER_STOP if large else Control.MOUSE_FILTER_IGNORE; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if large:
		centre = Vector2(main.cam.position.x, main.cam.position.z); zoom = 0.22
		if places.is_empty(): main.finder.load_places(); places = main.finder.places
	else: main.info.visible = _text
	if large: _text = main.info.visible; main.info.visible = false
	_hold(); queue_redraw()


## The map stays on the screen; where it is smaller than that, in the middle.
var _text := true
func _hold() -> void:
	var o := Vector2(info.x0, info.z0); var w := Vector2(info.w, info.h) * float(info.m); var half := size * 0.5 / zoom
	for i in 2: centre[i] = o[i] + w[i] * 0.5 if half[i] * 2.0 > w[i] else clampf(centre[i], o[i] + half[i], o[i] + w[i] - half[i])


func keep(n: int) -> void:
	var p: Vector3 = main.walker.global_position + Vector3(0, Walker.EYE, 0) if main.walker.on else main.cam.position; views[str(n)] = [p.x, p.y, p.z, main.yaw, main.pitch, main.date, main.hour, main.snow, main.weather.kind, main.cam.fov, main.walker.on]
	var f := FileAccess.open(file, FileAccess.WRITE); f.store_string(JSON.stringify(views)); f.close(); main.say("View %d kept" % n)
func recall(n: int) -> void:
	if not views.has(str(n)): main.say("No view kept as %d (Shift+F%d keeps one)" % [n, n]); return
	var v: Array = views[str(n)]; if main.fly: main.fly.kill()
	main.set_walking(false); main.cam.position = Vector3(v[0], v[1], v[2]); main.yaw = v[3]; main.pitch = v[4]; main.hour = v[6]; main.weather.be(v[8], true); main.set_date(v[5], v[7]); main.cam.fov = v[9]; main.say("View %d" % n)
	if v[10]: main.set_walking(true)


func _process(_dt: float) -> void:
	if _coming and ResourceLoader.load_threaded_get_status("res://city/map.res") != ResourceLoader.THREAD_LOAD_IN_PROGRESS: _coming = false; tex = ResourceLoader.load_threaded_get("res://city/map.res")
	if shown or large: queue_redraw()


func _draw() -> void:
	if tex == null: return
	var here := Vector2(main.cam.position.x, main.cam.position.z)
	if large: _hold(); _sheet(Rect2(Vector2.ZERO, size), centre, zoom, here)
	elif shown:
		var up: float = maxf(main.cam.position.y - main.ground(here.x, here.y), 0.0); var wide := clampf(700.0 + up * 4.0, 700.0, 7000.0); _sheet(Rect2(size - Vector2(SMALL + 16, SMALL + 16), Vector2(SMALL, SMALL)), here, SMALL / wide, here)


func _sheet(r: Rect2, c: Vector2, z: float, here: Vector2) -> void:
	draw_rect(r.grow(2), Color(0, 0, 0, 0.55)); draw_rect(r, Color(0.93, 0.92, 0.88)); var m: float = info.m; var o := Vector2(info.x0, info.z0); var at := func(p: Vector2) -> Vector2: return r.get_center() + (p - c) * z
	var src := Rect2((c - o) / m - r.size / (2.0 * z * m), r.size / (z * m)); var whole := Rect2(0, 0, info.w, info.h); var cut := src.intersection(whole)
	if cut.size.x > 0: draw_texture_rect_region(tex, Rect2(r.position + (cut.position - src.position) * z * m, cut.size * z * m), cut)
	if large: _names(r, at, z)
	for k: String in views:
		var p: Vector2 = at.call(Vector2(views[k][0], views[k][2])); if r.grow(-6).has_point(p): draw_circle(p, 9, Color.WHITE); draw_circle(p, 8, Color(0.12, 0.28, 0.58)); draw_string(ThemeDB.fallback_font, p + Vector2(-4, 5), k, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color.WHITE)
	var q: Vector2 = at.call(here)
	if r.has_point(q):      # where one stands and what one sees
		var d := Vector2(-sin(main.yaw), -cos(main.yaw)); var s := Vector2(-d.y, d.x); var half := tan(deg_to_rad(main.cam.fov * 0.5)) * get_viewport_rect().size.aspect()
		draw_colored_polygon(PackedVector2Array([q, q + (d + s * half) * 34.0, q + (d - s * half) * 34.0]), Color(0.85, 0.15, 0.10, 0.22)); draw_colored_polygon(PackedVector2Array([q + d * 11, q - d * 7 + s * 7, q - d * 3, q - d * 7 - s * 7]), Color(0.85, 0.15, 0.10))
	var step := 50.0      # a scale
	for v: float in [100.0, 200.0, 500.0, 1000.0, 2000.0, 5000.0]: if v * z < r.size.x * 0.4: step = v
	var a := r.position + Vector2(18 if large else 10, r.size.y - (44 if large else 10)); draw_line(a, a + Vector2(step * z, 0), Color(0.1, 0.1, 0.1), 3.0); draw_string(ThemeDB.fallback_font, a + Vector2(0, -6), "%d m" % step if step < 1000 else "%d km" % (step / 1000), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.1, 0.1, 0.1))
	if large: draw_string(ThemeDB.fallback_font, Vector2(16, 26), "Drag and wheel: move and zoom · click: go there · Tab: close · map data © OpenStreetMap contributors", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.1, 0.1, 0.1))


func _names(r: Rect2, at: Callable, z: float) -> void:
	var taken: Array[Rect2] = []; var font := ThemeDB.fallback_font
	for p: Array in places:
		var kind := (p[1] as String).get_slice(",", 0); var k: Array = KINDS.get(kind, [0.35, 11, Color(0.25, 0.25, 0.25)])
		if z < k[0] or (kind == "district" and z > 0.3): continue
		var q: Vector2 = at.call(Vector2(p[2], p[3])); if not r.has_point(q): continue
		var w := font.get_string_size(p[0], HORIZONTAL_ALIGNMENT_LEFT, -1, k[1]); var b := Rect2(q - Vector2(w.x * 0.5, w.y * 0.6), w).grow(3); if taken.any(func(t: Rect2) -> bool: return t.intersects(b)): continue
		taken.push_back(b); var o := q + Vector2(-w.x * 0.5, w.y * 0.2); draw_string_outline(font, o, p[0], HORIZONTAL_ALIGNMENT_LEFT, -1, k[1], 5, Color(1, 1, 1, 0.8)); draw_string(font, o, p[0], HORIZONTAL_ALIGNMENT_LEFT, -1, k[1], k[2]); if taken.size() > 160: return


func _gui_input(ev: InputEvent) -> void:
	if not large: return
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			if ev.pressed: _drag = ev.position; _moved = 0.0
			elif _drag.is_finite():
				_drag = Vector2.INF
				if _moved < 6.0:
					var w: Vector2 = centre + (ev.position - size * 0.5) / zoom
					for k: String in views: if ((Vector2(views[k][0], views[k][2]) - centre) * zoom + size * 0.5).distance_to(ev.position) < 9.0: toggle(); recall(int(k)); return
					toggle(); chosen.emit(["", "map", w.x, w.y, rad_to_deg(main.yaw)])
		elif ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var was: Vector2 = centre + (ev.position - size * 0.5) / zoom; zoom = clampf(zoom * (1.2 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 1.2), 0.03, 1.6); centre = was - (ev.position - size * 0.5) / zoom; _hold()
		accept_event()
	elif ev is InputEventMouseMotion and _drag.is_finite(): centre -= ev.relative / zoom; _hold(); _moved += ev.relative.length(); accept_event()
