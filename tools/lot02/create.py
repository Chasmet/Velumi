from meshkit import *
import sys
import random
from PIL import Image
from scipy.ndimage import gaussian_filter
random.seed(811)
# Procedural micro-detail albedo maps. All colors and patterns are authored here.
def textures():
 rng=np.random.default_rng(42);n=512
 y,x=np.mgrid[0:n,0:n]/n
 def cloud(sig):
  a=gaussian_filter(rng.normal(size=(n,n)),sig,mode='wrap');return a/(a.std()+1.e-6)
 for name in ('bark','stone','scale','leaf','wing'):
  k=cloud(9);m=cloud(.7);a=cloud(3)
  if name=='bark':
   groove=np.sin(2*pi*(x*13+.18*np.sin(y*12*pi)+.12*k));grain=(.68+.21*np.sign(groove)*np.abs(groove)**.4+.045*a+.035*m)
  elif name=='stone':grain=.82+.08*k+.045*a+.03*m
  elif name=='scale':
   xx=(x*15+(np.floor(y*20)%2)*.5)%1-.5;yy=(y*20)%1-.5;edge=np.maximum(abs(xx)*.85,abs(yy)+.27*abs(xx));grain=.87-.22*np.clip((edge-.34)*7,0,1)+.07*k+.025*m
  elif name=='leaf':grain=.82+.10*np.cos(x*2*pi*22+np.sin(y*2*pi*8))+.035*a
  else:grain=.86+.06*np.cos(x*2*pi*55+np.sin(y*2*pi*14))+.07*m+.03*k
  data=np.repeat(np.clip(grain[...,None]*255,0,255).astype('uint8'),3,axis=2);Image.fromarray(data).save(name+'.jpg',quality=91,subsampling=0)
M={
 'fur':('Pelage fin',.76,0,'fur',None),'ink':('Obsidienne',.30,0,None,None),
 'eye':('Iris vivant',.24,0,'iris',None),'spark':('Reflet humide',.18,0,None,[.4,.48,.55]),
 'bark':('Écorce veinée',.87,0,'bark',None),'wood':('Bois doré ancien',.66,0,'bark',None),
 'rock':('Ardoise minérale',.88,0,'stone',None),'fabric':('Feuillage',.62,0,'leaf',None),
 'trim':('Veines dorées',.42,.25,None,None),'gem':('Sève enchantée',.28,.13,None,[.12,.65,.38]),
 'amber':('Ambre vivant',.31,.10,None,[.9,.27,.035]),'scale':('Écailles nacrées',.44,.13,'scale',None),
 'wing':('Membrane irisée',.43,.10,'wing',None)}
def start():bones.clear();gs.clear();bone('Root',[0,0,0])
def orb(p,r,c,b,mat='fur',n=30,m=17):pearl(p,r,c,b,mat,n,m)
def joint(k,p,parent):bone(k,p,parent);return k
def limb(pts,r,c,a,b,mat='fur',n=19,m=17):
 tube(pts,r,c,lambda t:W(a,b,S(.33,.67,t)),mat,n,m,repeat=2)
def gem(p,r,c,b,mat='gem'):
 # faceted asymmetric crystal point
 a=V(p);r=V(r)
 def f(u,t):
  w=1.0 if 0.32<t<.68 else (t/.32 if t<=.32 else (1-t)/.32)
  th=tau*u;return a+V([r[0]*w*cos(th),r[1]*w*sin(th),r[2]*(2*t-1)]),mix(c,'edffb9',.22+.25*sin(th+t*2)),(u,t),b
 gs[mat].grid(6,5,f,False,True)
def eye(p,r,b,color='ffffff',side=0):
 # protruding lenticular iris, rim, gloss. Front is -Y.
 x,y,z=p;orb((x,y+.015,z),(r[0]*1.17,r[1]*1.06,r[2]*1.13),'291e24',b,'ink',24,14)
 def f(u,t):
  a=tau*u;rr=t;return V([x+r[0]*rr*cos(a),y-r[1]*sqrt(max(0,1-rr*rr)),z+r[2]*rr*sin(a)]),color,(.5+.5*rr*cos(a),.5+.5*rr*sin(a)),b
 gs['eye'].grid(32,12,f,True,True)
 orb((x-r[0]*.27,y-r[1]*.83-.003,z+r[2]*.32),(r[0]*.16,r[1]*.18,r[2]*.17),'ffffff',b,'spark',10,7)
