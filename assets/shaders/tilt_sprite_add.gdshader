shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;

#include "res://assets/shaders/tilt_paint.gdshaderinc"

void fragment() {
	vec4 color = paint(UV, tint);
	ALBEDO = linear_color(color.rgb);
	ALPHA = color.a * 0.6;
}
