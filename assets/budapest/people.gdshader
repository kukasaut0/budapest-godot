shader_type spatial;
#include "night.gdshaderinc"
// People of people_kit.gd. COLOR = square root of the colour, alpha 0 = coat, 0.25 = trousers or skirt (both only light and shade, dyed here), 1 = as it is; UV.x: 10 skin, 11 hair.
// CUSTOM0 = share of a corner in the leg, the shin, the arm and the forearm. INSTANCE_CUSTOM = (number of the clothes 0 to 255, + 256 = sits, + 512 = holds an umbrella, + 1024 = rides a bicycle, + 2048 = stands and talks, + 4096 = skates (then the clothes in steps of four), dx, dz, turn) since the last traffic step.
uniform float blend = 1.0; uniform float night = 0.0; uniform float old = 0.0; uniform float cap = 1.0; uniform float pace = 1.0; uniform float grip = 0.0;      // the last two for avatar.gd: quicker legs, sits on the scooter
      // cap 0: wears a hat of its own

uniform vec3 coats[16] : source_color; uniform vec3 legs[16] : source_color;
uniform vec4 high = vec4(0.95, 0.52, 1.44, 1.15); uniform vec4 deep = vec4(0.0);      // hip, knee, shoulder, elbow: height above the ground and place along z
varying vec3 dye; varying flat float part; varying flat vec3 wool; varying float brim;      // wool: colour of a hat worn in winter, brim: metres above its edge
void bend(inout vec3 p, inout vec3 n, float y, float z, float a) {      // forwards by the angle a about an axis across the body
	float c = cos(a); float s = sin(a); vec2 q = p.yz - vec2(y, z); p.yz = vec2(y + q.x * c + q.y * s, z - q.x * s + q.y * c); n.yz = vec2(n.y * c + n.z * s, -n.y * s + n.z * c);
}
void vertex() {
	int id = int(INSTANCE_CUSTOM.x + 0.5); float skates = step(4095.5, float(id)); id %= 4096; float talks = step(2047.5, float(id)); id %= 2048; float rides = step(1023.5, float(id)); id %= 1024; float holds = step(511.5, float(id)); id %= 512; float sits = step(255.5, float(id)); id %= 256; float h = float(id); float r1 = fract(h * 0.6180340); float r2 = fract(h * 0.7548777 + 0.3); float r3 = fract(h * 0.5698403 + 0.7); part = UV.x;
	const int DARK[6] = { 0, 6, 1, 13, 11, 6 }; int coat = id % 16; if ((season.x < 80.0 || season.x > 305.0) && r3 < 0.62) coat = DARK[(id / 3) % 6];      // winter coats are mostly black, dark blue and grey
	dye = COLOR.rgb * COLOR.rgb;
	if (part > 14.5) dye = vec3(0.012); else if (part > 13.5) dye *= 4.0 * mix(coats[(id / 16) % 16], vec3(0.02), step(0.6, r2)); else if (part > 12.5) dye = vec3(0.35); else if (part > 11.5) dye *= 4.0 * (r2 < 0.55 ? vec3(0.012, 0.012, 0.014) : r2 < 0.68 ? vec3(0.30, 0.02, 0.02) : r2 < 0.82 ? vec3(0.02, 0.05, 0.16) : r2 < 0.92 ? vec3(0.05, 0.15, 0.09) : vec3(0.45, 0.42, 0.36));
	else if (part > 10.5) dye *= 4.0 * (old > 0.5 ? mix(vec3(0.20, 0.19, 0.18), vec3(0.30, 0.29, 0.28), r3) : r3 < 0.38 ? vec3(0.030, 0.019, 0.013) : r3 < 0.72 ? vec3(0.085, 0.045, 0.022) : r3 < 0.88 ? vec3(0.26, 0.165, 0.075) : vec3(0.13, 0.045, 0.018));
	else if (part > 9.5) dye *= r2 > 0.93 ? vec3(0.32, 0.27, 0.25) : r2 > 0.80 ? vec3(0.66, 0.56, 0.50) : vec3(1.0);
	else if (COLOR.a < 0.5) dye = min(4.0 * dye, vec3(1.25)) * (COLOR.a < 0.1 ? coats[coat] : legs[(id / 16) % 16]);
	brim = -1.0; wool = min(coats[(id / 5) % 16] * 0.9, vec3(0.45)); bool capped = (season.x < 75.0 || season.x > 322.0) && r1 < (old > 0.5 ? 0.75 : 0.5) && cap > 0.5 && part > 9.5 && part < 11.5; if (capped) brim = VERTEX.y - high.z * 1.172;
	float back = 1.0 - blend; vec2 d = INSTANCE_CUSTOM.yz; float run = length(d); float go = step(0.01, run); float side = sign(VERTEX.x + 0.00001);
	float ph = TIME * 5.6 * pace + h * 1.7 + (side > 0.0 ? 0.0 : PI); if (skates > 0.5) ph = TIME * (2.5 + 0.7 * r2) + h * 1.7 + (side > 0.0 ? 0.0 : PI); float swing = go * mix(0.40, 0.46, skates) * sin(ph); float lift = max(cos(ph + 0.35), 0.0); vec4 w = CUSTOM0; vec3 p = VERTEX + NORMAL * 0.012 * smoothstep(-0.01, 0.02, brim); vec3 n = NORMAL;
	if (brim > 0.0) { vec3 c = vec3(0.0, high.z * 1.172 - 0.012, deep.z + 0.047); vec3 e = vec3(0.094, 0.134, 0.114); vec3 u = normalize((VERTEX - c) / e); p = c + u * e; n = normalize(u / e); }      // a knitted hat is a smooth dome, whatever the hair below
	if (rides > 0.5) {      // angles from the lengths of leg and crank; the crank turns once a second, th = 0: pedal at the top
		float th = go * TIME * 6.0 + h * 1.7 + (side > 0.0 ? 0.0 : PI); float c = cos(th); float s = sin(th);
		bend(p, n, high.y, deep.y, -w.y * (1.15 + 0.68 * c - 0.15 * s)); bend(p, n, high.x, deep.x, w.x * (1.23 + 0.43 * c + 0.135 * s)); bend(p, n, high.w, deep.w, w.w * 0.02); bend(p, n, high.z, deep.z, w.z * 0.71);
		bend(p, n, high.x, deep.x, -0.38); p += vec3(0.0, 1.02 - high.x, -0.20 - deep.x);
	} else {
	bend(p, n, high.y, deep.y, -w.y * (go * (0.10 + 0.95 * lift * lift) + sits * (1.32 + 0.30 * r3 * step(side, 0.0)))); bend(p, n, high.x, deep.x, w.x * (swing + 0.05 * go + sits * 1.48));      // knee, then hip
	float held = holds * step(side, 0.0) * step(0.001, w.z + w.w);
	float says = (1.0 - grip) * (talks + 0.45 * sits) * smoothstep(0.1, 0.5, sin(TIME * 0.41 + h * 2.4)) * (side > 0.0 ? 1.0 : 0.45); float wave = says * (0.55 + 0.45 * sin(TIME * 3.3 + h + side));      // speaks for some seconds, with the hands
	bend(p, n, high.w, deep.w, w.w * wave * 0.95 * (1.0 - held)); bend(p, n, high.z, deep.z, w.z * wave * 0.28 * (1.0 - held));
	if (grip < 0.5) {      // grip: rider.gd has posed it already
	bend(p, n, high.w, deep.w, held > 0.5 ? w.w * 1.62 : w.w * (-0.16 + go * (0.10 - 0.16 * sin(ph)) + sits * (0.62 + 0.95 * r2 * r2 * step(0.0, side)))); bend(p, n, high.z, deep.z, held > 0.5 ? w.z * 0.20 : w.z * (0.03 - go * 0.34 * sin(ph) + sits * (0.30 + 0.35 * r2 * step(0.0, side))));      // elbow, then shoulder, against the leg
	}
	p.y -= go * step(part, 13.7) * high.x * (1.0 - cos(0.40 * sin(ph))) * 0.72 + sits * (high.x - 0.56); p.z -= sits * 0.10; }
	if (skates > 0.5) { float sway = go * sin(ph) * side; p.x += sway * 0.09 * p.y; p.z += go * 0.20 * max(p.y - high.x, 0.0); p.y -= go * 0.03; }      // leans forward and glides from one foot to the other
	float t = -INSTANCE_CUSTOM.w * back; mat2 r = mat2(vec2(cos(t), -sin(t)), vec2(sin(t), cos(t))); p.xz = r * p.xz; n.xz = r * n.xz; vec3 f = MODEL_MATRIX[2].xyz;
	vec3 at = (MODEL_MATRIX * vec4(p * mix(0.96 + 0.08 * r1, 1.0, grip), 1.0)).xyz - vec3(d.x, f.y / max(length(f.xz), 0.01) * run * sign(dot(f.xz, d) + 0.0001), d.y) * back; VERTEX = (inverse(MODEL_MATRIX) * vec4(at, 1.0)).xyz; NORMAL = n;
	if (FAR_SHADOW) VERTEX = vec3(0.0);      // people only matter in the first shadow map
}
void fragment() {
	bool hat = brim > 0.0; ALBEDO = hat ? wool * (0.85 + 0.15 * sin(brim * 900.0)) * (brim < 0.045 ? 0.8 : 1.0) : min(dye, vec3(0.72)); ROUGHNESS = hat ? 0.95 : part > 11.5 ? 0.45 : part > 10.5 ? 0.55 : part > 9.5 ? 0.52 : 0.88; SPECULAR = part > 9.5 ? 0.4 : 0.22;
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, 0.0); WET(0.00) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); THING_SKY HAZE
}
