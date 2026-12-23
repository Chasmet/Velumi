import bpy, math, random, os, json, sys
from mathutils import Vector
from mathutils.noise import noise_vector, noise
from math import sin, cos, pi
import numpy as np
OUT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
random.seed(317)
for subdir in ('glb','previews','src'):
 os.makedirs(os.path.join(OUT,subdir),exist_ok=True)

# Mesh assembler: authored, organically shaped surface geometry, per-vertex PBR base color,
# UVs for micro-normal detail, skin weights and welded individual surfaces.
class Model:
 def __init__(self,name):
  self.name=name; self.v=[]; self.f=[]; self.c=[]; self.uv=[]; self.fm=[]; self.w=[]; self.bones={}; self.materials=[]; self.mat_index={}
 def bone(self,name,head,tail,parent=None): self.bones[name]=(head,tail,parent)
 def mat(self,name,color,rough=.57,metal=0,emit=0,detail=None):
  if name in self.mat_index:return self.mat_index[name]
  m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes; p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
  # glTF exporter recognizes active COLOR_0; white factor keeps per-vertex colors.
  p.inputs['Base Color'].default_value=(1,1,1,1)
  if emit:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
  if detail:
   size=128; yy,xx=np.mgrid[0:size,0:size]; X=xx*2*pi/size;Y=yy*2*pi/size
   if detail=='bark': h=.55*np.sin(X*12+1.5*np.sin(Y*2)+.55*np.sin(Y*7))+.22*np.sin(X*29+Y*2)+.13*np.cos(X*19-Y*3)
   elif detail=='fur':h=.45*np.sin(X*25+Y*3+np.sin(Y*4))+.22*np.sin(X*39-Y*7)+.11*np.cos(Y*19+X*11)
   elif detail=='leaf':h=.55*np.cos(X*7+Y*5)+.2*np.sin(X*17-Y*10)+.1*np.cos(Y*27)
   else:h=.38*np.cos(X*9+Y*7)+.22*np.sin(X*16-Y*11)+.13*np.sin(Y*23)
   dx=np.roll(h,-1,axis=1)-np.roll(h,1,axis=1);dy=np.roll(h,-1,axis=0)-np.roll(h,1,axis=0);z=np.ones_like(dx)*1.6; nn=np.stack([-dx,-dy,z],axis=-1);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
   rgba=np.concatenate([(nn+1)/2,np.ones((size,size,1))],axis=2).astype('float32'); im=bpy.data.images.new(name+'_normal',width=size,height=size,alpha=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.ravel());im.pack();tex=n.new('ShaderNodeTexImage');tex.image=im;nt=n.new('ShaderNodeNormalMap');nt.inputs['Strength'].default_value=.45;m.node_tree.links.new(tex.outputs['Color'],nt.inputs['Color']);m.node_tree.links.new(nt.outputs['Normal'],p.inputs['Normal'])
  self.mat_index[name]=len(self.materials);self.materials.append(m);return len(self.materials)-1
 def point(self,p,col,uv,w):
  self.v.append(tuple(p));self.c.append(tuple(max(0,min(1,k)) for k in col)+(1,)); self.uv.append(uv); self.w.append(w if isinstance(w,dict) else ({w:1.} if w else {}));return len(self.v)-1
 def face(self,ids,m): self.f.append(ids);self.fm.append(m)
 def color(self,p,base,variation=.10,secondary=None,blend=0):
  n=noise(Vector(p)*11.3); n2=noise(Vector(p)*39.1); f=1+variation*(n*1.3+n2*.4)
  if secondary: base=tuple(a*(1-blend)+b*blend for a,b in zip(base,secondary))
  return tuple(x*f for x in base)
 def ellipsoid(self,center,scale,mat,base,bone=None,n=36,rings=22,irreg=.04,rot=0,secondary=None,blendfn=None):
  C=Vector(center);start=len(self.v);sx,sy,sz=scale
  # parametric lathe with nonperiodic sculpt perturbations and taper
  for j in range(rings+1):
   t=pi*j/rings; st=sin(t);ct=cos(t)
   for i in range(n):
    a=2*pi*i/n; x=sx*st*cos(a);y=sy*st*sin(a);z=sz*ct
    local=Vector((x,y,z)); d=noise((local+C)*9.2);local*=1+irreg*d
    q=Vector((local.x*cos(rot)+local.z*sin(rot),local.y,-local.x*sin(rot)+local.z*cos(rot)))+C
    blend=blendfn(t,a,q) if blendfn else 0;col=self.color(q,base,.25,secondary,max(0,min(1,blend)))
    self.point(q,col,(i/n,j/rings),bone)
  for j in range(rings):
   for i in range(n):
    a=start+j*n+i;b=start+j*n+(i+1)%n;c=b+n;d=a+n
    self.face((a,d,c,b),mat)
 def tube(self,pts,radii,mat,base,bone=None,n=16,sub=3,ridge=0,secondary=None,blendfn=None,weights=None):
  # Catmull-Rom spline gives continuous bending rather than primitive cylinders.
  P=[Vector(p) for p in pts];radii=[(r,r) if isinstance(r,(int,float)) else tuple(r) for r in radii]; samples=[]
  for k in range(len(P)-1):
   p0=P[max(k-1,0)];p1=P[k];p2=P[k+1];p3=P[min(k+2,len(P)-1)]
   for t in range(sub):
    u=t/sub;x=.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u*u*u);rr=tuple(radii[k][l]*(1-u)+radii[k+1][l]*u for l in range(2));samples.append((x,rr,k+u))
  samples.append((P[-1],radii[-1],len(P)-1));start=len(self.v); prev=None
  for j,(p,rr,k) in enumerate(samples):
   T=(samples[min(j+1,len(samples)-1)][0]-samples[max(j-1,0)][0]).normalized()
   A=T.cross(Vector((0,0,1))) if abs(T.z)<.87 else T.cross(Vector((0,1,0)));A.normalize()
   if prev is not None and A.dot(prev)<0:A=-A
   prev=A;B=T.cross(A).normalized()
   for i in range(n):
    a=2*pi*i/n; ripple=1+ridge*(.6*cos(a*7+j*.32)+.25*sin(a*13-j*.5))+.035*noise(p*10+Vector((cos(a),sin(a),j*.11)))
    q=p+A*(rr[0]*cos(a)*ripple)+B*(rr[1]*sin(a)*ripple);blend=blendfn(j/(len(samples)-1),a,q) if blendfn else 0;col=self.color(q,base,.28,secondary,max(0,min(1,blend)))
    w=weights(k) if weights else bone;self.point(q,col,(i/n,j/(len(samples)-1)),w)
  for j in range(len(samples)-1):
   for i in range(n):a=start+j*n+i;b=start+j*n+(i+1)%n;self.face((a,b,b+n,a+n),mat)
  # End caps with proper face winding.
  self.face(tuple(start+i for i in reversed(range(n))),mat);last=start+(len(samples)-1)*n;self.face(tuple(last+i for i in range(n)),mat)
 def leaf(self,base,tip,width,mat,color,bone=None,bend=.0,n=12,secondary=None):
  A=Vector(base);B=Vector(tip);D=B-A;side=D.cross(Vector((0,0,1)))
  if side.length<.05:side=D.cross(Vector((0,1,0)))
  side.normalize(); normal=side.cross(D).normalized();s=len(self.v)
  for j in range(n+1):
   t=j/n; p=A+D*t+normal*(sin(pi*t)*bend); w=width*(sin(pi*t)**.75)*(.9+.16*sin(t*pi*3));
   for k in range(5):
    u=(k-2)/2; q=p+side*(w*u)+normal*(.18*w*(1-abs(u))+.03*w*sin(t*16+u*5));blend=min(1,max(0,t*.7+abs(u)*.15));self.point(q,self.color(q,color,.28,secondary,blend),(t,(u+1)/2),bone)
  for j in range(n):
   for k in range(4):
    a=s+j*5+k;self.face((a,a+1,a+6,a+5),mat)
  # Double-sided leaf set on glTF materials.
 def build(self):
  # Ensure normals are consistent, retain UV and active vertex color.
  mesh=bpy.data.meshes.new(self.name+'_mesh');mesh.from_pydata(self.v,[],self.f);mesh.update(); obj=bpy.data.objects.new(self.name,mesh);bpy.context.collection.objects.link(obj)
  for m in self.materials:m.use_backface_culling=False;mesh.materials.append(m)
  for p,mi in zip(mesh.polygons,self.fm):p.material_index=mi;p.use_smooth=True
  colors=mesh.color_attributes.new(name='COL',type='BYTE_COLOR',domain='POINT');colors.data.foreach_set('color',np.asarray(self.c,dtype='float32').ravel());mesh.color_attributes.active_color=colors
  uv=mesh.uv_layers.new(name='UVMap');flat=[]
  for loop in mesh.loops:flat.extend(self.uv[loop.vertex_index])
  uv.data.foreach_set('uv',flat)
  bpy.context.view_layer.objects.active=obj;obj.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT'); obj.select_set(False)
  rig=None
  if self.bones:
   arm=bpy.data.armatures.new(self.name+'_Skeleton');rig=bpy.data.objects.new(self.name+'_Rig',arm);bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
   for name,(h,t,parent) in self.bones.items():
    b=arm.edit_bones.new(name);b.head=h;b.tail=t
    if parent:b.parent=arm.edit_bones[parent]
   bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False);obj.parent=rig;mod=obj.modifiers.new('Skin','ARMATURE');mod.object=rig
   groups={name:obj.vertex_groups.new(name=name) for name in self.bones}
   # Group weights by identical values for fast assignment.
   batches={}
   for i,ws in enumerate(self.w):
    for name,val in ws.items():
     if val>0:batches.setdefault((name,round(val,5)),[]).append(i)
   for (name,val),idx in batches.items():groups[name].add(idx,val,'REPLACE')
  return obj,rig

