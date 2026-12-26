#version 330 core

layout (location = 0) in vec3 aPosition;
layout (location = 1) in vec3 aNormal;
layout (location = 2) in vec2 aTexCoords;
layout (location = 3) in vec3 aTangent;
layout (location = 4) in vec3 aColor;

out vec2 TexCoords;
out vec3 FragPos;
out vec3 ViewPos;
out mat3 TBN;

uniform mat4 model;
uniform WindowBlock
    {
        mat4 projection;
        mat4 view;
    } window;
uniform vec3 viewPosition;

void main()
{
    TexCoords = aTexCoords;
    FragPos = vec3(model * vec4(aPosition, 1.0));
    ViewPos = viewPosition;
    
    // Матрица TBN для normal mapping
    vec3 T = normalize(vec3(model * vec4(aTangent, 0.0)));
    vec3 N = normalize(vec3(model * vec4(aNormal, 0.0)));
    T = normalize(T - dot(T, N) * N);
    vec3 B = cross(N, T);
    TBN = mat3(T, B, N);
    
    gl_Position = projection * view * vec4(FragPos, 1.0);
}