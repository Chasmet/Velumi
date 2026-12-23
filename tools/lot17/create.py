"""Original modular environment set for Velumi; meters, Z-up authoring, glTF Y-up."""
from pathlib import Path
import sys, random, math, struct,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lot02'))
from meshkit import *
from PIL import Image
from scipy.ndimage import gaussian_filter
ROOT='Root'
M={
 'stone':('Pierre calcaire patinée',.95,0,'stone',None),
 'rock':('Roche érodée',.94,0,'stone',None),
 'soil':('Terre et gravier',.99,0,'stone',None),
 'moss':('Mousse forestière',.93,0,'leaf',None),
 'wood':('Bois vieilli',.88,0,'bark',None),
 'roof':('Bardeaux de cèdre',.88,0,'bark',None),
 'plaster':('Enduit rustique',.94,0,'stone',None),
 'metal':('Fer patiné',.52,.62,'stone',None),
 'rope':('Corde de chanvre',.88,0,'bark',None),
 'water':('Eau stylisée',.47,.0,None,None),
 'gem':('Cristal mystique',.39,.12,None,[.16,.5,.31]),
 'glass':('Verre ambré',.37,.0,None,[.52,.21,.045]),
}
rng=random.Random(12)
def colj(a,b): return mix(a,b,rng.uniform(.10,.85))
def face(points,mat,c):
 g=gs[mat];i=len(g.p)
 for k,p in enumerate(points):g.pt(p,c if not callable(c) else c(k),[(0,0),(1,0),(1,1),(0,1)][k%4],ROOT)
 if len(points)==3:g.tri(i,i+1,i+2)
 else:
  for k in range(1,len(points)-1):g.tri(i,i+k,i+k+1)
def block(p,size,mat='stone',c='8b8777',yaw=0,pitch=0,bevel=.10):
 """Beveled, flat-faced cuboid; rotation around Z and local X."""
 x,y,z=V(size)/2; b=min(x,y,z)*bevel
 ring=lambda xx,yy:[(xx-b,-yy),(xx,-yy+b),(xx,yy-b),(xx-b,yy),(-xx+b,yy),(-xx,yy-b),(-xx,-yy+b),(-xx+b,-yy)]
 R=Rotation.from_euler('zx',[yaw,pitch]).as_matrix();p=V(p)
 rings=[]
 for zz,sh in [(-z,b),(-z+b,0),(z-b,0),(z,b)]:
  rings.append([p+R@V([u,v,zz]) for u,v in ring(x-sh,y-sh)])
 for j in range(3):
  for i in range(8):face([rings[j][i],rings[j][(i+1)%8],rings[j+1][(i+1)%8],rings[j+1][i]],mat,mix(c,'692f16' if mat=='wood' else '3f4f43',.10+.08*(j==0)))
 face(rings[-1],mat,mix(c,'e3d8b8',.11));face(rings[0][::-1],mat,mix(c,'3d3a2f',.12))
def stone(p,size,c=None,yaw=None):block(p,size,'stone',c or colj('565c52','b9b29a'),rng.uniform(-.027,.027) if yaw is None else yaw,bevel=.26)
def timber(p,size,c=None,yaw=0,pitch=0,mat='wood'):block(p,size,mat,c or colj('60472d','aa8454'),yaw,pitch,.10)
def rod(p,q,r,mat='wood',c='7e6443',n=10):
 p,q=V(p),V(q);tube([p,q],[r,r*.94],c,ROOT,mat,n,4,repeat=2)
 for i,o in enumerate([p,q]):pearl(o,(r,r,r*.18),c,ROOT,mat,10,5)
def rock(p,r,c1='5d655b',c2='9e9c85',mat='rock',n=12,m=9):
 p,r=V(p),V(r);phase=rng.uniform(0,tau)
 def f(u,t):
  a=u*tau;v=pi*(t-.5);w=V([cos(a)*cos(v),sin(a)*cos(v),sin(v)])
  q=1+.13*sin(5*a+3*v+phase)+.075*cos(7*a-5*v);return p+r*w*q,mix(c1,c2,.30+.50*t+.18*sin(5*a+4*t+phase)),(u*2,t*2),ROOT
 gs[mat].grid(n,m,f,False,True)
