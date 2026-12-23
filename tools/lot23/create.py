"""Eight additional original hostile creature designs for VELUMI."""
from pathlib import Path
import sys,importlib.util
spec=importlib.util.spec_from_file_location('hostilekit',Path(__file__).resolve().parents[1]/'lot21'/'create.py')
kit=importlib.util.module_from_spec(spec);sys.modules['hostilekit']=kit;spec.loader.exec_module(kit)
from hostilekit import * # available via module registration below in bootstrap
def spirit():
 start();joint('Body',(0,0,.81),'Root');joint('Head',(0,-.08,1.30),'Body');skin=gradient('303747','777b91')
 # wisp silhouette: ribbon cloak, floating face mask, tendrils
 def cloak(u,t):
  a=u*tau;rr=.19+.26*sin(pi*t)**.7;z=1.28-1.10*t+.17*sin(a*5)*t*t
  return (rr*cos(a),rr*.72*sin(a),z),mix('333245','838398',.13+.55*(1-t)+.18*sin(a*9)**2),(u,t),'Body'
 gs['plume'].grid(48,38,cloak,False,True)
 orb((0,-.09,1.29),(.27,.20,.27),'35384d','Head','fur',37,27)
 plate((0,-.24,1.27),(.22,.08,.23),gradient('a6a4b7','dbd4cc'),'Head','rock')
 for s in [-1,1]:
  orb((s*.092,-.325,1.33),(.052,.026,.057),'594c81','Head','violet',20,17);horn((s*.17,-.08,1.43),(s*.36,.03,1.75),.073,'Head','535066','c1afca','rock')
 line([(-.10,-.31,1.19),(0,-.335,1.15),(.10,-.31,1.19)],.017,'47364f','Head','ink',8,18)
 arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  A=joint('Wisp_'+side,(s*.25,.02,1.04),'Body');B=joint('WispMid_'+side,(s*.48,-.01,.81),A);T=joint('WispTip_'+side,(s*.62,-.13,.53),B);arms.append((A,B,T))
  tube([(s*.24,.02,1.04),(s*.46,-.01,.83),(s*.62,-.13,.53),(s*.72,-.16,.33)],[.12,.10,.065,.002],skin,lambda t:W(A,B,S(.15,.55,t)) if t<.58 else W(B,T,S(.58,.98,t)),'plume',20,27)
  for j in range(5):tapered((s*.33,.03,1.01-j*.08),(s*(.65+.06*j),.07,.83-j*.1),.065,(0,.02,-.05),B,'6d6588','b7abc3','plume',(0,1,0),14,17)
 seg=[]
 for j in range(7):
  a=j*tau/7;p=(.31*cos(a),.25*sin(a),.61);q=(.49*cos(a),.38*sin(a),.13+.15*sin(j));b=joint('Ribbon'+str(j),p,'Body');seg.append(b);tapered(p,q,.093,(.09*cos(a),.09*sin(a),-.08),b,'575067','a7a5bc','plume',(1,0,.1),15,21)
 gem((0,-.27,.91),(.11,.055,.17),'a18ce3','Body','violet')
 run_pose('VEL_X017_Brumombre',clips('Hover','Crystal_Burst'),'spirit',arms=arms,segments=seg,height=1.35)