def action(rig,name,frames,fn):
 rig.animation_data_create();act=bpy.data.actions.new(name);rig.animation_data.action=act;act.use_fake_user=True
 for p in rig.pose.bones:p.rotation_mode='XYZ'
 for f in frames:
  for p in rig.pose.bones:p.rotation_euler=(0,0,0);p.location=(0,0,0);p.scale=(1,1,1)
  fn(rig.pose.bones,(f-frames[0])/(frames[-1]-frames[0]))
  for p in rig.pose.bones:
   p.keyframe_insert('rotation_euler',frame=f,group=p.name);p.keyframe_insert('location',frame=f,group=p.name);p.keyframe_insert('scale',frame=f,group=p.name)
 # Store all clips explicitly, selected by glTF exporter.
 rig.animation_data.action=None
 return act

def rotate(b,n,x=0,y=0,z=0):b[n].rotation_euler=(x,y,z)
def loc(b,n,x=0,y=0,z=0):b[n].location=(x,y,z)
def clear():
 bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode!='OBJECT' else None
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
 for im in list(bpy.data.images):
  if im.name!='Render Result':bpy.data.images.remove(im)

def hero():
 m=Model('VEL_H001_Velumi'); copper=(.44,.165,.055); warm=(.69,.36,.13); cream=(.73,.60,.39); green=(.10,.29,.12); gold=(.91,.54,.10); dark=(.037,.023,.014)
 F=m.mat('Copper fur',copper,.78,detail='fur');M=m.mat('Moss coat',green,.86,detail='fur');C=m.mat('Soft cream',cream,.77,detail='fur');L=m.mat('Living leaves',green,.48,detail='leaf');N=m.mat('Nose and claws',dark,.39);E=m.mat('Glossy eyes',dark,.14);I=m.mat('Amber iris',gold,.22,.05);G=m.mat('Seed light',gold,.35,emit=.8)
 m.bone('Root',(0,0,.4),(0,0,.63));m.bone('Spine',(0,.10,.55),(0,-.32,.68),'Root');m.bone('Head',(0,-.34,.72),(0,-.69,.92),'Spine');m.bone('Ear_L',(-.22,-.54,1.02),(-.42,-.49,1.44),'Head');m.bone('Ear_R',(.22,-.54,1.02),(.42,-.49,1.44),'Head');m.bone('Tail_A',(0,.46,.53),(0,.80,.62),'Root');m.bone('Tail_B',(0,.80,.62),(.14,1.05,.96),'Tail_A');m.bone('Tail_C',(.14,1.05,.96),(.18,.92,1.20),'Tail_B')
 for side,s in [('L',-1),('R',1)]:
  for limb,y,z in [('Front',-.31,.58),('Hind',.31,.55)]:
   a=(s*.20,y,z);b=(s*.22,y+(.03 if limb=='Front' else -.13),.27);c=(s*.24,y-.10,.095);m.bone(limb+'_'+side,a,b,'Spine' if limb=='Front' else 'Root');m.bone(limb+'Shin_'+side,b,c,limb+'_'+side);m.bone(limb+'Paw_'+side,c,(s*.24,y-.23,.07),limb+'Shin_'+side)
 m.ellipsoid((0,.055,.59),(.32,.54,.33),F,copper,'Root',48,28,.15,secondary=green,blendfn=lambda t,a,p:max(0,p.z-.6)*2.8)
 m.ellipsoid((0,-.29,.62),(.295,.30,.34),C,cream,'Spine',36,24,.10,secondary=copper,blendfn=lambda t,a,p:max(0,p.z-.63)*2)
 m.ellipsoid((0,-.57,.91),(.32,.31,.31),F,warm,'Head',48,30,.09,secondary=cream,blendfn=lambda t,a,p:max(0,-p.y-.53)*1.5+max(0,.84-p.z)*4)
 # Narrow fox-like muzzle, dark nostrils, separated cream cheek ruffs.
 m.ellipsoid((0,-.806,.82),(.16,.18,.115),C,cream,'Head',32,20,.06);m.ellipsoid((0,-.973,.845),(.071,.044,.036),N,(.075,.047,.035),'Head',24,16,.035)
 for s in [-1,1]:
  side='L' if s<0 else 'R';ear='Ear_'+side; x=s*.20
  # Sculpted cupped leaf ears, dark backside and amber veins.
  m.tube([(x,-.52,1.08),(s*.31,-.50,1.17),(s*.41,-.49,1.40),(s*.53,-.42,1.57)],[(.115,.072),(.13,.065),(.086,.035),(.004,.003)],L,green,ear,24,5,.05,secondary=gold,blendfn=lambda t,a,p:t*.42)
  m.leaf((x,-.585,1.085),(s*.51,-.47,1.54),.086,C,(.38,.22,.09),ear,.062,16,secondary=(.62,.45,.16))
  m.tube([(x,-.599,1.09),(s*.32,-.57,1.25),(s*.50,-.48,1.53)],[.012,.009,.001],L,(.62,.58,.21),ear,10,5)
  # inset black eyes / iris with black pupil and catchlight, visible eyelid contour
  m.ellipsoid((s*.193,-.784,.945),(.112,.055,.114),N,(.082,.041,.018),'Head',32,24,.025,rot=s*.18)
  m.ellipsoid((s*.194,-.820,.947),(.088,.037,.086),E,(.026,.018,.012),'Head',32,22,.012)
  m.ellipsoid((s*.192,-.854,.944),(.055,.016,.063),I,(.80,.44,.085),'Head',28,18,.01)
  m.ellipsoid((s*.188,-.867,.944),(.026,.010,.046),E,(.012,.009,.008),'Head',24,16,.01);m.ellipsoid((s*.17,-.875,.966),(.014,.007,.015),E,(.95,.87,.63),'Head',16,12,.0)
  # ear and cheek fur teardrop strands, taper organically in multiple lengths
  for i in range(9):
   a=i/8; x0=s*(.22+.055*sin(pi*a));z0=.82+.17*a;y=-.61-.065*a
   m.tube([(x0,y,z0),(x0+s*.045,y+.035,z0-.035),(x0+s*(.105+.022*sin(i)),y+.07,z0-.075)],[.045,.032,.002],F,warm,'Head',10,3,.12,secondary=cream,blendfn=lambda t,a,p:t*.65)
  for limb,y,z in [('Front',-.31,.58),('Hind',.31,.55)]:
   b=limb+'_'+side;sh=limb+'Shin_'+side;pa=limb+'Paw_'+side
   x=s*.205;k=(s*.22,y+(.03 if limb=='Front' else -.13),.27)
   m.tube([(x,y,z),(s*.225,y+.035,.45),k],[(.13,.14),(.115,.12),(.074,.077)],F,copper,b,22,5,.10)
   m.tube([k,(s*.23,y-.055,.17),(s*.24,y-.10,.095)],[(.078,.075),(.065,.067),(.076,.060)],F,warm,sh,18,4,.075,secondary=cream,blendfn=lambda t,a,p:t*.8)
   m.ellipsoid((s*.24,y-.15,.088),(.106,.145,.076),C,cream,pa,26,16,.07)
   for toe in [-1,0,1]:m.tube([(s*.24+toe*.045,y-.23,.082),(s*.24+toe*.045,y-.29,.069)],[.026,.002],N,dark,pa,10,3)
 # Body fur tufts and moss leaves laid in overlapping flowing rows.
 for i in range(50):
  a=random.uniform(-1.25,1.25);y=random.uniform(-.22,.47);x=.28*sin(a)*math.sqrt(max(.1,1-(y/.62)**2));z=.60+.30*cos(a)*math.sqrt(max(.1,1-(y/.62)**2));p=Vector((x,y,z));r=random.uniform(.075,.16);q=p+Vector((sin(a)*r*.60,r*.8,cos(a)*r*.55));m.tube([p,p.lerp(q,.55)+Vector((0,.0,.025)),q],[.033,.026,.002],M,green,'Root',8,3,.14,secondary=(.30,.40,.10),blendfn=lambda t,a,p:t*.7)
 for i in range(16):
  y=random.uniform(-.16,.41);a=random.uniform(-1,1);x=.21*sin(a);z=.83+.05*cos(a);m.leaf((x,y,z),(x+sin(a)*.09,y+.20,z+.05),.036,L,green,'Root',.03,7,secondary=(.44,.55,.13))
 # flexible articulated tail ending in a luminous original seed lantern
 m.tube([(0,.41,.58),(0,.64,.59),(0,.80,.68),(.14,1.02,.92),(.18,.93,1.18)],[(.145,.13),(.13,.115),(.11,.10),(.085,.075),(.065,.058)],F,copper,'Tail_A',28,7,.13,secondary=green,blendfn=lambda t,a,p:t*.84,weights=lambda k: {'Tail_A':max(0,min(1,2.4-k)), 'Tail_B':max(0,1-abs(k-2.8)), 'Tail_C':max(0,min(1,k-3.1))} if False else ({'Tail_A':1} if k<1.6 else {'Tail_A':1-(k-1.6)/.7,'Tail_B':(k-1.6)/.7} if k<2.3 else {'Tail_B':1} if k<3.0 else {'Tail_B':1-(k-3), 'Tail_C':k-3}))
 m.ellipsoid((.18,.92,1.25),(.12,.12,.17),G,(1,.56,.11),'Tail_C',30,20,.12,secondary=(.98,.83,.31),blendfn=lambda t,a,p:.4+.25*cos(a*6))
 for i in range(8):
  a=i*2*pi/8;m.leaf((.18,.92,1.10),(.18+.12*cos(a),.92+.12*sin(a),1.32),.040,L,(.17,.30,.07),'Tail_C',.045,9,secondary=gold)
 obj,rig=m.build()
 def cycle(p,t,amp=.32,speed=1):
  u=2*pi*t*speed; rotate(p,'Spine',.045*cos(u*2));rotate(p,'Head',.055*sin(u),0,.055*cos(u));rotate(p,'Tail_A',0,.1*sin(u),.28*sin(u)); rotate(p,'Tail_B',.16*cos(u),0,.16*sin(u+.7));rotate(p,'Tail_C',.1*sin(u+.6));
  for side,phase in [('L',0),('R',pi)]:
   for limb,off in [('Front',0),('Hind',pi)]:
    a=u+phase+off;rotate(p,limb+'_'+side,amp*sin(a));rotate(p,limb+'Shin_'+side,-amp*.62*max(0,sin(a)));rotate(p,limb+'Paw_'+side,amp*.22*cos(a));
   rotate(p,'Ear_'+side,.045*sin(u+phase),0,.07*cos(u+phase))
 action(rig,'Idle_Breathing',range(1,97,8),lambda p,t: (cycle(p,t,.015),p['Root'].scale.__setitem__(2,1+.012*sin(2*pi*t))))
 action(rig,'Walk',range(1,49,4),lambda p,t:cycle(p,t,.34))
 action(rig,'Run',range(1,33,4),lambda p,t:cycle(p,t,.61))
 def jump(p,t):
  h=sin(pi*t);rotate(p,'Spine',-.24*h);rotate(p,'Head',.16*h);rotate(p,'Tail_A',.4*h);loc(p,'Root',0,.26*h,0)
  for side in ['L','R']:
   for limb in ['Front','Hind']:rotate(p,limb+'_'+side,(-.63 if limb=='Front' else .51)*h);rotate(p,limb+'Shin_'+side,-.61*h)
 action(rig,'Jump_InPlace',range(1,41,4),jump)
 action(rig,'Swim',range(1,49,4),lambda p,t:(cycle(p,t,.47),rotate(p,'Spine',.12),rotate(p,'Tail_A',0,0,.48*sin(2*pi*t))))
 def glide(p,t):
  rotate(p,'Spine',.14);rotate(p,'Head',-.09);rotate(p,'Tail_A',0,0,.25*sin(2*pi*t));
  for side,s in [('L',-1),('R',1)]:
   rotate(p,'Front_'+side,-.65,0,s*.60);rotate(p,'Hind_'+side,.55,0,s*.34);rotate(p,'Ear_'+side,0,.12*sin(2*pi*t),s*.10)
 action(rig,'Glide_Pose',range(1,73,6),glide)
 return m,obj,rig