def moss(x,y,z,w=.45):
 for j in range(4):
  a=rng.uniform(0,tau);r=w*rng.uniform(.06,.68);rock((x+cos(a)*r,y+sin(a)*r,z), (w*rng.uniform(.16,.4),w*rng.uniform(.10,.30),w*.043), '25492d','92aa55','moss',7,5)
def masonry(x,y,z,w,h,d,rows=5):
 bh=h/rows
 for j in range(rows):
  n=max(1,int(round(w/.55)));bw=w/n
  edges=[-w/2]+[(-w/2+(k+.5*(j%2))*bw) for k in range(1,n)]+[w/2]
  for a,b in zip(edges,edges[1:]):
   stone((x+(a+b)/2,y,z+(j+.5)*bh),(b-a-.02,d*rng.uniform(.94,1.05),bh-.018))
   if rng.random()<.30:moss(x+(a+b)/2,y-d/2,z+(j+1)*bh,.16)
def arch(x,y,z,R=1.05,th=.35,depth=.68,pill=1.35,broken=False):
 for s in [-1,1]:
  stone((x+s*(R+th/2),y,z+.13),(th*1.65,depth*1.33,.26))
  masonry(x+s*(R+th/2),y,z+.27,th,pill-.27,depth,4)
  stone((x+s*(R+th/2),y,z+pill-.08),(th*1.24,depth*1.16,.18))
 def piece(a,b):
  pts=[]
  for yy in [-depth/2,depth/2]:
   pts.append([V([x+rr*cos(ang),y+yy,z+pill+rr*sin(ang)]) for rr,ang in [(R,a),(R+th,a),(R+th,b),(R,b)]])
  c=colj('6a6d60','c4bca1')
  face(pts[0][::-1],'stone',c);face(pts[1],'stone',c)
  for k in range(4):face([pts[0][k],pts[0][(k+1)%4],pts[1][(k+1)%4],pts[1][k]],'stone',c)
 n=11
 for i in range(n):
  if broken and i in [3,4,5,6,7]:continue
  a=pi*i/n+.008;b=pi*(i+1)/n-.008;piece(a,b)
  if i%3==0:moss(x+(R+th)*cos((a+b)/2),y,z+pill+(R+th)*sin((a+b)/2),.28)
def pillar(x,y,H=3,n=8):
 stone((x,y,.15),(.93,.93,.3))
 for i in range(n):stone((x,y,.3+(i+.5)*(H-.65)/n),(.63,.63,(H-.65)/n-.023))
 stone((x,y,H-.18),(.94,.94,.33))
 moss(x,y,H-.04,.32)
def stairs(x,y,w,n,step=.22,run=.35):
 for i in range(n):
  z=(i+1)*step/2
  for k in range(3):
   stone((x+(k-1)*w/3,y+i*run,z),(w/3-.013,run+.048,step*(i+1)),yaw=0)
   if (i+k)%5==0:moss(x+(k-1)*w/3,y+i*run,(i+1)*step,.17)
def posts(x,y,z,H,sz=.15):
 timber((x,y,z+H/2),(sz,sz,H));timber((x,y,z+H),(sz*1.28,sz*1.28,.10))
def planks(x,y,z,w,length,n=10):
 for j in range(n):timber((x,y+(j-(n-1)/2)*length/n,z),(w,length/n-.025,.13))
def rail(x,y1,y2,H=.9,z=0):
 for yy in np.linspace(y1,y2,max(2,int((y2-y1)/.9)+1)):posts(x,yy,z,H)
 for zz in [.35,H]:timber((x,(y1+y2)/2,z+zz),(.12,y2-y1+.14,.12))
def roof(x,y,z,w,d,rise,material='roof'):
 # two slopes, individually layered shingle boards
 for s in [-1,1]:
  a=atan2(rise,w/2);L=hypot(w/2,rise)
  for j in range(6):
   t=(j+.5)/6
   for k in range(8):
    yy=y+(k-3.5)*d/8
    block((x+s*w/2*t,yy,z+rise*(1-t)),(L/6+.05,d/8+.025,.095),material,colj('69523c','a37a52'),0,0,.13) if False else shingle((x+s*w/2*t,yy,z+rise*(1-t)),(L/6+.065,d/8+.018,.09),s*a,material)
 rod((x,y-d/2-.06,z+rise+.09),(x,y+d/2+.06,z+rise+.09),.10,'wood','5c452d')
