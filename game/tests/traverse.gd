extends SceneTree
var g
var closing=false
var tick=0
var passed=0
var stage=-1
var glide_started=0
var spoken=false
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.testing=true
func _physics_process(dt):
 if closing: return false
 if not g.hero: return false
 tick+=1
 if tick==1:
  print("START ",g.player)
  g.action("slot1")
  for m in ["map","bag","pause"]:
   g.action(m)
   assert(g.mode==m)
   g.action("resume")
  g.action("sprint")
 if g.mode=="dialogue":
  g.action("continue")
  return false
 if g.mode=="victory":
  print("WIN at ",tick," frames / ",g.count," seeds / hp ",g.hp," xp ",g.xp," glider ",glide_started)
  assert(g.count==3 and g.enemies[3].hp==0 and glide_started>0)
  g.action("next")
  assert(g.stage==0 and g.count==0 and g.hp==100 and g.mode=="game")
  print("NEXT OK")
  closing=true
  g.snd.shutdown()
  finish()
  return false
 if g.mode=="dead" or tick>7200:
  print("FAIL ",g.player," stage=",g.stage," count=",g.count," hp=",g.hp)
  quit(2)
  return false
 var t=-g.player.z
 var p=g.goal()
 var dist=g.horizontal(p,g.player)
 if tick%300==0 or g.stage!=stage:
  stage=g.stage
  print(tick," ",g.stage," ",g.count," pos ",g.player," goal ",p," hp ",g.hp)
 if dist<1.6 and g.stage!=2:
  g.hud.stick=Vector2.ZERO
  g.action("interact")
  return false
 if g.stage==1 and g.count==1 and t<31.6: p=g.world.at(g.world.path(minf(32.,t+2.)),minf(32.,t+2.))
 elif g.stage==1 and g.count==2 and g.player.x< -1.6: p=g.world.at(-1.,32.)
 elif g.stage==1 and g.count==2 and t<46.5: p=g.world.at(g.world.path(t+2.),t+2.)
 elif g.stage==2 and t<64: p=g.world.at(g.world.path(t+3.),t+3.)
 if g.stage==2 and t>51.4 and glide_started==0:
  g.action("jump")
  glide_started=tick
 if tick==glide_started+13 and glide_started>0:
  g.action("jump")
  print("GLIDE ",g.glide)
  assert(g.glide)
 var hold=false
 for e in g.enemies:
  if e.hp==0 or g.horizontal(g.player,e.obj.position)>(1.88 if e.boss else 1.31): continue
  g.action("attack")
  hold=true
 var v=(p-g.player).rotated(Vector3.UP,-g.yaw)
 g.hud.stick=Vector2.ZERO if hold else Vector2(v.x,v.z).normalized()
 return false
func finish():
 for i in 14:
  OS.delay_msec(17)
  await process_frame
 quit(0)