def bramor():
 m=Model('VEL_B001_Bramor'); bark=(.19,.084,.031); wood=(.34,.20,.08); moss=(.14,.28,.085); stone=(.22,.25,.19); gold=(.90,.44,.07)
 B=m.mat('Ancient bark',bark,.91,detail='bark');W=m.mat('Exposed wood',wood,.82,detail='bark');S=m.mat('Weathered stone',stone,.95,detail='stone');L=m.mat('Moss and leaves',moss,.72,detail='leaf');G=m.mat('Sap core',gold,.38,emit=1.5);D=m.mat('Dark crevices',(0,0,0),.9)
 m.bone('Root',(0,0,1.3),(0,0,2.1));m.bone('Torso',(0,0,1.8),(0,0,3.55),'Root');m.bone('Head',(0,-.1,3.34),(0,-.35,4.35),'Torso')
 for side,s in [('L',-1),('R',1)]:
  m.bone('Arm_'+side,(s*.75,0,3.35),(s*1.35,-.18,2.25),'Torso');m.bone('Forearm_'+side,(s*1.35,-.18,2.25),(s*1.61,-.39,.95),'Arm_'+side);m.bone('Hand_'+side,(s*1.61,-.39,.95),(s*1.64,-.51,.34),'Forearm_'+side);m.bone('Leg_'+side,(s*.5,0,1.85),(s*.66,.20,.82),'Root');m.bone('Foot_'+side,(s*.66,.20,.82),(s*.72,-.3,.15),'Leg_'+side)
 m.tube([(0,.1,1.25),(0,.05,1.75),(0,.10,2.45),(0,.07,3.2),(0,.02,3.58)],[(.58,.48),(.70,.56),(.83,.57),(.89,.46),(.48,.35)],B,bark,'Torso',48,10,.29,secondary=moss,blendfn=lambda t,a,p:.35+max(0,sin(a*8+t*4))*.29)
 # Layered plates, roots and rib shapes reveal glowing seed chamber in chest.
 m.ellipsoid((0,-.49,2.73),(.30,.19,.42),G,gold,'Torso',32,24,.24,secondary=(.95,.77,.24),blendfn=lambda t,a,p:.4+.25*cos(a*7))
 for s in [-1,1]:
  for i in range(7):
   z=1.7+i*.255;x=s*(.47+.12*sin(i*.7));m.tube([(s*.10,-.44,z-.12),(x,-.60,z),(s*.69,.03,z+.22)],[(.032,.04),(.13,.11),(.07,.08)],W,wood,'Torso',18,7,.25,secondary=moss,blendfn=lambda t,a,p:.35*t)
 m.ellipsoid((0,-.15,3.92),(.49,.43,.48),B,bark,'Head',42,30,.19,secondary=moss,blendfn=lambda t,a,p:.6*max(0,cos(t)))
 m.tube([(-.32,-.44,4.08),(0,-.57,4.23),(.32,-.44,4.08)],[(.075,.07),(.13,.12),(.075,.07)],W,wood,'Head',18,8,.27)
 for s in [-1,1]:
  m.ellipsoid((s*.19,-.52,3.96),(.129,.058,.084),D,(.022,.013,.008),'Head',24,16,.04);m.ellipsoid((s*.19,-.575,3.97),(.083,.022,.038),G,gold,'Head',24,16,.07)
  m.tube([(s*.13,-.54,3.74),(s*.27,-.49,3.68),(s*.36,-.35,3.75)],[.035,.035,.005],W,wood,'Head',12,4,.2)
  # expressive branched wooden crown
  for i in range(3):
   a=s*(.19+i*.13);pts=[(a,-.06,4.14),(a+s*.16,.07,4.56+i*.13),(a+s*.27,.17,4.91+i*.10)];m.tube(pts,[.094,.055,.005],W,wood,'Head',18,8,.30,secondary=moss,blendfn=lambda t,a,p:t*.46)
   m.tube([pts[1],(a+s*.34,-.04,4.61+i*.12),(a+s*.47,-.09,4.67+i*.13)],[.05,.034,.003],B,bark,'Head',14,5,.24)
  side='L' if s<0 else 'R';a='Arm_'+side;f='Forearm_'+side;h='Hand_'+side;leg='Leg_'+side;foot='Foot_'+side
  m.tube([(s*.58,.07,3.36),(s*.98,-.02,3.16),(s*1.28,-.16,2.59),(s*1.35,-.18,2.25)],[(.39,.35),(.44,.38),(.34,.27),(.29,.25)],B,bark,a,34,8,.26,secondary=moss,blendfn=lambda t,a,p:.22+.35*max(0,sin(a*6+t*3)))
  m.tube([(s*1.35,-.18,2.25),(s*1.58,-.34,1.72),(s*1.61,-.39,.95)],[(.29,.27),(.38,.28),(.25,.23)],B,bark,f,32,8,.29,secondary=moss,blendfn=lambda t,a,p:.28+.25*max(0,cos(a*7)))
  for i in range(5):
   x=s*(1.60+(i-2)*.105);y=-.39-.055*abs(i-2);m.tube([(s*1.61,-.39,.94),(x,y,.67),(x+s*.08,y-.16,.39),(x+s*.13,y-.30,.15)],[.13,.14,.08,.008],W,wood,h,16,6,.22,secondary=stone,blendfn=lambda t,a,p:t*.42)
  m.tube([(s*.48,.02,1.76),(s*.60,.16,1.28),(s*.66,.20,.82)],[(.36,.40),(.34,.30),(.25,.27)],B,bark,leg,28,8,.23,secondary=moss,blendfn=lambda t,a,p:.3)
  m.tube([(s*.66,.20,.82),(s*.72,.16,.38),(s*.72,-.16,.19)],[(.28,.27),(.33,.31),(.34,.18)],B,bark,foot,27,6,.24)
  for i in range(4):
   x=s*(.7+(i-1.5)*.16);m.tube([(s*.72,.05,.22),(x,-.32,.16),(x+s*.07,-.60,.07)],[.13,.09,.005],W,wood,foot,14,6,.26)
  # bark shingles and moss patches packed over shoulder and forearm
  for i in range(22):
   t=random.random();x=s*(.78+.78*t);y=random.uniform(-.28,.27);z=3.45-2.23*t;bn=a if t<.51 else f
   p=Vector((x,y,z));q=p+Vector((s*random.uniform(.13,.34),random.uniform(-.13,.18),random.uniform(.05,.35)));m.tube([p,p.lerp(q,.55),q],[.11,.075,.002],W,wood,bn,10,3,.38,secondary=moss,blendfn=lambda t,a,p:.6*t)
  for i in range(26):
   x=s*random.uniform(.48,1);y=random.uniform(-.25,.25);z=random.uniform(3.35,3.58);m.leaf((x,y,z),(x+s*random.uniform(.12,.28),y+random.uniform(-.24,.24),z+random.uniform(.15,.38)),random.uniform(.045,.11),L,moss,a,.04,9,secondary=(.37,.46,.12))
  # Vegetal cable wraps forearm, giving fine silhouette.
  pts=[(s*(1.36+.19*t+.24*cos(t*4*pi)),-.24-.15*t+.26*sin(t*4*pi),2.22-1.27*t) for t in [i/28 for i in range(29)]];m.tube(pts,[.035]*len(pts),L,moss,f,10,2,.08)
 for i in range(35):
  a=random.uniform(0,2*pi);r=random.uniform(.27,.48);p=(r*cos(a),.04+r*sin(a),4.15+random.uniform(.02,.18));q=(p[0]+.18*cos(a),p[1]+.18*sin(a),p[2]+random.uniform(.12,.28));m.leaf(p,q,random.uniform(.045,.092),L,moss,'Head',.05,9,secondary=(.48,.5,.13))
 obj,rig=m.build()
 def idle(p,t):u=2*pi*t;rotate(p,'Torso',.035*sin(u),0,.022*sin(u));rotate(p,'Head',.04*cos(u),0,.08*sin(u));rotate(p,'Arm_L',.06*cos(u),0,-.05*sin(u));rotate(p,'Arm_R',-.05*cos(u),0,.05*sin(u))
 def walk(p,t):idle(p,t);u=2*pi*t
 
 def stride(p,t):
  idle(p,t);u=2*pi*t
  for side,phase in [('L',0),('R',pi)]:rotate(p,'Leg_'+side,.35*sin(u+phase));rotate(p,'Foot_'+side,-.23*max(0,sin(u+phase)));rotate(p,'Arm_'+side,-.29*sin(u+phase));rotate(p,'Forearm_'+side,.20*cos(u+phase))
 def attack(p,t):
  h=sin(pi*t)**2;rotate(p,'Torso',-.26*h,0,.24*h);rotate(p,'Arm_R',-1.68*h,0,-.32*h);rotate(p,'Forearm_R',-.80*h);rotate(p,'Arm_L',.40*h);rotate(p,'Head',.18*h)
 def stun(p,t):
  h=sin(pi*t);rotate(p,'Torso',.28*h,0,.16*sin(4*pi*t)*h);rotate(p,'Head',-.22*h);rotate(p,'Arm_L',.38*h);rotate(p,'Arm_R',.38*h)
 action(rig,'Idle_Guardian',range(1,121,10),idle);action(rig,'Walk_Heavy',range(1,73,6),stride);action(rig,'Root_Slam',range(1,61,5),attack);action(rig,'Stagger',range(1,49,4),stun)
 return m,obj,rig

