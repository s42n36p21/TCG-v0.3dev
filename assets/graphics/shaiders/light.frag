#version 330 core

in vec2 TexCoords;
in vec3 FragPos;
in vec3 ViewPos;
in mat3 TBN;

out vec4 FragColor;

// Текстуры
uniform sampler2D albedoMap;
uniform sampler2D normalMap;
uniform sampler2D packedMap; // AO (R), Roughness (G), Metalness (B)

// Параметры освещения
uniform vec3 lightPositions[4];
uniform vec3 lightColors[4];
uniform int numLights;

// Параметры камеры
uniform vec3 viewPos;

// Дополнительные настройки
uniform float ambientStrength = 0.1;

// Функция получения нормали из normal map
vec3 getNormalFromMap()
{
    vec3 tangentNormal = texture(normalMap, TexCoords).xyz;
    tangentNormal = tangentNormal * 2.0 - 1.0;
    return normalize(TBN * tangentNormal);
}

// Модель освещения Блинна-Фонга
vec3 BlinnPhong(vec3 lightDir, vec3 viewDir, vec3 normal, vec3 albedo, float roughness, float metalness)
{
    // Диффузная составляющая
    float diff = max(dot(normal, lightDir), 0.0);
    vec3 diffuse = diff * albedo;
    
    // Спекулярная составляющая (Блинн-Фонг)
    vec3 halfwayDir = normalize(lightDir + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0), 32.0 / (roughness * roughness + 0.01));
    
    // Для металлов спекуляр отражает цвет albedo, для диэлектриков - белый
    vec3 specularColor = mix(vec3(1.0), albedo, metalness);
    vec3 specular = spec * specularColor;
    
    return diffuse + specular;
}

void main()
{
    // Загрузка текстур
    vec3 albedo = texture(albedoMap, TexCoords).rgb;
    vec3 packed = texture(packedMap, TexCoords).rgb;
    
    float ao = packed.r;
    float roughness = packed.g;
    float metalness = packed.b;
    
    // Получение нормали из normal map
    vec3 normal = getNormalFromMap();
    
    // Вектор направления на камеру
    vec3 viewDir = normalize(viewPos - FragPos);
    
    // Ambient освещение с учетом occlusion
    vec3 ambient = ambientStrength * albedo * ao;
    
    vec3 result = ambient;
    
    // Цикл по всем источникам света
    for(int i = 0; i < numLights; i++)
    {
        vec3 lightDir = normalize(lightPositions[i] - FragPos);
        float distance = length(lightPositions[i] - FragPos);
        
        // Ослабление света с расстоянием (опционально)
        float attenuation = 1.0 / (1.0 + 0.09 * distance + 0.032 * distance * distance);
        
        // Расчет освещения по модели Блинна-Фонга
        vec3 lighting = BlinnPhong(lightDir, viewDir, normal, albedo, roughness, metalness);
        
        // Суммируем с учетом цвета света и затухания
        result += lighting * lightColors[i] * attenuation;
    }
    
    FragColor = vec4(result, 1.0);
}