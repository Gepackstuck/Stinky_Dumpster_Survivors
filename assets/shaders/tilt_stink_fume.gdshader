shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;

varying float seed;

void vertex() {
	seed = INSTANCE_CUSTOM.r;
}

void fragment() {
	vec2 uv = floor(UV * vec2(16.0, 24.0)) / vec2(16.0, 24.0);
	float up = 1.0 - uv.y;
	float time = TIME * 1.7 + seed * 20.0;
	float alpha = 0.0;
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float x = 0.22 + k * 0.28 + sin(up * 9.0 - time * 2.4 + k * 2.1) * 0.085;
		float life = fract(time * 0.34 + k * 0.37);
		float window = smoothstep(0.0, 0.12, up - life * 0.55) * smoothstep(0.5, 0.2, up - life * 0.55);
		alpha = max(alpha, step(abs(uv.x - x), 0.075) * window * (1.0 - life * 0.5));
	}
	float fly = 0.0;
	for (int i = 0; i < 2; i++) {
		float k = float(i);
		vec2 at = vec2(0.5 + cos(time * (3.1 + k) + k * 3.0) * 0.34, 0.52 + sin(time * (4.3 - k) + k) * 0.2);
		fly = max(fly, step(max(abs(uv.x - at.x), abs(uv.y - at.y)), 0.05));
	}
	if (alpha < 0.05 && fly < 0.5) {
		discard;
	}
	ALBEDO = mix(vec3(0.5, 0.85, 0.08), vec3(0.02, 0.02, 0.01), fly);
	ALPHA = max(alpha * 0.95, fly);
}