def moth():
 m=Model('VEL_F001_Luminelle'); brown=(.20,.10,.045); teal=(.055,.33,.32); copper=(.68,.22,.07); light=(.93,.75,.19)
 B=m.mat('Velvet body',brown,.76,detail='fur');W=m.mat('Iridescent wings',teal,.35,.17,detail='leaf');V=m.mat('Wing veins',copper,.47);G=m.mat('Photophore',light,.3,emit=1.3);E=m.mat('Compound eyes',(.04,.04,.03),.2)
 m.bone('Root',(0,0,.12),(0,-.23,.12));m.bone('Body',(0,.30,.12),(0,-.25,.15),'Root');m.bone('Wing_L',(-.045,-.02,.16),(-.78,-.19,.17),'Body');m.bone('Wing_R',(.045,-.02,.16),(.78,-.19,.17),'Body');m.bone('Antennae_L',(-.04,-.31,.16),(-.28,-.61,.39),'Body');m.bone('Antennae_R',(.04,-.31,.16),(.28,-.61,.39),'Body')
 m.tube([(0,.39,.11),(0,.25,.12),(0,.0,.13),(0,-.22,.15),(0,-.34,.16)],[(.04,.04),(.09,.08),(.12,.10),(.10,.092),(.05,.05)],B,brown,'Body',32,8,.13,secondary=copper,blendfn=lambda t,a,p:.25+.25*sin(t*29))
 m.ellipsoid((0,.29,.12),(.065,.105,.068),G,light,'Body',24,18,.08)
 for s in [-1,1]:
  side='L' if s<0 else 'R';b='Wing_'+side; a='Antennae_'+side
  m.ellipsoid((s*.073,-.27,.17),(.055,.055,.055),E,(.026,.061,.047),'Body',24,16,.12)
  m.tube([(s*.04,-.30,.20),(s*.12,-.45,.31),(s*.26,-.59,.39),(s*.28,-.67,.37)],[.014,.012,.007,.002],V,copper,a,12,6,.10)
  for i in range(7):
   p=(s*(.12+i*.02),-.45-i*.023,.30+i*.012);m.tube([p,(p[0]+s*.035,p[1]+.01,p[2]+.051)],[.006,.001],V,copper,a,8,2)
  # Unique wing design: continuous scalloped wing membranes with radial vein hierarchy and ocelli.
  for upper in [True,False]:
   origin=Vector((s*.055,-.05 if upper else .09,.17)); n=40; nr=15;start=len(m.v)
   def outline(a):
    rad=(.66 if upper else .43)*(sin(pi*a)**.65);x=s*(.13+rad*(1.0+.10*sin(a*pi*7)));y=(-.08-(.51 if upper else -.46)*a)+(.06 if not upper else 0);z=.16+.045*sin(pi*a)+.035*sin(a*5*pi);return Vector((x,y,z))
   for j in range(nr+1):
    r=j/nr
    for i in range(n+1):
     t=i/n;outer=outline(t);p=origin.lerp(outer,r);p.z+=.038*sin(pi*r)*sin(pi*t);band=.15+.55*max(0,sin(t*16+r*7))**5;col=tuple(teal[k]*(1-band)+copper[k]*band for k in range(3)); rim=max(0,(r-.86)/.14);col=tuple(col[k]*(1-rim*.75)+brown[k]*rim*.75 for k in range(3)); concent=math.sqrt(((t-.53)*2.8)**2+((r-.72)*2.0)**2);eye=.9 if .17<concent<.27 else (.9 if concent<.09 else 0);col=tuple(col[k]*(1-eye)+light[k]*eye for k in range(3));m.point(p,m.color(p,col,.20),(r,t),b)
   for j in range(nr):
    for i in range(n):k=start+j*(n+1)+i;m.face((k,k+1,k+n+2,k+n+1),W)
   for j in range(1,10):
    t=j/10;target=outline(t);m.tube([origin,origin.lerp(target,.42)+Vector((0,0,.026)),target],[.007,.004,.0015],V,copper,b,9,4)
   edge=[outline(i/25) for i in range(26)];m.tube(edge,[.008]*len(edge),V,brown,b,8,1)
  for i in range(3):
   y=-.12+i*.12;m.tube([(s*.065,y,.105),(s*.18,y+.04,.02),(s*.24,y-.025,-.03)],[.012,.007,.002],B,brown,'Body',9,4)
 obj,rig=m.build()
 def flap(p,t,amp=1.15,n=3):
  u=2*pi*t*n;rotate(p,'Wing_L',0,amp*sin(u),.09*cos(u));rotate(p,'Wing_R',0,-amp*sin(u),-.09*cos(u));rotate(p,'Antennae_L',.08*cos(u));rotate(p,'Antennae_R',.08*cos(u+.5));rotate(p,'Body',.035*cos(u))
 action(rig,'Flight_Hover',range(1,49,2),lambda p,t:flap(p,t));action(rig,'Flight_Glide',range(1,49,4),lambda p,t:flap(p,t,.16,1));action(rig,'Rest_Wings',range(1,73,6),lambda p,t:(rotate(p,'Wing_L',0,.20+.05*sin(2*pi*t)),rotate(p,'Wing_R',0,-.20-.05*sin(2*pi*t))))
 return m,obj,rig

