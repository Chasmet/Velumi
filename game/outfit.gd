extends RefCounted
## Veloluni · Cape de la Source
## Tout le vêtement partage une surface. Les positions sont en mètres au repos.
var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _c := PackedColorArray()
var _idx := PackedInt32Array()
const INK := Color("12352e")
const PINE := Color("12614f")
const JADE := Color("28866b")
const SHADE := Color("0d473e")
const GOLD := Color("edb752")
const SUN := Color("ffe6a2")
const WOOD := Color("723a22")
const LEATHER := Color("b96a38")

func dress(hero: Node3D) -> void:
	if not hero or hero.has_meta("cape_source"):
		return
	hero.set_meta("cape_source",true)
	for node in hero.find_children("*","MeshInstance3D",true,false):
		var body := node as MeshInstance3D
		var original = body.get_active_material(0)
		if not original is StandardMaterial3D:
			continue
		var coat: StandardMaterial3D = original.duplicate()
		coat.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
		coat.roughness = .96
		coat.metallic_specular = .15
		coat.albedo_color = Color("bdb9b8")
		coat.rim_enabled = true
		coat.rim = .048
		coat.rim_tint = .24
		coat.emission_enabled = true
		coat.emission_texture = original.albedo_texture
		coat.emission = Color("ffe4bd")
		coat.emission_energy_multiplier = .074
		body.set_surface_override_material(0,coat)
		body.set_layer_mask_value(16,true)
	var skeletons := hero.find_children("*","Skeleton3D",true,false)
	var parent := hero
	var pose := Transform3D.IDENTITY
	if not skeletons.is_empty():
		var skeleton: Skeleton3D = skeletons[0]
		var chest := skeleton.find_bone("Chest")
		if chest >= 0:
			var anchor := BoneAttachment3D.new()
			anchor.name = "AttacheCape"
			skeleton.add_child(anchor)
			anchor.bone_idx = chest
			pose = (hero.global_transform.affine_inverse() * skeleton.global_transform * skeleton.get_bone_global_rest(chest)).affine_inverse()
			parent = anchor
	_v.clear()
	_n.clear()
	_c.clear()
	_idx.clear()
	_panel(false)
	_panel(true)
	_crest()
	var flexible_count:=_v.size()
	_purse()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _v
	arrays[Mesh.ARRAY_NORMAL] = _n
	var weights:=PackedFloat32Array()
	weights.resize(_v.size()*2)
	for i in flexible_count:
		weights[i*2]=clampf((.46-_v[i].y)/.27,0.,1.)
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array()
	var uv:=PackedVector2Array()
	uv.resize(_v.size())
	for i in _v.size(): uv[i]=Vector2(weights[i*2],0.)
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_COLOR] = _c
	arrays[Mesh.ARRAY_INDEX] = _idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://nature/cape.gdshader")
	hero.set_meta("cape_material",mat)
	mesh.surface_set_material(0,mat)
	var cloth := MeshInstance3D.new()
	cloth.name = "Cape_de_la_Source"
	cloth.mesh = mesh
	parent.add_child(cloth)
	cloth.transform = pose
	cloth.set_layer_mask_value(16,true)
	# Lumière de contour chaude réservée au héros sous les frondaisons.
	var fill := OmniLight3D.new()
	fill.name = "RefletDuBois"
	fill.light_cull_mask = 1 << 15
	fill.light_color = Color("ffe6bc")
	fill.light_energy = .075
	fill.omni_range = 1.62
	fill.omni_attenuation = .98
	fill.light_specular = .07
	hero.add_child(fill)
	fill.position = Vector3(.52,1.12,-.78)

func _vertex(pos: Vector3,nor: Vector3,col: Color) -> void:
	_v.append(pos)
	_n.append(nor)
	_c.append(col)
func _quad(a:int,b:int,c:int,d:int) -> void:
	_idx.append_array(PackedInt32Array([a,c,b,a,d,c]))
func _drape(u:float,v:float,top:bool) -> Vector3:
	var t := maxf(v,.0001)
	var a := absf(u)
	var pleat := sin(u*8.9)*sin(u*8.9)
	var y := .48-.299*t-.064*a*a*(1.-t)+.036*t*pow(a,1.56)
	var width := .158+.078*pow(t,.75)
	var depth := .124+.182*pow(t,.55)-(.074+.037*t)*a*a
	if top:
		y = .48-.129*t-.059*a*a*(1.-t)+.011*t*pow(a,1.65)
		width = .166+.069*pow(t,.61)
		depth = .120+.142*pow(t,.57)-(.094+.037*t)*a*a
	return Vector3(u*width,y-.009*t*t*pleat,-depth-pleat*(.005+.010*t))
func _panel(top:bool) -> void:
	var start := _v.size()
	var columns := 65
	var rows := 20 if top else 32
	for j in rows+1:
		var t:=float(j)/float(rows)
		for i in columns:
			var u:=float(i)/32.-1.
			var p:=_drape(u,t,top)
			var dx:=_drape(u+.002,t,top)-_drape(u-.002,t,top)
			var dy:=_drape(u,t+.002,top)-_drape(u,t-.002,top)
			var nor:=dx.cross(dy).normalized()
			var col:=PINE.lerp(JADE,.23+.53*pow(sin(u*8.9),2.))
			if not top:
				col=col.lerp(SHADE,.05+.85*(1.-smoothstep(.37,.79,t)))
			if top and j<4:
				col=SHADE if j<3 else JADE
			if i==0 or i==columns-1 or j==rows:
				col=INK
			elif j==rows-1 or i==1 or i==columns-2:
				col=GOLD
			elif j==rows-2:
				col=SUN
			elif j==rows-3:
				col=INK
			_vertex(p,nor,col)
			if j and i:
				var k := start+j*columns+i
				_quad(k-columns-1,k-columns,k,k-1)
