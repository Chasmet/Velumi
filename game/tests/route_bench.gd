extends SceneTree
# Deterministic runtime CPU benchmark: includes world contacts, HUD state and casting.
# Not a GPU benchmark. Keep user data isolated via XDG_DATA_HOME and --test.
var g
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func run():
 await process_frame
 g.set_physics_process(false)
 g.action("slot1")
 g.snd.toggle(false)
 var times:=PackedInt64Array()
 var wall:=0
 var total_steps:=0
 var sum:=0
 for ch in [1,2,6]:
  g.testing=true
  if ch!=1: g.enter_region(ch,false,false,1)
  g.testing=false
  g.snd.toggle(false)
  await physics_frame
  await physics_frame
  for i in 145:
   var p:Vector3=g.world.at(g.world.path(i*.09),i*.09)
   g.world.footfall(p,Vector3.FORWARD,i%2==0,false)
  g.mode="game"
  g.stage=1
  g.count=0
  g.ground=true
  var start:=Time.get_ticks_usec()
  var local:=PackedInt64Array()
  for i in 1860:
   # Reposition on a predetermined route to sample the same assets in both runs.
   var t:=2.+float(i)*.068
   g.player=g.world.at(g.world.path(t)+.25*sin(t*.4),t)
   g.hud.stick=Vector2(.16*sin(t),-.86)
   g.hp=100
   g.invul=2.
   g.yaw=.20*cos(t*.27)
   var before:=Time.get_ticks_usec()
   g.step(1./60.)
   var cost:=Time.get_ticks_usec()-before
   if i>=60:
    times.push_back(cost)
    local.push_back(cost)
    sum+=cost
    total_steps+=1
  var duration:=Time.get_ticks_usec()-start
  wall+=duration
  local.sort()
  print("ROUTE ch=",ch," p50_us=",local[900]," p95_us=",local[1710]," p99_us=",local[1782]," wall_us=",duration," mode=",g.mode)
 times.sort()
 print("RESULT steps=",total_steps," mean_us=",float(sum)/total_steps," p50_us=",times[2700]," p95_us=",times[5130]," p99_us=",times[5346]," wall_us=",wall)
 g.snd.shutdown()
 g.free()
 quit()
