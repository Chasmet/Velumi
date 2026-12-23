"""Lot 13 — Faune et habitants d'Elyr, original animated GLB models."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'shell':('Carapace striée',.69,.06,'scale',None),'cloth':('Tissu tissé',.87,0,'wing',None),'bronze':('Bronze patiné',.44,.42,'stone',None),'lume':('Sève lumineuse',.31,.04,None,[.20,.48,.29]),'bill':('Corne polie',.60,.01,'stone',None),'hide':('Peau douce',.75,0,'fur',None),'feather':('Plume fine',.69,0,'leaf',None),'leather':('Cuir',.72,0,'stone',None)})
def plate(p,q,w,bend,b,c1,c2,axis=(1,0,0),mat='shell',n=11,m=14):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  a=u*tau;f=sin(pi*t)**.68;pos=p+d*t+bend*sin(pi*t)+ax*cos(a)*f*w+no*sin(a)*f*w*.24
  return pos,mix(c1,c2,.18+.54*t+.18*abs(cos(a))),(u,t),b
 gs[mat].grid(n,m,fn,False,True)
def band(center,r,thick,c,b,mat='bronze',axis='z',n=32,m=8):
 center=V(center)
 def fn(u,t):
  a=u*tau;v=t*tau;R=r+thick*cos(v);q=V([R*cos(a),R*sin(a),thick*sin(v)])
  if axis=='y':q=q[[0,2,1]]
  if axis=='x':q=q[[2,0,1]]
  return center+q,c,(u,t),b
 gs[mat].grid(n,m,fn,False,True)
def pangolin():
 start();joint('Body',(0,.10,.53),'Root');joint('Head',(0,-.40,.53),'Body');joint('Tail',(0,.45,.48),'Body');joint('Tail_Mid',(0,.83,.33),'Tail');joint('Tail_End',(0,1.14,.20),'Tail_Mid')
 def fur(t,a,p):return mix('715c55','bea594',.20+.65*t+.07*sin(8*a))
 orb((0,.07,.53),(.31,.43,.31),fur,'Body','fur',37,25)
 orb((0,-.30,.48),(.22,.25,.19),fur,'Body','fur',29,19)
 tube([(0,-.35,.55),(0,-.50,.50),(0,-.67,.43),(0,-.80,.43)],[.18,.15,.087,.045],fur,'Head','fur',25,24)
 orb((0,-.815,.45),(.052,.031,.029),'4d4149','Head','ink',17,12)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.128,-.56,.55),(.072,.048,.077),'Head','e7efb6')
  b=joint('Ear_'+a,(s*.13,-.39,.61),'Head');orb((s*.18,-.34,.66),(.052,.069,.083),fur,b,'fur',20,13)
  for j,y in enumerate([-.29,.33]):
   l=joint('Leg_'+a+str(j),(s*.19,y,.43),'Body');h=joint('Shin_'+a+str(j),(s*.23,y+.035,.24),l);f=joint('Foot_'+a+str(j),(s*.25,y-.06,.085),h)
   limb([(s*.19,y,.43),(s*.23,y+.035,.32),(s*.23,y+.035,.24)],[.10,.081,.061],fur,l,h,'fur',16,16)
   limb([(s*.23,y+.035,.24),(s*.25,y-.025,.145),(s*.25,y-.06,.085)],[.062,.049,.043],fur,h,f,'fur',15,15)
   orb((s*.25,y-.11,.072),(.091,.105,.054),'ab9685',f,'fur',20,13)
   for i in range(3):
    x=s*.25+(i-1)*.056;tube([(x,y-.16,.08),(x,y-.225,.057),(x,y-.255,.025)],[.026,.018,.002],'e3d3b1',f,'bill',9,11)
 # overlapping armor leaf-shaped, sewn along the curved torso
 for j in range(8):
  y=-.30+.104*j;rad=sqrt(max(.18,1-((y-.08)/.50)**2));angles=[-1.10,-.58,0,.58,1.10]
  for k,a in enumerate(angles):
   a+=.09*(j%2);p=V([.32*rad*sin(a),y,.53+.31*rad*cos(a)]);q=p+V([.046*sin(a),.21,-.022+.02*cos(a)])
   plate(p,q,.091*rad+.025,(.018*sin(a),0,.074), 'Body','88714f','e0b787',(cos(a),0,-sin(a)),'shell',10,12)
 for j in range(4):
  a=(j-1.5)*.51;p=(.14*sin(a),-.46,.65);q=(.21*sin(a),-.32,.72);plate(p,q,.063,(0,0,.04),'Head','93805e','e4c49b')
 pts=[(0,.42,.48),(0,.68,.39),(0,.94,.27),(.035,1.18,.18),(.12,1.38,.13)]
 def w(t):return W('Tail','Tail_Mid',S(.15,.55,t)) if t<=.57 else W('Tail_Mid','Tail_End',S(.57,.98,t))
 tube(pts,[.185,.14,.10,.061,.001],fur,w,'fur',24,35)
 for j in range(9):
  t=.08+.093*j;p=CubicSpline(np.linspace(0,1,len(pts)),V(pts),axis=0)(t);rr=.16*(1-t)+.014;bb='Tail' if t<.36 else 'Tail_Mid' if t<.70 else 'Tail_End'
  for a in [-.88,0,.88]:
   q=p+V([rr*sin(a),0,rr*cos(a)]);plate(q,q+V([rr*.25*sin(a),.135*(1-.5*t),.013]),rr*.55,(0,0,rr*.26),bb,'88714f','dfb480',(cos(a),0,-sin(a)),'shell',10,12)
 gem((0,-.50,.67),(.042,.035,.057),'d9e8a9','Head','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u));r('Head',.06*sin(u),0,.10*sin(u));r('Tail',.08*sin(u),0,.11*sin(u));r('Tail_Mid',.10*sin(u-.4),0,.16*sin(u-.5));r('Tail_End',.12*sin(u-.8),0,.19*sin(u-.8));l('Root',0,0,.026*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.14*sin(u+s))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.30 if k=='Walk' else .48 if k=='Run' else .045
    r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.7*amp*max(v,0));r('Foot_'+a+str(j),.25*amp*v)
  if k=='Curl':r('Head',-.68*h);l('Head',0,.12*h,-.09*h);r('Tail',-.55*h);r('Tail_Mid',-.72*h);r('Tail_End',-.52*h)
  if k=='Dig':r('Head',.24*h);l('Root',0,0,-.07*h);[r('Leg_'+a+'0',.38*sin(2*u+(0 if a=='L' else pi))) for a in ['L','R']]
  if k=='Sniff':r('Head',.18*sin(2*u));l('Head',0,-.035*h,.025*h)
 render_anim('VEL_F034_Ecaillebois',[('Idle',3.6),('Walk',1.8),('Run',1.15),('Curl',2.6),('Dig',2.3),('Sniff',2.5)],anim)
def otter():
 start();joint('Body',(0,.10,.34),'Root');joint('Chest',(0,-.30,.45),'Body');joint('Head',(0,-.52,.62),'Chest');joint('Tail',(0,.50,.29),'Body');joint('Tail_Mid',(0,.83,.29),'Tail');joint('Tail_End',(0,1.08,.38),'Tail_Mid')
 def fur(t,a,p):return mix('506d6e','9dbeb6',.18+.58*t+.09*sin(a*7))
 tube([(0,-.43,.44),(0,-.19,.40),(0,.15,.35),(0,.43,.30),(0,.54,.29)],[(.18,.17),(.24,.23),(.25,.22),(.19,.17),(.11,.10)],lambda t,a,p:mix(fur(t,a,p),'d0d5bd',.67*S(.10,.24,.34-p[2]+.12*sin(pi*t))),lambda t:W('Chest','Body',S(.30,.73,t)),'fur',35,33)
 orb((0,-.414,.45),(.185,.174,.171),lambda t,a,p:mix('8db0aa','c4d2bc',.21+.53*(1-t)),'Chest','fur',29,21)
 orb((0,-.53,.61),(.25,.24,.21),fur,'Head','fur',37,24)
 orb((0,-.71,.55),(.17,.14,.11),'ccd6bd','Head','fur',29,19)
 orb((0,-.845,.60),(.061,.039,.037),'41585b','Head','ink',20,14)
 line([(-.085,-.812,.54),(0,-.848,.52),(.085,-.812,.54)],.008,'546a66','Head','ink',7,10)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.151,-.69,.65),(.081,.051,.089),'Head','d8f6dd')
  e=joint('Ear_'+a,(s*.18,-.43,.72),'Head');orb((s*.218,-.43,.77),(.081,.062,.082),fur,e,'fur',22,15);orb((s*.219,-.48,.77),(.049,.024,.048),'adada1',e,'fur',17,11)
  for j in range(3):
   P=V([s*.09,-.79,.56-.027*j]);Q=P+V([s*.19,-.055+.045*j,.02-.03*j]);line([P,P*.5+Q*.5+V([0,0,.014]),Q],.0032,'d9e2c6','Head','trim',6,10)
  for j,y in enumerate([-.29,.35]):
   l=joint('Leg_'+a+str(j),(s*.17,y,.32),'Chest' if j==0 else 'Body');h=joint('Shin_'+a+str(j),(s*.24,y+.025,.18),l);f=joint('Paw_'+a+str(j),(s*.29,y-.075,.075),h)
   limb([(s*.17,y,.32),(s*.23,y+.035,.24),(s*.24,y+.025,.18)],[.088,.068,.050],fur,l,h,'fur',17,16)
   limb([(s*.24,y+.025,.18),(s*.28,y-.025,.12),(s*.29,y-.075,.075)],[.05,.044,.035],fur,h,f,'fur',14,16)
   orb((s*.29,y-.12,.066),(.085,.12,.045),'91afa5',f,'fur',21,15)
   for k in range(3):orb((s*.29+(k-1)*.047,y-.207,.06),(.028,.039,.025),'a4baac',f,'fur',14,10)
   # little webbed fins at the paw, not separate loose parts
   for k in [-1,1]:plate((s*.29+k*.04,y-.13,.066),(s*.29+k*.055,y-.228,.055),.033,(0,0,.009),f,'779e9d','c4d2b9',(1,0,0),'wing',9,11)
 pts=[(0,.48,.30),(0,.68,.27),(0,.88,.29),(.04,1.08,.38),(.14,1.32,.48)]
 tube(pts,[(.14,.12),(.13,.095),(.10,.066),(.062,.04),(.002,.003)],fur,lambda t:W('Tail','Tail_Mid',S(.1,.55,t)) if t<.58 else W('Tail_Mid','Tail_End',S(.58,.98,t)),'fur',25,39)
 for j in range(5):
  y=-.16+.13*j;gem((0,y,.60-.02*j),(.039,.032,.055),'a5e5c4','Chest' if j<2 else 'Body','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u),0,.05*sin(u));r('Chest',.045*sin(u));r('Head',.07*sin(u),0,.11*sin(u));l('Root',0,0,.023*sin(u))
  for j,b in enumerate(['Tail','Tail_Mid','Tail_End']):r(b,.065*sin(u-j*.4),0,(.35 if k=='Swim' else .16)*sin(u-j*.6))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.1*sin(u+s))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.32 if k=='Walk' else .48 if k=='Swim' else .05
    r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.7*amp*max(v,0));r('Paw_'+a+str(j),amp*.25*v)
  if k=='Dive':l('Root',0,-.30*h,-.16*h);r('Body',.3*h);r('Head',.16*h)
  if k=='Play_Roll':r('Root',0,tau*t);l('Root',0,0,.30*h)
  if k=='Forage':r('Head',.24*h);r('Chest',.14*h)
  if k=='Swim':l('Root',0,0,.06*sin(u));r('Body',.07*sin(u))
 render_anim('VEL_F035_Rivellou',[('Idle',3.7),('Walk',1.6),('Swim',1.55),('Dive',2.1),('Play_Roll',2.8),('Forage',2.5)],anim)
def hummingbird():
 start();joint('Body',(0,.05,.38),'Root');joint('Head',(0,-.23,.54),'Body');joint('Tail',(0,.27,.33),'Body')
 def feathers(t,a,p):return mix('306c70','a6e2ad',.12+.60*t+.13*sin(a*5))
 orb((0,.04,.39),(.17,.26,.23),feathers,'Body','feather',38,25)
 orb((0,-.10,.33),(.145,.185,.16),'e3c6a9','Body','feather',29,19)
 orb((0,-.23,.55),(.17,.19,.17),feathers,'Head','feather',35,25)
 tube([(0,-.375,.53),(0,-.55,.51),(0,-.72,.49),(0,-.83,.48)],[.048,.033,.020,.001],'6f7782','Head','bill',18,24)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.107,-.37,.60),(.071,.044,.075),'Head','eaffbc')
  w=joint('Wing_'+a,(s*.13,-.02,.47),'Body');tip=joint('WingTip_'+a,(s*.46,.02,.57),w)
  tube([(s*.13,-.02,.47),(s*.34,-.03,.54),(s*.57,.04,.60)],[.061,.050,.022],feathers,w,'feather',16,18)
  for j in range(9):
   t=j/8;p=V([s*(.14+.52*t),-.02+.09*t,.48+.14*t]);q=V([s*(.29+.59*t),.33-.10*t,.43+.17*t]);b=w if t<.5 else tip
   plate(p,q,.065*(1-.3*t),(0,0,.025),b,'438b87','c2db96',(1,0,0),'feather',11,15)
  for j in range(5):
   t=j/4;p=V([s*(.13+.28*t),-.035+.026*t,.50+.08*t]);q=p+V([s*.23,.17,.025]);plate(p,q,.064,(0,0,.026),w,'a6d7ac','e3e3ad',(1,0,0),'feather',10,12)
  le=joint('Leg_'+a,(s*.075,.06,.20),'Body');tube([(s*.075,.06,.20),(s*.10,.075,.09),(s*.10,-.02,.04)],[.021,.018,.017],'b5a58b',le,'bill',10,16)
  for j in range(3):tube([(s*.10,.005,.045),(s*.10+(j-1)*.027,-.06,.025),(s*.10+(j-1)*.030,-.088,.016)],[.012,.011,.002],'928775',le,'bill',8,9)
 for j in range(5):
  a=(j-2)*.22;p=(a*.12,.25,.34);q=(a*.44,.65-.08*abs(j-2),.22+.04*abs(j-2));plate(p,q,.062,(0,.02,.04),'Tail','2f646f','92c9ba',(1,0,0),'feather',12,18)
 for j in range(4):
  p=(0,-.33+.02*j,.47-.046*j);gem(p,(.042+.013*j,.026,.037),'9de1cf','Head','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.055*sin(u),0,.06*sin(u));r('Head',.06*sin(u),0,.1*sin(u));r('Tail',.12*sin(u));l('Root',0,0,.10*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   amp=.87 if k in ['Hover','Fly'] else .34 if k=='Nectar' else .10
   r('Wing_'+a,0,s*(amp*sin(4*u)+(.76*h if k=='Perch' else 0)),s*.12*sin(4*u));r('WingTip_'+a,0,s*.32*amp*sin(4*u-.5));r('Leg_'+a,.11*sin(u)+(.5*h if k in ['Hover','Fly'] else 0))
  if k=='Fly':l('Root',.12*sin(u),-.30*h,.20*sin(u));r('Body',.12*sin(u))
  if k=='Nectar':r('Head',.33*h);l('Root',0,-.18*h,.05*sin(u))
  if k=='Perch':l('Root',0,0,-.06*h)
  if k=='Look_Around':r('Head',.15*sin(u),0,.47*sin(u))
 render_anim('VEL_F036_Colilume',[('Hover',1.7),('Fly',1.4),('Nectar',2.7),('Perch',2.5),('Look_Around',3.0)],anim)
# Original biped inhabitants: same skeletal convention, distinct silhouette, head,
# clothing and equipment. No copied characters or assets.
def inhabitant(style):
 elder=style=='elder';start();H=1.0 if elder else 1.08
 def P(x,y,z):return (x*H,y*H,z*H)
 main='8da87d' if elder else '698c9b';light='d5d9b2' if elder else 'd3cfb0'
 cloth='536d58' if elder else '325d72';cloth2='9eaf76' if elder else '7da6a7';strap='8c7453' if elder else 'a87c55';skin='b2c18c' if elder else 'c2baa7'
 for b,p,parent in [('Hips',(0,0,.63),'Root'),('Chest',(0,0,.95),'Hips'),('Neck',(0,0,1.26),'Chest'),('Head',(0,-.015,1.44),'Neck'),('Jaw',(0,-.095,1.35),'Head'),('Hat',(0,0,1.60),'Head'),('Bag',(0,.18,.88),'Chest')]:joint(b,P(*p),parent)
 # torso shaped with shoulders and waist, textured clothing, scarf collar.
 def fabric(t,a,p):return mix(cloth,cloth2,.18+.50*t+.08*sin(a*7))
 tube([P(0,0,.60),P(0,0,.77),P(0,0,1.04),P(0,0,1.18)],[(.21*H,.14*H),(.19*H,.135*H),(.25*H,.16*H),(.145*H,.12*H)],fabric,lambda t:W('Hips','Chest',S(.30,.70,t)),'cloth',33,28)
 orb(P(0,.0,.63),P(.21,.15,.15),cloth,'Hips','cloth',28,19)
 if elder:
  # split tunic lobes on pelvis below the waist, unobstructed legs
  for s in [-1,1]:
   plate(P(s*.10,-.1,.81),P(s*.17,-.135,.48),.17*H,(0,-.032,0),'Hips','536e56','a7ae77',(1,0,0),'cloth',16,22)
  for j in range(6):
   a=j*tau/6;p=P(.19*cos(a),.145*sin(a),.77);q=P(.24*cos(a),.19*sin(a),.54);plate(p,q,.105*H,(0,0,0),'Hips','536e56','8c9d70',(cos(a+pi/2),sin(a+pi/2),0),'cloth',11,15)
 else:
  for s in [-1,1]:
   plate(P(s*.02,-.158,1.13),P(s*.17,-.155,.73),.10*H,(0,-.02,0),'Chest','3e6576','96b9b0',(1,0,0),'cloth',17,20)
 # belt, buckle and stitched seams
 band(P(0,0,.76),.203*H,.025*H,strap,'Hips','leather','z',40,8)
 orb(P(0,-.16,.76),P(.061,.027,.05),'bda677','Hips','bronze',19,14);gem(P(0,-.19,.76),P(.024,.014,.028),'bad5a7','Hips','lume')
 for s in [-1,1]:
  tube([P(s*.18,-.08,1.09),P(s*.12,-.15,.99),P(s*.08,-.16,.84)],[.015*H,.014*H,.012*H],strap,'Chest','leather',10,17)
 band(P(0,0,1.18),.13*H,.035*H,'d2bc8e' if elder else 'd0a76e','Chest','cloth','z',32,9)
 tube([P(0,0,1.17),P(0,0,1.29),P(0,-.015,1.37)],[.092*H,.088*H,.118*H],skin,'Neck','fur',23,20)
 # head species distinct: woodland gardener with large pointed leaf ears vs. masked bird artisan
 orb(P(0,-.014,1.46),P(.235,.205,.26),lambda t,a,p:mix(main,light,.20+.48*t+.07*sin(a*6)),'Head','fur',39,28)
 if elder:
  orb(P(0,-.175,1.39),P(.135,.095,.105),skin,'Jaw','fur',29,20);orb(P(0,-.254,1.45),P(.045,.033,.043),'85916c','Head','fur',19,13)
  for s in [-1,1]:
   # layered moss sideburns and beard flowing down the chin
   for j in range(5):
    p=P(s*(.19-.024*j),-.09-j*.019,1.42-.025*j);q=P(s*(.13-.017*j),-.16-.01*j,1.23-.030*j)
    plate(p,q,.046*H,(0,-.016,0),'Jaw','a9b49a','ece6c9',(1,0,0),'fur',10,15)
  line([P(-.070,-.24,1.365),P(0,-.273,1.35),P(.070,-.24,1.365)],.010*H,'677b5d','Jaw','ink',7,13)
 else:
  # compact beak, two rounded sections, animated lower mandible
  tube([P(0,-.15,1.43),P(0,-.28,1.40),P(0,-.39,1.38)],[(.113*H,.075*H),(.08*H,.045*H),(.001*H,.001*H)],'d8b27e','Head','bill',24,22)
  tube([P(0,-.16,1.37),P(0,-.26,1.35),P(0,-.35,1.36)],[(.093*H,.038*H),(.07*H,.026*H),(.001*H,.001*H)],'b99575','Jaw','bill',22,20)
 for s,a in [(-1,'L'),(1,'R')]:
  eye(P(s*.112,-.179,1.51),P(.072,.047,.075),'Head','eff1c1' if elder else 'f2eccb')
  tube([P(s*.041,-.183,1.58),P(s*.12,-.205,1.59),P(s*.183,-.155,1.565)],[.02*H,.032*H,.012*H],'bac09c' if elder else '7d9bac','Head','fur',11,14)
  e=joint('Ear_'+a,P(s*.19,.01,1.54),'Head')
  if elder:
   plate(P(s*.18,.01,1.53),P(s*.40,.07,1.73),.108*H,(0,.025,.02),e,'809b72','d1ddb3',(0,1,0),'fur',14,18)
   plate(P(s*.23,-.025,1.55),P(s*.372,.037,1.69),.046*H,(0,-.008,0),e,'b7b28a','dfc9ad',(0,1,0),'fur',11,14)
  else:
   for j in range(4):
    p=P(s*.19,.01+.016*j,1.44+.035*j);q=P(s*(.31+.024*j),.09+.033*j,1.48+.071*j);plate(p,q,.056*H,(0,.02,.02),e,'5d818d','b9c9b5',(0,1,0),'feather',10,14)
  ar=joint('Arm_'+a,P(s*.225,0,1.10),'Chest');el=joint('Forearm_'+a,P(s*.33,-.018,.88),ar);ha=joint('Hand_'+a,P(s*.37,-.065,.68),el)
  limb([P(s*.225,0,1.10),P(s*.30,0,.99),P(s*.33,-.018,.88)],[.096*H,.077*H,.061*H],fabric,ar,el,'cloth',17,19)
  limb([P(s*.33,-.018,.88),P(s*.36,-.045,.77),P(s*.37,-.065,.68)],[.061*H,.065*H,.050*H],skin,el,ha,'fur',16,17)
  band(P(s*.35,-.037,.80),.067*H,.016*H,strap,el,'leather','z',22,8)
  orb(P(s*.37,-.071,.65),P(.069,.052,.075),skin,ha,'fur',24,17)
  for j in range(3):
   x=s*.37+(j-1)*.037;tube([P(x,-.084,.63),P(x,-.10,.57),P(x+s*.006,-.119,.56)],[.026*H,.021*H,.008*H],skin,ha,'fur',9,12)
  tube([P(s*.31,-.08,.66),P(s*.29,-.12,.63),P(s*.30,-.14,.60)],[.031*H,.025*H,.008*H],skin,ha,'fur',10,12)
  leg=joint('Leg_'+a,P(s*.115,0,.60),'Hips');knee=joint('Shin_'+a,P(s*.14,.015,.34),leg);foot=joint('Foot_'+a,P(s*.15,-.015,.11),knee)
  limb([P(s*.115,0,.60),P(s*.13,.012,.46),P(s*.14,.015,.34)],[.105*H,.087*H,.070*H],cloth,leg,knee,'cloth',18,18)
  limb([P(s*.14,.015,.34),P(s*.15,.00,.23),P(s*.15,-.015,.11)],[.070*H,.065*H,.068*H],strap,knee,foot,'leather',17,18)
  band(P(s*.15,.00,.245),.074*H,.016*H,'afa07c',knee,'leather','z',24,8)
  orb(P(s*.15,-.075,.07),P(.099,.16,.065),strap,foot,'leather',25,17)
  orb(P(s*.15,-.081,.026),P(.102,.157,.025),'5e5f58',foot,'leather',22,14)
  for j in range(2):line([P(s*.15-.047,-.075-j*.035,.118),P(s*.15,-.08-j*.035,.135),P(s*.15+.043,-.075-j*.035,.118)],.009*H,'c0aa80',foot,'trim',7,10)
 # clothing accessories
 if elder:
  # mushroom-cap bonnet with layered rim, speckled cap and sprig.
  def bonnet(u,t):
   a=u*tau;rad=(.32*sin(pi*t*.5)**.77)*H;z=(1.87-.26*t+.018*sin(5*a)*t)*H
   return V([rad*cos(a),rad*sin(a),z]),mix('886c4f','d6ac68',.18+.57*(1-t)+.12*sin(a*6)**2),(u,t),'Hat'
  gs['cloth'].grid(44,23,bonnet,True,True)
  orb(P(0,0,1.61),P(.315,.315,.035),'d8c39a','Hat','cloth',35,16)
  for j in range(12):
   a=j*2.399;rad=.09+.17*(j/12);z=1.87-.26*(2/pi*asin((rad/.32)**(1/.77)))+.017
   orb(P(rad*cos(a),rad*sin(a),z),P(.029,.033,.012),'e1cc9d','Hat','cloth',12,9)
  for j in range(4):
   a=j*tau/4;p=P(.12,.03,1.78);q=P(.12+.14*cos(a),.03+.14*sin(a),1.89+.03*j)
   plate(p,q,.044*H,(0,0,.025),'Hat','65845c','aed596',(0,0,1),'fabric',10,15)
  # shoulder bag hanging from lapel; staff held in left hand with carved finial
  orb(P(.24,.07,.80),P(.13,.105,.15),'a89366','Bag','leather',25,17)
  plate(P(.15,-.01,.92),P(.32,-.02,.79),.098*H,(0,-.024,0),'Bag','b7a074','d2bc85',(1,0,0),'leather',13,17)
  gem(P(.26,-.04,.81),P(.035,.024,.045),'cfe4a9','Bag','lume')
  b='Hand_L';tube([P(-.37,-.09,.08),P(-.37,-.09,.48),P(-.37,-.09,.80),P(-.39,-.07,1.26),P(-.40,-.05,1.39)],[.026*H,.032*H,.034*H,.025*H,.021*H],'967853',b,'wood',16,34)
  gem(P(-.40,-.05,1.46),P(.065,.065,.09),'d4efad',b,'lume')
  for j in range(3):band(P(-.37,-.09,.67+.029*j),.035*H,.008*H,'cbb183',b,'bronze','z',18,7)
 else:
  # aviator's hood and antique goggles parked on forehead
  orb(P(0,.015,1.64),P(.238,.206,.16),'8a775d','Hat','leather',31,22)
  for s in [-1,1]:
   orb(P(s*.106,-.169,1.65),P(.090,.039,.098),'b6a36f','Hat','bronze',22,15)
   orb(P(s*.106,-.205,1.65),P(.064,.021,.071),'659a9e','Hat','scale',23,16)
   line([P(s*.065,-.222,1.68),P(s*.089,-.23,1.70),P(s*.12,-.22,1.69)],.006*H,'d5e8d3','Hat','trim',7,9)
  # backpack, bedroll and two little pouches
  orb(P(0,.20,.95),P(.20,.15,.26),'a08b69','Bag','leather',29,21)
  plate(P(0,.25,1.13),P(0,.34,.90),.17*H,(0,.043,0),'Bag','bcab7b','d3c59a',(1,0,0),'leather',16,18)
  tube([P(-.24,.23,1.16),P(0,.23,1.16),P(.24,.23,1.16)],[.082*H,.082*H,.082*H],'9fbaad','Bag','cloth',20,20,axis=(0,0,1))
  for s in [-1,1]:
   orb(P(s*.24,.23,1.16),P(.018,.082,.082),'a2b9a3','Bag','cloth',20,13)
   orb(P(s*.22,.12,.83),P(.088,.09,.13),'b8a47a','Bag','leather',19,13)
   tube([P(s*.20,.09,1.13),P(s*.16,-.02,1.07),P(s*.16,-.13,.90)],[.030*H,.030*H,.026*H],strap,'Chest','leather',12,20)
  # silver tuning tool fixed to right hip (not a weapon).
  tube([P(.23,-.04,.57),P(.23,-.04,.73),P(.24,-.04,.82)],[.019*H,.020*H,.026*H],'b5beb8','Hips','bronze',13,18)
  tube([P(.20,-.04,.80),P(.19,-.04,.86),P(.205,-.04,.90)],[.023*H,.021*H,.008*H],'babbb0','Hips','bronze',10,13)
  tube([P(.27,-.04,.80),P(.28,-.04,.86),P(.265,-.04,.90)],[.023*H,.021*H,.008*H],'babbb0','Hips','bronze',10,13)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Hips',.025*sin(u));r('Chest',.035*sin(u),.027*sin(u),.035*sin(u));r('Neck',.025*sin(u));r('Head',.055*sin(u),0,.12*sin(u));r('Jaw',.025*sin(u));r('Hat',.017*sin(u));r('Bag',.04*sin(u));l('Root',0,0,.014*H*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.07*sin(u+s));v=sin(u+s*pi/2);amp=.37 if k=='Walk' else .52 if k=='Run' else .04
   r('Leg_'+a,amp*v);r('Shin_'+a,-.62*amp*max(v,0));r('Foot_'+a,.26*amp*v)
   r('Arm_'+a,-.75*amp*v if not(elder and a=='L') else -.14*amp*v,s*.04*sin(u));r('Forearm_'+a,.10*sin(u));r('Hand_'+a,.06*sin(u))
  if k=='Talk':r('Jaw',.13*abs(sin(4*u))*h);r('Head',.15*sin(u));r('Forearm_R',-.57*h,.16*sin(u));r('Arm_R',-.26*h)
  if k=='Wave':r('Arm_R',-.35*h,.75*h);r('Forearm_R',-1.05*h,.14*sin(3*u)*h);r('Hand_R',0,.30*sin(4*u)*h)
  if k=='Point':r('Arm_R',-.85*h,.28*h);r('Forearm_R',-.32*h);r('Head',0,0,-.26*h)
  if k=='Give':r('Arm_R',-.65*h);r('Forearm_R',-.53*h);r('Hand_R',-.22*h)
  if k=='Work':r('Chest',.21*h);r('Head',.25*h);r('Arm_R',-.38*h);r('Forearm_R',-.60*h+.20*sin(4*u)*h)
  if k=='Rest':l('Root',0,0,-.18*H*h);r('Leg_L',-.56*h);r('Leg_R',-.56*h);r('Shin_L',.80*h);r('Shin_R',.80*h);r('Chest',.12*h)
  if k=='Look_Around':r('Head',.06*sin(u),0,.48*sin(u));r('Chest',0,0,.13*sin(u))
  if k=='Celebrate':r('Arm_R',-.55*h,.85*h);r('Forearm_R',-.73*h);l('Root',0,0,.14*H*h)
 name='VEL_P001_Maelor' if elder else 'VEL_P002_Teralyne'
 render_anim(name,[('Idle',4.0),('Walk',1.7),('Run',1.15),('Talk',3.1),('Wave',2.4),('Point',2.3),('Give',2.6),('Work',3.3),('Rest',3.5),('Look_Around',3.4),('Celebrate',2.5)],anim)
_grid=Group.grid
def mobile_grid(self,n,m,fn,rev=False,loop=False):
 return _grid(self,max(7,round(n*.74)) if n>8 else n,max(6,round(m*.74)) if m>7 else m,fn,rev,loop)
if __name__=='__main__':
 for name in sys.argv[1:] or ['pangolin','otter','hummingbird','elder','artisan']:
  Group.grid=_grid if name=='hummingbird' else mobile_grid
  if name in ['elder','artisan']:inhabitant(name)
  else:globals()[name]()
