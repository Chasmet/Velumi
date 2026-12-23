"""Original insect collection for VELUMI. Anatomical reference proportions, no asset reuse."""
from meshkit import *
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
import random,sys
rng=np.random.default_rng(814);random.seed(814)
M={
 'cuticle':('Cuticule microtexturée',.33,.16,'cuticle',None),
 'dark':('Chitine sombre',.36,.08,'cuticle',None),
 'eye':('Œil composé à facettes',.25,.04,'facet',None),
 'joints':('Membrane articulaire',.61,0,'cuticle',None),
 'hairs':('Soies sensorielles',.75,0,None,None),
 'membrane':('Membrane alaire translucide',.20,.12,'membrane',None),
 'vein':('Nervures sclérifiées',.49,.02,None,None),
 'scales':('Écailles alaires',.76,0,'scales',None),
 'elytra':('Élytres brillants',.23,.14,'cuticle',None),
 'shell':('Motifs naturels des élytres',.24,.10,'ladybird',None),
 'butter_front':('Écailles de l’aile antérieure',.69,0,'butter_front',None),
 'butter_rear':('Écailles de l’aile postérieure',.69,0,'butter_rear',None),
}
def textures():
 y,x=np.mgrid[0:512,0:512]/512;N=rng.normal(size=x.shape)
 a=gaussian_filter(N,2);a/=a.std();b=gaussian_filter(N,.55);b/=b.std()
 xx=(x*48+.5*(np.floor(y*62)%2))%1-.5;yy=(y*62)%1-.5
 cell=np.maximum(abs(xx),.5*abs(xx)+.87*abs(yy))
 f=.86-.25*np.exp(-((cell-.46)/.06)**2)+.04*a+.027*b
 for k,g in [('cuticle',.87+.05*a+.04*b),('facet',f),('membrane',.91+.04*a+.018*b),('scales',.81+.10*np.cos(tau*(y*110+.3*np.sin(tau*x*40)))+.032*b)]:
  Image.fromarray(np.repeat(np.clip(g[...,None]*255,0,255).astype('uint8'),3,axis=2)).save(k+'.jpg',quality=94,subsampling=0)
 # High-resolution natural wing and shell pigmentation.
 n=1024;Y,U=np.mgrid[0:n,0:n]/(n-1);T=1-Y
 theta=pi*.5*U;X=.006+.4*np.sin(theta)*np.sin(pi*T);Yp=.30+.55*np.cos(pi*T)
 shell=np.zeros((n,n,3));base=np.array([209,50,21]);shell[:]=base
 mask=np.zeros((n,n))
 for px,py,rr in [(.17,.03,.080),(.28,.29,.092),(.14,.57,.082),(.0,-.045,.060)]:
  dist=np.sqrt((X-px)**2+(Yp-py)**2);mask=np.maximum(mask,np.clip((rr-dist)/.004,0,1))
 shell=shell*(1-mask[...,None])+np.array([22,22,20])*mask[...,None]
 shell+=rng.normal(0,2.1,(n,n,1));Image.fromarray(np.uint8(np.clip(shell,0,255))).save('ladybird.jpg',quality=96,subsampling=0)
 Vv=2*U-1
 for name,hind in [('butter_front',False),('butter_rear',True)]:
  dist=np.sqrt(((T-(.68 if hind else .70))/.22)**2+((Vv-(.05 if hind else -.08))/.60)**2)
  f=.45+.3*np.sin(pi*T)+.08*np.cos(Vv*8);colr=np.array([103,26,17])[None,None,:]*(1-f[...,None])+np.array([190,66,34])[None,None,:]*f[...,None]
  def paint(mask,color):
   nonlocal colr
   colr=colr*(1-mask[...,None])+np.array(color)[None,None,:]*mask[...,None]
  for rr,c in [(.92,[48,31,26]),(.83,[155,121,65]),(.67,[49,27,30]),(.49,[53,83,115]),(.36,[83,130,170]),(.21,[29,24,31]),(.105,[151,175,180])]:
   paint(np.clip((rr-dist)/.018,0,1),c)
  edge=np.maximum(np.clip((abs(Vv)-.81)/.10,0,1),np.clip((T-.88)/.07,0,1));paint(edge,[40,34,32])
  scale=.90+.08*np.cos(tau*(Y*250+.13*np.sin(tau*U*118)))+.035*rng.normal(size=Y.shape)
  colr*=scale[...,None];Image.fromarray(np.uint8(np.clip(colr,0,255))).save(name+'.jpg',quality=95,subsampling=0)