def tree():
 m=Model('VEL_E001_Ancient_Root_Tree');wood=(.27,.13,.051);warm=(.40,.23,.095);moss=(.11,.28,.06);light=(.32,.47,.105)
 B=m.mat('Old woodland bark',wood,.92,detail='bark');W=m.mat('Root grain',warm,.87,detail='bark');L=m.mat('Canopy leaves',moss,.75,detail='leaf');M=m.mat('Moss',moss,.96,detail='fur')
 m.tube([(0,0,0),(.05,.04,.75),(-.15,.06,2.4),(.05,.10,4.5),(.34,.14,6.65),(.12,.28,8.4)],[(.83,.77),(.67,.62),(.53,.48),(.43,.39),(.26,.26),(.024,.024)],B,wood,None,48,12,.32,secondary=moss,blendfn=lambda t,a,p:(.38*(1-t)+.3*max(0,sin(a*6+t*11))))
 for i in range(9):
  a=i*2*pi/9+random.uniform(-.17,.17);r=random.uniform(1.7,2.5);m.tube([(0,0,1.1),(cos(a)*.59,sin(a)*.59,.52),(cos(a)*r*.60,sin(a)*r*.60,.18),(cos(a)*r,sin(a)*r,.015)],[(.27,.35),(.26,.23),(.15,.10),(.015,.009)],W,warm,None,22,9,.31,secondary=moss,blendfn=lambda t,a,p:.3+.3*t)
 for i in range(13):
  a=i*2*pi/13+.3*sin(i);z=random.uniform(4.0,7.3);r=random.uniform(1.6,2.45);p=Vector((0,.13,z));q=Vector((cos(a)*r*.58,sin(a)*r*.58,z+.45));target=Vector((cos(a)*r,sin(a)*r,z+random.uniform(.7,1.3)));m.tube([p,q,target],[(.21,.19),(.12,.11),(.011,.013)],B,wood,None,22,9,.29,secondary=moss,blendfn=lambda t,a,p:.34*t)
  for k in range(4):
   az=a+random.uniform(-.9,.9);end=target+Vector((cos(az)*random.uniform(.45,.86),sin(az)*random.uniform(.45,.86),random.uniform(-.15,.48)));m.tube([q,q.lerp(end,.55),end],[.05,.038,.004],W,warm,None,12,5,.25)
   for leaf in range(28):
    p=end+Vector((random.uniform(-.40,.40),random.uniform(-.40,.40),random.uniform(-.25,.25)));az=random.random()*2*pi;length=random.uniform(.22,.46);t=p+Vector((cos(az)*length,sin(az)*length,random.uniform(-.13,.23)));m.leaf(p,t,random.uniform(.055,.13),L,moss,None,.05,5,secondary=light)
 return m,*m.build()