def vine(pts,b,c='629c39',n=5):
 tube(pts,[.026]*(len(pts)-1)+[.001],c,b,'fabric',8,len(pts)*2)
 for i,p in enumerate(pts[1:-1:2]):
  p=V(p);q=p+V([.13*(-1)**i,-.08,.14]);leaf(p,q,.055,(0,-.045,0),(1,0,0),'1c724c','9cce59',b,True,'fabric',6)
def ruff(p,q,r,b,c1,c2,mat='fur'):
 p,q=V(p),V(q);tube([p,p*.62+q*.38+V([0,-r*.2,r*.18]),q],[r,r*.68,.001],lambda t,a,p:mix(c1,c2,t),b,mat,11,8)
def render_anim(name,clips,fn):
 used={x:M[x] for x in gs.keys()}
 def pose(k,t):
  R={};L={};Sc={}
  def r(b,x=0,y=0,z=0):R[b]=xyz([x,y,z])
  def l(b,x=0,y=0,z=0):
   p,pa=bones[b];L[b]=xyz(p-(bones[pa][0] if pa else V([0,0,0]))+V([x,y,z]))
  def sc(b,x,y,z):Sc[b]=[x,z,y]
  fn(k,t,r,l,sc)
  return R,L,Sc
 save(name,used,clips,pose)
