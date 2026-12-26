#version 330 core
in vec2 texture_coords;
out vec4 final_color;

uniform sampler2D our_texture;
uniform vec2 window_size;
uniform vec2 texture_size;

uniform WindowBlock 
{
    mat4 projection;
    mat4 view;
} window;  

// Параметры освещения
uniform vec3 SunPos = vec3(0.3, 0.3, 1.0);
uniform vec3 lightPos = vec3(0.0, 0.0, 1.0);      // Позиция источника света
uniform vec3 lightColor = vec3(1.0, 1.0, 1.0);    // Цвет источника света
uniform vec3 viewPos ;    // Позиция камеры

// Параметры материалов
uniform float ambientStrength = 0.1;
uniform float specularStrength = 0.0;
uniform int shininess = 64;

void main()
{
    // Преобразуем нормализованные координаты в экранные (от -size/2 до +size/2)
    vec2 screen_coords = (texture_coords - 0.5) * window_size;
    
    
    //screen_coords = ((window.projection * window.view * vec4(screen_coords, 0.0,-1 + window.projection[2][2])).xy)* window_size/2;
    vec2 t = vec2(window.projection[3][0], window.projection[3][1]) * window_size;
    vec2 s = vec2(window.projection[0][0], window.projection[1][1]) * window_size;
    screen_coords = (screen_coords - t/2)/s*2;
    vec3 FragPos = vec3(screen_coords, 0);


    vec3 norm = vec3(0,0,1);

    // Ambient
    vec3 ambient = ambientStrength * lightColor;
    
    // Diffuse
    vec3 lightDir = normalize(lightPos - FragPos);
    float diff = max(dot(norm, lightDir), 0.0);
    vec3 diffuse = diff * lightColor;
    vec3 diffSun = max(dot(norm, SunPos), 0.0) * lightColor;
    
    // Specular 
    vec3 viewDir = normalize(viewPos - FragPos);
    vec3 reflectDir = reflect(-lightDir, norm);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);
    vec3 specular = specularStrength * spec * lightColor;
    
    // Суммируем все компоненты освещения
    vec3 lighting = (ambient + diffuse + specular + diffSun*0.2);

    // Центрируем текстуру и создаем бесконечное повторение
    vec2 repeated_tex_coords = fract((screen_coords + texture_size * 0.5) / texture_size);
    
    final_color = vec4(texture(our_texture, repeated_tex_coords).xyz * lighting, 1);
    
}