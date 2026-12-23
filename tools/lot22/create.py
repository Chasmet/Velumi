"""Eight additional original hostile creature designs for VELUMI."""
from pathlib import Path
import sys,importlib.util
spec=importlib.util.spec_from_file_location('hostilekit',Path(__file__).resolve().parents[1]/'lot21'/'create.py')
kit=importlib.util.module_from_spec(spec);sys.modules['hostilekit']=kit;spec.loader.exec_module(kit)
from hostilekit import * # available via module registration below in bootstrap
def eel():
 start();joint('Body',(0,-.31,.38),'Root');joint('Head',(0,-.62,.45),'Body');joint('Jaw',(0,-.77,.41),'Head')
 skin=gradient('324c48','8fb09c')
 orb((0,-.60,.45),(.22,.25,.20),skin,'Head','scale',40,27)
 # fleshy suction-disc mouth surrounded by inward-curved sensory teeth
 orb((0,-.83,.43),(.175,.09,.16),'665245','Head','fur',35,24);orb((0,-.901,.43),(.119,.037,.106),'221f24','Jaw','ink',30,20)
 for j in range(14):
  a=j*tau/14;p=(.139*cos(a),-.91,.43+.129*sin(a));q=(.096*cos(a),-.938,.43+.086*sin(a));horn(p,q,.023,'Jaw','8d6956','e6d9a1')
 eye_pair(.159,-.72,.57,.047,'Head','a2cb77')
 seg=[];pts=[];rds=[]
 for j in range(8):
  y=-.38+j*.235;z=.39+.05*sin(j*.65);p=(.07*sin(j*.84),y,z);seg.append(joint('Ring'+str(j),p,'Body' if j==0 else seg[-1]));pts.append(p);rr=.235-.018*j;rds.append((rr,rr*.8))
  plate((p[0],y,z),(rr*1.03,.15,rr*.8),skin,seg[-1],'scale')
  for s in [-1,1]:
   p2=(p[0]+s*rr*.75,y,z-.045);q=(p[0]+s*(rr+.14),y+.08,z-.07)
   tapered(p2,q,.068,(0,.02,-.025),seg[-1],'415a44','87a295','wing',(0,0,1),12,16)
   gem((p[0]+s*rr*.88,y,z+.055),(.024,.045,.032),'a0ce9b',seg[-1],'gem')
 # elongated tapered tail fins
 tapered(pts[-1],(.04,1.65,.45),.12,(0,.04,.07),seg[-1],'426f67','a1c6b1','wing',(0,0,1),18,20)
 run_pose('VEL_X009_Sangbrume',clips('Crawl','Bite'),'many',segments=seg,jaw='Jaw',height=.65)
def serpent():
 start();joint('Body',(0,-.30,.53),'Root');joint('Head',(0,-.54,.82),'Body');joint('Jaw',(0,-.70,.73),'Head')
 skin=gradient('51413b','c69758')
 orb((0,-.52,.80),(.235,.31,.19),skin,'Head','scale',38,27);orb((0,-.77,.73),(.18,.20,.10),'82684a','Jaw','scale',28,18)
 eye_pair(.17,-.745,.86,.072,'Head','ffe096');teeth(0,-.91,.735,.23,5,'Head',-1,.073)
 seg=[];pts=[(0,-.46,.75),(.01,-.30,.52),(0,-.12,.24),(.08,.14,.17),(.35,.38,.16),(.60,.54,.15),(.55,.82,.16),(.20,1.02,.16),(-.12,.96,.15),(-.37,.74,.15),(-.37,.52,.15),(-.49,.33,.13)]
 for j,p in enumerate(pts[1:]):seg.append(joint('Coil_'+str(j),p,'Body' if j==0 else seg[-1]))
 def weight(t):
  f=t*(len(seg)-1);i=min(len(seg)-2,int(f));return W(seg[i],seg[i+1],f-i)
 tube(pts,[.12,.18,.18,.19,.175,.17,.155,.145,.12,.099,.063,.008],skin,weight,'scale',29,80,repeat=4)
 for j in range(2,len(pts)-1):
  p=V(pts[j]);b=seg[j-1];horn(p+V([0,0,.12]),p+V([0,.045,.31-.012*j]),.057,b,'735339','d4c184')
 for s in [-1,1]:
  for j in range(4):tapered((s*.14,-.38,.83),(s*(.37+.03*j),-.29+.06*j,.92-.06*j),.045,(0,.015,0),'Head','a67c49','e4c27a','scale',(0,0,1),12,13)
 run_pose('VEL_X010_Epivyr',clips('Crawl','Venom_Strike'),'many',segments=seg,jaw='Jaw',height=.9)