def bramor():
 start();joint('Hips',(0,0,1.35),'Root');joint('Torso',(0,0,2.1),'Hips');joint('Head',(0,-.13,3.55),'Torso')
 # substantial gnarled trunk, carved shoulders, emerald core in visible heart-shaped recess
 tube([(0,.08,1.21),(0,.03,1.80),(0,.12,2.50),(0,.05,3.16),(0,-.02,3.55)],[(.65,.43),(.79,.52),(.91,.52),(1.0,.48),(.47,.35)],lambda t,a,p:mix('503024','936044',.24+.32*sin(7*a+4*t)**2),lambda t:W('Hips','Torso',S(.15,.55,t)),'bark',38,25,repeat=2)
 orb((0,-.495,2.68),(.46,.20,.53),'172d23','Torso','rock')
 gem((0,-.73,2.68),(.31,.18,.45),'41ef9b','Torso')
 for s,side in [(-1,'L'),(1,'R')]:
  a=joint('Arm_'+side,(s*.75,0,3.17),'Torso');f=joint('Forearm_'+side,(s*1.35,-.07,2.16),a);h=joint('Hand_'+side,(s*1.52,-.30,.98),f)
  le=joint('Leg_'+side,(s*.48,.07,1.57),'Hips');sh=joint('Shin_'+side,(s*.59,.15,.84),le);ft=joint('Foot_'+side,(s*.70,-.06,.27),sh)
  # shoulder boulder and strips hugging silhouette
  orb((s*.88,.04,3.20),(.54,.51,.48),lambda t,a,p:mix('334a37','9c9673',.24+.49*t),a,'rock')
  limb([(s*.87,.02,3.13),(s*1.22,-.02,2.71),(s*1.35,-.07,2.16),(s*1.47,-.15,1.75)],[.39,.31,.25,.26],'785237',a,f,'bark',23,20)
  limb([(s*1.35,-.07,2.22),(s*1.53,-.17,1.60),(s*1.52,-.30,.98),(s*1.53,-.35,.67)],[.26,.34,.22,.21],'634326',f,h,'bark',25,20)
  orb((s*1.56,-.30,.94),(.31,.29,.27),'6c5136',h,'rock')
  for i in range(4):
   x=s*(1.34+.14*i);tube([(x,-.4,.91),(x+s*.035,-.46,.63),(x+s*.035,-.54,.40),(x+s*.02,-.64,.55)],[.101,.095,.074,.008],lambda t,a,p:mix('503922','c29b60',t),h,'wood',12,10)
  tube([(s*.49,.04,1.63),(s*.58,.15,.84),(s*.70,-.06,.27)],[.35,.30,.27],lambda t,a,p:mix('493424','9b7650',t),lambda t:W(le,sh,S(.21,.70,t)),'bark',23,19)
  orb((s*.70,-.15,.22),(.40,.49,.20),'574c31',ft,'bark')
  for i in range(3):ruff((s*(.47+.23*i),-.22,.20),(s*(.46+.24*i),-.73,.07),.13,ft,'765038','ac9563','wood')
  # broad overlapping plates, swept wood ridge around chest core
  for i in range(6):
   z=1.66+.23*i;q=V([s*(.22+.02*i),-.52,z+.05]);p=V([s*(.64+.045*i),-.14,z+.29])
   tube([q,V([s*(.45+.03*i),-.56,z+.15]),p],[.055,.16,.11],lambda t,a,p:mix('815534','c19762',.2+.65*t),'Torso','wood',12,9)
  for i in range(7):
   z=1.12+.27*i;b=f if z<2.1 else a;x=s*(1.54-.25*max(0,z-2.1))
   ruff((x-s*.10,-.27,z),(x+s*.30,-.20,z+.35),.13,b,'66513a','a28b59','wood')
  for j in range(10):
   u=j/9;ang=j*2.399
   p=V([s*.91+.39*cos(ang),.28*sin(ang),3.48+.18*sin(pi*u)])
   q=p+V([.16*cos(ang),.15*sin(ang),.27+.11*sin(j*2.1)])
   leaf(p,q,.095,(0,.02,.025),(1,0,.4),'2d5a39','9ac65a',a,True,'fabric',8)
  for i in range(4):
   p=V([s*(.78+.12*i),-.29,3.23-.13*i]);gem(p,(.076,.042,.18),'54beba',a,'gem')
  vine([(s*.67,-.23,3.09),(s*.97,-.46,2.90),(s*1.23,-.27,2.65),(s*1.31,-.27,2.43)],a)
  # roots on back
  for j in range(3):
   p=(s*(.29+j*.15),.40,2.8-j*.34);q=(s*(.68+j*.09),.55,3.52-j*.15)
   ruff(p,q,.15,'Torso','513a24','90895b','wood')
 # sculpted head, carved face with angular brow and mouth
 orb((0,-.18,3.94),(.49,.43,.48),lambda t,a,p:mix('573622','947a4b',.18+t*.66),'Head','bark',40,24)
 orb((0,-.51,3.84),(.37,.13,.20),'352e23','Head','rock')
 for s in [-1,1]:
  orb((s*.18,-.557,4.0),(.18,.068,.115),'142c23','Head','ink')
  orb((s*.18,-.622,4.005),(.109,.033,.061),'9eff92','Head','gem')
  tube([(s*.018,-.53,4.135),(s*.19,-.60,4.15),(s*.39,-.42,4.25)],[.055,.12,.038],'a58456','Head','wood',16,10)
  ruff((s*.27,-.30,3.90),(s*.45,-.08,3.54),.14,'Head','79573c','aa955d','wood')
  # twisted horn branches with clusters of leaves
  for j in range(2):
   p=V([s*(.26+.18*j),.02,4.21]);q=p+V([s*(.32+.14*j),.07, .62-.16*j]);tip=q+V([s*.18,-.12,.38-.05*j])
   tube([p,p*.43+q*.57,q,tip],[.14,.11,.06,.003],'795436','Head','bark',19,14,repeat=2)
   for i in range(4):
    st=q*.55+tip*.45+V([.014*i,0,-.036*i]);end=st+V([s*(.22-.02*i),.08*sin(i),.18+.04*i])
    leaf(st,end,.07,(0,.025,0),(0,1,.1),'327449','a6d86a','Head',True,'fabric',8)
 gem((0,-.51,4.28),(.10,.065,.18),'6bffb5','Head','gem')
 line([(-.24,-.64,3.83),(0,-.66,3.79),(.24,-.64,3.83)],.025,'231e1a','Head','ink',12,15)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2
  r('Torso',.018*sin(u),0,.025*sin(u));r('Head',.045*sin(u),0,.08*sin(u));l('Hips',0,0,.022*sin(u))
  for s,side in [(-1,'L'),(1,'R')]:
   a='Arm_'+side;f='Forearm_'+side;hand='Hand_'+side;le='Leg_'+side;sh='Shin_'+side;ft='Foot_'+side
   r(a,.045*sin(u+s),0,s*.035*sin(u));r(f,.08*sin(u+.4*s));r(hand,.07*sin(u));r(le,.012*sin(u));r(sh,0);r(ft,0)
   if k=='Walk_Heavy':
    v=sin(u+s*pi/2);r(le,.29*v);r(sh,-.33*max(v,0));r(ft,-.18*v);r(a,-.27*v)
   if k=='Root_Slam':
    # raise both arms, then strike forward and recover
    v=sin(pi*t)**2;r(a,-2.16*v,0,s*.16*v);r(f,-.68*v);r('Torso',.26*v);r('Head',-.18*v);l('Hips',0,0,-.12*v)
   if k=='Stagger':r(a,.38*h,0,s*.38*h);r('Torso',-.22*h,0,.16*sin(2*u)*h);r('Head',.20*h)
   if k=='Roar':r(a,-.4*h,0,s*.27*h);r('Head',.22*h);r('Torso',-.16*h)
 render_anim('VEL_B001_Bramor_V2',[('Idle_Guardian',3.6),('Walk_Heavy',2.2),('Root_Slam',2.0),('Stagger',1.25),('Roar',2.3)],anim)