def shingle(p,size,angle,mat):
 # rotate around Y using direct vertex transformation on newly created box
 grp=gs[mat];st=len(grp.p);block(p,size,mat,colj('62523c','ad885a'),bevel=.08);R=Rotation.from_euler('y',angle).as_matrix();p=V(p)
 for i in range(st,len(grp.p)):grp.p[i]=p+R@(grp.p[i]-p)
def hut(w=2.6,d=2.6,h=2.15,style='cottage'):
 stone((0,0,.15),(w+.25,d+.25,.3))
 # distinct sill, posts, wall panels; opening front
 for s in [-1,1]:
  for yy in [-d/2,d/2]:posts(s*w/2,yy,.3,h,.17)
  block((s*w/2,0,.3+h/2),(.18,d,h),'plaster','ad9677')
  block((s*(w*.25+.18),-d/2,.3+h/2),(w*.50-.35,.18,h),'plaster','b9a284')
  timber((s*w/2,0,.3+h),(.23,d+.15,.23))
  for zz in [.45,1.30,h+.2]:timber((s*(w/2+.025),0,zz),(.18,d+.08,.11))
 block((0,d/2,.3+h/2),(w,.18,h),'plaster','b4a07c')
 timber((0,-d/2,h+.19),(w+.20,.24,.25));roof(0,0,h+.3,w+.5,d+.65,.85)
 # door frame, window shutter, stone footing
 for x in [-.42,.42]:timber((x,-d/2-.065,1.0),(.14,.12,1.7))
 timber((0,-d/2-.065,1.86),(.99,.16,.15))
 for s in [-1,1]:
  timber((s*.88,-d/2-.13,1.47),(.39,.10,.46),c='6c4930')
  for k in range(3):timber((s*.88+(k-1)*.12,-d/2-.20,1.47),(.10,.08,.42),c='926842')
 if style=='forge':
  masonry(0,d*.27,.3,.85,h+1.15,.85,9)
  stone((0,d*.27,h+1.60),(1.05,1.05,.25))
  stone((0,-d/2-.70,.36),(.90,.68,.72))
  block((0,-d/2-.70,.77),(.95,.40,.16),'metal','42494c')
 elif style=='porch':
  planks(0,-d/2-.68,.26,w+.35,1.35,7)
  for s in [-1,1]:posts(s*(w+.2)/2,-d/2-1.28,.31,1.98,.16)
  roof(0,-d/2-.70,2.4,w+.50,1.55,.27)
def terrain(kind='path'):
 W=5.0;L=6.5;N=44
 def f(u,v):
  x=(u-.5)*W;y=(v-.5)*L; bend=.6*sin(y*.65)
  z=.07*sin(5*x+2*y)+.055*cos(4*y)+.17*abs(x-bend)/2.5
  c=mix('66513d','b19d77',.44+.27*sin(x*11+y*3))
  if abs(x-bend)>1.15:c=mix('35512f','87915a',.50+.32*sin(3*x+4*y))
  if kind=='river':
   z=.15+.20*abs(x-bend)+.17*sin(2*y+x)-.32*(abs(x-bend)<1.0);c=mix('513f2c','7e8f62',.44+.34*cos(4*x-2*y))
  return (x,y,z),c,(x*.5,y*.5),ROOT
 gs['soil'].grid(N,N,f)
 for j in range(38):
  y=rng.uniform(-L/2,L/2);x=rng.choice([-1,1])*rng.uniform(1.35,2.36)+.35*sin(y*.65);r=rng.uniform(.08,.32);rock((x,y,.19),(r,r*.74,r*.6))
  if j%2==0:moss(x,y,.19+r*.55,r)
 if kind=='river':
  def water(u,v):
   y=(v-.5)*L;return ((u-.5)*1.80+.6*sin(y*.65),y,.08+.016*sin(14*y+5*u)),mix('346a61','96c7b7',.3+.23*sin(19*y+3*u)),(u,v),ROOT
  gs['water'].grid(12,40,water)
