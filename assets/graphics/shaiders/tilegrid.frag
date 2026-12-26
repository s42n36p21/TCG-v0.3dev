#version 330 core
in vec2  pos;
out vec4 final_color;

uniform vec2 window_size;
uniform vec2 tile_chunk_size;

uniform WindowBlock 
{
    mat4 projection;
    mat4 view;
} window;

void main()
{   
    vec2 tile_size = tile_chunk_size.xx;


    vec2 screen_coords = pos * window_size / 2 ;
    
    // Получаем мировые координаты
    vec2 t = vec2(window.projection[3][0], window.projection[3][1]) * window_size;
    vec2 s = vec2(window.projection[0][0], window.projection[1][1]) * window_size;
    vec2 world_coords = (screen_coords - t/2) / s * 2;

    vec2 is_line = fract(world_coords / tile_size);
    vec2 is_line_big = fract(world_coords / tile_size / tile_chunk_size.y);
    
    if (((is_line_big.x-(4/tile_size.x/s.x/tile_chunk_size.y/2)) < (4/tile_size.x/s.x/tile_chunk_size.y)) || ((is_line_big.y-(4/tile_size.x/s.y/tile_chunk_size.y/2)) <(4/tile_size.x/s.y/tile_chunk_size.y))) {
        
        final_color = vec4(0.1, 0.1, 0.1, 1.0); // Большие линии сетки
    
    } else if (((is_line.x-(2/tile_size.x/s.x/2)) < (2/tile_size.x/s.x)) || ((is_line.y-(2/tile_size.x/s.y/2)) <(2/tile_size.x/s.y))) {
        
        final_color = vec4(0.2, 0.2, 0.2, 1.0); // Обычные линии сетки
    
    } else {
        discard; // Прозрачный фон
    }
}