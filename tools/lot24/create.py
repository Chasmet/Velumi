"""Eight additional original hostile creature designs for VELUMI."""
from pathlib import Path
import sys,importlib.util
spec=importlib.util.spec_from_file_location('hostilekit',Path(__file__).resolve().parents[1]/'lot21'/'create.py')
kit=importlib.util.module_from_spec(spec);sys.modules['hostilekit']=kit;spec.loader.exec_module(kit)
from hostilekit import * # available via module registration below in bootstrap
"""Eight original mini-bosses, each with a separate geometry design and motion set."""
# Larger enemies retain increased geometric resolution.
def boss_grid(self,n,m,fn,rev=False,loop=False):
 return kit._grid(self,max(5,round(n*.82)),max(4,round(m*.82)),fn,rev,loop)
Group.grid=boss_grid
def boss_pose(name,motion,attack,secondary,style,legs=(),arms=(),wings=(),segments=(),height=2.5):
 clips=[('Idle',3.3),(motion,2.0),('Telegraph',1.45),(attack,1.9),(secondary,2.1),('Guard',1.7),('Stagger',.95),('Phase_Change',2.45),('Defeat_Preview',2.45)]
 def anim(k,t,r,l,sc):
  u=t*tau;env=sin(pi*t)**2;hit=env*(.2+.8*S(.16,.42,t));loc=k==motion;wind=k=='Telegraph';strike=k==attack;second=k==secondary;phase=k=='Phase_Change';guard=k=='Guard';stagger=k=='Stagger';down=k=='Defeat_Preview'
  moving=loc and style not in ('hover','swim','ray');flight=loc and not moving
  l('Root',0,-height*.16*hit if strike else 0,height*(.035*sin(u)+(0.10+.07*sin(2*u) if flight else 0)+(.13*env if second or phase else 0)-(.25*env if down else 0)))
  r('Body',-.14*env if wind else .28*hit if strike else -.24*env if second else .8*env if down else .045*sin(u),0,.21*sin(2*u)*env if stagger else .08*sin(u))
  if 'Head' in bones:r('Head',-.25*env if wind else .38*hit if strike else .13*sin(2*u)*env if phase else .065*sin(u),0,.25*sin(u)*env if second or phase else .075*sin(u))
  if 'Jaw' in bones:r('Jaw',.90*hit if strike else .52*env if second else .045*sin(u))
  for i,(a,b,c) in enumerate(legs):
   v=sin(u+i*pi*.74);amp=.42 if moving else .035
   r(a,amp*v-.33*env if down else amp*v,0,.12*sin(u+i)*env if guard else 0);r(b,-amp*.7*max(v,0)+(.45*env if down else 0));r(c,amp*.24*v)
  for i,(a,b,c) in enumerate(arms):
   s=-1 if i%2==0 else 1
   r(a,-.88*env if wind else -1.6*hit if strike else -.82*env if second else .40*env if guard else .04*sin(u+i),s*.32*env if second else 0,s*.60*env if second else s*.12*sin(u));r(b,-.9*hit if strike else .48*env if guard else .15*sin(u+i));r(c,.35*env if strike or second else .08*sin(u+i))
  for i,(a,b,c) in enumerate(wings):
   s=-1 if a.endswith('_L') else 1;amp=.70 if flight or strike or phase else .20
   r(a,0,s*amp*sin(2*u),s*.12*cos(2*u));r(b,0,s*amp*.33*sin(2*u-.4));r(c,0,s*amp*.22*sin(2*u-.8))
  for i,b in enumerate(segments):
   r(b,.17*sin(u-i*.47)+(.40*hit if strike else .22*env if guard else 0),0,(.34 if loc or second else .12)*sin(u-i*.6))
  if style in ('hover','swim','ray'):
   sc('Body',1+.09*env if second or phase else 1+.025*sin(u),1+.09*env if second or phase else 1+.025*sin(u),1-.15*env if wind else 1+.045*sin(u))
  if style=='wheel':
   for i,b in enumerate(segments):r(b,0,1.2*env if strike else .3*sin(u+i),.25*env if second else .035*sin(u+i))
 render_anim(name,clips,anim)