def plant():
 start();joint('Body',(0,0,.29),'Root');joint('Stalk',(0,0,.46),'Body');joint('Head',(0,-.015,1.13),'Stalk');joint('Jaw',(0,-.05,1.08),'Head')
 skin=gradient('244638','88a64e')
 tube([(0,0,.10),(0,.03,.35),(.02,.05,.69),(0,-.04,1.04)],[.33,.23,.13,.18],skin,lambda t:W('Body','Stalk',S(.15,.8,t)),'bark',28,32)
 # clamshell pitcher head with a separate articulated lower trap jaw
 def trap(b,sign):
  def f(u,t):
   a=tau*u;x=.37*sin(pi*t)**.60*cos(a);y=-.12-.43*t+.11*sin(a)*sin(pi*t);z=1.11+sign*(.09+.26*sin(pi*t))+.04*cos(a*3)
   return (x,y,z),mix('683c4a','c96e59',.15+.7*t+.10*sin(a*9)),(u,t),b
  gs['fabric'].grid(42,27,f,sign<0,True)
  for j in range(13):
   a=pi*j/12;x=.34*cos(a);y=-.13-.36*sin(a);z=1.11+sign*.09
   horn((x,y,z),(x*.95,y-.02,z-sign*.115),.036,b,'9c9b5b','e9d9a1')
 trap('Head',1);trap('Jaw',-1)
 eye_pair(.21,-.205,1.37,.063,'Head','a3d869')
 arms=[];seg=[]
 for j in range(5):
  a=tau*j/5;d=V([cos(a),sin(a),0]);p=d*.19+V([0,0,.23]);q=d*.50+V([0,0,.14]);r=d*.72+V([0,0,.16]);t=d*.85+V([0,0,.21]);A=joint('RootArm'+str(j),p,'Body');B=joint('RootMid'+str(j),q,A);C=joint('RootTip'+str(j),r,B)
  tube([p,q,r,t],[.10,.08,.046,.001],skin,lambda u:W(A,B,S(.16,.55,u)) if u<.6 else W(B,C,S(.6,.95,u)),'bark',18,24);arms.append((A,B,C))
  leaf(p+V([0,0,.1]),r+V([0,0,.18]),.16,(0,0,.10),(1,0,0),'345b39','adbb5d',A,True,'fabric',16)
 for j in range(7):
  a=tau*j/7;p=(.11*cos(a),.11*sin(a),.59+j*.065);q=(.32*cos(a),.32*sin(a),.70+j*.065);leaf(p,q,.09,(0,0,.08),(1,0,0),'365f40','a9b45f','Stalk',True,'fabric',14)
 run_pose('VEL_X018_Denteliane',clips('Crawl','Bite'),'fungus',arms=arms,segments=['Stalk'],jaw='Jaw',height=1.4)
def worm():
 start();joint('Body',(0,.04,.30),'Root');joint('Head',(0,-.22,.58),'Body');joint('Jaw',(0,-.38,.56),'Head');skin=gradient('81503a','c5a06e')
 # thick radial armored segmented burrower, raised mouth
 seg=[];pts=[(0,-.38,.62),(0,-.22,.48),(0,.02,.29),(0,.27,.25),(.03,.52,.24),(.08,.75,.22),(.15,.96,.20),(.20,1.16,.17),(.21,1.33,.13)]
 for j,p in enumerate(pts[1:]):seg.append(joint('Ring'+str(j),p,'Body' if j==0 else seg[-1]))
 for i,p in enumerate(pts[1:]):
  rr=.32-.024*i;plate(p,(rr,.18,rr*.83),skin,seg[i],'scale')
  for j in range(9):
   a=tau*j/9;pos=V(p)+V([rr*.85*cos(a),.04,rr*.70*sin(a)]);end=pos+V([.09*cos(a),.16,.08*sin(a)]);horn(pos,end,.045,seg[i],'836042','d3b479','horn')
 orb((0,-.34,.62),(.31,.28,.28),skin,'Head','scale',37,27)
 orb((0,-.58,.62),(.25,.095,.23),'65443b','Head','horn',31,23);orb((0,-.65,.62),(.18,.044,.16),'211b20','Jaw','ink',27,18)
 for j in range(16):
  a=j*tau/16;horn((.213*cos(a),-.64,.62+.19*sin(a)),(.132*cos(a),-.71,.62+.12*sin(a)),.038,'Jaw','b29b6b','e8d8a2')
 for s in [-1,1]:
  eye((s*.23,-.52,.72),(.051,.035,.057),'Head','e3ad4f')
  horn((s*.23,-.37,.75),(s*.40,-.44,.95),.08,'Head','7d5439','e1b779')
 run_pose('VEL_X019_Dunefor',clips('Crawl','Bite'),'many',segments=seg,jaw='Jaw',height=.9)