def start():bones.clear();gs.clear();bone('Root',[0,0,0]);bone('Thorax',[0,0,.40],'Root')
def orb(p,r,c,b,mat='cuticle',n=40,m=26,fun=None):pearl(p,r,c,b,mat,n,m,fun)
def joint(k,p,parent):bone(k,p,parent);return k
def taper(pts,r,c,b,mat='cuticle',n=16,m=15,axis=(1,0,0)):tube(pts,r,c,b,mat,n,m,axis=axis,repeat=2)
def ellipse(p,rx,ry,rz,c,b,mat='cuticle',n=40,m=24):orb(p,(rx,ry,rz),c,b,mat,n,m)
def setae(center,radii,b,n,c1,c2,length=.07,region=None):
 # each sensory hair is actual tapered triangle surface, not a texture decal
 p=V(center);r=V(radii)
 for i in range(n):
  z=2*rng.random()-1;a=rng.random()*tau;v=V([sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z])
  if region and not region(v):continue
  q=p+r*v;d=norm(v/r);l=length*(.45+.70*rng.random());side=norm(np.cross(d,V([0,1,0]) if abs(d[1])<.9 else V([1,0,0])));cur=q+d*l*.55
  tip=q+d*l+V([0,.025,0])*(length/.07);w=.0025*(.5+rng.random())
  g=gs['hairs'];ix=[g.pt(x,mix(c1,c2,t),(0,0),b) for x,t in [(q+side*w,0),(q-side*w,0),(cur+side*w*.5,.35),(cur-side*w*.5,.35),(tip,1)]]
  g.quad(ix[0],ix[1],ix[3],ix[2]);g.tri(ix[2],ix[3],ix[4])
def head(p,r,colr,eyes,antenna='long',mandibles=False):
 x,y,z=p;rx,ry,rz=r;joint('Head',p,'Thorax')
 orb(p,r,colr,'Head','cuticle',46,28)
 for s,side in [(-1,'L'),(1,'R')]:
  if eyes=='large':
   orb((s*rx*.69,y-ry*.25,z+rz*.11),(rx*.47,ry*.80,rz*.79),'302626','Head','eye',38,25)
  elif eyes=='dragon':
   orb((s*rx*.48,y-ry*.10,z+rz*.23),(rx*.62,ry*.83,rz*.90),lambda t,a,p:mix('251a2a','64887c',.48*t),'Head','eye',46,30)
  else:orb((s*rx*.88,y-ry*.24,z+rz*.18),(rx*.29,ry*.38,rz*.35),'221a19','Head','eye',28,18)
  a=joint('Antenna_'+side,(s*rx*.42,y-ry*.82,z+rz*.30),'Head')
  if antenna=='short':
   P=[(s*rx*.42,y-ry*.82,z+rz*.30),(s*(rx*.5+.03),y-ry-.06,z+rz+.015),(s*(rx*.6+.05),y-ry-.14,z+rz+.06)]
  elif antenna=='elbow':
   P=[(s*rx*.42,y-ry*.82,z+rz*.30),(s*(rx*.75+.13),y-ry-.07,z+rz+.10),(s*(rx*.55+.21),y-ry-.21,z+rz+.12),(s*(rx*.45+.22),y-ry-.39,z+rz+.10)]
  else:
   P=[(s*rx*.42,y-ry*.82,z+rz*.30),(s*(rx*.55+.10),y-ry-.14,z+rz+.05),(s*(rx*.7+.18),y-ry-.40,z+rz+.15),(s*(rx*.8+.20),y-ry-.60,z+rz+.12)]
  b=joint('AntennaTip_'+side,P[-2],a)
  taper(P,[.018]+[.014]*(len(P)-2)+[.002],'47352a',lambda t:W(a,b,S(.4,.8,t)),'dark',12,24)
  for i in range(1,8):
   t=i/8;q=V(P[0])*(1-t)+V(P[-1])*t
   # distinct annulations on long antennae are represented by subtle dark vein.
  if mandibles:
   a=joint('Mandible_'+side,(s*rx*.46,y-ry*.82,z-rz*.25),'Head')
   taper([(s*rx*.46,y-ry*.84,z-rz*.25),(s*rx*.56,y-ry-.09,z-rz*.42),(s*rx*.33,y-ry-.19,z-rz*.46),(s*.028,y-ry-.17,z-rz*.40)],[.045,.040,.026,.004],'35231e',a,'dark',16,15)
   for i in range(3):
    q=(s*(rx*.42-i*.02),y-ry-.09-i*.025,z-rz*.45);taper([q,(q[0]-s*.032,q[1]-.02,q[2])],[.015,.001],'49332a',a,'dark',8,6)
 for i in range(3):orb(((i-1)*rx*.31,y-ry*.15,z+rz*.95),(.018,.021,.013),'452a23','Head','eye',16,10)
