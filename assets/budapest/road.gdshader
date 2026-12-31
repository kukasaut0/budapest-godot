shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
#include "surf.gdshaderinc"
// UV = metres (across, along); UV2 = (half width, kind + 8 if one-way + 16 lanes along + 128 lanes against + 1024 lines, 2048 motorway lines, 3072 lines and edge lines); COLOR.r = distance to the junction / 20 m, COLOR.b = 0.4 if it lies ahead
// cycle lanes (lanes.py): half width + 32 x and + 1024 x the distance of their inner line from the right and left kerb in units of 0.15 m; kind + 4096 x (1 dashed 2 only symbols, 4 and 8 on the left, 64 the left one leads along the way) + 65536 bus lane on the right, + 131072 on the left
// 7 lanes along without lines (+ 112): not asphalt; lanes against then say what: 0 gravel 1 bare earth 2 sloping edge beside grass 3 the same beside paving 4 the same of an unpaved street (kerbs.py) 5 rubber bump 6 asphalt hump (extras.py)
// kinds: 0 main 1 minor 2 pedestrian 3 pavement 4 tram 5 none 6 setts 7 granite kerb
varying vec3 w; varying flat vec2 info; varying flat vec2 cyc;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; info = vec2(mod(UV2.x, 32.0), UV2.y); cyc = vec2(mod(floor(UV2.x / 32.0), 32.0), floor(UV2.x / 1024.0)) * 0.15; }
float bar_(vec2 p, vec2 a, vec2 b) { vec2 d = b - a; return length(p - a - d * clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0)); }
/// a bicycle, 1 m wide and seen upright by who rides over it; distance to its strokes
float bicycle(vec2 p) {
	p.y /= 1.65; float d = min(abs(length(p - vec2(-0.28, -0.2)) - 0.19), abs(length(p - vec2(0.28, -0.2)) - 0.19)); vec2 crank = vec2(-0.03, -0.2); vec2 seat = vec2(-0.12, 0.14); vec2 head = vec2(0.17, 0.14);
	d = min(d, min(bar_(p, vec2(-0.28, -0.2), crank), bar_(p, crank, seat))); d = min(d, min(bar_(p, crank, head), bar_(p, seat - vec2(0.0, 0.04), head - vec2(0.0, 0.04)))); d = min(d, min(bar_(p, vec2(-0.28, -0.2), seat), bar_(p, vec2(0.28, -0.2), head + vec2(-0.03, 0.12))));
	return min(d, min(bar_(p, head + vec2(-0.03, 0.12), head + vec2(0.09, 0.12)), bar_(p, seat + vec2(-0.08, 0.03), seat + vec2(0.07, 0.03))));
}
/// the word BUSZ, 2 m wide and 2.6 m long
float busz(vec2 p) {
	if (abs(p.x) > 1.0 || abs(p.y) > 1.3) return 0.0;
	int k = int(floor((p.x + 1.0) / 0.5)); vec2 a = vec2(fract((p.x + 1.0) / 0.5) * 0.5 - 0.25, p.y); if (abs(a.x) > 0.19) return 0.0;
	bool l = a.x < -0.10; bool r = a.x > 0.10; bool top = a.y > 1.08; bool mid = abs(a.y) < 0.11; bool low = a.y < -1.08; bool on;
	if (k == 0) on = l || (top || mid || low) && a.x < 0.14 || r && abs(abs(a.y) - 0.6) < 0.42; else if (k == 1) on = l || r || low; else if (k == 2) on = top || mid || low || l && a.y > 0.0 || r && a.y < 0.0; else on = top || low || abs(a.x - a.y * 0.125) < 0.055;
	return on ? 1.0 : 0.0;
}
void fragment() {
	int code = int(round(info.y)); int kind = code & 7;
	if (kind == 5) discard;
	float macro = texture(noise_tex, w.xz * 0.017).r; float mid = texture(noise_tex, w.xz * 0.09).r;
	vec3 c = vec3(0.083, 0.083, 0.085); float layer = 2.0; float scale = 3.0;
	if (kind == 1) { c = vec3(0.087, 0.085, 0.083); layer = 3.0; }
	if (kind == 2) { c = vec3(0.225, 0.217, 0.203); layer = 3.0; scale = 1.5; }
	if (kind == 3) { c = vec3(0.130, 0.128, 0.125); layer = 3.0; scale = 2.2; }
	if (kind == 4) { c = vec3(0.15, 0.14, 0.125); layer = 5.0; scale = 2.2; }
	if (kind == 6) { c = vec3(0.17, 0.155, 0.135); layer = 5.0; scale = 2.6; }
	if (kind == 7) { c = vec3(0.205, 0.20, 0.19); layer = 10.0; scale = 1.5; }
	vec2 uv = w.xz / scale; if (kind == 7) uv = vec2(UV.y, w.y) / scale;
	vec4 s = surf2(uv, layer);
	c *= mix(vec3(1.0), s.rgb, kind < 2 ? 0.40 : kind == 3 ? 0.65 : 0.9) * (kind < 2 ? mix(0.94, 1.04, mid) * mix(0.94, 1.04, macro) : mix(0.78, 1.20, mid) * mix(0.82, 1.15, macro));
	float rough = clamp(s.a + 0.25, 0.86, 1.0);
	int cy = (code >> 12) & 127; int bus = (code >> 16) & 3; int odd = kind == 1 && code < 1024 && ((code >> 4) & 7) == 7 ? (code >> 7) & 7 : -1;
	float aa = fwidth(UV.x) + 0.001; float near = 1.0 - smoothstep(0.05, 0.5, aa);
	if (kind < 2 && odd < 0) {
		// how worn: from street to street; cracks only in old ones, repairs cut out along the street, trenches of pipes, the seam between two strips of asphalt
		float wear = smoothstep(0.42, 0.64, texture(noise_tex, w.xz * 0.0037 + 0.23).r) * (kind == 0 ? 0.6 : 1.0); float px = aa + fwidth(UV.y);
		float cr = abs(texture(noise_tex, w.xz * 0.055 + 0.17).r - 0.5); c *= 1.0 - 0.50 * near * wear * wear * (1.0 - smoothstep(0.001, 0.0035, cr));
		if (info.x > 2.2) c *= 1.0 - 0.28 * near * (1.0 - smoothstep(0.006, 0.014 + aa, abs(UV.x + 0.12)));
		if (COLOR.r > 0.42) {
			vec2 cell = vec2(floor(UV.y / 13.0), step(0.0, UV.x)); vec4 h = fract(sin(vec4(1.0, 2.7, 4.1, 5.9) * dot(vec3(cell, floor(info.x * 8.0) + floor(w.x / 300.0) * 3.0), vec3(12.99, 78.23, 37.72))) * 43758.5453);
			vec4 h2 = fract(h.wxyz * 57.31 + h.yzwx * 13.7); float long_ = h2.y < 0.45 && h.w > 0.5 ? mix(1.0, 4.6, h.z) : mix(0.4, 1.2, h.z); vec2 half_size = vec2(long_ > 1.2 ? mix(0.30, 0.55, h.y) : mix(0.4, 1.1, h.y), long_);
			vec2 at = vec2(mix(0.5, max(info.x - 0.7, 0.6), h.y) * (cell.y * 2.0 - 1.0), (cell.x + 0.5) * 13.0 + (h2.z * 2.0 - 1.0) * (5.6 - long_)); vec2 d = UV - at; d += (h2.w - 0.5) * 0.16 * vec2(-d.y, d.x);
			d += (vec2(texture(noise_tex, w.xz * 0.31).r, texture(noise_tex, w.zx * 0.31 + 0.4).r) - 0.5) * 0.22 * h2.x;      // cut by hand: some edges run crooked
			vec2 e = abs(d) - half_size; float ed = max(e.x, e.y);
			if (h2.y > 0.85) { e += 0.35; ed = length(max(e, vec2(0.0))) + min(max(e.x, e.y), 0.0) - 0.35; }      // round a cover
			else if (h2.y > 0.65) ed = max(abs(d.y + d.x * (h2.w - 0.5) * 0.5) - mix(0.22, 0.45, h.y), h2.z > 0.5 ? -UV.x * (cell.y * 2.0 - 1.0) : -9.0);      // a trench to a house
			else if (h2.y > 0.45) { vec2 f = abs(d - vec2(0.0, half_size.y)) - vec2(half_size.x * 1.9, 0.32); ed = min(ed, max(f.x, f.y)); }      // in the form of an L or a T
			float on = step(h.x, 0.02 + 0.46 * wear); float old_ = fract(h2.x * 7.7); c *= mix(1.0, h.z > 0.3 ? mix(0.70, 0.93, old_) : mix(1.05, 1.16, old_), on * (1.0 - smoothstep(-px, px, ed)));
			c *= 1.0 - (old_ < 0.4 ? 0.50 : 0.16) * near * on * (1.0 - smoothstep(0.010, 0.020 + px, abs(ed) - 0.012 * old_));      // sealed with tar, or only a joint
			float run = floor(UV.y / 74.0); float t = fract(sin(run * 41.3 + floor(info.x * 8.0) * 7.7 + floor(w.x / 300.0)) * 43758.5); float tx = (fract(t * 37.0) - 0.5) * 1.3 * info.x; float te = abs(UV.x - tx) - 0.38;      // a trench along the street
			if (t < 0.10 + 0.22 * wear) { c *= mix(1.0, fract(t * 91.0) > 0.35 ? 0.87 : 1.06, 1.0 - smoothstep(-aa, aa, te)); c *= 1.0 - 0.35 * near * (1.0 - smoothstep(0.010, 0.018 + aa, abs(te))); }
		}
		float lane = info.x > 3.0 ? abs(mod(abs(UV.x), 3.1) - 1.55) : abs(UV.x); rough -= 0.05 * (1.0 - smoothstep(0.15, 0.5, abs(lane - 0.75)));
		c *= 1.0 - 0.35 * smoothstep(info.x - 0.5, info.x, abs(UV.x)) * mid;   // gutter dirt
	}
	if (kind < 2 && odd < 0) {
		c *= mix(0.80, 1.22, smoothstep(0.32, 0.68, texture(noise_tex, w.xz * 0.0023 + 0.6).r));      // older, paler and newer, darker streets
		float cell = floor(UV.y / 31.0); float hh = fract(sin(cell * 12.99 + info.x * 78.23 + floor(w.x / 400.0)) * 43758.5);      // manhole covers
		vec2 mh = vec2(UV.x - (hh - 0.5) * info.x * 0.9, (fract(UV.y / 31.0) - 0.2 - 0.6 * fract(hh * 7.0)) * 31.0); float md = length(mh);
		if (md < 0.40 && COLOR.r > 0.45 && hh > 0.25) { float grid = step(0.5, fract(mh.x * 9.0)) * step(0.5, fract(mh.y * 9.0)); c = mix(vec3(0.075), vec3(0.12), grid * near) * mix(1.0, 0.35, smoothstep(0.31, 0.33, md) * (1.0 - smoothstep(0.35, 0.37, md))); rough = 0.82; }
	}
	if (kind < 2 && odd < 0 && COLOR.r > 0.45 && COLOR.g < 0.5) {      // rain gullies along the kerb
		float g = floor(UV.y / 23.0); vec2 q = vec2(info.x - 0.24 - abs(UV.x), (fract(UV.y / 23.0) - 0.5) * 23.0 + (fract(g * 0.618) - 0.5) * 9.0); q.y += UV.x > 0.0 ? 1.7 : 0.0;
		if (abs(q.x) < 0.19 && abs(q.y) < 0.25) { float bars = smoothstep(0.35, 0.45, abs(fract(q.y * 14.0) - 0.5)) * step(abs(q.x), 0.15); c = mix(vec3(0.10), vec3(0.006), bars * near); rough = 0.8; }
	}
	if (odd == 5) { c = mix(vec3(0.030, 0.030, 0.032), vec3(0.56, 0.36, 0.03), step(0.5, fract(UV.x))) * mix(0.75, 1.1, mid); rough = 0.8; }      // rubber speed bump
	else if (odd == 6) c = vec3(0.066, 0.066, 0.068) * mix(vec3(1.0), s.rgb, 0.8) * mix(0.85, 1.15, mid);      // speed hump of newer asphalt
	else if (odd == 3) c = vec3(0.150, 0.145, 0.136) * mix(vec3(1.0), s.rgb, 0.8) * mix(0.78, 1.15, mid);
	else if (odd >= 0) {      // no asphalt: gravel or earth with worn wheel tracks, grass growing in from the edges and between the wheels
		bool earth = odd == 1; vec4 st = surf2(w.xz / (earth ? 2.9 : 1.7), 9.0); c = (earth ? vec3(0.150, 0.118, 0.084) : vec3(0.200, 0.182, 0.154)) * mix(1.0, dot(st.rgb, vec3(0.333)), earth ? 0.55 : 0.80) * mix(0.76, 1.22, mid) * mix(0.82, 1.18, macro);
		vec4 gs = surf2(w.xz / 2.6, 7.0); vec3 green = vec3(0.120, 0.170, 0.054) * mix(vec3(1.0), gs.rgb, 0.9) * mix(0.72, 1.22, mid) * mix(0.8, 1.2, macro);
		green = season_ground(green, 1.0, 0.0, macro);
		float ragged = texture(noise_tex, w.xz * 0.21).r - 0.5; float ax = abs(UV.x); float grow;
		if (odd == 4) grow = 0.92; else if (odd == 2) grow = smoothstep(0.05, 0.55, UV.x + ragged * 0.9);
		else {
			c *= mix(0.92, 1.14, 1.0 - smoothstep(0.20, 0.45, abs(ax - 0.78))); c *= 1.0 - 0.30 * smoothstep(0.60, 0.70, texture(noise_tex, w.zx * 0.11 + 0.5).r);      // tracks, and hollows that stay damp
			grow = smoothstep(info.x - 0.65, info.x + 0.05, ax + ragged * 1.1); if (info.x < 2.6) grow = max(grow, 0.8 * (1.0 - smoothstep(0.08, 0.40, ax + ragged * 0.5)) * smoothstep(0.46, 0.60, texture(noise_tex, w.xz * 0.027 + 0.3).r));
		}
		c = mix(c, green, grow); rough = 0.97;
	}
	if (kind == 3) {      // city pavement: poured asphalt laid in bays, trench repairs, covers, gum and stains
		float px = length(fwidth(w.xz)) + 0.0005; float close = 1.0 - smoothstep(0.01, 0.06, px);
		vec2 cell = floor(w.xz / 9.0); vec2 q = fract(w.xz / 9.0) * 9.0; float h = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453); float h2 = fract(h * 91.7); float h3 = fract(h * 517.3);
		if (h < 0.34) { vec2 half_size = vec2(mix(0.5, 2.6, h2), mix(0.4, 1.3, h3)); if (h3 > 0.5) half_size = half_size.yx; vec2 e = abs(q - vec2(3.0 + 3.0 * h2, 3.0 + 3.0 * h3)) - half_size; float ed = max(e.x, e.y);
			c *= mix(1.0, h2 > 0.5 ? 0.74 : 1.17, 1.0 - smoothstep(0.0, px * 1.5, ed)); c *= 1.0 - 0.6 * close * (1.0 - smoothstep(0.012, 0.02 + px, abs(ed))); }
		else if (h > 0.62) { vec2 m = q - vec2(2.0 + 5.0 * h2, 2.0 + 5.0 * h3); bool big = h2 > 0.55; vec2 z = big ? vec2(0.30) : vec2(0.10, 0.14); vec2 e = abs(m) - z; float ed = max(e.x, e.y);      // cable and water covers
			if (ed < 0.0) { float grid = step(0.5, fract(m.x * 12.0)) * step(0.5, fract(m.y * 12.0)); c = mix(vec3(0.085), vec3(0.14), grid * close) * mix(1.0, 0.3, step(-0.03, ed) * close); rough = 0.82; } else c *= 1.0 - 0.35 * close * (1.0 - smoothstep(0.0, 0.06, ed)); }
		float cr = abs(texture(noise_tex, w.xz * 0.043 + 0.31).r - 0.5); float worn = smoothstep(0.44, 0.64, texture(noise_tex, w.xz * 0.0061 + 0.71).r); c *= 1.0 - 0.45 * close * worn * (1.0 - smoothstep(0.001, 0.003, cr));
		vec2 gc = floor(w.xz * 2.2); vec2 gr = fract(sin(vec2(dot(gc, vec2(12.99, 78.23)), dot(gc, vec2(39.35, 11.14)))) * 43758.5); float gum = length(fract(w.xz * 2.2) - 0.2 - 0.6 * gr); c *= 1.0 + (gr.x > 0.5 ? -0.35 : 0.30) * close * step(gr.y, 0.45) * (1.0 - smoothstep(0.03, 0.05, gum));
		c *= 1.0 - 0.20 * smoothstep(0.60, 0.72, texture(noise_tex, w.zx * 0.13 + 0.7).r);
	}
	if (kind == 2) {      // paving: small concrete blocks in running bond, in part of the city and in wide streets larger slabs; along the street where it has a direction
		bool along = fwidth(UV.x) + fwidth(UV.y) > 1e-6; vec2 q = along ? vec2(UV.y, UV.x) : mat2(vec2(0.94, 0.34), vec2(-0.34, 0.94)) * w.xz; float px = 0.5 * length(fwidth(q)) + 0.0002;
		vec2 part = floor(w.xz / 170.0); float h = fract(sin(dot(part, vec2(127.1, 311.7))) * 43758.5453); float h2 = fract(h * 57.3); vec2 size = (info.x > 3.4 || !along && h < 0.35) ? vec2(0.60, 0.40) : vec2(0.20, 0.10);
		float row = floor(q.y / size.y); vec2 b = vec2(q.x + fract(row * 0.5) * size.x, q.y); vec2 id = floor(b / size); vec2 e = (0.5 - abs(fract(b / size) - 0.5)) * size; float edge = min(e.x, e.y); float close = 1.0 - smoothstep(0.25, 0.9, px / size.y);
		float tone = fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453); c *= 1.0 + (tone - 0.5) * (size.x > 0.3 ? 0.16 : 0.26) * close;
		if (h2 > 0.72 && size.x < 0.3) c *= vec3(1.16, 0.88, 0.76);      // reddish blocks
		c *= 1.0 - 0.55 * min(1.0, 0.006 / px) * (1.0 - smoothstep(0.003, 0.003 + px, edge));
	}
	float line = 0.0;
	float yellow = 0.0; float free_r = cyc.x > 0.0 && (cy & 2) == 0 ? cyc.x : 0.25; float free_l = cyc.y > 0.0 && (cy & 8) == 0 ? cyc.y : 0.25;
	if (kind < 2 && (code & 3072) != 0 && COLOR.r > 0.45) {
		float to = float((code >> 4) & 7); float back = float((code >> 7) & 7); float n = max(to + back, 1.0); float x = UV.x + info.x - free_l; float lw = (2.0 * info.x - free_l - free_r) / n;
		float i = clamp(round(x / lw), 0.0, n); float d = abs(x - i * lw); float wide = 1.0 - smoothstep(0.06, 0.06 + aa, d); wide *= min(1.0, 0.14 / (0.02 + aa));
		bool near_end = COLOR.r < 0.98; bool ahead = COLOR.b > 0.2; float dash = step(fract(UV.y / 9.0), 0.34);
		if ((code & 3072) == 2048) dash = step(fract(UV.y / 18.0), 0.34);      // motorways; both bits: a fast road in the city, edge lines and short dashes
		if (i > 0.5 && i < n - 0.5) {
			bool centre = back > 0.5 && abs(i - back) < 0.5;
			if (centre && (n > 3.5 || near_end)) dash = 1.0;                                   // not to be crossed
			if (!centre && near_end && (i > back ? ahead : !ahead)) dash = 1.0;               // sorting lanes before a junction
			if (!near_end && ((bus & 1) != 0 && abs(i - n + 1.0) < 0.5 || (bus & 2) != 0 && abs(i - 1.0) < 0.5)) dash = 1.0;      // a bus lane begins behind a line
			line = wide * dash;
			if (abs(i - n + float((code >> 19) & 3)) < 0.5 || (code >> 21 & 1) != 0 && abs(i - 1.0) < 0.5)      // where a lane leaves or joins: a block line, broad and short
				line = (1.0 - smoothstep(0.17, 0.17 + aa, d)) * step(fract(UV.y / 4.5), 0.5) * min(1.0, 0.4 / (0.05 + aa));
		} else if ((code & 2048) != 0) line = wide;
		if (bus != 0 && COLOR.r > 0.98) { vec2 q = vec2(0.0, (fract(UV.y / 70.0) - 0.5) * 70.0); if ((bus & 1) != 0) line = max(line, busz(q + vec2(x - (n - 0.5) * lw, 0.0)) * near); if ((bus & 2) != 0) line = max(line, busz(-q - vec2(x - 0.5 * lw, 0.0)) * near); }
	}
	if (kind < 2 && COLOR.g < 0.5 && cyc.x + cyc.y > 0.0) {
		for (int left = 0; left < 2; left++) {
			float e = left == 0 ? cyc.x : cyc.y; if (e < 0.1) continue;
			int style = (cy >> (left * 2)) & 3; float from_kerb = left == 0 ? info.x - UV.x : info.x + UV.x; float mid_ = style == 2 ? e : e - 0.75;
			if (style < 2) {      // a line, dashed for an open lane, and in short dashes past a junction; a second one where cars park beside it
				float d = abs(from_kerb - e); if (e > 2.6) d = min(d, abs(from_kerb - e + 1.5)); float dash = COLOR.r > 0.45 ? (style == 1 ? step(fract(UV.y / 3.0), 0.5) : 1.0) : COLOR.r > 0.2 ? step(fract(UV.y), 0.5) : 0.0;
				yellow = max(yellow, (1.0 - smoothstep(0.06, 0.06 + aa, d)) * min(1.0, 0.14 / (0.02 + aa)) * dash);
			}
			vec2 q = vec2(from_kerb - mid_, (fract(UV.y / 45.0) - 0.5) * 45.0); if (left == 0) q.x = -q.x; if (left == 1 && (cy & 64) == 0) q = -q;
			if (COLOR.r > 0.45 && abs(q.x) < 0.62 && abs(q.y) < 2.2) {
				float soft_ = 0.8 * aa; yellow = max(yellow, (1.0 - smoothstep(0.032, 0.032 + soft_, bicycle(q))) * near);
				if (style == 2) { float up = q.y + abs(q.x) * 0.7; yellow = max(yellow, step(abs(q.x), 0.48) * near * max(1.0 - smoothstep(0.07, 0.07 + soft_, abs(up - 1.15)), 1.0 - smoothstep(0.07, 0.07 + soft_, abs(up - 1.6)))); }
			}
		}
	}
	if (kind == 4) {      // tracks: gravel and concrete sleepers, concrete panels, or setts (railways.py); the surface between two tracks has neither joints nor rails
		bool lawn = COLOR.b > 0.2 && COLOR.b < 0.4 || (code & 32) != 0; bool gravel = COLOR.b > 0.5 || (code & 16) != 0; bool timber = COLOR.b > 0.6 && COLOR.b < 0.9;      // yards and sidings: old wooden sleepers in sooty gravel
		 bool fill = info.x > 2.0; bool narrow = info.x < 1.0; float gauge = narrow ? 0.38 : 0.7175; float px = fwidth(UV.y) + 0.001; float ax = abs(UV.x); float d = ax - gauge;
		if (gravel) {
			float far = smoothstep(0.15, 0.5, px); float bar = 1.0 - smoothstep(0.12, 0.13 + px, abs(fract(UV.y / 0.6) - 0.5) * 0.6); float reach = narrow ? 0.75 : 1.25; bar = fill ? 0.0 : mix(bar, 0.42, far) * (1.0 - smoothstep(reach, reach + 0.02 + aa, ax));
			vec4 st = surf2(w.xz / 1.7, 9.0); c = vec3(0.147, 0.121, 0.095) * mix(1.0, dot(st.rgb, vec3(0.333)), 0.9) * mix(0.75, 1.25, mid) * mix(0.8, 1.2, macro); if (timber) c *= 0.74; c = mix(c, (timber ? vec3(0.066, 0.055, 0.046) : vec3(0.250, 0.235, 0.208)) * mix(0.75, 1.1, mid), bar * (timber ? 0.85 : 1.0)); rough = 0.95;
			if (timber) c = mix(c, vec3(0.085, 0.098, 0.040) * mix(0.7, 1.2, mid), 0.55 * smoothstep(0.60, 0.72, texture(noise_tex, w.zx * 0.09 + 0.4).r));      // weeds
			if (!fill) c *= 1.0 - 0.45 * near * (1.0 - smoothstep(0.03, 0.10, abs(d + 0.02)));      // rust and shade at the foot of the rails
		} else if (lawn) {      // green tracks: only the rails show, with a strip of rubber on each side
			vec4 st = surf2(w.xz / 2.6, 7.0); c = vec3(0.128, 0.190, 0.052) * mix(vec3(1.0), st.rgb, 0.9) * mix(0.72, 1.22, mid) * mix(0.8, 1.2, macro); rough = 0.95; c = mix(c, vec3(0.13, 0.115, 0.07), 0.35 * smoothstep(0.55, 0.72, texture(noise_tex, w.zx * 0.06 + 0.2).r));
			c = season_ground(c, 1.0, 0.0, 0.5);
			if (!fill) c = mix(c, vec3(0.045), 0.85 * (1.0 - smoothstep(0.075, 0.08 + aa, abs(d - 0.03))) * min(1.0, 0.16 / aa));
		} else if ((code & 8) == 0) {
			vec4 st = surf2(w.xz / 2.4, 3.0); float slab = fract(sin(floor(UV.y / 3.0) * 12.99 + floor(w.x / 300.0) * 7.1) * 43758.5); c = vec3(0.185, 0.180, 0.168) * mix(1.0, dot(st.rgb, vec3(0.333)), 0.75) * mix(0.80, 1.18, mid) * mix(0.85, 1.12, macro);
			if (!fill) {
				c *= mix(0.86, 1.10, slab); if (slab > 0.93) c *= vec3(0.55, 0.55, 0.57);      // a panel replaced by asphalt
				float joint = (1.0 - smoothstep(0.010, 0.012 + px, abs(fract(UV.y / 3.0) - 0.5) * 3.0)) * min(1.0, 0.022 / px); float seam = 1.0 - smoothstep(0.045, 0.055 + aa, abs(d + 0.01) - 0.035); seam *= min(1.0, 0.12 / aa);
				c *= 1.0 - 0.65 * joint; c = mix(c, vec3(0.040, 0.039, 0.040), 0.8 * seam);      // bitumen along the rails
			}
		}
		if (!fill) {      // the head of the rail with its polished band; a groove inside it where the track lies in a street
			float head = (1.0 - smoothstep(0.033, 0.034 + aa, abs(d - 0.033))) * min(1.0, 0.066 / aa); float band = (1.0 - smoothstep(0.016, 0.017 + aa, abs(d - 0.024))) * min(1.0, 0.033 / aa); float close = 1.0 - smoothstep(0.02, 0.12, aa);
			if (!gravel && !lawn) c *= 1.0 - 0.75 * (1.0 - smoothstep(0.018, 0.019 + aa, abs(d + 0.021))) * min(1.0, 0.037 / aa);
			c = mix(c, vec3(0.085, 0.068, 0.056), head); c = mix(c, vec3(0.42, 0.42, 0.43), band * mix(0.45, 1.0, close)); rough = mix(rough, mix(0.75, 0.32, close), band); METALLIC = band * 0.8 * close;      // far away a rail is thinner than a pixel and must not shine
		}
	}
	if (kind == 7) c *= 1.0 - 0.5 * near * (1.0 - smoothstep(0.004, 0.02, abs(fract(UV.y) - 0.5) - 0.0));
	if (COLOR.g > 0.5) line = 1.0;   // zebra stripes, arrows, stop lines
	float wear = 0.45 + 0.5 * smoothstep(0.3, 0.65, mid) * clamp(s.r, 0.6, 1.2);
	ALBEDO = mix(mix(c, vec3(0.60, 0.60, 0.57), line * wear), vec3(0.62, 0.40, 0.03), yellow * wear); ROUGHNESS = rough; SPECULAR = 0.36;      // below 0.35 a surface also loses its shine at flat angles
	vec3 n = vec3(0.0, 1.0, 0.0);
	if (kind == 7) { vec3 k = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); NORMAL = dot(k, VIEW) < 0.0 ? -k : k; rough = 0.9; ROUGHNESS = 0.9; }
	if (kind != 7) { n = bump(uv, layer, n, vec3(1.0, 0.0, 0.0), vec3(0.0, 0.0, -1.0), kind == 6 ? 0.9 : kind == 2 ? 0.35 : 0.6); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); }