def sylvarche():
 start();joint('Body',(0,0,1.50),'Root');joint('Head',(0,-.07,2.42),'Body')
 skin=gradient('493d2d','93815b')
 tube([(0,.03,.77),(0,0,1.15),(0,.03,1.82),(0,-.04,2.28)],[(.52,.46),(.62,.44),(.46,.35),(.30,.25)],skin,'Body','bark',42,35,repeat=2)
 orb((0,-.40,1.55),(.39,.17,.42),'344334','Body','moss',33,25);gem((0,-.58,1.55),(.23,.13,.32),'b4df80','Body','gem')
 orb((0,-.05,2.38),(.39,.32,.35),skin,'Head','bark',37,27)
 plate((0,-.32,2.38),(.30,.09,.25),'827b55','Head','wood');eye_pair(.14,-.44,2.43,.095,'Head','d7ed9f')
 legs=[];arms=[]
 for j in range(3):
  a=tau*j/3+pi/2;d=V([cos(a),sin(a),0]);p=d*.43+V([0,0,.99]);q=d*.90+V([0,0,.58]);r=d*1.04+V([0,0,.22]);t=d*1.30+V([0,0,.075]);A,B,C=articulated('Triph'+str(j),'L' if j%2==0 else 'R',[p,q,r,t],[.30,.26,.18,.13],'Body',skin,'bark',False);legs.append((A,B,C))
  for i in range(3):horn(t+V([.08*sin(i),.06*cos(i),.08]),t+d*.27+V([.10*sin(i),.07*cos(i),-.015]),.075,C,'725e3e','c2a678','wood')
 for s,side in [(-1,'L'),(1,'R')]:
  A,B,C=articulated('Bough',side,[(s*.35,.05,2.0),(s*.88,.10,1.65),(s*1.18,-.21,1.19),(s*1.29,-.46,.92)],[.20,.17,.12,.08],'Body',skin,'bark',False);arms.append((A,B,C))
  for j in range(7):
   p=(s*(.45+.12*j),.10,1.97-.11*j);q=(s*(.72+.12*j),.32,2.46-.11*j);horn(p,q,.096,A if j<3 else B,'685a3a','d0bc7f','bark')
  for j in range(9):
   p=(s*(.18+.07*j),.06,2.55+.035*j);q=(s*(.40+.09*j),.18,2.90+.035*j)
   horn(p,q,.077,'Head','65583a','c8ac73','bark')
   for k in range(3):
    e=V(q)+V([.05*cos(k),.05*sin(k),.01]);leaf(e,e+V([s*.22,.12*sin(k),.22+.04*k]),.11,(0,.02,.08),(1,0,0),'335d3c','a6bd6d','Head',True,'fabric',12)
 for j in range(18):
  a=j*2.399;p=(.42*cos(a),.40*sin(a),1.3+.045*j);q=(.63*cos(a),.55*sin(a),1.56+.04*j);leaf(p,q,.13,(0,0,.08),(1,0,0),'365737','97b46b','Body',True,'fabric',12)
  if j%3==0:gem((p[0],p[1],p[2]+.13),(.092,.077,.11),'b7dc8d','Body','gem')
 boss_pose('VEL_B013_Sylvarche','Root_March','Bough_Slam','Root_Sweep','terrestrial',legs,arms,height=2.7)
def medusa():
 start();joint('Body',(0,.04,1.40),'Root');joint('Head',(0,-.03,1.95),'Body')
 skin=gradient('4b6c71','acd4ca')
 # bell canopy with pleated edge and spiraling seam lines
 def bell(u,t):
  a=tau*u;rr=sin(pi*t)**.66*(1.07+.085*cos(12*a));z=1.36+1.04*t+.09*cos(12*a)*sin(pi*t)
  return (rr*cos(a),rr*sin(a),z),mix('407c83','d0e0bd',.13+.65*t+.13*sin(8*a)**2),(u,t),'Body'
 gs['scale'].grid(66,48,bell,False,True)
 orb((0,0,1.62),(.59,.55,.49),skin,'Body','scale',40,30)
 plate((0,-.57,1.73),(.25,.095,.23),'45706c','Head','rock');eye_pair(.115,-.667,1.78,.086,'Head','9de3d5')
 seg=[]
 for j in range(10):
  a=tau*j/10;d=V([cos(a),sin(a),0]);p=d*.67+V([0,0,1.43]);q=d*.84+V([0,0,.95]);r=d*.67+V([0,0,.55]);t=d*.98+V([0,0,.20])
  A=joint('Tentacle'+str(j),p,'Body');B=joint('TentacleMid'+str(j),q,A);C=joint('TentacleTip'+str(j),r,B)
  tube([p,q,r,t],[.105,.09,.059,.006],skin,lambda v:W(A,B,S(.15,.55,v)) if v<.59 else W(B,C,S(.59,.98,v)),'scale',20,35)
  seg.extend([A,B,C])
  for k in range(5):gem(V(p)*(1-k*.13)+V(q)*k*.13,(.037,.045,.045),'8cd7c2',A,'gem')
  gem((.91*cos(a),.91*sin(a),1.70),(.10,.10,.13),'8ac9ca','Body','cyan')
 for j in range(7):
  a=tau*j/7;p=(.22*cos(a),.22*sin(a),2.20);q=(.45*cos(a),.45*sin(a),2.62);horn(p,q,.085,'Body','5c9d9b','c6e8cd','scale')
 boss_pose('VEL_B014_Nerivelle','Swim','Tentacle_Sting','Bell_Pulse','swim',segments=seg,height=2.2)
