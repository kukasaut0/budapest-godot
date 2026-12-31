shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_opaque;
// The panes of detailed trams: see-through, mirroring the sky at a flat angle.
#include "night.gdshaderinc"
// Parked and moving vehicles, boats and people. COLOR.a 0 = paint, 0.25 = trousers; UV = (roughness, metallic).
// Parked: INSTANCE_CUSTOM = (paint rgb, hash 0..1). Moving: (paint index + 16 * second colour, dx, dz, turn) since the
// last traffic step; the shader slides each model from there, so 10 steps a second look smooth.
uniform bool moving = false; uniform float blend = 1.0; uniform float night = 0.0;
uniform vec3 paints[16] : source_color;
uniform sampler2D signs : filter_linear_mipmap; varying flat int line;      // numbers of the lines in lamps: 16 x 32 fields
global uniform vec4 parked;      // how many of the parked cars are there now: homes, work, inner city
uniform vec4 near_eye = vec4(0.0, 0.0, 0.0, -1.0); uniform bool full = false; uniform bool near = false; uniform float first_map = 0.0;      // parked: within this distance of the eye nearcars.gd draws the full models instead
varying flat vec3 paint; varying flat vec3 paint2; varying flat float part; varying flat float lamp; varying flat vec3 tint; varying vec2 room;      // room: height and place along the vehicle, for the lit inside at night
// lit windows by night: brighter under the ceiling lamps, a dark passenger here and there; the driver's window stays dark
float inside(float seat) {
	if (lamp < 2.9) return 0.012;
	float c = floor(room.y / 0.82); float h = fract(sin(c * 12.9898 + seat * 7.31) * 43758.5453); vec2 q = vec2(room.y / 0.82 - c - 0.5, room.x - 1.78 - 0.16 * fract(h * 7.0)) * vec2(0.82, 1.0);
	float p = h < 0.55 ? min(length(q * vec2(1.12, 0.92)) - 0.105, length(max(abs(q + vec2(0.0, 1.17)) - vec2(0.10, 0.90), vec2(0.0))) - 0.12) : 1.0;
	return mix(0.09, 0.26, smoothstep(1.1, 2.6, room.x)) * mix(0.16, 1.0, smoothstep(-0.02, 0.03, p));
}
#include "vehicle_move.gdshaderinc"
void fragment() {
	NORMAL = dot(NORMAL, VIEW) < 0.0 ? -NORMAL : NORMAL; float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	ALBEDO = vec3(0.012, 0.022, 0.028); ROUGHNESS = 0.02; METALLIC = 0.0; SPECULAR = 0.9; ALPHA = mix(0.38, 0.85, f);
	HAZE
}
