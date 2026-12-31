## Where the sun, the moon and the stars stand over Budapest. Low-precision formulas of the Astronomical Almanac: the sun within about
## 0.01 degrees, the moon within about 0.3. Day = day of the year 2027 (1 = 1 January), hour = the clock on the wall, summer time included.
class_name SkyClock
extends RefCounted

const LAT := 47.4975
const LON := 19.055
const SUMMER := Vector2(87.0 + 2.0 / 24.0, 304.0 + 3.0 / 24.0)      # 28 March 2:00 to 31 October 3:00


static func summer_time(day: float, hour: float) -> bool: var d := day + hour / 24.0; return d >= SUMMER.x and d < SUMMER.y
## Days since noon UT on 1 January 2000.
static func epoch(day: float, hour: float) -> float: return 9861.5 + day - 1.0 + (hour - (2.0 if summer_time(day, hour) else 1.0)) / 24.0
## Turns the sky (x to the vernal equinox, z to the pole star) into the world (x east, y up, z south).
static func turn(n: float) -> Basis:
	var t := deg_to_rad(fposmod(280.46061837 + 360.98564736629 * n + LON, 360.0)); var p := deg_to_rad(LAT)
	return Basis(Vector3(-sin(t), cos(p) * cos(t), sin(p) * cos(t)), Vector3(cos(t), cos(p) * sin(t), sin(p) * sin(t)), Vector3(0, sin(p), -cos(p)))


static func _ecliptic(lon: float, lat: float, n: float) -> Vector3:
	var e := deg_to_rad(23.439 - 0.0000004 * n); var l := deg_to_rad(lon); var b := deg_to_rad(lat); var v := Vector3(cos(b) * cos(l), cos(b) * sin(l), sin(b))
	return Vector3(v.x, v.y * cos(e) - v.z * sin(e), v.y * sin(e) + v.z * cos(e))
static func _sun(n: float) -> Vector3: var g := deg_to_rad(357.528 + 0.9856003 * n); return _ecliptic(280.460 + 0.9856474 * n + 1.915 * sin(g) + 0.020 * sin(2.0 * g), 0.0, n)
static func _moon(n: float) -> Vector3:
	var r := func(a: float, b: float) -> float: return deg_to_rad(fposmod(a + b * n, 360.0))
	var m: float = r.call(134.963, 13.064993); var f: float = r.call(93.272, 13.229350); var d: float = r.call(297.850, 12.190749); var s: float = r.call(357.528, 0.9856003)
	return _ecliptic(218.316 + 13.176396 * n + 6.289 * sin(m) + 1.274 * sin(2.0 * d - m) + 0.658 * sin(2.0 * d) + 0.214 * sin(2.0 * m) - 0.186 * sin(s) - 0.114 * sin(2.0 * f), 5.128 * sin(f) + 0.281 * sin(m + f) + 0.278 * sin(m - f) + 0.173 * sin(2.0 * d - f), n)


## The air lifts what stands near the horizon by half a degree.
static func _lifted(v: Vector3) -> Vector3:
	var a := rad_to_deg(asin(clampf(v.y, -1, 1))); if a < -1.5: return v
	var up := deg_to_rad(a + 1.02 / tan(deg_to_rad(a + 10.3 / (a + 5.11))) / 60.0); var flat := Vector2(v.x, v.z).normalized() * cos(up); return Vector3(flat.x, sin(up), flat.y)


static func sun(day: float, hour: float) -> Vector3: var n := epoch(day, hour); return _lifted(turn(n) * _sun(n))
static func moon(day: float, hour: float) -> Vector3: var n := epoch(day, hour); var v := turn(n) * _moon(n); return _lifted((v - Vector3(0, 0.0165, 0)).normalized())      # we stand on the earth, not at its middle
## Lit share of the moon's face.
static func phase(day: float, hour: float) -> float: var n := epoch(day, hour); return (1.0 - _sun(n).dot(_moon(n))) * 0.5
static func azimuth(v: Vector3) -> float: return fposmod(rad_to_deg(atan2(v.x, -v.z)), 360.0)
static func altitude(v: Vector3) -> float: return rad_to_deg(asin(clampf(v.y, -1, 1)))
## Hour of the clock at which the sun crosses this height, before (-1) or after (1) noon.
static func when(day: float, height: float, side: int) -> float:
	var a := 12.7 if side > 0 else 0.0; var b := 23.99 if side > 0 else 12.7
	for i in 24:
		var m := (a + b) * 0.5
		if (altitude(sun(day, m)) > height) == (side > 0): a = m
		else: b = m
	return a
const MONTHS := ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
const LENGTHS := [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
static func date_name(day: float) -> String:
	var d := int(day)
	for i in 12:
		if d <= LENGTHS[i]: return "%d %s" % [d, MONTHS[i]]
		d -= LENGTHS[i]
	return "31 December"