func _line(a:Vector3,b:Vector3,r:float,col:Color,rb:float=-1.) -> void:
	var axis := (b-a).normalized()
	var ortho := axis.cross(Vector3.FORWARD).normalized()
	var up := axis.cross(ortho)
	var start:=_v.size()
	if rb < 0.: rb=r
	for i in 7:
		var ang := TAU*float(i)/7.
		var nor := up*cos(ang)+ortho*sin(ang)
		_vertex(a+nor*r,nor,col)
		_vertex(b+nor*rb,nor,col)
		var k:=start+i*2
		var following:=start+((i+1)%7)*2
		_quad(k,k+1,following+1,following)
func _ball(center:Vector3,radii:Vector3,col:Color) -> void:
	var start:=_v.size()
	for j in 9:
		var phi:=PI*j/8.
		for i in 13:
			var theta:=TAU*i/12.
			var n:=Vector3(sin(phi)*cos(theta),cos(phi),sin(phi)*sin(theta))
			_vertex(center+n*radii,(n/radii).normalized(),col)
			if i and j:
				var k:=start+j*13+i
				_quad(k-14,k-13,k,k-1)
func _symbol(x:float,y:float) -> Vector3:
	return Vector3(x,y+.012,-.316+.35*(y-.18)+.6*x*x-.004)
func _crest() -> void:
	var root := _symbol(0.,.205)
	var tip := _symbol(0.,.311)
	_line(root,tip,.0052,GOLD,.002)
	for side in [-1,1]:
		var apex := _symbol(side*.054,.259)
		_line(root,apex,.0042,GOLD,.0033)
		_line(apex,tip,.0034,SUN,.002)
		_line(_symbol(0.,.225),_symbol(side*.029,.250),.0025,SUN,.0074)
		_line(_symbol(side*.029,.250),_symbol(side*.032,.268),.0074,SUN,.0008)
		_line(_symbol(0.,.256),_symbol(side*.013,.271),.0027,GOLD,.006)
		_line(_symbol(side*.013,.271),_symbol(side*.017,.287),.006,GOLD,.0007)
		_ball(_symbol(side*.073,.261),Vector3(.005,.007,.005),SUN)
	_ball(tip,Vector3(.008,.010,.007),SUN)
	_ball(root,Vector3(.008,.010,.007),SUN)
func _strap(t:float) -> Vector3:
	var z := -.21-.091*t+.042*pow(2*t-1.,2)
	var x := -.136+.267*t
	return Vector3(x,.429-.119*t,z)
func _bagpos(x:float,y:float,z:float) -> Vector3:
	return Vector3(.136,.254,-.271)+Vector3(.961,0.,.274)*x+Vector3(-.092,.94,.33)*y+Vector3(.258,.347,-.901)*z
func _pocket(width:float,height:float,y:float,z:float,rounding:float,flap:bool) -> void:
	var start:=_v.size()
	var rings:=[.015,.75,.91,.98,1.,.98,.8,.015]
	var profile:=[1.06,1.,.90,.69,.08,-.69,-1.,-1.]
	var colors:=[Color("ac5c2d"),LEATHER,Color("d99555"),Color("bb6e39"),WOOD,WOOD,WOOD,WOOD] if flap else [Color("935328"),Color("934a29"),Color("a05730"),Color("834122"),Color("552918"),WOOD,WOOD,WOOD]
	for j in 8:
		for i in 33:
			var a:=TAU*i/32.
			var dx:=signf(cos(a))*pow(absf(cos(a)),.52)
			var dy:=signf(sin(a))*pow(absf(sin(a)),.52)
			var x:float=width*rings[j]*dx
			var h:float=y+height*rings[j]*dy
			if flap: h+=.012*dx*dx*rings[j]
			var depth:float=z+rounding*profile[j]
			var n:=Vector3(.258,.347,-.901)*float(profile[j])+Vector3(.961,0.,.274)*dx*pow(float(rings[j]),8.)+Vector3(-.092,.94,.33)*dy*pow(float(rings[j]),8.)
			_vertex(_bagpos(x,h,depth),n.normalized(),colors[j])
			if i and j:
				var k := start+j*33+i
				_quad(k-34,k-33,k,k-1)
func _purse() -> void:
	for i in 19:
		var t := i/19.
		var a := _strap(t)
		var b := _strap((i+1)/19.)
		_line(a,b,.014,WOOD)
		_line(a+Vector3(0,.003,-.006),b+Vector3(0,.003,-.006),.009,LEATHER)
		_line(a+Vector3(0,.009,-.010),b+Vector3(0,.009,-.010),.0014,GOLD)
	_line(_strap(1.),_bagpos(.0,.046,.006),.013,WOOD)
	var pin := _strap(.065)+Vector3(0,.002,-.009)
	_ball(pin,Vector3(.024,.022,.012),GOLD)
	_ball(pin+Vector3(0.,0.,-.007),Vector3(.017,.016,.009),INK)
	_ball(pin+Vector3(0.,0.,-.012),Vector3(.011,.011,.008),JADE)
	_pocket(.067,.058,0.,0.,.036,false)
	_pocket(.066,.032,.018,.036,.012,true)
	for i in 14:
		var a:=-.054+float(i)*.0078
		var b:=a+.0043
		_line(_bagpos(a,-.009+2.32*a*a,.047),_bagpos(b,-.009+2.32*b*b,.047),.0012,SUN)
	_line(_bagpos(0,.008,.051),_bagpos(0,-.038,.042),.011,WOOD)
	_ball(_bagpos(0,-.015,.060),Vector3(.014,.014,.009),GOLD)
	_ball(_bagpos(0,-.015,.069),Vector3(.007,.007,.005),SUN)

