shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
// COLOR.a as a byte: 0-251 flat, covering and direction (flatroofs.py), 63 plastered end wall, 255 pitched. Texture runs along the slope of each facet.
varying vec3 w;
float h11(float p) { p = fract(p * 0.1031); p *= p + 33.33; return fract((p + p) * p); }
float h21(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
// colour factor of a flat roof; tilt: the ribs of metal sheets, along dir's side
vec3 covering(int code, vec2 p, float px, out vec2 tilt, out float rough) {
	int kind = code < 60 ? 0 : code == 60 ? 1 : code == 61 ? 2 : code < 124 ? 3 : 4; float a = radians(1.5) * float(code - (kind == 3 ? 64 : kind == 4 ? 124 : 0));
	vec2 d = kind == 1 || kind == 2 ? vec2(1.0, 0.0) : vec2(cos(a), sin(a)); vec2 s = vec2(-d.y, d.x); vec2 q = vec2(dot(p, d), dot(p, s)); tilt = vec2(0.0); rough = 0.95;
	float big = texture(noise_tex, p * 0.011).r; float mid = texture(noise_tex, p * 0.045 + 0.4).r; float fine = mix(texture(noise_tex, p * 0.9).r, 0.5, smoothstep(0.05, 0.4, px));
	float pond = smoothstep(0.56, 0.72, mid); vec3 c = vec3(mix(0.90, 1.08, big));
	if (kind == 0) {      // felt: strips 1 m wide, lapped joints with bitumen squeezed out, later repairs, dried puddles
		float i = floor(q.y); float e = abs(fract(q.y) - 0.5); float j = q.x / 7.5 + h11(i + 7.0); float ex = abs(fract(j) - 0.5) * 7.5; float near = 1.0 - smoothstep(0.03, 0.30, px);
		c *= mix(1.0, mix(0.90, 1.08, h21(vec2(i, floor(j)))), 1.0 - smoothstep(0.4, 1.6, px)); c *= 1.0 - 0.38 * near * max(smoothstep(0.455, 0.485, e), smoothstep(3.70, 3.73, ex));
		vec2 cell = floor(vec2(q.x / 6.0, q.y / 3.0)); float fix_ = step(0.955, h21(cell + 31.0)); c *= mix(1.0, 0.70, fix_ * (1.0 - smoothstep(1.0, 5.0, px))); c *= mix(0.92, 1.07, fine) * mix(1.0, 0.86, pond * 0.8); c = mix(c, c * vec3(1.10, 1.07, 1.0), smoothstep(0.70, 0.62, mid) * smoothstep(0.54, 0.60, mid) * 0.6);
	} else if (kind == 1) { c *= mix(0.80, 1.18, fine) * mix(0.94, 1.05, mid); c *= mix(vec3(1.0), vec3(0.86, 0.92, 0.74), smoothstep(0.62, 0.8, texture(noise_tex, p * 0.021 + 0.7).r) * 0.5);
	} else if (kind == 2) { c *= mix(0.70, 1.25, fine) * mix(vec3(1.15, 0.86, 0.70), vec3(0.88, 1.04, 0.86), smoothstep(0.35, 0.62, mid));
	} else if (kind == 3) {      // welded sheets 2 m wide, dirt where water stands
		float e = abs(fract(q.y / 2.0) - 0.5) * 2.0; c *= 1.0 - 0.16 * smoothstep(0.955, 0.975, e) * (1.0 - smoothstep(0.03, 0.35, px)); c *= mix(vec3(1.0), vec3(0.80, 0.78, 0.72), pond * 0.55) * mix(0.96, 1.03, fine); rough = 0.65;
	} else {      // trapezoidal sheets: ribs every 30 cm, sheets 1 m wide and 8 m long, streaks of dirt along them
		float f = 1.0 - smoothstep(0.04, 0.20, px); float ph = q.y * 20.944; tilt = s * cos(ph) * 0.42 * f; c *= mix(1.0, 0.86 + 0.16 * sin(ph), f);
		float i = floor(q.y); float j = q.x / 8.0; c *= mix(1.0, mix(0.95, 1.04, h21(vec2(i, floor(j)))), 1.0 - smoothstep(0.5, 2.0, px)); c *= 1.0 - 0.22 * smoothstep(3.95, 3.98, abs(fract(j) - 0.5) * 8.0) * (1.0 - smoothstep(0.04, 0.4, px));
		c *= mix(0.86, 1.06, texture(noise_tex, vec2(q.x * 0.02, q.y * 0.45)).r); rough = 0.5;
	}
	return c;
}
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(vn, VIEW) < 0.0) vn = -vn;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(vn, 0.0)).xyz);
	vec3 t = length(n.xz) < 0.02 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), n)); vec3 b = cross(n, t);
	vec2 uv = vec2(dot(w, t), dot(w, b));
	int code = int(COLOR.a * 255.0 + 0.5); float px = max(length(fwidth(w.xz)), 1e-4);
	if (code < 252 && code != 63) {
		vec2 tilt; float rough; vec3 f = covering(code, w.xz, px, tilt, rough); ALBEDO = COLOR.rgb * f; ROUGHNESS = rough; SPECULAR = 0.42; NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + vec3(tilt.x, 0.0, tilt.y)), 0.0)).xyz);
	} else if (code == 252) {      // sheets on a sloping hall: ribs down the slope, rust at the laps
		float f = 1.0 - smoothstep(0.04, 0.20, px); float ph = uv.x * 25.0; float lap = abs(fract(uv.y / 2.4 + 0.5) - 0.5) * 2.4; float old = texture(noise_tex, vec2(uv.x * 0.25, uv.y * 0.03)).r;
		vec3 f3 = vec3(mix(0.88, 1.08, texture(noise_tex, w.xz * 0.02).r)) * mix(1.0, 0.84 + 0.18 * sin(ph), f) * mix(0.80, 1.08, old); f3 *= 1.0 - 0.22 * (1.0 - smoothstep(0.02, 0.05, lap)) * (1.0 - smoothstep(0.04, 0.4, px)); f3 = mix(f3, f3 * vec3(0.92, 0.68, 0.52), smoothstep(0.66, 0.80, texture(noise_tex, uv * 0.06 + 0.2).r) * 0.45);
		ALBEDO = COLOR.rgb * f3; ROUGHNESS = 0.55; SPECULAR = 0.42; NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + t * cos(ph) * 0.42 * f), 0.0)).xyz);
	} else {
	float sat = max(COLOR.r, max(COLOR.g, COLOR.b)) - min(COLOR.r, min(COLOR.g, COLOR.b));
	float copper = step(COLOR.r * 1.15, COLOR.g);
	float layer = code == 63 ? 3.0 : (sat > 0.05 && copper < 0.5 ? 0.0 : 1.0);
	float scale = code == 63 ? 2.8 : layer < 0.5 ? 4.0 : 1.9;      // the picture shows 19 tiles across and 11 courses: 21 x 36 cm
	vec4 s = surf(uv / scale, layer); vec3 far = surf(uv * 0.021 + 0.3, 3.0).rgb;
	float grime = texture(noise_tex, w.xz * 0.04).r; float streak = texture(noise_tex, vec2(uv.x * 0.35, uv.y * 0.03)).r;
	vec3 c = COLOR.rgb * mix(vec3(1.0), s.rgb, copper > 0.5 ? 0.25 : 0.95) * mix(vec3(1.0), far, 0.25) * mix(0.70, 1.22, grime) * mix(0.82, 1.12, streak);
	if (copper > 0.5) { float seam = abs(fract(uv.x / 0.6) - 0.5); c *= mix(1.0, 0.72, (1.0 - smoothstep(0.02, 0.05, seam)) * (1.0 - smoothstep(0.02, 0.2, fwidth(uv.x)))); }
	if (COLOR.a > 0.5 && copper < 0.5) { vec2 rel = texture(surf_n, vec3(uv / scale, layer)).xy; c *= (1.0 - 0.55 * smoothstep(0.44, 0.22, rel.y)) * (1.0 - 0.30 * smoothstep(0.16, 0.42, abs(rel.x - 0.5))); }      // shade under each course and between the tiles
	// lichen and soot on old tiles
	c = mix(c, c * vec3(0.62, 0.66, 0.52), COLOR.a * smoothstep(0.58, 0.8, texture(noise_tex, w.xz * 0.013 + w.y * 0.01).r) * 0.6);
	bool wall = code == 63; if (wall) c = COLOR.rgb * mix(0.86, 1.06, grime) * mix(0.93, 1.04, streak);
	ALBEDO = c; ROUGHNESS = mix(0.95, clamp(s.a + 0.1, 0.45, 1.0), wall ? 0.0 : COLOR.a); SPECULAR = 0.42;
	NORMAL = normalize((VIEW_MATRIX * vec4(bump(uv / scale, layer, n, t, b, wall ? 0.12 : copper > 0.5 ? 0.15 : 0.9), 0.0)).xyz);
	}
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 1.0); WET(0.34) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE
}