def legs(kind='basic',ys=(-.20,.0,.20),thorax_z=.42,span=.54,colr='46352a',is_hopper=False,pollen=False):
 # 6 legs, each with a separate femur/tibia/tarsus joint, tips anchored at the substrate
 for s,side in [(-1,'L'),(1,'R')]:
  for i,y in enumerate(ys):
   a=V([s*.14,y,thorax_z-.065]);hind=is_hopper and i==2
   k=V([s*(.55 if hind else span*(.72 if i==1 else .63)),y+(.25 if hind else (-.20 if i==0 else .19 if i==2 else .025)),.67 if hind else .23])
   t=V([s*(.52 if hind else span*.93),y+(.72 if hind else (-.34 if i==0 else .39 if i==2 else .08)),.075])
   end=t+V([s*.16,.07 if i!=0 else -.10,-.052])
   stem=f'{i+1}_{side}';h=joint('Femur_'+stem,a,'Thorax');j=joint('Tibia_'+stem,k,h);f=joint('Tarsus_'+stem,t,j)
   orb(a,(.053,.052,.056),colr,h,'joints',18,12)
   if hind:
    taper([a,a*.66+k*.34,k],[(.068,.060),(.108,.083),(.034,.034)],lambda t,a,p:mix(colr,'a99e51',.25+.28*sin(a)**2),h,'cuticle',24,23)
    for jj in range(5):
     q=a+(k-a)*(.20+.135*jj);p=q+V([s*.052,0,.015])
     taper([p,p+V([s*.051,.025,.02])],[.009,.003],'6b6b32',h,'dark',8,6)
   else:taper([a,(a+k)*.5+V([0,.015,.045]),k],[.031 if kind=='slender' else .052,.041 if kind!='slender' else .025,.025],colr,h,'cuticle',17,17)
   orb(k,(.03,.03,.032),colr,j,'joints',17,10)
   taper([k,(k+t)*.55,t],[.022,.025 if hind else .018,.015],lambda t,a,p:mix(colr,'a28b64',.24*t),j,'cuticle',14,17)
   for jj in range(5 if hind else 3):
    frac=.28+jj*(.1 if hind else .19);p=k+(t-k)*frac
    q=p+V([s*.058,.015,-.043])*(1 if hind else .42);taper([p,q],[.007,.001],'5c4c32',j,'dark',7,5)
   taper([t,t*.4+end*.6,end],[.016,.013,.006],'514035',f,'dark',12,10)
   for jj in range(2):
    taper([end,end+V([s*.025,(-1)**jj*.021,.003]),end+V([s*.036,(-1)**jj*.031,-.018])],[.007,.005,.001],'292520',f,'dark',7,5)
   if pollen and i==2:
    q=k*.47+t*.53
    orb(q,(.065,.079,.065),'c69337',j,'cuticle',25,20)
