shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;

instance uniform vec4 tint = vec4(1.0, 0.6, 0.2, 0.4);

void fragment() {
	float reach = clamp(1.0 - length(UV - vec2(0.5)) * 2.0, 0.0, 1.0);
	ALBEDO = tint.rgb;
	ALPHA = reach * reach * tint.a;
}
