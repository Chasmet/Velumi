shader_type spatial;
render_mode unshaded,cull_disabled;
uniform vec3 tint:source_color;
uniform vec3 speed;
void vertex(){
 vec3 loc=MODEL_MATRIX[3].xyz;
 vec3 center=CAMERA_POSITION_WORLD+vec3(0.,.0,-3.);
 vec3 dim=vec3(14.,9.,13.);
 vec3 animated=mod(loc-center+speed*TIME*(.76+fract(float(INSTANCE_ID)*.177)*.43)+dim*.5,dim)-dim*.5;
 animated.x+=.16*sin(TIME*1.45+float(INSTANCE_ID));
 VERTEX+=inverse(mat3(MODEL_MATRIX))*(animated+center-loc);
}
void fragment(){ ALBEDO=tint; }
