uniform sampler2D sheet : filter_nearest;
instance uniform vec4 uv_rect = vec4(0.0, 0.0, 1.0, 1.0);
instance uniform vec4 tint = vec4(1.0);
instance uniform vec4 flash = vec4(0.0);
instance uniform vec4 outline = vec4(0.0);
instance uniform vec4 variant = vec4(0.0, 1.0, 1.0, 0.0);

vec3 rgb2hsv(vec3 c) {
	vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	float e = 1.0e-10;
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

vec3 hsv2rgb(vec3 c) {
	vec4 K = vec4(1.0, 2.0 / 3.0, 1.0 / 3.0, 3.0);
	vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www);
	return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y);
}

vec4 paint(vec2 quad, vec4 color) {
	vec2 uv = uv_rect.xy + quad * uv_rect.zw;
	vec4 base = texture(sheet, uv) * color;
	vec2 px = 1.0 / vec2(textureSize(sheet, 0));
	if (outline.a > 0.0 && base.a < 0.1) {
		float around = max(max(texture(sheet, uv + vec2(px.x, 0.0)).a, texture(sheet, uv - vec2(px.x, 0.0)).a),
				max(texture(sheet, uv + vec2(0.0, px.y)).a, texture(sheet, uv - vec2(0.0, px.y)).a));
		if (around > 0.1) {
			return vec4(outline.rgb, outline.a * color.a);
		}
	}
#ifdef CUTOUT_SPRITE
	// The cutout pass discards these texels after the outline check.
	if (base.a < 0.4) {
		return base;
	}
#endif
	vec3 rgb = base.rgb;
	if (variant.x != 0.0 || variant.y != 1.0 || variant.z != 1.0) {
		vec3 hsv = rgb2hsv(rgb);
		if (hsv.y > 0.12) {
			hsv.x = fract(hsv.x + variant.x);
			if (variant.x != 0.0 && hsv.x > 0.2 && hsv.x < 0.42) {
				hsv.x = 0.5 + (hsv.x - 0.2) * 0.4;
			}
		}
		hsv.y = clamp(hsv.y * variant.y, 0.0, 1.0);
		hsv.z = clamp(hsv.z * variant.z, 0.0, 1.0);
		rgb = hsv2rgb(hsv);
	}
	if (variant.w > 0.0) {
		float up = texture(sheet, uv + vec2(0.0, -px.y * 2.0)).a;
		float up2 = texture(sheet, uv + vec2(0.0, -px.y * 4.0)).a;
		float dn = texture(sheet, uv + vec2(0.0, px.y * 2.0)).a;
		float dn2 = texture(sheet, uv + vec2(0.0, px.y * 4.0)).a;
		float lf = texture(sheet, uv + vec2(-px.x * 2.0, 0.0)).a;
		float rt = texture(sheet, uv + vec2(px.x * 2.0, 0.0)).a;
		float light = (1.0 - up) * 0.30 + (1.0 - up2) * 0.12 + (1.0 - lf) * 0.16;
		float dark = (1.0 - dn) * 0.34 + (1.0 - dn2) * 0.14 + (1.0 - rt) * 0.18;
		rgb = rgb * (1.0 + (light - dark) * variant.w);
		rgb += vec3(0.10, 0.08, 0.04) * (1.0 - up) * (1.0 - lf) * variant.w;
	}
	return vec4(mix(rgb, flash.rgb, flash.a), base.a);
}

vec3 linear_color(vec3 c) {
	return pow(max(c, vec3(0.0)), vec3(2.2));
}
