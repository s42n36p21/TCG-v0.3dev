#version 330 core

in vec3 aPosition;
in vec2 aTexCoords;
in vec4 aColor;
in vec3 aNormal;
in vec3 aPackIndex;

in vec2 scale;
in float rotation;
in vec2 translate;

out vec3 FragPos;
out vec2 TexCoords;
out vec4 Color;
out vec3 ViewPos;
out mat3 TBN;
out vec3 PackIndex;

mat4 m_scale = mat4(1.0);
mat4 m_rotation = mat4(1.0);
mat4 m_translate = mat4(1.0);

uniform WindowBlock
    {
        mat4 projection;
        mat4 view;
    } window;

uniform vec3 viewPosition = vec3(10.0);

void main()
{
    m_translate[3][0] = translate.x;
    m_translate[3][1] = translate.y;
    m_rotation[0][0] =  cos(-radians(rotation));
    m_rotation[0][1] =  sin(-radians(rotation));
    m_rotation[1][0] = -sin(-radians(rotation));
    m_rotation[1][1] =  cos(-radians(rotation));
    m_scale[0][0] = scale.x;
    m_scale[1][1] = scale.y;
    m_scale[2][2] = 1.0;

    mat4 model = m_translate * m_rotation * m_scale;

    vec3 N = normalize(vec3(model * vec4(aNormal, 0.0)));
    vec3 T = vec3(-N.y, N.x, 0.0);
    vec3 B = cross(N, T);

    TBN = mat3(T, B, N);
    ViewPos = viewPosition;
    Color = aColor;
    TexCoords = aTexCoords;
    PackIndex = aPackIndex;

    FragPos = vec3(model * vec4(aPosition, 1.0));
    gl_Position = window.projection * window.view * vec4(FragPos, 1.0);
}