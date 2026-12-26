extends SceneTree
# Short visual route through all ten climates, plus a real-time simulation
# of camera interpolation and the three graphics settings.
var g
var failures:=0
var out:=OS.get_environment("VELUMI_CAPTURE")
func check(ok:bool,label:String):
 if not ok:
  failures+=1
  printerr("FAIL RENDER ",label)
func _initialize():
 call_deferred("run")
func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 await process_frame
 g.testing=true
 g.action("slot1")
 g.set_physics_process(false)
 check(physics_interpolation,"scene tree interpolation")
 check(g.camera.is_physics_interpolated(),"camera interpolation")
 check(g.hero.is_physics_interpolated(),"hero interpolation")
 for q in ([1] if OS.get_environment("VELUMI_SKIP_PROFILES")=="1" else [0,1,2]):
  g.quality=q
  g.apply_graphics()
  check(g.view.msaa_3d==(Viewport.MSAA_4X if q==2 else Viewport.MSAA_2X),"MSAA profile "+str(q))
  check(g.scene_output.material is ShaderMaterial,"edge resolve")
  check(g.view.size.x>=720,"viewport width")
  for i in 2: await RenderingServer.frame_post_draw
  if not out.is_empty(): root.get_texture().get_image().save_png(out+"/quality-%d.png"%q)
 g.quality=1
 g.apply_graphics()
 var chapters:=clampi(int(OS.get_environment("VELUMI_TEST_CHAPTERS")) if OS.has_environment("VELUMI_TEST_CHAPTERS") else 10,1,10)
 for ch in range(1,chapters+1):
  if ch!=1: g.enter_region(ch,false,false,1)
  g.mode="game"
  g.player=g.world.at(g.world.path(19.)+.2,19.)
  g.hero.position=g.player
  g.hero.reset_physics_interpolation()
  g.ground=true
  g.yaw=.18
  g.pitch=.26
  g.update_camera(0.,true)
  g.hud.stick=Vector2(.16,-.7)
  # Run several actual ticks with camera drag, animated plants and footfalls.
  await physics_frame
  for i in 8:
   g.look(Vector2(.5,0.))
   g.step(1./60.)
  for i in 2: await RenderingServer.frame_post_draw
  check(g.hero.global_position.is_finite(),"hero chapter "+str(ch))
  check(g.camera.global_position.is_finite(),"camera chapter "+str(ch))
  check(g.view.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)>0,"render chapter "+str(ch))
  if not out.is_empty(): root.get_texture().get_image().save_png(out+"/chapter-%02d.png"%ch)
  print("RENDER WALK ",ch," ",g.title," ",g.view.size," msaa=",g.view.msaa_3d)
 g.hud.stick=Vector2.ZERO
 g.action("pause")
 check(g.view.render_target_update_mode==SubViewport.UPDATE_ONCE,"pause freezes scene")
 g.action("resume")
 check(g.view.render_target_update_mode==SubViewport.UPDATE_ALWAYS,"resume updates scene")
 print("RENDER WALK: ",failures," failures")
 g.snd.shutdown()
 quit(1 if failures else 0)
