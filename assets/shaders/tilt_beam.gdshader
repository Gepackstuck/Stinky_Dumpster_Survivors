shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;

instance uniform vec4 tint = vec4(1.0, 0.85, 0.15, 1.0);
instance uniform float phase = 0.0;

void fragment() {
	float up = 1.0 - UV.y * 2.0;
	float fade = clamp(1.0 - up, 0.0, 1.0);
	float stripes = pow(max(sin(UV.x * 62.8318 + phase), 0.0), 3.0);
	float rise = 0.5 + 0.5 * sin((up * 9.0 - TIME * 4.5) + UV.x * 25.0 + phase);
	ALBEDO = tint.rgb;
	ALPHA = fade * fade * (0.04 + stripes * rise * 0.24) * tint.a * step(UV.y, 0.5);
}
