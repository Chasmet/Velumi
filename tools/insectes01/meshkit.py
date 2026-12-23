"""Velumi · Éclat de sève | original textured, skinned model | Sync 30 Numérique"""
import os,json,struct,itertools,math
from pathlib import Path
from math import *
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline, PchipInterpolator
from functools import lru_cache

def V(x):return np.array(x,float)
def norm(x):return x/max(1e-10,np.linalg.norm(x))
def xyz(p):return V(p)[...,[0,2,1]]*V([1,1,-1])
def sat(t):return min(1.,max(0.,t))
def S(a,b,x):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
@lru_cache(None)
def C(h):
 c=V([int(h[i:i+2],16)/255 for i in [0,2,4]])
 return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def col(c):return C(c) if isinstance(c,str) else c
def mix(a,b,t):return col(a)*(1-sat(t))+col(b)*sat(t)
def pal(stops,t):
 for (a,x),(b,y) in zip(stops,stops[1:]):
  if t<=b:return mix(x,y,S(a,b,t))
 return col(stops[-1][1])
def W(a,b,t):
 if a==b:return {a:1}
 t=sat(t);return {a:1-t,b:t}
bones={}
def bone(k,h,p=None):bones[k]=(V(h),p);return k
class Group:
 def __init__(self):self.p=[];self.c=[];self.uv=[];self.w=[];self.faces=[];self.seams=[]
 def pt(self,p,c,uv,w):
  self.p.append(np.array(p));self.c.append(col(c));self.uv.append(uv);self.w.append({w:1} if isinstance(w,str) else w);return len(self.p)-1
 def tri(self,a,b,c):self.faces.append((a,b,c))
 def quad(self,a,b,c,d,rev=False):
  if rev:a,b,c,d=d,c,b,a
  self.tri(a,b,c);self.tri(a,c,d)
 def grid(self,n,m,fn,rev=False,loop=False):
  if m==0 or n==0:raise ValueError((n,m))
  start=len(self.p)
  for j in range(m+1):
   for i in range(n+1):
    p,c,uv,w=fn(i/n,j/m); self.pt(p,c,uv,w)
    if i and j:
     a=start+(j-1)*(n+1)+i-1
     self.quad(a,a+1,a+n+2,a+n+1,rev)
   if loop:self.seams.append((len(self.p)-1-n,len(self.p)-1))
gs=defaultdict(Group)
def tube(P,R,c,w='Head',mat='fur',n=10,m=7,axis=(1,0,0),twist=0,repeat=1):
 if n<=12:n=max(5,n-2);m=max(4,round(.78*m))
 pts=V(P); radii=np.array([[r,r] if np.isscalar(r) else r for r in R]);T=np.linspace(0,1,len(pts))
 path=CubicSpline(T,pts,bc_type='natural'); widths=PchipInterpolator(T,radii)
 U=np.linspace(0,1,m+1);q=path(U); tang=path(U,1);rad=widths(U)
 ax=V(axis);axes=[]
 for j in range(m+1):
  z=norm(tang[j]);ax=ax-z*ax.dot(z)
  if np.linalg.norm(ax)<.0001:ax=np.cross(z,V((0,0,1)) if abs(z[2])<.9 else V((0,1,0)))
  ax=norm(ax);ay=np.cross(z,ax);axes.append((ax,ay))
 def fn(u,t):
  a=u*tau+twist*t;j=round(m*t);vx,vy=axes[j]
  p=q[j]+rad[j,0]*cos(a)*vx+rad[j,1]*sin(a)*vy
  return p,c(t,a,p) if callable(c) else c,(u*repeat,1-t*repeat),w(t) if callable(w) else w
 gs[mat].grid(n,m,fn,False,True)
def pearl(center,r,c,w='Head',mat='ink',n=12,m=7,fun=None):
 def f(u,t):
  a=u*tau;b=pi*(t-.5);v=V([cos(a)*cos(b),sin(a)*cos(b),sin(b)])
  if fun is not None:v=fun(v)
  p=V(center)+V(r)*v
  return p,c(t,a,p) if callable(c) else c,(u,t),w
 gs[mat].grid(max(6,round(n*.84)),max(4,round(m*.85)),f,False,True)
def line(pts,r,c,w='Head',mat='ink',n=6,m=10):
 tube(pts,[.0001]+[r]*(len(pts)-2)+[.0001],c,w,mat,n,m)
def leaf(p,q,wid,bend,axis,c1,c2,bone,vein=True,mat='fabric',m=9):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*np.dot(axis,d)/d.dot(d));nor=norm(np.cross(ax,d))
 def pos(u,t):
  a=sin(pi*t)**.82*(1.15-.35*t);return p+d*t+sin(pi*t)*bend+wid*a*(ax*u+nor*(.29*(1-abs(u))-.23*u*u))
 def fn(u,t):
  v=2*u-1;cc=mix(c1,c2,.8*t+.16*abs(v));return pos(v,t),cc*(1.15 if u==.5 else .93),(u,1-t),bone
 gs[mat].grid(4,m,fn)
 if vein:
  line([pos(0,t)+nor*.0008 for t in [.015,.20,.53,.80,.97]],wid*.047,mix(c2,'ffce72',.43),bone,'trim',5,8)

