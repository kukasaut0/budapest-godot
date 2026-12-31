shader_type spatial;
render_mode cull_disabled;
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
	NORMAL = dot(NORMAL, VIEW) < 0.0 ? -NORMAL : NORMAL; bool own = part < 0.1;
	ALBEDO = own ? paint : (part < 0.5 ? paint2 : tint); ROUGHNESS = UV.x; METALLIC = UV.y; SPECULAR = 0.5;
	if (own) { CLEARCOAT = 1.0; CLEARCOAT_ROUGHNESS = 0.06; }
	if (lamp > 3.5) { float on = moving ? textureLod(signs, (vec2(float(line % 16), float(line / 16)) + clamp(UV, 0.01, 0.99)) / vec2(16.0, 32.0), clamp(log2(max(length(dFdx(UV)), length(dFdy(UV))) * 48.0), 0.0, 3.0)).r : 0.0; ALBEDO = vec3(0.01); ROUGHNESS = 0.3; METALLIC = 0.0; EMISSION = vec3(1.0, 0.42, 0.04) * on * mix(1.6, 1.1, night); }
	else if (moving && night > 0.01) EMISSION = night * (lamp > 2.5 ? vec3(1.0, 0.76, 0.47) * inside(float(line)) : (lamp > 1.5 ? vec3(1.3, 0.03, 0.02) : (lamp > 0.5 ? vec3(1.0, 0.93, 0.78) * 4.0 : vec3(0.0))));
	if (lamp < -0.5) EMISSION = ALBEDO * (lamp < -1.5 ? 0.25 + night * 1.6 : night * 0.55);      // inside of a detailed tram
	ALBEDO = snowed(ALBEDO, VERTEX, NORMAL, INV_VIEW_MATRIX, moving ? 0.0 : 0.95); WET(0.00) EMISSION += ALBEDO * lamp_light(VERTEX, NORMAL, INV_VIEW_MATRIX); THING_SKY HAZE
}
