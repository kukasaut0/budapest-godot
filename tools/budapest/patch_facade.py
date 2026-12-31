"""Budapest changes to the vendored facade tables and shader. usage: patch_facade.py <project>  (safe to run twice)"""
import re, sys
from pathlib import Path
R = Path(sys.argv[1])
# tall casement windows on ~3 m bays for the historic families 22-24 (body slots 44, 46, 48); CPU and GPU copies must match
NEW = {'BW': {44: 3.00, 46: 2.80, 48: 3.20}, 'HWX': {44: .195, 46: .205, 48: .185}, 'HWY': {44: .310, 46: .310, 48: .300}, 'WCY': {44: .530, 46: .530, 48: .530}}
for f in ('scripts/world/rhythm_table.gd', 'assets/shaders/rhythm_table.gdshaderinc'):
    s = (R/f).read_text()
    for k, ch in NEW.items():
        m = re.search(r'RH_%s(\[RH_SLOTS\] = \{| := PackedFloat32Array\(\[)([^\]\}]*)' % k, s); v = [x.strip() for x in m[2].split(',') if x.strip()]; assert len(v) == 64
        for i, x in ch.items(): v[i] = '%.4f' % x
        body = '\n\t'+',\n\t'.join(', '.join(v[i:i+8]) for i in range(0, 64, 8))+('\n' if 'inc' in f else ',\n')
        s = s[:m.start(2)]+body+s[m.end(2):]
    (R/f).write_text(s)