def crab():
 start();joint('Body',(0,0,.56),'Root');joint('Head',(0,-.23,.56),'Body');skin=gradient('734e4e','d39680')
 plate((0,.03,.58),(.46,.35,.29),skin,'Body','scale');plate((0,.08,.72),(.43,.33,.17),gradient('8e564a','dda584'),'Body','horn')
 legs=[];arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.18,-.34,.73),(.065,.045,.074),'Head','c3efad')
  tube([(s*.11,-.20,.61),(s*.18,-.32,.68),(s*.18,-.36,.73)],[.046,.04,.031],skin,'Head','scale',12,16)
  for j in range(4):
   y=-.16+j*.16;legs.append(articulated('Leg'+str(j),side,[(s*.35,y,.45),(s*.59,y+.03,.58),(s*.75,y+.09,.15),(s*.86,y+.035,.035)],[.091,.066,.044,.026],'Body',skin,'scale',False))
  p=(s*.35,-.18,.54);q=(s*.65,-.42,.58);r=(s*.79,-.67,.65);h=(s*.80,-.78,.65)
  A,B,C=articulated('Claw',side,[p,q,r,h],[.16,.13,.12,.085],'Body',skin,'scale',False);arms.append((A,B,C))
  orb((s*.79,-.73,.65),(.20,.23,.17),skin,C,'horn',34,25)
  horn((s*.91,-.80,.72),(s*.74,-1.09,.73),.10,C,'b6776a','f1c8b3','horn',(s*.15,-.1,.07));horn((s*.67,-.82,.60),(s*.78,-1.05,.60),.083,C,'ab6b63','e4b7a3','horn',(-s*.10,-.04,-.04))
  for j in range(7):
   p=(s*(.12+.043*j),.10+.17*sin(j),.82-.022*j);q=(p[0]+s*.08,p[1]+.03,p[2]+.16+.04*sin(j));horn(p,q,.06,'Body','b7695a','f3bca1','horn')
 for j in range(9):gem((.32*sin(j),.26*cos(j),.84-.04*sin(j)**2),(.045,.054,.045),'e5a984','Body','amber')
 run_pose('VEL_X011_Coralcroc',clips('Scuttle','Claw_Sweep'),'spider',legs,arms,height=.8)
