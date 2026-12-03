shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;

uniform sampler2D sheet : filter_nearest;
uniform float self_light = 0.3;
instance uniform vec4 tint = vec4(1.0);
instance uniform float shift = 0.0;

void fragment() {
	vec4 color = texture(sheet, UV + vec2(shift, 0.0));
	float bayer = fract(dot(floor(mod(FRAGCOORD.xy / 2.0, 4.0)), vec2(0.5, 0.3125)));
	if (color.a < 0.5 || bayer >= tint.a) {
		discard;
	}
	vec3 flat_normal = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	if (dot(flat_normal, VIEW) < 0.0) {
		flat_normal = -flat_normal;
	}
	NORMAL = flat_normal;
	vec3 paint = pow(color.rgb * tint.rgb * COLOR.rgb, vec3(2.2));
	ALBEDO = paint;
	EMISSION = paint * self_light;
	ROUGHNESS = 1.0;
}
