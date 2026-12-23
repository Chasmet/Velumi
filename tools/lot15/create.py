"""VELUMI lot 15. Original creatures and villagers, GLB skins and clips."""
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
def octopus():
 start();joint('Body',(0,0,.50),'Root');joint('Mantle',(0,.10,.72),'Body');joint('Head',(0,-.16,.52),'Body')
 def skin(t,a,p):return mix('875d88','e5b3ad',.17+.59*t+.12*sin(7*a+6*t)**2)
 orb((0,.10,.72),(.32,.33,.36),skin,'Mantle','petal',46,28)
 orb((0,-.13,.49),(.29,.25,.24),skin,'Head','petal',37,25)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.165,-.329,.60),(.101,.064,.111),'Head','e9e9bd')
  T=[(s*.065,-.29,.70),(s*.17,-.33,.75),(s*.25,-.25,.68)]
  tube(T,[.021,.053,.015],'bb8da8','Head','shell',14,14)
  for j in range(3):gem((s*(.23+.01*j),-.17+.11*j,.71+.055*j),(.030,.025,.038),'d1eed3','Mantle','lume')
 line([(-.085,-.366,.44),(0,-.392,.417),(.085,-.366,.44)],.009,'815d7e','Head','ink',8,13)
 # Eight flexible arms with 3 skinned segments per arm and integrated suckers.
 for j in range(8):
  a=j*tau/8+.17;d=V([cos(a),sin(a),0]);v=V([-sin(a),cos(a),0])
  P=[d*.17+V([0,0,.40]),d*.34+V([0,0,.25]),d*.55+v*.055+V([0,0,.15]),d*.77+v*.13+V([0,0,.115]),d*.95+v*.20+V([0,0,.20])]
  A=joint('Arm_'+str(j),P[0],'Body');B=joint('Mid_'+str(j),P[2],A);C=joint('Tip_'+str(j),P[3],B)
  def w(t):return W(A,B,S(.12,.58,t)) if t<=.62 else W(B,C,S(.62,.95,t))
  rad=[.113,.105,.077,.045,.002]
  tube(P,rad,skin,w,'petal',18,34,repeat=2)
  path=CubicSpline(np.linspace(0,1,len(P)),V(P),axis=0)
  rr=PchipInterpolator(np.linspace(0,1,len(P)),rad)
  for k in range(6):
   t=.15+.119*k;p=path(t);r=float(rr(t));b=w(t)
   for s in [-1,1]:
    p1=p+v*s*r*.38+V([0,0,-r*.70]);orb(p1,(r*.34,r*.34,r*.13),'ebc9bb',b,'petal',11,8)
 # pearly mantle ridges and small crown rather than a generic sphere
 for j in range(8):
  a=j*tau/8;p=(.19*cos(a),.10+.19*sin(a),.95);q=(.24*cos(a),.10+.24*sin(a),1.10+.045*sin(j))
  plate(p,q,.055,(0,0,.018),'Mantle','c6a0ad','e7d3b8',(cos(a+pi/2),sin(a+pi/2),0),'shell',11,15)
 gem((0,-.19,.90),(.049,.030,.058),'c3efd4','Mantle','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.05*sin(u),0,.05*cos(u));r('Head',.06*sin(u));r('Mantle',.04*sin(u));sc('Mantle',1+.035*sin(u),1+.035*sin(u),1-.025*sin(u));l('Root',0,0,.065*sin(u))
  for j in range(8):
   a=j*tau/8+.17;v=u+j*.8;mag=.23 if k in ['Swim','Jet'] else .10
   r('Arm_'+str(j),mag*cos(a)*sin(v),mag*sin(a)*sin(v),.12*sin(v))
   r('Mid_'+str(j),.24*cos(a)*sin(v-.5),.24*sin(a)*sin(v-.5),.17*sin(v))
   r('Tip_'+str(j),.27*cos(a)*sin(v-.8),.27*sin(a)*sin(v-.8),.20*sin(v))
   if k=='Hide':r('Arm_'+str(j),.16*cos(a)*h,.16*sin(a)*h,.13*sin(v));r('Mid_'+str(j),.52*cos(a)*h,.52*sin(a)*h);r('Tip_'+str(j),.40*cos(a)*h,.40*sin(a)*h)
  if k=='Swim':l('Root',0,-.18*h,.18+.12*sin(u))
  if k=='Jet':l('Root',0,-.38*h,.13*h);sc('Mantle',1-.10*h,1-.10*h,1+.12*h)
  if k=='Reach':r('Arm_6',.18*h,.24*h);r('Mid_6',-.23*h);r('Tip_6',-.38*h)
  if k=='Pulse':sc('Mantle',1+.12*h,1+.12*h,1+.10*h)
 render_anim('VEL_F040_Octolys',[('Idle_Float',3.3),('Swim',1.8),('Jet',1.6),('Hide',2.4),('Reach',2.4),('Pulse',2.9)],anim)
def elephant():
 start();joint('Body',(0,.12,.67),'Root');joint('Chest',(0,-.39,.72),'Body');joint('Head',(0,-.65,.91),'Chest');joint('Trunk',(0,-.85,.78),'Head');joint('TrunkMid',(0,-1.03,.47),'Trunk');joint('TrunkTip',(0,-1.15,.20),'TrunkMid');joint('Tail',(0,.64,.65),'Body')
 def skin(t,a,p):return mix('8298aa','d3c3b9',.18+.53*t+.10*sin(a*7)**2)
 orb((0,.12,.70),(.42,.60,.43),skin,'Body','fur',43,29)
 orb((0,-.31,.73),(.37,.37,.38),skin,'Chest','fur',36,24)
 orb((0,-.67,.92),(.34,.32,.32),skin,'Head','fur',40,27)
 orb((0,-.84,.77),(.23,.18,.18),skin,'Head','fur',28,19)
 pts=[(0,-.82,.79),(0,-.96,.61),(0,-1.05,.44),(0,-1.15,.25),(0,-1.27,.20),(0,-1.36,.29)]
 def wt(t):return W('Trunk','TrunkMid',S(.15,.55,t)) if t<.60 else W('TrunkMid','TrunkTip',S(.60,.97,t))
 tube(pts,[.145,.117,.091,.069,.054,.042],skin,wt,'fur',25,38)
 orb((0,-1.36,.29),(.046,.044,.043),'b5a5a9','TrunkTip','fur',19,14)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.207,-.893,1.00),(.090,.054,.092),'Head','e6eac5')
  orb((s*.023,-1.39,.312),(.018,.012,.015),'786b77','TrunkTip','ink',13,10)
  e=joint('Ear_'+a,(s*.25,-.615,1.0),'Head')
  # concave, padded fan-shaped ear, with an inner warm panel.
  for j in range(5):
   p=(s*.24,-.60,1.03);q=(s*(.58+.04*sin(j)), -.49+.045*j,1.32-.157*j)
   plate(p,q,.145,(0,.032,.018),e,'809bab','c6bbc2',(0,0,1),'fur',12,16)
   plate((s*.28,-.632,.995),(s*(.54+.03*sin(j)),-.526+.04*j,1.23-.13*j),.096,(0,-.025,.016),e,'bc9fab','e5c4bc',(0,0,1),'petal',10,14)
  tube([(s*.16,-.86,.75),(s*.20,-1.01,.72),(s*.22,-1.10,.77)],[.050,.032,.002],'ead8b9','Head','bill',13,18)
  for j,y in enumerate([-.29,.46]):
   le=joint('Leg_'+a+str(j),(s*.26,y,.60),'Chest' if j==0 else 'Body');sh=joint('Shin_'+a+str(j),(s*.29,y+.015,.30),le);ft=joint('Foot_'+a+str(j),(s*.29,y-.02,.11),sh)
   limb([(s*.26,y,.60),(s*.29,y+.012,.46),(s*.29,y+.015,.30)],[.159,.133,.107],skin,le,sh,'fur',19,20)
   limb([(s*.29,y+.015,.30),(s*.29,y,.20),(s*.29,y-.02,.11)],[.107,.11,.13],skin,sh,ft,'fur',18,18)
   orb((s*.29,y-.065,.094),(.16,.18,.085),skin,ft,'fur',24,17)
   for k in range(3):
    orb((s*.29+(k-1)*.075,y-.213,.075),(.043,.029,.045),'ded5c7',ft,'bill',13,11)
  for j in range(5):
   y=-.12+.14*j;z=.99+.06*sin(j*.7);rad=.42*sqrt(max(.1,1-((y-.12)/.60)**2-((z-.70)/.43)**2))
   orb((s*rad*.98,y,z),(.031,.037,.036),'bfe7d2','Chest' if j<1 else 'Body','lume',14,10)
 tube([(0,.64,.65),(0,.80,.52),(0,.88,.37),(.06,.97,.35)],[.055,.046,.032,.011],skin,'Tail','fur',14,23)
 plate((.06,.96,.35),(.11,1.04,.28),.056,(0,0,.015),'Tail','777c91','b2b1ad',(1,0,0),'fur',10,14)
 for j in range(3):gem((0,-.60+.06*j,1.19-.018*j),(.045,.037,.062),'c5e7cc','Head','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.028*sin(u));r('Chest',.035*sin(u));r('Head',.06*sin(u),0,.09*sin(u));r('Trunk',.10*sin(u),0,.06*sin(u));r('TrunkMid',.18*sin(u-.4),0,.11*sin(u-.4));r('TrunkTip',.23*sin(u-.8),0,.14*sin(u-.8));r('Tail',.14*sin(u),0,.21*sin(u));l('Root',0,0,.023*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,0,s*(.42 if k=='Flap' else .14)*sin(u),s*.10*sin(u))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.27 if k=='Walk' else .43 if k=='Trot' else .045
    r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.67*amp*max(v,0));r('Foot_'+a+str(j),.24*amp*v)
  if k=='Drink':r('Head',.14*h);r('Trunk',.24*h);r('TrunkMid',-.28*h);r('TrunkTip',-.54*h)
  if k=='Trumpet':r('Head',-.18*h);r('Trunk',-.45*h);r('TrunkMid',-.40*h);r('TrunkTip',-.30*h)
 render_anim('VEL_F041_Mamelune',[('Idle',3.8),('Walk',1.9),('Trot',1.25),('Flap',2.5),('Drink',3.0),('Trumpet',2.7)],anim)
