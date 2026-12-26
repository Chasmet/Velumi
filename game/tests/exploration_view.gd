extends SceneTree
var g
var failures:=0
var out:String
const L=preload("res://play/localization.gd")
func _initialize(): call_deferred("run")
func check(v:bool,msg:String):
 if not v:
  failures+=1
  printerr("FAIL: ",msg)
 else: print("OK: ",msg)
func shot(name:String):
 for i in 4: await RenderingServer.frame_post_draw
 root.get_texture().get_image().save_png(out+"/"+name+".png")
func run():
 out=OS.get_environment("VELUMI_CAPTURE")
 g=load("res://main.tscn").instantiate()
 root.add_child(g)
 g.set_physics_process(false)
 await process_frame
 g.action("settings")
 await shot("settings-fr")
 check(g.hud._buttons.has("language") and g.hud._buttons.has("voice_language"),"Settings show independent voice and text")
 var old_voice=L.voice_language
 g.action("language")
 check(L.language=="en" and L.voice_language==old_voice,"Independent English text selection")
 await shot("settings-en")
 g.action("voice_language")
 check(L.voice_language=="en","English voice selection")
 g.action("language")
 g.action("voice_language")
 check(L.language=="es" and L.voice_language=="es","Spanish text and voice")
 await shot("settings-es")
 g.action("back_settings")
 await shot("home-es")
 g.action("slot1")
 g.mode="game"
 var ex=g.world.exploration
 var s:Dictionary=ex.sites[0]
 var p:Vector3=ex.point(s,Vector3(0,0,2.38))
 p.y=g.world.floor_y(p.x,-p.z)
 g.player=p
 g.hero.position=p
 g.yaw=atan2(s.front.x,s.front.z)
 g.pitch=.19
 g.update_camera(0.,true)
 g.ui()
 await shot("house")
 var c:Dictionary=ex.climbs[0]
 g.player=c.anchor+c.front*.12
 g.player.y=c.bottom+.8
 g.hero.position=g.player
 ex.grab(g,{"climb":c,"top":false})
 for i in 15:g.move_axis(Vector2(0,-1),1./60.)
 g.update_camera(.1,true)
 g.ui()
 await shot("ladder")
 ex.reset()
 var r:Dictionary=ex.sites[1]
 p=ex.point(r,Vector3(0,0,2.0))
 p.y=g.world.floor_y(p.x,-p.z)
 g.player=p
 g.hero.position=p
 g.yaw=atan2(r.front.x,r.front.z)
 g.ground=true
 g.update_camera(0.,true)
 g.ui()
 await shot("rock")
 g.snd.shutdown()
 print("EXPLORATION VIEW ",failures," failures")
 quit(0 if failures==0 else 1)