def ray():
 start();joint('Body',(0,.02,1.20),'Root');joint('Head',(0,-.46,1.22),'Body');skin=gradient('66788a','b9c9b8')
 tube([(0,-.64,1.22),(0,-.28,1.26),(0,.28,1.20),(0,.62,1.12)],[(.39,.17),(.57,.24),(.48,.18),(.12,.08)],skin,'Body','scale',42,31)
 orb((0,-.51,1.22),(.45,.32,.20),skin,'Head','scale',39,25);eye_pair(.24,-.76,1.30,.10,'Head','c6e2d6')
 wings=[]
 for s,side in [(-1,'L'),(1,'R')]:
  p=V([s*.37,-.13,1.24]);q=V([s*1.04,.05,1.39]);t=V([s*2.12,.43,1.53]);A=joint('Wing_'+side,p,'Body');B=joint('WingMid_'+side,q,A);C=joint('WingTip_'+side,t,B);wings.append((A,B,C))
  def f(u,v):
   x=s*(.38+1.77*v);front=-.54+.77*v;back=.70+.45*sin(pi*v)-.47*v;y=front+(back-front)*u;z=1.22+.29*v+.13*sin(pi*u)*sin(pi*v);return (x,y,z),mix('799cac','d5d9bb',.23+.55*v+.13*sin(u*15)**2),(u,v), W(A,B,S(.1,.52,v)) if v<.53 else W(B,C,S(.53,.98,v))
  gs['wing'].grid(42,43,f)
  for j in range(10):
   v=.12+j*.077;p0=(s*(.38+1.77*v),-.44+.75*v,1.24+.29*v);q0=(p0[0]+s*.08,.68+.45*sin(pi*v)-.47*v,1.23+.29*v);line([p0,(p0[0]+s*.10,(p0[1]+q0[1])*.5,p0[2]+.10),q0],.024,'a7b9b1',A if v<.33 else B if v<.67 else C,'scale',10,20)
  horn((s*.27,-.63,1.33),(s*.43,-.97,1.55),.096,'Head','839c9f','e3e5c4')
  for j in range(6):gem((s*(.48+j*.21),.09,1.39+j*.035),(.064,.08,.04),'9bd3e0','Body' if j<2 else B,'cyan')
 seg=[];pts=[(0,.52,1.13),(.05,.81,1.08),(.20,1.15,1.14),(.35,1.48,1.28),(.42,1.75,1.41)]
 for i,p in enumerate(pts):seg.append(joint('Tail'+str(i),p,'Body' if i==0 else seg[-1]))
 tube(pts,[.145,.106,.066,.039,.006],skin,lambda v:W(seg[min(3,int(v*4))],seg[min(4,int(v*4)+1)],min(1,v*4-min(3,int(v*4)))),'scale',25,38)
 for s in [-1,1]:tapered(pts[-2],(.42+s*.38,1.87,1.51),.12,(0,.03,.05),seg[-1],'8faeb3','d8ddc0','wing',(0,1,0),17,20)
 boss_pose('VEL_B015_Mantavol','Glide','Dive_Sweep','Wind_Pulse','ray',wings=wings,segments=seg,height=1.5)
