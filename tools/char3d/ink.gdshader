shader_type spatial;
render_mode unshaded, cull_front;

uniform float width = 0.022;

float hash(vec3 p) {
	return fract(sin(dot(p, vec3(12.9, 78.2, 37.7))) * 43758.5453);
}

void vertex() {
	vec3 scale = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	vec3 spot = floor(VERTEX * scale * 11.0);
	float wobble = 0.45 + hash(spot + floor(TIME * 7.0) * 0.37) * 1.25;
	VERTEX += NORMAL * width * wobble / max(scale, vec3(0.001));
}

void fragment() {
	ALBEDO = vec3(0.006, 0.003, 0.004);
}
