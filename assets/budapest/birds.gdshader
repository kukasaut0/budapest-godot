shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Flying birds, birds.gd. COLOR.r = how far out on the wing, g = belly; INSTANCE_CUSTOM = (kind, phase, beats a second, size of the beat); kinds: 0 gull 1 pigeon 2 swift 3 crow
varying flat int kind; varying float out_; varying float back;
void vertex() {
	kind = int(INSTANCE_CUSTOM.x + 0.5); out_ = COLOR.r; back = VERTEX.z; float beat = TIME * INSTANCE_CUSTOM.z + INSTANCE_CUSTOM.y;
	float rest = kind == 1 ? 1.0 : smoothstep(-0.2, 0.5, sin(TIME * 0.43 + INSTANCE_CUSTOM.y * 5.0));      // in between they glide
	float a = sin(beat * TAU) * INSTANCE_CUSTOM.w * rest; VERTEX.y += a * out_ * out_ * 0.42 + out_ * 0.05 * (1.0 - rest); VERTEX.x *= 1.0 - 0.18 * abs(a) * out_; VERTEX.y -= a * 0.03 * (1.0 - out_);
}
void fragment() {
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL; vec3 c = kind == 1 ? mix(vec3(0.17, 0.18, 0.20), vec3(0.06, 0.065, 0.075), step(0.86, out_)) : kind == 2 ? vec3(0.030, 0.027, 0.024) : vec3(0.018, 0.018, 0.021);
	if (kind == 0) c = out_ < 0.16 ? vec3(0.66) : mix(vec3(0.38, 0.40, 0.42), vec3(0.03), step(0.88, out_));
	ALBEDO = c; ROUGHNESS = 0.8; SPECULAR = 0.2; BACKLIGHT = kind == 0 ? vec3(0.25) : vec3(0.0); EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE
}