def make(id,name):
 global rng
 rng=random.Random(4300+id);gs.clear();bones.clear();bone(ROOT,(0,0,0))
 if id==11:arch(0,0,0,1.22,.42,.8,1.45)
 elif id==12:
  arch(0,0,0,1.04,.39,.63,1.26,True)
  for i in range(9):rock((rng.uniform(-1.5,1.4),rng.uniform(-.9,.8),.13),(.23,.18,.13))
 elif id==13:pillar(0,0,3.0,9)
 elif id==14:
  for i in range(4):
   masonry((i-1.5)*.81,0,.0,.79,[1.15,1.68,1.39,.80][i],.44,[4,6,5,3][i])
  for i in range(10):rock((rng.uniform(-1.7,1.7),rng.uniform(-.7,-.28),.08),(.20,.15,.09))
 elif id==15:stairs(0,-1.15,2.1,10)
 elif id==16:
  # arched stone pedestrian bridge with real clear central passage
  arch(0,0,0,1.33,.42,2.15,.24)
  for i in range(15):
   x=(i-7)*.30;zz=.24+sqrt(max(0,1.75**2-min(abs(x),1.75)**2))
   stone((x,0,zz+.05),(.29,2.15,.22),yaw=0)
   for y in [-1.0,1.0]:
    stone((x,y,zz+.36),(.29,.30,.40))
  for s in [-1,1]:
   stone((s*2.35,0,.08),(.65,2.2,.16))
 elif id==17:
  for j in range(3):
   r=1.7-.23*j;z=.14+j*.26
   for k in range(12):
    a=tau*k/12;stone((r*cos(a),r*sin(a),z),(.85,.47,.25),a+pi/2)
  stone((0,0,.53),(2.35,2.35,.17))
  for s in [-1,1]:pillar(s*1.04,1.0,1.7,4)
 elif id==18:
  # rocky grotto portal, opening preserved
  for k in range(12):
   a=pi*k/11;rock((1.65*cos(a),0,1.55*sin(a)+.38),(.65,.78,.62))
  for s in [-1,1]:
   rock((s*1.92,.52,.45),(.85,1.0,.62));moss(s*1.83,.08,.89,.7)
 elif id==19:
  # cascade rock face and little water basin; animated shader optional in engine
  for j in range(3):
   for k in range(4):
    x=(k-1.5)*.67;y=.66-j*.52;z=.32+j*.67;rock((x,y,z),(.64,.6,.54))
  def fall(u,t):
   x=(u-.5)*(.91+.15*(1-t));z=.07+1.94*t;y=-1.24+.69*t**.9+.027*sin(u*20+t*17)
   return (x,y,z),mix('237a70','b2e0d1',.16+.30*sin(u*24+t*8)**2+.30*(1-t)**9),(u,t),ROOT
  gs['water'].grid(22,28,fall)
  rock((0,-1.30,.06),(1.28,.82,.075),'28685e','76b5a4','water')
  for j in range(8):
   a=tau*j/8;rock((1.08*cos(a),-1.30+.68*sin(a),.04),(.24,.18,.13))
 elif id==20:hut(2.6,2.5,2.15)
 elif id==21:
  # leaf-roof forest shelter, woven wood support
  for s in [-1,1]:
   for yy in [-1.23,1.23]:posts(s*1.08,yy,0,1.88)
   for j in range(9):rod((s*1.08,-1.24+j*.31,.06),(s*1.08,-1.24+j*.31,1.75),.035)
  for k in range(11):
   for s in [-1,1]:rod((s*1.17,-1.27+k*.255,1.88),(0,-1.27+k*.255,2.64),.075)
  roof(0,0,1.92,2.65,3.0,.82)
  planks(0,0,.11,2.05,2.5,9)
 elif id==22:hut(3.0,2.9,2.2,'forge')
 elif id==23:
  l=4.4;w=1.75
  for j in range(15):
   y=(j-7)*l/15;z=.55-.19*cos(y*pi/l*2);timber((0,y,z),(w,l/15-.017,.13))
   if j%3==0:
    for s in [-1,1]:posts(s*.88,y,z,.77,.13)
  for s in [-1,1]:
   for z in [.72,1.20]:
    P=[(s*.88,y,z-.19*cos(y*pi/l*2)) for y in np.linspace(-2.2,2.2,9)];tube(P,[.055]*9,'93754d',ROOT,'rope',9,20)
 elif id==24:
  for x in [-1.5,0,1.5]:posts(x,0,0,1.18,.19)
  for z in [.34,.87]:timber((0,0,z),(3.25,.12,.19))
  for x in np.linspace(-1.35,1.35,12):timber((x,-.09,.61),(.09,.10,1.05))
 elif id==25:
  for s in [-1,1]:posts(s*1.12,0,0,2.45,.26)
  timber((0,0,2.44),(2.69,.36,.25))
  for s in [-1,1]:
   for k in range(5):timber((s*(.13+k*.19),0,.87),(.16,.14,1.60))
   timber((s*.56,-.1,.38),(1.0,.12,.14));timber((s*.56,-.1,1.35),(1.0,.12,.14))
   rod((s*.14,-.12,.42),(s*.96,-.12,1.40),.06)
 elif id==26:
  planks(0,0,.67,2.1,4.8,16)
  for s in [-1,1]:
   for y in [-2.15,-.7,.7,2.15]:posts(s*.89,y,0,1.10,.18)
  timber((0,0,.42),(1.95,4.55,.24));rail(-1.03,-2.25,2.25,.82,.68)
 elif id==27:
  for x in [-.95,.95]:
   for y in [-.95,.95]:posts(x,y,0,3.45,.23)
  for s in [-1,1]:
   rod((s*.95,-.95,.18),(s*.95,.95,3.0),.09);rod((s*.95,.95,.18),(s*.95,-.95,3.0),.09)
  planks(0,0,3.25,2.65,2.65,9);rail(-1.28,-1.19,1.19,.8,3.3);rail(1.28,-1.19,1.19,.8,3.3)
  for x in [-1.18,1.18]:
   for y in [-1.18,1.18]:posts(x,y,3.25,1.62,.16)
  roof(0,0,4.88,2.95,2.95,.78)
  for x in [-.34,.34]:rod((x,-2.24,0),(x,-1.20,3.25),.077)
  for j in range(14):timber((0,-2.24+j*.075,j*.23+.16),(.72,.12,.105))
 elif id==28:
  for j in range(4):stone((0,0,.10+j*.19),(2.3-j*.30,1.95-j*.26,.20))
  for s in [-1,1]:pillar(s*.68,.40,2.3,5)
  arch(0,.39,.75,.52,.19,.56,1.55)
  stone((0,-.08,.88),(.75,.71,.25));rock((0,-.08,1.18),(.23,.23,.41),'328f66','a2f6c0','gem',7,6)
 elif id==29:
  for i in range(7):
   x=.47*sin(i*1.34);y=(i-3)*.65;rock((x,y,.10),(.45,.32,.13))
   if i%2==0:moss(x,y,.23,.28)
 elif id==30:
  for j in range(12):
   x=rng.uniform(-1.6,1.6);y=rng.uniform(-1.2,1.2);r=rng.uniform(.29,.70)
   rock((x,y,r*.31),(r,r*.77,r*.59));moss(x,y,r*.70,r*.68)
 elif id==31:
  # fallen trunk, cut ends, branched stubs, roots
  rod((-2.25,0,.39),(2.18,.14,.53),.36,'wood','6b5136',24)
  for s in [-1,1]:
   x=s*2.18;y=.14 if s==1 else 0;z=.53 if s==1 else .39
   for k in range(4):
    rr=.06+k*.067;P=[(x+s*.018,y+rr*cos(a),z+rr*sin(a)) for a in np.linspace(0,tau,22)];tube(P,[.011]*len(P),'c2a073',ROOT,'wood',6,20)
  for j in range(4):
   x=-1.5+j*.95;rod((x,.06,.47),(x+.30,(-1)**j*.48,.86),.105)
   moss(x,.02,.78,.38)
 elif id==32:
  for y in [-1.65,-.55,.55,1.65]:
   for k in range(10):
    a=pi*k/9;rock((1.45*cos(a),y,1.38*sin(a)+.25),(.53,.73,.60))
  for y in [-1.7,-.2,1.4]:
   for s in [-1,1]:rock((s*1.9,y,.25),(.58,.65,.38))
 elif id==33:
  # arched window wall, opening through stone
  for s in [-1,1]:masonry(s*1.0,0,0,.65,2.5,.48,7)
  masonry(0,0,0,1.40,.77,.50,2)
  arch(0,0,.77,.56,.27,.54,1.06)
  masonry(0,0,2.65,2.74,.34,.5,1)
  for k in range(5):stone(((k-2)*.55,0,3.13),(.50,.70,.28))
 elif id==34:hut(2.85,2.65,2.2,'porch')
 elif id==35:terrain('river')
 else:raise ValueError(id)
 # Build native static GLB: no skeleton/animation buffers at all.
 static_save('VEL_E%03d_%s'%(id,name))
