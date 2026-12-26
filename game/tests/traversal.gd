extends SceneTree
# Exercise real terrain, meshes, interaction priorities and physics ticks.
var g
var failures:=0
const STEP=1./60.
func _initialize(): call_deferred("run")
func check(v:bool,msg:String)->void:
 print("OK " if v else "FAIL ",msg)
 if not v: failures+=1
func place(p:Vector3)->void:
 g.player=p
 g.hero.position=p
 g.hero.reset_physics_interpolation()
 g.ground=true
 g.glide=false
 g.glider.visible=false
 g.velocity=Vector3.ZERO
 g.v_y=0.
 g.dive_time=0.
 g.yaw=0.
 g.stamina=100.
 g.lock=0.
 g.attack_time=0.
 g.world.exploration.reset()
func walk(d:Vector2,n:=1)->void:
 for i in n:
  g.move_axis(d,STEP)
func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 g.testing=true
 g.mode="game"
 await physics_frame
 await physics_frame
 var w=g.world
 var ex=w.exploration
 var tr=ex.traversal
 check(tr.items.size()==4,"First sector has four new interactions")
 for item in tr.items:
  var p:Vector3=item.node.position
  print(item.kind," ",p)
  check(w.path(-p.z)-p.x>2. and not ex.reserved(p,1.),"Placement off story route")
  place(w.at(p.x,-p.z-.83))
  match item.kind:
   "log":
    walk(Vector2.UP,11)
    check(not tr.vault.is_empty() and not g.ground,"Automatic vault starts")
    walk(Vector2.ZERO,33)
    check(g.ground and g.player.z<p.z-.44,"Vault reaches far side")
   "branch":
    walk(Vector2.UP,15)
    check(tr.crouched and g.hero.get_meta("anim").current_animation=="Sneak","Branch crouch animation")
    g.action("jump")
    check(g.ground,"Cannot jump through overhead branch")
    walk(Vector2.UP,72)
    check(not tr.crouched and g.player.z<p.z-.6,"Stands after branch")
   "stone","crate":
    walk(Vector2.UP,44)
    check(item.node.position.z<p.z-.16 and g.player.z>item.node.position.z+.42,"Push "+item.kind+" while remaining separated")
    if item.kind=="crate":
     g.action("attack")
     walk(Vector2.ZERO,5)
     check(item.hp==1 and item.fall>0.,"First hit launches crate")
     g.attack_time=0.
     g.lock=0.
     g.action("attack")
     check(not item.node.visible and tr.splinters.size()==8,"Second hit breaks crate")
     walk(Vector2.ZERO,120)
     check(tr.splinters.is_empty(),"Debris cleaned")
 var crossed:=false
 for rock in w.blockers:
  var h:float=rock.w-w.floor_y(rock.x,-rock.y)
  if h<.23 or h>.56 or absf(rock.x)>7.1 or rock.y< -112. or rock.y>0.: continue
  place(w.at(rock.x,-rock.y-rock.z-.32))
  walk(Vector2.UP)
  if tr.vault.is_empty(): continue
  walk(Vector2.ZERO,33)
  crossed=g.ground and g.player.z<rock.y-rock.z
  if crossed: break
 check(crossed,"Low existing rock can be vaulted")
 var plant=w.surface_life.foliage[0].node
 place(plant.position)
 g.action("attack")
 check(not plant.visible,"Attack cuts registered plant")
 var house:Dictionary=tr.door.site
 place(ex.point(house,Vector3(0,0,1.79)))
 g.action("interact")
 walk(Vector2.ZERO,20)
 check(tr.door.open and tr.door.node.rotation.y>1.5,"Action opens door")
 g.action("interact")
 walk(Vector2.ZERO,40)
 check(not tr.door.open and absf(tr.door.node.rotation.y)<.01,"Action closes door")
 place(ex.point(house,Vector3(-.93,.02,-.16)))
 g.action("interact")
 walk(Vector2.ZERO,30)
 check(tr.drawer.open and tr.drawer.node.position.z>-.51,"Drawer slides open")
 g.action("interact")
 walk(Vector2.ZERO,30)
 check(not tr.drawer.open and tr.drawer.node.position.z<-.72,"Drawer slides closed")
 var c:Dictionary=ex.climbs.filter(func(k):return k.kind=="rock")[0]
 var entry:Vector3=c.anchor+c.front*.40
 place(w.at(entry.x,-entry.z))
 g.yaw=atan2(c.front.x,c.front.z)
 g.action("jump")
 walk(Vector2.UP,25)
 check(ex.phase=="hang","Apex grabs rock edge")
 walk(Vector2.ZERO,30)
 check(ex.phase=="hang" and absf(c.top.y-g.player.y-.82)<.05,"Neutral stick keeps hanging")
 walk(Vector2.UP,110)
 check(g.ground and g.player.y>=c.top.y-.04,"Mantle onto rock summit")
 var skidded:=false
 for i in range(8,108):
  var p:Vector3=w.at(-6.,i)
  if ex.reserved(p,1.): continue
  place(p)
  walk(Vector2.ZERO,1)
  if tr.sliding and tr.slip.length_squared()>.0001:
   skidded=true
   break
 check(skidded,"Steep terrain induces downhill slip")
 g.enter_region(2,false,true,1)
 g.mode="game"
 await physics_frame
 await physics_frame
 w=g.world
 tr=w.exploration.traversal
 place(Vector3(w.path(25.),-.25,-25.))
 walk(Vector2.ZERO,4)
 check(tr.swimming and g.hero.get_meta("anim").current_animation=="Swim","Enter swimmable lagoon")
 g.action("interact")
 walk(Vector2.UP,1)
 check(g.player.y<-.25 and g.player.y>-.45,"Immersion is gradual")
 walk(Vector2.UP,15)
 check(tr.diving and g.player.y<-.50 and g.player.z< -25.,"Free dive and move")
 g.action("interact")
 walk(Vector2.ZERO,14)
 check(not tr.diving and g.player.y>-.31,"Surface on demand")
 g.action("interact")
 walk(Vector2.ZERO,180)
 check(not tr.diving and g.player.y>-.31,"Surface after timeout")
 g.snd.shutdown()
 print("TRAVERSAL QA ",failures," failures")
 quit(0 if failures==0 else 1)
