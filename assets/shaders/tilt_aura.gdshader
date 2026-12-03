shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;

instance uniform vec4 tint = vec4(1.0, 0.85, 0.15, 1.0);
instance uniform float phase = 0.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float angle = atan(p.y, p.x);
	float beat = 0.5 + 0.5 * sin(TIME * 4.2 + phase);
	float dashes = step(0.38, fract(angle / 6.2831853 * 11.0 + TIME * 0.35));
	float ring = smoothstep(0.055, 0.0, abs(r - 0.8)) * dashes;
	float inner = smoothstep(0.03, 0.0, abs(r - 0.62 - beat * 0.05)) * 0.7;
	float wave = smoothstep(0.045, 0.0, abs(r - fract(TIME * 0.7 + phase) * 0.98)) * (1.0 - r) * 1.4;
	float fill = clamp(1.0 - r, 0.0, 1.0) * (0.1 + 0.1 * beat);
	float rays = pow(max(sin(angle * 7.0 - TIME * 1.6), 0.0), 6.0) * smoothstep(1.0, 0.35, r) * smoothstep(0.2, 0.5, r) * 0.45;
	ALBEDO = tint.rgb;
	ALPHA = clamp(ring + inner + wave + fill + rays, 0.0, 1.0) * tint.a;
}
