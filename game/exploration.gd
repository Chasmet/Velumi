extends Node3D
## Traversal sites are reserved before terrain decoration, then built with solid
## native shapes and real deck surfaces. No interaction teleports the player.
var world: Node3D
var traversal=preload("res://traversal.gd").new()
var sites: Array[Dictionary] = []
var climbs: Array[Dictionary] = []
var loot_points: Array[Dictionary] = []
var active: Dictionary = {}
var phase: String = ""
var cooldown: float = 0.
var climb_side: float = 0.
var target_y: float = 0.
var automatic_axis: float = 0.
var wood: StandardMaterial3D
var stone_mat: StandardMaterial3D
var trim: StandardMaterial3D
var grip_mat: StandardMaterial3D
var roof: StandardMaterial3D
var light: StandardMaterial3D

func plan(w:Node3D) -> void:
 world=w
 sites.clear()
 # Near the first part of the trail, not on the required campaign route.
 for kind in ["house","rock"]:
  var best: Dictionary={}
  var best_score:=INF
  var start:=13 if kind=="house" else 37
  var end:=36 if kind=="house" else 82
  var radius:=2.05 if kind=="house" else 1.67
  for t in range(start,end):
   for side in [-1.,1.]:
    for offset in [3.7,4.2,4.65]:
     var x:float=world.path(float(t))+side*offset
     if absf(x)>7.1: continue
     var center:Vector3=world.at(x,float(t))
     var front:=Vector3(-side,0.,0.)
     var tangent:=Vector3(front.z,0.,-front.x)
     var lo:float=INF
     var hi:float=-INF
     var okay:=true
     for a in [-1.,0.,1.]:
      for b in [-1.,0.,1.]:
       var p:Vector3=center+tangent*a*(1.52 if kind=="house" else 1.10)+front*b*(1.36 if kind=="house" else 1.0)
       var h:float=world.floor_y(p.x,-p.z)
       lo=minf(lo,h)
       hi=maxf(hi,h)
       if world.chapter in [8,9] and world.depth(p.x,-p.z)>.1: okay=false
       if world.chapter==1 and world.depth(p.x,-p.z)>.22: okay=false
     var entry:Vector3=center+front*(1.65 if kind=="house" else 1.47)
     var entry_y:float=world.floor_y(entry.x,-entry.z)
     if world.depth(entry.x,-entry.z)>(.75 if world.chapter in [2,7] else .15): okay=false
     if hi-lo>1.0 or hi-entry_y>.67 or entry_y-hi>.35: okay=false
     # Leave the route and adjacent guard posts free.
     if absf(entry.x-world.path(-entry.z))<1.50: okay=false
     if not okay: continue
     var score:float=(hi-lo)*4.+absf(hi-entry_y)*3.+(t-start)*.07+absf(offset-4.2)*.2
     if score<best_score:
      center.y=maxf(maxf(hi,entry_y),.02 if world.chapter in [2,7] else -INF)+.025
      best={"kind":kind,"p":center,"front":front,"tangent":tangent,"radius":radius,"entry_y":entry_y}
      best_score=score
  if best.is_empty() and world.chapter==8:
   for t in range(start,end):
    for side in [-1.,1.]:
     var x:float=world.path(float(t))+side*4.2
     if absf(x)>7.: continue
     var center:Vector3=world.at(x,float(t))
     var front:=Vector3(-side,0.,0.)
     var tangent:=Vector3(front.z,0.,-front.x)
     var approach:=center+front*3.1
     var low:float=world.floor_y(approach.x,-approach.z)
     if world.depth(approach.x,-approach.z)>.1: continue
     var high:float=maxf(world.ridge(float(t))+.12,center.y)
     for a in [-1.,0.,1.]:
      for b in [-1.,0.,1.]:
       var sample:Vector3=center+tangent*a*1.35+front*b*1.25
       high=maxf(high,world.floor_y(sample.x,-sample.z)+.025)
     if high-low>.75: continue
     center.y=high+.025
     best={"kind":kind,"p":center,"front":front,"tangent":tangent,"radius":radius,"entry_y":low,"lava":true}
     break
    if not best.is_empty(): break
  if not best.is_empty(): sites.append(best)

