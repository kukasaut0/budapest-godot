// Weather for every surface. It would cost 2 to 6 ms a frame even in fair weather, so shaders contain it only when WEATHER is defined:
// weather.gd puts that line into copies of all shaders and swaps them in while there is mist, wet or snow.
// Shadows of the clouds (cloud_painter.gd). Under a cloud a surface loses the light of the sun and keeps that of the sky: instead of what the engine works out, cloud_up/side/down light it by where it looks.
global uniform sampler2D cloud_map : filter_linear, repeat_disable, hint_default_white;
global uniform vec4 cloud_rect;      // corner of the map, 1 / its width, height of the ground it is drawn for
global uniform vec4 cloud_up; global uniform vec4 cloud_side; global uniform vec4 cloud_down;      // light of the sky from above, the sides, below; cloud_up.w = strength, cloud_side.w and cloud_down.w = slope of the sunlight in x and z
float cloud_shade(vec3 at) { vec2 a = (at.xz - vec2(cloud_side.w, cloud_down.w) * (at.y - cloud_rect.w) - cloud_rect.xy) * cloud_rect.z; return a == clamp(a, 0.0, 1.0) ? (1.0 - textureLod(cloud_map, a, 0.0).r) * cloud_up.w : 0.0; }
vec3 cloud_sky(vec3 n) { float y = n.y * n.y; return mix(cloud_side.rgb, n.y > 0.0 ? cloud_up.rgb : cloud_down.rgb, y); }
#define CLOUDED if (cloud_up.w > 0.0) { float cs = cloud_shade((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); if (cs > 0.002) { EMISSION += ALBEDO * (1.0 - METALLIC) * cloud_sky((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) * AO * cs; ALBEDO *= 1.0 - cs; } }
#ifdef WEATHER
// Weather for every surface (set by weather.gd). mist = (evenly spread, per metre; lying in the valley, per metre; how high that lies, metres; over the river, per metre)
global uniform vec4 mist; global uniform vec3 mist_c; global uniform vec3 mist_sun; global uniform vec3 mist_dir; global uniform float wet;
global uniform sampler2D mist_shore : filter_linear_mipmap, repeat_disable; global uniform vec4 mist_rect;
float mist_noise(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f); vec4 a = vec4(0.0, 1.0, 57.0, 58.0) + i.x + i.z * 57.0 + i.y * 113.0; vec4 h = fract(sin(a) * 43758.5453); vec4 k = fract(sin(a + 113.0) * 43758.5453);
	vec4 m = mix(h, k, f.y); return mix(mix(m.x, m.y, f.x), mix(m.z, m.w, f.x), f.z);
}
// from the eye along v for so many metres: rgb = its colour, a = how much it hides. The valley part is solved exactly, the river part in eight steps.
vec4 mist_ray(vec3 eye, vec3 v, float far, float jitter, float time) {
	float depth = mist.x * far;
	if (mist.y > 0.0) { float k = v.y / mist.z; float at_eye = mist.y * exp(-max(eye.y + 2.0, 0.0) / mist.z); depth += at_eye * (abs(k * far) < 0.001 ? far : (1.0 - exp(-clamp(k * far, -60.0, 60.0))) / k); }
	if (mist.w > 0.0) {      // only the part of the ray that is low enough
		const float TOP = 26.0; float a = 0.0; float b = min(far, 5000.0); if (abs(v.y) > 0.0001) { float t = (TOP - eye.y) / v.y; if (v.y < 0.0) a = max(a, t); else b = min(b, t); } else if (eye.y > TOP) b = 0.0;
		if (b > a) for (int i = 0; i < 8; i++) {
			float u = (float(i) + jitter) / 8.0; float t = a + (b - a) * u * u; float dt = (b - a) * (2.0 * u) / 8.0; vec3 p = eye + v * t; vec2 q = (p.xz - mist_rect.xy) / mist_rect.zw; float land = textureLod(mist_shore, q, 2.6).r;
			float puff = mist_noise(vec3(p.x * 0.016, p.y * 0.05, p.z * 0.016 - time * 0.03)) * 0.65 + mist_noise(vec3(p.x * 0.06, p.y * 0.14, p.z * 0.06 - time * 0.05)) * 0.35;
			depth += mist.w * dt * (1.0 - smoothstep(0.15, 0.85, land)) * smoothstep(0.22, 0.70, puff) * exp(-max(p.y, 0.0) / 8.0);
		}
	}
	float toward = max(dot(v, mist_dir), 0.0); return vec4(mist_c + mist_sun * (0.34 + 0.5 * pow(toward, 5.0) + 0.9 * pow(toward, 40.0)), 1.0 - exp(-depth));
}
vec4 mist_at(vec3 vertex, mat4 inv_view, vec2 at, float time) {
	vec3 eye = inv_view[3].xyz; float far = length(vertex); return mist_ray(eye, normalize(mat3(inv_view) * vertex), far, fract(52.9829189 * fract(dot(at, vec2(0.06711056, 0.00583715)) + time * 7.0)), time);
}
#define HAZE CLOUDED if (mist.x + mist.y + mist.w > 0.0) { vec4 mz = mist_at(VERTEX, INV_VIEW_MATRIX, FRAGCOORD.xy, TIME); ALBEDO *= 1.0 - mz.a; METALLIC *= 1.0 - mz.a; SPECULAR *= 1.0 - mz.a; ROUGHNESS = mix(ROUGHNESS, 1.0, mz.a); EMISSION = mix(EMISSION, mz.rgb, mz.a); }
// rain on whatever faces up: darker where it soaks in, shiny on top; k = how much it soaks in
#define WET(k) if (wet > 0.0) { float wu = smoothstep(0.25, 0.85, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y) * wet; ALBEDO *= 1.0 - (k) * wu; ROUGHNESS = mix(ROUGHNESS, min(ROUGHNESS, 0.32), wu); SPECULAR = (k) == 0.32 ? SPECULAR : mix(SPECULAR, 0.5, wu); }
#else
#define HAZE CLOUDED
#define WET(k)
#endif