def luminelle():
 start();joint('Body',(0,0,.26),'Root');joint('Head',(0,-.28,.30),'Body');joint('Abdomen',(0,.17,.22),'Body')
 orb((0,.015,.26),(.145,.26,.13),'536357','Body','fur')
 orb((0,.32,.23),(.12,.27,.11),lambda t,a,p:mix('774a2d','eed982',.15+.65*t),'Abdomen','scale')
 for i in range(5):orb((0,.18+i*.068,.24),(.123-i*.015,.040,.104-i*.012),'bba85b','Abdomen','scale',18,12)
 orb((0,.55,.24),(.07,.10,.072),'d3ff91','Abdomen','amber')
 orb((0,-.25,.285),(.143,.15,.13),'455c50','Head','fur')
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.083,-.369,.303),(.065,.037,.078),'Head','aaffff')
  a=joint('Antenna_'+side,(s*.06,-.31,.37),'Head')
  tube([(s*.06,-.31,.37),(s*.16,-.45,.49),(s*.25,-.53,.61),(s*.30,-.60,.53)],[.018,.016,.010,.001],'f1c97b',a,'trim',9,16)
  for j in range(5):
   p=V([s*(.12+j*.026),-.40-j*.025,.44+j*.025]);leaf(p,p+V([s*.07,-.04,.04]),.020,(0,.008,0),(0,1,0),'ad944b','f6edb4',a,False,'fabric',5)
  for j in range(3):
   b=joint('Leg_'+side+str(j),(s*.085,-.15+j*.15,.22),'Body')
   tube([(s*.085,-.15+j*.15,.22),(s*.219,-.11+j*.15,.095),(s*.27,-.17+j*.15,.025)],[.019,.013,.003],'9c8550',b,'trim',8,8)
  for upper in [True,False]:
   b=joint(('WingFront_' if upper else 'WingRear_')+side,(s*.105,-.095 if upper else .07,.27),'Body')
   pivot=V([s*.105,-.095 if upper else .07,.27])
   # scalloped forewing and tail-shaped rearwing; radial curved veins and layered eyespots
   def pos(u,v):
    a=pi*u;rs=sin(a)**.72
    if upper:outer=V([s*(.055+1.00*rs*(1+.07*sin(8*a))),-.63*cos(a)-.17,.085*sin(a)])
    else:outer=V([s*(.065+.70*rs*(1+.12*sin(7*a))),.38-.50*cos(a)+.11*sin(3*a),-.02+.05*sin(a)])
    return pivot*(1-v)+(pivot+outer)*v+V([0,0,.075*sin(pi*v)*sin(a)])
   def f(u,v):
    p=pos(u,v)
    colr=pal([(0,'342e39'),(.22,'235b67'),(.48,'168b90'),(.64,'60c8a9'),(.83,'f3bc61'),(.92,'873d38'),(1,'332a39')],v)
    outline=S(.83,.93,v);colr=mix(colr,'301e39',outline*.8)
    spots=0
    for mid in ([.26,.66] if upper else [.50]):
     d=hypot((u-mid)*3.9,(v-.70)*3.8);a=1-S(.47,.53,d)
     if a>0:colr=mix(colr,pal([(0,'f0ffde'),(.14,'204e68'),(.27,'16263f'),(.37,'fead6a'),(.46,'fbe7a1'),(.53,'ac523d')],d),a)
    colr=mix(colr,'ffdc8a',.82*S(.95,.90,v)*S(.85,.90,v)*max(0,sin(u*29*pi))**3)
    return p,colr,(u,v),b
   gs['wing'].grid(56,24,f,s==1)
   for j in range(1,12):
    u=j/12;ps=[pos(u,v)+V([0,0,.006]) for v in np.linspace(.08,.98,9)];line(ps,.006 if j%3 else .009,'d5b27a',b,'trim',7,12)
   line([pos(u,.991)+V([0,0,.004]) for u in np.linspace(0,1,42)],.009,'deb785',b,'trim',7,42)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.075*sin(u),0,.035*sin(u));r('Head',.06*cos(u),0,.09*sin(u));r('Abdomen',.12*sin(u))
  for s,side in [(-1,'L'),(1,'R')]:
   amp=1.05 if k=='Flight_Hover' else .18 if k=='Flight_Glide' else .10
   v=amp*sin(u*(3 if k=='Flight_Hover' else 1))
   rest=s*.78 if k=='Rest_Wings' else 0
   r('WingFront_'+side,0,s*v+rest,s*.06*sin(u));r('WingRear_'+side,0,s*(v*.82+.12*sin(u+.5))+rest,-s*.07*sin(u))
   r('Antenna_'+side,.12*sin(u+s)); 
   for j in range(3):r('Leg_'+side+str(j),.13*sin(u+j),0,s*.08*sin(u+j))
  if k=='Flight_Hover':l('Root',0,0,.065*sin(u*2))
  else:l('Root',0,0,0)
 render_anim('VEL_F001_Luminelle_V2',[('Flight_Hover',1.2),('Flight_Glide',2),('Rest_Wings',3)],anim)