func reserved(p:Vector3,margin:float=0.) -> bool:
 for site in sites:
  if Vector2(p.x-site.p.x,p.z-site.p.z).length() < float(site.radius)+margin: return true
  if site.get("lava",false):
   var local:Vector3=basis(site).transposed()*(p-site.p)
   if local.z>1.0-margin and local.z<3.25+margin and absf(local.x)<.75+margin: return true
 return false

func reserve_side(t:float,side:float) -> bool:
 for site in sites:
  if absf(-site.p.z-t)<3.3 and signf(site.p.x-world.path(-site.p.z))==side: return true
 return false

func material(color:String,texture:String="",rough:float=.86)->StandardMaterial3D:
 var m:=StandardMaterial3D.new()
 m.albedo_color=Color(color)
 m.roughness=rough
 if not texture.is_empty():
  m.albedo_texture=load("res://nature/"+texture+".jpg")
  m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  m.uv1_triplanar=true
  m.uv1_scale=Vector3.ONE*.85
 return m

func build() -> void:
 wood=material("b1976d","bark_brown_02")
 stone_mat=material("9d9a83","mossy_rock")
 trim=material("876341","bark_brown_02")
 grip_mat=material("c9bc9c","mossy_rock")
 roof=material(["526742","577875","797d62","545675","ae7958","aab9bc","3f6653","6f4841","777b91","4b677a"][world.chapter-1],"rocky_terrain_02")
 light=material("ffdc86","",.43)
 light.emission_enabled=true
 light.emission=Color("f9ba55")
 light.emission_energy_multiplier=.72
 for s in sites:
  if s.kind=="house": make_house(s)
  else: make_rock(s)
 traversal.build(world)

func basis(s:Dictionary)->Basis:
 return Basis(s.tangent,Vector3.UP,s.front)

func point(s:Dictionary,p:Vector3)->Vector3:
 return s.p+basis(s)*p

func box(s:Dictionary,p:Vector3,size:Vector3,mat:Material,layer:int=0) -> MeshInstance3D:
 var mesh:=BoxMesh.new()
 mesh.size=size
 var node:=MeshInstance3D.new()
 node.mesh=mesh
 node.material_override=mat
 add_child(node)
 node.transform=Transform3D(basis(s),point(s,p))
 node.visibility_range_end=35.
 node.visibility_range_end_margin=2.
 if layer>0:
  var shape:=BoxShape3D.new()
  shape.size=size
  world.solidity.collider(shape,node.transform,8 if layer==2 else layer)
  if layer==4: world.solidity.deck_sites.append(node.position)
 return node

func foundation(s:Dictionary,width:float,depth:float)->void:
 box(s,Vector3(0,-.16,0),Vector3(width,.32,depth),stone_mat,4)
 # Two broad half-height steps accommodate the irregular ground at the doorway.
 var e:float=s.entry_y-s.p.y
 if s.get("lava",false):
  var start:float=depth*.5
  var span:float=3.12-start
  for i in 5:
   var y:float=lerpf(0.,e,float(i+1)/5.)
   box(s,Vector3(0,y-.09,start+span*(i+.5)/5.),Vector3(1.05,.18,span/5.+.035),stone_mat,4)
  for sign in [-1.,1.]:
   box(s,Vector3(sign*(width*.5-.16),-.65,0),Vector3(.28,1.30,depth*.72),stone_mat)
 elif e<-.25:
  var h:float=maxf(.12,-e*.5)
  box(s,Vector3(0,e+h*.5,depth*.5+.24),Vector3(1.13,h,.48),stone_mat,4)

