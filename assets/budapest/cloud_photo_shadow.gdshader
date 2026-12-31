shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Shadows on the ground of the clouds that cloud_photo.gdshader shows: they float 1,500 m up, as seen from the middle of the map.
#include "sky_photo.gdshaderinc"
uniform vec3 sun_dir; uniform vec4 land;
void fragment() {
	vec2 p = (UV - 0.5) * land.z + sun_dir.xz / max(sun_dir.y, 0.10) * 1500.0; float el = atan(1500.0, length(p)); float a = photo_cloud(atan(p.y, p.x), el).x;
	COLOR = vec4(vec3(1.0 - 0.88 * mix(0.25, a, smoothstep(0.10, 0.24, el))), 1.0);
}
