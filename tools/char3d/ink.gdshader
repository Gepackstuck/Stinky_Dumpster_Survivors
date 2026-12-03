shader_type spatial;
render_mode unshaded, cull_front;

uniform float width = 0.022;

void vertex() {
	vec3 scale = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	VERTEX += NORMAL * width / max(scale, vec3(0.001));
}

void fragment() {
	ALBEDO = vec3(0.006, 0.003, 0.004);
}
