// one lamp in the light map (night.gd): record = light below the lamp, share of LED, height of the ground, reach over height of the lamp
shader_type canvas_item;
render_mode blend_add, unshaded;
varying flat vec4 r;
global uniform vec2 season;
// 2 more in the share: burns from 15 November to 6 January, 4 more: until 10 March (citylamps.py)
void vertex() { r = INSTANCE_CUSTOM; if (r.y > 1.5) { float last = r.y > 3.5 ? 69.0 : 7.0; r.y -= r.y > 3.5 ? 4.0 : 2.0; if (season.x > last && season.x < 319.0) VERTEX = vec2(0.0); } }
void fragment() {
	float d = length(UV - 0.5) * 2.0; if (d > 1.0) discard;
	float q = d * r.w; float e = r.x * pow(1.0 + q * q, -1.35) * smoothstep(1.0, 0.6, d);
	COLOR = vec4(e * (1.0 - r.y), e * r.y, e * r.z, 1.0);
}
