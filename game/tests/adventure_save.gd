extends SceneTree
# Real, isolated save I/O. No user slots may be touched.
var g
var failures:=0
func _initialize():
 var d=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not d.ends_with("/qa-velumi") or not ProjectSettings.globalize_path("user://").simplify_path().begins_with(d+"/") or "--test" in OS.get_cmdline_user_args():
  printerr("Use a scratch XDG_DATA_HOME ending in /qa-velumi and no --test")
  quit(2)
  return
 call_deferred("run")
func check(v:bool,msg:String):
 if not v:
  printerr("FAIL: ",msg)
  failures+=1
 else: print("OK: ",msg)
func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 g.action("slot1")
 g.enter_region(1,false)
 var a=g.adventure
 await physics_frame
 await physics_frame
 g.player=a.trader.position+Vector3.LEFT*.62
 g.action("interact")
 check(g.mode=="trade","merchant reachable via action")
 g.action("buy0")
 check(a.coins==0 and a.ranks[0]==0,"no purchase on credit")
 a.coins=40
 for i in 3: g.action("buy"+str(i))
 check(a.ranks==[1,1,1] and a.coins==4 and a.sprint_cost()<10.,"three equipped items")
 g.action("resume")
 a.event(g,"berry",6.)
 a.event(g,"berry",20.)
 check(a.coins==29,"contract reward only once")
 g.world.climate.set_time(213.)
 g.player=a.cave+Vector3.LEFT*2.35
 g.hero.position=g.player
 g.yaw=-PI*.5
 for i in 40: g.move_axis(Vector2.UP,1./60.)
 print("gate ",a.gate.position," player ",g.player)
 check(g.player.x<a.cave.x-1.6,"seal is solid")
 g.action("interact")
 check(g.mode=="seal","cave interaction")
 g.action("rune"+str((a.key(0)+1)%3))
 check(a.cursor==0 and a.gate.visible,"wrong key resets")
 for i in 3: g.action("rune"+str(a.key(i)))
 check(g.mode=="game" and not a.gate.visible and a.gate.collision_layer==0,"runes unlock real doorway")
 await physics_frame
 for i in 54: g.move_axis(Vector2.UP,1./60.)
 check(g.player.x>a.cave.x-.72 and g.player.x<a.cave.x+1.25,"walk into cave")
 g.action("interact")
 check(a.coins==49 and not a.treasure.visible,"relic worth 20")
 g.action("interact")
 check(a.coins==49,"no repeat reward")
 g.select_slot(2)
 check(a.coins==0 and a.ranks==[0,0,0] and a.gate.visible and a.treasure.visible,"second save isolated")
 g.select_slot(1)
 check(a.coins==49 and a.ranks==[1,1,1] and not a.gate.visible and not a.treasure.visible,"first save restored")
 check(absf(g.world.climate.time-213.)<.1,"time restored")
 g.enter_region(1,false,true,2)
 check(a.gate.visible and a.treasure.visible and a.coins==49 and a.ranks==[1,1,1] and absf(g.world.climate.time-213.)<.1,"sector change keeps gear, currency and sky")
 for chapter in range(1,11):
  g.enter_region(chapter,false,true,3)
  await physics_frame
  await physics_frame
  var start:Vector3=a.cave+Vector3.LEFT*2.35
  var dest:Vector3=a.cave+Vector3.RIGHT*.48
  var shut=g.world.sweep(start,dest,.19)
  a.opened[a.lock_id]=true
  a.refresh()
  await physics_frame
  var free=g.world.sweep(start,dest,.19)
  print("ch ", chapter," solid ",shut," open ",free)
  check(shut.x<a.cave.x-1.5 and free.x>=dest.x-.1,"sealed / open floor in chapter "+str(chapter))
 # Simulate the original format-2 layout, with no RPG fields yet.
 var old=ConfigFile.new()
 old.set_value("game","format",2)
 old.set_value("game","exploration_v",1)
 old.set_value("game","chapter",g.chapter)
 old.set_value("game","sector",g.sector)
 old.set_value("game","xp",727)
 for point in [a.cave,a.trader.position]:
  old.set_value("game","checkpoint",point)
  old.save(g.save_name(3))
  g.select_slot(3)
  check(g.xp==727 and g.player.distance_to(point)>.49 and a.coins==0,"0.5.4 checkpoint moved away from new obstacle")
 g.snd.shutdown()
 print("ADVENTURE QA: ",failures," failures")
 quit(1 if failures else 0)
