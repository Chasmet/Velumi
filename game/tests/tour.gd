extends SceneTree
var game
func _initialize():
 game=load("res://main.tscn").instantiate()
 root.add_child(game)
 call_deferred("tour")
func tour():
 await process_frame
 game.set_physics_process(false)
 game.testing=true
 for n in range(12):
  if n==1: game.action("settings")
  elif n==2:
   game.action("back_settings")
   game.action("slot1")
  elif n>=3: game.enter_region(n-1,false)
  game.step(.05)
  for i in 2: await RenderingServer.frame_post_draw
  root.get_texture().get_image().save_png("/tmp/elyr-%02d.png"%n)
  print("VIEW ",n," ",game.title)
 game.snd.shutdown()
 for i in 3: await process_frame
 quit()