#ifdef WEATHER
	if (season.y > 0.0) {      // carriageways are cleared: wet, white at the edges and, in small streets, between the wheels
		float at_edge = info.x > 0.5 ? smoothstep(info.x - 1.3, info.x - 0.2, abs(UV.x)) : 0.0; float rut = smoothstep(0.25, 0.75, abs(fract(UV.x / 1.75) * 2.0 - 1.0));
		float hold = kind == 0 ? mix(0.05, 0.75, at_edge) : kind == 1 ? mix(mix(0.30, 0.56, rut), 0.85, at_edge) : kind == 2 || kind == 6 ? 0.55 : kind == 3 ? 0.60 : 0.62;
		if (kind < 2) { ALBEDO *= mix(1.0, 0.62, season.y); ROUGHNESS = mix(ROUGHNESS, 0.45, season.y * 0.8); } ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, hold);
	} if (wet > 0.0 && kind != 4 && kind != 7) {
		float pud = smoothstep(0.55, 0.63, texture(noise_tex, w.xz * 0.055).r * 0.6 + texture(noise_tex, w.xz * 0.23).r * 0.4) * wet; ALBEDO *= 1.0 - 0.34 * wet; ROUGHNESS = mix(mix(ROUGHNESS, 0.24, wet), 0.05, pud); SPECULAR = mix(SPECULAR, 0.5, wet);
		vec2 rip = (texture(noise_tex, w.xz * 0.9 + TIME * vec2(0.21, 0.13)).rg - 0.5) * 0.05; vec3 lie = normalize(vec3(rip.x, 1.0, rip.y)); NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(lie, 0.0)).xyz, max(pud, 0.45 * wet)));
		if (lamp_rect.w > 0.01) EMISSION += lamp_mirror(CAMERA_POSITION_WORLD, w, mix(0.16, 0.05, pud), fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)) + TIME * 7.0))) * lamp_rect.w * wet * mix(0.5, 1.0, pud);
	} else { WET(0.34) }
#endif
	EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); GROUND_SKY HAZE
}