def lizard():
 start();joint('Body',(0,.10,.46),'Root');joint('Head',(0,-.46,.54),'Body');joint('Jaw',(0,-.63,.43),'Head');skin=gradient('312b29','8e6e5c')
 tube([(0,-.34,.46),(0,-.06,.48),(0,.31,.43),(0,.55,.39)],[(.22,.19),(.30,.22),(.26,.19),(.135,.12)],skin,'Body','scale',38,35)
 tube([(0,-.34,.53),(0,-.49,.59),(0,-.70,.55),(0,-.88,.47)],[(.19,.18),(.22,.16),(.15,.11),(.10,.055)],skin,'Head','scale',29,27)
 orb((0,-.66,.43),(.145,.21,.066),'574037','Jaw','scale',25,20)
 eye_pair(.167,-.65,.61,.067,'Head','efb55b');teeth(0,-.83,.45,.18,4,'Head',-1,.045)
 legs=[]
 for s,side in [(-1,'L'),(1,'R')]:
  for j in [0,1]:
   y=-.28+j*.69;legs.append(articulated('Leg'+str(j),side,[(s*.19,y,.39),(s*.38,y+.07,.29),(s*.42,y-.14,.13),(s*.51,y-.19,.06)],[.14,.095,.073,.065],'Body',skin,'scale'))
  for j in range(5):gem((s*.24,.43-j*.17,.46+.10*sin(j)),(.058,.046,.039),'d88d57','Body','red')
 seg=[];pts=[(0,.52,.4),(.02,.77,.38),(.10,1.01,.36),(.23,1.26,.41),(.31,1.54,.57)]
 for j,p in enumerate(pts):seg.append(joint('Tail'+str(j),p,'Body' if j==0 else seg[-1]))
 tube(pts,[.14,.11,.08,.048,.002],skin,lambda t:W(seg[min(3,int(t*4))],seg[min(4,int(t*4)+1)],(t*4)%1),'scale',22,42)
 for j in range(14):
  y=-.24+j*.10;p=(0,y,.69-max(0,y-.25)*.35);q=(.02,y+.07,p[2]+.20-.009*j);horn(p,q,.07,'Body' if y<.55 else seg[min(4,int((y-.55)*4))],'6b3930','f6b475','rock')
 run_pose('VEL_X012_Cendregueule',clips('Run','Bite'),'wolf',legs,segments=seg,jaw='Jaw',height=.75)
def bat():
 start();joint('Body',(0,.01,.58),'Root');joint('Head',(0,-.17,.86),'Body');joint('Jaw',(0,-.28,.75),'Head')
 skin=gradient('352d40','79718a');orb((0,.015,.59),(.20,.25,.29),skin,'Body','fur',34,27);orb((0,-.17,.88),(.24,.22,.21),skin,'Head','fur',34,24)
 eye_pair(.12,-.36,.90,.082,'Head','d699ea');orb((0,-.39,.76),(.12,.06,.062),'3b273a','Jaw','ink',26,18);teeth(0,-.426,.79,.19,4,'Head',-1,.065)
 wings=[];legs=[]
 for s,side in [(-1,'L'),(1,'R')]:
  tapered((s*.13,-.09,.99),(s*.26,-.01,1.43),.12,(0,.05,.01),'Head','4b3b58','9e859c','fur',(0,1,0),17,20)
  p=V([s*.14,0,.74]);q=V([s*.43,.01,.90]);tip=V([s*.93,.04,1.0]);A=joint('Wing_'+side,p,'Body');B=joint('WingMid_'+side,q,A);C=joint('WingTip_'+side,tip,B);wings.append((A,B,C))
  tube([p,q,tip],[.064,.047,.021],skin,lambda t:W(A,B,S(.15,.62,t)),'fur',18,24)
  anchors=[tip,V([s*.82,.30,.68]),V([s*.62,.44,.49]),V([s*.36,.40,.39]),V([s*.16,.18,.41])]
  for j in range(len(anchors)-1):
   a,b=anchors[j:j+2]
   def fn(u,t):
    edge=a*(1-u)+b*u;edge+=V([0,-.075*sin(pi*u),.05*sin(pi*u)]);pos=q*(1-t)+edge*t+V([0,0,-.035*sin(pi*t)]);return pos,mix('49314a','ae7780',.10+.65*t),(u,t),W(B,C,S(.1,.8,t)) if j<2 else W(A,B,S(.15,.72,t))
   gs['wing'].grid(19,16,fn);line([q,(q+a)*.5,a],.015,'826676',B,'fur',8,14)
  legs.append(articulated('Leg',side,[(s*.10,.04,.43),(s*.16,.09,.29),(s*.20,.09,.16),(s*.24,-.02,.085)],[.059,.044,.03,.028],'Body',skin,'fur'))
 run_pose('VEL_X013_Nuitail',clips('Fly','Dive'),'insect',legs,wings=wings,jaw='Jaw',height=.9)
