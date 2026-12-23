extends SceneTree
var g
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func touch(i,p,is_down):
 var ev=InputEventScreenTouch.new()
 ev.position=p
 ev.pressed=is_down
 ev.index=i
 root.push_input(ev,true)
func press_at(p):
 touch(4,p,true)
 touch(4,p,false)
func run():
 await RenderingServer.frame_post_draw
 await RenderingServer.frame_post_draw
 var h=g.hud
 var stick=h._origin+(h._joy+Vector2.UP*80.)*h._zoom
 var jump=h._origin+h._buttons.jump[0]*h._zoom
 touch(1,stick,true)
 touch(2,jump,true)
 assert(h.stick.y<-.8 and not g.ground)
 await physics_frame
 touch(2,jump,false)
 press_at(jump)
 assert(g.glide)
 touch(1,stick,false)
 assert(h.stick==Vector2.ZERO)
 print("MULTITOUCH & GLIDE OK")
 for key in ["map","bag","pause"]:
  press_at(h._origin+h._buttons[key][0]*h._zoom)
  await RenderingServer.frame_post_draw
  assert(g.mode==key)
  press_at(h._origin+h._buttons.resume.get_center()*h._zoom)
  await RenderingServer.frame_post_draw
  assert(g.mode=="game")
 print("MENU TOUCH OK")
 g.snd.shutdown()
 for i in 2: await process_frame
 quit()
