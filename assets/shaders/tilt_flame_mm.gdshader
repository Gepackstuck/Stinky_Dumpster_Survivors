shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;

varying float v_seed;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	v_seed = INSTANCE_CUSTOM.r;
}

void fragment() {
	float seed = v_seed;
	vec2 uv = floor(UV * vec2(14.0, 20.0)) / vec2(14.0, 20.0);
	float height = 1.0 - uv.y;
	float time = floor(TIME * 18.0) / 18.0;
	float wide = noise(vec2(uv.x * 3.4 + seed, uv.y * 3.0 + time * 4.2));
	float fine = noise(vec2(uv.x * 7.0 - seed, uv.y * 6.0 + time * 7.5));
	float offset = uv.x - 0.5 - (wide - 0.5) * 0.46 * height;
	float body = 1.0 - abs(offset) * 2.3 / max(1.08 - height * 0.86, 0.12);
	float heat = body - height * 0.86 + (fine - 0.5) * 0.85;
	if (heat < 0.04) {
		discard;
	}
	vec3 color = mix(vec3(0.75, 0.05, 0.02), vec3(1.0, 0.33, 0.02), smoothstep(0.08, 0.3, heat));
	color = mix(color, vec3(1.0, 0.72, 0.1), smoothstep(0.34, 0.5, heat));
	color = mix(color, vec3(1.0, 0.96, 0.66), smoothstep(0.62, 0.75, heat));
	ALBEDO = color * 1.25;
	ALPHA = 0.94;
}
