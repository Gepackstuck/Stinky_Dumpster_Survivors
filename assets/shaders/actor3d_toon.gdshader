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
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	shaded += vec3(0.55, 0.2, 0.9) * smoothstep(0.72, 0.9, rim) * step(facing.x, 0.2) * 0.3;
	ALBEDO = mix(mix(shaded, base * 1.3, glow), vec3(1.0), flash);
}
