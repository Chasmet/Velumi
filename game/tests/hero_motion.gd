extends SceneTree
# Hero-only regression. Tests logic, the real imported skeleton, and input
# priority in the existing game scene. Rendering snapshots are optional.
var g
var failures:=0
var hero_controller
var out:=OS.get_environment("VELUMI_CAPTURE")
func _initialize(): call_deferred("run")
func check(ok:bool,what:String):
 if not ok:
  failures+=1
  printerr("FAIL: ",what)
 else: print("OK: ",what)
func ticks(n:int,axis:=Vector2.ZERO):
 for i in n:
  g.move_axis(axis,1./60.)
func capture(name:String):
 if out.is_empty() or DisplayServer.get_name()=="headless": return
 g.hero.position=g.player
 g.yaw=PI
 g.pitch=.075
 g.camera.position=g.player+Vector3(0,.70,-1.80)
 g.camera.look_at(g.player+Vector3.UP*.43)
 g.camera.reset_physics_interpolation()
 g.hero.reset_physics_interpolation()
 for i in 3: await RenderingServer.frame_post_draw
 root.get_texture().get_image().save_png(out+"/"+name+".png")
func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 g.action("slot1")
 var m=g.hero_motion
 hero_controller=m
 for e in g.enemies: e.hp=0; e.obj.visible=false
 await physics_frame
 await physics_frame
 var rig:Skeleton3D=m.get_skeleton()
 check(m.bones.size()==15 and not m.bones.values().has(-1),"All fifteen acting bones exist in original Veloluni rig")
 check(rig.get_bone_count()==23,"Original skeleton preserved")
 m.rng.seed=1234
 m.reset()
 g.hero.get_meta("anim").advance(0.)
 var seen:Dictionary={}
 var last:=""
 var prev_serial:int=m.serial
 var elapsed:=0.
 for i in 90*60:
  g.move_axis(Vector2.ZERO,1./60.)
  elapsed+=1./60.
  if m.gesture!="" and m.serial!=prev_serial:
   prev_serial=m.serial
   check(last!=m.gesture,"No immediate repeated idle gesture")
   seen[m.gesture]=true
   last=m.gesture
 check(seen.size()>=8,"At least eight distinct gestures in 90 seconds "+str(seen.keys()))
 check(seen.has("sit"),"Long idle uses original rest clip")
 check(g.player.distance_to(g.checkpoint)<.07 and g.ground,"Idle acting leaves world position and ground support intact")
 for name in m.GESTURES:
  m.clear_target()
  m.acting(name,.42,1.)
  check(m.target.Head.length()>.07 or m.target.Spine.length()>.07,name+" changes upper-body pose")
 # Direct input must interrupt long rest and leave the whole combat/physics
 # state unchanged. It must not be delayed to the end of the animation.
 m.begin("sit")
 g.hero.get_meta("anim").advance(0.)
 var start:Vector3=g.player
 g.move_axis(Vector2.UP,1./60.)
 check(m.gesture=="" and g.player.distance_to(start)>.001,"Joystick immediately cancels rest and moves")
 ticks(24,Vector2.UP)
 check(m.gait=="Run","Running selected from actual movement speed")
 g.sprint=true
 ticks(30,Vector2.UP)
 check(m.gait=="Sprint","Sprint gait selected")
 g.sprint=false
 ticks(36)
 check(m.gait=="Idle_Breathing","Release returns to idle")
 m.speed=0.
 m.delay=0.
 m.fatigue=.9
 g.move_axis(Vector2.ZERO,1./60.)
 check(m.gesture=="recover","Recent exertion selects recovery gesture")
 g.action("jump")
 g.move_axis(Vector2.ZERO,1./60.)
 check(not g.ground and m.gesture=="","Jump overrides idle gesture")
 for i in 100: g.move_axis(Vector2.ZERO,1./60.)
 check(g.ground,"Original gravity lands hero")
 g.player.y+=.75
 g.ground=false
 g.v_y=-.4
 g.world.play(g.hero,"Run")
 g.move_axis(Vector2.ZERO,1./60.)
 check(g.hero.get_meta("anim").current_animation=="Jump","Falling stops a running pose")
 for i in 100: g.move_axis(Vector2.ZERO,1./60.)
 var threat:Dictionary=g.enemies[0]
 threat.hp=threat.maxhp
 threat.obj.position=g.player+Vector3.RIGHT*2.
 m.delay=0.
 m.gesture=""
 m.inspect_time=0.
 g.move_axis(Vector2.ZERO,1./60.)
 check(m.gesture in ["alert","listen"],"A nearby enemy selects cautious acting")
 threat.hp=0
 g.world.play(g.hero,"Wave",false)
 m.dialogue(.016,g.player+Vector3.LEFT)
 check(m.in_dialogue and m.target.Head.length()>.1,"Dialogue adds a directed head gesture")

 m.begin("stretch")
 g.attack_time=0.
 g.lock=0.
 g.action("attack")
 g.move_axis(Vector2.ZERO,1./60.)
 check(m.gesture=="" and g.attack_time>0.,"Combat cancels idle and keeps attack timer")
 g.lock=0.
 g.attack_time=0.
 g.enter_region(6,false,true,1)
 m=g.hero_motion
 for e in g.enemies: e.hp=0; e.obj.visible=false
 m.delay=0.
 m.rng.seed=100
 for i in 16:
  m.previous=""
  m.gesture=""
  m.delay=0.
  g.move_axis(Vector2.ZERO,1./60.)
  if m.gesture=="cold": break
 check(m.gesture=="cold","Snowy region permits warming hands")
 g.enter_region(1,false,true,1)
 m=g.hero_motion
 await physics_frame
 await physics_frame
 for e in g.enemies: e.hp=0; e.obj.visible=false
 g.player=g.world.at(g.world.path(4.5),4.5)
 g.hero.position=g.player
 g.hero.rotation.y=PI
 g.lock=0.
 g.attack_time=0.
 g.ground=true
 for name in m.GESTURES+["recover","cold"]:
  m.reset()
  m.begin(name)
  m.progress=m.DURATION[name]*.42
  for i in 8: g.move_axis(Vector2.ZERO,1./60.)
  g.hero.get_meta("anim").advance(0.)
  await process_frame
  await capture(name)
 check(m.sample_count>0,"Real SkeletonModifier invoked")
 var fresh:Skeleton3D=m.get_skeleton()
 for id in fresh.get_bone_count():
  var bone:=fresh.get_bone_global_pose(id)
  check(bone.origin.is_finite() and bone.basis.is_finite(),"Finite bone "+fresh.get_bone_name(id))
 g.snd.shutdown()
 print("HERO MOTION QA: ",failures," failures")
 quit(1 if failures else 0)