def chameleon():
 start();joint('Body',(0,.10,.48),'Root');joint('Head',(0,-.38,.66),'Body');joint('Jaw',(0,-.47,.57),'Head');joint('Tongue',(0,-.62,.58),'Jaw')
 def skin(t,a,p):return mix('5d9275','d5d899',.16+.50*t+.17*sin(a*6+t*7)**2)
 orb((0,.09,.48),(.26,.41,.30),skin,'Body','shell',39,26)
 orb((0,-.36,.66),(.24,.25,.22),skin,'Head','shell',36,24)
 orb((0,-.52,.62),(.16,.17,.12),skin,'Head','shell',28,19)
 orb((0,-.53,.555),(.15,.15,.062),'b4c39f','Jaw','shell',27,17)
 line([(-.13,-.61,.59),(0,-.686,.59),(.13,-.61,.59)],.009,'4e796c','Head','ink',8,15)
 # small tongue rests inside mouth; forward extension is a non-combat feeding motion
 tube([(0,-.62,.577),(0,-.64,.577),(0,-.68,.577)],[.030,.025,.017],'cf9fa9','Tongue','petal',11,12)
 for s,a in [(-1,'L'),(1,'R')]:
  b=joint('Eye_'+a,(s*.185,-.416,.75),'Head')
  orb((s*.185,-.416,.75),(.122,.118,.123),skin,b,'shell',29,22)
  eye((s*.185,-.515,.765),(.078,.055,.077),b,'e6efb6')
  orb((s*.063,-.655,.65),(.025,.018,.019),'78917a','Head','ink',14,10)
  for j,y in enumerate([-.22,.30]):
   le=joint('Leg_'+a+str(j),(s*.20,y,.45),'Body');sh=joint('Shin_'+a+str(j),(s*.36,y+.025,.25),le);ft=joint('Foot_'+a+str(j),(s*.42,y-.075,.075),sh)
   limb([(s*.20,y,.45),(s*.28,y+.03,.35),(s*.36,y+.025,.25)],[.083,.062,.047],skin,le,sh,'shell',17,19)
   limb([(s*.36,y+.025,.25),(s*.39,y-.015,.16),(s*.42,y-.075,.075)],[.045,.041,.039],skin,sh,ft,'shell',16,18)
   orb((s*.42,y-.115,.065),(.083,.11,.045),'b9cf9d',ft,'shell',21,15)
   for k in [-1,1]:
    tube([(s*.42+k*.035,y-.135,.073),(s*.42+k*.075,y-.205,.047),(s*.42+k*.052,y-.22,.026)],[.030,.021,.005],'c2d7a3',ft,'shell',11,15)
  for j in range(6):
   y=-.19+j*.105;z=.56+.07*sin(j*.6);rad=.26*sqrt(max(.1,1-((y-.09)/.41)**2-((z-.48)/.30)**2))
   plate((s*rad*.97,y,z),(s*rad*.97,y+.034,z+.085),.040,(s*.016,0,0),'Body','86ba8b','dfdca5',(0,1,0),'shell',9,12)
 # sagittal spiral tail
 pts=[(0,.45,.48),(0,.62,.48),(0,.83,.50),(0,1.02,.68),(0,1.04,.87),(0,.91,.98),(0,.76,.93),(0,.73,.80),(0,.83,.75)]
 for j in range(5):joint('Tail_'+str(j),pts[j*2],'Body' if j==0 else 'Tail_'+str(j-1))
 def wt(t):
  f=t*4;j=min(3,int(f));return W('Tail_'+str(j),'Tail_'+str(j+1),f-j)
 tube(pts,[.114,.10,.080,.060,.043,.031,.023,.013,.002],skin,wt,'shell',23,72,repeat=2)
 for j in range(8):
  y=-.10+.076*j;z=.48+.30*sqrt(max(.14,1-((y-.09)/.41)**2));p=(0,y,z-.025);q=(0,y+.045,z+.095-.035*j/8);plate(p,q,.059,(0,0,.016),'Body','7cb28b','e9d8a0',(1,0,0),'shell',11,14)
 for j in range(4):plate((0,-.43+.06*j,.81),(0,-.39+.08*j,.99-.034*j),.065,(0,0,.018),'Head','6e9c79','e0d6a5',(1,0,0),'shell',12,15)
 gem((0,-.53,.82),(.047,.031,.054),'c5e5ac','Head','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.032*sin(u));r('Head',.06*sin(u),0,.10*sin(u));r('Jaw',.025*sin(u));r('Tongue',.02*sin(u));l('Root',0,0,.02*sin(u))
  for j in range(5):r('Tail_'+str(j),.10*sin(u-.45*j),.07*cos(u-.45*j),.13*sin(u-.35*j))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Eye_'+a,.09*sin(u+s),0,.18*sin(u+s*1.7))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.31 if k=='Walk' else .43 if k=='Climb' else .045;r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.66*amp*max(v,0));r('Foot_'+a+str(j),.26*amp*v)
  if k=='Climb':r('Body',-.26*h);l('Root',0,-.12*h,.24*h)
  if k=='Scan':
   r('Eye_L',.23*sin(u),0,.39*sin(2*u));r('Eye_R',.24*cos(u),0,.43*cos(2*u))
  if k=='Feed':r('Jaw',.31*h);sc('Tongue',1,1+6*h,1);r('Head',.15*h)
  if k=='Curl':r('Tail_1',.20*h);r('Tail_2',.28*h);r('Tail_3',.35*h)
 render_anim('VEL_F042_Camelys',[('Idle',3.7),('Walk',1.6),('Climb',2.2),('Scan',3),('Feed',1.7),('Curl',2.7)],anim)
# Original inhabitant anatomy: a mushroom healer and a river amphibian.
def villager(healer):
 start();sx=1.10 if healer else 1.0;sy=1.0;sz=1.06 if healer else 1.10
 def P(x,y,z):return (x*sx,y*sy,z*sz)
 def R(x,y,z):return (x*sx,y*sy,z*sz)
 def O(p,rad,c,b,mat='fur',n=27,m=17):orb(P(*p),R(*rad),c,b,mat,n,m)
 def T(pts,rad,c,b,mat='fur',n=15,m=19):tube([P(*p) for p in pts],[x*(sx+sy)/2 if isinstance(x,(int,float)) else (x[0]*sx,x[1]*sy) for x in rad],c,b,mat,n,m)
 def B(p,q,w,bend,b,c1,c2,axis=(1,0,0),mat='cloth',n=11,m=15):plate(P(*p),P(*q),w*(sx+sy)/2,P(*bend),b,c1,c2,axis,mat,n,m)
 def J(b,p,parent):return joint(b,P(*p),parent)
 skin='ddd0bb' if healer else '9dbfb0';base='a799ba' if healer else '5d8295';light='dfc8dc' if healer else 'a7c7bc';leather='8f795c';main='c1aa91' if healer else '709f9a';secondary='e5dbc9' if healer else 'c8d9b8'
 mat='fur' if healer else 'shell'
 for b,p,parent in [('Hips',(0,0,.63),'Root'),('Chest',(0,0,.98),'Hips'),('Neck',(0,0,1.21),'Chest'),('Head',(0,-.015,1.44),'Neck'),('Jaw',(0,-.09,1.35),'Head'),('Bag',(0,.18,.88),'Chest')]:J(b,p,parent)
 def fabric(t,a,p):return mix(base,light,.17+.5*t+.08*sin(a*6))
 T([(0,0,.60),(0,0,.77),(0,0,1.04),(0,0,1.17)],[(.21,.145),(.19,.14),(.24,.16),(.134,.105)],fabric,lambda t:W('Hips','Chest',S(.28,.70,t)),'cloth',30,26)
 O((0,0,.64),(.21,.15,.14),base,'Hips','cloth',26,17)
 T([(0,0,1.17),(0,0,1.29),(0,-.015,1.39)],[.092,.087,.114],skin,'Neck',mat,19,20)
 O((0,-.015,1.46),(.235,.205,.245),lambda t,a,p:mix(main,secondary,.24+.48*t+.07*sin(a*6)),'Head',mat,36,23)
 O((0,-.172,1.39),(.15,.105,.099),skin,'Jaw',mat,27,19)
 O((0,-.266,1.45),(.043,.030,.038),main,'Head',mat,18,12)
 line([P(-.073,-.247,1.365),P(0,-.279,1.35),P(.073,-.247,1.365)],.010,'86746e' if healer else '527b78','Jaw','ink',7,12)
 for s,a in [(-1,'L'),(1,'R')]:
  eye(P(s*.12,-.184,1.51),R(.078,.049,.079),'Head','f0e2c7' if healer else 'e3f2d5')
  T([(s*.042,-.187,1.58),(s*.12,-.205,1.59),(s*.19,-.16,1.55)],[.022,.028,.012],secondary,'Head',mat,10,14)
  e=J('Ear_'+a,(s*.19,0,1.53),'Head')
  if healer:
   for j in range(3):
    B((s*.18,.01,1.52-.055*j),(s*(.27+.02*j),.075,1.49-.09*j),.066,(0,.015,.013),e,'cda9af','ecd1be',(0,0,1),'petal',11,15)
  else:
   for j in range(4):
    p=(s*.19,.01+.015*j,1.46+.039*j);q=(s*(.31+.024*j),.10+.025*j,1.46+.084*j);B(p,q,.056,(0,.02,.02),e,'6ca4a2','c7d8b7',(0,1,0),'wing',11,15)
   for j in range(3):B((s*.20,-.085,1.46-.042*j),(s*.24,.02,1.43-.052*j),.028,(0,-.01,0),'Head','5d938e','c3d6af',(0,1,0),'shell',9,12)
  ar=J('Arm_'+a,(s*.23,0,1.10),'Chest');el=J('Forearm_'+a,(s*.33,-.015,.87),ar);ha=J('Hand_'+a,(s*.37,-.055,.66),el)
  T([(s*.23,0,1.10),(s*.30,-.004,.98),(s*.33,-.015,.87)],[.105,.081,.063],fabric,lambda t:W(ar,el,S(.35,.76,t)),'cloth',17,19)
  T([(s*.33,-.015,.87),(s*.35,-.037,.76),(s*.37,-.055,.66)],[.067,.064,.048],skin,lambda t:W(el,ha,S(.35,.72,t)),mat,16,18)
  O((s*.37,-.059,.63),(.071,.061,.077),skin,ha,mat,23,16)
  for j in range(3):
   x=s*.37+(j-1)*.037;T([(x,-.078,.61),(x,-.10,.55),(x+s*.008,-.11,.54)],[.026,.022,.008],skin,ha,mat,9,12)
  T([(s*.31,-.073,.65),(s*.30,-.11,.61),(s*.31,-.14,.59)],[.029,.025,.007],skin,ha,mat,10,12)
  band(P(s*.35,-.038,.79),.069*(sx+sy)/2,.016,'c6af8a',el,'leather','z',23,8)
  le=J('Leg_'+a,(s*.115,0,.60),'Hips');kn=J('Shin_'+a,(s*.14,.013,.34),le);ft=J('Foot_'+a,(s*.15,-.02,.105),kn)
  T([(s*.115,0,.60),(s*.13,.009,.46),(s*.14,.013,.34)],[.101,.084,.069],base,lambda t:W(le,kn,S(.36,.73,t)),'cloth',17,18)
  T([(s*.14,.013,.34),(s*.15,.00,.23),(s*.15,-.02,.105)],[.071,.068,.071],leather if healer else skin,lambda t:W(kn,ft,S(.35,.72,t)),'leather' if healer else 'shell',17,18)
  if healer:
   O((s*.15,-.085,.07),(.10,.145,.067),leather,ft,'leather',23,17);O((s*.15,-.083,.026),(.105,.15,.025),'786754',ft,'leather',20,13)
   band(P(s*.15,0,.25),.074*(sx+sy)/2,.016,'bfa587',kn,'leather','z',22,8)
  else:
   O((s*.15,-.085,.065),(.115,.19,.057),skin,ft,'shell',25,17)
   for j in [-1,0,1]:T([(s*.15+j*.055,-.15,.072),(s*.15+j*.076,-.26,.043),(s*.15+j*.073,-.29,.025)],[.038,.030,.007],skin,ft,'shell',10,13)
 band(P(0,0,.77),.207*sx,.024,leather,'Hips','leather','z',34,9,ratio=.74*sy/sx)
 O((0,-.167,.77),(.061,.027,.049),'c6b28a','Hips','bronze',19,14);gem(P(0,-.196,.77),R(.024,.017,.031),'cbe4ad','Hips','lume')
 if healer:
  # entire living mushroom cap seated on head; non-human skin, skirt and luminous pouch
  cap=J('Cap',(0,0,1.65),'Head')
  def capfn(u,t):
   a=u*tau;rr=.44*sin(pi*.5*t)**.82;z=1.96-.32*t+.028*sin(6*a)*t
   return P(rr*cos(a),rr*sin(a),z),mix('aa648c','e4b6a5',.25+.51*(1-t)+.13*sin(a*4)**2),(u,t),cap
  gs['petal'].grid(48,27,capfn,True,True)
  O((0,0,1.638),(.436,.438,.046),'e6c6ab',cap,'petal',38,18)
  for j in range(18):
   a=j*2.399;rad=.06+.32*j/18;z=1.96-.32*(2/pi*asin((rad/.44)**(1/.82)))+.018*sin(6*a)+.014
   O((rad*cos(a),rad*sin(a),z),(.034,.031,.013),'f4dfc6',cap,'petal',13,10)
  for j in range(12):
   a=j*tau/12;p=(.17*cos(a),.17*sin(a),1.63);q=(.43*cos(a),.43*sin(a),1.63+.026*sin(6*a))
   line([P(*p),P(*((V(p)+V(q))*.5)),P(*q)],.009,'d5b9ab',cap,'trim',7,12)
  # draped robe from waist: shaped skirt lobes, never fused to moving legs
  for j in range(8):
   a=j*tau/8;p=(.19*cos(a),.145*sin(a),.77);q=(.27*cos(a),.213*sin(a),.37+.027*sin(j))
   B(p,q,.112,(0,.0,.02),'Hips','9183a4','d0b6d2',(cos(a+pi/2),sin(a+pi/2),0),'dress',13,19)
  for s,a in [(-1,'L'),(1,'R')]:
   B((s*.055,-.09,1.16),(s*.25,.005,1.00),.11,(0,-.035,.02),'Chest','c4b5a1','ead7b9',(0,1,0),'cloth',13,17)
   T([(s*.12,-.10,1.11),(s*.09,-.17,.98),(s*.12,-.15,.84)],[.024,.023,.022],leather,'Chest','leather',10,17)
  O((.24,.06,.80),(.13,.11,.15),'b5a079','Bag','leather',23,17)
  B((.15,-.015,.92),(.32,-.03,.79),.085,(0,-.02,0),'Bag','baa77f','e0c49c',(1,0,0),'leather',13,17)
  # little remedy vial carried on the hip, affixed to the bag
  O((-.18,-.045,.74),(.069,.065,.11),'b7dfca','Hips','shell',21,16)
  band(P(-.18,-.045,.82),.061,.014,'b4a07d','Hips','bronze','z',20,8)
  gem(P(-.18,-.045,.87),R(.038,.037,.048),'d7edb5','Hips','lume')
  gem(P(0,-.15,1.175),R(.045,.028,.061),'dce7b4','Chest','lume')
 else:
  # Amphibian boatman. Cut vest, webbed feet, dorsal fins and paddle.
  for s,a in [(-1,'L'),(1,'R')]:
   B((s*.025,-.155,1.14),(s*.16,-.16,.76),.10,(0,-.025,0),'Chest','547b8d','b6c4ac',(1,0,0),'cloth',15,20)
   T([(s*.18,-.08,1.10),(s*.11,-.16,.99),(s*.12,-.15,.81)],[.021,.023,.022],leather,'Chest','leather',10,16)
  f=J('Crest',(0,.05,1.64),'Head')
  for j in range(5):
   B((0,-.015+.05*j,1.66),(0,.04+.08*j,1.87-.045*j),.064,(0,0,.023),f,'5d9798','b7d5b9',(1,0,0),'wing',12,17)
  for j in range(4):
   p=(0,.13,.98-.08*j);q=(0,.28,.96-.075*j)
   B(p,q,.057,(0,.025,.02),'Chest','5a8b8d','bed2b1',(1,0,0),'wing',10,14)
  O((-.23,.06,.82),(.12,.10,.15),'bca780','Bag','leather',23,16)
  B((-.15,-.02,.92),(-.32,-.02,.81),.085,(0,-.024,0),'Bag','b5a17b','d9c39b',(1,0,0),'leather',12,16)
  # fishing/rowing paddle, blade integrated into the hand's rig
  T([(.37,-.065,.07),(.37,-.065,.40),(.37,-.065,.67),(.37,-.065,1.25)],[.022,.027,.029,.023],'a38b67','Hand_R','wood',15,29)
  B((.37,-.065,.44),(.37,-.065,.025),.126,(0,.021,0),'Hand_R','927e60','d7bc91',(1,0,0),'wood',17,23)
  for j in range(2):band(P(.37,-.065,.65+.033*j),.032,.009,'b2a57c','Hand_R','bronze','z',18,8)
  gem(P(0,-.17,1.15),R(.043,.026,.057),'d1ebbc','Chest','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Hips',.025*sin(u));r('Chest',.035*sin(u),.028*sin(u),.04*sin(u));r('Neck',.025*sin(u));r('Head',.055*sin(u),0,.12*sin(u));r('Jaw',.024*sin(u));r('Bag',.04*sin(u));l('Root',0,0,.014*sin(u))
  r('Cap' if healer else 'Crest',.026*sin(u),.035*cos(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.07*sin(u+s));v=sin(u+s*pi/2);amp=.32 if k=='Walk' else .51 if k=='Run' else .04
   r('Leg_'+a,amp*v);r('Shin_'+a,-.62*amp*max(v,0));r('Foot_'+a,.26*amp*v)
   r('Arm_'+a,-(.75 if healer or a=='L' else .21)*amp*v,s*.045*sin(u));r('Forearm_'+a,.10*sin(u));r('Hand_'+a,.06*sin(u))
  if k=='Talk':r('Jaw',.14*abs(sin(4*u))*h);r('Head',.12*sin(u));r('Forearm_L',-.55*h,.12*sin(u));r('Arm_L',-.23*h)
  if k=='Wave':r('Arm_L',-.32*h,-.72*h);r('Forearm_L',-1*h,.15*sin(3*u)*h);r('Hand_L',0,.31*sin(4*u)*h)
  if k=='Point':r('Arm_L',-.85*h,-.22*h);r('Forearm_L',-.31*h);r('Head',0,0,.25*h)
  if k=='Give':r('Arm_L',-.65*h);r('Forearm_L',-.54*h);r('Hand_L',-.21*h)
  if k=='Work':r('Chest',.20*h);r('Head',.22*h);r('Arm_R',-.40*h+.15*sin(3*u)*h);r('Forearm_R',-.61*h+.20*sin(4*u)*h)
  if k=='Rest':l('Root',0,0,-.16*h);r('Leg_L',-.54*h);r('Leg_R',-.54*h);r('Shin_L',.78*h);r('Shin_R',.78*h);r('Chest',.12*h)
  if k=='Look_Around':r('Head',.07*sin(u),0,.48*sin(u));r('Chest',0,0,.12*sin(u))
  if k=='Celebrate':r('Arm_L',-.55*h,-.85*h);r('Forearm_L',-.73*h);l('Root',0,0,.13*h)
 name='VEL_P005_Sorella' if healer else 'VEL_P006_Ondar'
 render_anim(name,[('Idle',4.0),('Walk',1.7),('Run',1.15),('Talk',3.1),('Wave',2.4),('Point',2.3),('Give',2.6),('Work',3.3),('Rest',3.5),('Look_Around',3.4),('Celebrate',2.5)],anim)
_grid=Group.grid
def mobile_grid(self,n,m,fn,rev=False,loop=False):
 return _grid(self,max(7,round(n*.74)) if n>8 else n,max(6,round(m*.74)) if m>7 else m,fn,rev,loop)
if __name__=='__main__':
 for name in sys.argv[1:] or ['octopus','elephant','chameleon','healer','boatman']:
  Group.grid=mobile_grid
  if name in ['healer','boatman']:villager(name=='healer')
  else:globals()[name]()
