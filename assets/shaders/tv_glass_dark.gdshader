shader_type spatial;
render_mode unshaded, cull_disabled;

void fragment() {
	vec2 pixel = floor(FRAGCOORD.xy);
	float checker = mod(pixel.x + pixel.y, 2.0);
	vec3 deep = vec3(0.006, 0.009, 0.012);
	float shine = smoothstep(0.09, 0.0, abs(UV.x * 0.75 + UV.y + 0.28)) + 0.6 * smoothstep(0.025, 0.0, abs(UV.x * 0.75 + UV.y + 0.13));
	float halo = smoothstep(0.75, 0.0, length(UV));
	ALBEDO = deep + vec3(0.016, 0.024, 0.03) * shine * (0.6 + 0.4 * checker) + vec3(0.004, 0.01, 0.008) * halo;
}