def save(asset_name,M,clips,pose):
 name=asset_name
 doc={'asset':{'version':'2.0','generator':'Sync 30 Numérique | Velumi 2.0','copyright':'Sync 30 Numérique'},'scene':0,'scenes':[{'nodes':[0,1],'name':name}],'nodes':[{'name':name,'skin':0,'mesh':0}],'meshes':[{'name':name,'primitives':[]}],'materials':[],'accessors':[],'bufferViews':[],'images':[],'textures':[],'animations':[]}
 buf=bytearray()
 def blob(data,target=None):
  while len(buf)%4:buf.append(0)
  b={'buffer':0,'byteLength':len(data),'byteOffset':len(buf)}
  if target:b['target']=target
  doc['bufferViews'].append(b);buf.extend(data);return len(doc['bufferViews'])-1
 def acc(a,tp,dt='<f4',bounds=False,target=None,normed=False):
  a=np.ascontiguousarray(a,dtype=dt)
  assert np.all(np.isfinite(a))
  k={'bufferView':blob(a.tobytes(),target),'count':len(a),'componentType':{'<f4':5126,'<u2':5123,'u1':5121,'<u4':5125}[dt],'type':tp}
  if bounds:k.update(min=a.reshape(len(a),-1).min(axis=0).tolist(),max=a.reshape(len(a),-1).max(axis=0).tolist())
  if normed:k['normalized']=True
  doc['accessors'].append(k);return len(doc['accessors'])-1
 images={}
 for k in sorted({v[3] for v in M.values() if v[3]}):
  i=len(doc['images']);doc['images'].append(dict(name=k,bufferView=blob(Path(k+'.jpg').read_bytes()),mimeType='image/jpeg'));doc['textures'].append(dict(source=i));images[k]=i
 names=list(bones); bind=[]
 for name,(p,parent) in bones.items():
  offset=xyz(p-(bones[parent][0] if parent else V([0,0,0])))
  if parent:doc['nodes'][1+names.index(parent)].setdefault('children',[]).append(len(doc['nodes']))
  doc['nodes'].append(dict(name=name,translation=offset.tolist()))
  a=np.eye(4);a[:3,3]=-xyz(p);bind.append(a.T.reshape(-1))
 doc['skins']=[dict(name=asset_name+'_Rig',joints=list(range(1,1+len(names))),inverseBindMatrices=acc(bind,'MAT4'),skeleton=1)]
 tris=verts=0
 for mat,g in gs.items():
  title,rough,metal,texture,emission=M[mat]
  pbr=dict(metallicFactor=metal,roughnessFactor=rough)
  if texture:pbr['baseColorTexture']={'index':images[texture]}
  m={'name':title,'pbrMetallicRoughness':pbr,'doubleSided':True}
  if emission:m['emissiveFactor']=emission
  if mat=='membrane':m['alphaMode']='BLEND';m['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,.31]
  doc['materials'].append(m)
  X=xyz(g.p);F=np.array(g.faces);N=np.zeros_like(X);A,B,D=X[F].transpose(1,0,2);fn=np.cross(B-A,D-A);good=np.linalg.norm(fn,axis=1)>1.e-12;fn=fn[good];F=F[good]
  for indices in F.T:np.add.at(N,indices,fn)
  for a,b in g.seams:N[a]=N[b]=N[a]+N[b]
  length=np.linalg.norm(N,axis=1);N[length<1e-14]=[0,1,0];N/=np.linalg.norm(N,axis=1)[:,None]
  J=np.zeros((len(X),4),dtype='u1');weights=np.zeros(J.shape,float)
  for j,ws in enumerate(g.w):
   items=sorted([(wtv,names.index(b)) for b,wtv in ws.items() if wtv>1.e-6],reverse=True)[:4]
   for k,(wtv,i) in enumerate(items):J[j,k]=i;weights[j,k]=wtv
  weights/=weights.sum(axis=1)[:,None]
  # glTF uses top-left corner as texture origin.
  uv=np.array(g.uv);uv[:,1]=1-uv[:,1]
  attrs={'POSITION':acc(X,'VEC3',bounds=True,target=34962),'NORMAL':acc(N,'VEC3',target=34962),'JOINTS_0':acc(J,'VEC4','u1',target=34962),'WEIGHTS_0':acc(weights,'VEC4',target=34962)}
  if texture:attrs['TEXCOORD_0']=acc(uv,'VEC2',target=34962)
  if True:attrs['COLOR_0']=acc(np.rint(np.clip(np.column_stack([g.c,np.ones(len(X))]),0,1)*65535),'VEC4','<u2',target=34962,normed=True)
  doc['meshes'][0]['primitives'].append(dict(attributes=attrs,indices=acc(F.ravel(),'SCALAR','<u2',target=34963),material=len(doc['materials'])-1))
  tris+=len(F);verts+=len(X)
 print('Mesh',tris,verts,len(bones),flush=True)
 for key,duration in clips:
  t=np.linspace(0,1,round(duration*30)+1);an={'name':key,'channels':[],'samplers':[]};tim=acc(t*duration,'SCALAR',bounds=True)
  frames=[pose(key,v) for v in t]
  for n,prop in enumerate(['rotation','translation','scale']):
   for b in frames[0][n]:
    values=np.array([p[n][b] for p in frames])
    if n==0:values=Rotation.from_rotvec(values).as_quat()
    values[-1]=values[0]
    an['channels'].append({'sampler':len(an['samplers']),'target':{'node':1+names.index(b),'path':prop}})
    an['samplers'].append({'input':tim,'output':acc(values,'VEC4' if n==0 else 'VEC3'),'interpolation':'LINEAR'})
  doc['animations'].append(an)
 while len(buf)%4:buf.append(0)
 doc['buffers']=[{'byteLength':len(buf)}]
 js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
 js+=b' '*(-len(js)%4)
 out=Path(asset_name+'.glb')
 out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(js),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
 print(out,out.stat().st_size)
