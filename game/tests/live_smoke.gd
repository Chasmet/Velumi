extends SceneTree
# Exercise real runtime systems on the imported hero, not just the headless campaign.
var g
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func run():
 await process_frame
 g.action("slot1")
 g.testing=false
 g.set_physics_process(false)
 g.action("pause")
 g.action("settings")
 g.action("graphics")
 if g.quality!=2: push_error("Quality profile failed"); quit(1); return
 g.action("graphics")
 if g.quality!=0: push_error("Quality profile cycle failed"); quit(1); return
 g.action("graphics")
 g.action("back_settings")
 g.action("resume")
 g.hud.stick=Vector2(0.,-.75)
 for i in 100:
  await physics_frame
  g.step(.016)
 var sk:Skeleton3D=g.hero.find_children("*","Skeleton3D",true,false)[0]
 var ik=g.hero.get_meta("foot_ik")
 print("LIVE hero: ",g.player," IK legs: ",ik.legs," active: ",ik.plant_enabled," footprints: ",g.world.surface_life.marks.size()," quality: ",g.quality)
 if not ik.plant_enabled or ik.legs.size()!=2 or g.world.surface_life.marks.is_empty():
  push_error("Runtime interaction failed")
  quit(1)
  return
 for index in sk.get_bone_count():
  if not sk.get_bone_global_pose(index).origin.is_finite(): push_error("Non-finite bone"); quit(1); return
 print("LIVE_SMOKE_OK")
 g.snd.shutdown()
 g.free()
 quit(0)
