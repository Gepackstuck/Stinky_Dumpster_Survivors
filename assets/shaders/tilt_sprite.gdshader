shader_type spatial;
render_mode unshaded, cull_disabled;

#include "res://assets/shaders/tilt_paint.gdshaderinc"

void fragment() {
	vec4 color = paint(UV, vec4(tint.rgb, 1.0));
	float bayer = fract(dot(floor(mod(FRAGCOORD.xy / 2.0, 4.0)), vec2(0.5, 0.3125)));
	if (color.a < 0.4 || bayer >= tint.a) {
		discard;
	}
	ALBEDO = linear_color(color.rgb);
}
