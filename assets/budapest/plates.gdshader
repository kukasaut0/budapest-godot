shader_type spatial;
render_mode cull_disabled;
#include "night.gdshaderinc"
// Enamel street-name plates and house numbers; UV = pixels on data/plates.png
uniform sampler2D plates : filter_linear_mipmap_anisotropic;
// UV2.x: 0 enamel; plaques: 1 marble, 2 limestone, 3 dark granite, 4 bronze
void fragment() { int k = int(UV2.x + 0.5); float t = texture(plates, UV / vec2(textureSize(plates, 0))).r; float dark = smoothstep(0.55, 0.85, t);
	ALBEDO = k == 0 ? vec3(0.72, 0.72, 0.70) * t : k == 1 ? vec3(0.66, 0.64, 0.60) * t : k == 2 ? vec3(0.50, 0.45, 0.36) * t : k == 3 ? mix(vec3(0.045, 0.045, 0.05), vec3(0.45, 0.32, 0.10), dark) : mix(vec3(0.105, 0.075, 0.040), vec3(0.34, 0.26, 0.13), dark);
	ROUGHNESS = k == 0 ? 0.25 : k == 2 ? 0.8 : 0.4; SPECULAR = 0.5; vec3 n = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); NORMAL = dot(n, VIEW) < 0.0 ? -n : n; EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); HAZE }
