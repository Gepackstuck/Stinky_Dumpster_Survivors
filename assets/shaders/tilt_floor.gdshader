shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;

uniform sampler2D baked : filter_linear, repeat_enable;
uniform sampler2D relief : filter_linear_mipmap, repeat_enable;
uniform sampler2D dapple : filter_linear, repeat_enable;
uniform vec2 uv_scale = vec2(1.0);
uniform vec3 ground = vec3(1.5);
uniform vec3 patch_light = vec3(0.5, 0.35, 0.8);
uniform float patch_strength = 0.55;
uniform float relief_size = 330.0;
uniform float unit = 0.01;

varying vec2 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz / unit;
}

float luma(vec3 c) {
	return dot(c, vec3(0.299, 0.587, 0.114));
}

void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 color = texture(baked, uv).rgb;
	vec2 texel = 1.5 / vec2(textureSize(baked, 0));
	float side = luma(texture(baked, uv + vec2(texel.x, 0.0)).rgb) - luma(texture(baked, uv - vec2(texel.x, 0.0)).rgb);
	float down = luma(texture(baked, uv + vec2(0.0, texel.y)).rgb) - luma(texture(baked, uv - vec2(0.0, texel.y)).rgb);
	vec4 bump = texture(relief, spot / relief_size);
	vec4 coarse = texture(relief, spot.yx / (relief_size * 2.7) + vec2(0.37, 0.11));
	vec2 slope = bump.rg - vec2(0.5) + (coarse.rg - vec2(0.5)) * 0.55 + vec2(-side, down) * 0.7;
	NORMAL_MAP = vec3(clamp(slope + vec2(0.5), vec2(0.0), vec2(1.0)), 1.0);
	NORMAL_MAP_DEPTH = 1.15;
	float cavity = mix(0.68, 1.15, bump.b) * mix(0.86, 1.1, coarse.b);
	float wet = smoothstep(0.35, 0.75, coarse.a);
	vec3 paint = pow(color * ground, vec3(2.2)) * cavity * mix(1.0, 0.55, wet);
	ALBEDO = paint;
	ROUGHNESS = mix(0.96, 0.2, wet);
	SPECULAR = mix(0.08, 0.7, wet);
	float first = texture(dapple, spot / 640.0 + vec2(TIME * 0.006, TIME * 0.002)).r;
	float second = texture(dapple, spot / 430.0 - vec2(TIME * 0.004, TIME * 0.005)).r;
	float glow = smoothstep(0.12, 0.55, first * second);
	EMISSION = paint * patch_light * glow * patch_strength + patch_light * wet * glow * 0.012;
}