func make_house(s:Dictionary)->void:
 foundation(s,2.88,2.56)
 # Open doorway and separate wall shapes, never a solid cylinder spanning the room.
 var h:=1.68
 var wall_y:=h*.5
 box(s,Vector3(-1.35,wall_y,0),Vector3(.18,h,2.56),wood,2)
 box(s,Vector3(1.35,wall_y,0),Vector3(.18,h,2.56),wood,2)
 box(s,Vector3(0,wall_y,-1.19),Vector3(2.56,h,.18),wood,2)
 for sign in [-1.,1.]:
  box(s,Vector3(sign*.98,wall_y,1.19),Vector3(.75,h,.18),wood,2)
  box(s,Vector3(sign*.60,.66,1.31),Vector3(.105,1.32,.19),trim)
  for z in [-1.17,1.17]:
   box(s,Vector3(sign*1.35,.86,z),Vector3(.22,1.76,.22),trim)
 box(s,Vector3(0,1.51,1.19),Vector3(1.23,.34,.18),wood,2)
 box(s,Vector3(0,1.37,1.31),Vector3(1.30,.11,.21),trim)
 box(s,Vector3(0,1.73,0),Vector3(3.08,.16,2.78),roof,4)
 # Walkable roof and a low decorative rim, leave ladder opening unobstructed.
 for sign in [-1.,1.]:
  box(s,Vector3(sign*1.43,1.88,0),Vector3(.13,.19,2.72),trim,2)
 box(s,Vector3(0,1.88,-1.31),Vector3(2.74,.19,.13),trim,2)
 # Ladder along right side of the door. Rungs match the hero scale.
 var lx:=.96
 for sign in [-1.,1.]:
  box(s,Vector3(lx+sign*.25,.99,1.47),Vector3(.07,2.06,.08),trim)
 for i in 8:
  box(s,Vector3(lx,.18+i*.235,1.47),Vector3(.49,.065,.09),trim)
 box(s,Vector3(-.92,1.05,1.36),Vector3(.21,.32,.18),light)
 box(s,Vector3(-.92,1.24,1.36),Vector3(.31,.09,.26),trim)
 # Table, shelf and stool: small decoration, no invisible blocking volume.
 box(s,Vector3(-.86,.42,-.75),Vector3(.65,.12,.58),trim,2)
 for x in [-1.10,-.62]:
  for z in [-.98,-.53]: box(s,Vector3(x,.20,z),Vector3(.09,.40,.09),wood)
 box(s,Vector3(.90,.23,-.76),Vector3(.47,.46,.54),trim,2)
 var base:=point(s,Vector3(lx,0,1.62))
 var top:=point(s,Vector3(lx,1.82,.91))
 var bottom:float=world.floor_y(base.x,-base.z)
 if s.get("lava",false): bottom=s.p.y-.1
 climbs.append({"kind":"ladder","anchor":base,"top":top,"bottom":bottom,"front":s.front,"tangent":s.tangent,"width":0.0})
 loot_points.append({"p":point(s,Vector3(.22,.04,-.73)),"kind":"house","site":s})
 loot_points.append({"p":point(s,Vector3(-.60,1.82,-.55)),"kind":"roof","site":s})

func cliff_mesh(s:Dictionary)->void:
 # Chamfered, irregular rings preserve a handhold face while avoiding a cubic boulder.
 var st:=SurfaceTool.new()
 st.begin(Mesh.PRIMITIVE_TRIANGLES)
 var perimeter:Array[Vector2]=[Vector2(-.82,.98),Vector2(.82,.98),Vector2(1.08,.72),Vector2(1.08,-.65),Vector2(.7,-.98),Vector2(-.75,-.98),Vector2(-1.08,-.67),Vector2(-1.08,.70)]
 var rings:Array=[]
 for row in 4:
  var ring:Array[Vector3]=[]
  var h:float=[0.,.49,1.31,1.82][row]
  for j in perimeter.size():
   var v:Vector2=perimeter[j]
   var factor:float=1.+.055*sin(j*2.7+row*2.0)
   if j<2: factor=1.
   ring.append(Vector3(v.x*factor,h,v.y*factor))
  rings.append(ring)
 for row in 3:
  for j in 8:
   var k:=(j+1)%8
   for v in [rings[row][j],rings[row+1][j],rings[row+1][k],rings[row][j],rings[row+1][k],rings[row][k]]:
    st.set_uv(Vector2(v.x,v.y))
    st.add_vertex(v)
 for j in range(1,7):
  for v in [rings[3][0],rings[3][j+1],rings[3][j]]:
   st.set_uv(Vector2(v.x,v.z))
   st.add_vertex(v)
 st.generate_normals()
 var mesh:=st.commit()
 var node:=MeshInstance3D.new()
 node.mesh=mesh
 node.material_override=stone_mat
 node.visibility_range_end=35.
 add_child(node)
 node.transform=Transform3D(basis(s),s.p)
 world.solidity.collider(mesh.create_trimesh_shape(),node.transform,8)

