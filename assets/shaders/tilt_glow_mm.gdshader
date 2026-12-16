shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;

varying vec4 v_custom;

void vertex() {
	v_custom = INSTANCE_CUSTOM;
}

void fragment() {
	vec4 tint = v_custom;
	float reach = clamp(1.0 - length(UV - vec2(0.5)) * 2.0, 0.0, 1.0);
	ALBEDO = tint.rgb;
	ALPHA = reach * reach * tint.a;
}
