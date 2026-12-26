extends SceneTree
var pacing=preload("res://pacing.gd").new()
var failures:=0
func check(cond:bool,label:String):
 if not cond:
  printerr("PACING FAIL: ",label," scale ",pacing.scale_value)
  failures+=1
func _initialize():
 for q in 3:
  pacing.configure(q)
  var start:float=pacing.scale_value
  var base:Vector2i=pacing.target_size(Vector2(1224,1584))
  check(base.x==[840,1080,1224][q],"physical width cap")
  check(absf(float(base.y)/base.x-1584./1224.)<.003,"aspect ratio")
  for i in 200: pacing.feed(1./60.)
  pacing.feed(.21)
  check(is_equal_approx(pacing.scale_value,start),"isolated hitch")
  for i in 1800: pacing.feed(1./30.)
  check(is_equal_approx(pacing.scale_value,[.60,.64,.74][q]),"sustained slow frames")
  for i in 600: pacing.feed(.019)
  check(is_equal_approx(pacing.scale_value,[.60,.64,.74][q]),"stable deadband")
  for i in 3000: pacing.feed(1./60.)
  check(is_equal_approx(pacing.scale_value,[.92,1.,1.][q]),"gradual quality recovery")
  for i in 240:
   pacing.pause()
   pacing.feed(.045)
  check(is_equal_approx(pacing.scale_value,[.92,1.,1.][q]),"pause does not affect scale")
 print("PACING: ",failures," failures")
 quit(1 if failures else 0)
