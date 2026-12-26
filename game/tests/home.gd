extends SceneTree
# Vérification du menu et des menus associés sur écran portrait.
var g
var failures=0
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func check(cond,msg):
 if not cond:
  failures+=1
  printerr("HOME FAIL ",msg)
func tap(id):
 var h=g.hud
 check(h._buttons.has(id),"Bouton "+id)
 if not h._buttons.has(id): return
 var region=h._buttons[id]
 var pos=h._origin+region.get_center()*h._zoom
 for down in [true,false]:
  var event=InputEventScreenTouch.new()
  event.position=pos
  event.index=3
  event.pressed=down
  root.push_input(event,true)
 await RenderingServer.frame_post_draw
func run():
 await process_frame
 g.set_physics_process(false)
 g.testing=true
 await RenderingServer.frame_post_draw
 check(g.mode=="home","Accueil")
 var h=g.hud
 var version=ProjectSettings.get_setting("application/config/version")
 check(version=="0.5.4","Version")
 # Affichage d'une sauvegarde simulée pour contrôler le dessin, sans écrire de fichiers.
 g.slots=["Chapitre 3 · Secteur 5/8","Nouvelle partie","Nouvelle partie"]
 g.resume_slot=1
 g.ui()
 await RenderingServer.frame_post_draw
 root.get_texture().get_image().save_png("/tmp/home4-"+str(root.size.x)+"x"+str(root.size.y)+".png")
 var a=g.difficulty
 await tap("difficulty_prev")
 check(g.difficulty==(a+2)%3,"Difficulté précédente")
 await tap("difficulty")
 check(g.difficulty==a,"Difficulté suivante")
 await tap("settings")
 check(g.mode=="settings","Réglages")
 await tap("back_settings")
 check(g.mode=="home","Retour réglages")
 await tap("credits")
 check(g.mode=="credits","Crédits")
 await tap("home")
 check(g.mode=="home","Retour crédits")
 g.resume_slot=2
 g.ui()
 await RenderingServer.frame_post_draw
 await tap("continue_saved")
 check(g.mode=="game" and g.slot==2,"Reprise de l'emplacement choisi")
 g.action("pause")
 await RenderingServer.frame_post_draw
 await tap("home")
 check(g.mode=="home","Retour accueil depuis la pause")
 for i in [3,1]:
  await tap("slot"+str(i))
  check(g.mode=="game" and g.slot==i,"Partie "+str(i))
  g.action("pause")
  await RenderingServer.frame_post_draw
  await tap("home")
 check(g.view.render_target_update_mode==SubViewport.UPDATE_DISABLED,"Rendu masqué suspendu")
 if failures==0: print("HOME TOUCH OK")
 g.snd.shutdown()
 for i in 3: await process_frame
 quit(2 if failures else 0)

