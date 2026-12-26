extends SceneTree
# godot --headless --path game --fixed-fps 60 -s res://tests/combat.gd -- --test
# Fight in an existing arena using game actions, the hero capsule and real rigs.
var g
var failures:=0
const DT:=1./60.
func _initialize():
 call_deferred("run")

func check(v:bool,msg:String):
 if not v:
  failures+=1
  printerr("FAIL: ",msg)
 else: print("OK: ",msg)

func place(e:Dictionary,x:float,z:float,role:=0):
 e.home=g.world.at(x,z)
 e.obj.position=e.home
 e.obj.visible=true
 e.hp=e.maxhp
 e.time=0.
 e.role=role
 e.pattern=role
 e.stun=0.
 e.wind=0.
 e.dash=0.

func prepare():
 g.stage=1
 g.mode="game"
 g.invul=0.
 g.hp=100
 g.player=g.world.at(0.,130.)
 g.hero.position=g.player
 g.ground=true
 g.stamina=100.
 g.hud.stick=Vector2.ZERO
 g.yaw=0.
 g.velocity=Vector3.ZERO
 g.lock=0.
 g.attack_time=0.
 g.combo=0
 g.combat.reset()
 for e in g.enemies:
  e.hp=0
  e.obj.visible=false

func finger(id:int,p:Vector2,down:bool):
 var ev:=InputEventScreenTouch.new()
 ev.position=p
 ev.pressed=down
 ev.index=id
 root.push_input(ev,true)

func tap(key:String):
 var h=g.hud
 var p:Vector2=h._origin+h._buttons[key][0]*h._zoom
 finger(4,p,true)
 finger(4,p,false)

func capture(name:String):
 for i in 3: await RenderingServer.frame_post_draw
 var out:=OS.get_environment("VELUMI_CAPTURE")
 if not out.is_empty(): root.get_texture().get_image().save_png(out+"/"+name+".png")

func tactile(e:Dictionary):
 prepare()
 place(e,0.,131.)
 g.update_camera(0.,true)
 g.hero.reset_physics_interpolation()
 for i in 35: g.step(DT)
 await capture("01-windup")
 var h=g.hud
 check(h._buttons.has("defend"),"Defend control is present during combat")
 if not h._buttons.has("defend"): return
 tap("defend")
 check(g.combat.parry>0.,"Neutral defense touch enters guard")
 for i in 12: g.step(DT)
 await capture("02-counter")
 check(g.hp==100 and g.combat.counter>0. and h._state.get("counter",false),"Touch parry opens visible counter window")
 tap("attack")
 check(e.maxhp-e.hp>=63,"Attack touch consumes riposte")
 for i in 48: g.step(DT)
 var stick:Vector2=h._origin+(h._joy+Vector2.RIGHT*h._jr*.72)*h._zoom
 finger(2,stick,true)
 tap("defend")
 check(g.combat.dodging() and g.combat.direction.x>.90,"Multitouch stick and defense initiate lateral dodge")
 finger(2,stick,false)

