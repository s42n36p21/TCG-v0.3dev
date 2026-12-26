#version 330 core

in vec3 FragPos;
in vec2 TexCoords;
in vec4 Color;
in vec3 ViewPos;
in mat3 TBN;
in vec3 PackIndex;

out vec4 FragColor;

uniform sampler2DArray packedMaps;

uniform vec3 sunDirection = vec3(0.5, 0.5, 1.0);
uniform vec3 sunColor = vec3(1.0);

uniform vec3 lightPositions[16];
uniform vec3 lightColors[16];
uniform vec3 lightAttenuation[16];
uniform int numLights = 0;

uniform float ambientStrength = 0.1;
uniform float heightScale = 10.0;
uniform float glowIntensity = 1.0;

vec3 getNormalFromMap(vec3 normalMap)
{
    vec3 tangentNormal = normalMap;
    tangentNormal = tangentNormal * 2.0 - 1.0;
    return normalize(TBN * tangentNormal);
}

vec3 BlinnPhong(vec3 lightDir, vec3 viewDir, vec3 normal, vec3 albedo, float roughness, float metalness)
{
    float diff = max(dot(normal, lightDir), 0.0);
    vec3 diffuse = diff * albedo;

    vec3 halfwayDir = normalize(lightDir + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0), 32.0 / (roughness * roughness + 0.01));

    vec3 specularColor = mix(vec3(1.0), albedo, metalness);
    vec3 specular = spec * specularColor;
    
    return diffuse + specular;
}

void main()
{   
    vec4 color = vec4(Color.rgb*2, Color.a);

    vec4 packed0 = texture(packedMaps, vec3(TexCoords, PackIndex.x)) * color;
    vec4 packed1 = texture(packedMaps, vec3(TexCoords, PackIndex.y));
    vec4 packed2 = texture(packedMaps, vec3(TexCoords, PackIndex.z));

    vec3 albedo = packed0.rgb;
    vec3 normalMap = packed1.xyz;
    float height = packed1.w;
    float ao = packed2.r;
    float roughness = packed2.g;
    float metalness = packed2.b;
    float glow = packed2.a;

    vec3 Pos = FragPos + (height - 0.5) * heightScale;

    vec3 normal = getNormalFromMap(normalMap);
    vec3 viewDir = normalize(ViewPos - Pos);
    
    vec3 ambient = ambientStrength * albedo * ao;
    
    vec3 result = ambient;

    vec3 emissive = glow * glowIntensity * albedo;
    result += emissive;

    vec3 sunLighting = BlinnPhong(normalize(sunDirection), viewDir, normal, albedo, roughness, metalness);
    result += sunLighting * sunColor;
    
    for(int i = 0; i < numLights; i++)
    {
        vec3 lightDir = normalize(lightPositions[i] - Pos);
        float distance = length(lightPositions[i] - Pos);
        float attenuation = 1.0 / (lightAttenuation[i].z + lightAttenuation[i].y * distance + lightAttenuation[i].x * distance * distance);
        
        vec3 lighting = BlinnPhong(lightDir, viewDir, normal, albedo, roughness, metalness);
        
        result += lighting * lightColors[i] * attenuation;
    }
    
    FragColor = vec4(result, packed0.a);
}