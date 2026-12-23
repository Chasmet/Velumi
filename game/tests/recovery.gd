extends SceneTree
# Test isolé. Le script exige un répertoire utilisateur dédié pour préserver les parties.
var g
func _initialize():
 if not OS.get_environment("XDG_DATA_HOME").ends_with("/qa-velumi"):
  printerr("Choisir un dossier XDG_DATA_HOME temporaire finissant par /qa-velumi")
  quit(2)
  return
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 call_deferred("run")
func run():
 await process_frame
 g.reset(false)
 g.action("pause")
 var at=g.player
 for i in 8: g.step(.2)
 assert(g.player==at)
 g.action("audio")
 g.stage=1
 g.count=2
 g.xp=89
 g.hp=68
 g.enemies[0].hp=0
 g.berries[1].node.visible=false
 g.player=g.world.at(-4.2,32.)
 g.action("save")
 g.reset(true)
 assert(g.count==2 and g.stage==1 and g.hp==68 and g.xp==89 and not g.sound)
 assert(not g.berries[1].node.visible and not g.enemies[0].obj.visible)
 assert(g.player.distance_to(g.world.at(-4.2,32.))<.001)
 print("SAVE RELOAD OK")
 g.hp=1
 g.stage=2
 g.player=g.world.at(.01,68.7)
 g.invul=0.
 for j in 160: g.step(1./60.)
 assert(g.mode=="dead")
 g.action("retry")
 assert(g.mode=="game" and g.hp==100 and g.player==g.checkpoint)
 print("DEFEAT RETRY OK")
 g.snd.shutdown()
 for i in 10:
  OS.delay_msec(20)
  await process_frame
 quit()
