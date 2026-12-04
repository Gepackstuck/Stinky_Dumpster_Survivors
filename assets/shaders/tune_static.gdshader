shader_type canvas_item;

float grain(vec2 at) {
	return fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 cell = floor(UV * vec2(373.0, 210.0));
	float noise = grain(cell + fract(TIME * 7.3));
	float band = smoothstep(0.09, 0.0, abs(fract(UV.y * 1.4 + TIME * 1.9) - 0.5));
	float value = 0.025 + noise * 0.17 + band * noise * 0.4;
	COLOR = vec4(vec3(value), COLOR.a);
}
