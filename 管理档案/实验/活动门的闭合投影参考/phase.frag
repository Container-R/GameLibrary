#version 120
// Analytic periodic stripe phase; one shader output pixel per independent test.
mat2 rotation(float quarter_turn) {
    float c = 1.0 - quarter_turn;
    float s = quarter_turn;
    return mat2(c, s, -s, c);
}
mat2 inverse_rotation(float quarter_turn) {
    float c = 1.0 - quarter_turn;
    float s = quarter_turn;
    return mat2(c, -s, s, c);
}
float live_coord(float hinge, float local_x, float turn) {
    return (vec2(hinge, 0.0) + rotation(turn) * vec2(local_x, 0.0)).x;
}
float anchored_coord(float hinge, float local_x, float live_turn, float ref_turn) {
    vec2 anchor = vec2(hinge, 0.0);
    vec2 world = anchor + rotation(live_turn) * vec2(local_x, 0.0);
    vec2 local = inverse_rotation(live_turn) * (world - anchor);
    return (anchor + rotation(ref_turn) * local).x;
}
vec3 debug_axis(vec3 normal) {
    vec3 w = abs(normal);
    w *= w;
    return w / (w.x + w.y + w.z);
}
void main() {
    int id = int(gl_FragCoord.x);
    float x = 0.0;
    if (id == 0) x = 3.2;
    else if (id == 1) x = anchored_coord(2.0, 1.2, 0.0, 0.0);
    else if (id == 2) x = anchored_coord(2.0, 1.2, 0.0, 1.0);
    else if (id == 3) x = live_coord(2.0, 0.6, 0.0);
    else if (id == 4) x = live_coord(2.0, 0.6, 1.0);
    else if (id == 5) x = anchored_coord(2.0, 0.6, 1.0, 0.0);
    else if (id == 6) x = anchored_coord(3.25, 0.6, 1.0, 0.0);
    else if (id == 7) x = 0.6;
    if (id == 8) gl_FragColor = vec4(debug_axis(vec3(-1,0,0)), 1.0);
    else if (id == 9) gl_FragColor = vec4(debug_axis(vec3(0,1,0)), 1.0);
    else gl_FragColor = vec4(vec3(fract(x / 3.0)), 1.0);
}
