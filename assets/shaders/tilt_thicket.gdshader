shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D sheet : filter_nearest;
uniform float cells = 12.0;
uniform float clear_near = 0.0;
uniform vec3 body : source_color = vec3(0.05, 0.02, 0.09);
uniform vec3 rim : source_color = vec3(0.42, 0.2, 0.7);
uniform vec3 eyes : source_color = vec3(1.0, 0.9, 0.2);

varying vec3 data;

void vertex() {
	data = INSTANCE_CUSTOM.rgb;
	float top = clamp(0.5 + VERTEX.y, 0.0, 1.0);
	VERTEX.x += sin(TIME * 1.15 + data.g * 6.2831853) * 0.045 * top * top;
}

void fragment() {
	vec4 mask = texture(sheet, vec2((data.r * 255.0 + UV.x) / cells, UV.y));
	float weave = fract(dot(floor(FRAGCOORD.xy / 2.0), vec2(0.5, 0.25)));
	if (mask.a < 0.5 || length(VERTEX) < clear_near * (0.65 + 0.7 * weave)) {
		discard;
	}
	float edge = mask.r;
	float eye = mask.g;
	float blink = step(0.08, fract(TIME * 0.21 + data.g * 7.0));
	float lift = mix(0.55, 1.25, 1.0 - UV.y);
	vec3 color = mix(body * lift, rim * data.b, edge);
	ALBEDO = mix(color, eyes * (0.4 + 1.6 * blink), eye);
}
