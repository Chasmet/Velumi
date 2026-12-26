extends SceneTree
# Asset-independent checks of the physical systems, then the existing campaign runs separately.
var failures:=0
func _initialize():
 call_deferred("run")
func check(test:bool,what:String):
 if not test:
  failures+=1
  printerr("FAIL: ",what)
 else: print("OK: ",what)
func run():
 var w=preload("res://forest.gd").new()
 root.add_child(w)
 w.add_child(w.exploration)
 w.add_child(w.solidity)
 w.solidity.setup(w)
 w.add_child(w.surface_life)
 w.surface_life.setup(w)
 for i in 4:
  var m:=ShaderMaterial.new()
  m.shader=preload("res://nature/forest.gdshader")
  w.mats.append(m)
 w.block(Vector3(0.,0.,-2.),.50,2.)
 var barrier:=Node3D.new()
 w.add_child(barrier)
 barrier.position=Vector3(2.,0.,-2.)
 var block_mesh:=MeshInstance3D.new()
 var bx:=BoxMesh.new()
 bx.size=Vector3(.4,2.,2.)
 block_mesh.mesh=bx
 barrier.add_child(block_mesh)
 block_mesh.position.y=1.
 w.solidity.prop(barrier,"E014")
 w.solidity.deck_box(Vector3(3.,.20,-4.),Vector3(1.,.20,1.))
 await physics_frame
 await physics_frame
 check(w.solidity.get_child_count()>=3,"Native cylinder, GLB mesh and deck")
 var from:=Vector3(0.,0.,0.)
 var to:=Vector3(0.,0.,-4.)
 var end:Vector3=w.sweep(from,to,.19)
 check(end.z> -1.35,"Long movement cannot tunnel through trunk")
 check(w.solidity.safe_fraction(Vector3(1.0,0.,-2.),Vector3(2.,0.,0.),.19)<.8,"GLB collision catches solid wall")
 var deck:float=w.walk_height(Vector3(3.,.30,-4.),.30)
 check(deck>=.29,"Physical deck supports the player")
 var plant:=Node3D.new()
 w.add_child(plant)
 plant.position=Vector3(.15,0.,0.)
 w.surface_life.register_plant(plant)
 var initial:=plant.basis
 w.surface_life.update_actors([Vector3.ZERO],.12)
 check(not plant.basis.is_equal_approx(initial),"Imported plant bends on contact")
 for i in 45: w.surface_life.update_actors([Vector3(9.,0.,0.)],.1)
 check(plant.basis.is_equal_approx(initial) or absf(plant.rotation.x)+absf(plant.rotation.z)<.002,"Plant recovers after leaving")
 w.footfall(Vector3.ZERO,Vector3.FORWARD,true,false)
 w.footfall(Vector3(0.,0.,-.3),Vector3.FORWARD,false,false)
 check(w.surface_life.marks.size()==2,"Two persistent individual footprints")
 check(w.surface_life.marks[0].xf.origin!=w.surface_life.marks[1].xf.origin,"Alternating print coordinates")
 w.footfall(Vector3.ZERO,Vector3.FORWARD,true,true)
 check(w.surface_life.marks.back().wet,"Water produces a ripple instead of a print")
 w.surface_life.update_actors([Vector3.ZERO],2.)
 check(w.surface_life.marks.size()==2,"Ripple expires before footprints")
 for i in 250: w.footfall(Vector3(0.,0.,-float(i)*.1),Vector3.FORWARD,i%2==0,false)
 check(w.surface_life.marks.size()==w.surface_life.CAPACITY,"Footprint memory is bounded")
 w.surface_life.update_actors([Vector3.ZERO],110.)
 check(w.surface_life.marks.is_empty(),"Footprints eventually expire")
 w.free()
 print("PHYSICAL WORLD: ",failures," failures")
 quit(0 if failures==0 else 1)