def vulture():
 start();joint('Body',(0,.07,.80),'Root');joint('Neck',(0,-.12,1.03),'Body');joint('Head',(0,-.27,1.30),'Neck');joint('Jaw',(0,-.41,1.23),'Head')
 skin=gradient('4b403c','b5a28a');orb((0,.075,.81),(.31,.36,.35),skin,'Body','plume',40,27);tube([(0,-.08,1.01),(0,-.16,1.18),(0,-.26,1.29)],[.17,.115,.11],gradient('74604d','cfad88'),'Neck','fur',24,23)
 orb((0,-.29,1.33),(.16,.19,.17),'b6a48b','Head','fur',28,22);eye_pair(.117,-.445,1.37,.057,'Head','ca813f')
 horn((0,-.43,1.30),(0,-.66,1.15),.107,'Head','967542','d0b188','horn',(0,-.055,.03))
 wings=[];legs=[]
 for s,side in [(-1,'L'),(1,'R')]:
  for j in range(7):tapered((s*(.08+j*.025),-.08,1.03),(s*(.22+j*.039),.10,1.16-.02*j),.049,(0,.04,.02),'Neck','c9b9a2','7f6d5f','plume',(1,0,0),11,15)
  p=(s*.23,.02,1.01);q=(s*.66,.04,.93);t=(s*1.12,.12,.79)
  A=joint('Wing_'+side,p,'Body');B=joint('WingMid_'+side,q,A);C=joint('WingTip_'+side,t,B);wings.append((A,B,C))
  tapered(p,t,.25,(0,.07,.04),lambda v:W(A,B,S(.10,.65,v)), '55483d','a28d7b','plume',(0,1,0),25,25)
  for j in range(11):
   x=s*(.39+j*.075);p0=(x,.04+.01*j,.97-.017*j);q0=(s*(.58+j*.09),.50+.022*j,.67-.010*j)
   tapered(p0,q0,.081,(0,.03,.03),A if j<3 else B if j<8 else C,'50433b','bcab91','plume',(1,0,0),15,20)
  legs.append(articulated('Leg',side,[(s*.17,.02,.57),(s*.18,.01,.34),(s*.19,-.09,.12),(s*.21,-.19,.07)],[.086,.066,.048,.044],'Body','a58456','horn'))
 for j in range(9):tapered(((j-4)*.042,.32,.72),((j-4)*.091,.85,.48),.075,(0,.04,.01),'Body','53443a','a08c75','plume',(1,0,0),14,18)
 run_pose('VEL_X014_Charognor',clips('Fly','Dive'),'insect',legs,wings=wings,segments=['Neck'],jaw='Jaw',height=1.3)
def golem():
 start();joint('Body',(0,0,.92),'Root');joint('Head',(0,-.07,1.57),'Body')
 skin=gradient('695443','a88c72')
 # irregular earthen column with carved face and slab shoulders
 plate((0,.03,1.04),(.43,.33,.54),skin,'Body','rock');plate((0,-.05,1.64),(.33,.31,.32),gradient('715c4c','bca78b'),'Head','rock')
 orb((0,-.34,1.61),(.25,.055,.18),'322c29','Head','rock',25,20);eye_pair(.11,-.388,1.67,.065,'Head','b5e3a9')
 for j in range(5):line([(-.22,-.28,1.37-j*.13),(0,-.34,1.34-j*.13),(.23,-.27,1.39-j*.13)],.024,'4c3a31','Body','rock',8,15)
 gem((0,-.38,1.07),(.14,.08,.18),'7acdb3','Body','gem')
 legs=[];arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  A,B,C=articulated('Arm',side,[(s*.37,0,1.32),(s*.63,-.04,.91),(s*.73,-.17,.48),(s*.74,-.20,.34)],[.25,.20,.16,.13],'Body',skin,'rock',False);arms.append((A,B,C))
  plate((s*.46,0,1.35),(.29,.27,.25),skin,A,'rock');plate((s*.72,-.16,.51),(.24,.21,.26),skin,C,'rock')
  for j in range(3):gem((s*(.62+.04*j),-.31,.46+j*.09),(.045,.036,.048),'7dcdb9',C,'gem')
  legs.append(articulated('Leg',side,[(s*.26,.02,.58),(s*.31,.07,.33),(s*.33,-.03,.14),(s*.34,-.16,.075)],[.22,.18,.14,.12],'Body',skin,'rock',False))
  plate((s*.34,-.15,.095),(.21,.23,.105),skin,legs[-1][-1],'rock')
  for j in range(5):
   p=(s*.35,-.027,1.01+.10*j);q=(s*.55,.08,1.12+.10*j);tapered(p,q,.047,(0,.03,0),'Body','516c45','8aab68','moss',(1,0,0),11,14)
 for j in range(7):gem((.29*sin(j),.31,1.32-.09*j),(.062,.065,.09),'8eb7a2','Body','gem')
 run_pose('VEL_X015_Argilok',clips('Walk','Claw_Sweep'),'biped',legs,arms,height=1.7)
