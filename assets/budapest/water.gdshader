shader_type spatial;
#include "surf.gdshaderinc"
#include "night.gdshaderinc"
uniform sampler2D shore_tex : filter_linear_mipmap, repeat_disable;      // land 1, Danube 0, whole city
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec4 shore_rect;
// What the water itself throws back, without the sky in it: middle of what a satellite measured on cloudless days of all seasons (satellite.py), 0.050 0.060 0.043 with the sky. High water is twice as bright and brown, low water half as bright.
const vec3 DEEP = vec3(0.040, 0.049, 0.025); const vec3 SHALLOW = vec3(0.064, 0.067, 0.037); const vec3 LAKE = vec3(0.024, 0.031, 0.014);
uniform float night = 0.0;
uniform vec4 boats[8];      // x, z, half length along the heading (traffic.gd)
uniform vec4 glow_a[20];      // floodlit fronts and bridges (night.gd): ends of the line on the map, then foot, top, strength; colour
uniform vec4 glow_b[20];
uniform vec4 glow_c[20];
uniform int glows = 0;
varying vec3 w; varying float still; varying float pool;      // lakes and streams have black corners, swimming pools blue ones, the Danube white
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; still = 1.0 - COLOR.r; pool = still * COLOR.b; }
float wave(vec2 p) {   // the Danube flows south (+z)
	return texture(noise_tex, p * 0.011 - TIME * vec2(0.0006, 0.0055)).r + 0.55 * texture(noise_tex, p * 0.043 - TIME * vec2(-0.004, 0.014)).r
		+ 0.28 * texture(noise_tex, p * 0.17 - TIME * vec2(0.012, 0.03)).r;
}
// Lamps and floodlit fronts mirrored in the waves. Seen flat, every light becomes a long upright streak: wave faces tilted towards or away
// from the eye mirror it over a wide range of depth, but hardly sideways.
vec3 mirrored(vec3 eye, vec3 n, float grain) {
	vec2 h = w.xz - eye.xz; float far = max(length(h), 0.5); h /= far; vec2 side = vec2(-h.y, h.x);
	float t = max(eye.y - w.y, 0.3) / far + 2.0 * dot(n.xz, h) * 0.55; vec2 dir = normalize(h + side * dot(n.xz, side) * 0.5 * min(t + 0.08, 1.0));
	float wide = 0.045 + 0.10 * min(t, 1.0); vec3 sum = vec3(0.0);
	for (int i = 0; i < 11; i++) {
		float s = 9.0 * pow(1.52, float(i) + grain); vec4 m = lamp_map(w.xz + dir * s); float k = m.r + m.g; if (k < 0.02) continue;
		float e = (12.0 / s - t) / (wide + 5.0 / s); sum += (SODIUM * m.r + LED * m.g) * k * k * exp(-e * e) * 0.55;
	}
	for (int i = 0; i < glows; i++) {
		vec2 a = glow_a[i].xy - w.xz; vec2 b = glow_a[i].zw - glow_a[i].xy; float q = dir.x * b.y - dir.y * b.x; if (abs(q) < 0.01) continue;
		float s = (a.x * b.y - a.y * b.x) / q; float u = (a.x * dir.y - a.y * dir.x) / q; if (s < 1.0) continue;
		float soft = 0.02 + 0.03 * s / length(b); float across = smoothstep(-soft, soft, u) * smoothstep(1.0 + soft, 1.0 - soft, u);
		float lo = (glow_b[i].x / s - t) / wide; float hi = (glow_b[i].y / s - t) / wide;
		sum += glow_c[i].rgb * glow_b[i].z * across * 0.5 * (hi / sqrt(1.0 + hi * hi) - lo / sqrt(1.0 + lo * lo));
	}
	float c = clamp(dot(normalize(eye - w), n), 0.0, 1.0); return sum * (0.03 + 0.97 * pow(1.0 - c, 4.0));
}
void fragment() {
	float d = length(VERTEX); float f = 1.0 - smoothstep(200.0, 2600.0, d); float e = 0.35 + d * 0.002; float c = wave(w.xz);
	vec2 g = vec2(c - wave(w.xz + vec2(e, 0.0)), c - wave(w.xz + vec2(0.0, e))) / e;
	f *= mix(1.0, 0.35, still); vec3 n = normalize(vec3(g.x * 0.85 * f, 1.0, g.y * 0.85 * f)); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float z = textureLod(depth_tex, SCREEN_UV, 0.0).r; vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); float thick = max(-p.z / p.w + VERTEX.z, 0.0);
	float shore = 0.0; vec2 uv = (w.xz - shore_rect.xy) / shore_rect.zw; if (all(greaterThan(uv, vec2(0.0))) && all(lessThan(uv, vec2(1.0)))) shore = textureLod(shore_tex, uv, 0.7).r;
	shore = mix(shore, 0.12, still);
	float silt = texture(noise_tex, w.xz * vec2(0.004, 0.0011) - vec2(0.0, TIME * 0.0004)).r;
	vec3 col = mix(mix(DEEP, LAKE, still), SHALLOW, clamp(shore * 0.9 + (silt - 0.5) * 0.5, 0.0, 1.0));
	col = mix(col, vec3(0.072, 0.34, 0.385), pool);
	float foam = smoothstep(0.32, 0.5, shore) * smoothstep(0.95, 1.12, c) * 0.5 + (1.0 - smoothstep(0.0, 0.5, thick)) * 0.25 * f * (1.0 - still);
	for (int i = 0; i < 8; i++) {      // foam at the hull and a widening V behind each boat
		vec2 q = w.xz - boats[i].xy; float hl = length(boats[i].zw); if (hl < 1.0 || dot(q, q) > 90000.0) continue;
		vec2 h = boats[i].zw / hl; float u = -dot(q, h) + hl * 0.8; float s = abs(q.x * h.y - q.y * h.x); if (u < 0.0) continue;
		float arm = s - hl * 0.16 - u * 0.17; float fade = exp(-u / (hl * 5.0)); float wide = 0.7 + u * 0.03; float churn = 0.5 + 0.5 * texture(noise_tex, w.xz * 0.09).r + 0.3 * c;
		foam += fade * churn * (0.55 * exp(-arm * arm / (wide * wide)) + 0.45 * step(hl * 1.7, u) * exp(-s * s / (hl * 0.5)));
	}
	ALBEDO = mix(col, vec3(0.6), clamp(foam, 0.0, 0.6)); ROUGHNESS = mix(0.20, 0.07, f) + foam * 0.4; SPECULAR = 0.55;
	float gl = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0); EMISSION = night * (vec3(0.0006, 0.0009, 0.0015) + gl * vec3(0.0035, 0.0030, 0.0034) * (0.5 + c * 0.6));
	if (lamp_rect.w > 0.01) { float grain = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)) + TIME * 7.0)); EMISSION += mirrored(CAMERA_POSITION_WORLD, n, grain) * lamp_rect.w * (1.0 - 0.7 * clamp(foam, 0.0, 1.0)) + ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX) * 0.4; }
	HAZE
}