def scorpion():
 start();joint('Body',(0,.06,.42),'Root');joint('Head',(0,-.27,.46),'Body');skin=gradient('43322e','9c735a')
 plate((0,.06,.44),(.31,.45,.22),skin,'Body','scale');plate((0,-.28,.45),(.28,.26,.18),skin,'Head','horn')
 eye_pair(.12,-.49,.54,.057,'Head','e99b58')
 legs=[];arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  for j in range(4):
   y=-.19+j*.17;legs.append(articulated('Leg'+str(j),side,[(s*.22,y,.39),(s*.44,y+.05,.52),(s*.59,y+.10,.14),(s*.67,y+.03,.027)],[.062,.054,.037,.023],'Body',skin,'scale',False))
  p=(s*.22,-.22,.42);q=(s*.44,-.45,.42);r=(s*.56,-.63,.43);t=(s*.59,-.76,.42)
  A,B,C=articulated('Pincer',side,[p,q,r,t],[.095,.09,.08,.06],'Body',skin,'scale',False);arms.append((A,B,C))
  orb((s*.60,-.69,.43),(.16,.17,.13),skin,C,'horn',29,22)
  horn((s*.72,-.72,.47),(s*.59,-.97,.48),.078,C,'79513f','d6ac80','horn',(s*.09,-.05,.03));horn((s*.49,-.74,.39),(s*.61,-.94,.39),.063,C,'73503e','c6a381','horn',(-s*.045,-.06,0))
  for j in range(5):gem((s*.22,.28-j*.118,.57),(.037,.045,.024),'e4ac6c','Body','amber')
 seg=[];pts=[(0,.39,.45),(0,.59,.56),(0,.77,.78),(0,.79,1.03),(0,.61,1.22),(0,.35,1.25),(0,.14,1.12)]
 for i,p in enumerate(pts):seg.append(joint('Tail'+str(i),p,'Body' if i==0 else seg[-1]))
 for i in range(len(pts)-1):
  rr=.13-.011*i;limb(pts[i:i+2], [rr,rr*.82],skin,seg[i],seg[i+1],'scale',18,15)
 for s in [-1,1]:
  horn((s*.055,.19,1.14),(s*.13,-.04,.92),.073,seg[-1],'8c624e','d3a887','horn',(s*.06,-.05,.04))
  gem((s*.07,.10,1.10),(.045,.054,.047),'f7a75a',seg[-1],'amber')
 run_pose('VEL_X020_Bifidard',clips('Scuttle','Sting'),'spider',legs,arms,segments=seg,height=1.25)
def frost():
 start();joint('Body',(0,.02,.91),'Root');joint('Head',(0,-.12,1.49),'Body');skin=gradient('758e95','d6e5e3')
 orb((0,.015,1.05),(.39,.30,.48),skin,'Body','fur',42,30);orb((0,-.12,1.52),(.32,.29,.29),skin,'Head','fur',36,27)
 plate((0,-.29,1.43),(.25,.10,.16),'668591','Head','rock');eye_pair(.14,-.38,1.58,.076,'Head','c6f7ff')
 legs=[];arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  A,B,C=articulated('Arm',side,[(s*.34,.02,1.25),(s*.58,.06,.89),(s*.64,-.13,.60),(s*.69,-.21,.46)],[.19,.15,.13,.11],'Body',skin,'fur',False);arms.append((A,B,C))
  plate((s*.67,-.16,.51),(.19,.18,.19),'b1d3df',C,'rock')
  legs.append(articulated('Leg',side,[(s*.23,.02,.64),(s*.31,.08,.39),(s*.31,-.02,.16),(s*.34,-.16,.08)],[.17,.145,.12,.10],'Body',skin,'fur'))
  for j in range(5):
   p=(s*(.21+.05*j),.01,1.39-.16*j);q=(p[0]+s*.30,.055,p[2]+.32-.024*j);horn(p,q,.075,A if j<3 else B,'80a5bf','e4f7ff','rock')
  for j in range(3):gem((s*(.19+.04*j),.01,1.67+.065*j),(.08,.08,.21),'9bc5e4','Head','cyan')
  for j in range(5):tapered((s*.26,.08,1.30-j*.12),(s*.47,.11,1.16-j*.13),.082,(0,.04,-.03),'Body','a0b7bc','e2e8e4','fur',(0,1,0),14,18)
 for j in range(5):gem((.17*sin(j),.25,1.36-.16*j),(.115,.087,.20),'a6cde2','Body','cyan')
 run_pose('VEL_X021_Givregriffe',clips('Walk','Claw_Sweep'),'biped',legs,arms,height=1.7)