def static_save(name):
 doc={'asset':{'version':'2.0','generator':'Sync 30 Numérique | Velumi static kit','copyright':'Sync 30 Numérique'},'scene':0,'scenes':[{'nodes':[0],'name':name}],'nodes':[{'name':name,'mesh':0}],'meshes':[{'name':name,'primitives':[]}],'materials':[],'accessors':[],'bufferViews':[],'images':[],'textures':[]}
 buf=bytearray()
 def blob(data,target=None):
  while len(buf)%4:buf.append(0)
  view={'buffer':0,'byteLength':len(data),'byteOffset':len(buf)}
  if target:view['target']=target
  doc['bufferViews'].append(view);buf.extend(data);return len(doc['bufferViews'])-1
 def acc(a,tp,dt='<f4',bounds=False,target=None,normed=False):
  a=np.ascontiguousarray(a,dtype=dt);assert np.all(np.isfinite(a))
  obj={'bufferView':blob(a.tobytes(),target),'count':len(a),'componentType':{'<f4':5126,'<u2':5123,'<u4':5125}[dt],'type':tp}
  if bounds:obj.update(min=a.reshape(len(a),-1).min(axis=0).tolist(),max=a.reshape(len(a),-1).max(axis=0).tolist())
  if normed:obj['normalized']=True
  doc['accessors'].append(obj);return len(doc['accessors'])-1
 images={}
 for tex in sorted({M[k][3] for k in gs if M[k][3]}):
  images[tex]=len(doc['images']);doc['images'].append({'name':tex,'bufferView':blob(Path(tex+'.jpg').read_bytes()),'mimeType':'image/jpeg'});doc['textures'].append({'source':images[tex]})
 total=0
 for mat,g in gs.items():
  title,rough,metal,tex,emit=M[mat];pbr={'roughnessFactor':rough,'metallicFactor':metal}
  if tex:pbr['baseColorTexture']={'index':images[tex]}
  m={'name':title,'pbrMetallicRoughness':pbr,'doubleSided':True}
  if emit:m['emissiveFactor']=emit
  doc['materials'].append(m)
  X=xyz(g.p);F=np.array(g.faces);N=np.zeros_like(X);A,B,D=X[F].transpose(1,0,2);fn=np.cross(B-A,D-A);good=np.linalg.norm(fn,axis=1)>1.e-12;fn=fn[good];F=F[good]
  for ix in F.T:np.add.at(N,ix,fn)
  n=np.linalg.norm(N,axis=1);N[n<1e-14]=[0,1,0];N/=np.linalg.norm(N,axis=1)[:,None]
  attrs={'POSITION':acc(X,'VEC3',bounds=True,target=34962),'NORMAL':acc(N,'VEC3',target=34962),'COLOR_0':acc(np.rint(np.clip(np.column_stack([g.c,np.ones(len(X))]),0,1)*65535),'VEC4','<u2',target=34962,normed=True)}
  if tex:uv=np.array(g.uv);uv[:,1]=1-uv[:,1];attrs['TEXCOORD_0']=acc(uv,'VEC2',target=34962)
  doc['meshes'][0]['primitives'].append({'attributes':attrs,'indices':acc(F.ravel(),'SCALAR','<u4' if len(X)>65535 else '<u2',target=34963),'material':len(doc['materials'])-1});total+=len(F)
 while len(buf)%4:buf.append(0)
 doc['buffers']=[{'byteLength':len(buf)}]
 js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
 Path(name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(js),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
 print(name,total,flush=True)
names=['Arche_moussue','Arche_effondree','Pilier_antique','Mur_ruine','Escalier_pierre','Pont_voute','Estrade_rituelle','Entree_grotte','Cascade_rocheuse','Maison_forestiere','Abri_des_bois','Atelier_forgeron','Passerelle_cordes','Cloture_village','Portail_bois','Ponton_riviere','Tour_guet','Autel_cristal','Gue_pierres','Bloc_eboulis','Tronc_traversant','Galerie_grotte','Fenetre_ruines','Maison_terrasse','Segment_riviere']
if __name__=='__main__':
 for i,name in enumerate(names,11):
  if len(sys.argv)==1 or str(i) in sys.argv[1:]:make(i,name)
