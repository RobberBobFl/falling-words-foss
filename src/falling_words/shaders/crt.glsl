#version 330 core

// CRT Shader - Scanlines, vignette, curvature, noise

in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_texture;
uniform float u_time;
uniform float u_scanline_intensity;
uniform float u_vignette_intensity;
uniform float u_curvature;
uniform float u_noise_intensity;
uniform vec2 u_resolution;

#define PI 3.14159265359

// Random noise
float rand(vec2 co) {
    return fract(sin(dot(co.xy, vec2(12.9898, 78.233))) * 43758.5453);
}

// Barrel distortion
vec2 barrel_distort(vec2 uv, float k) {
    vec2 center = vec2(0.5, 0.5);
    vec2 diff = uv - center;
    float r2 = dot(diff, diff);
    float factor = 1.0 + k * r2;
    return center + diff * factor;
}

// Vignette
float vignette(vec2 uv, float intensity) {
    vec2 center = vec2(0.5, 0.5);
    float dist = distance(uv, center) * 1.4;
    return 1.0 - smoothstep(0.0, 1.0, dist) * intensity;
}

void main() {
    vec2 uv = v_texcoord;

    // Apply barrel distortion (curvature)
    if (u_curvature > 0.0) {
        uv = barrel_distort(uv, u_curvature);
    }

    // Sample texture
    vec4 color = texture(u_texture, uv);

    // Scanlines
    float scanline = sin(uv.y * u_resolution.y * 0.5 + u_time * 0.1) * 0.5 + 0.5;
    float scanline_factor = 1.0 - u_scanline_intensity * (1.0 - scanline) * 0.5;
    color.rgb *= scanline_factor;

    // Vignette
    float vig = vignette(uv, u_vignette_intensity);
    color.rgb *= vig;

    // Noise
    float noise = rand(uv * u_resolution + u_time * 100.0) * 2.0 - 1.0;
    color.rgb += noise * u_noise_intensity;

    // Slight color separation (chromatic aberration)
    vec2 offset = (uv - vec2(0.5)) * 0.001;
    float r = texture(u_texture, uv + offset).r;
    float b = texture(u_texture, uv - offset).b;
    color.r = r;
    color.b = b;

    fragColor = color;
}