def knight():
 start();joint('Body',(0,.02,.96),'Root');joint('Head',(0,-.065,1.64),'Body')
 skin=gradient('3e3a28','987b4e')
 tube([(0,.01,.59),(0,.03,.83),(0,.00,1.19),(0,-.02,1.41)],[(.25,.18),(.28,.2),(.39,.21),(.22,.18)],skin,'Body','bark',33,28)
 # visor mask, distinct bark shield and spear-like forearm
 orb((0,-.05,1.60),(.25,.24,.31),skin,'Head','bark',36,27);plate((0,-.22,1.60),(.24,.09,.23),'756242','Head','wood')
 line([(-.18,-.307,1.65),(0,-.34,1.62),(.18,-.307,1.65)],.026,'1f241d','Head','ink',9,20)
 for s in [-1,1]:gem((s*.085,-.332,1.64),(.047,.024,.044),'a6d279','Head','gem')
 horn((0,-.01,1.79),(0,-.13,2.12),.12,'Head','6d5a39','d1b27b','bark')
 legs=[];arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  A,B,C=articulated('Arm',side,[(s*.31,0,1.35),(s*.52,-.04,1.03),(s*.58,-.16,.70),(s*.59,-.20,.55)],[.13,.11,.09,.071],'Body',skin,'bark',False);arms.append((A,B,C))
  plate((s*.37,.02,1.38),(.23,.19,.18),gradient('655739','c2a678'),A,'wood')
  legs.append(articulated('Leg',side,[(s*.19,0,.67),(s*.24,.02,.36),(s*.23,-.02,.14),(s*.25,-.16,.065)],[.14,.11,.086,.075],'Body',skin,'bark'))
  for j in range(4):plate((s*.21,-.18,.76+.14*j),(.15,.055,.093),skin,'Body','wood')
  if side=='L':
   plate((s*.69,-.20,.83),(.25,.09,.38),gradient('544b2b','ac9762'),C,'bark')
   gem((s*.69,-.29,.83),(.084,.035,.15),'b3db7d',C,'gem')
   for j in range(6):
    p=(s*.69+.22*sin(j*tau/6),-.21,.83+.32*cos(j*tau/6));horn(p,(p[0]*1.05,-.28,p[2]+.05),.047,C,'615b3a','d5b474','wood')
  else:
   horn((s*.59,-.20,.66),(s*.69,-.72,.27),.117,C,'695235','d4b77a','wood',(s*.04,-.06,.08))
   gem((s*.60,-.33,.68),(.07,.04,.08),'a7d290',C,'gem')
 for j in range(6):
  p=(.28*sin(j),.19,.81+.12*j);horn(p,(p[0]*1.4,.40,p[2]+.25),.055,'Body','645d39','c0ad78','bark')
 run_pose('VEL_X016_Ecorlame',clips('Walk','Claw_Sweep'),'biped',legs,arms,height=1.8)
if __name__=='__main__':
 for k in sys.argv[1:] or ['eel','serpent','crab','lizard','bat','vulture','golem','knight']:globals()[k]()
