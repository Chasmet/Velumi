extends SceneTree
var g
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func run():
 await process_frame
 g.set_physics_process(false)
 g.testing=true
 g.action("slot1")
 for setup in [["Intro",0.,0.,0.,0,0],["Hameau",.8,13.2,-.33,1,0],["Cascade",-1.45,32.,1.43,1,1],["Vol",.18,56.,0.,1,2],["Bramor",-.23,129.48,0.,2,3],["Sanctuaire",.59,141.9,-.08,3,3]]:
  if setup[0]=="Bramor": g.enter_region(1,false,true,8)
  var x=setup[1]
  var t=setup[2]
  var flying=setup[0]=="Vol"
  g.stage=setup[4]
  g.count=setup[5]
  g.player=g.world.at(x,t)
  if flying: g.player.y=5.1
  g.hero.position=g.player
  g.yaw=setup[3]
  g.hero.rotation.y=PI+g.yaw
  g.glide=flying
  g.ground=not flying
  g.glider.visible=flying
  g.pitch=.4 if flying else .227
  g.world.play(g.hero,"Carry" if flying else "Idle_Breathing")
  for i in g.seeds.size(): g.seeds[i].node.visible=i>=g.count
  g.enemies.back().obj.visible=g.stage<3
  g.step(.001)
  g.update_camera(0.,true)
  g.timer=0.
  g.ui()
  for i in 2: await RenderingServer.frame_post_draw
  root.get_texture().get_image().save_png("/tmp/vel-"+setup[0]+".png")
  print("VIEW ",setup[0]," TRIS ",g.view.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)," DRAWS ",g.view.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
 g.snd.shutdown()
 for i in 3: await process_frame
 quit()