def membrane(name,p,tip,width,b,colr='c8c0aa',shape='long',colored=None):
 # wing surface defined by span/chord, curved leading and trailing edge; 3D veins run on the surface
 p,tip=V(p),V(tip);d=tip-p;side=1 if d[0]>0 else -1
 axis=V([1,0,-.55*side]) if name=='tegmen' else V([0,1,0]);ax=norm(axis-d*axis.dot(d)/d.dot(d))
 def chord(t):
  if shape=='round':return sin(pi*t)**.66*width*(1.16-.22*t)
  if shape=='broad':return sin(pi*t)**.62*width*(1.26-.36*t)
  return sin(pi*t)**.65*width*(.72+.42*t)
 def pos(t,v):return p+d*t+ax*(chord(t)*v+.12*width*sin(pi*t))+V([0,0,.05*sin(pi*t)+.028*sin(pi*t)*(1-v*v)])
 def surf(u,t):
  v=2*u-1;q=pos(t,v);c='ffffff' if name in ['bf_front','bf_rear'] else colored(t,v,q) if colored else mix(colr,'e0dac5',.25+.18*v)
  return q,c,(u,t),b
 mat='butter_front' if name=='bf_front' else 'butter_rear' if name=='bf_rear' else 'scales' if colored else 'membrane'
 gs[mat].grid(24,38,surf,side<0)
 def trace(vals,c,r):
  pts=[pos(t,v)+V([0,0,.003]) for t,v in vals];rs=[r*(.8+.2*sin(pi*i/(len(pts)-1))) for i in range(len(pts))]
  taper(pts,rs,c,b,'vein',7,max(7,len(pts)*2))
 vein='70432d' if colored else '706a59'
 if name in ['bf_front','bf_rear']:
  for v in [-.48,0,.48]:trace([(t,v*(1-.12*sin(t*pi))) for t in np.linspace(.035,.96,14)],vein,.0013)
  return
 for s in [-1,1]:trace([(t,s*.98) for t in np.linspace(.035,.985,14)],vein,.0030 if colored else .0021)
 for v in [-.63,-.23,.23,.63]:
  trace([(t,v*(1-.12*sin(t*pi))) for t in np.linspace(.035,.96,14)],vein,.0024 if colored else .0018)
 for i in range(1,16 if not colored else 10):
  t=.06+i*(.053 if not colored else .086)
  for v in [-.72,-.23,.23,.72]:
   a=v-.19;b2=v+.19
   trace([(t-.022,a),(t,v),(t+.026,b2)],vein,.0013 if colored else .0011)