def deer():
 m=Model('VEL_F002_Sylvandre'); chest=(.42,.19,.075);cream=(.73,.54,.30);dark=(.083,.054,.03);green=(.12,.28,.08);bronze=(.43,.30,.10);amber=(.8,.47,.08)
 F=m.mat('Warm russet coat',chest,.78,detail='fur');C=m.mat('Pale undercoat',cream,.82,detail='fur');H=m.mat('Hooves and nose',dark,.4);L=m.mat('Fern velvet',green,.57,detail='leaf');W=m.mat('Organic antler',bronze,.82,detail='bark');E=m.mat('Animal eye',dark,.12);I=m.mat('Eye iris',amber,.25)
 m.bone('Root',(0,.10,.9),(0,-.30,1.08));m.bone('Neck',(0,-.44,1.16),(0,-.70,1.57),'Root');m.bone('Head',(0,-.70,1.57),(0,-.94,1.55),'Neck');m.bone('Ear_L',(-.10,-.73,1.72),(-.32,-.57,1.84),'Head');m.bone('Ear_R',(.10,-.73,1.72),(.32,-.57,1.84),'Head');m.bone('Tail',(0,.62,1.09),(0,.80,1.19),'Root')
 m.ellipsoid((0,.07,1.02),(.245,.59,.32),F,chest,'Root',48,28,.085,secondary=cream,blendfn=lambda t,a,p:max(0,1.0-p.z)*2.4)
 m.tube([(0,-.40,1.07),(0,-.54,1.26),(0,-.67,1.49),(0,-.72,1.61)],[(.205,.18),(.16,.15),(.105,.111),(.098,.10)],F,chest,'Neck',36,9,.065,secondary=cream,blendfn=lambda t,a,p:max(0,-p.y-.50)*.5)
 m.ellipsoid((0,-.77,1.61),(.149,.242,.151),F,chest,'Head',42,26,.055,secondary=cream,blendfn=lambda t,a,p:max(0,1.62-p.z)*3.2)
 m.tube([(0,-.87,1.55),(0,-.99,1.51),(0,-1.075,1.53)],[(.105,.098),(.082,.071),(.062,.050)],C,cream,'Head',30,7,.045);m.ellipsoid((0,-1.086,1.546),(.07,.033,.037),H,dark,'Head',24,16,.035)
 for side,s in [('L',-1),('R',1)]:
  # deer eye inset in skull, with slim almond shape and dark nose stripe.
  m.ellipsoid((s*.125,-.835,1.638),(.047,.063,.056),E,(.026,.018,.012),'Head',30,20,.02);m.ellipsoid((s*.154,-.842,1.638),(.018,.034,.03),I,amber,'Head',26,18,.02);m.ellipsoid((s*.17,-.851,1.637),(.009,.013,.024),E,(.008,.006,.003),'Head',20,15,.01);m.ellipsoid((s*.176,-.852,1.651),(.004,.006,.007),E,(.95,.89,.73),'Head',12,10,0)
  ear='Ear_'+side;m.tube([(s*.10,-.69,1.735),(s*.22,-.62,1.785),(s*.33,-.55,1.84)],[(.055,.035),(.078,.039),(.004,.003)],F,chest,ear,24,7,.10);m.leaf((s*.12,-.73,1.74),(s*.32,-.56,1.836),.062,C,cream,ear,.025,12,secondary=(.34,.16,.08))
  # Branching fern antlers, shorter than adult stag to express a gentle woodland animal.
  main=[(s*.085,-.70,1.715),(s*.15,-.67,1.91),(s*.20,-.61,2.09),(s*.29,-.53,2.24)];m.tube(main,[.043,.032,.024,.004],W,bronze,'Head',18,7,.17,secondary=green,blendfn=lambda t,a,p:t*.3)
  for i in range(3):
   p=Vector(main[i+1]);q=p+Vector((s*(.15-.02*i),-.07,.10));m.tube([p,p.lerp(q,.6),q],[.022,.014,.002],W,bronze,'Head',12,4,.13)
   for k in range(4):
    p2=p.lerp(q,k/4);q2=p2+Vector((s*.08,(-1)**k*.09,.07));m.leaf(p2,q2,.023,L,green,'Head',.02,6,secondary=(.38,.50,.12))
  for limb,y in [('Front',-.35),('Hind',.42)]:
   a=(s*.16,y,1.02);b=(s*.17,y+(.065 if limb=='Hind' else -.025),.57);c=(s*.19,y+(.03 if limb=='Hind' else -.045),.23);d=(s*.19,y-.08,.09);bn=limb+'_'+side;sh=limb+'Shin_'+side;ft=limb+'Foot_'+side
   m.bone(bn,a,b,'Root');m.bone(sh,b,c,bn);m.bone(ft,c,d,sh)
   m.tube([a,(s*.186,y+.02,.86),b,(s*.18,y+.04,.41),c,d],[(.13,.14) if limb=='Hind' else (.09,.115),(.075,.085),(.043,.047),(.032,.035),(.032,.032),(.046,.044)],F,chest,bn,24,7,.065,secondary=dark,blendfn=lambda t,a,p:t*t*.78,weights=lambda k:({bn:1} if k<1.6 else {bn:1-(k-1.6)/.8,sh:(k-1.6)/.8} if k<2.4 else {sh:1} if k<3.6 else {sh:1-(k-3.6)/.8,ft:(k-3.6)/.8} if k<4.4 else {ft:1}));m.ellipsoid((s*.19,y-.09,.06),(.052,.073,.06),H,dark,ft,24,15,.045)
   m.tube([(s*.19,y-.149,.025),(s*.19,y-.149,.094)],[.006,.002],H,(.025,.018,.012),ft,8,2)
 # natural dorsal line and irregular dapple markings, small moss sprigs near back
 for i in range(17):
  for side,s in [('L',-1),('R',1)]:
   y=random.uniform(-.35,.49);z=random.uniform(1.11,1.25);x=s*.245*math.sqrt(max(.08,1-((y-.07)/.59)**2-((z-1.02)/.32)**2));m.ellipsoid((x,y,z),(.009,.020+random.random()*.013,.014+random.random()*.012),C,cream,'Root',12,8,.12)
 for i in range(13):
  y=random.uniform(-.15,.42);x=random.uniform(-.08,.08);m.leaf((x,y,1.30),(x+random.uniform(-.09,.09),y+.12,1.35),.026,L,green,'Root',.025,7,secondary=(.44,.50,.12))
 m.tube([(0,.60,1.08),(0,.72,1.16),(0,.86,1.18)],[(.068,.052),(.056,.045),(.002,.003)],C,cream,'Tail',20,7,.12,secondary=chest,blendfn=lambda t,a,p:t*.4)
 obj,rig=m.build()
 def idle(p,t):u=2*pi*t;rotate(p,'Neck',.025*sin(u));rotate(p,'Head',.055*sin(u),0,.072*cos(u));rotate(p,'Ear_L',0,0,.10*sin(u));rotate(p,'Ear_R',0,0,.08*cos(u));rotate(p,'Tail',.05*cos(u),0,.12*sin(u))
 def stride(p,t,amp):
  idle(p,t);u=2*pi*t
  for side,phase in [('L',0),('R',pi)]:
   for limb,off in [('Front',0),('Hind',pi)]:
    v=u+phase+off;rotate(p,limb+'_'+side,amp*sin(v));rotate(p,limb+'Shin_'+side,-amp*.6*max(0,sin(v)));rotate(p,limb+'Foot_'+side,.13*cos(v))
 def graze(p,t):
  h=sin(pi*t)**.65;rotate(p,'Neck',1.0*h);rotate(p,'Head',.36*h,0,.15*sin(t*4*pi)*h);rotate(p,'Tail',0,0,.22*sin(t*8*pi))
 action(rig,'Idle_Alert',range(1,97,8),idle);action(rig,'Walk',range(1,49,4),lambda p,t:stride(p,t,.29));action(rig,'Trot',range(1,33,4),lambda p,t:stride(p,t,.55));action(rig,'Graze',range(1,121,10),graze)
 return m,obj,rig