def wheel():
 start();joint('Body',(0,0,1.31),'Root');joint('Head',(0,-.15,1.32),'Body')
 # central resonator inside a radial broken basalt wheel, eight hinged rune modules
 skin=gradient('454858','7f889d');plate((0,0,1.31),(.49,.38,.48),skin,'Body','rock');gem((0,-.41,1.31),(.32,.15,.31),'879dcf','Head','cyan')
 seg=[]
 for j in range(8):
  a=tau*j/8;r0=.87;p=(r0*cos(a),0,1.31+r0*sin(a));b=joint('Resonator'+str(j),p,'Body');seg.append(b)
  # concentric curved basalt blade segment
  P=[]
  for k in range(7):
   aa=a-.28+k*.56/6;P.append((r0*cos(aa),0,1.31+r0*sin(aa)))
  tube(P,[.18,.23,.25,.26,.25,.23,.18],skin,b,'rock',27,28)
  p0=V(p);q=p0+V([.34*cos(a),0,.34*sin(a)]);horn(p0,q,.17,b,'4f556a','a0c9d7','rock')
  gem(p0+V([0,-.25,0]),(.13,.095,.13),'9dcdda',b,'cyan')
  for k in range(3):
   aa=a-.15+.15*k;pp=(.95*cos(aa),-.20,1.31+.95*sin(aa));gem(pp,(.057,.05,.058),'88bbc9',b,'cyan')
 for j in range(4):
  a=tau*j/4+.2;p=(.43*cos(a),-.25,1.31+.43*sin(a));q=(.75*cos(a),-.15,1.31+.75*sin(a));horn(p,q,.085,'Body','626b81','b1bccb','rock')
 boss_pose('VEL_B016_Resonark','Hover','Resonance_Slam','Radial_Burst','wheel',segments=seg,height=2.5)
def mantis():
 start();joint('Body',(0,.07,1.16),'Root');joint('Head',(0,-.14,2.02),'Body');joint('Jaw',(0,-.28,1.90),'Head');skin=gradient('785541','c0a472')
 tube([(0,.10,.67),(0,.12,1.13),(0,.01,1.65),(0,-.08,1.92)],[(.28,.25),(.32,.25),(.25,.21),(.15,.14)],skin,'Body','scale',40,30)
 orb((0,-.14,2.03),(.29,.25,.25),skin,'Head','horn',38,27);eye_pair(.20,-.35,2.10,.12,'Head','e3bf64')
 teeth(0,-.39,1.94,.25,5,'Head',-1,.07)
 legs=[];arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  horn((s*.13,-.09,2.18),(s*.45,.09,2.68),.077,'Head','a08050','f0d7a1','horn',(s*.025,-.03,.12))
  A,B,C=articulated('Scythe',side,[(s*.21,-.02,1.64),(s*.61,-.08,1.43),(s*.74,-.45,1.18),(s*.80,-.62,1.05)],[.15,.135,.12,.10],'Body',skin,'scale',False);arms.append((A,B,C))
  tube([(s*.74,-.46,1.18),(s*.98,-.66,1.3),(s*1.01,-.86,1.62),(s*.80,-1.03,1.93)],[.14,.12,.076,.006],gradient('9b6c3e','e4c48a'),C,'horn',23,30)
  for j in range(5):
   p=(s*(.81+.025*j),-.63-.055*j,1.32+.105*j);horn(p,(p[0]-s*.16,p[1]-.02,p[2]+.01),.043,C,'8b633d','e8d0a4')
  for j in range(2):
   y=.01+j*.3;legs.append(articulated('Leg'+str(j),side,[(s*.23,y,1.00-j*.12),(s*.61,y+.18,.75-j*.10),(s*.45,y-.12,.23),(s*.62,y-.26,.08)],[.16,.13,.086,.07],'Body',skin,'scale'))
  for j in range(5):plate((s*.17,-.18,1.03+.13*j),(.16,.07,.095),skin,'Body','horn')
  for j in range(5):tapered((s*.18,.18,1.06+j*.12),(s*.46,.46,1.11+j*.12),.09,(0,.07,.02),'Body','705440','d9b782','wing',(1,0,0),15,21)
 gem((0,-.26,1.61),(.12,.07,.18),'d9b972','Body','amber')
 boss_pose('VEL_B017_Sablomante','Stalk','Scythe_Lunge','Double_Sweep','terrestrial',legs,arms,height=2.3)
