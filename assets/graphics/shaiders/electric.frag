#version 330 core
in vec4 vertex_color;
in vec2 uv;
in float iframe;

out vec4 final_color;
uniform float iTime;
uniform float scale;

uniform float gap = 0.660;
uniform float diff = 0.115;

float circle_mask() {
	return 1;
    return 1 - pow(min(0.5, length(uv-0.5))*2, 8);
}

vec3 random3(vec3 c) {
	float j = 4096.0*sin(dot(c,vec3(17.0, 59.4, 15.0)));
	vec3 r;
	r.z = fract(512.0*j);
	j *= .125;
	r.x = fract(512.0*j);
	j *= .125;
	r.y = fract(512.0*j);
	return r-0.5;
}

/* skew constants for 3d simplex functions */
const float F3 =  0.3333333;
const float G3 =  0.1666667;

/* 3d simplex noise */
float simplex3d(vec3 p) {
	 /* 1. find current tetrahedron T and it's four vertices */
	 /* s, s+i1, s+i2, s+1.0 - absolute skewed (integer) coordinates of T vertices */
	 /* x, x1, x2, x3 - unskewed coordinates of p relative to each of T vertices*/
	 
	 /* calculate s and x */
	 vec3 s = floor(p + dot(p, vec3(F3)));
	 vec3 x = p - s + dot(s, vec3(G3));
	 
	 /* calculate i1 and i2 */
	 vec3 e = step(vec3(0.0), x - x.yzx);
	 vec3 i1 = e*(1.0 - e.zxy);
	 vec3 i2 = 1.0 - e.zxy*(1.0 - e);
	 	
	 /* x1, x2, x3 */
	 vec3 x1 = x - i1 + G3;
	 vec3 x2 = x - i2 + 2.0*G3;
	 vec3 x3 = x - 1.0 + 3.0*G3;
	 
	 /* 2. find four surflets and store them in d */
	 vec4 w, d;
	 
	 /* calculate surflet weights */
	 w.x = dot(x, x);
	 w.y = dot(x1, x1);
	 w.z = dot(x2, x2);
	 w.w = dot(x3, x3);
	 
	 /* w fades from 0.6 at the center of the surflet to 0.0 at the margin */
	 w = max(0.6 - w, 0.0);
	 
	 /* calculate surflet components */
	 d.x = dot(random3(s), x);
	 d.y = dot(random3(s + i1), x1);
	 d.z = dot(random3(s + i2), x2);
	 d.w = dot(random3(s + 1.0), x3);
	 
	 /* multiply d by w^4 */
	 w *= w;
	 w *= w;
	 d *= w;
	 
	 /* 3. return the sum of the four surflets */
	 return dot(d, vec4(52.0));
}

/* const matrices for 3d rotation */
const mat3 rot1 = mat3(-0.37, 0.36, 0.85,-0.14,-0.93, 0.34,0.92, 0.01,0.4);
const mat3 rot2 = mat3(-0.55,-0.39, 0.74, 0.33,-0.91,-0.24,0.77, 0.12,0.63);
const mat3 rot3 = mat3(-0.71, 0.52,-0.47,-0.08,-0.72,-0.68,-0.7,-0.45,0.56);

vec3 hsv2rgb_smooth( in vec3 c )
{
    vec3 rgb = clamp( abs(mod(c.x*6.0+vec3(0.0,4.0,2.0),6.0)-3.0)-1.0, 0.0, 1.0 );

	rgb = rgb*rgb*(3.0-2.0*rgb); // cubic smoothing	

	return c.z * mix( vec3(1.0), rgb, c.y);
}

/* directional artifacts can be reduced by rotating each octave */
float simplex3d_fractal(vec3 m) {
    return   0.5333333*simplex3d(m*rot1)
			+0.2666667*simplex3d(2.0*m*rot2)
			+0.1333333*simplex3d(4.0*m*rot3)
			+0.0666667*simplex3d(8.0*m);
}

float duraction(float iTime, float rot){
return 1.0;
    return 1.0 + 0.01 * sin(iTime * 355.0 / 113.0 * 2.0);
}

float saturation(vec3 color) {
    float maxC = max(max(color.r, color.g), color.b);
    float minC = min(min(color.r, color.g), color.b);
    return (maxC - minC) / maxC;
}


void main()
{	
	float time = iTime + iframe;
    vec3 ver_color = vec3(1.25) * (vertex_color.xyz - vec3(0.1));
    float lum = dot(ver_color, vec3(0.299, 0.587, 0.114));

    float speed_z = 0.1 * duraction(time, 1.0);
    float speed_xy = 3.0;
    vec2 p = uv * scale;

    vec3 p_ne = vec3(p.x + time / speed_xy, p.y + time / speed_xy, speed_z);
    vec3 p_se = vec3(p.x + time / speed_xy, p.y - time / speed_xy, -speed_z);
    vec3 p_sw = vec3(p.x - time / speed_xy, p.y - time / speed_xy, speed_z);
    vec3 p_nw = vec3(p.x - time / speed_xy, p.y + time / speed_xy, -speed_z);

	vec3 p_up = vec3(p.x,p.y, speed_z*time);
    vec3 p_down = vec3(p.x,p.y, -speed_z*time);

    float value = simplex3d_fractal(p_ne * 16.0 + 8.0) + 
                  simplex3d_fractal(p_se * 16.0 + 8.0) +
                  simplex3d_fractal(p_sw * 16.0 + 8.0) + 
                  simplex3d_fractal(p_nw * 16.0 + 8.0);

    value = pow(0.15 + value*2.0, 0.25);
    value = step(gap, value)*(1.0 - step(gap+diff*scale*10, value))*value;

    float color_noise_up = simplex3d_fractal(p_up * 6.0 + 8.0)*0.4 + (1.2 - lum * 0.3);
    float color_noise_down = simplex3d_fractal(p_down* 3.0 + 8.0)*0.7 + (lum + 0.3) * saturation(vertex_color.xyz) * 0.8;

    vec4 pre_final_color = vec4(
        vec3(value) * (ver_color + color_noise_down) * color_noise_up,
        vertex_color.w * value);

    final_color = pre_final_color * circle_mask();
    // No GL_ALPHA_TEST in core, use shader to discard.
    if(final_color.a < 0.01){
        discard;
    }
}
