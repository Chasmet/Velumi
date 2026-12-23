"""VELUMI lot 03 — original fantasy wildlife, boss and living scenery."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
import importlib.util
spec=importlib.util.spec_from_file_location("velumi_lot02",Path(__file__).resolve().parent.parent/"lot02"/"create.py")
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
from meshkit import *
from PIL import Image
import random
M=base.M;start=base.start;orb=base.orb;joint=base.joint;limb=base.limb;gem=base.gem;eye=base.eye;ruff=base.ruff;vine=base.vine;render_anim=base.render_anim
def fox():
 start();joint('Hips',(0,.39,.61),'Root');joint('Chest',(0,-.30,.71),'Hips');joint('Neck',(0,-.45,.79),'Chest');joint('Head',(0,-.64,1.08),'Neck')
 # elongated tapered body, white underside, dark socks, broad fluffy chest and swept tail
 def coat(t,a,p):return mix('a65129','f2af62',.25+.46*t+.12*sin(a*3+2*t))
 orb((0,.07,.63),(.25,.57,.27),coat,'Hips','fur',40,24)
 orb((0,-.29,.70),(.265,.33,.31),'db8741','Chest','fur',40,24)
 orb((0,.04,.47),(.20,.43,.15),'f6dfb4','Hips','fur',30,18)
 limb([(0,-.27,.70),(0,-.44,.85),(0,-.61,1.05)],[.24,.22,.19],coat,'Chest','Neck','fur',28,18)
 # fox head and pointed muzzle, cheek ruffs shaped like a mask
 orb((0,-.67,1.09),(.29,.265,.255),'de8f43','Head','fur',42,24)
 tube([(0,-.73,1.05),(0,-.95,1.025),(0,-1.15,.975)],[(.205,.137),(.143,.10),(.061,.049)],'f3d9b2','Head','fur',29,18)
 orb((0,-1.16,.986),(.071,.058,.043),'30252c','Head','ink',24,14)
 line([(-.095,-1.095,.94),(0,-1.157,.923),(.095,-1.095,.94)],.009,'422e29','Head','ink')
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.169,-.862,1.12),(.102,.068,.107),'Head','f5ffc2')
  ruff((s*.109,-.814,1.045),(s*.325,-.60,.91),.125,'Head','fbecd3','f4d8b0')
  for j in range(3):ruff((s*.19,-.68,1.05-j*.056),(s*(.36-.023*j),-.48,.95-j*.044),.061,'Head','e3a459','fef0d2')
  er=joint('Ear_'+side,(s*.185,-.61,1.22),'Head')
  p=V([s*.18,-.60,1.23]);q=V([s*.36,-.52,1.74])
  tube([p,p*.45+q*.55,q],[(.15,.11),(.10,.065),(.003,.003)],'c56f33',er,'fur',25,20)
  leaf(p+V([0,-.09,.025]),q+V([0,-.029,-.067]),.10,(0,-.033,0),(1,0,0),'774c4b','f8cdaf',er,False,'fur',15)
  ruff((s*.20,-.61,1.34),(s*.32,-.57,1.48),.043,er,'f5ddbd','f9eacc')
  # all four legs jointed; front and hind anatomy differ
  for k,y,z in [('Fore',-.31,.68),('Hind',.40,.64)]:
   x=.166;hip='Chest' if k=='Fore' else 'Hips'
   a=joint(k+'_'+side,(s*x,y,z),hip);b=joint(k+'Shin_'+side,(s*.18,y+(.055 if k=='Fore' else -.105),.31),a);f=joint(k+'Paw_'+side,(s*.18,y-.03,.082),b)
   if k=='Hind':orb((s*.184,y,.55),(.148,.20,.24),'bd682f',a,'fur',24,16)
   limb([(s*x,y,z),(s*.18,y,.49),(s*.18,y+(.055 if k=='Fore' else -.105),.31),(s*.18,y-.03,.10)],[.093,.082,.054,.043],lambda t,a,p:mix('d98b42','422e2d',S(.31,.86,t)),a,b,'fur',20,18)
   orb((s*.18,y-.08,.067),(.076,.124,.061),'463234',f,'fur',24,14)
   for i in range(3):orb((s*.18+(i-1)*.040,y-.178,.058),(.028,.039,.037),'563e36',f,'fur',12,9)
 # silky chest tufts
 for j in range(7):
  x=(j-3)*.06;ruff((x,-.55,.97),(x*1.07,-.63,.69-.078*(1-abs(x))),.057,'Chest','e7a26b','fff1ce')
 # big tail composed of a single skinned curved surface plus accent tufts
 pts=V([(0,.51,.73),(0,.80,.85),(.08,1.16,.88),(.19,1.53,.81),(.31,1.80,.70),(.37,2.01,.73)])
 for i,p in enumerate(pts):joint('Tail'+str(i),p,'Hips' if i==0 else 'Tail'+str(i-1))
 def wt(t):
  f=t*5;i=min(4,int(f));return W('Tail'+str(i),'Tail'+str(i+1),f-i)
 tube(pts,[.097,.20,.26,.23,.145,.004],lambda t,a,p:pal([(0,'b7652e'),(.37,'e2a04b'),(.67,'dc8141'),(.78,'d5bba0'),(1,'fff4de')],t),wt,'fur',42,40,repeat=2)
 for j in range(11):
  t=.18+j*.048;f=t*5;i=min(4,int(f));p=pts[i]*(1-(f-i))+pts[i+1]*(f-i);u=j*2.399
  p=p+V([.16*cos(u),0,.15*sin(u)]);ruff(p,p+V([.09*cos(u),.23,.09*sin(u)]),.058,'Tail'+str(i),'d88f43','f0bb73')
 # leaf talisman collar: Velumi forest motif
 tube([(0,-.40,.83),(0,-.44,.86),(0,-.48,.89)],[(.243,.245),(.238,.235),(.228,.225)],'2f6d5f','Neck','fabric',28,10)
 gem((0,-.69,.85),(.065,.039,.092),'66ebbd','Neck')
 for s in [-1,1]:leaf((s*.07,-.66,.86),(s*.19,-.58,.78),.04,(0,-.02,0),(0,0,1),'2b7b58','adcf65','Neck')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2
  l('Hips',0,0,.017*sin(2*u));r('Chest',.023*sin(u));r('Neck',.035*sin(u));r('Head',.045*cos(u),0,.08*sin(u))
  for j in range(6):r('Tail'+str(j),.055*sin(u-j*.4),0,.14*sin(u-j*.5))
  for s,side in [(-1,'L'),(1,'R')]:
   r('Ear_'+side,.04*sin(u+s),s*.09*sin(u+.5*s))
   for k2 in ['Fore','Hind']:
    v=sin(u+s*pi/2+(pi if k2=='Hind' else 0));amp=.37 if k=='Walk' else .75 if k=='Run' else 0
    if k=='Pounce':v=sin(pi*t);amp=.58
    r(k2+'_'+side,amp*v);r(k2+'Shin_'+side,-amp*.8*max(0,v));r(k2+'Paw_'+side,-amp*.25*v)
  if k=='Run':l('Hips',0,0,.066*(1-cos(2*u)))
  if k=='Pounce':l('Root',0,-.34*h,.40*h);r('Chest',-.35*h);r('Head',.20*h)
  if k=='Sniff':r('Neck',.57*h);r('Head',.27*h,0,.10*sin(3*u)*h)
 render_anim('VEL_F004_Rousseve',[('Idle_Breathing',3.8),('Walk',1.25),('Run',.82),('Pounce',1.4),('Sniff',3)],anim)

def owl():
 start();joint('Body',(0,.02,.57),'Root');joint('Head',(0,-.042,1.0),'Body');joint('Tail',(0,.31,.52),'Body')
 def plum(t,a,p):return mix('473a58','b2958e',.27+.38*t)
 orb((0,.06,.65),(.39,.33,.50),plum,'Body','fur',42,26)
 orb((0,-.23,.66),(.31,.18,.36),'ddd1b9','Body','fur',32,20)
 orb((0,-.017,1.16),(.45,.37,.38),'7e6473','Head','fur',44,26)
 # heart-shaped facial discs layered as feather bezels, gold eyes and small beak
 for s,side in [(-1,'L'),(1,'R')]:
  orb((s*.195,-.315,1.16),(.24,.112,.28),'d9c8b1','Head','fur',34,22)
  orb((s*.188,-.40,1.16),(.173,.072,.199),'665069','Head','fur',30,20)
  eye((s*.19,-.456,1.18),(.139,.061,.15),'Head','ffe8ad')
  for j in range(12):
   a=-pi/2+j*tau/12;p=V([s*.19+.16*cos(a),-.413,1.16+.19*sin(a)]);q=V([s*.19+.243*cos(a),-.36,1.16+.276*sin(a)])
   leaf(p,q,.032,(0,-.015,0),(cos(a+pi/2),0,sin(a+pi/2)),'bfa18c','eee1c6','Head',False,'fur',7)
  p=V([s*.28,-.04,1.39]);q=V([s*.48,.06,1.76])
  ruff(p,q,.107,'Head','775867','c59a87','fur')
  leaf(p+V([0,-.06,.02]),q+V([0,-.026,-.03]),.07,(0,-.012,0),(1,0,0),'9b6b67','edc69c','Head',False,'fur',9)
  leg=joint('Foot_'+side,(s*.18,.015,.25),'Body')
  tube([(s*.18,.01,.35),(s*.18,-.01,.17),(s*.18,-.07,.09)],[.08,.052,.04],'c99a63',leg,'scale',14,12)
  for j in range(3):
   x=s*.18+(j-1)*.058
   tube([(s*.18,-.07,.09),(x,-.20,.06),(x,-.25,.04)],[.033,.026,.008],'c7a77e',leg,'scale',9,9)
   ruff((x,-.22,.058),(x,-.29,.027),.021,leg,'6d625a','e8d2ba','rock')
  # articulated wings with overlapping primary feathers and separate shoulder/forewing
  a=joint('Wing_'+side,(s*.29,.08,.91),'Body');b=joint('WingTip_'+side,(s*.86,.10,.95),a)
  orb((s*.51,.10,.91),(.32,.23,.13),'6e5e77',a,'fur',30,18)
  for j in range(9):
   v=j/8;p=V([s*(.40+.58*v),.07+.15*v,.94-.015*v]);q=V([s*(.67+1.07*v),.55-.47*v,.80-.08*v])
   leaf(p,q,.116-.035*v,(0,0,.025),(0,1,0),'63536f','d4aa91',a if j<4 else b,True,'wing',18)
   # individual dark pattern line halfway along the feather
   pp=p+(q-p)*.67;qq=p+(q-p)*.80
   leaf(pp,qq,.074-.020*v,(0,0,.009),(0,1,0),'2f344d','7e6a80',a if j<4 else b,False,'wing',8)
  for j in range(5):
   p=V([s*(.35+.14*j),.02,.985]);q=p+V([s*.25,.24,-.015])
   leaf(p,q,.09,(0,0,.028),(0,1,0),'927b93','e3bd98',a if j<4 else b,True,'wing',12)
 # beak and forehead star
 tube([(0,-.405,1.14),(0,-.548,1.075),(0,-.50,.99)],[(.078,.059),(.057,.038),(.003,.003)],'bc9356','Head','trim',20,16)
 gem((0,-.37,1.48),(.055,.024,.075),'a3fdd8','Head')
 for j in range(6):
  x=(j-2.5)*.09;p=V([x*.54,.32,.49]);q=V([x*1.53,.84,.29-.08*abs(x)])
  leaf(p,q,.079,(0,0,.022),(1,0,0),'57415d','c4a598','Tail',True,'wing',16)
 for j in range(5):
  for i in range(5-j%2):
   x=(i-(4-j%2)/2)*.10;z=.44+j*.103
   leaf((x,-.362,z+.055),(x,-.40,z-.06),.041,(0,-.014,0),(1,0,0),'ae967f','ece1c7','Body',False,'fur',7)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.025*sin(u));r('Head',.04*sin(u),0,.10*sin(u));r('Tail',.08*sin(u))
  l('Root',0,0,.045*sin(2*u) if k=='Flight' else 0)
  for s,side in [(-1,'L'),(1,'R')]:
   # Folded wings at rest, extended in flight; rotations applied on anatomical pivots
   a=1.05*sin(2*u) if k=='Flight' else .12*sin(u) if k=='Glide' else .09*sin(u)-.91
   r('Wing_'+side,0,s*a,s*(.42 if k in ['Perch','Look_Around'] else .04*sin(u)));r('WingTip_'+side,0,s*(.22*sin(2*u) if k=='Flight' else .20),s*(.34 if k in ['Perch','Look_Around'] else .06*sin(u)))
   r('Foot_'+side,.23*sin(u+s) if k=='Flight' else .025*sin(u))
  if k=='Look_Around':r('Head',.16*h,0,.99*sin(u)*h)
 render_anim('VEL_F005_Astreplume',[('Perch',3.6),('Flight',1.2),('Glide',2.4),('Look_Around',3.4)],anim)
def turtle():
 start();joint('Body',(0,.10,.46),'Root');joint('Neck',(0,-.55,.47),'Body');joint('Head',(0,-.82,.53),'Neck');joint('Tail',(0,.73,.27),'Body')
 orb((0,.10,.37),(.53,.71,.29),'758957','Body','scale',40,24)
 # hemispherical vaulted shell with tessellated ridges and bronze-green pattern
 def pos(u,v):
  a=tau*u;b=pi*.50*v;rad=.95+.045*cos(a*6)*sin(b);return V([.64*rad*cos(a)*sin(b),.08+.82*rad*sin(a)*sin(b),.43+.75*cos(b)])
 def shell(u,v):
  p=pos(u,v);n=6+round(v*15);x=(u*n)%1;y=(v*6)%1;edge=max(abs(x-.5),abs(y-.5));color=mix('30645b','b4ae6a',.31+.38*cos(tau*x)*cos(tau*y));color=mix(color,'263e38',S(.37,.49,edge)*.87)
  return p,color,(u*2,v), 'Body'
 gs['scale'].grid(108,39,shell,True,True)
 for j in range(13):
  u=tau*j/13;p=V([.62*cos(u),.08+.79*sin(u),.45]);q=p+V([.085*cos(u),.095*sin(u),-.045]);orb(p,(.10,.10,.062),'84864f','Body','rock',14,8)
  gem(q,(.035,.035,.060),'81cdb1','Body')
 line([pos(u,.982)+V([0,0,.01]) for u in np.linspace(0,1,65)],.052,'92845e','Body','rock',13,60)
 # soft expressive head and extending neck
 limb([(0,-.44,.45),(0,-.68,.46),(0,-.86,.52)],[.18,.15,.13],'69885c','Body','Neck','scale',24,18)
 orb((0,-.88,.55),(.24,.27,.20),'8bb678','Head','scale',38,24)
 orb((0,-1.03,.47),(.20,.20,.10),'d6cba3','Head','fur',30,18)
 line([(-.17,-1.08,.49),(-.10,-1.19,.47),(0,-1.22,.47),(.10,-1.19,.47),(.17,-1.08,.49)],.009,'384d42','Head','ink')
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.139,-1.065,.60),(.092,.055,.10),'Head','e7ffd1')
  for j in range(3):orb((s*(.164+.013*j),-.875-.04*j,.42+.024*j),(.023,.026,.016),'c0d29a','Head','scale',10,7)
  for k,y in [('Front',-.44),('Rear',.49)]:
   a=joint(k+'_'+side,(s*.37,y,.33),'Body');b=joint(k+'Foot_'+side,(s*.56,y-.05,.13),a)
   limb([(s*.36,y,.34),(s*.52,y+.025,.22),(s*.56,y-.05,.13)],[.15,.12,.08],'6e9560',a,b,'scale',20,17)
   orb((s*.58,y-.15,.098),(.15,.21,.091),'8aa476',b,'scale',26,16)
   for j in range(3):ruff((s*.58+(j-1)*.080,y-.28,.082),(s*.58+(j-1)*.080,y-.37,.043),.038,b,'aca87c','d7cba7','rock')
 tube([(0,.71,.27),(0,.91,.20),(0,1.08,.15)],[.09,.058,.003],'668659','Tail','scale',18,12)
 # gardens on shell: clusters of small mossy leaves and enchanted little mushrooms
 for j in range(19):
  a=j*2.399;rad=.14+.36*((j%6)/5);p=V([rad*cos(a),.08+rad*sin(a),.43+.75*sqrt(max(.05,1-(rad/.72)**2))-.03]);q=p+V([.13*cos(a),.13*sin(a),.15+.05*sin(j)])
  leaf(p,q,.072,(0,0,.025),(cos(a+pi/2),sin(a+pi/2),0),'286c55','a4c96e','Body',True,'fabric',10)
 for j,(x,y,z,h) in enumerate([(-.23,-.03,1.12,.19),(.17,.18,1.12,.27),(-.07,.42,1.04,.15)]):
  p=V([x,y,z]);q=p+V([.018*sin(j),.02,h]);tube([p,(p+q)*.5,q],[.033,.025,.039],'e5c7a0','Body','fur',12,10)
  orb(q+V([0,0,.023]),(.12,.12,.065),lambda t,a,p:mix('986c75','f5ae81',t),'Body','scale',24,14)
  for i in range(5):a=tau*i/5;orb(q+V([.066*cos(a),.066*sin(a),.069]),(.012,.012,.008),'ffe8ba','Body','fur',9,6)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.013*sin(u));r('Neck',.035*sin(u));r('Head',.035*sin(u),0,.09*sin(u));r('Tail',.03*sin(u),0,.18*sin(u));l('Root',0,0,.012*sin(2*u) if k=='Walk' else 0)
  for s,side in [(-1,'L'),(1,'R')]:
   for k2 in ['Front','Rear']:
    v=sin(u+s*pi/2+(pi if k2=='Rear' else 0));amp=.36 if k=='Walk' else .45 if k=='Swim' else 0
    r(k2+'_'+side,amp*v,s*.10*max(0,v));r(k2+'Foot_'+side,-amp*.6*v)
    if k=='Hide':r(k2+'_'+side,0,s*.60*h);r(k2+'Foot_'+side,.50*h)
  if k=='Hide':l('Neck',0,.35*h,0);r('Head',-.10*h)
  if k=='Look':r('Head',-.22*h,0,.50*sin(u)*h)
 render_anim('VEL_F006_Mossara',[('Idle_Breathing',3.8),('Walk',1.8),('Swim',1.8),('Hide',2.2),('Look',2.7)],anim)
def scorpion():
 start();joint('Body',(0,.08,.75),'Root');joint('Head',(0,-.67,.67),'Body')
 def shell(t,a,p):return mix('2b3146','78566d',.25+.49*t+.12*sin(7*a))
 orb((0,.14,.77),(.76,1.16,.52),shell,'Body','scale',44,26)
 orb((0,-.72,.69),(.64,.63,.42),'50425d','Head','scale',36,24)
 # carapace armor plates, ridges and purple mineral crystals
 for i in range(6):
  y=-.52+i*.25;w=.63*(1-.055*i)
  orb((0,y,1.03), (w,.26,.23),lambda t,a,p:mix('3e3550','a37687',t),'Body','rock',30,16)
  for s in [-1,1]:
   p=V([s*w*.75,y,1.13]);q=p+V([s*.26,.13,.21]);ruff(p,q,.115,'Body','605575','c6a9b8','rock')
   if i%2==0:gem(p+V([0,.02,.08]),(.084,.07,.17),'a977e8','Body','gem')
  gem((0,y,1.28),(.125,.086,.14),'ca99eb','Body','gem')
 # multiple eyes and mask
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.22,-1.17,.82),(.17,.084,.13),'Head','f2d6e5')
  orb((s*.43,-1.11,.86),(.08,.053,.065),'b572d9','Head','gem')
  orb((s*.49,-1.00,.75),(.055,.045,.045),'b572d9','Head','gem',16,10)
  tube([(s*.04,-1.08,.99),(s*.24,-1.19,1.03),(s*.51,-.98,1.05)],[.08,.12,.04],'8b728a','Head','rock',18,16)
  ruff((s*.27,-1.12,.62),(s*.37,-1.56,.60),.10,'Head','53405b','c0a3b2','rock')
  # eight tripod-style articulated legs with armored upper and lower segments
  for i in range(4):
   y=-.52+i*.50;d=(i-1.5)*.24
   a=joint('Leg_'+side+str(i),(s*.57,y,.72),'Body');b=joint('Shin_'+side+str(i),(s*1.14,y+d,.91),a);f=joint('Tip_'+side+str(i),(s*1.55,y+d+.10,.35),b)
   limb([(s*.57,y,.72),(s*.91,y+d*.6,.86),(s*1.14,y+d,.91)],[.128,.115,.083],shell,a,b,'scale',18,14)
   orb((s*1.14,y+d,.91),(.128,.128,.145),'8a6e89',b,'rock',20,12)
   limb([(s*1.14,y+d,.91),(s*1.42,y+d+.06,.67),(s*1.55,y+d+.10,.35)],[.095,.084,.048],'58536d',b,f,'scale',16,14)
   tube([(s*1.55,y+d+.10,.35),(s*1.64,y+d+.14,.12),(s*1.71,y+d+.20,.025)],[.056,.039,.006],'887d91',f,'rock',14,13)
  # huge articulated pincer claws with moving upper/lower jaws
  a=joint('ClawArm_'+side,(s*.49,-.91,.73),'Body');b=joint('Claw_'+side,(s*1.03,-1.59,.78),a)
  limb([(s*.49,-.91,.73),(s*.91,-1.18,.79),(s*1.03,-1.59,.78)],[.19,.17,.13],shell,a,b,'scale',24,18)
  orb((s*1.13,-1.82,.78),(.32,.43,.25),'68516e',b,'rock',32,20)
  gem((s*1.16,-1.83,1.02),(.13,.16,.13),'cda6ec',b,'gem')
  for j in range(2):
   p=V([s*(.99+.30*j),-2.0,.76]);q=V([s*(.84+.60*j),-2.39,.76]);tip=V([s*1.15,-2.63,.76])
   k=joint('Pincer_'+side+str(j),p,b);tube([p,q,(q+tip)*.5,tip],[.16,.14,.075,.005],lambda t,a,p:mix('614866','aa8ba6',t),k,'rock',24,22)
   for f in range(3):p1=q+(tip-q)*(.2+.21*f);ruff(p1,p1+V([s*(.105 if j==0 else -.105),-.03,0]),.038,k,'7c647e','dbc6d5','rock')
 # scorpion's curved segmented heavy tail, luminous stinger
 pts=V([(0,.82,.87),(0,1.31,1.04),(0,1.72,1.48),(0,1.87,2.13),(0,1.58,2.72),(0,1.03,2.91),(0,.56,2.57)])
 for i,p in enumerate(pts):joint('Tail'+str(i),p,'Body' if i==0 else 'Tail'+str(i-1))
 for i in range(6):
  p,q=pts[i],pts[i+1];b='Tail'+str(i);k='Tail'+str(i+1);rr=.27-i*.025
  limb([p,(p+q)*.5,q],[rr*.68,rr,rr*.69],shell,b,k,'scale',26,18)
  orb(p,(rr*.80,rr*.80,rr*.80),'4c3b58',b,'rock',20,12)
  gem((p+q)*.50+V([0,0,rr]),(.10,.09,.16),'b694ec',b,'gem')
 p=pts[-1];tube([p,p+V([0,-.17,-.18]),p+V([0,-.15,-.54])],[.18,.115,.002],'c6a2cc','Tail6','rock',24,20)
 gem(p+V([0,-.08,-.11]),(.11,.12,.14),'e8b3ff','Tail6','gem')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.025*sin(u));r('Head',.045*sin(u),0,.06*sin(u));l('Root',0,0,.042*sin(2*u) if k=='Walk' else 0)
  for s,side in [(-1,'L'),(1,'R')]:
   for i in range(4):
    v=sin(u+i*pi+s*pi/2);amp=.26 if k=='Walk' else .035
    r('Leg_'+side+str(i),0,s*.11*max(0,v),s*amp*v);r('Shin_'+side+str(i),0,-s*.13*max(0,v));r('Tip_'+side+str(i),.07*v)
   r('ClawArm_'+side,.09*sin(u),0,s*.10*sin(u));r('Claw_'+side,.07*sin(u))
   for j in range(2):r('Pincer_'+side+str(j),0,0,s*(1 if j else -1)*(.33*h if k=='Claw_Snap' else .08*sin(u)))
   if k=='Claw_Snap':r('ClawArm_'+side,-.23*h,0,s*.24*h);r('Claw_'+side,.40*h)
   if k=='Stagger':r('ClawArm_'+side,.4*h,0,s*.27*h)
  for i in range(7):
   r('Tail'+str(i),(.25*h if k=='Sting' else .045*sin(u-i*.25)),0,.073*sin(u-i*.43))
  if k=='Sting':l('Root',0,-.24*h,.08*h);r('Body',.12*h)
  if k=='Threat':r('Body',-.20*h);r('Head',-.17*h)
  if k=='Stagger':r('Body',.13*h,0,.24*sin(u)*h)
 render_anim('VEL_B003_Scorvane',[('Idle_Guard',3.2),('Walk',1.65),('Claw_Snap',1.35),('Sting',1.75),('Threat',2.4),('Stagger',1.4)],anim)
def tree():
 start();rng=random.Random(2303);joint('Trunk',(0,0,1.15),'Root');joint('Crown',(0,0,3.8),'Trunk')
 # visibly knotted massive trunk carved by spiraling roots and branching canopy
 def barkcol(t,a,p):return mix('4b352d','997852',.37+.20*sin(a*7+t*11)+.16*sin(t*16+a*3))
 P=[(0,0,.05),(.04,.04,.48),(-.10,.04,1.23),(.09,.03,2.1),(.26,.06,2.91),(.11,.04,3.85)]
 tube(P,[(.88,.75),(.72,.60),(.52,.46),(.44,.40),(.37,.33),(.21,.18)],barkcol,lambda t:W('Root','Trunk',S(.08,.38,t)),'bark',48,45,twist=.26,repeat=3)
 for i in range(10):
  a=tau*i/10+.15*sin(i);p=V([.46*cos(a),.40*sin(a),.83+.28*sin(i)]);q=V([1.62*cos(a+.12),1.48*sin(a+.12),.10]);r=V([(1.89+.32*sin(i*3))*cos(a+.18),(1.72+.24*cos(i))*sin(a+.18),.035])
  tube([p,(p+q)*.52+V([0,0,.15]),q,r],[.27,.20,.095,.006],barkcol,'Root','bark',24,22,repeat=2)
  if i%2==0:
   p1=(p+q)*.56;tip=p1+V([.45*cos(a+.85),.45*sin(a+.85),-.01]);tip[2]=.04
   tube([p1,(p1+tip)*.5,tip],[.11,.073,.003],'6e5439','Root','wood',12,12)
 for i in range(11):
  a=tau*i/11;p=V([.63*cos(a),.52*sin(a),.21]);mid=V([.49*cos(a+.27),.43*sin(a+.27),1.43]);q=V([.36*cos(a+.38)+.1,.33*sin(a+.38),2.88])
  tube([p,mid,q],[.13,.085,.003],lambda t,a,p:mix('563c30','9e7950',t),'Trunk','wood',13,26,repeat=3)
 # hollow luminous heart within carved outline, ornate curling vines
 orb((0,-.55,1.63),(.24,.09,.43),'292d28','Trunk','ink',30,20)
 gem((0,-.65,1.62),(.14,.08,.28),'a3fdd0','Trunk')
 for s in [-1,1]:
  tube([(s*.10,-.53,1.08),(s*.31,-.62,1.48),(s*.27,-.55,1.82),(s*.09,-.45,2.16)],[.032,.073,.064,.012],'aa9361','Trunk','wood',14,22)
  vine([(s*.59,-.34,.40),(s*.41,-.49,.78),(s*.51,-.42,1.16),(s*.35,-.43,1.45),(s*.43,-.29,1.81)],'Root','397c52')
 # 7 primary limbs, subdivided into organic unequal canopy clusters
 leaf_palette=[('1d5149','7daa64'),('315d4a','bbcf78'),('28715c','90ca78'),('374e55','87b7a0'),('557640','cace77')]
 clusters=[]
 for i in range(7):
  a=tau*i/7+.25;z=2.57+(i%3)*.51;p=V([.12+.22*cos(a),.23*sin(a),z]);mid=p+V([.67*cos(a),.67*sin(a),.83]);tip=p+V([(1.48+.18*sin(i))*cos(a),(1.48+.18*sin(i))*sin(a),1.20+.22*sin(i)])
  b=joint('Branch'+str(i),p,'Crown' if z>3.4 else 'Trunk');tube([p,mid,tip],[.26,.17,.056],barkcol,b,'bark',24,24,repeat=2)
  for j in range(3):
   v=.46+.23*j;w=p*(1-v)+tip*v;ang=a+(j-1)*.84;tip2=w+V([.74*cos(ang),.74*sin(ang),.53+.22*sin(j+i)])
   k=joint('Sprig'+str(i)+'_'+str(j),w,b);tube([w,(w+tip2)*.5+V([0,0,.03]),tip2],[.077,.049,.004],barkcol,k,'wood',14,16)
   clusters.append((tip2,k,ang))
   # tapering hanging strands with pearl seeds and pointed leaves
   if (i+j)%3==0:
    v0=tip2+V([-.13*cos(a),-.13*sin(a),0]);v1=v0+V([.12*cos(a),.12*sin(a),-.55]);v2=v1+V([.08*sin(a),-.08*cos(a),-.42])
    vbone=joint('Vine'+str(i)+'_'+str(j),v0,k);tube([v0,v1,v2],[.023,.015,.003],'5b9959',vbone,'fabric',9,14)
    for m in range(5):
     v=v0+(v2-v0)*(m/5);q=v+V([.17*cos(a+m*1.6),.17*sin(a+m*1.6),-.13]);leaf(v,q,.066,(0,0,.02),(cos(a+m*1.6+pi/2),sin(a+m*1.6+pi/2),0),'2c7352','adca74',vbone,True,'fabric',9)
    gem(v2,(.055,.055,.105),'baf5a5',vbone)
 # crown central sprig
 tube([P[-2],P[-1],(.04,.12,4.87)],[.23,.14,.012],'8a714a','Crown','bark',20,18)
 clusters.append((V([.04,.12,4.87]),'Crown',.35))
 for idx,(center,b,a) in enumerate(clusters):
  # volumetric leaf rosettes with multiple leaves of varied shapes, not a flat billboard
  for j in range(16 if idx<21 else 25):
   ang=j*2.399+rng.uniform(-.26,.26);rad=rng.uniform(.06,.48);elev=rng.uniform(-.15,.42);p=center+V([rad*cos(ang),rad*sin(ang),elev]);d=rng.uniform(.30,.59);q=p+V([d*cos(ang),d*sin(ang),rng.uniform(-.12,.34)])
   c1,c2=leaf_palette[(idx+j//7)%len(leaf_palette)]
   leaf(p,q,rng.uniform(.13,.21),(0,0,rng.uniform(.028,.075)),(cos(ang+pi/2),sin(ang+pi/2),0),c1,c2,b,j%4==0,'fabric',7)
   if j%11==0:gem(p+V([0,0,.08]),(.032,.032,.066),'daefac',b,'amber')
 # low fern groups and wood mushrooms at roots
 for i in range(12):
  a=i*2.399;rad=.82+.48*rng.random();p=V([rad*cos(a),rad*sin(a),.09])
  for j in range(5):
   ang=a+j*.9;q=p+V([.28*cos(ang),.28*sin(ang),.31+.03*sin(j)])
   leaf(p,q,.075,(0,0,.026),(cos(ang+pi/2),sin(ang+pi/2),0),'315b3b','b4d57d','Root',True,'fabric',8)
 for x,y,z in [(-.82,-.46,.17),(-1.04,-.58,.12),(.63,-.58,.20),(.88,-.66,.08),(.81,.46,.12)]:
  h=.15+.11*rng.random();p=V([x,y,z]);q=p+V([.014,.012,h]);tube([p,(p+q)*.5,q],[.04,.035,.045],'c8ad85','Root','fur',12,10)
  orb(q+V([0,0,.04]),(.15,.16,.086),lambda t,a,p:mix('a66f4c','f4ba7f',t),'Root','scale',24,14)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;force=.095 if k=='Wind_Gust' else .032
  r('Trunk',.006*sin(u),0,.005*sin(u));r('Crown',.013*sin(u),.015*sin(u+.5))
  for i in range(7):
   r('Branch'+str(i),force*sin(u+i*.8),force*cos(u+i*.5),.03*sin(u+i))
   for j in range(3):
    r('Sprig'+str(i)+'_'+str(j),force*.9*sin(2*u+i+j),force*.6*cos(u+i+j),.04*sin(u+j))
    if (i+j)%3==0:r('Vine'+str(i)+'_'+str(j),force*2*sin(u+i+j),force*2*cos(u+i+j))
  if k=='Awakening':sc('Crown',1+.04*h,1+.04*h,1+.04*h);r('Crown',.03*h,0,.07*h)
 render_anim('VEL_E001_Ancient_Root_Tree_V2',[('Breeze',5),('Wind_Gust',3.3),('Awakening',4.2)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['fox','owl','turtle','scorpion','tree']:globals()[fn]()
