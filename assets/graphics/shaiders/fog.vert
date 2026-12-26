#version 330 core
in vec2 position;
in vec4 color1;
in vec4 color2;
out vec2 texture_coords;
out vec4 a_color1;
out vec4 a_color2;

uniform WindowBlock 
{
    mat4 projection;
    mat4 view;
} window;  

void main()
{
    gl_Position = vec4(position, 0.0, 1.0);
    texture_coords = position;
    a_color1 = color1;
    a_color2 = color2;
}