func run():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 g.testing=true
 await physics_frame
 await physics_frame
 var c=g.combat
 var e:Dictionary=g.enemies.front()
 if DisplayServer.get_name()!="headless": await tactile(e)
 prepare()
 place(e,0.,131.)
 g.step(DT)
 check(e.wind>0. and e.ring.visible,"Nearby opponent advertises attack before impact")
 for i in 34: g.step(DT)
 g.action("defend")
 check(c.parry>0. and g.hero.get_meta("anim").current_animation=="Guard","Neutral defense engages guard")
 for i in 12: g.step(DT)
 check(g.hp==100 and c.counter>0. and e.stun>.5,"Timed parry blocks enemy attack and stuns")
 g.action("attack")
 check(e.maxhp-e.hp>=63 and c.counter==0.,"Riposte increases damage only once")
 prepare()
 place(e,0.,134.,1)
 g.step(DT)
 for i in 42: g.step(DT)
 g.action("defend")
 for i in 14: g.step(DT)
 check(c.counter>0. and not c.reflected.is_empty(),"Guard captures incoming projectile")
 g.action("attack")
 check(e.hp<e.maxhp and c.reflected.is_empty(),"Return a shot to its caster outside melee range")
 prepare()
 g.hud.stick=Vector2.RIGHT
 g.action("defend")
 var before:float=g.stamina
 g.action("defend")
 check(c.dodging() and g.stamina==before and g.invul>0.,"Stick and defense start a timed dodge, no repeated cost")
 g.hud.stick=Vector2.ZERO
 for i in 24: g.step(DT)
 check(g.player.x>1.1 and g.player.x<1.7 and not c.dodging(),"Dodge covers controlled distance along stick after release")
 g.respawn()
 check(c.cooldown==0. and c.counter==0. and not c.dodging(),"Respawn clears temporary combat state")
 prepare()
 g.stamina=6.
 g.action("defend")
 check(c.parry==0. and g.stamina==6.,"Insufficient stamina cannot create a free guard")
 prepare()
 g.action("defend")
 for i in 27: g.step(DT)
 place(e,0.,130.9)
 check(g.hurt(15,e) and g.hp==85,"Late impact lands after parry window")
 prepare()
 place(e,0.,130.9)
 g.adventure.ranks=[2,2,0]
 check(g.hurt(15,e) and g.hp==87,"Cuirass subtracts its rank from damage")
 g.lock=0.
 g.action("attack")
 check(e.maxhp-e.hp==37,"Gauntlets add damage to a normal strike")
 g.adventure.ranks=[0,0,0]
 prepare()
 place(e,0.,137.5)
 var ally:Dictionary=g.enemies[1]
 place(ally,0.,139.)
 check(not c.sense(e,7.5,DT),"Silent player outside normal vision remains hidden")
 g.action("attack")
 check(c.sense(e,7.5,DT) and ally.alert>0.,"Swing draws a distant guard and alerts its squad")
 prepare()
 place(e,0.,134.)
 g.world.block(g.world.at(0.,132.),.53,2.)
 await physics_frame
 await physics_frame
 check(not c.sight(g.player,e.obj.position) and not g.hurt(21,e),"Rigid scenery blocks sight and direct damage")
 g.action("attack")
 var widest:=0.
 for i in 245:
  g.step(DT)
  widest=maxf(widest,absf(e.obj.position.x))
 check(widest>.70 and g.horizontal(e.obj.position,g.player)<1.25,"Guard remembers noise and navigates around the obstacle")
 prepare()
 g.player=g.world.at(0.,131.)
 g.hud.stick=Vector2.UP
 g.action("defend")
 for i in 14: g.step(DT)
 check(g.player.z> -131.31,"Dodge stays on the near side of a rigid obstacle")
 g.enter_region(10,false,true,8)
 await physics_frame
 await physics_frame
 prepare()
 g.stage=2
 var boss:Dictionary=g.enemies.back()
 place(boss,0.,132.)
 check(c.pattern(boss)==c.AREA,"First guardian form uses radial attacks")
 boss.hp=floori(boss.maxhp*.4)
 c.enrage(boss)
 check(boss.rage,"Guardian below half health becomes enraged")
 boss.hp=1
 g.action("attack")
 check(g.phase==2 and c.pattern(boss)==c.RUSH and not boss.rage,"Second form resets health state and learns rush")
 c.begin(boss)
 check(boss.line.visible and boss.ring.visible,"Rush has a visible lane and warning circle")
 g.lock=0.
 g.attack_time=0.
 g.player=boss.obj.position+Vector3.BACK*2.
 boss.hp=1
 g.action("attack")
 check(g.phase==3 and c.pattern(boss)==c.VOLLEY and not boss.line.visible,"Last form switches to targeted projectiles, no stale warning")
 g.snd.shutdown()
 print("COMBAT QA: ",failures," failures")
 quit(0 if failures==0 else 1)
