## Sits a standing figure of people_kit.gd on the scooter of avatar.gd: hips on the seat, soles on the floorboard, back a little forward, head up,
## fingers closed round the grips. Worked out once, corner by corner, as a mesh in the scooter's own space (front +z); people.gdshader then leaves it as it is.
extends RefCounted
# measured on the scooter, metres; x for one side, the other is its mirror image
const HIP := Vector3(0.095, 0.875, -0.24)      # seat 0.78 + half a thigh
const ANKLE := Vector3(0.125, 0.345, 0.035)      # floorboard 0.25; the shield begins at z 0.30
const GRIP := Vector3(0.275, 0.915, 0.305)      # middle of the bar where the hand closes
const BAR := 0.016
const LEAN := 0.24
# the figure as it stands: arms hang with the forearms already half forward, palms inwards
const WRIST := Vector3(0.262, 1.007, 0.23)
const ALONG := Vector3(0, -0.707, 0.707)      # wrist to fingers
const FLAT := 0.013      # half a hand's thickness
const PALM := 0.082      # from the wrist to where the bar lies


static func _bent(a: Vector3, b: Vector3, l1: float, l2: float, pole: Vector3) -> Vector3:      # the joint between a and b
	var d := b - a; var l := minf(d.length(), (l1 + l2) * 0.999); var u := d.normalized(); var x := (l1 * l1 - l2 * l2 + l * l) / (2.0 * l)
	return a + u * x + (pole - u * pole.dot(u)).normalized() * sqrt(maxf(l1 * l1 - x * x, 0.0))


static func pose(mesh: ArrayMesh, high: Vector4, deep: Vector4) -> ArrayMesh:
	var a := mesh.surface_get_arrays(0); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var nr: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var w: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]
	var hip := Vector3(0.095, high.x, deep.x); var knee := Vector3(0.095, high.y, deep.y); var ankle := Vector3(0.093, 0.085, 0.0); var shoulder := Vector3(0.19, high.z, deep.z); var elbow := Vector3(0.25, high.w, deep.w); var neck := Vector3(0, high.z + 0.05, deep.z)
	# legs
	var knee1 := _bent(HIP, ANKLE, hip.distance_to(knee), knee.distance_to(ankle), Vector3(0.12, 0.5, 0.86))
	var thigh := Quaternion((knee - hip).normalized(), (knee1 - HIP).normalized()); var shin := Quaternion((ankle - knee).normalized(), (ANKLE - knee1).normalized()); var foot := Quaternion.IDENTITY
	# back
	var back := Quaternion(Vector3.RIGHT, LEAN); var shoulder1 := HIP + back * (shoulder - hip); var neck1 := HIP + back * (neck - hip)
	# hand: lies over the bar, its back up and a little to the rear, thumb inwards
	var fore_down := 0.30; var fwd := Vector3(0, -sin(fore_down), cos(fore_down)); var up := Vector3(0, cos(fore_down), sin(fore_down))
	var hand := (Basis(fwd, Vector3.LEFT, up) * Basis(ALONG, Vector3(0, 0.707, 0.707), Vector3.RIGHT).inverse()).get_rotation_quaternion()
	var over := BAR + FLAT; var wrist1 := GRIP + up * over - fwd * PALM
	# arm
	var elbow1 := _bent(shoulder1, wrist1, shoulder.distance_to(elbow), elbow.distance_to(WRIST), Vector3(0.55, -1.0, -0.35))
	var upper := Quaternion((elbow - shoulder).normalized(), (elbow1 - shoulder1).normalized()); var f1 := (wrist1 - elbow1).normalized(); var fore := Quaternion((WRIST - elbow).normalized(), f1)
	var o0 := fore * Vector3.RIGHT; var o1 := up; o0 = (o0 - f1 * o0.dot(f1)).normalized(); o1 = (o1 - f1 * o1.dot(f1)).normalized(); var twist := o0.signed_angle_to(o1, f1); var reach := elbow.distance_to(WRIST); var f0 := (WRIST - elbow) / reach
	for i in v.size():
		var side := -1.0 if v[i].x < 0.0 else 1.0; var m := Vector3(side, 1, 1); var p := v[i] * m; var n := nr[i] * m
		var leg := w[i * 4] / 255.0; var low := w[i * 4 + 1] / 255.0; var arm := w[i * 4 + 2] / 255.0; var far := w[i * 4 + 3] / 255.0; var q: Quaternion; var r: Vector3
		if arm == 0.0:      # the inner side of a leg only half belongs to it, which shows once the knees are bent
			leg = maxf(leg, 1.0 - smoothstep(high.x - 0.20, high.x - 0.08, p.y)); if p.y < high.x - 0.2: low = 1.0 - smoothstep(knee.y - 0.07, knee.y + 0.07, p.y)
		if arm > 0.0:
			q = back.slerp(upper, arm); r = shoulder1 + q * (p - shoulder)
			if far > 0.0:
				var t := clampf((p - elbow).dot(f0) / reach, 0.0, 1.0); q = upper.slerp(Quaternion(f1, twist * smoothstep(0.05, 0.95, t)) * fore, far); r = elbow1 + q * (p - elbow)
				var s := (p - WRIST).dot(ALONG); var h := smoothstep(-0.02, 0.025, s) * far
				if h > 0.0:
					var roll := maxf(s - PALM, 0.0) / over; var out := p.x - lerpf(WRIST.x, 0.247, clampf(s / 0.2, 0.0, 1.2)); var wide := (p - WRIST).dot(Vector3(0, 0.707, 0.707)); var qh := hand
					var r1 := GRIP + Vector3.LEFT * wide + up * (over + out) + fwd * (minf(s, PALM) - PALM)
					if roll > 0.0: r1 = GRIP + Vector3.LEFT * wide + (up * cos(roll) + fwd * sin(roll)) * (over + out); qh = Quaternion(Vector3.RIGHT, roll) * hand
					r = r.lerp(r1, h); q = q.slerp(qh, h)
		else:
			var chest := smoothstep(high.x - 0.04, high.x + 0.14, p.y) * (1.0 - leg); q = Quaternion.IDENTITY.slerp(back, chest).slerp(thigh, leg); r = HIP + q * (p - hip)
			if low > 0.0:
				q = thigh.slerp(shin, low); r = knee1 + q * (p - knee); var f := 1.0 - smoothstep(0.06, 0.14, p.y)
				if f > 0.0: q = shin.slerp(foot, f); r = ANKLE + q * (p - ankle)
			var head := smoothstep(neck.y - 0.02, neck.y + 0.07, p.y)
			if head > 0.0: q = back.slerp(Quaternion(Vector3.RIGHT, 0.03), head); r = neck1 + q * (p - neck)
		v[i] = r * m; nr[i] = (q * n) * m
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = nr; var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); made.custom_aabb = AABB(Vector3(-0.9, -0.1, -0.9), Vector3(1.8, 2.2, 1.8)); return made
