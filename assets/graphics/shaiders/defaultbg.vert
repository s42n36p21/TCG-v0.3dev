#version 330 core
in vec2 position;
in vec2 tex_coords;
out vec2 texture_coords;

uniform WindowBlock 
{
    mat4 projection;
    mat4 view;
} window;  

void main()
{
    gl_Position = vec4(position, 0.0, 1.0);
    texture_coords = tex_coords;
}