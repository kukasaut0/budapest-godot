// where a vehicle stands this frame; shared by vehicle.gdshader and vehicle_glass.gdshader
void vertex() {
	part = COLOR.a; lamp = UV2.x; paint = INSTANCE_CUSTOM.rgb; paint2 = paint;
	tint = COLOR.rgb; room = VERTEX.yz; if (lamp > 2.5 && lamp < 3.5 && abs(NORMAL.z) > 0.6) lamp = 2.7;
	if (!moving) { if (INSTANCE_CUSTOM.a >= 1.0 && fract(fract(INSTANCE_CUSTOM.a) * 97.31) > parked[int(INSTANCE_CUSTOM.a) - 1]) VERTEX = vec3(0.0); }      // away at this hour: vehicle_kit.gd, filled
	bool close = distance(MODEL_MATRIX[3].xyz, near_eye.xyz) < (moving ? first_map : near_eye.w); if (FAR_SHADOW ? (moving || near) && (close || full) : !moving && !full && close) VERTEX = vec3(0.0);      // the second to fourth shadow map show parked cars as they stand in the tiles, and no moving ones close by
	if (moving) {
		int id = int(INSTANCE_CUSTOM.x + 0.5); line = id; paint = paints[id % 16]; paint2 = paints[(id / 16) % 16] * 0.45; float back = 1.0 - blend; vec2 d = INSTANCE_CUSTOM.yz; vec3 f = MODEL_MATRIX[2].xyz; float run = length(d);
		float t = -INSTANCE_CUSTOM.w * back; mat2 r = mat2(vec2(cos(t), -sin(t)), vec2(sin(t), cos(t))); VERTEX.xz = r * VERTEX.xz; NORMAL.xz = r * NORMAL.xz;
		vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - vec3(d.x, f.y / max(length(f.xz), 0.01) * run * sign(dot(f.xz, d) + 0.0001), d.y) * back; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	}
}
