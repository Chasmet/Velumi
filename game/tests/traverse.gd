extends SceneTree
# Vérifie les deux choix et la relance de l’aventure depuis l’épilogue.
var g
var failures=0
func _initialize():
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func check(result,message):
 if not result:
  printerr("FAIL ",message)
  failures+=1
func run():
 await process_frame
 g.testing=true
 g.set_physics_process(false)
 g.action("slot1")
 for pick in ["choose_a","choose_b"]:
  for sec in [3,5]:
   g.enter_region(2,false,true,sec)
   g.player=g.sage.position
   g.action("interact")
   for i in 2: g.action("continue")
   check(g.choices().size()==2,"Dialogue à deux choix")
   g.action("continue")
   check(g.mode=="dialogue","Pas de réponse par défaut")
   g.action(pick)
   check(g.mode=="game","Reprise après choix")
   var choice=1 if pick=="choose_a" else 2
   if sec==3: check(g.blessing==choice,"Bénédiction")
   else:
    check(g.tactic==choice,"Tactique")
    check(g.kinds[0]==("letter" if choice==1 else "guard"),"Modification des objectifs")
 g.enter_region(10,false,true,8)
 g.skills=[4,5,3]
 g.xp=11256
 g.phase=3
 g.stage=3
 g.count=3
 g.player=g.altar
 g.action("interact")
 check(g.mode=="victory","Épilogue")
 var earned=g.xp
 check(earned==11296,"Expérience de la victoire")
 g.action("replay")
 check(g.mode=="transition","Transition")
 for i in 32: g.step(1./60.)
 check(g.mode=="game" and g.chapter==1 and g.sector==1 and g.stage==0 and g.count==0,"Retour en forêt")
 check(g.skills==[4,5,3] and g.xp==earned and g.tactic==0 and g.blessing==0,"Héritage des talents")
 if failures==0: print("BOTH PATHS & REPLAY OK")
 g.snd.shutdown()
 for i in 4: await process_frame
 quit(2 if failures else 0)
