#version 330 core
in vec4 vertex_colors;
in vec3 texture_coords;
in vec3 FragPos;

out vec4 final_colors;

uniform sampler2D sprite_texture;
uniform sampler2D normal_map;

uniform WindowBlock 
{
    mat4 projection;
    mat4 view;
} window;  


// Параметры освещения
uniform vec3 SunPos = vec3(0.3, 0.3, 1.0);
uniform vec3 lightColorSun = vec3(1.0, 1.0, 1.0);
uniform vec3 lightPos = vec3(0.0, 0.0, 1.0);      // Позиция источника света
uniform vec3 lightColor = vec3(1.0, 1.0, 1.0);    // Цвет источника света
uniform vec3 viewPos ;    // Позиция камеры

// Параметры материалов
uniform float ambientStrength = 0.1;
uniform float specularStrength = 0.5;
uniform int shininess = 64;

void main()
{    
    vec4 texColor = texture(sprite_texture, texture_coords.xy) * vertex_colors;
    vec3 normalFromMap = texture(normal_map, texture_coords.xy).rgb;
    normalFromMap = normalize(normalFromMap * 2.0 - 1.0);
    vec3 norm = normalFromMap;

    // Ambient
    vec3 ambient = ambientStrength * lightColorSun;
    
    // Diffuse
    vec3 lightDir = normalize(lightPos - FragPos);
    float diff = max(dot(norm, lightDir), 0.0);
    vec3 diffuse = diff * lightColor;
    vec3 diffSun = max(dot(norm, SunPos), 0.0) * lightColorSun;
    
    // Specular 
    vec3 viewDir = normalize(viewPos - FragPos);
    vec3 reflectDir = reflect(-lightDir, norm);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);
    vec3 specular = specularStrength * spec * lightColor;
    
    // Суммируем все компоненты освещения
    vec3 lighting = (ambient + diffuse + specular + diffSun*1.0);

    final_colors = vec4(texColor.rgb*lighting, texColor.a);
}