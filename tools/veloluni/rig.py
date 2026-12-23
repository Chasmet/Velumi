"""Veloluni: original geometry/image retained, new compact rig and animations.
All mesh attributes are losslessly retained; split indices to uint16, exact PNG re-encoding.
Source GLB required. Usage: python rig.py source.glb output.glb
"""
import sys,struct,json,hashlib,io,math,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
source=Path(sys.argv[1]);out=Path(sys.argv[2])
d=source.read_bytes();jslen=struct.unpack_from('<I',d,12)[0];original=json.loads(d[20:20+jslen]);binbuf=memoryview(d)[28+jslen:]
def readacc(i,typ,n):
 a=original['accessors'][i];v=original['bufferViews'][a['bufferView']];return np.frombuffer(binbuf,dtype=typ,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
P=readacc(0,'<f4',3);N=readacc(1,'<f4',3);UV=readacc(2,'<f4',2);F=readacc(3,'<u4',1).reshape(-1,3)
x,y,z=P.T;floor=float(y.min());scale=.80/float(y.max()-floor)
def S(a,b,p):
 t=np.clip((p-a)/(b-a),0,1);return t*t*(3-2*t)
names=[];parents={};pos={}
def bone(k,p,parent=None):
 names.append(k);pos[k]=np.asarray(p,dtype=float);parents[k]=parent;return k
bone('Root',[0,floor,0]);bone('Hips',[0,-.27,.015],'Root');bone('Spine',[0,-.15,.025],'Hips');bone('Chest',[0,.015,.035],'Spine');bone('Neck',[0,.13,.025],'Chest');bone('Head',[0,.245,.035],'Neck');bone('Satchel',[.14,-.15,.30],'Spine')
for s,side in [(-1,'L'),(1,'R')]:
 bone('Ear_'+side,[s*.18,.35,.075],'Head')
 bone('Shoulder_'+side,[s*.19,.027,.085],'Chest')
 bone('UpperArm_'+side,[s*.232,-.009,.095],'Shoulder_'+side)
 bone('Forearm_'+side,[s*.302,-.103,.125],'UpperArm_'+side)
 bone('Hand_'+side,[s*.333,-.197,.157],'Forearm_'+side)
 bone('Thigh_'+side,[s*.122,-.32,.08],'Hips')
 bone('Shin_'+side,[s*.127,-.404,.095],'Thigh_'+side)
 bone('Foot_'+side,[s*.135,-.472,.13],'Shin_'+side)
# Smooth volume masks; all duplicate seam positions get the same weights.
# Hair face is rigidly locked to skull above the neck transition.
weights=np.zeros((len(P),len(names)),dtype=np.float64)
def add(b,w):weights[:,names.index(b)]+=w
head=S(.09,.225,y);neck=S(.035,.145,y)*(1-head);chest=S(-.16,.025,y)*(1-head)*(1-neck);spine=S(-.32,-.13,y)*(1-head)*(1-neck)*(1-chest);hips=np.maximum(0,1-head-neck-chest-spine)
for k,v in [('Head',head),('Neck',neck),('Chest',chest),('Spine',spine),('Hips',hips)]:add(k,v)
def blend(mask,distribution):
 global weights
 weights*=1-mask[:,None]
 for k,v in distribution.items():add(k,mask*v)
# Bag is integrated into the torso artwork. Assign pouch forward surface a
# single attached satchel bone; strap remains torso-weighted.
bag=S(.05,.13,x)*S(.29,.335,z)*S(-.32,-.27,y)*S(-.03,-.12,y)
blend(bag*.92,{'Satchel':np.ones_like(x)})
for s,side in [(-1,'L'),(1,'R')]:
 xx=s*x
 # only the lateral arm silhouette, never the main wool torso/bag.
 # Smooth shoulder-to-arm transition and wool cuffs; hand remains stiff.
 arm=S(.195,.295,xx)*S(.105,.025,y)*S(-.305,-.225,y)*S(-.21,-.105,z)
 arm*=1-bag
 fore=S(-.045,-.145,y);hand=S(-.145,-.212,y)
 shoulder=(1-fore)*(1-hand)*S(.26,.20,xx)*.48
 up=(1-fore)*(1-hand)-shoulder
 blend(arm,{'Shoulder_'+side:shoulder,'UpperArm_'+side:up,'Forearm_'+side:fore*(1-hand),'Hand_'+side:hand})
 # Short feet are partially buried in the fleece. Do not bend the long
 # rear wool silhouette with the feet (visual fur silhouette is preserved).
 leg=S(-.35,-.445,y)*S(.02,.076,xx)*S(-.18,-.045,z)
 shin=S(-.36,-.448,y);foot=S(-.423,-.477,y)
 blend(leg,{'Thigh_'+side:(1-shin)*(1-foot),'Shin_'+side:shin*(1-foot),'Foot_'+side:foot})
 # Ears targeted very locally, leave the face untouched.
 ear=S(.13,.185,xx)*S(.275,.35,y)*S(.24,.13,xx)*S(-.075,.025,z)*S(.19,.105,z)*S(.48,.40,y)
 blend(ear*.92,{'Ear_'+side:np.ones_like(x)})
# choose four most influential weights, normalized byte weights that sum to exactly 255.
I=np.argsort(weights,axis=1)[:,-4:][:,::-1].astype(np.uint8)
W=np.take_along_axis(weights,I.astype(int),axis=1);W/=W.sum(1,keepdims=True)
wf=W*255;Q=np.floor(wf).astype(np.int32);remain=255-Q.sum(1);order=np.argsort(wf-Q,axis=1)[:,::-1]
for r in range(3):Q[np.arange(len(Q)),order[:,r]]+=(remain>r)
Q=Q.astype(np.uint8);assert np.all(Q.sum(1)==255)
print('bone influence counts',[(k,int(np.sum((I==i)&(Q>0)))) for i,k in enumerate(names)],flush=True)
# Encode original pixels exactly, using a fresh lossless PNG.
iv=original['bufferViews'][original['images'][0]['bufferView']];png=bytes(binbuf[iv['byteOffset']:iv['byteOffset']+iv['byteLength']])
im=Image.open(io.BytesIO(png));o=io.BytesIO();im.save(o,'PNG',optimize=True,compress_level=9);candidate=o.getvalue()
assert Image.open(io.BytesIO(candidate)).tobytes()==im.tobytes()
texture=min((png,candidate),key=len)
print('PNG exact',len(png),len(texture),im.size,flush=True)
# glTF building utilities. Original positions/normals/UVs remain bit-exact.
doc={'asset':{'version':'2.0','generator':'Sync 30 Numérique | Veloluni rig (source geometry preserved)'},'scene':0,'scenes':[{'nodes':[0],'name':'Veloluni'}],'nodes':[{'name':'Veloluni_0_80m','scale':[scale]*3,'translation':[0,-floor*scale,0],'children':[1,2]},{'name':'Veloluni_Mesh','mesh':0,'skin':0}],'meshes':[{'name':'Veloluni','primitives':[]}],'materials':original['materials'],'accessors':[],'bufferViews':[],'images':[],'textures':original['textures'],'skins':[],'animations':[],'extensionsUsed':original['extensionsUsed']}
if 'samplers' in original:doc['samplers']=original['samplers']
buf=bytearray()
def blob(data,target=None):
 while len(buf)%4:buf.append(0)
 v={'buffer':0,'byteOffset':len(buf),'byteLength':len(data)}
 if target:v['target']=target
 doc['bufferViews'].append(v);buf.extend(data);return len(doc['bufferViews'])-1
def acc(a,kind,dt='<f4',bounds=False,target=None,norm=False):
 a=np.ascontiguousarray(a,dtype=dt)
 assert np.all(np.isfinite(a))
 v={'bufferView':blob(a.tobytes(),target),'componentType':{'<f4':5126,'<u2':5123,'u1':5121,'<u4':5125}[dt],'count':len(a),'type':kind}
 if bounds:v.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
 if norm:v['normalized']=True
 doc['accessors'].append(v);return len(doc['accessors'])-1
for k in names:
 idx=len(doc['nodes']);p=pos[k];pa=parents[k]
 node={'name':k,'translation':(p-pos[pa] if pa else p).tolist()}
 if pa:doc['nodes'][2+names.index(pa)].setdefault('children',[]).append(idx)
 doc['nodes'].append(node)
bind=[]
for k in names:
 a=np.eye(4);a[:3,3]=-pos[k];bind.append(a.T.reshape(-1))
doc['skins']=[{'name':'Veloluni_Rig','joints':list(range(2,2+len(names))),'inverseBindMatrices':acc(bind,'MAT4'),'skeleton':2}]
doc['images']=[{'name':'Texture source RGBA 4096x2048 (pixels identiques)','bufferView':blob(texture),'mimeType':'image/png'}]
# preserve triangle order and winding; group contiguous triangles into index ranges
# with at most 65535 distinct vertices. Exact equality verified for all
# original per-corner render attributes.
splits=[];offset=0
while offset<len(F):
 lo,hi=offset+1,min(len(F),offset+130000)
 while lo<hi:
  mid=(lo+hi+1)//2
  if len(np.unique(F[offset:mid]))<=65535:lo=mid
  else:hi=mid-1
 f=F[offset:lo];ids,inverse=np.unique(f.ravel(),return_inverse=True)
 fidx=inverse.reshape(-1,3).astype('<u2');assert np.array_equal(ids[fidx],f)
 for a in [P,N,UV]:assert np.array_equal(a[ids[fidx]],a[f])
 attrs={'POSITION':acc(P[ids],'VEC3',bounds=True,target=34962),'NORMAL':acc(N[ids],'VEC3',target=34962),'TEXCOORD_0':acc(UV[ids],'VEC2',target=34962),'JOINTS_0':acc(I[ids],'VEC4','u1',target=34962),'WEIGHTS_0':acc(Q[ids],'VEC4','u1',target=34962,norm=True)}
 doc['meshes'][0]['primitives'].append({'attributes':attrs,'indices':acc(fidx.ravel(),'SCALAR','<u2',target=34963),'material':0,'mode':4})
 splits.append({'triangles':len(f),'vertices':len(ids)});offset=lo
print('splits',splits,flush=True)
# Movement library designed around the short-legged character. Pose clips share
# rest positions, preserving the original zero-pose silhouette. Locomotion in-place.
TAU=math.tau
def pose(clip,t):
 u=TAU*t;h=math.sin(math.pi*t)**2
 R={k:np.zeros(3) for k in names};D={k:np.zeros(3) for k in names};Sc={k:np.ones(3) for k in names}
 def r(k,a=0,b=0,c=0):R[k]=np.array([a,b,c])
 def addrot(k,a=0,b=0,c=0):R[k]+=np.array([a,b,c])
 def l(k,a=0,b=0,c=0):D[k]=np.array([a,b,c])
 def sc(k,a=1,b=1,c=1):Sc[k]=np.array([a,b,c])
 # tiny rhythmic breathing and relaxed felt ears; keep face stable and
 # bag sway gentle so the baked strap does not shear.
 sc('Chest',1+.012*math.sin(u),1+.008*math.sin(u),1+.018*math.sin(u))
 r('Spine',.009*math.sin(u));r('Head',.018*math.sin(u),.022*math.sin(u),.012*math.sin(u))
 r('Satchel',.022*math.sin(u),.018*math.sin(u),.025*math.sin(u))
 for s,side in [(-1,'L'),(1,'R')]:
  r('Ear_'+side,.035*math.sin(u+s),s*.022*math.sin(u),s*.025*math.sin(u))
  r('Shoulder_'+side,0,0,s*.012*math.sin(u));r('UpperArm_'+side,.02*math.sin(u+s));r('Forearm_'+side,-.015*math.sin(u+s));r('Hand_'+side,.03*math.sin(u+s))
 if clip in ('Walk','Walk_Cautious','Run','Sprint'):
  speed={'Walk':.37,'Walk_Cautious':.22,'Run':.58,'Sprint':.71}[clip]
  l('Hips',.014*math.sin(u),(.010 if speed<.4 else .026)*(1-math.cos(2*u)),0)
  r('Hips',.035*math.sin(u*2),0,.028*math.sin(u));r('Chest',(-.045 if speed<.4 else -.10),.07*math.sin(u),-.028*math.sin(u))
  r('Head',.025*math.sin(u),-.045*math.sin(u));r('Satchel',.07*math.sin(2*u),.025*math.sin(u),.05*math.sin(u))
  for s,side in [(-1,'L'),(1,'R')]:
   v=math.sin(u+s*math.pi/2);th=-speed*v;sh=.30*speed*max(v,0)
   r('Thigh_'+side,th);r('Shin_'+side,sh);r('Foot_'+side,-th-sh+.09*speed*min(0,v))
   r('UpperArm_'+side,.56*speed*v,0,s*.08);r('Forearm_'+side,-.13-.25*speed*max(0,-v),0,s*.06)
 if clip=='Jump':
  q=math.sin(math.pi*t);l('Root',0,.32*q*q,0);l('Hips',0,-.030*h,0)
  r('Hips',-.10*h);r('Chest',-.09*h);r('Head',.12*h)
  for s,side in [(-1,'L'),(1,'R')]:
   r('Thigh_'+side,-.46*h);r('Shin_'+side,.57*h);r('Foot_'+side,-.10*h);r('UpperArm_'+side,-.35*h,0,s*.67*h);r('Forearm_'+side,-.32*h)
 if clip=='Land':
  q=math.sin(math.pi*t)**2;l('Hips',0,-.09*q,0);r('Spine',.21*q);r('Head',-.12*q)
  for s,side in [(-1,'L'),(1,'R')]:r('Thigh_'+side,-.35*q);r('Shin_'+side,.53*q);r('Foot_'+side,-.18*q);r('UpperArm_'+side,-.22*q,0,s*.19*q)
 if clip in ('Crouch','Guard','Sneak'):
  l('Hips',0,-.065*h,0);r('Chest',.15*h);r('Head',-.09*h)
  for s,side in [(-1,'L'),(1,'R')]:
   q=math.sin(2*u+s*math.pi/2)*h if clip=='Sneak' else 0
   r('Thigh_'+side,-.25*h-.19*q);r('Shin_'+side,.37*h);r('Foot_'+side,-.12*h+.19*q);r('UpperArm_'+side,-.17*h,0,s*.23*h);r('Forearm_'+side,-(.68 if clip=='Guard' else .23)*h)
 if clip in ('Punch_Left','Punch_Right','Kick'):
  s= -1 if clip=='Punch_Left' else 1;side='L' if s==-1 else 'R'
  r('Hips',0,-s*.13*h,0);r('Chest',.12*h,s*.22*h,0);r('Head',-.07*h,-s*.08*h)
  if clip=='Kick':
   r('Thigh_'+side,-.72*h);r('Shin_'+side,.28*h);r('Foot_'+side,.13*h)
   for ss,si in [(-1,'L'),(1,'R')]:r('UpperArm_'+si,-.16*h,0,ss*.58*h)
  else:r('UpperArm_'+side,-1.02*h,0,s*.27*h);r('Forearm_'+side,-.19*h);r('Hand_'+side,-.10*h)
 if clip in ('Pick_Up','Interact','Carry'):
  l('Hips',0,-.055*h if clip=='Pick_Up' else 0,0);r('Spine',.28*h if clip=='Pick_Up' else .04*h);r('Head',.20*h if clip=='Pick_Up' else .02*h)
  for s,side in [(-1,'L'),(1,'R')]:
   r('UpperArm_'+side,-(.64 if clip=='Carry' else .80)*h,0,s*.16*h);r('Forearm_'+side,-.48*h);r('Hand_'+side,.12*h)
 if clip=='Wave':
  r('UpperArm_R',-.12*h,0,1.30*h);r('Forearm_R',-.32*h,0,.32*math.sin(3*u)*h);r('Hand_R',0,.12*math.sin(3*u)*h,.17*math.sin(3*u)*h);r('Head',.02*h,0,-.15*h)
 if clip=='Celebrate':
  l('Root',0,.10*h*(.5+.5*math.cos(3*u)),0);r('Head',-.13*h,0,.13*math.sin(2*u)*h)
  for s,side in [(-1,'L'),(1,'R')]:r('UpperArm_'+side,-.15*h,0,s*1.35*h);r('Forearm_'+side,-.20*h);r('Hand_'+side,.12*math.sin(2*u)*h)
 if clip=='Hurt':
  r('Chest',-.23*h,0,.24*math.sin(u)*h);r('Head',.17*h,0,.14*math.sin(u)*h);l('Root',0,0,-.07*h)
  for s,side in [(-1,'L'),(1,'R')]:r('UpperArm_'+side,.18*h,0,s*.35*h)
 if clip=='Sit_Rest':
  l('Hips',0,-.095*h,-.03*h);r('Spine',.14*h);r('Head',.06*h)
  for s,side in [(-1,'L'),(1,'R')]:r('Thigh_'+side,-.77*h);r('Shin_'+side,.40*h);r('Foot_'+side,.37*h);r('UpperArm_'+side,-.36*h,0,s*.11*h)
 if clip=='Swim':
  r('Root',-.73*h);l('Root',0,.16*h,0);r('Head',.18*h)
  for s,side in [(-1,'L'),(1,'R')]:
   v=math.sin(2*u+s*math.pi/2)*h;r('UpperArm_'+side,-.82*h+.26*v,0,s*.53*h);r('Forearm_'+side,-.30*h);r('Thigh_'+side,-.34*v);r('Shin_'+side,.27*max(v,0))
 if clip=='Climb':
  l('Root',0,.18*h,0);r('Chest',.12*h)
  for s,side in [(-1,'L'),(1,'R')]:
   v=math.sin(2*u+s*math.pi/2)*h;r('UpperArm_'+side,-1.05*h+.37*v,0,s*.28*h);r('Forearm_'+side,-.39*h);r('Thigh_'+side,-.35*h+.3*v);r('Shin_'+side,.34*h)
 if clip=='Look_Around':
  r('Head',.10*h,.55*math.sin(u)*h,.12*math.sin(2*u)*h);r('Neck',0,.12*math.sin(u)*h)
 if clip=='Dodge_Side':
  l('Root',.18*h,0,0);l('Hips',0,-.06*h,0);r('Hips',0,0,-.15*h);r('Chest',0,0,.13*h)
  for s,side in [(-1,'L'),(1,'R')]:r('Thigh_'+side,0,0,s*.18*h);r('Shin_'+side,.24*h);r('UpperArm_'+side,0,0,s*.28*h)
 return R,D,Sc
clips=[('Idle_Breathing',4),('Walk',1.25),('Walk_Cautious',1.7),('Run',.80),('Sprint',.65),('Jump',1.2),('Land',.7),('Crouch',2.2),('Sneak',1.8),('Guard',2.0),('Punch_Left',.72),('Punch_Right',.72),('Kick',.90),('Pick_Up',1.65),('Interact',1.4),('Carry',2.5),('Wave',2.6),('Celebrate',2.5),('Hurt',.85),('Sit_Rest',4.2),('Swim',2.3),('Climb',2.0),('Look_Around',3.3),('Dodge_Side',.85)]
for name,duration in clips:
 frames=np.linspace(0,1,round(duration*30)+1);an={'name':name,'channels':[],'samplers':[]};tim=acc(frames*duration,'SCALAR',bounds=True)
 poses=[pose(name,t) for t in frames]
 for n,prop in enumerate(['rotation','translation','scale']):
  for k in names:
   values=np.array([p[n][k] for p in poses])
   # Skip constant identity tracks. Non-identity stationary values are retained.
   if n==0:
    if np.max(abs(values))<1e-8:continue
    values=Rotation.from_euler('xyz',values).as_quat()
   elif n==1:
    if np.max(abs(values))<1e-8:continue
    values+=pos[k]-(pos[parents[k]] if parents[k] else 0)
   else:
    if np.max(abs(values-1))<1e-8:continue
   values[-1]=values[0]
   an['channels'].append({'sampler':len(an['samplers']),'target':{'node':2+names.index(k),'path':prop}})
   an['samplers'].append({'input':tim,'output':acc(values,'VEC4' if n==0 else 'VEC3'),'interpolation':'LINEAR'})
 doc['animations'].append(an)
doc['extras']={'authoring':'Sync 30 Numérique','source_sha256':hashlib.sha256(d).hexdigest(),'source_geometry':'exact attributes and winding preserved; identical RGBA texture pixels','height_m':.80,'notes':'In-place locomotion; vertical/root-offset clips require synchronization with gameplay physics. Facial texture is baked; eyes and mouth do not have independent morph targets.'}
while len(buf)%4:buf.append(0)
doc['buffers']=[{'byteLength':len(buf)}]
js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
out.parent.mkdir(exist_ok=True,parents=True);out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(js),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
report={'source':source.name,'source_sha256':hashlib.sha256(d).hexdigest(),'source_bytes':len(d),'output':out.name,'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'output_bytes':out.stat().st_size,'source_triangles':len(F),'output_triangles':sum(s['triangles'] for s in splits),'source_vertices':len(P),'output_vertices':sum(s['vertices'] for s in splits),'texture_dimensions':list(im.size),'source_png_bytes':len(png),'output_png_bytes':len(texture),'texture_rgba_equal':True,'exact_triangle_corner_attributes':True,'bone_count':len(names),'clips':clips,'height_m':.8,'split_surfaces':splits,'normalized_weight_sum_exact':True}
out.with_suffix('.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2),flush=True)
