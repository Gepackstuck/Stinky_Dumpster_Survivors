shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_always;

uniform sampler2D sheet : filter_nearest;
uniform vec2 cast = vec2(0.95, 0.42);
uniform float lift = 0.004;

varying float v_shift;
varying float v_alpha;

void vertex() {
	v_shift = INSTANCE_CUSTOM.r;
	v_alpha = INSTANCE_CUSTOM.g;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float height = max(world.y, 0.0);
	world.x += cast.x * height;
	world.z += cast.y * height;
	world.y = lift;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	if (texture(sheet, UV + vec2(v_shift, 0.0)).a < 0.5) {
		discard;
	}
	ALBEDO = vec3(0.0);
	ALPHA = v_alpha;
}
