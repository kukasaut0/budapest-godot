## Search for a street or a place by name (city/places.json, made by tools/budapest/places.py). Accents and capitals do not matter.
class_name Finder
extends PanelContainer

signal chosen(place: Array)
const SHOWN := 9
var places := []
var plain := PackedStringArray()
var hits := []
var line: LineEdit
var list: ItemList


func setup() -> void:
	visible = false; set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); position += Vector2(-230, 130); custom_minimum_size = Vector2(460, 0)
	var box := VBoxContainer.new(); add_child(box); line = LineEdit.new(); line.placeholder_text = "Street or place, for example: kazinczy, vii"; box.add_child(line)
	list = ItemList.new(); list.auto_height = true; list.focus_mode = Control.FOCUS_NONE; box.add_child(list)
	line.text_changed.connect(_look); line.gui_input.connect(_key); list.item_clicked.connect(func(i: int, _p: Vector2, _b: int) -> void: _take(i))


static func fold(s: String) -> String:
	s = s.to_lower()
	for p: Array in [["á", "a"], ["é", "e"], ["í", "i"], ["ó", "o"], ["ö", "o"], ["ő", "o"], ["ú", "u"], ["ü", "u"], ["ű", "u"], ["-", " "], [".", " "], [",", " "]]: s = s.replace(p[0], p[1])
	return " ".join(s.split(" ", false))


func load_places() -> void:
	if places.is_empty():
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://city/places.json")) if FileAccess.file_exists("res://city/places.json") else null
		if j is Array: places = j
		for p: Array in places: plain.push_back(fold(p[0] + " " + p[1]))
func open() -> void: load_places(); visible = true; line.text = ""; _look(""); line.grab_focus()
func close() -> void: visible = false; line.release_focus()


## Every word must begin a word of the entry; whole beginnings come first, then the order of the file.
func find(q: String) -> Array:
	var words := fold(q).split(" ", false); var out := []
	if words.is_empty(): return out
	for i in plain.size():
		var s := " " + plain[i]; var ok := true
		for w in words: if not s.contains(" " + w): ok = false; break
		if ok: out.push_back([(0 if plain[i].begins_with(fold(q)) else 100000) + (0 if fold(places[i][0]) == fold(q) else 20000) + i, places[i]])
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0]); return out.slice(0, SHOWN).map(func(a: Array) -> Array: return a[1])


func _look(q: String) -> void:
	hits = find(q); list.clear(); list.visible = hits.size() > 0
	for h: Array in hits: list.add_item("%s   (%s)" % [h[0], h[1]])
	if hits.size(): list.select(0)
	reset_size()


func _key(ev: InputEvent) -> void:
	if not (ev is InputEventKey and ev.pressed): return
	var at: int = list.get_selected_items()[0] if list.get_selected_items().size() else 0
	match ev.keycode:
		KEY_ESCAPE: close()
		KEY_ENTER, KEY_KP_ENTER: _take(at)
		KEY_DOWN: if hits.size(): list.select(mini(at + 1, hits.size() - 1))
		KEY_UP: if hits.size(): list.select(maxi(at - 1, 0))
		_: return
	accept_event()


func _take(i: int) -> void:
	if i < hits.size(): var h: Array = hits[i]; close(); chosen.emit(h)
