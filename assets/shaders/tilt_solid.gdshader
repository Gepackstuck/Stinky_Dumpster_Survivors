shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D sheet : filter_nearest;
instance uniform vec4 tint = vec4(1.0);
instance uniform float shift = 0.0;

void fragment() {
	vec4 color = texture(sheet, UV + vec2(shift, 0.0));
	float bayer = fract(dot(floor(mod(FRAGCOORD.xy / 2.0, 4.0)), vec2(0.5, 0.3125)));
	if (color.a < 0.5 || bayer >= tint.a) {
		discard;
	}
	ALBEDO = pow(color.rgb * tint.rgb * COLOR.rgb, vec3(2.2));
}
