shader_type spatial;
render_mode unshaded, cull_disabled;

#define CUTOUT_SPRITE
#include "res://assets/shaders/tilt_paint.gdshaderinc"

const float FLOOR_CLEAR = 0.012;

void vertex() {
	vec4 world = MODEL_MATRIX * vec4(VERTEX, 1.0);
	vec4 clip = PROJECTION_MATRIX * VIEW_MATRIX * world;
	if (world.y < FLOOR_CLEAR && MODEL_MATRIX[1].y > 0.1 * length(MODEL_MATRIX[1].xyz)) {
		vec3 eye = INV_VIEW_MATRIX[3].xyz;
		float reach = (eye.y - FLOOR_CLEAR) / (eye.y - world.y);
		vec4 raised = PROJECTION_MATRIX * VIEW_MATRIX * vec4(eye + (world.xyz - eye) * reach, 1.0);
		clip.z = raised.z / raised.w * clip.w;
	}
	POSITION = clip;
}

void fragment() {
	vec4 color = paint(UV, vec4(tint.rgb, 1.0));
	float bayer = fract(dot(floor(mod(FRAGCOORD.xy / 2.0, 4.0)), vec2(0.5, 0.3125)));
	if (color.a < 0.4 || bayer >= tint.a) {
		discard;
	}
	ALBEDO = linear_color(color.rgb);
}
