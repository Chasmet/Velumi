extends RefCounted
## Chaque effet emploie une seule surface transparente. Les trajectoires et les
## traînées se calculent dans le shader, sans nœud individuel par étincelle.

const LUMEN := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add, fog_disabled, skip_vertex_transform;
uniform vec3 tint : source_color;
uniform float age : hint_range(0.0,1.0) = 0.0;
uniform int shape = 0;
uniform vec3 destination;
uniform float spin = 0.;
uniform float hand = 1.;
varying float strength;
varying float spark;

vec2 perpendicular(vec2 v) {
	return normalize(vec2(-v.y,v.x) + vec2(0.00001));
}

void vertex(){
	vec2 corner = UV*2.-1.;
	float u = UV.x;
	float t = age;
	strength = 1.;
	spark = 0.;
	if (shape == 0) {
		// Éclats projetés, gravité et bref éclat de contact.
		float r = UV2.x;
		float secs = t*.61;
		float a = spin + r*6.2831853;
		vec3 speed = vec3(cos(a)*VERTEX.x, VERTEX.y, sin(a)*VERTEX.x);
		vec3 center = speed*secs - vec3(0.,4.9*secs*secs,0.);
		vec3 p = (MODELVIEW_MATRIX*vec4(center,1.)).xyz;
		vec2 travel = (MODELVIEW_MATRIX*vec4(speed-vec3(0.,9.8*secs,0.),0.)).xy;
		vec2 right = perpendicular(travel);
		float life = 1.-smoothstep(.36+UV2.y*.30,.82+UV2.y*.18,t);
		float width = (.031+UV2.y*.039)*(.35+.65*life);
		float lengthwise = width*(1.4+min(2.4,length(travel)*.71));
		if (VERTEX.z>.5) {
			p = MODELVIEW_MATRIX[3].xyz;
			p.xy += corner*(.27+.41*t);
			strength = (1.-smoothstep(.01,.39,t))*.82;
			spark = 2.;
		} else {
			p.xy += right*corner.x*width+vec2(right.y,-right.x)*corner.y*lengthwise;
			strength=life*(.83+.17*sin(45.*t+spin+UV2.y*31.));
			spark = step(.67,UV2.y);
		}
		VERTEX = p;
	} else if (shape == 1) {
		// Croissant lancé depuis le poing vers l'avant local +Z.
		float wake = 1.-(1.-t)*(1.-t);
		float sweep = ((u-.5)*2.46+(wake-.54)*.59)*hand;
		float radius = .43+.70*smoothstep(0.,.48,t)+.025*t;
		float tilt = spin*sin(sweep)*radius;
		float tip = 1.-abs(2.*u-1.);
		float profile = sqrt(max(tip,0.));
		vec3 arc=vec3(sin(sweep)*radius,tilt+.098*sin(3.14159*u),.147+cos(sweep)*radius);
		vec2 tangent=(MODELVIEW_MATRIX*vec4(cos(sweep),spin*cos(sweep),-sin(sweep),0.)).xy;
		vec3 p=(MODELVIEW_MATRIX*vec4(arc,1.)).xyz;
		vec2 normal=perpendicular(tangent);
		p.xy += normal*corner.y*mix(.04,.193,profile)*(1.-.49*t);
		VERTEX=p;
		strength=(1.-smoothstep(.43,1.,t))*smoothstep(0.,.09,tip);
	} else {
		// Tresse lumineuse orientée vers la caméra, même sur une visée verticale.
		vec3 axis = (MODELVIEW_MATRIX*vec4(destination,0.)).xyz;
		vec3 p = MODELVIEW_MATRIX[3].xyz + u*axis;
		vec2 normal = perpendicular(axis.xy);
		float bend = sin(u*3.14159);
		p.xy += normal*(.020*bend*sin(11.*u-t*7.) + corner.y*(.117+.043*t));
		VERTEX=p;
		strength = 1. - smoothstep(.44,1.,t);
	}
}