def sylvandre():
 start();joint('Hips',(0,.43,.85),'Root');joint('Chest',(0,-.33,1.00),'Hips');joint('Neck',(0,-.43,1.09),'Chest');joint('Head',(0,-.61,1.62),'Neck');joint('Tail',(0,.83,1.04),'Hips')
 def coat(t,a,p):
  x,y,z=p;return mix('9f6434','ecba77', S(.2,.8,t)*.35+S(1.02,.68,z)*.4)
 orb((0,.20,.88),(.30,.70,.34),coat,'Hips','fur',40,24)
 orb((0,-.31,.96),(.29,.34,.36),'b98548','Chest','fur',36,24)
 limb([(0,-.34,.99),(0,-.48,1.25),(0,-.56,1.52),(0,-.61,1.68)],[.245,.23,.17,.13],lambda t,a,p:mix('b2713e','f2d2a0',.18+.75*S(0,-.3,p[1]+.5)),'Chest','Neck','fur',26,18)
 # long muzzle, smooth close-fitting face and cheek patches
 orb((0,-.66,1.66),(.236,.28,.238),'cb965c','Head','fur',40,24)
 orb((0,-.91,1.55),(.155,.19,.132),'f4d5a5','Head','fur',30,18)
 orb((0,-1.06,1.58),(.097,.058,.052),'34252b','Head','ink',24,14)
 line([(-.085,-1.031,1.51),(0,-1.065,1.50),(.085,-1.031,1.51)],.008,'704332','Head','ink',8,16)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.144,-.868,1.71),(.088,.046,.104),'Head','e3fff3')
  orb((s*.17,-.79,1.78),(.074,.05,.033),'ffe1ae','Head','fur')
  e=joint('Ear_'+side,(s*.17,-.53,1.77),'Head')
  p=V([s*.12,-.57,1.76]);q=V([s*.45,-.49,2.08])
  ruff(p,q,.112,e,'926146','c69e64','fur')
  leaf(p+V([0,-.052,.014]),q+V([0,-.054,-.032]),.080,(0,-.018,.015),(s*.6,0,-.8),'b67159','fdd6b6',e,False,'fur',12)
  # branched fern-antlers and hanging seed jewels
  pts=[(s*.115,-.54,1.84),(s*.18,-.46,2.13),(s*.31,-.34,2.40),(s*.39,-.30,2.54)]
  tube(pts,[.069,.054,.037,.005],'977447','Head','wood',19,18)
  for j in range(3):
   p=V([s*(.18+.07*j),-.43+.04*j,2.12+.13*j]);q=p+V([s*(.19-.018*j),-.04,.20+.05*j])
   tube([p,(p+q)*.5+V([0,-.015,.025]),q],[.043,.027,.001],'c49e60','Head','wood',12,10)
   for i in range(2):
    tip=p+(q-p)*(.45+.4*i);leaf(tip,tip+V([s*.12,-.045,.13]),.047,(0,-.02,0),(1,0,0),'2a835a','b2e171','Head',True,'fabric',8)
  gem((s*.18,-.46,2.13),(.035,.032,.066),'8ef5be','Head')
  for k,y in [('Front',-.36),('Hind',.61)]:
   x=.19;pa='Chest' if k=='Front' else 'Hips'
   a=joint(k+'_'+side,(s*x,y,.88),pa);b=joint(k+'Shin_'+side,(s*.21,y+(.055 if k=='Front' else -.08),.43),a);f=joint(k+'Hoof_'+side,(s*.20,y-.01,.095),b)
   limb([(s*x,y,.96),(s*.205,y,.73),(s*.21,y+(.055 if k=='Front' else -.08),.43),(s*.20,y-.01,.11)],[.118,.096,.060,.043],lambda t,a,p:mix('b58749','5d3229',S(.40,.98,t)),a,b,'fur',21,19)
   orb((s*.2,y-.04,.072),(.069,.10,.064),'42332b',f,'ink')
   for j in range(2):orb((s*.2+(.028 if j else -.028),y-.09,.06),(.035,.065,.045),'564437',f,'ink',14,8)
  for j in range(7):
   y=-.03+.10*(j%4);z=1.01+.095*(j//4);orb((s*(.286-.03*(j//4)),y,z),(.011,.045,.032),'ffe9b8','Hips','fur',12,7)
 # tufted leafy mantle, chest fur and tail
 for j in range(5):
  x=(j-2)*.079;ruff((x,-.53,1.24),(x*1.1,-.60,1.02-.06*(1-abs(x))),.055,'Chest','ddae68','fff1cd')
 for j in range(8):
  y=-.20+j*.112;p=V([(-1)**j*.04,y,1.23]);leaf(p,p+V([(-1)**j*.19,.16,.12]),.085,(0,0,.02),(1,0,0),'257453','97bd5a','Hips',True,'fabric',8)
 ruff((0,.79,1.05),(0,1.03,1.20),.105,'Tail','a16a38','f6d69d')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Hips',0,0,.014*sin(u*2));r('Chest',.025*sin(u));r('Neck',.025*sin(u));r('Head',.025*cos(u),0,.07*sin(u));r('Tail',.08*sin(u),0,.25*sin(u))
  for s,side in [(-1,'L'),(1,'R')]:
   r('Ear_'+side,0,s*.08*sin(u+s),s*.09*sin(u))
   for k2 in ['Front','Hind']:
    a=k2+'_'+side;b=k2+'Shin_'+side;c=k2+'Hoof_'+side
    v=sin(u+s*pi/2+(pi if k2=='Hind' else 0));amp=.37 if k=='Walk' else .64 if k=='Run' else 0
    r(a,amp*v);r(b,-amp*.9*max(v,0));r(c,-amp*.24*v)
  if k=='Graze':r('Neck',.87*h);r('Head',.45*h)
  if k=='Run':l('Hips',0,0,.050*(1-cos(u*2)))
  if k=='Alert':r('Head',-.22*h,0,.4*h);r('Neck',-.13*h)
 render_anim('VEL_F002_Sylvandre_V2',[('Idle_Breathing',4),('Walk',1.2),('Run',.8),('Graze',4),('Alert',2.2)],anim)
def grenouille():
 start();joint('Body',(0,.10,.34),'Root');joint('Head',(0,-.25,.44),'Body')
 def skin(t,a,p):
  x,y,z=p;sp=.28*sin(x*23+y*38)*sin(z*36-y*11);return mix('2b6653','9bd779',.32+.42*t+sp)
 orb((0,.12,.34),(.38,.47,.32),skin,'Body','scale',40,24)
 orb((0,-.23,.43),(.36,.34,.25),skin,'Head','scale',40,24)
 orb((0,-.30,.27),(.29,.33,.15),'f6d69d','Head','fur',30,20)
 # smile, cheeks, glinting eyes
 line([(-.27,-.46,.375),(-.17,-.53,.342),(0,-.574,.33),(.17,-.53,.342),(.27,-.46,.375)],.009,'274336','Head','ink',8,20)
 for s,side in [(-1,'L'),(1,'R')]:
  e=joint('Eye_'+side,(s*.227,-.32,.62),'Head');orb((s*.238,-.25,.626),(.16,.18,.165),'71ac68',e,'scale',30,18)
  eye((s*.238,-.396,.645),(.112,.060,.125),e,'fffacc')
  orb((s*.26,-.46,.39),(.060,.028,.035),'f4b184','Head','fur',16,10)
  orb((s*.065,-.54,.455),(.014,.013,.012),'25473b','Head','ink',12,8)
  a=joint('Upper_'+side,(s*.28,.14,.34),'Body');b=joint('Shin_'+side,(s*.39,.27,.15),a);f=joint('Foot_'+side,(s*.40,-.03,.095),b)
  # powerful thigh and folded frog shin 
  orb((s*.36,.22,.29),(.23,.29,.21),lambda t,a,p:mix('316448','8dc671',t),a,'scale',30,18)
  limb([(s*.40,.29,.25),(s*.49,.14,.15),(s*.40,-.03,.095)],[.12,.10,.067],'5a9b61',a,b,'scale',20,16)
  for j in range(3):
   x=s*(.25+.13*j);tube([(s*.40,-.02,.095),(x,-.13-.018*j,.075),(x+s*.026,-.26,.045)],[.047,.042,.022],'87bb73',f,'scale',11,9)
   orb((x+s*.026,-.26,.047),(.044,.045,.025),'c8df92',f,'scale',16,9)
  c=joint('Arm_'+side,(s*.26,-.29,.34),'Body');d=joint('Hand_'+side,(s*.27,-.43,.09),c)
  limb([(s*.25,-.28,.39),(s*.31,-.34,.20),(s*.27,-.43,.09)],[.092,.065,.044],'69a568',c,d,'scale',16,14)
  for j in range(3):
   x=s*(.19+j*.075);tube([(s*.27,-.43,.09),(x,-.50,.065),(x+s*.015,-.57,.04)],[.023,.022,.012],'97c784',d,'scale',8,7)
   orb((x+s*.015,-.57,.04),(.028,.03,.021),'d2e6a3',d,'scale',12,7)
 for j in range(12):
  u=tau*j/12;x=.25*cos(u);y=.14+.25*sin(u);z=.52+.08*sin(j*2.7);orb((x,y,z),(.045,.054,.03),'c7da83','Body','scale',12,8)
 # rounded leaf parasol on back, golden edge and veins
 for j in range(5):
  a=tau*j/5;p=V([0,.27,.63]);q=p+V([.36*cos(a),.30*sin(a),.12+.05*sin(2*a)])
  leaf(p,q,.14,(0,0,.045),(cos(a+pi/2),sin(a+pi/2),0),'25684d','98cb64','Body',True,'fabric',13)
 gem((0,.28,.75),(.055,.055,.11),'f3cf70','Body','amber')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2
  l('Root',0,0,.58*h if k=='Jump' else 0);r('Body',.025*sin(u));r('Head',.055*sin(u),0,.09*sin(u));sc('Body',1+.03*sin(u),1+.03*sin(u),1-.025*sin(u))
  for s,side in [(-1,'L'),(1,'R')]:
   r('Eye_'+side,0,.04*sin(u));r('Upper_'+side,.13*sin(u+s));r('Shin_'+side,-.13*sin(u+s));r('Foot_'+side,0)
   r('Arm_'+side,.10*sin(u+s));r('Hand_'+side,.08*sin(u+s))
   if k=='Jump':r('Upper_'+side,-.83*h);r('Shin_'+side,.84*h);r('Arm_'+side,.45*h)
   if k=='Swim':r('Upper_'+side,.55*sin(u));r('Shin_'+side,-.64*sin(u));r('Arm_'+side,-.3*sin(u+s))
   if k=='Croak':sc('Head',1+.07*h,1+.07*h,1+.10*h)
   if k=='Idle_Breathing':
    z=max(exp(-((t-.35)/.035)**2),exp(-((t-.77)/.035)**2));sc('Eye_'+side,1,1,1-.94*z)
 render_anim('VEL_F003_Nymbrelle',[('Idle_Breathing',3.3),('Jump',1.25),('Swim',1.5),('Croak',2.2)],anim)

def nacreon():
 start();joint('Body',(0,-.52,1.08),'Root');joint('Head',(0,-1.34,1.25),'Body')
 pts=V([(0,-.92,1.05),(0,-.25,1.03),(0,.55,1.0),(.03,1.30,1.05),(.16,2.14,1.20),(.44,2.85,1.48),(.70,3.33,1.64)])
 for i,p in enumerate(pts[2:]):joint('Tail'+str(i),p,'Body' if i==0 else 'Tail'+str(i-1))
 def bodyweight(t):
  a=t*(len(pts)-1);i=int(a);names=['Body','Body','Tail0','Tail1','Tail2','Tail3','Tail4']
  return W(names[min(i,6)],names[min(i+1,6)],a-i)
 def skin(t,a,p):return mix('23566f','69c9c4',.35+.29*cos(a*3+2*t)+.18*sin(a*7)**2)
 tube(pts,[(.62,.56),(.79,.65),(.70,.56),(.48,.42),(.29,.25),(.19,.16),(.055,.06)],skin,bodyweight,'scale',42,42,repeat=3)
 orb((0,-1.29,1.24),(.64,.74,.56),lambda t,a,p:mix('1e5066','92d7ca',S(.05,.95,t)),'Head','scale',42,24)
 orb((0,-1.86,1.07),(.44,.49,.25),'b5e3d3','Head','scale',30,18)
 line([(-.41,-1.98,1.08),(-.26,-2.16,1.00),(0,-2.26,1.01),(.26,-2.16,1.0),(.41,-1.98,1.08)],.032,'243d4a','Head','ink',11,20)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.407,-1.72,1.44),(.175,.088,.155),'Head','e7ffd1')
  tube([(s*.16,-1.66,1.67),(s*.43,-1.52,1.74),(s*.62,-1.30,1.66)],[.064,.107,.04],'c3b57f','Head','rock',14,12)
  # swept crest, layered cheek fins and gill slits
  for j in range(4):
   p=V([s*(.47+.045*j),-1.42+.18*j,1.42-.10*j]);q=p+V([s*(.48+.09*j),.34+.055*j,.20-.10*j])
   leaf(p,q,.12,(0,.02,.02),(0,0,1),'2b7c88','eac888','Head',True,'fabric',10)
  for i in range(3):
   p=V([s*.61,-1.18+.13*i,1.08]);line([p+V([0,-.025,-.16]),p+V([s*.02,0,0]),p+V([0,.03,.18])],.021,'1f4452','Head','ink',8,12)
  for j in range(2):
   p=V([s*(.26+.19*j),-1.16+.10*j,1.57]);q=p+V([s*.26,.27,.65-.10*j]);tube([p,p*.42+q*.58+V([0,0,.075]),q],[.12,.077,.001],'d6c284','Head','rock',18,12)
  f=joint('Fin_'+side,(s*.53,-.42,1.0),'Body')
  # broad paddle-like fin and articulated trailing filaments
  p=V([s*.55,-.48,1.0]);q=V([s*1.64,.42,.67])
  for j in range(4):
   base=p+V([0,j*.10,-.01]);tip=q+V([s*.11*sin(j*1.8),.22*j,-.06*j])
   leaf(base,tip,.21,(0,0,.065),(0,1,0),'187c8b','c8c279',f,True,'wing',15)
   ruff(base,tip,.037,f,'496d67','c6c08b','scale')
  b=joint('FinRear_'+side,(s*.35,1.10,1.0),'Tail0')
  leaf((s*.35,1.1,1.0),(s*1.05,1.93,.86),.25,(0,0,.06),(0,1,0),'236c80','8ad4c4',b,True,'wing',15)
 # articulated nacre shell plates, glowing jewels along the back
 for j in range(10):
  t=.085+.073*j;i=min(5,int(t*6));v=t*6-i;p=pts[i]*(1-v)+pts[i+1]*v;rr=[.62,.79,.70,.48,.29,.19,.055][i]*(1-v)+[.62,.79,.70,.48,.29,.19,.055][i+1]*v
  b='Body' if i<2 else 'Tail'+str(i-2)
  for s in [-1,1]:
   a=p+V([s*rr*.48,0,rr*.69]);q=p+V([s*rr*.97,.32,rr*.96]);ruff(a,q,rr*.24,b,'4f8582','b9d1ad','rock')
  a=p+V([0,.05,rr*.94]);gem(a,(rr*.20,rr*.17,rr*.34),'72d5d4',b,'gem')
  leaf(a,a+V([0,.31,rr*.62]),rr*.21,(.025,0,0),(1,0,0),'1e778c','cdce9a',b,True,'wing',9)
 for s in [-1,1]:
  p=pts[-1];leaf(p,p+V([s*.66,.55,.31]),.29,(0,-.07,.05),(1,0,.3),'246d81','efcf8b','Tail4',True,'wing',18)
 gem((0,-1.56,1.74),(.10,.09,.135),'6bffca','Head','gem')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2
  l('Root',0,0,.10*sin(u) if k!='Lunge' else .23*h);r('Body',.035*sin(u),0,.09*sin(u));r('Head',.05*sin(u),0,-.11*sin(u))
  if k=='Lunge':r('Body',-.24*h);r('Head',.22*h);l('Root',0,-.75*h,.23*h)
  if k=='Roar':r('Head',.28*h)
  if k=='Stagger':r('Head',-.22*h,0,.32*sin(u)*h)
  for j in range(5):r('Tail'+str(j),.045*sin(u-j*.66),0,(.22 if k=='Swim' else .13)*sin(u-j*.63))
  for s,side in [(-1,'L'),(1,'R')]:
   r('Fin_'+side,0,s*.48*sin(u),.13*sin(u));r('FinRear_'+side,0,s*.31*sin(u-.6))
 render_anim('VEL_B002_Nacreon',[('Idle_Breathing',3.3),('Swim',1.75),('Lunge',2.0),('Roar',2.3),('Stagger',1.6)],anim)
if __name__=='__main__':
 textures()
 for arg in sys.argv[1:] or ['bramor','luminelle','sylvandre','grenouille','nacreon']:globals()[arg]()