def fish():
 start();joint('Body',(0,.04,.65),'Root');joint('Head',(0,-.36,.68),'Body');joint('Jaw',(0,-.56,.54),'Head');skin=gradient('292e43','687f8c')
 tube([(0,-.34,.67),(0,-.05,.65),(0,.31,.60),(0,.56,.58)],[(.24,.26),(.30,.29),(.19,.19),(.072,.083)],skin,'Body','scale',37,32)
 orb((0,-.38,.67),(.31,.34,.30),skin,'Head','scale',40,27);orb((0,-.60,.55),(.24,.23,.12),'39404f','Jaw','scale',28,21)
 orb((0,-.682,.63),(.22,.05,.13),'1d1b25','Head','ink',31,22)
 teeth(0,-.727,.74,.34,9,'Head',-1,.095);teeth(0,-.737,.54,.34,8,'Jaw',1,.10);eye_pair(.229,-.55,.80,.069,'Head','a6e2d9')
 a=joint('Lure',(0,-.22,.90),'Head');tube([(0,-.22,.90),(0,-.25,1.13),(.035,-.44,1.29),(.05,-.65,1.22)],[.035,.030,.023,.014],'657c85',a,'scale',15,22);orb((.05,-.65,1.24),(.075,.067,.072),'9deed6',a,'gem',24,18)
 seg=[];pts=[(0,.50,.58),(0,.71,.58),(0,.94,.61),(0,1.17,.65)]
 for j,p in enumerate(pts):seg.append(joint('Tail'+str(j),p,'Body' if j==0 else seg[-1]))
 tube(pts,[.082,.071,.047,.01],skin,lambda t:W(seg[min(2,int(t*3))],seg[min(3,int(t*3)+1)],(t*3)%1),'scale',23,30)
 tapered((0,.89,.62),(0,1.34,.99),.12,(0,.03,.09),seg[-1],'45596a','a7b5b4','wing',(0,0,1),20,22);tapered((0,.90,.61),(0,1.35,.27),.12,(0,.03,-.08),seg[-1],'45596a','a7b5b4','wing',(0,0,1),20,22)
 wings=[]
 for s,side in [(-1,'L'),(1,'R')]:
  p=(s*.23,-.08,.54);q=(s*.45,.09,.45);t=(s*.63,.36,.33);A=joint('Fin_'+side,p,'Body');B=joint('FinMid_'+side,q,A);C=joint('FinTip_'+side,t,B);wings.append((A,B,C))
  tapered(p,t,.16,(0,.09,.03),lambda t:W(A,B,S(.2,.8,t)),'4e7180','9bccc9','wing',(0,1,0),20,23)
  for j in range(5):gem((s*(.27-.025*j),.36-j*.15,.64),(.031,.043,.039),'85dbe0','Body','cyan')
 for j in range(8):horn((0,-.16+j*.10,.87-.012*j),(0,-.095+j*.10,1.04-.020*j),.047,'Body','465c6a','abb4c1','scale')
 run_pose('VEL_X022_Abyscroc',clips('Swim','Bite'),'insect',wings=wings,segments=seg+['Lure'],jaw='Jaw',height=.7)
def wind():
 start();joint('Body',(0,0,.85),'Root');joint('Head',(0,-.03,1.18),'Body')
 # hovering cyclonic spindle: curved, asymmetric rings, feather fans and stone mask
 tube([(0,0,.30),(0,0,.56),(0,.02,.84),(0,-.02,1.17)],[.015,.21,.32,.13],gradient('607c89','cbe1df'),'Body','plume',34,35)
 plate((0,-.04,1.20),(.20,.17,.24),gradient('b9d1c9','e7e9d5'),'Head','rock')
 gem((0,-.21,1.22),(.12,.06,.095),'a9e3cb','Head','gem')
 seg=[]
 for j in range(5):
  a=tau*j/5;p=(.23*cos(a),.23*sin(a),.79+.085*j);b=joint('Swirl'+str(j),p,'Body');seg.append(b)
  P=[];R=[]
  for k in range(6):
   u=k/5;aa=a+u*1.72;rr=.27+.28*sin(pi*u);P.append((rr*cos(aa),rr*sin(aa),.68+.12*j+.27*u));R.append(.072*sin(pi*u)**.60+.004)
  tube(P,R,gradient('b7d0cd','e0ede2'),b,'plume',21,31)
  for k in range(3):
   aa=a+.3*k;pp=(.35*cos(aa),.35*sin(aa),.67+.12*j+.08*k);qq=(.65*cos(aa+.3),.65*sin(aa+.3),pp[2]+.13)
   tapered(pp,qq,.07,(0,0,.03),b,'779f9d','dbe3cc','plume',(0,0,1),13,18)
 for s in [-1,1]:horn((s*.12,-.01,1.31),(s*.27,.02,1.62),.068,'Head','7fa7a9','e3e5d6','rock')
 run_pose('VEL_X023_Zephyron',clips('Hover','Crystal_Burst'),'spirit',segments=seg,height=1.4)