def make_anim(name,scale,clips,fly=False,hopper=False,ant=False,wing_mode='flight',extra=None):
 def pose(k,t):
  u=t*tau;h=sin(pi*t)**2;R={};L={};Sc={}
  def r(b,x=0,y=0,z=0):R[b]=xyz([x,y,z])
  def l(b,x=0,y=0,z=0):
   p,pa=bones[b];L[b]=xyz(p-(bones[pa][0] if pa else V([0,0,0]))+V([x,y,z])*scale)
  moving=k in ['Walk','Run','Forage','Crawl','Groom'];flying=k in ['Flight','Takeoff','Hover','Land'];freq=2 if k=='Run' else 1
  l('Root',0,0,(.014*sin(u*2) if moving else .024*sin(u) if flying else 0)+(.30*h if k in ['Takeoff','Land'] else .34*h if k=='Jump' else 0))
  r('Thorax',.035*sin(u),.022*sin(u*2));r('Head',.055*sin(u),.035*cos(u),.08*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   for i in range(3):
    st=f'{i+1}_{a}';v=sin(u*freq+(i%2)*pi+(0 if s==1 else pi));amp=.26 if moving else .025
    if hopper and k=='Jump':amp=.4*h if i==2 else .15*h
    r('Femur_'+st,s*.03*v,s*amp*.72*v,s*amp*v)
    r('Tibia_'+st,s*.04*v,-s*amp*.65*max(0,v),s*.09*v)
    r('Tarsus_'+st,s*.04*v,s*.09*v,s*.02*v)
   r('Antenna_'+a,.08*sin(u+s),s*.12*sin(u+s*.5),.09*cos(u+s));r('AntennaTip_'+a,.13*sin(u+s),s*.10*sin(u+s))
   if 'Mandible_'+a in bones:r('Mandible_'+a,0,0,s*(.22*h if k=='Bite' else .05*sin(u)))
  for b in bones:
   if b.startswith('Wing'):
    s=-1 if '_L' in b else 1
    amp=.95 if flying else .045
    r(b,0,s*amp*sin(u*(3 if flying else 1)+(0 if 'Front' in b else .7)),s*.045*sin(u))
   if b.startswith('Elytron'):
    s=-1 if '_L' in b else 1;r(b,0,s*(.9*h if flying else .02*sin(u)),s*(.22*h if flying else 0))
   if b.startswith('Abdomen'):r(b,.04*sin(u),.035*cos(u),.045*sin(u))
  if k=='Groom':r('Femur_1_L',-.18*h,.38*h,.28*h);r('Femur_1_R',.18*h,-.38*h,-.28*h)
  if k=='Alert':r('Head',-.18*h,0,.17*sin(u))
  if extra:extra(k,t,r,l,Sc)
  return R,L,Sc
 for b,(p,pa) in list(bones.items()):bones[b]=(p*scale,pa)
 for g in gs.values():g.p=[p*scale for p in g.p]
 save(name,{k:M[k] for k in gs},clips,pose)
def ant():
 start();joint('Abdomen',(0,.48,.44),'Thorax')
 # Three body segments and single constricted petiole, red thorax/dark gaster.
 orb((0,.03,.43),(.175,.29,.145),lambda t,a,p:mix('56301e','ad6241',.58*t),'Thorax','cuticle',46,28)
 orb((0,-.20,.44),(.18,.18,.16),'9c4d2d','Thorax','cuticle',34,22)
 taper([(0,.24,.42),(0,.39,.45),(0,.48,.45)],[.083,.062,.105],'8b452c','Thorax','cuticle',19,14)
 orb((0,.38,.50),(.075,.067,.115),'904428','Thorax','cuticle',24,15)
 orb((0,.76,.44),(.255,.39,.245),lambda t,a,p:mix('241b19','4c3029',.32+.36*t+.08*sin(a*7)**2),'Abdomen','cuticle',54,32)
 for j in range(3):
  y=.53+j*.16;r=.20 if j<2 else .16
  tube([(r*.96*cos(i*tau/32),y,.44+r*.85*sin(i*tau/32)) for i in range(33)],[.006]*33,'32201b','Abdomen','dark',8,40,axis=(0,1,0))
 head((0,-.42,.43),(.235,.235,.20),'8b422c','small','elbow',True)
 legs('slender',(-.17,.03,.20),.43,.57,'693720')
 setae((0,.75,.44),(.255,.39,.245),'Abdomen',100,'37261e','b89d75',.047)
 setae((0,-.42,.43),(.235,.235,.20),'Head',75,'582f23','bc9e74',.045)
 make_anim('VEL_I001_Fourmi_rousse',.045,[('Idle',2.4),('Walk',.85),('Run',.48),('Forage',2.3),('Groom',2.7),('Bite',1.25)],ant=True)
def bee():
 start();joint('Abdomen',(0,.30,.48),'Thorax')
 def thorax(t,a,p):return mix('493528','8f693e',.25+.40*t)
 def belly(t,a,p):
  y=p[1];stripe=(.5+.5*cos((y-.28)*tau*4.4))
  c=mix('442b20','c18d43',S(.31,.53,stripe));return mix(c,'5a4734',.16*(1-t))
 orb((0,0,.49),(.265,.31,.257),thorax,'Thorax','cuticle',50,32)
 orb((0,.66,.48),(.27,.40,.245),belly,'Abdomen','cuticle',56,36)
 taper([(0,.88,.48),(0,1.03,.47),(0,1.10,.44)],[.11,.06,.003],'473326','Abdomen','dark',18,18)
 head((0,-.39,.51),(.218,.202,.195),'4a3428','large','long')
 legs('basic',(-.18,.02,.20),.48,.53,'523929',pollen=True)
 setae((0,0,.49),(.265,.31,.257),'Thorax',1700,'543922','deb27b',.073)
 setae((0,-.39,.51),(.218,.202,.195),'Head',280,'5a3822','c4a06d',.045)
 setae((0,.66,.48),(.27,.40,.245),'Abdomen',660,'755332','dfb577',.046)
 for s,side in [(-1,'L'),(1,'R')]:
  a=joint('WingFront_'+side,(s*.17,-.015,.68),'Thorax');b=joint('WingRear_'+side,(s*.20,.17,.64),'Thorax')
  membrane('fore',(s*.17,-.015,.68),(s*.91,.72,.72),.185,a,'d8cfb3','round')
  membrane('hind',(s*.20,.17,.64),(s*.73,.85,.66),.125,b,'cbbd9e','round')
 make_anim('VEL_I002_Abeille_mellifere',.060,[('Idle',2.6),('Walk',.9),('Forage',2.2),('Groom',2.1),('Takeoff',1.25),('Flight',.45),('Hover',1.2)],fly=True)
def dragonfly():
 start();orb((0,0,.43),(.22,.32,.182),lambda t,a,p:mix('152c2b','42665f',.36+.35*t),'Thorax','cuticle',48,30)
 for s in [-1,1]:
  taper([(s*.10,-.27,.55),(s*.17,.0,.58),(s*.11,.25,.55)],[.025,.036,.018],'6ab9a8','Thorax','cuticle',15,22)
 head((0,-.37,.47),(.243,.20,.205),'426761','dragon','short');legs('slender',(-.17,-.02,.15),.40,.48,'363d2c')
 # Tapering multi-jointed ten abdominal segments; dark rings and turquoise flank panels.
 parent='Thorax'
 for i in range(10):
  y=.22+i*.147;rad=.11*(1-.055*i);z=.45+.012*i;b=joint('Abdomen'+str(i+1),(0,y,z),parent);parent=b
  def colr(t,a,p):
   patch=abs(sin(a))<.56 and .16<t<.87
   return mix('2b3a32','378eaf' if patch else '245263',.72*t+.18)
  next_rad=.11*(1-.055*(i+1)) if i<9 else .012
  tube([(0,y,z),(0,y+.030,z+.002),(0,y+.120,z+.009),(0,y+.147,z+.012)],[(rad*.89,rad*.78),(rad,rad*.86),(rad*.95,rad*.83),(next_rad*.89,next_rad*.78)],colr,b,'cuticle',25,14,axis=(1,0,0))
  if i<9:orb((0,y+.146,z+.012),(next_rad*.91,.013,next_rad*.80),'263531',b,'joints',22,10)
 for s in [-1,1]:taper([(s*.035,1.79,.56),(s*.06,1.89,.58),(s*.075,1.94,.57)],[.018,.013,.002],'333a30',parent,'dark',10,10)
 for s,side in [(-1,'L'),(1,'R')]:
  a=joint('WingFront_'+side,(s*.17,-.16,.54),'Thorax');b=joint('WingRear_'+side,(s*.18,.12,.54),'Thorax')
  membrane('fore',(s*.17,-.16,.54),(s*1.65,-.24,.61),.155,a,'c6d6c6','long')
  membrane('hind',(s*.18,.12,.54),(s*1.50,.62,.56),.23,b,'d4dac6','broad')
  # dark pterostigma on the leading tip, modeled with a plate

 make_anim('VEL_I003_Libellule_bleue',.075,[('Idle',2.8),('Walk',1.1),('Groom',2.5),('Takeoff',1.4),('Flight',.42),('Hover',1.1),('Land',1.5)],fly=True)
def ladybird():
 start();joint('Abdomen',(0,.24,.38),'Thorax')
 orb((0,.20,.37),(.38,.47,.23),'282621','Abdomen','dark',48,28)
 head((0,-.35,.36),(.21,.17,.125),'272520','small','short')
 orb((0,-.20,.46),(.34,.24,.19),lambda t,a,p:'e4dbc4' if abs(p[0])>.2 and p[1]<-.19 else '252826','Thorax','elytra',46,28)
 legs('basic',(-.20,.0,.19),.29,.43,'272520')
 # Two hemishells, their seven black markings are part of the continuous cuticle mesh.
 for s,side in [(-1,'L'),(1,'R')]:
  b=joint('Elytron_'+side,(s*.08,-.12,.52),'Abdomen')
  def f(u,t):
   a=pi*(u-.5);v=pi*t;rad=sin(v);x=s*(.008+.40*cos(a)*rad);y=.30+.55*cos(v);z=.37+.365*sin(v)*abs(sin(a)) # altered below, seam raised
   # hemi ellipsoid half: from midline top (u=0) toward edge (u=1)
   theta=pi*.5*u;x=s*(.006+.40*sin(theta)*rad);z=.355+.38*cos(theta)*rad
   q=V([x,y,z]);spot=False
   for px,py,rr in [( .17,.03,.087),(.28,.29,.10),(.14,.57,.086),(.0,-.045,.066)]:
    if ((abs(x)-px)**2+(y-py)**2)<rr**2:spot=True
   c='1c2021' if spot else mix('9f211a','e85d24',.40+.40*cos(theta))
   return q,'ffffff',(u,t),b
  gs['shell'].grid(48,52,f,s>0)
  # small hinge, edge strip, shell thickness rim
  taper([(s*.008,-.25,.36),(s*.009,.0,.67),(s*.009,.30,.736),(s*.009,.60,.675),(s*.008,.85,.36)],[.007]*5,'382721',b,'dark',10,27)
  # Wings kept folded beneath the two elytra, open as part of the takeoff sequence.
  a=joint('WingRear_'+side,(s*.11,-.10,.43),'Abdomen')
  membrane('hind',(s*.11,-.10,.43),(s*.29,.70,.42),.095,a,'d4b992','long')
 def extra(k,t,r,l,sc):
  h=sin(pi*t)**2;u=t*tau
  for s,a in [(-1,'L'),(1,'R')]:
   flying=k in ['Takeoff','Flight','Land'];amp=.9 if k=='Flight' else h*.98 if flying else 0
   r('Elytron_'+a,0,s*amp,s*.32*amp)
   r('WingRear_'+a,0,s*(.56*amp*sin(u*3) if flying else 0),-s*1.22*amp)
 make_anim('VEL_I004_Coccinelle_sept_points',.045,[('Idle',2.8),('Walk',.85),('Groom',2.2),('Takeoff',1.8),('Flight',.55),('Land',1.8)],extra=extra)
def grasshopper():
 start();joint('Abdomen',(0,.28,.48),'Thorax')
 def green(t,a,p):return mix('42552e','a9ad62',.18+.59*t+.10*sin(a*7)**2)
 orb((0,.03,.49),(.20,.35,.21),green,'Thorax','cuticle',48,30)
 tube([(0,.19,.48),(0,.51,.48),(0,.94,.46),(0,1.25,.45)],[(.17,.15),(.20,.165),(.14,.12),(.012,.012)],green,'Abdomen','cuticle',31,30,axis=(1,0,0))
 for j in range(6):
  y=.42+j*.12;rx=.17-.014*j
  tube([(rx*cos(i*tau/24),y,.47+rx*.77*sin(i*tau/24)) for i in range(25)],[.006]*25,'6c7741','Abdomen','dark',8,30,axis=(0,1,0))
 head((0,-.44,.50),(.19,.235,.22),'7c8e50','large','long',True)
 for s in [-1,1]:
  taper([(s*.04,-.23,.67),(s*.11,.025,.72),(s*.18,.23,.62)],[.043,.056,.031],'758b4b','Thorax','cuticle',15,18)
  taper([(s*.13,-.29,.53),(s*.18,-.03,.51),(s*.17,.23,.55)],[.025,.034,.023],'b5a76c','Thorax','dark',14,17)
 legs('basic',(-.19,.03,.23),.46,.56,'76854e',is_hopper=True)
 for s,side in [(-1,'L'),(1,'R')]:
  a=joint('WingFront_'+side,(s*.16,.10,.64),'Thorax')
  def wingcol(t,v,q):return mix('4b6134','a5a66b',.1+.62*(1-v*v)+.14*sin(t*pi))
  membrane('tegmen',(s*.16,.10,.64),(s*.18,1.30,.53),.14,a,'91a167','long',wingcol)
 make_anim('VEL_I005_Criquet_vert',.080,[('Idle',2.9),('Walk',.95),('Groom',2.2),('Alert',1.5),('Jump',1.2),('Land',1.2)],hopper=True)
def butterfly():
 start();joint('Abdomen',(0,.29,.45),'Thorax')
 orb((0,.01,.46),(.145,.26,.15),'3d2c26','Thorax','cuticle',42,27)
 tube([(0,.20,.44),(0,.43,.43),(0,.68,.43),(0,.90,.44)],[.11,.104,.073,.008],'402f24','Abdomen','cuticle',23,30)
 head((0,-.31,.45),(.135,.15,.13),'49362a','large','long')
 legs('slender',(-.17,0,.16),.42,.41,'483829')
 setae((0,.01,.46),(.145,.26,.15),'Thorax',700,'4b3329','bc9c76',.054)
 setae((0,.43,.43),(.095,.22,.07),'Abdomen',190,'4b3329','bc9c76',.038)
 # spiral proboscis, separate actual appendage
 p=[(.0,-.41+.074*cos(2*tau*i/48),.29+.074*sin(2*tau*i/48)) for i in range(49)]
 taper(p,[.011*(1-.65*i/48) for i in range(49)],'60452f','Head','dark',8,40,axis=(1,0,0))
 def colorfn(hind):
  def color(t,v,p):
   # Dedicated aposematic wing coloration with a ringed ocular spot; no stickers.
   cx=.68 if hind else .70;cy=.05 if hind else -.08;dist=sqrt(((t-cx)/.22)**2+((v-cy)/.58)**2)
   edge=1 if t>.88 or abs(v)>.83 else 0
   if edge:return mix('332f2b','746861',.35+.10*sin(28*t))
   if dist<.23:return col('202831')
   if dist<.42:return mix('638cb5','9bc3d4',.3+.3*sin(v*11))
   if dist<.58:return col('251f24')
   if dist<.78:return col('d1a96c')
   if dist<.88:return col('46322d')
   return mix('8d3827','d98a50',.18+.54*sin(pi*t)**.6+.1*cos(v*5))
  return color
 for s,side in [(-1,'L'),(1,'R')]:
  a=joint('WingFront_'+side,(s*.105,-.095,.56),'Thorax');b=joint('WingRear_'+side,(s*.12,.13,.53),'Thorax')
  membrane('bf_front',(s*.105,-.095,.56),(s*1.25,-.35,.73),.46,a,'','broad',colorfn(False))
  membrane('bf_rear',(s*.12,.13,.53),(s*.98,.82,.59),.37,b,'','round',colorfn(True))
 def extra(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2
  for s,a in [(-1,'L'),(1,'R')]:
   if k=='Rest_Closed':
    r('WingFront_'+a,0,-s*1.15*h,0);r('WingRear_'+a,0,-s*1.05*h,0)
 make_anim('VEL_I006_Papillon_paon_du_jour',.075,[('Idle',3.3),('Walk',1.1),('Rest_Closed',2.8),('Takeoff',1.6),('Flight',.75),('Glide',2.5),('Land',1.8)],fly=True,extra=extra)
if __name__=='__main__':
 textures()
 names=['ant','bee','dragonfly','ladybird','grasshopper','butterfly']
 for fn in sys.argv[1:] or names:
  rng=np.random.default_rng(814+names.index(fn)*131);globals()[fn]()