def export(m,obj,rig):
 path=os.path.join(OUT,'glb',m.name+'.glb');bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
 if rig:rig.select_set(True);bpy.context.view_layer.objects.active=rig
 else:bpy.context.view_layer.objects.active=obj
 for mat in m.materials:
  nodes=mat.node_tree.nodes;vc=nodes.new('ShaderNodeVertexColor');vc.layer_name='COL';mat.node_tree.links.new(vc.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
 # GLB built-in exporter; vertices, normal maps, skin and explicit action clips.
 bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_animations=bool(rig),export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True,export_apply=False,export_all_vertex_colors=False)
 # Reference render captures actual exported geometry at rest (not a concept image).
 for b in rig.pose.bones if rig else []:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
 bpy.context.view_layer.update();bpy.ops.object.select_all(action='DESELECT');
 coords=[Vector(v) for v in m.v];mn=Vector(tuple(min(v[i] for v in coords) for i in range(3)));mx=Vector(tuple(max(v[i] for v in coords) for i in range(3)));center=(mn+mx)*.5;size=max(mx-mn)
 # View-space color attribute preview: glTF exporter reads vertex colors; Blender material uses vertex color too.
 for mat in m.materials:
  nodes=mat.node_tree.nodes;vc=nodes.new('ShaderNodeVertexColor');vc.layer_name='COL';mat.node_tree.links.new(vc.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.resolution_x=600;scene.render.resolution_y=600;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.world.color=(.065,.065,.065);scene.view_settings.view_transform='AgX'
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add(location=center+Vector((.85,-1.62,.75))*size);cam=bpy.context.object;aim(cam,center);cam.data.type='ORTHO';cam.data.ortho_scale=size*1.35;scene.camera=cam
 for name,pos,pow,color,scale in [('Key',(-1.0,-2.0,2.5),130,(1,.87,.72),1.1),('Fill',(2,-.8,1.30),80,(.64,.81,1),1.8),('Rim',(0,2,2),155,(.85,1,.73),1.4)]:
  bpy.ops.object.light_add(type='AREA',location=center+Vector(pos)*size);o=bpy.context.object;o.name=name;o.data.energy=pow*size*size;o.data.color=color;o.data.shape='DISK';o.data.size=scale*size;aim(o,center)
 bpy.ops.mesh.primitive_plane_add(size=size*200,location=(center.x,center.y,mn.z-.03*size));floor=bpy.context.object;mat=bpy.data.materials.new('Studio preview only');mat.diffuse_color=(.047,.062,.047,1);floor.data.materials.append(mat)
 scene.render.filepath=os.path.join(OUT,'previews',m.name+'.png');bpy.ops.render.render(write_still=True)
 # Store editable native Blender source after render; preview lamps/plane included but not exported.
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'src',m.name+'.blend'),compress=True)
 # inspect exported GLB JSON without relying on filename
 import struct
 with open(path,'rb') as f:header=f.read(12);sizej,typ=struct.unpack('<II',f.read(8));data=json.loads(f.read(sizej))
 stats={'file':os.path.basename(path),'bytes':os.path.getsize(path),'vertices_authored':len(m.v),'triangles_exported':sum((data['accessors'][p['indices']]['count']//3) for mesh in data['meshes'] for p in mesh['primitives'] if 'indices' in p),'clips':[a.get('name') for a in data.get('animations',[])],'skin_count':len(data.get('skins',[])),'materials':len(data.get('materials',[])),'embedded_images':len(data.get('images',[])),'vertex_color':any('COLOR_0' in p['attributes'] for mesh in data['meshes'] for p in mesh['primitives']),'dimensions_m':[round(x,3) for x in mx-mn]}
 with open(os.path.join(OUT,'glb',m.name+'.json'),'w') as f:json.dump(stats,f,indent=2)
 print('VELUMI_STATS',json.dumps(stats),flush=True)

if __name__=='__main__':
 names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['hero','bramor','moth','tree','deer']
 for name in names:
  clear();bpy.context.scene.render.fps=24
  export(*globals()[name]())