def dragon():
 start();joint('Body',(0,.12,.57),'Root');joint('Head',(0,-.40,.73),'Body');joint('Jaw',(0,-.62,.61),'Head');skin=gradient('41504b','a2a577')
 orb((0,.12,.59),(.27,.40,.26),skin,'Body','scale',39,28);tube([(0,-.26,.62),(0,-.42,.78),(0,-.62,.75),(0,-.77,.66)],[(.20,.20),(.22,.22),(.17,.14),(.115,.076)],skin,'Head','scale',30,29);orb((0,-.63,.60),(.14,.20,.075),'65725a','Jaw','scale',24,18)
 eye_pair(.17,-.64,.82,.071,'Head','e1b852');teeth(0,-.76,.66,.22,6,'Head',-1,.058)
 legs=[];wings=[]
 for s,side in [(-1,'L'),(1,'R')]:
  for j in [0,1]:
   y=-.16+j*.51;legs.append(articulated('Leg'+str(j),side,[(s*.18,y,.48),(s*.31,y+.07,.29),(s*.29,y-.09,.13),(s*.34,y-.16,.06)],[.12,.10,.06,.055],'Body',skin,'scale'))
  horn((s*.14,-.39,.90),(s*.31,-.21,1.23),.075,'Head','726754','d7c6a0')
  p=(s*.19,.01,.77);q=(s*.49,.04,1.03);t=(s*.86,.13,1.10);A=joint('Wing_'+side,p,'Body');B=joint('WingMid_'+side,q,A);C=joint('WingTip_'+side,t,B);wings.append((A,B,C))
  tube([p,q,t],[.065,.047,.012],skin,lambda v:W(A,B,S(.16,.80,v)),'scale',17,23)
  anchors=[V(t),V([s*.74,.40,.84]),V([s*.51,.47,.65]),V([s*.18,.28,.57])]
  for j in range(3):
   a,b=anchors[j:j+2]
   def fn(u,v):
    edge=a*(1-u)+b*u;edge+=V([0,-.05*sin(pi*u),.03*sin(pi*u)]);pos=V(q)*(1-v)+edge*v;return pos, mix('53634c','bcac78',.15+.65*v),(u,v),W(B,C,S(.15,.8,v)) if j==0 else W(A,B,S(.2,.7,v))
   gs['wing'].grid(19,18,fn);line([q,(V(q)+a)*.5,a],.016,'879367',B,'scale',8,15)
  for j in range(5):gem((s*.24,.41-j*.13,.68),(.039,.042,.041),'b0ca80','Body','gem')
 seg=[];pts=[(0,.46,.58),(0,.67,.57),(.04,.91,.64),(.16,1.13,.72),(.25,1.29,.87)]
 for i,p in enumerate(pts):seg.append(joint('Tail'+str(i),p,'Body' if i==0 else seg[-1]))
 tube(pts,[.13,.095,.065,.038,.002],skin,lambda v:W(seg[min(3,int(v*4))],seg[min(4,int(v*4)+1)],(v*4)%1),'scale',24,36)
 for j in range(7):horn((0,-.20+j*.11,.82-.015*j),(0,-.12+j*.11,1.02-.015*j),.062,'Body','687459','dbcda0')
 run_pose('VEL_X024_Drakarne',clips('Fly','Bite'),'insect',legs,wings=wings,segments=seg,jaw='Jaw',height=.9)
if __name__=='__main__':
 for k in sys.argv[1:] or ['spirit','plant','worm','scorpion','frost','fish','wind','dragon']:globals()[k]()
