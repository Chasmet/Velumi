extends Node3D
## Voile de tilleul. Repère de Veloluni : pieds à l'origine, regard vers +Z.
## Le tissu, les nervures et le harnais sont regroupés dans un seul maillage.
const AMBER := Color("bd7930")
const REED := Color("efbd59")
const STRAP := Color("75412b")
const DARK := Color("512e1f")
const LINEN := Color("ffd97a")
const AQUA := Color("53eaca")
const N := 48
const M := 16
var _tool := SurfaceTool.new()

func _ready() -> void:
	_tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in [-1.,1.]:
		_wing(side)
		_harness(side)
	# Nervure centrale et inflorescence suspendue à la pointe arrière.
	_vein(1.,Vector2(0,0),Vector2(0,1),.012,.013,REED)
	var hub := _sail(1.,0.,1.)
	_rod(hub+Vector3(0,.01,.025),hub+Vector3(0,-.045,-.06),.019,.011,AMBER)
	var jewel := hub+Vector3(0,-.045,-.06)
	_rod(jewel,jewel+Vector3(0,-.024,0),.012,.029,LINEN)
	_rod(jewel+Vector3(0,-.024,0),jewel+Vector3(0,-.057,0),.028,.002,AQUA)
	# Boucle de laiton et cabochon de sève au milieu des bretelles.
	var pin := Vector3(0,.35,-.249)
	_rod(pin+Vector3.BACK*.024,pin,.039,.037,AMBER)
	_rod(pin,pin+Vector3.FORWARD*.007,.037,.030,LINEN)
	_rod(pin+Vector3.FORWARD*.007,pin+Vector3.FORWARD*.013,.029,.022,DARK)
	_rod(pin+Vector3.FORWARD*.013,pin+Vector3.FORWARD*.022,.022,.0004,AQUA)
	_tool.index()
	_tool.generate_normals()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.albedo_color = Color(.48,.49,.50)
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = .68
	_tool.set_material(mat)
	var canopy := MeshInstance3D.new()
	canopy.mesh = _tool.commit()
	canopy.name = "Voile_de_tilleul"
	add_child(canopy)
	_tool.clear()

# La courbure du bord d'attaque donne la portance visuelle.
# Les lobes du bord de fuite ont chacun leur nervure principale.
func _sail(s: float,u: float,v: float) -> Vector3:
	var curve := .5-.5*cos(u*PI)
	var edge := .46-.24*u-.31*u*u
	var root := -.24-.055*u
	var lobes := 0.
	for point in [Vector2(.29,.215),Vector2(.60,.17),Vector2(.85,.105)]:
		var t := maxf(0.,1.-absf(u-point.x)/.17)
		lobes += point.y*t*t
	var tail := lerpf(root-lobes,edge,pow(u,10.))
	var z := lerpf(edge,tail,v)
	var pleat := .018*sin(19.*u)*sin(PI*v)*(1.-pow(u,7.))
	var y := 1.050-.153*curve-.175*v*v*(1.-pow(u,6.))+.019*sin(PI*v)*(1.-u)+pleat
	y += .069*pow(u,9.)
	return Vector3(s*.9673*u,y,z)

func _dye(u: float,v: float) -> Color:
	var green := Color("1f6950").lerp(Color("90bb3e"),.19+.65*u+.12*sin(18.*u+v*1.3))
	green = green.lerp(Color("daab35"),.52*pow(u,3.)+.39*pow(1.-v,4.))
	green = green.lerp(Color("1d5e43"),.45*v*v)
	green = green.lerp(Color("eeb642"),.83*pow(v,15.))
	return green.lightened(.045+.035*sin(69.*u-8.*v)+.009*cos(114.*v+21.*u))

