extends SceneTree
# Nécessite un affichage. Les boutons sont activés via de vrais événements tactiles.
var g
var failures=0
func _initialize():
 g=load("res://main.tscn").instantiate()
 g.testing=true
 root.add_child(g)
 g.testing=true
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

func check(ok,message):
 if not ok:
  failures+=1
  printerr("TOUCH FAIL ",message," in ",g.mode," available ",g.hud._buttons.keys())

func tap(id,expected):
 var h=g.hud
 if not h._buttons.has(id):
  check(false,"Bouton absent "+id)
  return
 var region=h._buttons[id]
 var pos=region.get_center() if region is Rect2 else region[0]
 press_at(h._origin+pos*h._zoom)
 await RenderingServer.frame_post_draw
 for frame in 100:
  if g.mode!="transition": break
  await RenderingServer.frame_post_draw
 check(g.mode==expected,"Après "+id+" le mode attendu est "+expected)

func run():
 await RenderingServer.frame_post_draw
 await RenderingServer.frame_post_draw
 var h=g.hud
 check(g.mode=="home","Accueil initial")
 var initial=g.difficulty
 for i in 3:
  await tap("difficulty","home")
  check(g.difficulty==(initial+i+1)%3,"Changement de difficulté")
 await tap("credits","credits")
 await tap("home","home")
 await tap("settings","settings")
 await tap("back_settings","home")
 for number in [2,3,1]:
  await tap("slot"+str(number),"game")
  check(g.slot==number and g.chapter==1,"Emplacement "+str(number))
  await tap("pause","pause")
  await tap("settings","settings")
  await tap("back_settings","pause")
  if number!=1: await tap("home","home")
  else: await tap("resume","game")
 if failures or not h._buttons.has("jump"):
  check(h._buttons.has("jump"),"Saut indisponible")
  await finish()
  return
 print("HOME, DIFFICULTY, SETTINGS, CREDITS & 3 SLOTS OK")
 var stick=h._origin+(h._joy+Vector2.UP*80.)*h._zoom
 var jump=h._origin+h._buttons.jump[0]*h._zoom
 touch(1,stick,true)
 touch(2,jump,true)
 check(h.stick.y<-.8 and not g.ground,"Déplacement et saut simultanés")
 await physics_frame
 touch(2,jump,false)
 press_at(jump)
 check(g.glide,"Ouverture du deltaplane")
 touch(1,stick,false)
 check(h.stick==Vector2.ZERO,"Relâchement du joystick")
 if failures==0: print("MULTITOUCH & GLIDE OK")
 for key in ["map","bag","pause"]:
  await tap(key,key)
  await tap("resume","game")
 if failures==0: print("MENU TOUCH OK")
 if not failures:
  await test_sector()
 await finish()

func test_sector():
 # Mise en place de la rencontre. Les réponses et les talents passent par le HUD.
 g.enter_region(1,false,true,3)
 await RenderingServer.frame_post_draw
 for frame in 100:
  if g.mode!="transition": break
  await RenderingServer.frame_post_draw
 check(g.chapter==1 and g.sector==3 and g.mode=="game","Secteur du dialogue")
 if failures: return
 g.player=g.sage.position
 g.action("interact")
 await RenderingServer.frame_post_draw
 await tap("continue","dialogue")
 await tap("continue","dialogue")
 var buttons=g.hud._buttons
 check(buttons.has("choose_a") and buttons.has("choose_b") and not buttons.has("continue"),"Deux choix de réponse")
 await tap("choose_b","game")
 if failures: return
 print("DIALOGUE CHOICES OK")
 g.points=2
 await tap("bag","bag")
 await tap("skills","skills")
 var initial=g.skills.duplicate()
 await tap("upgrade0","skills")
 check(g.points==1 and g.skills[0]==initial[0]+1,"Puissance")
 await tap("upgrade2","skills")
 check(g.points==0 and g.skills[2]==initial[2]+1,"Cœur")
 check(g.skills[1]==initial[1],"Souffle inchangé")
 for i in 3:
  check(not g.hud._buttons.has("upgrade"+str(i)),"Aucune dépense sans point")
 await tap("bag","bag")
 await tap("resume","game")
 if failures==0: print("TALENTS & RETURN OK")

func finish():
 g.snd.shutdown()
 for i in 4: await process_frame
 quit(2 if failures else 0)
