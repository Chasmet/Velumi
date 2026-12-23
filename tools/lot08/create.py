"""VELUMI lot 08 — Désert des Chants. Original skinned GLB assets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'sand':('Grès érodé',.94,0,'stone',None),'shell':('Carapace minérale',.45,.16,'scale',None),'gold':('Laiton antique',.32,.48,'stone',None),'glow':('Ambre solaire',.29,.10,None,[.95,.36,.065]),'water':('Eau turquoise',.20,.12,'wing',None),'skin':('Peau écailleuse',.67,.02,'scale',None)})
def plate(p,q,width,bend,a,b,c1,c2,axis=(1,0,0),n=18,m=15,mat='shell'):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  w=sin(pi*t)**.66;v=u*tau;pos=p+d*t+bend*sin(pi*t)+ax*cos(v)*w*width+no*sin(v)*w*width*.16
  return pos,mix(c1,c2,.69*t+.15*cos(v)),(u,t),W(a,b,S(.28,.78,t))
 gs[mat].grid(n,m,fn,False,True)
def worm():
 start();joint('Chest',(0,0,1.56),'Root');joint('Neck',(0,-.18,2.50),'Chest');joint('Head',(0,-.42,3.32),'Neck');joint('Jaw',(0,-.75,3.02),'Head')
 # Sablune's expressive shovel-shaped head and armoured, coiling sand-swimming body.
 P=[(0,-.17,3.35),(0,.03,2.78),(0,.18,2.0),(0,.36,1.25),(0,.68,.78),(.48,1.17,.57),(1.35,1.36,.49),(2.14,.91,.47),(2.50,.16,.50),(2.30,-.56,.54),(1.66,-.91,.56),(1.31,-.62,.76),(1.58,-.32,.96)]
 # Collar chain follows anatomical silhouette; tail is weighted continuously along curve.
 B=['Head','Neck','Chest'];last='Chest'
 for j in range(3,len(P)-1):
  last=joint('Coil_'+str(j-2),P[j],last);B.append(last)
 B.append(B[-1])
 def wt(t):
  pos=t*(len(P)-1);i=min(len(B)-2,int(pos));return W(B[i],B[i+1],pos-i)
 def skin(t,a,p):return mix('7e4f36','daa977',.20+.50*(.5+.5*cos(a))+.15*sin(t*24+a*5))
 R=[.47,.66,.72,.69,.65,.59,.51,.44,.33,.23,.15,.09,.005]
 tube(P,R,skin,wt,'skin',36,94,axis=(1,0,0),repeat=4)
 path=CubicSpline(np.linspace(0,1,len(P)),V(P),axis=0);widths=PchipInterpolator(np.linspace(0,1,len(P)),R)
 # interlocking dorsal armour shingles and luminescent crest
 for j in range(22):
  t=.08+j*.039;pos=path(t);rad=float(widths(t));d=norm(path(t,1));up=norm(V([0,0,1])-d*d[2]);side=norm(np.cross(d,up));b=B[min(len(B)-1,round(t*(len(B)-1)))]
  # chest and neck use rear-facing scales, body tail uses upper-facing scales
  if t<.27:up=norm(V([0,1,.1])-d*d.dot(V([0,1,.1])));side=norm(np.cross(d,up))
  for k in [-1,0,1]:
   nn=norm(up+.77*k*side);p=pos+nn*rad*.82-d*.11;q=p+d*(.26+.24*rad)+nn*.14*rad
   plate(p,q,rad*.44,nn*.085*rad,b,b,'98623e','e5bd8a',side,12,10)
  if j%2==0:
   p=pos+up*rad*1.04;gem(p,(rad*.12,rad*.12,rad*.21),'f7a94e',b,'glow')
 # a broad head, horns like crescent hooks, big stone skull plates and jaw
 orb((0,-.46,3.40),(.76,.67,.57),skin,'Head','skin',47,29)
 orb((0,-.92,3.20),(.58,.42,.27),'c99566','Head','shell',40,24)
 orb((0,-.91,2.98),(.56,.37,.16),'b37e52','Jaw','shell',38,22)
 orb((0,-1.13,3.09),(.43,.19,.09),'38251f','Head','ink',30,18)
 # shovel-nose and swept outer cheek plates
 tube([(-.52,-1.02,3.24),(-.32,-1.29,3.25),(0,-1.37,3.27),(.32,-1.29,3.25),(.52,-1.02,3.24)],[.10,.14,.15,.14,.10],'bf8c60','Head','shell',20,24)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.48,-.88,3.50),(.19,.12,.19),'Head','ffdf9a')
  tube([(s*.24,-.91,3.67),(s*.48,-.96,3.73),(s*.67,-.76,3.66)],[.065,.145,.045],'79503e','Head','shell',18,17)
  horn=joint('Horn_'+a,(s*.59,-.31,3.63),'Head')
  tube([(s*.58,-.31,3.60),(s*.89,-.17,3.80),(s*1.08,-.28,4.07),(s*1.12,-.57,4.24),(s*1.02,-.82,4.18)],[.18,.15,.11,.06,.003],lambda t,a,p:mix('95643e','e9c79a',t),horn,'shell',23,30)
  for j in range(4):
   p=(s*(.53-.055*j),-.16-.17*j,3.18+.09*j);q=(s*(.95-.055*j),.07-.14*j,3.28+.19*j)
   plate(p,q,.17,(0,.02,.08),'Head','Head','b48759','f5ca8f',(0,0,1),16,14)
  # twin sand fins on shoulders and protective chest ridges 
  a0=joint('Fin_'+a,(s*.54,.08,2.27),'Chest')
  for j in range(5):
   p=(s*(.54-.04*j),.08,2.40-.17*j);q=(s*(1.16+.10*sin(j*.7)),.34+.055*j,2.6-.19*j)
   plate(p,q,.14,(s*.07,.04,.055),a0,a0,'9b583c','e7b279',(0,0,1),15,14)
  for j in range(4):
   z=2.53-.27*j;tt=min(np.linspace(.10,.30,180),key=lambda t:abs(path(t)[2]-z));c=path(tt);rad=float(widths(tt));p=(s*.20*rad,c[1]-.92*rad,z);q=(s*.76*rad,c[1]-.63*rad,z+.08)
   bb=B[min(len(B)-1,round(tt*(len(B)-1)))];plate(p,q,.085,(0,-.035,.015),bb,bb,'9d6a49','d7a773',(0,0,1),14,11)
 for j in range(5):
  x=(j-2)*.13;ruff((x,-1.21,3.12),(x,-1.26,3.00),.052,'Head','c6a37a','ffecd0','shell')
 gem((0,-.88,3.79),(.16,.10,.26),'ffbd60','Head','glow')
 for j in range(3):
  p=(0,-.25+.13*j,3.77-.055*j);gem(p,(.10,.10,.24),'dbb06e','Head','shell')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Chest',.07*sin(u),.05*cos(u),.055*sin(u));r('Neck',.10*sin(u-.4),0,.10*sin(u-.4));r('Head',.09*sin(u),0,.15*sin(u));r('Jaw',.045*sin(u))
  for j in range(1,len(P)-3):
   a=.17 if k=='Sand_Swim' else .08 if k=='Idle_Listen' else .13
   r('Coil_'+str(j),.045*sin(u-j*.4),.06*sin(u-j*.55),a*sin(u-j*.48))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Horn_'+a,.04*sin(u));r('Fin_'+a,0,s*.14*sin(u),s*.09*sin(u))
  l('Root',0,0,.06*sin(u))
  if k=='Burrow':l('Root',0,0,-1.10*h);r('Head',.42*h);r('Chest',.24*h)
  if k=='Sand_Swim':l('Root',0,-.43*h,.11*sin(2*u));r('Head',.12*sin(2*u),0,.21*sin(u))
  if k=='Crescent_Strike':r('Head',.38*h,0,.60*sin(u));r('Neck',.15*h,0,.28*sin(u));r('Jaw',.26*h)
  if k=='Sandstorm':r('Head',-.22*h,0,.37*sin(2*u));r('Jaw',.37*h);l('Root',0,0,.38*h)
  if k=='Roar':r('Jaw',.40*h);r('Head',-.25*h);r('Chest',-.12*h)
  if k=='Stagger':r('Root',.17*sin(u),.12*sin(u),.18*sin(u));r('Head',.22*h)
 render_anim('VEL_B008_Sablune',[('Idle_Listen',4.1),('Sand_Swim',2.4),('Burrow',2.7),('Crescent_Strike',1.9),('Sandstorm',3.3),('Roar',2.5),('Stagger',1.4)],anim)
def scarab():
 start();joint('Body',(0,0,.41),'Root');joint('Head',(0,-.45,.38),'Body');joint('Horn',(0,-.59,.48),'Head')
 def shell(t,a,p):return mix('234b4d','519e90',.10+.56*t+.09*sin(8*a+3*t)**2)
 orb((0,.06,.44),(.38,.57,.29),shell,'Body','shell',43,29)
 orb((0,-.36,.43),(.29,.25,.20),'a28354','Head','gold',40,24)
 orb((0,-.53,.39),(.25,.19,.14),'468881','Head','shell',36,21)
 for s,a in [(-1,'L'),(1,'R')]:
  lid=joint('Elytron_'+a,(s*.08,-.23,.57),'Body');wing=joint('Wing_'+a,(s*.07,-.12,.51),'Body')
  # half elytra form a ridged vault with gold tracer seams. 
  def surface(u,t):
   ang=pi*.50*u;rr=sin(pi*t)**.65
   return V([s*(.025+.37*cos(ang)*rr),-.28+.88*t,.49+.27*sin(ang)*rr]),mix('246764','b3bb72',.16+.55*sin(pi*u)+.11*sin(8*pi*t)**2),(u,t),lid
  gs['shell'].grid(22,35,surface,s==1)
  for j in range(4):
   u=.16+.18*j;line([surface(u,t)[0]+V([0,0,.006]) for t in np.linspace(.035,.965,13)],.014,'cfb979',lid,'gold',8,20)
  p=V([s*.06,-.18,.48]);q=V([s*.70,.42,.53]);leaf(p,q,.23,(s*.12,.04,.04),(0,1,0),'8768a2','b1dbd0',wing,True,'wing',18)
  eye((s*.168,-.65,.43),(.105,.066,.099),'Head','e4fff0')
  a0=joint('Antenna_'+a,(s*.135,-.61,.48),'Head');tube([(s*.135,-.61,.48),(s*.29,-.73,.63),(s*.36,-.87,.64)],[.026,.018,.006],'c7a86c',a0,'gold',11,17)
  orb((s*.36,-.87,.64),(.036,.054,.03),'99e9d1',a0,'glow',14,11)
  for j in range(3):
   y=-.29+j*.29;z=.32;a1=joint('Leg_'+a+str(j),(s*.26,y,z),'Body');a2=joint('Tarsus_'+a+str(j),(s*.49,y-.03,.18),a1)
   limb([(s*.26,y,z),(s*.40,y-.03,.31),(s*.49,y-.03,.18)],[.055,.052,.034],'6f795b',a1,a2,'shell',14,13)
   tube([(s*.49,y-.03,.18),(s*.60,y-.08,.09),(s*.71,y-.09,.02)],[.043,.032,.006],'b69b6b',a2,'gold',12,13)
  for j in range(3):gem((s*.15,-.32+.22*j,.74+.02*sin(j)),(.037,.045,.06),'e4d28a',lid,'gold')
 tube([(0,-.51,.49),(0,-.70,.57),(0,-.81,.80),(0,-.76,.91)],[.09,.07,.043,.002],'be9864','Horn','gold',19,21)
 gem((0,.07,.76),(.085,.12,.055),'f4cc77','Body','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u),0,.03*sin(u));r('Head',.08*sin(u));r('Horn',.08*sin(u));l('Root',0,0,.018*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Antenna_'+a,.14*sin(u+s));r('Elytron_'+a,0,-s*.85*h if k in ['Flight','Unfold'] else 0)
   r('Wing_'+a,0,s*.8*h*sin(5*u) if k=='Flight' else s*.14*h if k=='Unfold' else 0)
   for j in range(3):
    v=sin(u*2+j*pi+s*pi/2);r('Leg_'+a+str(j),.12*v,0,s*.26*v if k=='Walk' else 0);r('Tarsus_'+a+str(j),.16*v if k=='Walk' else .09*sin(u))
  if k=='Flight':l('Root',0,0,.22+.08*sin(u))
  if k=='Dig':r('Head',.28*h);r('Body',.15*h);l('Root',0,0,-.11*h)
 render_anim('VEL_F019_Ambryx',[('Idle',3.2),('Walk',1.25),('Unfold',2.1),('Flight',1.1),('Dig',2.2)],anim)
def jerboa():
 start();joint('Body',(0,.04,.49),'Root');joint('Head',(0,-.26,.78),'Body');joint('Tail',(0,.27,.39),'Body');joint('TailMid',(0,.66,.27),'Tail');joint('TailTip',(0,1.04,.46),'TailMid')
 def fur(t,a,p):return mix('ad7953','e5c7a0',.18+.61*t+.07*cos(a*3))
 orb((0,.09,.51),(.24,.26,.30),fur,'Body','fur',38,25)
 orb((0,-.20,.55),(.19,.16,.24),'f6e8cb','Body','fur',35,22)
 orb((0,-.28,.80),(.29,.25,.25),fur,'Head','fur',42,27)
 orb((0,-.48,.72),(.15,.16,.11),'f6dfb9','Head','fur',30,18)
 orb((0,-.622,.75),(.056,.05,.040),'82563f','Head','ink',20,14)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.18,-.46,.84),(.112,.060,.124),'Head','fff8d8')
  e=joint('Ear_'+a,(s*.17,-.22,.96),'Head')
  # huge long ears with shaped fur backing and inner satin
  plate((s*.17,-.20,.96),(s*.28,-.14,1.50),.15,(s*.03,.045,.02),e,e,'bd8c63','ebce9d',(1,0,0),19,25,'fur')
  leaf((s*.17,-.27,1.0),(s*.28,-.22,1.44),.10,(s*.03,-.015,.035),(1,0,0),'c58f80','ebc2aa',e,False,'fur',19)
  for j in range(3):
   p=V([s*.09,-.55,.72-.027*j]);q=p+V([s*(.23+.01*j),-.11+.055*j,.02-.03*j]);line([p,p*.45+q*.55,q],.0045,'d6c1a8','Head','trim',6,11)
  a0=joint('Arm_'+a,(s*.16,-.13,.64),'Body');h=joint('Hand_'+a,(s*.20,-.26,.44),a0)
  limb([(s*.16,-.13,.65),(s*.22,-.20,.55),(s*.20,-.26,.44)],[.065,.050,.037],fur,a0,h,'fur',15,18)
  orb((s*.20,-.29,.43),(.046,.063,.041),'e9caa4',h,'fur',20,14)
  a1=joint('Thigh_'+a,(s*.15,.12,.47),'Body');a2=joint('Shin_'+a,(s*.24,.13,.22),a1);a3=joint('Foot_'+a,(s*.24,-.04,.105),a2)
  orb((s*.18,.12,.39),(.14,.16,.19),fur,a1,'fur',30,21)
  limb([(s*.18,.12,.39),(s*.25,.13,.22),(s*.24,-.04,.105)],[.092,.064,.040],fur,a1,a2,'fur',17,20)
  orb((s*.24,-.12,.075),(.067,.17,.052),'f4dfbc',a3,'fur',28,16)
  for j in range(3):orb((s*.24+(j-1)*.040,-.253,.079),(.019,.046,.026),'d7b998',a3,'fur',15,9)
 # very long balancing tail dark tipped tuft
 P=[(0,.27,.39),(0,.50,.29),(0,.75,.27),(0,.99,.39),(0,1.15,.56)]
 tube(P,[.069,.046,.037,.036,.009],fur,lambda t:W('Tail','TailMid',S(.15,.43,t)) if t<.53 else W('TailMid','TailTip',S(.53,.87,t)),'fur',20,32)
 tube([(0,1.04,.45),(0,1.16,.60),(0,1.27,.64),(0,1.38,.67)],[.04,.10,.095,.001],lambda t,a,p:mix('75513b','dfbb91',t),'TailTip','fur',26,24)
 gem((0,-.442,1.01),(.052,.031,.072),'ffe380','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.07*sin(u));r('Head',.07*sin(u),0,.13*sin(u));r('Tail',.11*sin(u),0,.15*sin(u));r('TailMid',.12*sin(u-.5),0,.16*sin(u-.8));r('TailTip',.19*sin(u-1),0,.17*sin(u-1))
  l('Root',0,0,.022*sin(u)); 
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.095*sin(u+s),s*.09*sin(u));r('Arm_'+a,.16*sin(u+s));r('Hand_'+a,.08*sin(u))
   v=sin(u);r('Thigh_'+a,.36*v if k=='Hop' else .06*v);r('Shin_'+a,-.55*max(v,0) if k=='Hop' else -.08*v);r('Foot_'+a,.40*v if k=='Hop' else 0)
  if k=='Hop':l('Root',0,0,.26*h);r('Body',-.20*sin(u))
  if k=='Sprint_Hops':l('Root',0,-.30*h,.24*sin(u)**2);r('Body',-.25*h);[r('Thigh_'+a,.28*sin(2*u)) for a in ['L','R']]
  if k=='Listen':r('Head',.17*h,0,.5*sin(u));[r('Ear_'+a,.28*sin(u)) for a in ['L','R']]
  if k=='Forage':r('Body',.35*h);r('Head',.18*h);[r('Arm_'+a,-.40*h) for a in ['L','R']]
 render_anim('VEL_F020_Duneli',[('Idle',3.5),('Hop',1.2),('Sprint_Hops',1.15),('Listen',2.4),('Forage',2.5)],anim)
def gecko():
 start();joint('Body',(0,.04,.34),'Root');joint('Neck',(0,-.37,.36),'Body');joint('Head',(0,-.60,.39),'Neck');joint('Jaw',(0,-.67,.29),'Head');joint('Tail',(0,.47,.30),'Body');joint('TailMid',(0,.82,.26),'Tail');joint('TailTip',(0,1.18,.36),'TailMid')
 def skin(t,a,p):return mix('a57548','e5be7c',.16+.43*t+.23*sin(a*5+t*12)**2)
 orb((0,.055,.34),(.28,.49,.21),skin,'Body','skin',45,27)
 orb((0,-.35,.35),(.21,.23,.16),'deb783','Neck','skin',35,22)
 orb((0,-.61,.40),(.30,.27,.21),skin,'Head','skin',43,26)
 orb((0,-.79,.34),(.23,.18,.09),'f4d0a2','Head','skin',33,20)
 orb((0,-.77,.265),(.22,.19,.059),'c69768','Jaw','skin',29,18)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.19,-.75,.48),(.123,.078,.131),'Head','fef3ce')
  orb((s*.13,-.934,.37),(.027,.025,.02),'75563d','Head','ink',17,11)
  for j in range(4):
   y=-.44+.13*j; p=(s*.15,y,.42);q=(s*(.33+.02*j),y+.14,.60-.015*j)
   bb='Neck' if j<2 else 'Body';plate(p,q,.071,(0,.012,.014),bb,bb,'98643e','f4ce90',(0,1,0),11,10)
  for j,y in enumerate([-.29,.26]):
   hh=joint('Upper_'+a+str(j),(s*.21,y,.33),'Body');lo=joint('Lower_'+a+str(j),(s*.40,y+.025,.20),hh);ft=joint('Foot_'+a+str(j),(s*.53,y-.11,.07),lo)
   limb([(s*.21,y,.33),(s*.34,y+.04,.29),(s*.40,y+.025,.20)],[.092,.075,.05],skin,hh,lo,'skin',17,19)
   limb([(s*.40,y+.025,.20),(s*.48,y-.04,.11),(s*.53,y-.11,.07)],[.055,.042,.038],'d7b07c',lo,ft,'skin',15,15)
   orb((s*.53,y-.12,.063),(.055,.078,.032),'ead0a4',ft,'skin',23,14)
   for k in range(5):
    ang=(k-2)*.31;P=V([s*.52,y-.16,.06]);q=P+V([s*.12*sin(ang),-.13*cos(ang),-.025]);tube([P,P*.4+q*.6,q],[.022,.017,.007],'e9cb9d',ft,'skin',10,11);orb(q,(.029,.025,.015),'e7bc84',ft,'shell',14,9)
  for j in range(7):
   y=-.24+j*.10;orb((s*(.24-.02*cos(j)),y,.42),(.039,.046,.03),'f6da9b','Body','shell',14,9)
 P=[(0,.44,.31),(.04,.67,.26),(.10,.91,.27),(.04,1.18,.35),(-.05,1.45,.49)]
 tube(P,[.15,.125,.090,.053,.001],skin,lambda t:W('Tail','TailMid',S(.12,.48,t)) if t<.52 else W('TailMid','TailTip',S(.52,.9,t)),'skin',26,37)
 for j in range(8):
  y=-.28+j*.12;gem((0,y,.55-.02*abs(j-3)),(.06,.046,.09),'bd925e','Body','shell')
 gem((0,-.55,.605),(.055,.045,.083),'f1c36d','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.04*sin(u),0,.07*sin(u));r('Neck',.06*cos(u),0,.12*sin(u));r('Head',.05*sin(u),0,.13*sin(u));r('Jaw',.03*sin(u));r('Tail',0,0,.22*sin(u));r('TailMid',0,0,.27*sin(u-.5));r('TailTip',.10*sin(u),0,.31*sin(u-1))
  for s,a in [(-1,'L'),(1,'R')]:
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.35 if k in ['Walk','Scurry'] else .045
    r('Upper_'+a+str(j),.12*v,0,s*amp*v);r('Lower_'+a+str(j),.18*v,0,s*.18*v);r('Foot_'+a+str(j),.12*v)
  l('Root',0,0,.018*sin(u))
  if k=='Scurry':l('Root',0,-.28*h,.05*sin(2*u)**2)
  if k=='Sun_Bask':r('Head',-.13*h);l('Root',0,0,-.016*h)
  if k=='Snap':r('Jaw',.29*h);r('Neck',.17*h)
 render_anim('VEL_F021_Sahelis',[('Idle',3.0),('Walk',1.6),('Scurry',1.15),('Sun_Bask',3.1),('Snap',1.35)],anim)
def oasis():
 start();joint('SunRing',(0,.74,2.05),'Root');joint('Crystal',(0,.72,2.05),'Root');joint('Water',(0,-.12,.11),'Root')
 # modular oasis shrine on eroded sandy terrace with circular pool
 def stone(t,a,p):return mix('9a704a','d9b786',.16+.52*t+.11*sin(a*9+t*6)**2)
 orb((0,0,.12),(2.08,1.65,.19),stone,'Root','sand',58,25)
 orb((0,-.34,.23),(1.24,.89,.06),'a7b49b','Root','sand',42,19)
 # shallow animated pool, with smooth concave edge stone lining
 def f(u,t):
  a=u*tau;rr=t;return V([1.13*rr*cos(a),-.35+.80*rr*sin(a),.332+.005*sin(9*rr+3*a)*sin(pi*rr)]),mix('275f6d','82c4ae',.22+.43*rr+.12*sin(10*rr+3*a)),(u,t),'Water'
 gs['water'].grid(56,24,f,True,True)
 for j in range(20):
  a=j*tau/20;x=1.16*cos(a);y=-.35+.82*sin(a);orb((x,y,.29),(.19,.13,.085),stone,'Root','sand',19,13)
 for j in range(3):
  y=-1.38+.16*j;orb((0,y,.212+.025*j),(.47,.20,.075),'d9c29a','Root','sand',24,15)
 for s in [-1,1]:
  P=[(s*1.08,.72,.20),(s*1.03,.72,.72),(s*.92,.72,1.36),(s*.75,.72,1.99),(s*.43,.72,2.48)]
  tube(P,[(.24,.24),(.22,.23),(.22,.21),(.23,.19),(.17,.18)],stone,'Root','sand',19,27,axis=(0,1,0))
  for j in range(5):
   x=s*(1.08-.095*j);z=.39+.43*j
   orb((x,.51,z),(.23,.105,.12),'dec29a','Root','sand',20,14)
   gem((x,.385,z),(.062,.04,.095),'e9bd73','Root','gold')
  # desert palm trunks, frond bones and date clusters
  x=s*1.60;y=.22 if s==1 else -.05
  tr=[(x,y,.20),(x+s*.04,y,.68),(x+s*.03,y,1.17),(x-s*.06,y+.02,1.66),(x-s*.16,y+.04,2.0)]
  tube(tr,[.11,.102,.083,.061,.041],'86664a','Root','bark',19,29,axis=(1,0,0))
  for j in range(7):
   z=.45+.21*j;orb((x+s*.03-s*.13*(j/7)**2,y+.02*(j/7),z),(.105-.005*j,.11-.005*j,.047),'a88a5e','Root','bark',17,13)
  for j in range(7):
   a=j*tau/7+.3;p=V([x-s*.16,y+.04,2.0]);q=p+V([.63*cos(a),.57*sin(a),-.22+.23*sin(j*1.2)]);bb=joint('Palm_'+str(s)+'_'+str(j),p,'Root')
   line([p,p*.5+q*.5+V([0,0,.20]),q],.022,'9f9e56',bb,'fabric',8,18)
   for k in range(7):
    f0=.13+.12*k;v=p+(q-p)*f0+V([0,0,.2*sin(pi*f0)]);t=q-p;ax=norm(V([-t[1],t[0],0]))
    for side in [-1,1]:leaf(v,v+norm(t)*.12+side*ax*(.14*(1-f0*.5)) +V([0,0,-.07]),.031,(0,0,.022),(0,0,1),'467857','a3b96a',bb,False,'fabric',10)
  for j in range(4):
   a=j*tau/4;orb((x-s*.16+.12*cos(a),y+.04+.12*sin(a),1.90),(.049,.05,.071),'bf8c4c','Root','fabric',15,10)
 # sun disk hangs in open gateway, around crest with radiant carvings.
 for i in range(12):
  a=i*tau/12;p=(.54*cos(a),.68,2.05+.54*sin(a));q=(.72*cos(a),.68,2.05+.72*sin(a))
  gem(p,(.087,.045,.10),'d9aa62','SunRing','gold');tube([p,q],[.044,.006],'d7bd7d','SunRing','gold',10,11)
 tube([(.52*cos(i*tau/42),.69,2.05+.52*sin(i*tau/42)) for i in range(43)],[.044]*43,'be9755','SunRing','gold',12,54,axis=(0,1,0))
 gem((0,.65,2.05),(.26,.12,.33),'ffd084','Crystal','glow')
 for j in range(4):
  a=j*tau/4;p=(.34*cos(a),.66,2.05+.34*sin(a));gem(p,(.075,.045,.10),'ffe5a0','SunRing','glow')
 for s in [-1,1]:
  orb((s*1.38,.91,.26),(.21,.20,.10),'957e5f','Root','sand',20,14)
  gem((s*1.38,.91,.51),(.14,.14,.35),'f4c283','Root','gold')
  for i in range(6):
   a=i*tau/6;p=V([s*(1.35+.07*cos(a)),-.62+.11*sin(a),.28]);leaf(p,p+V([.13*cos(a),.14*sin(a),.15+.03*sin(i)]),.034,(0,0,.028),(1,0,0),'557b4e','b5bf74','Root',True,'fabric',9)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('SunRing',0,.19*sin(u));r('Crystal',0,.25*sin(u),.09*cos(u));sc('Crystal',1+.09*h,1+.09*h,1+.09*h)
  l('Water',0,0,.006*sin(u));sc('Water',1+.004*sin(u),1+.004*sin(u),1)
  for s in [-1,1]:
   for j in range(7):r('Palm_'+str(s)+'_'+str(j),.09*sin(u+j*.4),s*.12*sin(u+j*.6))
  if k=='Awaken':r('SunRing',0,.80*sin(u));l('Crystal',0,0,.14*h);sc('Crystal',1+.27*h,1+.27*h,1+.27*h)
  if k=='Sand_Breeze':
   for s in [-1,1]:
    for j in range(7):r('Palm_'+str(s)+'_'+str(j),.17*sin(u+j*.4),s*.22*sin(u+j*.6))
 render_anim('VEL_E006_Oasis_du_Soleil',[('Idle_Breeze',4.0),('Awaken',3.2),('Sand_Breeze',2.8)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['worm','scarab','jerboa','gecko','oasis']:globals()[fn]()