func make_rock(s:Dictionary)->void:
 foundation(s,2.18,2.03)
 # Solid textured cliff face with closely spaced visible holds and summit.
 cliff_mesh(s)
 # Native deck is a separate support surface at the summit.
 box(s,Vector3(0,1.82,0),Vector3(1.84,.12,1.72),stone_mat,4)
 for i in 7:
  var row_y:=.18+i*.235
  for sign in [-1.,1.]:
   var x:float=sign*(.39+.13*sin(i*1.7))
   var b:=box(s,Vector3(x,row_y,1.00),Vector3(.31,.13,.16),grip_mat)
   b.rotation.z+=.13*sign
 var anchor:=point(s,Vector3(0,0,1.25))
 var top:=point(s,Vector3(0,1.89,.48))
 climbs.append({"kind":"rock","anchor":anchor,"top":top,"bottom":s.p.y-.1 if s.get("lava",false) else world.floor_y(anchor.x,-anchor.z),"front":s.front,"tangent":s.tangent,"width":.48})
 loot_points.append({"p":point(s,Vector3(0,1.89,-.80)),"kind":"rock","site":s})

# Original imported watchtower E027 includes a sloping ladder in the GLB.
# Asset-local coordinates are derived from the original mesh authoring dimensions,
# transformed with the actual instance rotation and scale (all climates/sectors).
func register_imported(obj:Node3D,code:String)->void:
 if code!="E027" or not is_instance_valid(world): return
 var xf:Transform3D=world.global_transform.affine_inverse()*obj.global_transform
 var front:Vector3=xf.basis.z.normalized()
 var tangent:Vector3=xf.basis.x.normalized()
 var foot:Vector3=xf*Vector3(0.,0.,2.24)+front*.24
 var rail_end:Vector3=xf*Vector3(0.,3.315,1.20)+front*.24
 var landing:Vector3=xf*Vector3(0.,3.315,.73)
 if absf(foot.x)>9.0 or foot.z< -149. or foot.z>4.: return
 var floor_height:float=world.floor_y(foot.x,-foot.z)
 if world.chapter==2: floor_height=maxf(floor_height,-.25)
 var bottom:float=clampf(maxf(foot.y,floor_height),foot.y,rail_end.y-.60)
 climbs.append({"kind":"ladder","source":"E027","anchor":foot,"rail_end":rail_end,"top":landing,"bottom":bottom,"front":front,"tangent":tangent,"width":0.0})
 # The old mesh is a rigid body, not a walkable surface. Add the precise
 # horizontal platform using the same transformed plank footprint.
 var shape:=BoxShape3D.new()
 shape.size=Vector3(2.62,.13,2.62)
 var deck:Transform3D=xf*Transform3D(Basis.IDENTITY,Vector3(0.,3.25,0.))
 # Shape scale is baked into the dimensions (native physics does not rely
 # on a scaled collision shape).
 shape.size*=obj.scale.abs()
 deck.basis=deck.basis.orthonormalized()
 world.solidity.collider(shape,deck,4)
 world.solidity.deck_sites.append(landing)

