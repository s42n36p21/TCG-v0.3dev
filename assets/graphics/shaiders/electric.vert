#version 330 core
in vec2 position;
in vec4 color;
in vec2 uv_coord;
in float frame;

out vec4 vertex_color;
out vec2 uv;
out float iframe;

uniform WindowBlock
{
    mat4 projection;
    mat4 view;
} window;

void main()
{
    gl_Position = window.projection * window.view * vec4(position, 0.0, 1.0);
    vertex_color = color;
    uv = uv_coord;
    iframe = frame;
}