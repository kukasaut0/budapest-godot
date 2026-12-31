shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Street models. COLOR.a 0 = instance paint; UV = (roughness, metallic); INSTANCE_CUSTOM = (paint rgb, hash)
// UV2 - 1 = place on the picture sheet (posters in the upper half, signs below); UV2.y - 3 for pictures lit at night
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic; uniform float night = 0.0;
uniform vec4 shut[8];      // level crossings near the camera that are closed or closing: x, z, radius, 0 open - 1 closed (traffic.gd)
global uniform vec4 parked;
varying flat float blink; varying flat vec3 paint; varying flat float isp; varying flat float pic; varying flat float lit; varying flat float smoothed; varying vec2 suv;
void vertex() {
	blink = 0.0;
	if (UV2.x < -0.5) {
		vec2 o = MODEL_MATRIX[3].xz; float f = 0.0; for (int i = 0; i < 8; i++) if (distance(o, shut[i].xy) < shut[i].z) f = max(f, shut[i].w);
		if (UV2.x > -1.5) { float a = f * f * (3.0 - 2.0 * f) * 1.52; vec3 q = VERTEX - vec3(0.0, 0.92, 0.0); VERTEX = vec3(q.x * cos(a) - q.y * sin(a), 0.92 + q.x * sin(a) + q.y * cos(a), q.z); }      // the boom comes down
		else if (UV2.y > 1.5) blink = f > 0.0 ? 0.0 : 3.0; else blink = f > 0.0 ? 1.0 + UV2.y : 0.0;
	}
	if (UV.y > 1.5) VERTEX = vec3(0.0, 0.2, 0.0) + (VERTEX - vec3(0.0, 0.2, 0.0)) * mix(1.0, clamp(distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz) / 110.0, 1.0, 26.0), night);      // lamps of the airfield stay a dot of light from afar
	smoothed = step(8.0, UV2.y);      // statues: rounded, with the normals of the model
	if (INSTANCE_CUSTOM.a >= 1.0 && fract(fract(INSTANCE_CUSTOM.a) * 97.31) > parked[int(INSTANCE_CUSTOM.a) - 1]) VERTEX = vec3(0.0);      // away at this hour, vehicle_kit.gd
	paint = INSTANCE_CUSTOM.rgb; isp = 1.0 - step(0.5, COLOR.a); pic = step(0.5, UV2.x); lit = step(2.5, UV2.y); suv = UV2 - vec2(1.0, 1.0 + 2.0 * lit);
	if (pic > 0.5 && suv.y < 0.5) { float h = floor(INSTANCE_CUSTOM.a * 15.99); suv.x += mod(h, 8.0) * 0.125; suv.y += floor(h / 8.0) * 0.25; if (suv.y > 0.5) suv.y -= 0.5; }      // other posters on every pillar
}
void fragment() {
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); vn = dot(vn, VIEW) < 0.0 ? -vn : vn;
	if (smoothed > 0.5) { vec3 sn = normalize(NORMAL); vn = dot(sn, vn) < 0.0 ? -sn : sn; }
	NORMAL = vn;
	vec3 c = mix(COLOR.rgb, paint, isp);
	if (pic > 0.5) { vec4 t = texture(sheet, suv); if (t.a < 0.5) discard; c = t.rgb * 0.75; EMISSION = t.rgb * lit * night * 0.9; }
	ALBEDO = c; ROUGHNESS = UV.x; METALLIC = UV.y > 1.5 ? 0.0 : UV.y; if (UV.y > 1.5) { ALBEDO = c * 0.6; EMISSION += c * night * 3.5; } SPECULAR = 0.5; CLEARCOAT = isp; CLEARCOAT_ROUGHNESS = 0.08;
	if (blink > 2.5) EMISSION += vec3(1.0, 0.98, 0.92) * 1.6 * step(fract(TIME * 0.7), 0.5); else if (blink > 0.5) EMISSION += vec3(2.6, 0.05, 0.03) * step(fract(TIME * 0.9 + 0.5 * floor(blink - 0.5)), 0.5);      // white while the line is free, two red lamps by turns while a train comes
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 0.85); WET(0.10) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); THING_SKY HAZE
}
