shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// Overhead wires: a ribbon turned to the camera. NORMAL = along the wire, UV = (side -1 or 1, half its width in metres).
// Never drawn thinner than a pixel; a wire that would be thinner gets fainter instead, so it neither breaks up nor flickers.
#include "mist.gdshaderinc"
varying float cover;
void vertex() {
	vec3 p = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 t = normalize(mat3(MODELVIEW_MATRIX) * NORMAL); vec3 s = cross(t, normalize(p)); s /= max(length(s), 1e-4);
	float px = abs(p.z) / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float w = max(UV.y, px * 0.75); cover = pow(UV.y / w, 0.62);
#ifdef WEATHER
	if (mist.x + mist.y + mist.w > 0.0) cover *= 1.0 - mist_ray(INV_VIEW_MATRIX[3].xyz, normalize(mat3(INV_VIEW_MATRIX) * p), length(p), 0.5, TIME).a;
#endif
	POSITION = PROJECTION_MATRIX * vec4(p + s * UV.x * w, 1.0);
}
void fragment() { ALBEDO = vec3(0.022, 0.023, 0.025); ALPHA = cover; }