func rail_point(c:Dictionary,y:float,side:float=0.)->Vector3:
 var a:Vector3=c.anchor
 var b:Vector3=c.get("rail_end",a+Vector3.UP*(c.top.y-a.y))
 var f:float=clampf((y-a.y)/maxf(.1,b.y-a.y),0.,1.)
 var result:Vector3=a.lerp(b,f)+c.tangent*side
 result.y=y
 return result

func candidate(p:Vector3,d:=Vector3.ZERO,explicit:=false)->Dictionary:
 if cooldown>0. or not active.is_empty(): return {}
 var best:Dictionary={}
 var best_distance:=INF
 for c in climbs:
  var top:Vector3=c.top
  var top_distance:=Vector2(p.x-top.x,p.z-top.z).length()
  if absf(p.y-top.y)<.29 and top_distance<.86 and (explicit or d.dot(c.front)>.43):
   if top_distance<best_distance:
    best={"climb":c,"top":true}
    best_distance=top_distance
   continue
  if p.y<float(c.bottom)-.65 or p.y>=top.y-.20: continue
  var here:=rail_point(c,p.y)
  var away:Vector3=p-here
  var across:float=away.dot(c.tangent)
  var normal:float=away.dot(c.front)
  var distance:=Vector2(away.x,away.z).length()
  var width:float=float(c.width)
  # Accept reaching the visible ladder from either side. Automatic entry
  # additionally requires movement into it, rather than stealing trail input.
  var toward:Vector3=Vector3(-away.x,0.,-away.z).normalized()
  var approach:bool=d.dot(toward)>.18 or d.dot(c.front)<-.31
  var near:bool=absf(across)<(.86 if explicit else .60)+width and normal>-.36 and normal<(.96 if explicit else .75)
  if near and (explicit or approach) and distance<best_distance:
   best={"climb":c,"top":false}
   best_distance=distance
 return best

func button_label(p:Vector3)->String:
 if not active.is_empty(): return "Pause" if absf(automatic_axis)>.1 else "Reprendre"
 var pick:=candidate(p,Vector3.ZERO,true)
 if pick.is_empty(): return traversal.button_label(p)
 return "Descendre" if pick.top else "Grimper"

func prompt(p:Vector3)->String:
 if phase=="hang": return "Rebord · Haut pour monter, Saut pour lâcher"
 if not active.is_empty(): return "Escalade · Joystick haut / bas · Saut pour lâcher"
 var c:=candidate(p,Vector3.ZERO,true)
 if c.is_empty(): return traversal.prompt(p)
 return "Descendre · Une touche suffit" if c.top else "Grimper · Une touche ou avance"

func grab(g,choice:Dictionary,one_touch:=false)->void:
 if choice.is_empty(): return
 active=choice.climb
 phase="align_top" if choice.top else "align"
 if not choice.top and active.kind=="rock" and not g.ground and g.v_y<=0. and active.top.y-g.player.y<1.48:
  phase="hang"
 climb_side=clampf((g.player-active.anchor).dot(active.tangent),-active.width,active.width)
 target_y=g.player.y
 automatic_axis=(-1. if choice.top else 1.) if one_touch else 0.
 g.velocity=Vector3.ZERO
 g.v_y=0.
 g.glide=false
 g.glider.visible=false
 g.sprint=false
 g.ground=false
 g.snd.fx("jump")
 g.say("Escalade · Joystick haut / bas · Saut pour lâcher",2.5)

func toggle_auto()->void:
 if active.is_empty(): return
 automatic_axis=0. if absf(automatic_axis)>.1 else (-1. if phase=="align_top" else 1.)

func release(g,jump:=false)->void:
 if active.is_empty(): return
 var out:Vector3=active.front
 active={}
 phase=""
 cooldown=.75
 automatic_axis=0.
 g.ground=false
 g.v_y=1.8 if jump else -.12
 g.velocity=out*(1.65 if jump else .5)
 if jump: g.snd.fx("jump")

func reset()->void:
 traversal.reset()
 active={}
 phase=""
 cooldown=0.
 automatic_axis=0.

