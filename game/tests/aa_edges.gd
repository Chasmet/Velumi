extends SceneTree
# Diagnostic geometry with fine diagonal silhouettes and a supersampled reference.
# Render via Vulkan Mobile or Compatibility, then compare captures numerically.
var out: String=OS.get_environment("VELUMI_CAPTURE")
var pane:=TextureRect.new()
var sample:=SubViewport.new()
var camera:=Camera3D.new()
func _initialize():
 call_deferred("run")
func run():
 root.add_child(sample)
 sample.own_world_3d=true
 sample.size=Vector2i(320,320)
 sample.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 var env:=WorldEnvironment.new()
 env.environment=Environment.new()
 env.environment.background_mode=Environment.BG_COLOR
 env.environment.background_color=Color(.045,.065,.09)
 sample.add_child(env)
 sample.add_child(camera)
 camera.projection=Camera3D.PROJECTION_ORTHOGONAL
 camera.size=2.
 camera.position=Vector3(0.,0.,3.)
 camera.current=true
 var st:=SurfaceTool.new()
 st.begin(Mesh.PRIMITIVE_TRIANGLES)
 var color:=StandardMaterial3D.new()
 color.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
 color.cull_mode=BaseMaterial3D.CULL_DISABLED
 color.albedo_color=Color(.90,.91,.86)
 # Two oblique contours, a fan of fine lines, and a slender silhouette.
 for v in [Vector3(-.84,-.64,0.),Vector3(.62,-.48,0.),Vector3(-.6,.79,0.)]:
  st.add_vertex(v)
 for i in 12:
  var x:=.26+i*.046
  var a:=Vector3(x,-.78,0.)
  var b:=Vector3(x-.19,.76,0.)
  var w:=Vector3(.005+float(i)*.0011,0.,0.)
  for v in [a-w,b-w,b+w,a-w,b+w,a+w]: st.add_vertex(v)
 var node:=MeshInstance3D.new()
 node.mesh=st.commit()
 node.material_override=color
 sample.add_child(node)
 root.add_child(pane)
 pane.size=Vector2(320,320)
 pane.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
 pane.stretch_mode=TextureRect.STRETCH_SCALE
 pane.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
 pane.texture=sample.get_texture()
 var resolve:=ShaderMaterial.new()
 resolve.shader=load("res://nature/scene_aa.gdshader")
 resolve.set_shader_parameter("strength",.78)
 await process_frame
 for i in 4:
  camera.position.x=float(i)*.0018
  # The reference uses 4x the linear resolution; measure downsampled CPU-side.
  sample.size=Vector2i(1280,1280)
  sample.msaa_3d=Viewport.MSAA_DISABLED
  for frame in 3: await RenderingServer.frame_post_draw
  sample.get_texture().get_image().save_png(out+"/ref-%d.png"%i)
  sample.size=Vector2i(320,320)
  for mode in ["off","msaa","resolve","combined","ultra"]:
   sample.msaa_3d=Viewport.MSAA_DISABLED if mode in ["off","resolve"] else (Viewport.MSAA_4X if mode=="ultra" else Viewport.MSAA_2X)
   pane.material=resolve if mode in ["resolve","combined","ultra"] else null
   for frame in 3: await RenderingServer.frame_post_draw
   var result:=root.get_texture().get_image()
   result.get_region(Rect2i(0,0,320,320)).save_png(out+"/%s-%d.png"%[mode,i])
 print("AA EDGE CAPTURES COMPLETE ",RenderingServer.get_current_rendering_method())
 quit()
