shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Christmas lights, huts and trees (xmas.py, prop_kit.gd "xm_"), from 15 November to 6 January. COLOR.a 1: a surface, UV = (roughness, how much it glows at night; -1 ice and -2 its boards, until 10 March).
// COLOR.a 0: a bulb, one triangle turned to the camera: UV = corner, UV2 = (radius in metres, phase). It never gets smaller than a point of the picture, only fainter.
uniform float night = 0.0;
varying flat float bulb; varying flat float faint; varying flat float phase; varying vec3 local;
void vertex() {
	local = VERTEX; bulb = 1.0 - step(0.5, COLOR.a); phase = UV2.y; faint = 1.0;
	if (bulb > 0.5) {
		float d = distance((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); float r = max(UV2.x, d * 0.00075); faint = pow(UV2.x / r, 1.5);
		VERTEX += inverse(mat3(MODEL_MATRIX)) * (INV_VIEW_MATRIX[0].xyz * UV.x + INV_VIEW_MATRIX[1].xyz * UV.y) * r;
	}
	if (season.x > (bulb < 0.5 && UV.y < -0.5 ? 69.0 : 7.0) && season.x < 319.0) VERTEX = vec3(0.0);
}
void fragment() {
	if (bulb > 0.5) {
		if (dot(UV, UV) > 1.0) discard;
		NORMAL = VIEW; ALBEDO = vec3(0.35); ROUGHNESS = 0.4; EMISSION = COLOR.rgb * (0.12 + night * 7.0 * faint * (0.82 + 0.18 * sin(TIME * (0.8 + phase) + phase * 40.0)));
	} else {
		vec3 n = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); NORMAL = dot(n, VIEW) < 0.0 ? -n : n; vec3 c = COLOR.rgb;
		if (abs(UV.x - 0.93) < 0.004) {      // boards, 14 cm wide, each of its own shade
			vec3 q = local / 0.14; float u = abs(dFdx(local.x)) + abs(dFdy(local.x)) > abs(dFdx(local.z)) + abs(dFdy(local.z)) ? q.x : q.z; float w = fwidth(u); float joint = smoothstep(0.5 - 0.05 - w, 0.5, abs(fract(u) - 0.5)) * (1.0 - smoothstep(0.3, 0.8, w));
			c *= (0.78 + 0.44 * fract(sin(floor(u) * 12.9898) * 43758.5453)) * (1.0 - 0.65 * joint);
		}
		ROUGHNESS = UV.x; SPECULAR = 0.3;
		if (UV.x > 0.965) {      // branches of a fir: sprays that point outwards and down, dark gaps between them
			float a = atan(local.z, local.x); float r = length(local.xz); float w = fwidth(r) * 9.0; vec2 q = vec2(a * (6.0 + 5.0 * floor(r * 1.6)), local.y * 7.0 + r * 5.0); float n = mix(season_noise(q * vec2(3.4, 1.0) + floor(r * 1.6) * 7.0), 0.5, smoothstep(0.4, 1.6, w)); float f = mix(season_noise(q * vec2(14.0, 5.0)), 0.5, smoothstep(0.15, 0.6, w));
			if (n * 0.7 + f * 0.3 < 0.36) discard;
			c *= 0.35 + 1.5 * n * (0.5 + f);
		}
		if (UV.y < -0.5 && UV.y > -1.5) {      // ice, white where skates have cut it
			vec2 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xz; float cut = 0.6 * season_noise(w * vec2(0.9, 0.35)) + 0.4 * season_noise(w * 4.0); float line = smoothstep(0.90, 1.0, season_noise(vec2(w.x * 9.0 + 3.0 * sin(w.y * 0.6), w.y * 0.5))) * (1.0 - smoothstep(0.02, 0.10, fwidth(w.x)));
			c *= mix(0.72, 1.15, cut) + 0.35 * line; ROUGHNESS = mix(0.10, 0.42, cut); SPECULAR = 0.5;
		}
		ALBEDO = UV.y < -0.5 ? c : snowed(c, VERTEX, NORMAL, INV_VIEW_MATRIX, 0.85);
		EMISSION = COLOR.rgb * max(UV.y, 0.0) * (0.06 + 0.94 * night) + ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX);
	}
	THING_SKY HAZE
}
