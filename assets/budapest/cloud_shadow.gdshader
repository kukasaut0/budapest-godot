shader_type canvas_item;
render_mode unshaded, blend_disabled;
// How much sunlight comes through the clouds to each place on the ground, painted by cloud_painter.gd: 1 = clear.
#include "clouds.gdshaderinc"
uniform vec3 sun_dir; uniform vec4 land;      // corner of the map in the world, its width in metres, height of the ground
void fragment() {
	vec3 o = vec3(land.x + UV.x * land.z, land.w, land.y + UV.y * land.z); vec3 d = sun_dir / max(sun_dir.y, 0.10); int n = clamp(int((CLOUD_TOP - CLOUD_BOTTOM) * length(d) / 200.0), 18, 90); float len = (CLOUD_TOP - CLOUD_BOTTOM) / float(n); float od = 0.0;      // a low sun crosses the clouds on a long way
	for (int i = 0; i < n; i++) {
		vec3 p = o + d * (CLOUD_BOTTOM - land.w + (float(i) + 0.5) * len); float b = cloud_body(p, vec2(0.0), true); float crease; if (b > -0.3) od += cloud_density(p, vec2(0.0), b, 0.0, crease) * len * length(d);
		if (od > 900.0) break;
	}
	COLOR = vec4(vec3(exp(-od * EXTINCTION * 0.6)), 1.0);
}
