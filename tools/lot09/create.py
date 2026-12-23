"""VELUMI lot 09 — Marais Lumineux. Original skinned GLB assets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'skin':('Peau humide',.46,.01,'scale',None),'shell':('Carapace de nacre',.38,.13,'stone',None),'glow':('Lueur des marais',.26,.04,None,[.16,.85,.67]),'plume':('Plume irisée',.59,.03,'wing',None),'water':('Eau des marais',.22,.13,'wing',None),'mush':('Chapeau de champignon',.61,0,'stone',None),'gold':('Bronze patiné',.45,.42,'stone',None)})
def cap(p,r,h,b,c1,c2,n=36,m=18):
 p=V(p)
 def fn(u,t):
  a=u*tau;angle=pi*.52*t;rad=r*sin(angle)*(1+.045*cos(9*a));z=h*cos(angle)+.035*r*sin(9*a)*sin(angle)
  return p+V([rad*cos(a),rad*sin(a),z]),mix(c1,c2,.20+.65*t+.12*sin(12*a)**2),(u,t),b
 gs['mush'].grid(n,m,fn,False,True)
 orb(p+V([0,0,-.013]),(r*.99,r*.99,h*.20),'cec4a5',b,'mush',n,m)
 for j in range(10):
  a=j*tau/10;line([p+V([r*.15*cos(a),r*.15*sin(a),-.017]),p+V([r*.50*cos(a),r*.50*sin(a),-.032]),p+V([r*.93*cos(a),r*.93*sin(a),-.009])],r*.016,'9b9d8b',b,'trim',6,10)
def mushroom(p,h,r,b,c1='3e8b88',c2='a2dfb6'):
 p=V(p);q=p+V([.08*h,0,h]);tube([p,p+V([.02*h,0,h*.45]),q],[r*.24,r*.19,r*.22],'b7b89a',b,'mush',17,17);cap(q,r,r*.49,b,c1,c2,24,14)
 for j in range(5):
  ang=j*tau/5;pt=q+V([r*.57*cos(ang),r*.57*sin(ang),r*.39]);orb(pt,(r*.08,r*.08,r*.045),'b8ffe1',b,'glow',12,8)
def feather(p,q,width,bend,a,b,c1,c2,axis=(0,1,0),n=10,m=14):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def pos(u,t):
  w=sin(pi*t)**.68*(1-.28*t);return p+d*t+bend*sin(pi*t)+ax*u*w*width+no*(1-u*u)*w*width*.16
 def f(u,t):return pos(u*2-1,t),mix(c1,c2,.55*t+.10*cos(t*37)+.19*abs(u*2-1)),(u,t),W(a,b,S(.22,.80,t))
 gs['plume'].grid(n,m,f)
 line([pos(0,t)+no*.002 for t in [.015,.20,.45,.72,.92]],width*.043,mix(c1,c2,.55),a,'trim',6,11)
def frog():
 start();joint('Body',(0,.10,1.42),'Root');joint('Head',(0,-.61,1.88),'Body');joint('Jaw',(0,-.92,1.48),'Head');joint('Throat',(0,-.81,1.28),'Body');joint('Tongue',(0,-1.23,1.49),'Jaw');joint('TongueTip',(0,-1.64,1.49),'Tongue')
 def skin(t,a,p):return mix('2b5651','79ae78',.13+.55*t+.13*cos(7*a+4*t)**2)
 orb((0,.20,1.42),(1.05,1.16,.84),skin,'Body','skin',46,28)
 orb((0,-.40,1.21),(.79,.70,.54),'b6c09a','Body','skin',46,28)
 orb((0,-.69,1.87),(1.04,.79,.60),skin,'Head','skin',46,28)
 orb((0,-.89,1.49),(.90,.59,.22),'7ba58a','Jaw','skin',44,25)
 orb((0,-1.22,1.56),(.75,.20,.14),'283c37','Head','ink',40,24)
 orb((0,-.79,1.20),(.61,.43,.36),'b5bca0','Throat','skin',40,24)
 tube([(0,-1.17,1.52),(0,-1.36,1.53),(0,-1.61,1.52),(0,-1.78,1.52)],[.085,.067,.065,.045],'9d817f',lambda t:W('Tongue','TongueTip',S(.2,.8,t)),'skin',20,24)
 orb((0,-1.76,1.52),(.095,.12,.075),'cea3a0','TongueTip','skin',20,13)
 for s,a in [(-1,'L'),(1,'R')]:
  orb((s*.60,-1.145,2.14),(.345,.235,.35),'263d39','Head','ink',34,22)
  orb((s*.60,-1.365,2.14),(.248,.080,.25),'b4dbc0','Head','skin',36,24)
  orb((s*.60,-1.432,2.14),(.179,.045,.135),'24302b','Head','ink',32,20)
  orb((s*.60-.083,-1.468,2.22),(.055,.016,.046),'e8fff3','Head','spark',17,12)
  orb((s*.64,-.83,2.14),(.40,.35,.40),skin,'Head','skin',34,22)
  tube([(s*.27,-1.12,2.36),(s*.56,-1.24,2.44),(s*.89,-.97,2.35)],[.065,.16,.07],'365e52','Head','skin',20,18)
  orb((s*.23,-1.38,1.81),(.065,.037,.044),'354d49','Head','ink',19,13)
  for j in range(5):
   x=s*(.38+.10*j);y=-1.24+.07*j;z=1.69+.02*sin(j)
   orb((x,y,z),(.041,.032,.038),'a6e8aa','Head','glow',15,10)
  # massive hind thigh and jointed front arms with three webbed toes 
  for j,y in enumerate([-.50,.65]):
   root=joint(('Arm_' if not j else 'Thigh_')+a,(s*.75,y,1.28 if not j else 1.35),'Body')
   mid=joint(('Forearm_' if not j else 'Shin_')+a,(s*1.14,y+.05,.78 if not j else .65),root)
   hand=joint(('Hand_' if not j else 'Foot_')+a,(s*1.25,y-.34,.27),mid)
   if j:orb((s*.99,y+.13,1.02),(.51,.62,.48),skin,root,'skin',35,23)
   limb([(s*.74,y,1.35),(s*1.04,y+.06,.95),(s*1.14,y+.05,.70)],[.27 if not j else .39,.23 if not j else .30,.17],skin,root,mid,'skin',25,24)
   limb([(s*1.14,y+.05,.70),(s*1.25,y-.17,.38),(s*1.25,y-.34,.27)],[.18,.16,.13],skin,mid,hand,'skin',22,22)
   orb((s*1.25,y-.48,.22),(.25,.33,.15),'8cbaa0',hand,'skin',29,19)
   for k in range(4):
    x=s*1.25+(k-1.5)*.19;p=V([x,y-.53,.23]);q=V([x+(k-1.5)*.055,y-.89-.04*cos(k),.13])
    tube([p,(p+q)*.5+V([0,0,.03]),q],[.09,.075,.05],'79b890',hand,'skin',15,16)
    orb(q,(.09,.085,.045),'9ed9b3',hand,'skin',18,12)
    if k<3:
     q2=q+V([.19+.055,0,0]);gs['skin'].grid(5,7,lambda u,t,p=p,q=q,q2=q2:(p*(1-t)+(q*(1-u)+q2*u)*t+V([0,0,.015*sin(pi*t)]),'75a88a',(u,t),hand))
  # mossy plates and shoulder growths
  for j in range(6):
   y=-.30+j*.23;x=s*(.73+.14*sin(j*.7));z=1.76+.18*sin(j*.6)
   orb((x,y,z),(.17,.18,.12),'71946c','Body','rock',20,13)
   gem((x,y,z+.10),(.065,.065,.11),'77e5bb','Body','glow')
  for j in range(3):
   p=V([s*(.47+.17*j),.28+.17*j,2.11-.08*j]);bb=joint('Mush_'+a+str(j),p,'Body');mushroom(p,.25+.07*(j%2),.20+.035*(j%2),bb)
 # central larger luminous crown
 p=V([0,.66,2.16]);joint('Crown',p,'Body');mushroom(p,.42,.33,'Crown','427d82','9be7bd')
 gem((0,-1.04,2.43),(.16,.10,.22),'9cf2c5','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.055*sin(u));r('Head',.055*sin(u),0,.085*sin(u));r('Jaw',.045*sin(u));sc('Throat',1+.09*sin(u)**2,1+.09*sin(u)**2,1+.12*sin(u)**2);r('Crown',.095*sin(u));r('Tongue',.65);sc('Tongue',.03,.03,.03);r('TongueTip',0)
  for s,a in [(-1,'L'),(1,'R')]:
   for j in range(3):r('Mush_'+a+str(j),.13*sin(u+j*.4),s*.09*sin(u+j*.5))
   r('Arm_'+a,.07*sin(u));r('Forearm_'+a,.06*sin(u));r('Hand_'+a,.04*sin(u));r('Thigh_'+a,.09*sin(u));r('Shin_'+a,-.06*sin(u));r('Foot_'+a,.04*sin(u))
   if k=='Leap':r('Thigh_'+a,.45*h);r('Shin_'+a,-.63*h);r('Arm_'+a,-.32*h);r('Forearm_'+a,.38*h)
   if k=='Swim':r('Thigh_'+a,.38*sin(u+s));r('Shin_'+a,-.39*sin(u+s));r('Arm_'+a,.20*sin(u+s));r('Forearm_'+a,.22*sin(u+s))
   if k=='Mud_Slam':r('Arm_'+a,-.49*h);r('Forearm_'+a,.32*h)
  l('Root',0,0,.046*sin(u))
  if k=='Leap':l('Root',0,-.24*h,.64*h);r('Body',-.22*sin(u))
  if k=='Swim':l('Root',0,-.32*h,.13*sin(u));r('Body',.12*sin(u))
  if k=='Tongue_Lash':r('Jaw',.30*h);r('Tongue',0);sc('Tongue',.03+.97*h,.03+2.6*h,.03+.97*h);r('TongueTip',.13*sin(u))
  if k=='Mud_Slam':l('Root',0,0,.24*h);r('Body',.27*h)
  if k=='Croak':sc('Throat',1+.42*h,1+.42*h,1+.42*h);r('Jaw',.32*h);r('Head',-.18*h)
  if k=='Stagger':r('Root',.13*sin(u),.14*sin(u),.15*sin(u));r('Head',.2*h)
 render_anim('VEL_B009_Myrk',[('Idle_Croak',3.9),('Swim',2.2),('Leap',2.1),('Tongue_Lash',1.8),('Mud_Slam',2.0),('Croak',2.5),('Stagger',1.4)],anim)
def snail():
 start();joint('Body',(0,0,.19),'Root');joint('Head',(0,-.47,.38),'Body');joint('Shell',(0,.12,.40),'Body');joint('Foot',(0,.15,.08),'Body')
 def skin(t,a,p):return mix('497f78','b9d4a3',.18+.53*t+.12*cos(5*a))
 tube([(0,.71,.12),(0,.39,.17),(0,0,.21),(0,-.44,.28),(0,-.61,.39)],[.02,.18,.24,.21,.17],skin,lambda t:W('Body','Head',S(.48,.88,t)),'skin',30,36)
 orb((0,.03,.09),(.29,.72,.09),'92bb9a','Foot','skin',35,21);orb((0,-.52,.40),(.24,.23,.22),skin,'Head','skin',39,25)
 # a true spiral shell: continuous coiled volume, contracting toward its centre
 P=[];R=[]
 for j in range(49):
  t=j/48;ang=4.4*pi*t-.55;rr=.49*exp(-2.2*t);P.append((0.045*sin(ang),.12+rr*cos(ang),.62+rr*sin(ang)));R.append(.205*exp(-1.9*t)+.012)
 tube(P,R,lambda t,a,p:mix('375e7b','7bad9c',.20+.45*sin(a*3+9*t)**2+.21*t),'Shell','shell',26,96,axis=(1,0,0),repeat=2)
 orb(P[0],(.216,.216,.216),'5a8791','Shell','shell',31,20);orb(P[-1],(.039,.039,.039),'769c92','Shell','shell',20,13)
 for s in [-1,1]:
  P2=[] 
  for j in range(65):
   t=j/64;ang=4.4*pi*t-.55;rr=.49*exp(-2.2*t);P2.append((s*(.213*exp(-1.9*t)+.012)+.045*sin(ang),.12+rr*cos(ang),.62+rr*sin(ang)))
  tube(P2,[.020*exp(-1.5*j/64)+.004 for j in range(65)],'b3d2be','Shell','gold',10,75,axis=(1,0,0))
 for j in range(9):
  t=.04+j*.065;ang=4.4*pi*t-.55;rr=.49*exp(-2.2*t)
  for s in [-1,1]:orb((s*(.21*exp(-1.9*t)+.02),.12+rr*cos(ang),.62+rr*sin(ang)),(.039,.042,.044),'9bffca','Shell','glow',15,12)
 for s,a in [(-1,'L'),(1,'R')]:
  e=joint('Stalk_'+a,(s*.11,-.49,.53),'Head');tip=joint('Eye_'+a,(s*.23,-.52,.83),e)
  limb([(s*.11,-.49,.53),(s*.18,-.51,.68),(s*.23,-.52,.83)],[.054,.039,.037],skin,e,tip,'skin',18,21)
  orb((s*.23,-.54,.83),(.10,.092,.10),'81b8a4',tip,'skin',30,19);eye((s*.23,-.623,.84),(.075,.04,.080),tip,'e7ffe6')
  a0=joint('Feel_'+a,(s*.12,-.66,.35),'Head');tube([(s*.12,-.66,.35),(s*.23,-.74,.35),(s*.28,-.79,.30)],[.033,.022,.006],'a7c7a6',a0,'skin',10,15)
 line([(-.08,-.722,.38),(0,-.742,.34),(.08,-.722,.38)],.011,'577b71','Head','ink',7,12)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.03*sin(u));r('Head',.055*sin(u),0,.08*sin(u));r('Shell',.04*sin(u),0,.06*sin(u));sc('Foot',1+.04*sin(u),1+.08*sin(u),1+.05*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Stalk_'+a,.12*sin(u+s),s*.07*sin(u));r('Eye_'+a,.08*sin(u));r('Feel_'+a,.15*sin(u+s))
  if k=='Crawl':l('Root',0,-.14*h,0);sc('Body',1+.03*sin(u),1+.065*sin(u),1-.025*sin(u))
  if k=='Hide':l('Head',0,.28*h,-.07*h);sc('Head',1-.3*h,1-.3*h,1-.3*h);[sc('Stalk_'+a,1-.7*h,1-.7*h,1-.7*h) for a in ['L','R']]
  if k=='Glow_Pulse':sc('Shell',1+.04*h,1+.04*h,1+.04*h)
  if k=='Look_Around':r('Head',0,0,.33*sin(u))
 render_anim('VEL_F022_Lumescargot',[('Idle',3.2),('Crawl',2.2),('Hide',2.4),('Glow_Pulse',2.9),('Look_Around',2.2)],anim)
def turtle():
 start();joint('Body',(0,0,.36),'Root');joint('Shell',(0,.04,.48),'Body');joint('Neck',(0,-.47,.35),'Body');joint('Head',(0,-.67,.43),'Neck');joint('Tail',(0,.52,.29),'Body')
 def skin(t,a,p):return mix('416d5b','8cb58b',.2+.49*t+.1*sin(a*5))
 orb((0,.03,.36),(.44,.55,.20),skin,'Body','skin',41,26)
 orb((0,.03,.29),(.43,.56,.14),'c1cba5','Body','shell',37,22)
 # domed shell with hexagonal mineral scutes, each on contour
 orb((0,.06,.47),(.47,.59,.34),lambda t,a,p:mix('435f60','7ea992',.18+.55*t),'Shell','shell',48,30)
 def surf(x,y):return .47+.34*sqrt(max(.02,1-(x/.47)**2-((y-.06)/.59)**2))
 for k,(x,y) in enumerate([(0,.06),(-.19,-.12),(.19,-.12),(-.19,.25),(.19,.25),(0,-.32),(0,.44)]):
  z=surf(x,y);poly=[]
  for j in range(7):
   a=j*tau/6;xx=x+.125*cos(a);yy=y+.145*sin(a);poly.append((xx,yy,surf(xx,yy)+.013))
  line(poly,.018,'b9c693','Shell','gold',8,20)
  orb((x,y,z+.006),(.085,.095,.037),'779b90','Shell','shell',22,15)
  gem((x,y,z+.04),(.044,.045,.080),'83e8bc','Shell','glow')
 # segmented rim
 for j in range(14):
  a=j*tau/14;orb((.444*cos(a),.06+.56*sin(a),.44),(.065,.069,.056),'b7bf8e','Shell','shell',18,12)
 limb([(0,-.42,.34),(0,-.59,.40),(0,-.68,.43)],[.15,.135,.13],skin,'Neck','Head','skin',22,20)
 orb((0,-.66,.44),(.21,.21,.19),skin,'Head','skin',40,26);orb((0,-.80,.36),(.16,.115,.08),'a7c49c','Head','skin',28,18)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.135,-.80,.48),(.087,.054,.096),'Head','f1fbe5')
  orb((s*.067,-.90,.38),(.023,.016,.018),'416d5c','Head','ink',15,11)
  for j,y in enumerate([-.30,.37]):
   le=joint('Leg_'+a+str(j),(s*.32,y,.30),'Body');ft=joint('Foot_'+a+str(j),(s*.51,y-.02,.13),le)
   limb([(s*.30,y,.31),(s*.45,y,.23),(s*.51,y-.02,.13)],[.125,.105,.068],skin,le,ft,'skin',19,19)
   orb((s*.55,y-.075,.095),(.13,.14,.059),'80ad91',ft,'skin',25,16)
   for k in range(3):ruff((s*.55+(k-1)*.055,y-.17,.10),(s*.56+(k-1)*.055,y-.22,.075),.027,ft,'b1bf9a','e8dcb9','shell')
 tube([(0,.49,.30),(0,.67,.23),(0,.78,.28)],[.085,.053,.001],skin,'Tail','skin',17,18)
 line([(-.06,-.9,.357),(0,-.913,.344),(.06,-.9,.357)],.008,'526e5a','Head','ink',7,12)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Head',.06*sin(u),0,.12*sin(u));r('Neck',.09*sin(u));r('Shell',.02*sin(u));r('Tail',.12*sin(u),0,.19*sin(u));l('Root',0,0,.013*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);r('Leg_'+a+str(j),.15*v,0,s*(.33 if k=='Walk' else .48 if k=='Swim' else .045)*v);r('Foot_'+a+str(j),.23*v if k in ['Walk','Swim'] else .045*v)
  if k=='Swim':l('Root',0,-.22*h,.06*sin(u));r('Body',.06*sin(u))
  if k=='Retract':l('Neck',0,.20*h,0);sc('Neck',1-.24*h,1-.56*h,1-.24*h)
  if k=='Look_Around':r('Head',.08*sin(u),0,.50*sin(u))
 render_anim('VEL_F023_Maralys',[('Idle',3.4),('Walk',1.9),('Swim',1.6),('Retract',2.2),('Look_Around',2.4)],anim)
def heron():
 start();joint('Body',(0,.04,.94),'Root');joint('Neck',(0,-.30,1.2),'Body');joint('NeckMid',(0,-.38,1.63),'Neck');joint('Head',(0,-.53,1.84),'NeckMid');joint('Jaw',(0,-.65,1.79),'Head');joint('Tail',(0,.35,.98),'Body')
 def feathercol(t,a,p):return mix('546c8a','bdd2cc',.23+.46*t+.11*sin(a*7)**2)
 orb((0,.04,.96),(.27,.44,.28),feathercol,'Body','plume',40,26)
 orb((0,-.27,1.04),(.18,.24,.25),'c9dfce','Neck','plume',31,22)
 tube([(0,-.24,1.08),(0,-.40,1.30),(0,-.35,1.56),(0,-.48,1.78),(0,-.54,1.84)],[.142,.115,.090,.085,.10],feathercol,lambda t:W('Neck','NeckMid',S(.20,.64,t)) if t<.69 else W('NeckMid','Head',S(.69,1,t)),'plume',22,30)
 orb((0,-.55,1.85),(.17,.21,.17),'bccfcd','Head','plume',38,24)
 tube([(0,-.70,1.85),(0,-.94,1.83),(0,-1.13,1.81)],[.075,.046,.001],'d4ae6a','Head','gold',17,18)
 tube([(0,-.70,1.80),(0,-.92,1.795),(0,-1.09,1.80)],[.055,.03,.001],'b19761','Jaw','gold',15,17)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.118,-.655,1.89),(.072,.048,.077),'Head','d7f4e3')
  for j in range(3):feather((s*(.06+.04*j),-.48,1.95),(s*(.13+.05*j),-.21,2.16-.05*j),.053,(0,.02,.025),'Head','Head','7797a7','e0ebdc',(1,0,0),9,12)
  w=joint('Wing_'+a,(s*.20,.015,1.05),'Body');wt=joint('WingTip_'+a,(s*.64,.09,1.06),w)
  tube([(s*.18,.01,1.03),(s*.38,.04,1.08),(s*.64,.09,1.06)],[.12,.10,.047],feathercol,lambda t:W(w,wt,S(.30,.75,t)),'plume',20,25)
  for j in range(11):
   f=j/10;x=.22+.68*f;feather((s*x,.04+.08*f,1.07),(s*(x+.10+.22*f),.51-.22*f,1.02+.11*f),.076,(0,.025,.02),w if f<.5 else wt,wt,'597f8f','c5e0d1')
  for j in range(7):
   f=j/6;feather((s*(.23+.61*f),.01+.06*f,1.13),(s*(.38+.65*f),.30+.053*f,1.13+.07*f),.055,(0,.024,.035),w if f<.5 else wt,wt,'96b9ba','dce8d9')
  le=joint('Thigh_'+a,(s*.12,.07,.82),'Body');sh=joint('Shin_'+a,(s*.14,.16,.46),le);ft=joint('Foot_'+a,(s*.14,-.01,.11),sh)
  tube([(s*.12,.07,.84),(s*.14,.16,.46),(s*.14,.16,.42)],[.053,.040,.032],'b2a072',le,'gold',14,17)
  tube([(s*.14,.16,.46),(s*.14,.07,.25),(s*.14,-.01,.11)],[.038,.029,.026],'b9a673',sh,'gold',14,16)
  for j in range(3):
   x=s*.14+(j-1)*.045;tube([(s*.14,-.01,.11),(x,-.15,.07),(x+(j-1)*.024,-.23,.035)],[.023,.018,.002],'b9a673',ft,'gold',10,12)
  for j in range(4):
   x=s*(.025+.04*j);feather((x,.34,1.0),(x*1.75,.78-.04*j,.95+.026*j),.059,(0,.03,.035),'Tail','Tail','7792a5','d6e0d7',(1,0,0))
 gem((0,-.66,2.0),(.052,.031,.083),'a5ffe2','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.04*sin(u));r('Neck',.06*sin(u));r('NeckMid',.09*sin(u-.5));r('Head',.05*cos(u),0,.12*sin(u));r('Jaw',.03*sin(u));r('Tail',.095*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   amp=.74 if k=='Flight' else .15 if k=='Takeoff' else .055
   r('Wing_'+a,0,s*amp*sin(2*u),s*.05*sin(u));r('WingTip_'+a,0,s*.45*amp*sin(2*u-.4))
   v=sin(u+s*pi/2);r('Thigh_'+a,.28*v if k=='Wade' else -.19*h if k=='Flight' else .04*v);r('Shin_'+a,-.3*max(v,0) if k=='Wade' else .09*sin(u));r('Foot_'+a,.19*v if k=='Wade' else 0)
  l('Root',0,0,.025*sin(u))
  if k=='Flight':l('Root',0,0,.15+.08*sin(u));r('Body',-.11*h)
  if k=='Takeoff':l('Root',0,0,.38*h);r('Body',-.28*h)
  if k=='Fish_Peck':r('Neck',.40*h);r('NeckMid',.30*h);r('Head',.25*h);r('Jaw',.18*h)
 render_anim('VEL_F024_Brumegret',[('Idle',3.5),('Wade',1.8),('Flight',1.45),('Takeoff',2.0),('Fish_Peck',1.8)],anim)
def swamp():
 start();joint('Water',(0,0,.18),'Root');joint('Heart',(0,.58,1.67),'Root');joint('Ring',(0,.58,1.67),'Root')
 def rock(t,a,p):return mix('3c6262','8c9f8b',.16+.50*t+.15*sin(a*7+t*6)**2)
 orb((0,0,.07),(2.12,1.62,.17),rock,'Root','rock',48,24)
 def f(u,t):
  a=u*tau;return V([1.73*t*cos(a),1.25*t*sin(a)-.09,.253+.006*sin(12*t+3*a)*sin(pi*t)]),mix('19565f','619b8f',.30+.43*t+.11*sin(10*t+4*a)),(u,t),'Water'
 gs['water'].grid(50,22,f,True,True)
 # stepping platforms emerge through water, ending at ancient mangrove shrine
 for j in range(5):
  p=(.17*sin(j*1.7),-1.16+.35*j,.275+.014*j);orb(p,(.33,.23,.085),rock,'Root','rock',26,16)
 for s in [-1,1]:
  # two entwined mangrove trunks, roots anchored visibly in the peripheral island
  P=[(s*1.40,.45,.17),(s*1.34,.44,.69),(s*1.08,.46,1.18),(s*.91,.49,1.83),(s*.55,.57,2.30),(0,.58,2.46)]
  tube(P,[(.27,.25),(.24,.23),(.22,.20),(.21,.19),(.17,.16),(.13,.13)],lambda t,a,p:mix('4d5e51','8f8970',.18+.45*t+.12*sin(a*6+t*7)**2),'Root','bark',27,38,axis=(0,1,0),repeat=2)
  for j in range(5):
   a=j*tau/5;rootp=V([s*1.39,.45,.62]);q=V([s*(1.55+.25*cos(a)),.45+.53*sin(a),.11]);tube([rootp,rootp*.52+q*.48+V([0,0,.12]),q],[.125,.085,.008],'697c65','Root','bark',16,17)
  for j in range(6):
   z=.45+.28*j;x=s*(1.36-.12*j);gem((x,.23,z),(.075,.055,.12),'72d9c2','Root','glow')
  # crown branches and pendant animated vines
  for j in range(3):
   p=V([s*(.95-.17*j),.48,1.77+.20*j]);q=p+V([s*.65,.24+.09*j,.19+.095*j]);tube([p,p*.45+q*.55+V([0,0,.08]),q],[.105,.075,.010],'6b795f','Root','bark',15,20)
   for k in range(4):
    a=k*tau/4+.4;st=q+V([.09*cos(a),.07*sin(a),-.02]);end=st+V([.25*cos(a),.20*sin(a),.15+.04*k]);leaf(st,end,.095,(0,0,.045),(0,1,0),'3a7865','8cb985','Root',True,'fabric',12)
   bb=joint('Vine_'+str(s)+'_'+str(j),q,'Root');end=q+V([s*.08,.03,-.57-.14*(j%2)])
   tube([q,q*.5+end*.5+V([s*.06,.035,0]),end],[.025,.018,.004],'52785e',bb,'fabric',12,18)
   for k in range(4):
    v=q+(end-q)*(.19+.17*k);leaf(v,v+V([s*.14*(-1)**k,.035,-.08]),.045,(0,0,.02),(0,1,0),'4a916d','90c68c',bb,True,'fabric',9)
  # bioluminescent mushrooms on bank and floating lily flowers
  for j in range(4):
   p=V([s*(1.60+.12*sin(j)),-.62+.31*j,.20]);bb=joint('Mush_'+str(s)+'_'+str(j),p,'Root');mushroom(p,.32+.09*(j%3),.19+.035*(j%2),bb,'405e89','a2c6e0')
  for j in range(3):
   p=V([s*(.78+.22*sin(j)), -.69+.40*j,.27]);bb=joint('Pad_'+str(s)+'_'+str(j),p,'Root')
   def pad(u,t):
    a=u*(tau-.45)+.23;rad=.24*t;return p+V([rad*cos(a),rad*sin(a),.02+.012*sin(pi*t)+.009*sin(a*7)*t]),mix('398a69','83c68a',.42+.12*cos(a*8)),(u,t),bb
   gs['fabric'].grid(32,12,pad,True,False)
   if j%2==0:
    for k in range(7):
     a=k*tau/7;pp=p+V([0,0,.04]);q=pp+V([.16*cos(a),.16*sin(a),.11]);leaf(pp,q,.053,(0,0,.03),(0,0,1),'74b3ba','cbf3de',bb,False,'fabric',10)
    gem(p+V([0,0,.12]),(.04,.04,.08),'beffca',bb,'glow')
 for j in range(6):
  a=j*tau/6;p=(.54*cos(a),.55,1.67+.54*sin(a));bb=joint('Seal_'+str(j),p,'Ring');gem(p,(.10,.06,.16),'8af1d9',bb,'glow')
  tube([(p[0]+.13*cos(k*tau/20),p[1],p[2]+.13*sin(k*tau/20)) for k in range(21)],[.018]*21,'91ad8e',bb,'gold',10,25,axis=(0,1,0))
 gem((0,.53,1.67),(.24,.16,.35),'a5f8dd','Heart','glow')
 for j in range(5):
  a=j*tau/5;p=(.52*cos(a),.51,2.34+.09*sin(a));mushroom(p,.16,.12,'Root','4b8f8b','a1dfad')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Water',0,0,.005*sin(u));r('Ring',0,.23*sin(u));r('Heart',0,.17*sin(u),.11*cos(u));sc('Heart',1+.09*h,1+.09*h,1+.09*h)
  for j in range(6):r('Seal_'+str(j),0,.27*sin(u+j*.5),.09*cos(u+j))
  for s in [-1,1]:
   for j in range(3):
    r('Vine_'+str(s)+'_'+str(j),.15*sin(u+j*.4),s*.17*sin(u+j*.6));r('Pad_'+str(s)+'_'+str(j),.045*sin(u+j),s*.035*sin(u+j));l('Pad_'+str(s)+'_'+str(j),0,0,.011*sin(u+j))
   for j in range(4):r('Mush_'+str(s)+'_'+str(j),.07*sin(u+j),s*.10*sin(u+j))
  if k=='Activate':r('Ring',0,.72*sin(u));l('Heart',0,0,.13*h);sc('Heart',1+.30*h,1+.30*h,1+.30*h)
  if k=='Mist_Breeze':
   for s in [-1,1]:
    for j in range(3):r('Vine_'+str(s)+'_'+str(j),.29*sin(u+j*.4),s*.24*sin(u+j*.6))
 render_anim('VEL_E007_Sanctuaire_des_Lucioles',[('Idle_Glow',4.2),('Activate',3.3),('Mist_Breeze',3.1)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['frog','snail','turtle','heron','swamp']:globals()[fn]()