void fragment(){
	vec2 q = UV*2.-1.;
	float t = age;
	float u = UV.x;
	float hot = 0.;
	float glow = 0.;
	if (shape == 0) {
		float d = dot(q,q);
		float flare = abs(q.x*q.y);
		float mask = max(0.,1.-d);
		hot = max(0.,1.-(abs(q.x)*3.1+abs(q.y)*1.46));
		glow = mask*mask*.48;
		if(spark>.5){
			float rays = max(0.,1.-flare*18.)*mask*mask;
			hot += rays*.70;
			glow += .28*mask;
		}
		if(spark>1.5){
			hot *= .6;
			glow += .28*mask*mask;
		}
	} else if (shape == 1) {
		float wave = sin(9.42*u-5.*t);
		float v = q.y + .20;
		float reveal = 1.-smoothstep(-.07,.15,u-t*2.7);
		float dissolve = smoothstep(-.26,.08,u-(t-.53)*1.72);
		float strip = 1.-smoothstep(0.,.137,abs(v));
		float edge = 1.-smoothstep(.01,.063,abs(v-.42-.123*wave));
		float inner = 1.-smoothstep(.01,.045,abs(v+.31-.075*wave));
		float lane = max(0.,1.-abs(v+min(0.,v)*.96));
		float front=1.-smoothstep(.0,.17,abs(u-t*2.4));
		hot = strip*.98+edge*.42+inner*.23+front*lane*.76;
		glow = .84*lane*lane+edge*.27+inner*.24;
		hot *= reveal*dissolve;
		glow *= reveal*dissolve;
	} else {
		float twist = sin(u*17.9-10.*t)*sin(u*3.14159);
		float v = abs(q.y);
		float helix=1.-smoothstep(.01,.11,abs(v-abs(twist)*.59));
		float shimmer=1.-smoothstep(.01,.16,abs(u-t*1.41));
		float envelope = smoothstep(0.,.042,u)*smoothstep(0.,.042,1.-u);
		shimmer *= (1.-v)*(1.-v);
		hot = (1.-smoothstep(.014,.152,v))*.94+helix*.27;
		glow = (1.-v)*(1.-v)*(.68+shimmer)+helix*.39;
		hot *= envelope;
		glow *= envelope;
	}
	ALBEDO = tint*(glow+hot*.58)+vec3(1.,.98,.91)*hot*.86;
	ALPHA = strength;
}
"""

static var _shader: Shader
static var _ribbon: ArrayMesh
static var _showers := {}
static var _rng := RandomNumberGenerator.new()

static func _surface(points: PackedVector3Array, coords: PackedVector2Array, seeds: PackedVector2Array, indices: PackedInt32Array) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = points
	a[Mesh.ARRAY_TEX_UV] = coords
	a[Mesh.ARRAY_TEX_UV2] = seeds
	a[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	return mesh

static func _strip() -> ArrayMesh:
	if _ribbon:
		return _ribbon
	var points := PackedVector3Array()
	var coords := PackedVector2Array()
	var indices := PackedInt32Array()
	for i in 49:
		var s := float(i)/48.
		for j in 2:
			points.append(Vector3(s,j,0.))
			coords.append(Vector2(s,j))
		if i:
			var k := i*2
			indices.append_array(PackedInt32Array([k-2,k-1,k,k,k-1,k+1]))
	_ribbon = _surface(points,coords,coords,indices)
	return _ribbon

static func _shards(amount: int) -> ArrayMesh:
	var count := clampi(amount,1,48)
	if _showers.has(count):
		return _showers[count]
	var points := PackedVector3Array()
	var coords := PackedVector2Array()
	var seeds := PackedVector2Array()
	var indices := PackedInt32Array()
	for i in count+1:
		var k := points.size()
		var speed := Vector3(_rng.randf_range(.62,2.38),_rng.randf_range(.56,3.18),0.) if i else Vector3.BACK
		var seed_value := Vector2((i+_rng.randf_range(-.35,.35))/count,_rng.randf())
		for j in 4:
			points.append(speed)
			seeds.append(seed_value)
			coords.append(Vector2(j%2,j>>1))
		indices.append_array(PackedInt32Array([k,k+1,k+2,k+2,k+1,k+3]))
	var mesh := _surface(points,coords,seeds,indices)
	_showers[count] = mesh
	return mesh

static func _emit(world: Node3D, at: Vector3, hue: Color, mesh: ArrayMesh, shape: int, duration: float, angle: float, spin: float, hand: float, target: Vector3) -> void:
	if not is_instance_valid(world) or not world.is_inside_tree() or world.is_queued_for_deletion():
		return
	if not _shader:
		_shader = Shader.new()
		_shader.code = LUMEN
	var material := ShaderMaterial.new()
	material.shader = _shader
	material.set_shader_parameter("shape",shape)
	material.set_shader_parameter("tint",hue)
	material.set_shader_parameter("spin",spin)
	material.set_shader_parameter("hand",hand)
	material.set_shader_parameter("destination",target)
	var effect := MeshInstance3D.new()
	effect.name = ["Eclats","Sillage","Lien"][shape]
	effect.mesh = mesh
	effect.material_override = material
	effect.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	effect.custom_aabb = AABB(-Vector3.ONE*1.8,Vector3.ONE*3.6).expand(target).grow(.24)
	effect.position = at
	effect.rotation.y = angle
	world.add_child(effect)
	var tw := effect.create_tween()
	tw.tween_method(func(t: float): material.set_shader_parameter("age",t), 0.0, 1.0, duration)
	tw.tween_callback(effect.queue_free)

func burst(world, pos: Vector3, hue: Color, amount: int = 12) -> void:
	_emit(world,pos,hue,_shards(amount),0,.61,0.,_rng.randf()*TAU,1.,Vector3.ZERO)

func slash(world, pos: Vector3, angle: float, combo: int, hue: Color) -> void:
	var hand := -1. if combo==1 else 1.
	var incline := .083 if combo==0 else .307*hand
	_emit(world,pos,hue,_strip(),1,.29,angle,incline,hand,Vector3.ZERO)

func beam(world, from: Vector3, to: Vector3, hue: Color) -> void:
	if from.distance_squared_to(to)<.00001:
		return
	_emit(world,from,hue,_strip(),2,.22,0.,0.,1.,to-from)