p = R/'assets/shaders/building_facade.gdshader'; s = p.read_text()
SHOP = '''float su = floor(UV.x / 2.7);
			// BUDAPEST SHOPFRONT: framed glass on a stone base, transom lights and a plain fascia board
			int stype = shop_pick_type(shop_ctx, shop_h(int(su), sseed, 0) % SHOP_SCALE);
			float sh1 = hash21(vec2(su, sseed * 101.0)); float sh2 = float(shop_h(int(su), sseed, 1) % SHOP_SCALE) / float(SHOP_SCALE);
			float fpick = hash21(vec2(floor(su / 2.0), sseed * 57.0));   // two modules share one shop
			vec3 frame = fpick < 0.3 ? vec3(0.035, 0.05, 0.042) : fpick < 0.55 ? vec3(0.10, 0.055, 0.03) : fpick < 0.8 ? vec3(0.03) : vec3(0.32, 0.31, 0.29);
			vec2 iuv = vec2(fract(UV.x / 2.7), UV.y); float mx = (iuv.x - 0.5) * 2.7; float fw = fwidth(UV.x) + 0.002;
			bool door = mod(su, 2.0) < 0.5 && sh1 > 0.35; bool shut_now = sh2 > mix(0.90, 0.80, night);
			float pier = smoothstep(1.13 - fw, 1.13 + fw, abs(mx)); float dh = door && abs(mx) < 0.52 ? 0.12 : 0.55;
			if (pier > 0.5 || UV.y < dh) { alb = base * (UV.y < dh ? 0.62 : 0.92); rough = 0.85; nm_flat = 0.0; }
			else if (UV.y < 2.72) {
				vec3 svw = normalize(CAMERA_POSITION_WORLD - v_wpos); vec3 shop_glow = mix(SHOP_GLOW_HUE[stype], vec3(1.0, 0.86, 0.66), 0.65);
				float bars = max(smoothstep(1.06 - fw, 1.06 + fw, abs(mx)), 1.0 - smoothstep(0.03, 0.03 + fw, abs(UV.y - 2.18)));
				bars = max(bars, 1.0 - smoothstep(0.03, 0.03 + fw, door ? abs(abs(mx) - 0.55) : abs(mx)));
				bars = max(bars, smoothstep(2.66 - fw, 2.66 + fw, UV.y)); bars = max(bars, 1.0 - smoothstep(dh + 0.06, dh + 0.06 + fw, UV.y));
				if (shut_now) { alb = vec3(0.30, 0.31, 0.31) * (0.8 + 0.2 * sin(UV.y * 62.0) * cfade); rough = 0.5; metal = 0.4; }
				else {
					// shop room seen through the glass: floor, back wall with shelves, window display
					vec3 rd = vec3(dot(-svw, Tu), -svw.y, max(-dot(svw, n) * -1.0, 0.08)); float dz = 3.0;
					vec2 bp = vec2(mx, UV.y) + rd.xy / rd.z * dz; float fl = step(bp.y, 0.1); float ce = step(3.0, bp.y);
					float shelf = max(1.0 - smoothstep(0.03, 0.06, abs(fract(bp.y / 0.45) - 0.5) * 0.45), 0.0) * cfade;
					float item = hash21(floor(vec2(bp.x / 0.22, bp.y / 0.45)) + vec2(su, sseed * 91.0));
					vec3 goods = mix(vec3(0.30, 0.26, 0.21), 0.5 + 0.5 * cos(6.283 * (item + vec3(0.0, 0.33, 0.67))), 0.10) * (0.25 + 0.6 * item);
					vec3 room = mix(goods, vec3(0.42, 0.38, 0.32), shelf * 0.6); room = mix(room, vec3(0.20, 0.16, 0.12), fl); room = mix(room, vec3(0.55), ce * 0.7);
					vec2 dp = vec2(mx, UV.y) + rd.xy / rd.z * 0.5; float dh2 = 0.75 + 0.75 * hash21(vec2(floor(dp.x / 0.34), su + sseed * 13.0));
					float disp = step(dp.y, dh2) * step(0.12, abs(fract(dp.x / 0.34) - 0.5) * -1.0 + 0.5) * (door ? 0.0 : 1.0) * cfade;
					room = mix(room, mix(vec3(0.24, 0.20, 0.17), 0.5 + 0.5 * cos(6.283 * (hash21(vec2(floor(dp.x / 0.34), sh1 * 71.0)) + vec3(0.1, 0.4, 0.6))), 0.12) * 0.6, disp);
					float fres = pow(1.0 - abs(dot(svw, n)), 4.0);
					alb = room * 0.20 * (1.0 - fres); rough = 0.06; metal = 0.0; emis = room * shop_glow * mix(0.10, emission_intensity * 0.42, night) * (0.7 + 0.5 * sh1);
				}
				alb = mix(alb, frame, bars); rough = mix(rough, 0.45, bars); emis *= 1.0 - bars;
			} else {
				vec3 board = mix(frame, SHOP_SIGN_HUE[stype] * 0.45, step(0.72, fpick)); float half_w = 0.45 + 0.45 * sh1;
				// raised lettering: a generic Hungarian shop word per module (tools/budapest/signs.py)
				float word = floor(hash21(vec2(su + 3.0, sseed * 211.0)) * 32.0); vec2 lp = vec2(0.5 - mx / 2.24, (3.13 - UV.y) / 0.28);
				vec2 suv = (vec2(mod(word, 2.0), floor(word / 2.0)) + clamp(lp, 0.0, 1.0)) / vec2(2.0, 16.0);
				float ink = textureGrad(sign_tex, suv, dFdx(UV) / vec2(-4.48, 4.48), dFdy(UV) / vec2(-4.48, 4.48)).r * step(abs(lp.x - 0.5), 0.5) * step(abs(lp.y - 0.5), 0.5);
				alb = mix(board, vec3(0.78, 0.70, 0.50), ink * mix(0.35, 1.0, cfade)); emis = vec3(1.0, 0.82, 0.52) * ink * night * emission_intensity * 0.5; rough = 0.45;
				alb *= 1.0 - 0.5 * smoothstep(3.13, 3.17, UV.y);
			}
		}
'''
if 'BUDAPEST SHOPFRONT' not in s:
    a = s.index('float su = floor(UV.x / 2.7);\n', s.index('// ---- ground-floor shopfront strip')); b = s.index('		// ---- poster band', a); s = s[:a]+SHOP+'\n'+s[b:]
if 'sign_tex :' not in s: s = s.replace('uniform sampler2D poster_tex', 'uniform sampler2D sign_tex : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;\nuniform sampler2D poster_tex', 1)
p.write_text(s); print('facade patched')