def mammoth():
 start();joint('Body',(0,.18,1.13),'Root');joint('Chest',(0,-.40,1.29),'Body');joint('Head',(0,-.92,1.52),'Chest');skin=gradient('686d70','c8c1ad')
 orb((0,.24,1.21),(.65,.94,.75),skin,'Body','fur',49,37);orb((0,-.48,1.36),(.62,.62,.75),skin,'Chest','fur',43,32)
 orb((0,-.93,1.55),(.49,.48,.53),skin,'Head','fur',44,31);eye_pair(.29,-1.32,1.63,.105,'Head','b6dfe4')
 seg=[];pts=[(0,-1.16,1.45),(0,-1.36,1.10),(.03,-1.40,.73),(.08,-1.6,.48),(.10,-1.84,.63)]
 for i,p in enumerate(pts):seg.append(joint('Trunk'+str(i),p,'Head' if i==0 else seg[-1]))
 tube(pts,[.25,.21,.17,.13,.10],skin,lambda v:W(seg[min(3,int(v*4))],seg[min(4,int(v*4)+1)],min(1,v*4-min(3,int(v*4)))),'fur',35,47)
 orb((.10,-1.86,.63),(.11,.06,.10),'918e83',seg[-1],'fur',26,18)
 legs=[]
 for s,side in [(-1,'L'),(1,'R')]:
  # long recurved tusk and frost-edged ears
  tube([(s*.31,-1.16,1.17),(s*.56,-1.55,.97),(s*.76,-1.98,1.20),(s*.68,-2.14,1.71)],[.145,.125,.082,.004],gradient('b9ad95','ede3c3'),'Head','horn',22,37)
  tapered((s*.32,-.84,1.78),(s*.73,-.65,1.19),.25,(0,.05,.06),'Head','737b81','b7c8cb','fur',(0,1,0),22,26)
  for j in [0,1]:
   y=-.48+j*1.12;pa='Chest' if j==0 else 'Body';legs.append(articulated('Leg'+str(j),side,[(s*.45,y,1.02),(s*.47,y+.05,.62),(s*.49,y-.01,.25),(s*.50,y-.15,.12)],[.29,.24,.21,.18],pa,skin,'fur',False))
   plate((s*.50,y-.14,.13),(.26,.30,.15),'939b99',legs[-1][-1],'rock')
  for j in range(9):
   p=(s*(.45+.06*sin(j)),.68-j*.14,1.48+.07*sin(j));q=(s*.69,.75-j*.14,1.85+.08*sin(j));horn(p,q,.094,'Body' if j<6 else 'Chest','94b1bf','e6eff1','rock')
  for j in range(6):tapered((s*.55,-.25+j*.20,1.19),(s*.69,-.22+j*.20,.65),.115,(0,.05,-.08),'Chest' if j<2 else 'Body','a19f96','d3cbb6','fur',(0,1,0),15,23)
 for j in range(11):gem((.25*sin(j),.60-j*.11,1.98-.016*j),(.10,.095,.17),'a2ccd9','Body' if j<7 else 'Chest','cyan')
 boss_pose('VEL_B018_Frimadonte','Heavy_March','Tusk_Charge','Trunk_Sweep','terrestrial',legs,segments=seg,height=2.1)
def hydra():
 start();joint('Body',(0,.18,.85),'Root');skin=gradient('345447','719b70')
 orb((0,.22,.85),(.69,.78,.47),skin,'Body','scale',47,32);orb((0,-.27,.90),(.62,.46,.39),skin,'Body','scale',42,29)
 legs=[];heads=[]
 for s,side in [(-1,'L'),(1,'R')]:
  for j in range(3):
   y=-.34+j*.45;legs.append(articulated('Leg'+str(j),side,[(s*.47,y,.75),(s*.76,y+.11,.51),(s*.81,y-.04,.20),(s*.94,y-.13,.075)],[.21,.17,.12,.098],'Body',skin,'scale'))
 for j in range(3):
  s=j-1;P=[(s*.34,-.22,.96),(s*.47,-.38,1.27+.16*(1-abs(s))),(s*.67,-.59,1.63+.26*(1-abs(s))),(s*.74,-.78,1.68+.26*(1-abs(s)))]
  A=joint('Neck'+str(j),P[0],'Body');B=joint('NeckMid'+str(j),P[1],A);C=joint('Head'+str(j),P[2],B);heads.extend([A,B,C])
  tube(P,[.23,.20,.16,.13],skin,lambda t:W(A,B,S(.1,.5,t)) if t<.58 else W(B,C,S(.58,.98,t)),'scale',26,35)
  x,y,z=P[-1];orb((x,y-.14,z),(.26,.29,.22),skin,C,'scale',37,28)
  orb((x,y-.37,z-.085),(.18,.18,.10),'618160',C,'scale',29,21)
  for ss in [-1,1]:
   eye((x+ss*.18,y-.30,z+.09),(.084,.05,.081),C,'e2bd59')
   horn((x+ss*.13,y-.07,z+.13),(x+ss*.27,y+.06,z+.40),.078,C,'9a8159','d7c593')
  teeth(x,y-.49,z-.05,.24,6,C,-1,.063)
  for k in range(4):gem((x+.08*sin(k),y+.18*k,z+.16-.15*k),(.063,.075,.09),'82c58b',C if k<2 else B,'gem')
 for j in range(12):
  p=(.48*sin(j*2.1),.70-j*.098,1.28-.02*sin(j));q=(p[0]*1.12,p[1]+.06,p[2]+.29);horn(p,q,.09,'Body','617c51','b0c386','rock')
 seg=[];pts=[(0,.84,.83),(0,1.12,.68),(.12,1.43,.61),(.33,1.71,.78),(.48,1.88,.96)]
 for i,p in enumerate(pts):seg.append(joint('Tail'+str(i),p,'Body' if i==0 else seg[-1]))
 tube(pts,[.25,.18,.12,.065,.005],skin,lambda v:W(seg[min(3,int(v*4))],seg[min(4,int(v*4)+1)],min(1,v*4-min(3,int(v*4)))),'scale',29,40)
 boss_pose('VEL_B019_Hydralys','Marsh_March','Triple_Lunge','Tail_Sweep','terrestrial',legs,segments=heads+seg,height=1.8)
