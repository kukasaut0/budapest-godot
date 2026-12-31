## Names over what one sees (key O): bridges, stations, churches, museums, hills ... of places.json, the nearest and best known first.
class_name PlaceNames
extends Control

const REACH := {"district": 0.0, "street": 0.0, "square": 900.0, "neighbourhood": 5000.0, "summit": 6000.0, "bridge": 3500.0, "station": 2500.0, "metro station": 700.0, "sight": 2200.0, "church": 1400.0}
const LIFT := {"neighbourhood": 90.0, "summit": 25.0, "bridge": 22.0, "church": 38.0, "sight": 34.0, "station": 26.0}
const MOST := 34
var main: Node
var on := false
var chosen := []      # [name, place, how far within its reach 0-1]
var _wait := 0.0


func setup(m: Node) -> void: main = m; set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
func set_on(v: bool) -> void: on = v; _wait = 0.0; chosen = []; queue_redraw()


func _letters(f: float) -> int: return 17 if f < 0.35 else 14
func _box(s: Vector2, t: String, f: float) -> Rect2: var w := ThemeDB.fallback_font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, _letters(f)); return Rect2(s - Vector2(w.x * 0.5, w.y), w)


func _process(dt: float) -> void:
	if not on or not is_visible_in_tree(): return
	queue_redraw(); _wait -= dt; if _wait > 0.0: return
	_wait = 0.4; main.finder.load_places(); var c: Vector3 = main.cam.position; var up := maxf(c.y - main.ground(c.x, c.z), 2.0); var wide := clampf(0.35 + up / 260.0, 0.35, 1.6); var found := []
	for p: Array in main.finder.places:
		var kind := (p[1] as String).get_slice(",", 0); var r: float = REACH.get(kind, 1100.0) * wide; var d := Vector2(p[2] - c.x, p[3] - c.z).length(); if d < r and d > 25.0: found.push_back([d / r, p, kind])
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); var used: Array[Rect2] = []; var next := []; var free := Rect2(Vector2.ZERO, size).grow_individual(-8, -(120 if main.info.visible else 8), -8, -40)
	for f: Array in found:
		if next.size() >= MOST: break
		var p: Array = f[1]; var at := Vector3(p[2], main.ground(p[2], p[3]) + LIFT.get(f[2], 18.0), p[3]); if main.cam.is_position_behind(at): continue
		var b := _box(main.cam.unproject_position(at), p[0], f[0]).grow(4); if not free.encloses(b) or used.any(func(u: Rect2) -> bool: return u.intersects(b)) or next.any(func(n: Array) -> bool: return n[0] == p[0]): continue
		used.push_back(b); next.push_back([p[0], at, f[0]])
	chosen = next


func _draw() -> void:
	if not on: return
	var font := ThemeDB.fallback_font
	for n: Array in chosen:
		if main.cam.is_position_behind(n[1]): continue
		var s: Vector2 = main.cam.unproject_position(n[1]); var o := _box(s, n[0], n[2]).position + Vector2(0, font.get_ascent(_letters(n[2]))); var z := _letters(n[2])
		draw_line(s + Vector2(0, 2), s + Vector2(0, 9), Color(1, 1, 1, 0.7), 1.5); draw_string_outline(font, o, n[0], HORIZONTAL_ALIGNMENT_LEFT, -1, z, 6, Color(0.05, 0.09, 0.16, 0.8)); draw_string(font, o, n[0], HORIZONTAL_ALIGNMENT_LEFT, -1, z, Color.WHITE.lerp(Color(0.80, 0.86, 0.94), n[2]))
