shader_type spatial;
render_mode unshaded, cull_back;

uniform vec3 base : source_color = vec3(1.0);
uniform vec3 stripe : source_color = vec3(1.0);
uniform vec3 dirt : source_color = vec3(0.2, 0.13, 0.07);
uniform float stripes = 0.0;
uniform float dots = 0.0;
uniform float grime = 0.0;
instance uniform float flash = 0.0;
uniform float glow = 0.0;
uniform float worn = 0.0;
uniform float vivid = 0.0;
uniform float rim_scale = 1.0;
uniform vec3 tone = vec3(1.0);

varying vec3 local;
varying vec3 facing;
varying float height;

void vertex() {
	local = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	height = NORMAL.y;
}

float hash(vec3 p) {
	return fract(sin(dot(p, vec3(12.9, 78.2, 37.7))) * 43758.5453);
}

float noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(hash(i), hash(i + vec3(1.0, 0.0, 0.0)), f.x), mix(hash(i + vec3(0.0, 1.0, 0.0)), hash(i + vec3(1.0, 1.0, 0.0)), f.x), f.y);
	float b = mix(mix(hash(i + vec3(0.0, 0.0, 1.0)), hash(i + vec3(1.0, 0.0, 1.0)), f.x), mix(hash(i + vec3(0.0, 1.0, 1.0)), hash(i + vec3(1.0, 1.0, 1.0)), f.x), f.y);
	return mix(a, b, f.z);
}

void fragment() {
	vec3 paint = base;
	if (stripes > 0.0 && fract(atan(local.x, local.z) / 6.2831853 * stripes + noise(local * 14.0) * 0.12) < 0.34) {
		paint = stripe;
	}
	if (dots > 0.0 && hash(floor(local * dots * 0.7)) > 0.94) {
		paint = mix(paint, stripe, 0.7);
	}
	float decay = worn * (1.0 - vivid) * (1.0 - smoothstep(0.0, 0.5, glow));
	if (decay > 0.0) {
		vec3 crumb = floor(local * 26.0) / 26.0;
		float luma = dot(paint, vec3(0.3, 0.55, 0.15));
		paint = mix(paint, vec3(luma) * vec3(1.04, 1.0, 0.86), 0.38 * decay);
		paint *= mix(1.0, 0.76, decay);
		float rot = noise(crumb * 6.5 + base * 11.0 + 17.0) * 0.72 + noise(crumb * 19.0 + 5.0) * 0.28;
		float sunk = clamp(0.5 - height * 0.5, 0.0, 1.0);
		if (rot + sunk * 0.12 > 0.68) {
			paint = mix(paint, vec3(0.13, 0.09, 0.045), 0.68 * decay);
		} else if (rot > 0.6) {
			paint = mix(paint, vec3(0.24, 0.22, 0.1), 0.42 * decay);
		}
		if (noise(crumb * 4.2 + 41.0) > 0.74) {
			paint = mix(paint, vec3(0.22, 0.03, 0.035), 0.6 * decay);
		}
		if (hash(floor(local * 34.0) + 9.0) > 0.94) {
			paint *= mix(1.0, 0.55, decay);
		}
	}
	vec2 pixel = floor(FRAGCOORD.xy);
	float checker = mod(pixel.x + pixel.y, 2.0);
	if (grime > 0.0) {
		vec3 cell = floor(local * 30.0) / 30.0;
		float stain = noise(cell * 9.0 + base * 7.0) * 0.7 + noise(cell * 23.0) * 0.3;
		float low = clamp(0.55 - height * 0.45, 0.0, 1.0);
		float amount = stain + low * 0.14 * grime;
		if (amount > 0.8) {
			paint = mix(paint, dirt, 0.5 * grime);
		} else if (amount > 0.74) {
			paint = mix(paint, dirt, 0.25 * grime);
		}
		float streak = noise(vec3(cell.x * 34.0, cell.y * 5.0, cell.z * 34.0));
		if (streak > 0.8 && noise(cell * 6.0 + 3.0) > 0.6) {
			paint *= mix(1.0, 0.75, grime);
		}
		if (hash(floor(local * 21.0) + 5.0) > 0.988) {
			paint *= mix(1.0, 0.65, grime);
		}
	}
	float lit = dot(normalize(facing), normalize(vec3(-0.45, 0.75, 0.55)));
	float hatch = mod(pixel.x - pixel.y, 3.0);
	vec3 shaded = paint;
	if (lit < -0.12) {
		shaded = paint * vec3(0.28, 0.21, 0.4);
		if (hatch < 1.0) {
			shaded *= 0.8;
		}
	} else if (lit < 0.1) {
		shaded = paint * vec3(0.5, 0.39, 0.6);
	} else if (lit < 0.3) {
		shaded = checker < 0.5 ? paint * vec3(0.55, 0.45, 0.65) : paint * 0.82;
	} else if (lit > 0.965 && checker < 0.5) {
		shaded = mix(paint, vec3(1.0, 0.95, 0.8), 0.18);
	}
	if (lit < 0.1) {
		shaded *= mix(1.0, 0.66, decay);
	}
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	shaded += vec3(0.55, 0.2, 0.9) * smoothstep(0.72, 0.9, rim) * step(facing.x, 0.2) * 0.3 * (1.0 - 0.55 * decay) * rim_scale;
	vec3 lamp = vec3(1.0, 0.86, 0.16) * (lit < 0.1 ? 0.85 : 1.35);
	ALBEDO = mix(mix(mix(shaded, base * 1.3, glow), lamp, vivid * worn * 0.85), vec3(1.0), flash) * tone;
}
