shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D picture : source_color, filter_nearest;
uniform vec2 cover = vec2(1.0);
uniform float clock = 0.0;
uniform float tear = 0.0;
uniform float dead = 0.0;
uniform vec3 wash = vec3(1.0);

float grain(vec2 at) {
	return fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 at = UV * cover + 0.5;
	float row = floor(at.y * 90.0);
	float jerk = step(0.72, grain(vec2(row * 0.13, floor(clock * 9.0))));
	at.x += (grain(vec2(row, floor(clock * 24.0))) - 0.5) * 0.09 * tear * jerk;
	vec3 color = texture(picture, at).rgb;
	float band = smoothstep(0.09, 0.0, abs(fract(at.y * 1.4 + clock * 1.9) - 0.5));
	float noise = grain(floor(at * vec2(373.0, 210.0)) + fract(clock * 7.3));
	color = mix(color, vec3(noise * 0.6), clamp(tear * (band * 0.85 + 0.1), 0.0, 1.0));
	color *= 0.86 + 0.14 * step(0.5, fract(at.y * 210.0));
	ALBEDO = mix(color, vec3(0.001, 0.003, 0.012) + noise * 0.004, dead) * wash;
}
