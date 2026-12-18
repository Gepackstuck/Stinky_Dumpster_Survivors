shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;

// Shadows use the silhouette only. Flash, outline and palette belong to the body.
uniform sampler2D sheet : filter_nearest;
instance uniform vec4 uv_rect = vec4(0.0, 0.0, 1.0, 1.0);
instance uniform vec4 tint = vec4(1.0);

void fragment() {
	ALBEDO = vec3(0.0);
	ALPHA = texture(sheet, uv_rect.xy + UV * uv_rect.zw).a * tint.a;
}
