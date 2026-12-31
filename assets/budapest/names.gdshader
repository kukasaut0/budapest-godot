shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Names on public buildings (dark letters) and on plinths (bronze plate); UV = pixels on data/names.png, UV2.x = which
uniform sampler2D plates : filter_linear_mipmap_anisotropic;
void fragment() {
	float t = texture(plates, UV / vec2(textureSize(plates, 0))).r; bool plate = UV2.x > 0.5;
	if (!plate && t < 0.4) discard;
	ALBEDO = plate ? mix(vec3(0.085, 0.060, 0.032), vec3(0.62, 0.50, 0.28), t) : vec3(0.07, 0.055, 0.04);
	ROUGHNESS = plate ? 0.42 : 0.6; METALLIC = plate ? 0.35 : 0.0;
	vec3 n = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE
}
