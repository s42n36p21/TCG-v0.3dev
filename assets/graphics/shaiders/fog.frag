#version 330 core

in vec2 texture_coords;
in vec4 a_color1;
in vec4 a_color2;
out vec4 final_color;

uniform WindowBlock 
{
    mat4 projection;
    mat4 view;
} window;  

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
}

void main()
{   
    float dist = length(texture_coords) / 1.414;
    
    vec4 base_color = mix(a_color1, a_color2, vec4(dist));
    
    float noise = random(texture_coords.xy) * 0.05 - 0.025;
    
    float dithered_dist = dist + noise;
    vec4 dithered_color = mix(a_color1, a_color2, vec4(dithered_dist));
    
    final_color = mix(base_color, dithered_color, 0.7);
}