"""VELUMI lot 14. Original creatures and villagers, GLB skins and clips."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'shell':('Carapace nacrée',.58,.08,'scale',None),'cloth':('Tissu naturel',.87,0,'wing',None),'bronze':('Bronze satiné',.44,.42,'stone',None),'lume':('Sève enchantée',.31,.04,None,[.20,.50,.30]),'bill':('Corne polie',.60,.01,'stone',None),'leather':('Cuir',.72,0,'stone',None),'dress':('Toile de lin',.8,0,'leaf',None),'metal':('Acier patiné',.43,.5,'stone',None),'petal':('Pétale irisé',.62,0,'wing',None)})
def plate(p,q,w,bend,b,c1,c2,axis=(1,0,0),mat='shell',n=11,m=14):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  a=u*tau;f=sin(pi*t)**.68;pos=p+d*t+bend*sin(pi*t)+ax*cos(a)*f*w+no*sin(a)*f*w*.24
  return pos,mix(c1,c2,.18+.54*t+.18*abs(cos(a))),(u,t),b
 gs[mat].grid(n,m,fn,False,True)
def band(center,r,thick,c,b,mat='bronze',axis='z',n=28,m=8,ratio=1):
 center=V(center)
 def fn(u,t):
  a=u*tau;v=t*tau;R=r+thick*cos(v);q=V([R*cos(a),R*sin(a)*ratio,thick*sin(v)])
  if axis=='y':q=q[[0,2,1]]
  if axis=='x':q=q[[2,0,1]]
  return center+q,c,(u,t),b
 gs[mat].grid(n,m,fn,False,True)
def hippo():
 start();joint('Body',(0,0,.65),'Root');joint('Neck',(0,-.08,.88),'Body');joint('Head',(0,-.16,1.08),'Neck')
 # elegant upright body, arched chest and rolled prehensile tail
 def skin(t,a,p):return mix('427e89','d2c58f',.21+.53*t+.12*sin(5*a+4*t)**2)
 orb((0,.02,.68),(.18,.22,.28),skin,'Body','shell',36,24)
 limb([(0,-.01,.71),(0,-.075,.89),(0,-.16,1.05)],[.15,.12,.13],skin,'Neck','Head','shell',24,23)
 orb((0,-.17,1.08),(.175,.20,.18),skin,'Head','shell',34,23)
 tube([(0,-.28,1.07),(0,-.42,1.025),(0,-.52,1.02)],[.100,.067,.039],'b6cba8','Head','shell',21,20)
 orb((0,-.527,1.02),(.039,.028,.032),'a0c2ae','Head','shell',17,12)
 line([(-.027,-.545,1.021),(0,-.552,1.017),(.027,-.545,1.021)],.005,'527c77','Head','ink',7,10)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.115,-.306,1.13),(.073,.048,.077),'Head','e7efb3')
  b=joint('Fin_'+a,(s*.145,-.005,.83),'Body')
  for j in range(5):
   p=V([s*.14,-.005+.015*j,.84-.025*j]);q=V([s*(.33+.035*j),.18+.019*j,.88-.068*j])
   plate(p,q,.064,(0,.02,.012),b,'438f91','e4c78c',(0,0,1),'wing',11,16)
  for j in range(5):
   z=.48+.075*j;rr=sqrt(max(.05,1-((z-.68)/.28)**2));x=.18*rr*.48;y=.02-.22*rr*.88
   orb((s*x,y+.008,z),(.047,.036,.041),'c5d3ab','Body','shell',15,11)
  for j in range(3):
   p=(s*.12,-.09+.03*j,1.12-.06*j);q=(s*(.22+.025*j),.08+.025*j,1.15-.04*j);plate(p,q,.055,(0,.018,.02),'Head','83b6aa','e4d59e',(0,0,1),'shell',10,13)
 # continuous spiral tail in sagittal plane, weighted along rigid chain.
 pts=[(0,.06,.47),(0,.14,.27),(0,.28,.10),(0,.48,.07),(0,.62,.18),(0,.59,.34),(0,.47,.42),(0,.39,.35),(0,.43,.27)]
 for j in range(5):joint('Tail_'+str(j),pts[min(2*j,8)],'Body' if j==0 else 'Tail_'+str(j-1))
 def wt(t):
  f=t*4;j=min(3,int(f));return W('Tail_'+str(j),'Tail_'+str(j+1),f-j)
 tube(pts,[.125,.10,.079,.059,.044,.032,.022,.015,.001],skin,wt,'shell',23,72,repeat=2)
 for j in range(11):
  t=.04+j*.083;p=CubicSpline(np.linspace(0,1,len(pts)),V(pts),axis=0)(t);bb='Tail_'+str(min(4,int(t*4+.5)));rr=float(PchipInterpolator(np.linspace(0,1,len(pts)),[.125,.10,.079,.059,.044,.032,.022,.015,.001])(t))
  orb(p+V([0,rr*.68,rr*.48]),(rr*.56,rr*.34,rr*.38),'c7d7a2',bb,'shell',13,10)
 # dorsal crown, flowing fan fin
 for j in range(5):
  p=(0,-.16+.059*j,1.20-.019*j);q=(0,-.10+.085*j,1.38-.05*j)
  plate(p,q,.046,(0,.02,.02),'Head','6f9c95','f2d394',(1,0,0),'shell',11,14)
 b=joint('Dorsal',(0,.21,.70),'Body')
 for j in range(7):
  p=(0,.19,.53+.041*j);q=(0,.46+.03*sin(j*.7),.53+.052*j)
  plate(p,q,.049,(0,.01,.03),b,'498f9c','e8d099',(0,0,1),'wing',11,16)
 gem((0,-.30,1.21),(.035,.025,.048),'a9ead2','Head','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.05*sin(u),0,.07*sin(u));r('Neck',.09*sin(u));r('Head',.06*sin(u),0,.12*sin(u));l('Root',0,0,.085*sin(u))
  for j in range(5):r('Tail_'+str(j),.13*sin(u-.55*j),.085*cos(u-.5*j),.07*sin(u-.4*j))
  for s,a in [(-1,'L'),(1,'R')]:r('Fin_'+a,0,s*(.63 if k in ['Swim','Dash'] else .28)*sin(3*u),s*.09*sin(u))
  r('Dorsal',0,.30*sin(4*u))
  if k=='Swim':l('Root',0,-.18*h,.14*sin(u));r('Body',-.15*sin(u))
  if k=='Dash':l('Root',0,-.43*h,.12*h);r('Body',.24*h)
  if k=='Curl':r('Tail_0',-.30*h);r('Tail_1',-.28*h);r('Tail_2',-.24*h)
  if k=='Investigate':r('Head',.16*sin(u),0,.39*sin(u))
 render_anim('VEL_F037_Hippolume',[('Idle_Float',3.3),('Swim',1.8),('Dash',1.5),('Curl',2.4),('Investigate',2.9)],anim)
def mole():
 start();joint('Body',(0,.10,.37),'Root');joint('Chest',(0,-.22,.40),'Body');joint('Head',(0,-.43,.48),'Chest');joint('Nose',(0,-.65,.43),'Head');joint('Tail',(0,.46,.29),'Body')
 def fur(t,a,p):return mix('6d6576','c3b6b0',.18+.55*t+.09*sin(a*5))
 orb((0,.09,.38),(.33,.43,.33),fur,'Body','fur',39,25);orb((0,-.20,.40),(.29,.27,.25),fur,'Chest','fur',34,23)
 orb((0,-.42,.49),(.245,.27,.22),fur,'Head','fur',35,24)
 orb((0,-.642,.46),(.15,.16,.12),'cab8b0','Nose','fur',27,18)
 # distinctive rose-petal star nose
 orb((0,-.786,.46),(.058,.034,.052),'ba8f9b','Nose','fur',20,15)
 for j in range(10):
  a=j*tau/10;p=V([.038*cos(a),-.805,.46+.035*sin(a)]);q=V([.10*cos(a),-.828,.46+.10*sin(a)])
  plate(p,q,.024,(0,-.008,0),'Nose','b78c9c','e8b6b4',(cos(a+pi/2),0,sin(a+pi/2)),'petal',9,12)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.137,-.608,.55),(.062,.038,.061),'Head','eae2c2')
  b=joint('Ear_'+a,(s*.188,-.29,.53),'Head');orb((s*.211,-.28,.56),(.057,.044,.069),'a99ca7',b,'fur',18,12)
  for j,y in enumerate([-.29,.33]):
   l=joint('Leg_'+a+str(j),(s*.20,y,.37),'Chest' if j==0 else 'Body');h=joint('Shin_'+a+str(j),(s*.31,y+.015,.20),l);f=joint('Paw_'+a+str(j),(s*.37,y-.10,.095),h)
   limb([(s*.20,y,.37),(s*.28,y+.015,.28),(s*.31,y+.015,.20)],[.116,.085,.064],fur,l,h,'fur',17,17)
   limb([(s*.31,y+.015,.20),(s*.35,y-.025,.135),(s*.37,y-.10,.095)],[.061,.061,.055],fur,h,f,'fur',16,17)
   w=.14 if j==0 else .094
   orb((s*.37,y-.13,.075),(w,.132,.052),'b6a7ab',f,'fur',25,16)
   for k in range(4 if j==0 else 3):
    nn=4 if j==0 else 3;x=s*.37+(k-(nn-1)/2)*w*.48
    tube([(x,y-.199,.076),(x,y-.277,.046),(x+(k-(nn-1)/2)*.012,y-.337,.026)],[.031 if j==0 else .024,.023,.002],'ddd6c2',f,'bill',10,13)
  for j in range(3):
   p=V([s*.09,-.72,.49-.027*j]);q=p+V([s*.18,-.045+.03*j,.02-.03*j]);line([p,p*.5+q*.5,q],.0035,'e4dcd2','Nose','trim',6,10)
 # back mineral tufts in warm earthy palettes
 for j in range(7):
  y=-.12+.089*j;z=.38+.33*sqrt(max(.05,1-(.115/.33)**2-((y-.09)/.43)**2))
  for s in [-1,1]:
   p=(s*.115,y,z-.034);q=(s*.15,y+.038,z+.064+.014*sin(j));plate(p,q,.042,(0,0,.018),'Body','9a8474','e7c9a1',(1,0,0),'bill',9,12)
 tube([(0,.46,.29),(0,.65,.25),(0,.78,.28),(.055,.86,.33)],[.075,.050,.037,.002],fur,'Tail','fur',18,23)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.038*sin(u));r('Chest',.045*sin(u));r('Head',.05*sin(u),0,.12*sin(u));r('Nose',.08*sin(4*u));r('Tail',.12*sin(u),0,.16*sin(u));l('Root',0,0,.018*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.09*sin(u+s))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.33 if k=='Walk' else .48 if k=='Run' else .045
    r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.7*amp*max(v,0));r('Paw_'+a+str(j),.25*amp*v)
  if k=='Dig':
   r('Head',.20*h);l('Root',0,0,-.04*h)
   for j,a in enumerate(['L','R']):r('Leg_'+a+'0',.45*sin(2*u+j*pi));r('Shin_'+a+'0',-.30*max(0,sin(2*u+j*pi)))
  if k=='Sniff':r('Head',.15*sin(2*u));r('Nose',.21*sin(5*u))
  if k=='Hide':l('Root',0,0,-.13*h);r('Head',.19*h);r('Body',.10*h)
 render_anim('VEL_F038_Terramotte',[('Idle',3.6),('Walk',1.7),('Run',1.18),('Dig',2.3),('Sniff',2.4),('Hide',2.8)],anim)
def mantis():
 start();joint('Body',(0,.12,.47),'Root');joint('Thorax',(0,-.17,.73),'Body');joint('Head',(0,-.30,.94),'Thorax');joint('Abdomen',(0,.21,.44),'Body');joint('Tail',(0,.53,.42),'Abdomen')
 def skin(t,a,p):return mix('4a835d','b9d398',.16+.57*t+.10*sin(a*8+t*4))
 tube([(0,-.13,.53),(0,-.15,.68),(0,-.24,.85),(0,-.29,.90)],[.11,.105,.087,.07],skin,'Thorax','shell',24,25)
 tube([(0,.00,.50),(0,.19,.47),(0,.42,.45),(0,.64,.43),(0,.80,.41)],[(.105,.115),(.17,.14),(.155,.12),(.10,.09),(.002,.003)],skin,lambda t:W('Abdomen','Tail',S(.45,.87,t)),'shell',26,31)
 orb((0,-.087,.54),(.118,.135,.11),skin,W('Body','Thorax',.48),'shell',25,19)
 orb((0,-.30,.95),(.16,.146,.15),skin,'Head','shell',33,23)
 for s,a in [(-1,'L'),(1,'R')]:
  orb((s*.13,-.32,.99),(.103,.090,.118),'a6c38c','Head','shell',24,18)
  eye((s*.13,-.399,.995),(.082,.045,.089),'Head','eaf3b0')
  b=joint('Antenna_'+a,(s*.065,-.25,1.055),'Head')
  tube([(s*.065,-.25,1.055),(s*.115,-.23,1.20),(s*.18,-.17,1.35),(s*.22,-.13,1.39)],[.018,.014,.010,.002],'78a576',b,'shell',10,21)
  gem((s*.22,-.13,1.39),(.018,.018,.031),'c7f5a9',b,'lume')
  # grasping front limbs: raised elbow and hinged forearms
  ar=joint('Foreleg_'+a,(s*.075,-.22,.78),'Thorax');sh=joint('Forearm_'+a,(s*.25,-.36,.63),ar);cl=joint('Claw_'+a,(s*.29,-.51,.87),sh)
  limb([(s*.075,-.22,.78),(s*.18,-.27,.71),(s*.25,-.36,.63)],[.054,.043,.033],skin,ar,sh,'shell',16,18)
  limb([(s*.25,-.36,.63),(s*.26,-.44,.75),(s*.29,-.51,.87)],[.048,.060,.027],skin,sh,cl,'shell',17,19)
  tube([(s*.29,-.51,.87),(s*.30,-.60,.91),(s*.32,-.65,.84)],[.034,.024,.002],'d2d6a0',cl,'bill',12,16)
  for j in range(4):
   p=V([s*.265,-.43-.015*j,.68+.039*j]);q=p+V([s*.055,-.035,.047]);plate(p,q,.020,(0,0,.009),sh,'9fbf81','e8d4a0',(0,0,1),'bill',8,10)
  # two long walking legs on each side
  for j,y in enumerate([.03,.30]):
   l=joint('Leg_'+a+str(j),(s*.12,y,.48),'Body');h=joint('Shin_'+a+str(j),(s*.39,y+.08,.28),l);f=joint('Foot_'+a+str(j),(s*.45,y-.02,.055),h)
   limb([(s*.12,y,.48),(s*.26,y+.05,.42),(s*.39,y+.08,.28)],[.052,.034,.021],skin,l,h,'shell',14,17)
   limb([(s*.39,y+.08,.28),(s*.43,y+.025,.16),(s*.45,y-.02,.055)],[.021,.018,.013],skin,h,f,'shell',13,17)
   tube([(s*.45,y-.02,.055),(s*.50,y-.075,.022),(s*.55,y-.095,.018)],[.016,.013,.002],'c7cf9f',f,'bill',9,12)
  # leaf shaped wings closed on back (separate skeleton for flight)
  w=joint('Wing_'+a,(s*.095,.025,.53),'Body')
  for j in range(3):
   p=(s*(.065+.034*j),.02+.025*j,.54);q=(s*(.11+.045*j),.72-.075*j,.54-.018*j)
   plate(p,q,.09-.012*j,(0,.00,.085),w,'659d5d','d0dc96',(1,0,0),'fabric',15,22)
  line([(s*.10,.04,.57),(s*.125,.30,.64),(s*.15,.50,.61),(s*.115,.71,.535)],.012,'a4c481',w,'trim',9,22)
 for j in range(5):
  y=.12+j*.102;gem((0,y,.585-.017*j),(.037,.045,.055),'c2ec9d','Abdomen' if j<3 else 'Tail','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.03*sin(u));r('Thorax',.055*sin(u),0,.07*sin(u));r('Head',.06*sin(u),0,.11*sin(u));r('Abdomen',.055*sin(u));r('Tail',.08*sin(u));l('Root',0,0,.018*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Antenna_'+a,.13*sin(u+s),.14*cos(u));r('Foreleg_'+a,.08*sin(u+s));r('Forearm_'+a,.12*sin(u+s));r('Claw_'+a,.15*sin(u))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.34 if k=='Walk' else .055;r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.5*amp*max(v,0),s*.17*amp*v);r('Foot_'+a+str(j),amp*.25*v)
   r('Wing_'+a,0,s*(.80*h+.65*sin(4*u) if k=='Fly' else .08*sin(u)))
  if k=='Fly':l('Root',0,-.16*h,.30+.12*sin(u))
  if k=='Reach':
   r('Foreleg_R',-.28*h,.19*h);r('Forearm_R',-.65*h);r('Claw_R',-.24*h)
  if k=='Groom':r('Head',.22*h);r('Forearm_L',.36*h);r('Claw_L',.25*sin(3*u)*h)
  if k=='Alert':r('Thorax',-.22*h);r('Head',-.18*h);r('Foreleg_L',-.22*h);r('Foreleg_R',-.22*h)
 render_anim('VEL_F039_Mantiseve',[('Idle',3.5),('Walk',1.65),('Fly',1.5),('Reach',2.4),('Groom',3.0),('Alert',2.3)],anim)
# Two different inhabitants with body shapes and equipment unique to their roles.
def villager(blacksmith):
 # Coordinates normalized per body type. Blacksmith is broad and short, courier slim and tall.
 start();sx=1.36 if blacksmith else .90;sy=1.14 if blacksmith else .95;sz=.93 if blacksmith else 1.15
 def P(x,y,z):return (x*sx,y*sy,z*sz)
 def R(x,y,z):return (x*sx,y*sy,z*sz)
 def O(p,rad,c,b,mat='fur',n=27,m=17):orb(P(*p),R(*rad),c,b,mat,n,m)
 def T(pts,rad,c,b,mat='fur',n=15,m=19):tube([P(*p) for p in pts],[x*(sx+sy)/2 if isinstance(x,(int,float)) else (x[0]*sx,x[1]*sy) for x in rad],c,b,mat,n,m)
 def B(p,q,w,bend,b,c1,c2,axis=(1,0,0),mat='cloth',n=11,m=15):plate(P(*p),P(*q),w*(sx+sy)/2,P(*bend),b,c1,c2,axis,mat,n,m)
 def J(b,p,parent):return joint(b,P(*p),parent)
 skin='a8a39a' if blacksmith else 'a7bd9b';base='bf9874' if blacksmith else '8e7498';light='e4c6a2' if blacksmith else 'c8b7ce';leather='7b665a' if blacksmith else '806e59'
 main='716e64' if blacksmith else '668a7a';secondary='b3afa1' if blacksmith else 'd4dfb1'
 mat='rock' if blacksmith else 'fur'
 for b,p,parent in [('Hips',(0,0,.64),'Root'),('Chest',(0,0,.98),'Hips'),('Neck',(0,0,1.22),'Chest'),('Head',(0,-.015,1.44),'Neck'),('Jaw',(0,-.09,1.35),'Head'),('Bag',(0,.18,.95),'Chest')]:J(b,p,parent)
 def fabric(t,a,p):return mix(base,light,.17+.5*t+.08*sin(a*6))
 T([(0,0,.60),(0,0,.77),(0,0,1.04),(0,0,1.18)],[(.21,.145),(.19,.14),(.27,.175),(.14,.11)],fabric,lambda t:W('Hips','Chest',S(.28,.70,t)),'cloth',30,28)
 O((0,0,.64),(.215,.15,.13),base,'Hips','cloth',26,17)
 T([(0,0,1.17),(0,0,1.30),(0,-.015,1.40)],[.091,.088,.12],skin,'Neck',mat,19,20)
 O((0,-.015,1.46),(.245,.21,.25),lambda t,a,p:mix(main,secondary,.24+.48*t+.07*sin(a*6)),'Head',mat,36,23)
 O((0,-.172,1.39),(.145,.108,.103),skin,'Jaw',mat,27,19)
 O((0,-.268,1.45),(.048,.033,.040),main,'Head',mat,19,13)
 line([P(-.072,-.247,1.365),P(0,-.279,1.35),P(.072,-.247,1.365)],.010,'4c504d','Jaw','ink',7,12)
 for s,a in [(-1,'L'),(1,'R')]:
  eye(P(s*.12,-.184,1.51),R(.078,.049,.079),'Head','e9e9c2')
  T([(s*.042,-.187,1.585),(s*.12,-.205,1.59),(s*.19,-.16,1.55)],[.025,.038,.015],secondary,'Head',mat,10,14)
  e=J('Ear_'+a,(s*.19,0,1.54),'Head')
  if blacksmith:
   O((s*.23,.01,1.51),(.092,.095,.10),skin,e,'rock',20,15)
   # swept mineral horns and chiseled cheek plates
   T([(s*.13,.00,1.63),(s*.22,.06,1.73),(s*.27,.10,1.82),(s*.24,.14,1.88)],[.072,.053,.034,.002],'7c7465',e,'bill',14,21)
   B((s*.18,-.12,1.44),(s*.25,.015,1.30),.079,(0,-.012,0),'Head','968e82','d2bda6',(1,0,0),'rock',12,16)
  else:
   B((s*.19,.01,1.53),(s*.42,.10,1.75),.100,(0,.026,.015),e,'799b79','d6e0b0',(0,1,0),'fur',14,17)
   B((s*.23,-.025,1.56),(s*.39,.057,1.72),.045,(0,-.005,0),e,'b7ad88','e5c4af',(0,1,0),'fur',11,15)
  ar=J('Arm_'+a,(s*.24,0,1.10),'Chest');el=J('Forearm_'+a,(s*.36,-.015,.87),ar);ha=J('Hand_'+a,(s*.40,-.055,.66),el)
  T([(s*.24,0,1.10),(s*.31,-.004,.98),(s*.36,-.015,.87)],[.112 if blacksmith else .085,.083 if blacksmith else .067,.064],fabric,lambda t:W(ar,el,S(.35,.76,t)),'cloth',17,20)
  T([(s*.36,-.015,.87),(s*.38,-.037,.76),(s*.40,-.055,.66)],[.070,.073,.049],skin,lambda t:W(el,ha,S(.35,.72,t)),mat,16,19)
  O((s*.40,-.059,.63),(.081 if blacksmith else .066,.062,.078),skin,ha,mat,24,16)
  for j in range(3):
   x=s*.40+(j-1)*.040;T([(x,-.078,.61),(x,-.10,.55),(x+s*.008,-.11,.54)],[.027,.023,.008],skin,ha,mat,9,12)
  T([(s*.33,-.073,.65),(s*.32,-.11,.61),(s*.33,-.14,.59)],[.03,.025,.007],skin,ha,mat,10,12)
  band(P(s*.38,-.038,.79),.073*(sx+sy)/2,.016,leather,el,'leather','z',23,8)
  le=J('Leg_'+a,(s*.12,0,.60),'Hips');kn=J('Shin_'+a,(s*.15,.013,.34),le);ft=J('Foot_'+a,(s*.16,-.02,.105),kn)
  T([(s*.12,0,.60),(s*.14,.009,.46),(s*.15,.013,.34)],[.111,.089,.073],base,lambda t:W(le,kn,S(.36,.73,t)),'cloth',17,18)
  T([(s*.15,.013,.34),(s*.16,.00,.23),(s*.16,-.02,.105)],[.074,.070,.075],leather,lambda t:W(kn,ft,S(.35,.72,t)),'leather',17,19)
  O((s*.16,-.085,.07),(.112,.165,.067),leather,ft,'leather',25,17);O((s*.16,-.083,.026),(.115,.17,.025),'55564b',ft,'leather',22,13)
  band(P(s*.16,0,.25),.074*(sx+sy)/2,.018,'bfa587',kn,'leather','z',22,8)
  for j in range(2):line([P(s*.16-.045,-.081-.037*j,.117),P(s*.16,-.085-.037*j,.14),P(s*.16+.043,-.081-.037*j,.117)],.010,'d0bb92',ft,'trim',8,10)
 band(P(0,0,.77),.207*sx,.024,leather,'Hips','leather','z',34,9,ratio=.74*sy/sx)
 O((0,-.167,.77),(.062,.027,.049),'b8aa82','Hips','bronze',20,14);gem(P(0,-.196,.77),R(.024,.017,.031),'cbe4ad','Hips','lume')
 if blacksmith:
  # rock-sculptor: articulated broad pauldrons, leather apron, tool pouch and hammer
  for s,a in [(-1,'L'),(1,'R')]:
   O((s*.255,0,1.09),(.155,.145,.13),'8c8a83','Arm_'+a,'rock',25,17)
   for j in range(3):B((s*(.18+.033*j),-.095,1.13),(s*(.31+.028*j),.01,1.20+.022*j),.065,(0,0,.031),'Arm_'+a,'90867a','c8c0af',(0,1,0),'rock',10,14)
   T([(s*.13,-.105,1.12),(s*.11,-.172,.99),(s*.12,-.16,.83)],[.029,.025,.027],leather,'Chest','leather',9,17)
  # draped leather apron with rounded sides, weighted hips/chest
  B((0,-.174,1.12),(0,-.182,.76),.19,(0,-.029,0),'Chest','7a685a','ba9a73',(1,0,0),'leather',17,21)
  B((0,-.171,.77),(0,-.195,.47),.19,(0,-.020,0),'Hips','7a685a','b79a75',(1,0,0),'leather',16,20)
  for j in range(3):O(((j-1)*.091,-.204,.78),(.020,.015,.020),'c4b38c','Hips','bronze',12,10)
  O((-.23,.06,.76),(.123,.10,.15),'a89372','Bag','leather',23,15)
  B((-.15,-.02,.88),(-.30,-.025,.78),.083,(0,-.02,0),'Bag','a38a68','d1bc8e',(1,0,0),'leather',12,15)
  # short hammer carried in the right hand, hammer head with closed cap ends
  T([(.40,-.06,.40),(.40,-.06,.67),(.40,-.06,.94)],[.024,.027,.026],'9e7c54','Hand_R','wood',15,22)
  T([(.24,-.06,.93),(.40,-.06,.93),(.56,-.06,.93)],[.076,.089,.076],'8b8e86','Hand_R','metal',18,20)
  for s in [-1,1]:O((.40+s*.16,-.06,.93),(.019,.079,.079),'a2a79c','Hand_R','metal',19,14)
  gem(P(.40,-.15,.93),R(.037,.018,.042),'c4d5b3','Hand_R','lume')
  # mineral tuft crown
  for j in range(5):
   x=(j-2)*.079;B((x,.025,1.64),(x,.065,1.77+.065*(1-abs(j-2)/2)),.045,(0,0,.02),'Head','8c897e','c8c0ad',(1,0,0),'rock',10,14)
 else:
  # courier: layered leaf hair, lilac mantle, slim satchel, rolled message
  for j in range(11):
   a=j*tau/11;p=(.08*cos(a),.04+.065*sin(a),1.69);q=(.26*cos(a),.04+.22*sin(a),1.49+.08*sin(a));b=J('Hair_'+str(j),p,'Head')
   B(p,q,.081,(0,.015,.058),b,'608a70','b5cf9f',(cos(a+pi/2),sin(a+pi/2),0),'fabric',12,17)
  for j in range(5):
   x=(j-2)*.074;p=(x*.55,-.015,1.695);q=(x,-.15,1.595+.033*sin(j));b=J('Fringe_'+str(j),p,'Head');B(p,q,.055,(0,-.02,.04),b,'648a72','accea0',(1,0,0),'fabric',12,17)
  for s,a in [(-1,'L'),(1,'R')]:
   b=J('Cape_'+a,(s*.15,.11,1.14),'Chest')
   for j in range(3):B((s*(.07+.065*j),.13,1.12),(s*(.10+.061*j),.205+.025*j,.66-.035*j),.115,(0,.05,.01),b,'6e648a','b5a7c7',(1,0,0),'dress',13,19)
   B((s*.08,-.13,1.16),(s*.27,-.015,.99),.105,(0,-.04,0),'Chest','7a6e95','c2b5ce',(0,1,0),'dress',14,16)
   T([(s*.12,-.075,1.12),(s*.08,-.16,.99),(s*.16,-.145,.84)],[.024,.024,.021],leather,'Chest','leather',10,17)
  O((.24,.035,.83),(.13,.11,.16),'b79f77','Bag','leather',25,18)
  B((.15,-.045,.95),(.32,-.065,.83),.09,(0,-.02,0),'Bag','c0a984','e2c99e',(1,0,0),'leather',13,18);gem(P(.25,-.09,.84),R(.032,.025,.035),'cde5b6','Bag','lume')
  # rolled letter tucked in side satchel
  T([(.22,.072,.85),(.25,.073,1.01),(.28,.074,1.12)],[.047,.047,.047],'ddceb1','Bag','cloth',20,20)
  O((.28,.074,1.12),(.047,.047,.018),'e6d9bb','Bag','cloth',19,12)
  band(P(.25,.073,1.01),.050,.010,'b78c82','Bag','leather','z',20,8)
  gem(P(0,-.14,1.18),R(.049,.028,.056),'dce7aa','Chest','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Hips',.025*sin(u));r('Chest',.035*sin(u),.028*sin(u),.04*sin(u));r('Neck',.027*sin(u));r('Head',.055*sin(u),0,.12*sin(u));r('Jaw',.023*sin(u));r('Bag',.04*sin(u));l('Root',0,0,.014*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.07*sin(u+s));v=sin(u+s*pi/2);amp=.32 if k=='Walk' else .53 if k=='Run' else .04
   r('Leg_'+a,amp*v);r('Shin_'+a,-.62*amp*max(v,0));r('Foot_'+a,.26*amp*v)
   r('Arm_'+a,-.75*amp*v,s*.045*sin(u));r('Forearm_'+a,.10*sin(u));r('Hand_'+a,.06*sin(u))
   if not blacksmith:r('Cape_'+a,.10*sin(u+s),s*.12*sin(u+s))
  if not blacksmith:
   for j in range(11):r('Hair_'+str(j),.04*sin(u+.4*j),.06*cos(u+.4*j))
   for j in range(5):r('Fringe_'+str(j),.035*sin(u+.4*j),.04*cos(u+.4*j))
  if k=='Talk':r('Jaw',.14*abs(sin(4*u))*h);r('Head',.12*sin(u));r('Forearm_L',-.55*h,.12*sin(u));r('Arm_L',-.23*h)
  if k=='Wave':r('Arm_L',-.32*h,-.72*h);r('Forearm_L',-1.0*h,.15*sin(3*u)*h);r('Hand_L',0,.31*sin(4*u)*h)
  if k=='Point':r('Arm_L',-.85*h,-.22*h);r('Forearm_L',-.31*h);r('Head',0,0,.25*h)
  if k=='Give':r('Arm_L',-.65*h);r('Forearm_L',-.54*h);r('Hand_L',-.21*h)
  if k=='Work':
   r('Chest',.20*h);r('Head',.22*h);r('Arm_R',-.40*h+(.21*sin(3*u)*h if blacksmith else 0));r('Forearm_R',-.61*h+.20*sin(4*u)*h)
  if k=='Rest':l('Root',0,0,-.17*h);r('Leg_L',-.54*h);r('Leg_R',-.54*h);r('Shin_L',.78*h);r('Shin_R',.78*h);r('Chest',.12*h)
  if k=='Look_Around':r('Head',.07*sin(u),0,.48*sin(u));r('Chest',0,0,.12*sin(u))
  if k=='Celebrate':r('Arm_L',-.55*h,-.85*h);r('Forearm_L',-.73*h);l('Root',0,0,.13*h)
 name='VEL_P003_Garruk' if blacksmith else 'VEL_P004_Lyris'
 render_anim(name,[('Idle',4.0),('Walk',1.7),('Run',1.15),('Talk',3.1),('Wave',2.4),('Point',2.3),('Give',2.6),('Work',3.3),('Rest',3.5),('Look_Around',3.4),('Celebrate',2.5)],anim)
_grid=Group.grid
def mobile_grid(self,n,m,fn,rev=False,loop=False):
 return _grid(self,max(7,round(n*.74)) if n>8 else n,max(6,round(m*.74)) if m>7 else m,fn,rev,loop)
if __name__=='__main__':
 for name in sys.argv[1:] or ['hippo','mole','mantis','smith','courier']:
  Group.grid=mobile_grid
  if name in ['smith','courier']:villager(name=='smith')
  else:globals()[name]()
