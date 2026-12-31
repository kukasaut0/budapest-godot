class_name GeoJsonProjector
extends RefCounted

# East = +x, North = -z. Keeps Dhaka GeoJSON coordinates in local world metres.
const ORIGIN_LAT := 47.4975
const ORIGIN_LON := 19.0550
const EARTH_R := 6378137.0
const DEG := PI / 180.0

var _cos_lat := cos(ORIGIN_LAT * DEG)


func project(lat: float, lon: float) -> Vector2:
	var x := (lon - ORIGIN_LON) * DEG * EARTH_R * _cos_lat
	var north := (lat - ORIGIN_LAT) * DEG * EARTH_R
	return Vector2(x, -north)


# A GeoJSON geometry can be Polygon or MultiPolygon.
func outer_rings(geom: Dictionary) -> Array:
	var out := []
	match geom.get("type"):
		"Polygon":
			out.append(_ring_to_pts(geom["coordinates"][0]))
		"MultiPolygon":
			for poly in geom["coordinates"]:
				out.append(_ring_to_pts(poly[0]))
	return out


func lines(geom: Dictionary) -> Array:
	var out := []
	match geom.get("type"):
		"LineString":
			out.append(_line_to_pts(geom["coordinates"]))
		"MultiLineString":
			for seg in geom["coordinates"]:
				out.append(_line_to_pts(seg))
	return out


func _ring_to_pts(ring: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	var n := ring.size()
	var count := n
	if n > 1 and ring[0][0] == ring[n - 1][0] and ring[0][1] == ring[n - 1][1]:
		count = n - 1
	for k in count:
		var c: Array = ring[k]
		if c.size() >= 2 and _is_num(c[0]) and _is_num(c[1]):
			out.push_back(project(float(c[1]), float(c[0])))   # [lon, lat]
	return out


func _line_to_pts(line: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for c in line:
		if c is Array and c.size() >= 2 and _is_num(c[0]) and _is_num(c[1]):
			out.push_back(project(float(c[1]), float(c[0])))
	return out


func _is_num(v: Variant) -> bool:
	return typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT
