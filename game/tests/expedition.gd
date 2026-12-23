extends SceneTree
var g
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func shot(label):
 g.ui()
 for frame in 3: await RenderingServer.frame_post_draw
 root.get_texture().get_image().save_png("/tmp/v3-"+label+".png")
func run():
 await process_frame
 g.set_physics_process(false)
 g.action("slot1")
 g.step(.02)
 await shot("01")
 g.enter_region(1,false,true,3)
 g.player=g.world.at(g.sage.position.x-.64,4.88)
 g.step(.016)
 g.update_camera(0.,true)
 g.action("interact")
 g.action("continue")
 g.action("continue")
 await shot("02")
 g.action("choose_a")
 g.points=3
 g.action("bag")
 g.action("skills")
 await shot("03")
 g.action("resume")
 g.action("map")
 await shot("04")
 for ch in [1,2,3,7,8,10]:
  var sector=4 if ch==1 else (8 if ch==10 else (6 if ch==3 else 2))
  g.enter_region(ch,false,true,sector)
  g.stage=2 if g.has_boss() else 1
  g.count=3 if g.stage==2 else 1
  var t=129.5 if g.stage==2 else 40.
  g.player=g.world.at(g.world.path(t),t)
  g.set_guide()
  g.point_at_goal()
  g.step(.05)
  g.timer=0.
  g.update_camera(0.,true)
  await shot("r%02d"%ch)
 g.snd.shutdown()
 for frame in 3: await process_frame
 quit()
