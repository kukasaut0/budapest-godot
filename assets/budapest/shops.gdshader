shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Mapped shopfronts (shops.py). UV2 = (kind, seed). Kinds: 0 painted wood, metal or stone; 1 glass with a room behind it
// (UV = metres, COLOR = width / 10, trade / 32, open in the evening); 2 lettering; 3 awning; 4 hanging sign
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic; uniform float night = 0.0;
varying vec3 w; varying flat vec2 info; varying flat vec4 fc;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; info = UV2; fc = COLOR; }
float h1(float x) { return fract(sin(x * 127.1 + 3.7) * 43758.5453); }
vec4 pick(vec2 origin, vec2 size, vec2 p, float lod) { vec2 m = min(vec2(0.5) * exp2(lod), size * 0.5); return textureLod(sheet, (origin + clamp(p * size, m, size - m)) / vec2(2048.0, 4096.0), lod); }
void fragment() {
	vec3 vn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(vn, VIEW) < 0.0) vn = -vn; NORMAL = vn; int kind = int(info.x + 0.5); SPECULAR = 0.4;
	vec3 c = fc.rgb; float rough = 0.55; vec3 em = vec3(0.0);
	if (kind == 1) {
		vec3 n = normalize((INV_VIEW_MATRIX * vec4(vn, 0.0)).xyz); vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n)); vec3 v = normalize(w - CAMERA_POSITION_WORLD); float dist = distance(w, CAMERA_POSITION_WORLD);
		float W = fc.r * 10.0; float cat = floor(fc.g * 32.0); bool late = fc.b > 0.5; const float D = 3.4; const float H = 2.95;
		if (dot(dFdx(w), t) * dFdx(UV.x) + dot(dFdy(w), t) * dFdy(UV.x) < 0.0) t = -t;
		vec3 r = vec3(dot(v, t), v.y, max(-dot(v, n), 0.02)); vec2 p = UV; float shade = 1.0;
		float tz = D / r.z; float tx = r.x > 0.0 ? (W - p.x) / r.x : -p.x / min(r.x, -0.0001); float ty = r.y > 0.0 ? (H - p.y) / r.y : -p.y / min(r.y, -0.0001); float tt = min(tz, min(tx, ty)); vec3 q = vec3(p, 0.0) + r * tt;
		float lod = clamp(log2((dist + tt) * 0.10), 0.0, 6.0); vec2 cell = vec2(mod(cat, 4.0) * 512.0, floor(cat / 4.0) * 384.0); vec3 room;
		if (tz <= tx && tz <= ty) { float reps = max(floor(W / 3.6 + 0.5), 1.0); room = pick(cell, vec2(512.0, 384.0), vec2(fract(q.x / W * reps), 1.0 - q.y / H), lod).rgb; }
		else if (tx < ty) { room = pick(cell, vec2(512.0, 384.0), vec2(fract(q.z / D), 1.0 - q.y / H), lod + 1.0).rgb * 0.72; }
		else if (r.y > 0.0) { room = vec3(0.72); vec2 l = abs(fract(q.xz / vec2(1.3, 1.1)) - 0.5); room += 1.6 * (1.0 - smoothstep(0.10, 0.16, max(l.x, l.y))); }
		else { room = mix(vec3(0.24, 0.16, 0.10), vec3(0.36, 0.33, 0.29), step(0.5, info.y)) * (0.85 + 0.15 * step(0.03, fract(q.x / 0.24))); }
		room *= mix(1.0, 0.62, clamp(q.z / D, 0.0, 1.0));
		float td = 0.38 / r.z; vec2 dp = p + r.xy * td; float base = 0.50;      // window display
		if (dp.x > 0.05 && dp.x < W - 0.05 && dp.y > base && dp.y < base + 1.15) { float k = floor(dp.x / 1.15); vec4 s = pick(vec2(mod(cat, 8.0) * 256.0, 1536.0 + floor(cat / 8.0) * 256.0), vec2(256.0), vec2(h1(k + info.y * 57.0) < 0.5 ? fract(dp.x / 1.15) : 1.0 - fract(dp.x / 1.15), 1.0 - (dp.y - base) / 1.15), lod); if (s.a > 0.4 && h1(k * 3.0 + info.y * 91.0) > 0.28) room = s.rgb * 1.05; }
		else if (dp.y <= base && p.y < 0.6) room *= 0.6;
		float open = late ? 1.0 : 0.0; float fres = 0.04 + 0.96 * pow(1.0 - clamp(-dot(v, n), 0.0, 1.0), 5.0); vec3 warm = cat == 12.0 || cat == 9.0 ? vec3(0.92, 0.98, 1.0) : vec3(1.0, 0.84, 0.62);
		if (cat == 15.0 || (night > 0.5 && !late && h1(info.y) < 0.35)) { float slat = 0.8 + 0.2 * sin(UV.y * 62.0) * (1.0 - smoothstep(0.02, 0.08, fwidth(UV.y))); if (cat != 15.0) { c = vec3(0.27, 0.28, 0.28) * slat; rough = 0.5; } else { c = room * 0.35; rough = 0.08; } }      // roller shutter; covered glass
		else { c = room * 0.22 * (1.0 - fres); em = room * warm * mix(0.16, mix(0.05, 0.80 - 0.35 * dot(room, vec3(0.33)), open), night) * (1.0 - fres); rough = 0.05; SPECULAR = 0.6; }
	} else if (kind == 2) {
		float ink = texture(sheet, UV / vec2(2048.0, 4096.0)).a; bool pale = dot(fc.rgb, vec3(0.33)) > 0.25; vec3 letter = pale ? vec3(0.06, 0.05, 0.05) : vec3(0.80, 0.72, 0.52); if (ink < 0.03) discard; c = mix(fc.rgb, letter, ink); rough = 0.45; em = pale ? c * night * 0.45 * step(h1(info.y), 0.6) : vec3(1.0, 0.80, 0.50) * ink * night * 2.2;      // three in five pale signs have lamps over them
	} else if (kind == 3) { float s = step(0.5, fract(UV.x / 0.36)); c = mix(fc.rgb, vec3(0.62, 0.59, 0.52), s * fc.a) * (UV.y > 1.0 ? 0.88 : 1.0); rough = 0.95; BACKLIGHT = c * 0.4; }
	else if (kind == 4) { vec4 s = texture(sheet, UV / vec2(2048.0, 4096.0)); c = mix(fc.rgb, s.rgb, s.a); em = c * night * (fc.a > 0.7 ? 1.6 : 0.35); }
	ALBEDO = c; ROUGHNESS = rough; EMISSION = em;
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 0.9); WET(0.10) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); AO = sky_wall((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, mat3(INV_VIEW_MATRIX) * NORMAL, 1.5); AO_LIGHT_AFFECT = 0.0; HAZE
}
