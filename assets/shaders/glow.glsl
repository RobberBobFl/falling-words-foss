#version 330 core

// Glow/Bloom shader for neon text

in vec2 v_texcoord;
out vec4 fragColor;

uniform sampler2D u_texture;
uniform float u_intensity;
uniform vec3 u_glow_color;

void main() {
    vec4 tex = texture(u_texture, v_texcoord);

    // If pixel has content, apply glow
    if (tex.a > 0.0) {
        // Base color
        vec3 color = tex.rgb;

        // Add glow color
        color += u_glow_color * u_intensity * tex.a;

        fragColor = vec4(color, tex.a);
    } else {
        fragColor = vec4(0.0);
    }
}