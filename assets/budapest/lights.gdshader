// lamps of traffic lights (traffic_lights.gd). INSTANCE_CUSTOM.xy = second in the cycle (-1 always green) and direction of the junction;
// UV2 = which lamp (0 red, 1 amber, 2 green, 3 red figure, 4 green figure) and the height of its middle
shader_type spatial;
render_mode cull_disabled, shadows_disabled;
#include "night.gdshaderinc"
uniform float clock = 0.0; uniform float night = 0.0;
varying flat vec3 col; varying flat float fig; varying flat float dot_; varying vec2 q;
void vertex() {
	float w = floor(UV2.x + 0.5); float off = INSTANCE_CUSTOM.x; float ph = mod(clock + off + (INSTANCE_CUSTOM.y > 0.5 ? 0.0 : 22.0), 44.0);      // MIRROR: _green in traffic.gd: green for 19 s
	bool on;
	if (off < 0.0) on = w == 2.0 || w == 3.0;
	else if (w == 0.0) on = ph >= 22.0; else if (w == 1.0) on = ph >= 19.0 && ph < 22.0 || ph >= 42.0; else if (w == 2.0) on = ph < 19.0;
	else if (w == 3.0) on = ph < 23.0 || ph >= 38.0; else on = ph >= 23.0 && (ph < 34.0 || ph < 38.0 && fract(ph) < 0.5);      // the green figure blinks at the end
	float d = distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz); float k = clamp(d / mix(130.0, 75.0, night), 1.0, 5.0); VERTEX.x *= k; VERTEX.y = UV2.y + (VERTEX.y - UV2.y) * k; VERTEX.z += (k - 1.0) * 0.05;      // still a point from afar
	q = UV; fig = w > 2.5 ? w - 2.0 : 0.0; dot_ = step(28.0, d);
	col = w == 0.0 || w == 3.0 ? vec3(1.0, 0.045, 0.015) : w == 1.0 ? vec3(1.0, 0.36, 0.01) : vec3(0.03, 0.85, 0.30);
	if (!on) VERTEX = vec3(0.0, -50.0, 0.0);
}
float seg(vec2 p, vec2 a, vec2 b, float r) { vec2 d = b - a; return length(p - a - d * clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0)) - r; }
void fragment() {
	if (length(q) > 1.0) discard;
	float glow = 1.0;
	if (fig > 0.5) {
		float f = min(length(q - vec2(0.0, 0.66)) - 0.17, seg(q, vec2(0.0, 0.30), vec2(0.0, -0.05), 0.15));
		if (fig < 1.5) f = min(min(f, min(seg(q, vec2(-0.08, -0.1), vec2(-0.09, -0.80), 0.08), seg(q, vec2(0.08, -0.1), vec2(0.09, -0.80), 0.08))), min(seg(q, vec2(-0.24, 0.34), vec2(-0.27, -0.12), 0.055), seg(q, vec2(0.24, 0.34), vec2(0.27, -0.12), 0.055)));
		else f = min(min(f, min(seg(q, vec2(0.0, -0.1), vec2(-0.32, -0.78), 0.09), seg(q, vec2(0.0, -0.1), vec2(0.26, -0.78), 0.09))), min(seg(q, vec2(0.0, 0.32), vec2(-0.36, -0.02), 0.06), seg(q, vec2(0.0, 0.32), vec2(0.36, 0.04), 0.06)));
		glow = mix(1.0 - smoothstep(-0.03, 0.03, f), 0.55, dot_);
	}
	ALBEDO = vec3(0.01); ROUGHNESS = 0.4; EMISSION = col * glow * mix(1.9, 4.5, night); HAZE
}