def armadillo():
 start();joint('Body',(0,.15,.83),'Root');joint('Head',(0,-.59,.78),'Body');joint('Jaw',(0,-.78,.63),'Head');skin=gradient('3d3534','876448')
 orb((0,.15,.84),(.62,.87,.54),skin,'Body','scale',46,33);tube([(0,-.46,.79),(0,-.66,.83),(0,-.89,.73),(0,-1.07,.62)],[(.31,.27),(.29,.25),(.20,.17),(.14,.08)],skin,'Head','scale',33,31);eye_pair(.20,-.88,.85,.10,'Head','f5a369')
 orb((0,-.88,.61),(.17,.22,.09),'5e4d3e','Jaw','scale',27,21)
 seg=[];legs=[]
 # vaulted overlapping mineral shell plates with lava seams, each individually rigged
 for j in range(7):
  y=-.48+j*.21;A=joint('Shell'+str(j),(0,y,.88),'Body');seg.append(A)
  for k in range(7):
   a=pi*(k+.5)/7;x=.65*cos(a);z=.82+.50*sin(a);plate((x,y,z),(.21,.17,.17),gradient('594239','9d7460'),A,'rock')
   if (j+k)%2==0:gem((x*1.05,y-.12,z+.035),(.067,.058,.068),'f3a761',A,'red')
   if j%2==0:horn((x,y,z),(x*1.27,y+.07,z+.20),.085,A,'50403b','b08a69','rock')
 for s,side in [(-1,'L'),(1,'R')]:
  for j in range(2):
   y=-.38+j*.91;legs.append(articulated('Leg'+str(j),side,[(s*.44,y,.69),(s*.57,y+.05,.40),(s*.58,y-.06,.19),(s*.60,y-.17,.10)],[.24,.20,.15,.13],'Body',skin,'scale'))
  horn((s*.22,-.57,1.00),(s*.44,-.75,1.25),.11,'Head','625045','a68e72','rock')
  for j in range(4):gem((s*.32,-.40+j*.26,.93),(.075,.08,.064),'ef9b56','Body','red')
 pts=[(0,.89,.76),(0,1.13,.77),(.10,1.37,.91),(.25,1.57,1.10)]
 tail=[]
 for i,p in enumerate(pts):tail.append(joint('Tail'+str(i),p,'Body' if i==0 else tail[-1]))
 tube(pts,[.21,.16,.10,.02],skin,lambda v:W(tail[min(2,int(v*3))],tail[min(3,int(v*3)+1)],min(1,v*3-min(2,int(v*3)))),'scale',26,34)
 for s in [-1,1]:horn((s*.08,1.53,1.07),(s*.22,1.72,1.25),.095,tail[-1],'634c3c','be9b78')
 boss_pose('VEL_B020_Basalcor','Heavy_March','Shell_Charge','Magma_Shake','terrestrial',legs,segments=seg+tail,height=1.5)
if __name__=='__main__':
 for k in sys.argv[1:] or ['sylvarche','medusa','ray','wheel','mantis','mammoth','hydra','armadillo']:globals()[k]()