func step(g,axis:Vector2,d:Vector3,dt:float)->bool:
 cooldown=maxf(0.,cooldown-dt)
 if traversal.step(g,d,dt): return true
 if active.is_empty():
  if g.lock<=0. and not g.glide and g.stamina>4. and d.length()>.25:
   var picked:=candidate(g.player,d)
   if not picked.is_empty() and not (picked.climb.kind=="rock" and g.v_y>0. and not g.ground): grab(g,picked)
  if active.is_empty(): return false
 var c:=active
 var anchor:Vector3=rail_point(c,g.player.y,climb_side)
 var top:Vector3=c.top+c.tangent*climb_side
 var p:Vector3=g.player
 var up:float=-axis.y
 if absf(up)>.14: automatic_axis=0.
 elif absf(automatic_axis)>.1: up=automatic_axis
 var rate:float=0.
 if phase=="hang":
  var edge:=rail_point(c,top.y-.82,climb_side)
  p=p.move_toward(edge,2.4*dt)
  g.stamina=maxf(0.,g.stamina-3.*dt)
  if p.distance_to(edge)<.02 and absf(up)>.14: phase="climb"
 elif phase=="align" or phase=="align_top":
  var goal:=rail_point(c,clampf(p.y,c.bottom,top.y+.035),climb_side)
  if phase=="align_top": goal=rail_point(c,top.y+.035,climb_side)
  g.yaw=lerp_angle(g.yaw,atan2(c.front.x,c.front.z),minf(1.,dt*9.))
  p=p.move_toward(goal,3.8*dt)
  if p.distance_to(goal)<.025: phase="climb"
 elif phase=="mantle":
  var goal:=top+Vector3.UP*.035
  p=p.move_toward(goal,1.75*dt)
  rate=.75
  if p.distance_to(goal)<.025:
   g.player=goal
   g.hero.position=goal
   g.ground=true
   g.v_y=0.
   g.last_solid=goal
   active={}
   phase=""
   cooldown=.8
   automatic_axis=0.
   g.world.play(g.hero,"Land",false)
   g.snd.footstep(g.chapter,false)
   return true
 else:
  if c.kind=="rock":
   climb_side=clampf(climb_side+axis.x*.60*dt,-c.width,c.width)
   anchor=rail_point(c,p.y,climb_side)
  var speed:=1.02 if c.kind=="rock" else 1.21
  p=rail_point(c,clampf(p.y+up*speed*dt,c.bottom,top.y+.035),climb_side)
  rate=absf(up)*.96
  if absf(up)>.10: g.stamina=maxf(0.,g.stamina-dt*(7. if c.kind=="rock" else 3.))
  if up>.12 and p.y>=top.y+.02: phase="mantle"
  elif up<-.12 and p.y<=c.bottom+.035:
   g.player=p
   g.hero.position=p
   release(g,false)
   return true
 g.player=p
 g.hero.position=p
 g.hero.rotation.y=lerp_angle(g.hero.rotation.y,atan2(-c.front.x,-c.front.z),minf(1.,dt*16.))
 g.velocity=Vector3.ZERO
 g.v_y=0.
 g.ground=false
 g.shadow.visible=false
 if g.hero.has_meta("foot_ik"): g.hero.get_meta("foot_ik").plant_enabled=false
 g.world.play(g.hero,"Climb",true,rate if rate>.04 else .0)
 if g.stamina<=.01: release(g,false)
 return true

func migrate_checkpoint(p:Vector3)->Vector3:
 if reserved(p,.15):
  return world.at(world.path(-p.z),-p.z)
 return p

func can_collect(c:Dictionary,p:Vector3)->bool:
 if not c.has("kind"): return true
 if absf(p.y-c.p.y)>.48 or Vector2(p.x-c.p.x,p.z-c.p.z).length()>1.05: return false
 if c.kind=="house":
  var local:Vector3=basis(c.site).transposed()*(p-c.site.p)
  return absf(local.x)<1.17 and absf(local.z)<1.11
 return true
