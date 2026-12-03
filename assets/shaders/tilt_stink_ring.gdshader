shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;

varying float seed;

void vertex() {
	seed = INSTANCE_CUSTOM.r;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float beat = 0.5 + 0.5 * sin(TIME * 5.0 + seed * 40.0);
	float rim = smoothstep(0.11, 0.0, abs(r - 0.58 - beat * 0.07));
	float pulse = smoothstep(0.07, 0.0, abs(r - 0.6 - fract(TIME * 0.8 + seed) * 0.4)) * (1.0 - fract(TIME * 0.8 + seed));
	float hole = smoothstep(0.62, 0.4, r) * 0.72;
	float light = max(rim, pulse);
	ALBEDO = mix(vec3(0.015, 0.008, 0.004), mix(vec3(1.0, 0.78, 0.08), vec3(0.6, 1.0, 0.1), pulse), clamp(light, 0.0, 1.0));
	ALPHA = clamp(max(hole, light * 0.9), 0.0, 1.0);
}
