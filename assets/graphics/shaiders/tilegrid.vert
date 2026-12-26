#version 330 core
in vec2 position;
out vec2 pos;

uniform WindowBlock 
{
    mat4 projection;
    mat4 view;
} window;  

void main()
{
    gl_Position = vec4(position, 0.0, 1.0);
    pos = position;
}