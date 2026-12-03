shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, blend_mix;

#include "res://assets/shaders/tilt_paint.gdshaderinc"

void fragment() {
	vec4 color = paint(UV, COLOR);
	ALBEDO = linear_color(color.rgb);
	ALPHA = color.a;
}
