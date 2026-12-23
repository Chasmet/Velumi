"""VELUMI lot 10 — Terres Ardentes. Original skinned GLB assets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'skin':('Peau volcanique',.65,.03,'scale',None),'basalt':('Basalte fracturé',.87,.08,'stone',None),'glow':('Magma vivant',.30,.05,None,[1.0,.22,.025]),'coal':('Obsidienne',.38,.22,'stone',None),'gold':('Cuivre patiné',.45,.42,'stone',None),'lava':('Lave incandescente',.4,.08,'wing',[.95,.19,.015])})
def shard(p,q,width,bend,a,b,c1,c2,axis=(1,0,0),n=10,m=14,mat='basalt'):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  w=sin(pi*t)**.65;v=u*tau;pos=p+d*t+bend*sin(pi*t)+ax*cos(v)*w*width+no*sin(v)*w*width*.35
  return pos,mix(c1,c2,.69*t+.11*cos(v)),(u,t),W(a,b,S(.28,.78,t))
 gs[mat].grid(n,m,fn,False,True)
def boulder(p,r,c,b,mat='basalt',n=20,m=13,seed=0):
 p=V(p);r=V(r)
 def fun(v):
  a=atan2(v[1],v[0]);f=1+.09*sin(5*a+seed+v[2]*6)+.06*cos(v[2]*15+a*4+seed)
  return v*f
 pearl(p,r,c,b,mat,n,m,fun)
def salamander():
 start();joint('Body',(0,.30,1.04),'Root');joint('Chest',(0,-.55,1.09),'Body');joint('Neck',(0,-1.06,1.18),'Chest');joint('Head',(0,-1.58,1.25),'Neck');joint('Jaw',(0,-1.67,.98),'Head');joint('Tail',(0,1.14,1.02),'Body');joint('Tail2',(0,2.01,.92),'Tail');joint('Tail3',(.18,2.94,.97),'Tail2');joint('Tail4',(.40,3.55,1.33),'Tail3')
 def skin(t,a,p):return mix('343746','936c5d',.13+.39*t+.12*sin(7*a+4*t)**2)
 orb((0,.24,1.05),(.78,1.18,.66),skin,'Body','skin',47,29)
 orb((0,-.68,1.11),(.73,.83,.62),skin,'Chest','skin',43,29)
 orb((0,-.58,.86),(.59,.78,.28),'bd9b78','Chest','skin',37,24)
 limb([(0,-.92,1.14),(0,-1.22,1.18),(0,-1.58,1.25)],[.48,.46,.43],skin,'Neck','Head','skin',29,25)
 orb((0,-1.55,1.27),(.67,.61,.46),skin,'Head','skin',46,28)
 orb((0,-1.96,1.16),(.61,.49,.25),'76605a','Head','skin',38,24)
 orb((0,-1.96,.97),(.55,.44,.17),'a97f64','Jaw','skin',37,21)
 orb((0,-2.14,1.075),(.52,.19,.065),'28212b','Head','ink',30,18)
 # long tail with smooth deformation and distinct crystalline blade
 P=[(0,1.05,1.04),(0,1.70,.96),(0,2.20,.91),(.11,2.76,.94),(.31,3.23,1.10),(.45,3.68,1.43),(.36,3.96,1.68)]
 def tw(t):
  p=t*4;i=min(3,int(p));B=['Body','Tail','Tail2','Tail3','Tail4'];return W(B[i],B[i+1],p-i)
 tube(P,[.48,.39,.30,.24,.15,.09,.005],skin,tw,'skin',29,46,repeat=2)
 for j in range(10):
  t=.08+.089*j;c=CubicSpline(np.linspace(0,1,len(P)),V(P),axis=0)(t);rad=.4*(1-t)+.025;b=['Tail','Tail2','Tail3','Tail4'][min(3,int(t*4))]
  boulder(c+V([0,0,rad*.86]),(rad*.70,.14+.07*(1-t),rad*.55),'50414a',b,'basalt',17,12,j)
  gem(c+V([0,0,rad*1.25]),(rad*.29,.065,rad*.44),'ffb34e',b,'glow')
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.44,-1.91,1.47),(.19,.11,.17),'Head','ffdf9a')
  tube([(s*.19,-1.95,1.61),(s*.43,-1.96,1.70),(s*.62,-1.68,1.62)],[.07,.145,.05],'443746','Head','basalt',20,18)
  orb((s*.21,-2.35,1.21),(.063,.029,.041),'392a2e','Head','ink',18,12)
  boulder((s*.49,-1.34,1.50),(.23,.35,.21),'514650','Head','basalt',23,15,2)
  horn=joint('Horn_'+a,(s*.49,-1.28,1.57),'Head')
  tube([(s*.49,-1.28,1.57),(s*.76,-1.07,1.83),(s*.85,-.91,2.13),(s*.76,-.77,2.33)],[.14,.12,.065,.003],lambda t,a,p:mix('453b43','dc9363',t),horn,'basalt',19,24)
  for j in range(5):
   x=s*(.22+.055*j);ruff((x,-2.23,1.1),(x,-2.27,1.02),.044,'Head','c9a587','f4d0a6','basalt')
  # jointed low slung four-legged salamander
  for j,y in enumerate([-.78,.79]):
   a0=joint('Leg_'+a+str(j),(s*.58,y,1.04),'Chest' if not j else 'Body');a1=joint('Shin_'+a+str(j),(s*.99,y+.08,.55),a0);a2=joint('Foot_'+a+str(j),(s*1.18,y-.17,.17),a1)
   orb((s*.75,y,1.0),(.35,.38,.32),skin,a0,'skin',35,23)
   limb([(s*.60,y,1.03),(s*.85,y+.12,.83),(s*.99,y+.08,.55)],[.24,.21,.15],skin,a0,a1,'skin',22,20)
   limb([(s*.99,y+.08,.55),(s*1.12,y-.04,.32),(s*1.18,y-.17,.17)],[.16,.13,.10],skin,a1,a2,'skin',22,19)
   orb((s*1.18,y-.20,.15),(.20,.24,.105),'7b665e',a2,'skin',26,18)
   for k in range(4):
    x=s*1.18+(k-1.5)*.11;p=(x,y-.27,.15);q=(x+(k-1.5)*.035,y-.54,.08)
    tube([p,((p[0]+q[0])/2,y-.42,.145),q],[.061,.049,.008],'ae8467',a2,'basalt',14,14)
  # layered basalt armor with orange fissures wrapping flanks
  for j in range(7):
   y=-.85+j*.31;x=s*.57;z=1.42+.20*sin(j*pi/7);bb='Chest' if y<-.12 else 'Body'
   boulder((x,y,z),(.23,.27,.15),'4d4651',bb,'basalt',20,13,j)
   tube([(x+s*.10,y-.10,z+.08),(x+s*.16,y,z+.10),(x+s*.095,y+.11,z+.06)],[.023,.033,.012],'fa9646',bb,'glow',9,11)
 for j in range(8):
  y=-1.05+j*.29;z=1.73+.05*cos(j*.65);b='Chest' if y<-.1 else 'Body'
  boulder((0,y,z),(.34,.26,.18),'504047',b,'basalt',23,15,j)
  shard((0,y,z+.04),(0,y+.12,z+.47-.025*j),.18,(0,.03,.03),b,b,'4f3d48','e58b48',(1,0,0),15,17)
  gem((0,y-.06,z+.265),(.10,.09,.15),'ffae45',b,'glow')
 gem((0,-1.88,1.72),(.15,.11,.24),'ffb44b','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u),0,.05*sin(u));r('Chest',.045*sin(u),0,.06*sin(u));r('Neck',.07*sin(u-.3),0,.09*sin(u));r('Head',.065*sin(u),0,.13*sin(u));r('Jaw',.045*sin(u));l('Root',0,0,.035*sin(u))
  for j,b in enumerate(['Tail','Tail2','Tail3','Tail4']):r(b,.065*sin(u-j*.4),.065*sin(u-j*.5),(.30 if k=='Tail_Sweep' else .13)*sin(u-j*.5))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Horn_'+a,.04*sin(u))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);r('Leg_'+a+str(j),.13*v,0,s*(.33 if k=='Walk_Heavy' else .05)*v);r('Shin_'+a+str(j),.18*v if k=='Walk_Heavy' else .055*v);r('Foot_'+a+str(j),.15*v if k=='Walk_Heavy' else .03*v)
  if k=='Magma_Breath':r('Head',-.18*h);r('Neck',-.13*h);r('Jaw',.46*h);l('Root',0,0,.10*h)
  if k=='Tail_Sweep':r('Body',0,0,.35*sin(u));r('Tail',0,0,.73*sin(u));r('Tail2',0,0,.57*sin(u-.5))
  if k=='Lava_Dive':l('Root',0,.28*h,-.65*h);r('Head',.24*h);r('Chest',.16*h)
  if k=='Ground_Slam':l('Root',0,0,.27*h);r('Chest',.28*sin(u));r('Head',.28*h)
  if k=='Roar':r('Jaw',.42*h);r('Head',-.24*h);r('Neck',-.15*h)
  if k=='Stagger':r('Root',.14*sin(u),.12*sin(u),.14*sin(u));r('Head',.20*h)
 render_anim('VEL_B010_Ignorak',[('Idle_Guard',4.1),('Walk_Heavy',2.2),('Magma_Breath',2.8),('Tail_Sweep',2.1),('Lava_Dive',2.6),('Ground_Slam',2.0),('Roar',2.4),('Stagger',1.4)],anim)
def hedgehog():
 start();joint('Body',(0,.03,.37),'Root');joint('Head',(0,-.39,.42),'Body')
 def fur(t,a,p):return mix('71605c','d0ae8b',.18+.58*t+.06*sin(a*7))
 orb((0,.09,.40),(.37,.45,.32),'6d5150','Body','fur',43,26);orb((0,-.24,.27),(.29,.29,.19),'dbc4ac','Body','fur',35,22)
 orb((0,-.38,.43),(.28,.27,.24),fur,'Head','fur',40,24);orb((0,-.61,.37),(.14,.15,.10),'e9c6a2','Head','fur',29,17);orb((0,-.744,.39),(.058,.041,.046),'493338','Head','ink',18,13)
 # expressive spines in layered bands; warm tips and dark roots
 for j in range(6):
  theta=.15+j*.25
  for k in range(8):
   a=-pi/2+(k/7)*pi;cx=.35*cos(theta)*sin(a);y=.04+.38*sin(theta);z=.41+.28*cos(a)*cos(theta);p=V([cx,y,z]);d=norm(V([cx*1.6,.33+.5*sin(theta),.42+.4*cos(a)]));q=p+d*(.22+.065*sin(j+k))
   shard(p,q,.055,(0,.025,.02),'Body','Body','674746','e4a775',(1,0,0),11,10)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.17,-.55,.47),(.091,.059,.099),'Head','fff0c8')
  e=joint('Ear_'+a,(s*.19,-.30,.56),'Head');orb((s*.20,-.28,.61),(.09,.06,.12),fur,e,'fur',24,16);orb((s*.20,-.325,.61),(.058,.023,.08),'c59284',e,'fur',20,13)
  for j,y in enumerate([-.17,.28]):
   b=joint('Foot_'+a+str(j),(s*.20,y,.24),'Body');tube([(s*.20,y,.24),(s*.25,y+.015,.13),(s*.25,y-.04,.07)],[.067,.06,.041],fur,b,'fur',15,14);orb((s*.25,y-.07,.065),(.075,.10,.043),'d9b494',b,'fur',20,13)
 gem((0,-.49,.62),(.062,.04,.079),'ffc878','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.04*sin(u),0,.04*sin(u));r('Head',.07*sin(u),0,.10*sin(u));l('Root',0,0,.014*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.12*sin(u+s))
   for j in range(2):r('Foot_'+a+str(j),(.35 if k=='Walk' else .055)*sin(u+s*pi/2+j*pi))
  if k=='Curl':r('Head',.53*h);l('Head',0,.16*h,-.08*h);sc('Body',1+.04*h,1-.10*h,1+.07*h)
  if k=='Roll':r('Root',tau*t);l('Root',0,-.34*h,.25*h);r('Head',.55*h)
  if k=='Sniff':r('Head',.18*sin(u),0,.2*sin(u))
 render_anim('VEL_F025_Pyrik',[('Idle',3.3),('Walk',1.3),('Curl',2.1),('Roll',1.5),('Sniff',2.4)],anim)
def crab():
 start();joint('Body',(0,.02,.47),'Root');joint('Head',(0,-.32,.52),'Body')
 def shell(t,a,p):return mix('5c3c4a','bb7859',.18+.50*t+.13*sin(a*6+t*7))
 orb((0,.06,.49),(.55,.49,.34),shell,'Body','basalt',44,27)
 orb((0,-.29,.49),(.43,.29,.22),'ae7358','Head','basalt',37,24)
 for j in range(7):
  a=(j-3)*.52;p=(.42*sin(a),.04+.13*cos(a),.70+.08*cos(a));boulder(p,(.12,.15,.10),'57464f','Body','basalt',19,12,j);gem((p[0],p[1],p[2]+.09),(.052,.045,.086),'ffab49','Body','glow')
 for s,a in [(-1,'L'),(1,'R')]:
  e=joint('Eye_'+a,(s*.19,-.37,.64),'Head');tube([(s*.19,-.37,.64),(s*.24,-.43,.74),(s*.24,-.45,.82)],[.055,.043,.039],'9e7664',e,'skin',16,15);orb((s*.24,-.47,.82),(.10,.080,.093),'c18c67',e,'skin',24,15);eye((s*.24,-.54,.83),(.070,.036,.076),e,'fff1bb')
  arm=joint('Arm_'+a,(s*.44,-.20,.43),'Body');claw=joint('Claw_'+a,(s*.79,-.56,.48),arm);jaw=joint('Pincer_'+a,(s*.89,-.79,.48),claw)
  limb([(s*.44,-.20,.43),(s*.62,-.36,.44),(s*.79,-.56,.48)],[.16,.14,.12],shell,arm,claw,'basalt',21,20)
  orb((s*.82,-.67,.49),(.23,.26,.17),'b66c4e',claw,'basalt',33,21)
  tube([(s*.79,-.71,.50),(s*.70,-.93,.53),(s*.79,-1.10,.51),(s*.91,-1.08,.48)],[.14,.115,.065,.005],'c9915d',claw,'basalt',21,20)
  tube([(s*.91,-.76,.48),(s*1.07,-.95,.48),(s*1.04,-1.10,.47),(s*.92,-1.13,.48)],[.13,.10,.065,.005],'cb955f',jaw,'basalt',20,21)
  gem((s*.86,-.67,.66),(.075,.095,.075),'fab047',claw,'glow')
  for j in range(3):
   y=-.14+.26*j;le=joint('Leg_'+a+str(j),(s*.45,y,.39),'Body');ft=joint('Foot_'+a+str(j),(s*.78,y+.10,.25),le)
   limb([(s*.45,y,.39),(s*.65,y+.09,.44),(s*.78,y+.10,.25)],[.11,.095,.075],shell,le,ft,'basalt',17,17)
   tube([(s*.78,y+.10,.25),(s*.92,y+.06,.14),(s*.99,y-.02,.02)],[.065,.047,.006],'b28a64',ft,'basalt',14,15)
  for j in range(3):
   p=(s*.45,-.08+.20*j,.61);gem(p,(.046,.048,.075),'ff9e43','Body','glow')
 gem((0,-.52,.62),(.069,.05,.083),'ffba58','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.045*sin(u),0,.08*sin(u));r('Head',.07*sin(u));l('Root',0,0,.017*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Eye_'+a,.11*sin(u+s));r('Arm_'+a,.13*sin(u),0,s*.10*sin(u));r('Claw_'+a,.12*sin(u+s));r('Pincer_'+a,0,0,s*(.09*sin(u) if k!='Claw_Snap' else .58*h))
   for j in range(3):
    v=sin(u+j*pi+s*pi/2);r('Leg_'+a+str(j),.16*v,0,s*(.31 if k=='Walk_Side' else .07)*v);r('Foot_'+a+str(j),.16*v)
  if k=='Walk_Side':l('Root',.15*sin(u),0,.035*sin(u)**2)
  if k=='Claw_Snap':r('Arm_L',-.48*h);r('Arm_R',-.48*h)
  if k=='Guard':r('Arm_L',-.23*h,0,-.23*h);r('Arm_R',-.23*h,0,.23*h)
  if k=='Scuttle':l('Root',.30*h,-.13*h,.03*sin(3*u)**2)
 render_anim('VEL_F026_Magmalys',[('Idle',3.3),('Walk_Side',1.5),('Claw_Snap',1.7),('Guard',2.0),('Scuttle',1.2)],anim)
def goat():
 start();joint('Body',(0,.08,.61),'Root');joint('Chest',(0,-.27,.68),'Body');joint('Head',(0,-.53,.93),'Chest');joint('Tail',(0,.47,.67),'Body')
 def fur(t,a,p):return mix('63545a','c38c70',.20+.48*t+.07*sin(a*5))
 orb((0,.07,.63),(.245,.43,.28),fur,'Body','fur',39,25);orb((0,-.26,.68),(.22,.26,.25),fur,'Chest','fur',35,23)
 limb([(0,-.26,.69),(0,-.39,.82),(0,-.54,.93)],[.16,.15,.13],fur,'Chest','Head','fur',18,20)
 orb((0,-.52,.94),(.25,.24,.23),fur,'Head','fur',39,25);orb((0,-.71,.86),(.15,.15,.10),'c7a58d','Head','fur',29,18);orb((0,-.85,.89),(.065,.04,.043),'47353e','Head','ink',20,13)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.15,-.69,1.0),(.09,.057,.091),'Head','fff1c2')
  e=joint('Ear_'+a,(s*.16,-.44,1.05),'Head');leaf((s*.16,-.44,1.05),(s*.32,-.32,1.13),.082,(0,.03,.026),(0,0,1),'9c726c','d9a68a',e,False,'fur',14)
  horn=joint('Horn_'+a,(s*.13,-.41,1.10),'Head')
  P=[(s*.13,-.41,1.10),(s*.21,-.31,1.25),(s*.27,-.16,1.32),(s*.28,-.04,1.21),(s*.22,-.08,1.11)]
  tube(P,[.074,.070,.057,.035,.002],lambda t,a,p:mix('60505b','c8a179',t),horn,'basalt',19,25)
  for j in range(3):
   y=-.37+.08*j;z=1.16+.065*j;orb((s*(.17+.035*j),y,z),(.070,.043,.043),'b5a080',horn,'basalt',14,10)
  # four split hooves and anatomically articulated legs
  for j,y in enumerate([-.25,.29]):
   le=joint('Leg_'+a+str(j),(s*.16,y,.52),'Chest' if not j else 'Body');sh=joint('Shin_'+a+str(j),(s*.18,y+.04,.29),le);ft=joint('Foot_'+a+str(j),(s*.18,y-.03,.105),sh)
   limb([(s*.16,y,.53),(s*.18,y+.04,.39),(s*.18,y+.04,.29)],[.080,.061,.041],fur,le,sh,'fur',17,19)
   limb([(s*.18,y+.04,.29),(s*.18,y,.16),(s*.18,y-.03,.105)],[.041,.035,.033],fur,sh,ft,'fur',15,17)
   for k in [-1,1]:orb((s*.18+k*.026,y-.07,.07),(.028,.073,.052),'54464a',ft,'basalt',17,11)
  for j in range(4):
   p=(s*(.21-.015*j),.03-.10*j,.72);orb(p,(.036,.051,.030),'bf8b73','Chest' if j>1 else 'Body','fur',14,10)
 # beard and tuft
 tube([(0,-.57,.79),(0,-.63,.65),(0,-.61,.59)],[.064,.049,.001],'ba997d','Head','fur',19,20)
 tube([(0,.45,.67),(0,.57,.72),(0,.64,.78)],[.066,.054,.001],fur,'Tail','fur',19,20)
 gem((0,-.63,1.105),(.052,.039,.079),'ffb868','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.04*sin(u));r('Chest',.042*sin(u));r('Head',.065*sin(u),0,.12*sin(u));r('Tail',.12*sin(u));l('Root',0,0,.025*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.08*sin(u+s));r('Horn_'+a,.025*sin(u))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.32 if k=='Walk' else .51 if k=='Run' else .045
    r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.36*max(v,0) if k in ['Walk','Run'] else .05*v);r('Foot_'+a+str(j),.17*v if k in ['Walk','Run'] else .03*v)
  if k=='Jump':l('Root',0,-.21*h,.29*h);r('Body',-.22*sin(u))
  if k=='Headbutt':r('Head',.40*h);r('Chest',.19*h);l('Root',0,-.20*h,0)
 render_anim('VEL_F027_Cendral',[('Idle',3.5),('Walk',1.5),('Run',1.15),('Jump',1.8),('Headbutt',1.6)],anim)
def forge():
 start();joint('Lava',(0,0,.16),'Root');joint('Core',(0,.49,1.8),'Root');joint('Ring',(0,.49,1.8),'Root')
 def rock(t,a,p):return mix('343542','77717a',.20+.40*t+.12*sin(a*7+t*6)**2)
 boulder((0,0,.10),(2.12,1.62,.20),rock,'Root','basalt',48,23,2)
 def f(u,t):
  a=u*tau;return V([1.66*t*cos(a),1.25*t*sin(a)-.06,.322+.008*sin(12*t+3*a)*sin(pi*t)]),mix('be3b21','f9aa4a',.30+.35*t+.20*sin(14*t+4*a)),(u,t),'Lava'
 gs['lava'].grid(54,24,f,True,True)
 # stepping platforms and volcanic basalt pillars rather than another uniform arch
 for j in range(5):
  p=(.16*sin(j*1.3),-1.14+.35*j,.33+.03*j);boulder(p,(.36,.25,.13),rock,'Root','basalt',25,17,j)
  if j%2==0:gem((p[0],p[1]-.12,p[2]+.12),(.055,.042,.055),'fa9a47','Root','glow')
 for s in [-1,1]:
  for j in range(3):
   x=s*(1.12+.28*j);y=.52+.10*j;h=2.05-.43*j
   def colfn(u,t):
    a=u*tau;rr=.215*(1+.07*sin(j+5*t));z=.21+h*t;xx=x-s*.14*t*t;return V([xx+rr*cos(a),y+rr*sin(a),z]),rock(t,a,None),(u,t),'Root'
   gs['basalt'].grid(6,14,colfn,False,True)
   boulder((x-s*.14,y,.21+h),(.24,.24,.10),'5e5960','Root','basalt',17,11,j)
   for k in range(3):
    z=.42+(h-.30)*k/3;gem((x-s*.06,y-.225,z),(.066,.043,.125),'ffb15d','Root','glow')
  # angled upper cross beams and basalt crystal clusters at sides
  P=[(s*1.02,.52,2.17),(s*.82,.51,2.40),(s*.43,.49,2.65),(0,.49,2.72)]
  tube(P,[.19,.18,.16,.15],rock,'Root','basalt',7,18,axis=(0,1,0))
  tube([V(p)+V([0,-.155,0]) for p in P],[.029,.025,.024,.022],'db8c45','Root','gold',10,20,axis=(0,1,0))
  for j in range(5):
   a=j*2.39;p=V([s*(1.56+.19*cos(a)),-.5+.18*sin(a),.31]);bb=joint('Crystal_'+str(s)+'_'+str(j),p,'Root');q=p+V([s*.10*cos(a),.07*sin(a),.24+.15*(j%3)])
   shard(p,q,.11,(0,0,.03),bb,bb,'4b3b4e','d47636',(1,0,0),11,13);gem(q-V([0,0,.075]),(.061,.05,.105),'ff9d47',bb,'glow')
 for j in range(8):
  a=j*tau/8;p=(.62*cos(a),.47,1.8+.62*sin(a));b=joint('Seal_'+str(j),p,'Ring');gem(p,(.09,.065,.14),'ffb859',b,'glow')
  tube([(p[0]+.13*cos(k*tau/18),p[1],p[2]+.13*sin(k*tau/18)) for k in range(19)],[.023]*19,'af835a',b,'gold',10,24,axis=(0,1,0))
 gem((0,.46,1.8),(.25,.17,.42),'ffbe62','Core','glow')
 for j in range(5):
  a=j*tau/5;p=(1.34*cos(a),1.0*sin(a)-.06,.35);b=joint('Ember_'+str(j),p,'Root');gem(p,(.06,.057,.095),'ffa44b',b,'glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Lava',0,0,.005*sin(u));r('Ring',0,.24*sin(u));r('Core',0,.19*sin(u),.10*cos(u));sc('Core',1+.09*h,1+.09*h,1+.09*h)
  for j in range(8):r('Seal_'+str(j),0,.31*sin(u+j*.4))
  for s in [-1,1]:
   for j in range(5):r('Crystal_'+str(s)+'_'+str(j),.04*sin(u+j),s*.055*sin(u+j));sc('Crystal_'+str(s)+'_'+str(j),1+.035*h,1+.035*h,1+.035*h)
  for j in range(5):l('Ember_'+str(j),0,0,.10*(1+sin(u+j)));r('Ember_'+str(j),.20*sin(u+j),.24*cos(u+j))
  if k=='Activate':r('Ring',0,.77*sin(u));l('Core',0,0,.15*h);sc('Core',1+.32*h,1+.32*h,1+.32*h)
  if k=='Eruption':l('Lava',0,0,.018*sin(u));[l('Ember_'+str(j),0,0,.52*h+.12*sin(u+j)) for j in range(5)]
 render_anim('VEL_E008_Forge_des_Braises',[('Idle_Glow',4.1),('Activate',3.2),('Eruption',3.0)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['salamander','hedgehog','crab','goat','forge']:globals()[fn]()