func _wing(s: float) -> void:
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	for i in N+1:
		for j in M+1:
			var u := float(i)/N
			var v := float(j)/M
			points.append(_sail(s,u,v))
			colors.append(_dye(u,v))
	for i in N:
		for j in M:
			var a := i*(M+1)+j
			var b := a+M+1
			var order := [a,a+1,b,b,a+1,b+1] if s>0. else [a,b,a+1,b,b+1,a+1]
			for k in range(3 if i==N-1 else 6):
				var index: int = order[k]
				_center(points[index], colors[index])
	_vein(s,Vector2(0.,0.),Vector2(1.,0.),.014,.004,AMBER,48)
	_vein(s,Vector2(0.,1.),Vector2(1.,1.),.005,.002,LINEN,48)
	_vein(s,Vector2(0.,.32),Vector2(1.,.04),.010,.0025,REED,32)
	# Les nervures secondaires se ramifient avant d'atteindre les lobes dorés.
	for i in 3:
		var a := Vector2([.016,.226,.488][i],[.36,.257,.185][i])
		var b := Vector2([.29,.60,.85][i],1.)
		_vein(s,a,b,.009,.003,REED)
		for j in 3:
			var p := a.lerp(b,.23+.19*j)
			_vein(s,p,p+Vector2(.15,.077),.004,.0009,Color("d4d85a"),6)
			_vein(s,p,p+Vector2(.019,.22),.0035,.0009,Color("c7d264"),6)
	# Liseré brodé sous la traverse.
	_vein(s,Vector2(0.,.057),Vector2(.973,.057),.004,.0015,LINEN,32)

func _vein(s: float,a: Vector2,b: Vector2,r: float,t: float,dye: Color,n := 20) -> void:
	var prior := _sail(s,a.x,a.y)
	for k in n:
		var f := float(k+1)/n
		var point := a.lerp(b,f)
		var dest := _sail(s,point.x,point.y)
		_rod(prior,dest,lerpf(r,t,float(k)/n),lerpf(r,t,f),dye)
		prior = dest

func _harness(s: float) -> void:
	var at := Vector3(s*.169,.415,-.036)
	var joint := Vector3(s*.26,.595,-.116)
	var back := _sail(s,.49,.79)-Vector3.UP*.009
	var nose := _sail(s,.42,.0)-Vector3.UP*.008
	_rod(at,joint,.021,.015,STRAP)
	_rod(joint,back,.011,.009,STRAP)
	_rod(joint,nose,.010,.008,STRAP)
	_rod(joint.lerp(at,.21),joint.lerp(back,.04),.021,.02,REED)
	_rod(joint.lerp(back,.055),joint.lerp(back,.102),.014,.014,LINEN)
	_rod(at.lerp(joint,.38),at.lerp(joint,.53),.023,.022,AMBER)
	_rod(back.lerp(joint,.08),back,.017,.014,REED)
	_rod(nose.lerp(joint,.058),nose,.015,.017,REED)
	_rod(nose.lerp(back,.02),back,.012,.008,AMBER)
	var shoulder := Vector3(s*.118,.378,-.190)
	var sling := Vector3(s*.062,.368,-.225)
	_rod(at,shoulder,.018,.016,DARK)
	_rod(shoulder,sling,.017,.018,STRAP)
	_rod(sling,Vector3(0,.35,-.238),.019,.018,STRAP)
	_rod(shoulder.lerp(sling,.17),shoulder.lerp(sling,.34),.020,.020,REED)

func _center(v: Vector3,dye: Color) -> void:
	_tool.set_color(dye)
	_tool.add_vertex(v)

func _rod(a: Vector3,b: Vector3,r: float,t: float,dye: Color) -> void:
	var dir := (b-a).normalized()
	var axis := dir.cross(Vector3.UP if absf(dir.y)<.96 else Vector3.RIGHT).normalized()
	var n := 5 if r<.006 else 8
	var u := axis
	for i in n:
		var v := axis.rotated(dir,TAU*(i+1)/n)
		_center(a+u*r,dye)
		_center(b+u*t,dye)
		_center(a+v*r,dye)
		_center(b+u*t,dye)
		_center(b+v*t,dye)
		_center(a+v*r,dye)
		u = v
