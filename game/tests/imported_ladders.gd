extends SceneTree
# Regression: locate the original E027 tower in chapter 2, the user's actual
# video, and test the original model rather than only the procedural cabin.
var g
var failures:=0
func _initialize(): call_deferred("run")
func check(v:bool,msg:String):
 if not v:
  failures+=1
  printerr("FAIL: ",msg)
 else: print("OK: ",msg)
func place(p:Vector3):
 g.player=p
 g.hero.position=p
 g.velocity=Vector3.ZERO
 g.ground=true
 g.glide=false
 g.glider.visible=false
 g.v_y=0.
 g.lock=0.
 g.stamina=100.
 g.world.exploration.reset()
 g.hero.reset_physics_interpolation()
func touch(id:int,p:Vector2,down:bool):
 var ev:=InputEventScreenTouch.new()
 ev.position=p
 ev.index=id
 ev.pressed=down
 root.push_input(ev,true)
func button(id:String):
 var h=g.hud
 var p:Vector2=h._origin+h._buttons[id][0]*h._zoom
 touch(4,p,true)
 touch(4,p,false)
func tick():
 g.move_axis(g.controls(),1./60.)
func pose(c:Dictionary):
 var p:Vector3=g.world.exploration.rail_point(c,c.bottom)+c.front*.52+c.tangent*.12
 p.y=maxf(g.world.floor_y(p.x,-p.z),-.25 if g.chapter==2 else -INF)
 place(p)
 g.yaw=atan2(c.front.x,c.front.z)
 g.update_camera(0.,true)
 g.ui()
func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 g.testing=true
 g.enter_region(2,false,true,1)
 g.mode="game"
 await physics_frame
 await physics_frame
 var ex=g.world.exploration
 var towers=ex.climbs.filter(func(c):return c.get("source","")=="E027")
 print("CHAPTER 2 SECTOR 1: ",towers.size()," original towers")
 check(towers.size()>0,"Watery chapter tower model linked to climbing")
 if towers.is_empty():
  quit(1)
  return
 for c in towers:
  pose(c)
  check(not ex.candidate(g.player,Vector3.ZERO,true).is_empty(),"Visible ladder offers interaction at approach")
  # Test ordinary forward movement from the accessible approach, no position
  # edits after initial placement.
  for i in 320:
   if ex.active.is_empty() and g.player.y>=c.top.y-.04: break
   g.move_axis(Vector2(0,-1),1./60.)
  check(g.player.y>=c.top.y-.06 and g.ground and ex.active.is_empty(),"Forward joystick climbs sloped original ladder to deck")
  var deck:float=g.world.walk_height(g.player,g.player.y)
  check(absf(deck-c.top.y)<.045,"Tower deck supports character at exact mesh plank height")
  for i in 20: g.move_axis(Vector2.ZERO,1./60.)
  check(g.ground and absf(g.player.y-c.top.y)<.055,"No fall through tower deck")
  # At the rail top explicit action must descend fully, including diagonal
  # horizontal displacement as the slope is followed.
  ex.cooldown=0.
  var descent=ex.candidate(g.player,Vector3.ZERO,true)
  check(not descent.is_empty() and descent.top,"Summit has descent affordance")
  if not descent.is_empty():
   g.action("interact")
   for i in 320:
    if ex.active.is_empty(): break
    g.move_axis(Vector2.ZERO,1./60.)
   check(ex.active.is_empty() and g.player.y<c.top.y-2.0,"One-touch descent reaches foot")
 # Touch events from the exact game control, not a direct state mutation.
 if DisplayServer.get_name()!="headless":
  var c:Dictionary=towers[0]
  pose(c)
  for i in 3: await RenderingServer.frame_post_draw
  check(g.hud._state.get("interact_label")=="Grimper","Context button is Grimper")
  var out:=OS.get_environment("VELUMI_CAPTURE")
  if not out.is_empty(): root.get_texture().get_image().save_png(out+"/01-approach.png")
  button("interact")
  check(not ex.active.is_empty() and ex.automatic_axis>0.,"Tap Grimper starts climbing without joystick")
  for i in 90: tick()
  g.update_camera(0.,true)
  g.ui()
  for i in 3: await RenderingServer.frame_post_draw
  if not out.is_empty(): root.get_texture().get_image().save_png(out+"/02-climb.png")
  check(g.player.y>c.bottom+.7,"Touch-driven automatic climb moves upward")
  for i in 300:
   if ex.active.is_empty(): break
   tick()
  check(g.ground and absf(g.player.y-c.top.y)<.06,"Touch-driven ascent lands on original tower platform")
  g.update_camera(0.,true)
  g.ui()
  for i in 3: await RenderingServer.frame_post_draw
  if not out.is_empty(): root.get_texture().get_image().save_png(out+"/03-top.png")
  # Direct tactile forward input and release while climbing.
  pose(c)
  var h=g.hud
  var joystick:Vector2=h._origin+(h._joy+Vector2.UP*h._jr*.70)*h._zoom
  touch(1,joystick,true)
  for i in 90: tick()
  check(not ex.active.is_empty() and g.player.y>c.bottom+.6,"Touch joystick climbs the tower")
  touch(1,joystick,false)
  var y:float=g.player.y
  for i in 20: tick()
  check(absf(g.player.y-y)<.04,"Joystick release holds ladder")
  button("jump")
  check(ex.active.is_empty() and not g.ground,"Touch Jump releases ladder")
 g.snd.shutdown()
 print("IMPORTED LADDER QA: ",failures," failures")
 quit(0 if failures==0 else 1)
