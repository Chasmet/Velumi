shader_type spatial;
render_mode unshaded, cull_disabled, world_vertex_coords;
uniform vec3 tint:source_color;
uniform vec3 speed;
uniform vec3 origin;
uniform vec4 roof=vec4(0.);
void vertex(){
 // A moving volume around the camera, with particles anchored in world space.
 vec3 loc=MODEL_MATRIX[3].xyz;
 vec3 center=CAMERA_POSITION_WORLD+vec3(0.,0.,-3.);
 vec3 dim=vec3(14.,9.,13.);
 float id=float(INSTANCE_ID);
 vec3 offset=loc-origin-center+speed*TIME*(.76+fract(id*.177)*.43);
 offset.x+=.16*sin(TIME*1.45+id);
 vec3 animated=mod(offset+dim*.5,dim)-dim*.5;
 vec3 edge=abs(animated/dim);
 float scale=1.-smoothstep(.405,.50,max(edge.x,max(edge.y,edge.z)));
 vec3 delta=animated+center-roof.xyz;
 if (roof.w>.5 && delta.y<.0 && abs(delta.x)<1.39 && abs(delta.z)<1.55) scale=0.;
 VERTEX=(VERTEX-loc)*scale+animated+center;
}
void fragment(){ ALBEDO=tint; }
