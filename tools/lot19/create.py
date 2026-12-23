"""Last three original fauna for VELUMI: wild forest boar, ringtail and owl."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lot02'))
from create import *
M.update({'horn':('Ivoire patiné',.67,0,'stone',None),'plume':('Plumes fines',.82,0,'wing',None),'lume':('Sève enchantée',.44,.0,None,[.13,.37,.22])})
def tapered(p,q,w,bend,b,c1,c2,mat='fur',axis=(1,0,0),n=12,m=16):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  a=tau*u;f=sin(pi*t)**.69;pos=p+d*t+bend*sin(pi*t)+ax*cos(a)*w*f+no*sin(a)*w*f*.22
  return pos,mix(c1,c2,.20+.57*t+.16*abs(cos(a))),(u,t),b(t) if callable(b) else b
 gs[mat].grid(n,m,fn,False,True)
def legset(prefix,points,rads,skin,parent,feet='paw'):
 # smooth anatomical articulation: knee, hock, distal foot
 for s,a in [(-1,'L'),(1,'R')]:
  for j,(P0,R) in enumerate(zip(points,rads)):
   P=[(s*x,y,z) for x,y,z in P0];A=joint('Leg_'+a+str(j),P[0],parent[j]);B=joint('Shin_'+a+str(j),P[1],A);F=joint('Foot_'+a+str(j),P[2],B)
   limb(P[:2]+[P[2]],R[:3],skin,A,B,'fur',19,21)
   rr=R[2];x,y,z=P[2];orb((x,y-.035,z),(rr*1.12,rr*1.5,rr*.83),'493c35' if feet=='hoof' else '55534a',F,'horn' if feet=='hoof' else 'fur',19,13)
   n=2 if feet=='hoof' else 4
   for k in range(n):
    xx=x+(k-(n-1)/2)*rr*.49
    orb((xx,y-rr*1.04,z-rr*.22),(rr*.31,rr*.36,rr*.60),'655c4d',F,'horn',12,9)
def walk_anim(k,t,r,l,sc,amp0=.38):
 u=t*tau;h=sin(pi*t)**2
 for s,a in [(-1,'L'),(1,'R')]:
  for j in range(2):
   v=sin(u+s*pi/2+j*pi);amp=amp0 if k=='Walk' else amp0*1.50 if k=='Run' else .035
   r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.55*amp*max(v,0));r('Foot_'+a+str(j),.25*amp*v)
  r('Ear_'+a,.12*sin(u+s),0,.05*sin(u+s))
 r('Body',.035*sin(u),0,.025*cos(u));r('Chest',.03*sin(u));r('Head',.055*sin(u),0,.10*sin(u));r('Tail',.11*sin(u),0,.20*sin(u));l('Root',0,0,.026*sin(u) if k!='Run' else .05*sin(2*u))
def boar():
 start();joint('Body',(0,.10,.53),'Root');joint('Chest',(0,-.31,.59),'Body');joint('Head',(0,-.61,.64),'Chest');joint('Jaw',(0,-.74,.47),'Head');joint('Tail',(0,.67,.53),'Body')
 def skin(t,a,p):return mix('4b3b32','a38a6e',.17+.54*t+.14*sin(a*8+t*4)**2)
 orb((0,.12,.58),(.35,.56,.35),skin,'Body','fur',42,29);orb((0,-.30,.59),(.34,.32,.38),skin,'Chest','fur',35,26)
 tube([(0,-.48,.67),(0,-.66,.66),(0,-.88,.58),(0,-1.05,.51)],[(.26,.27),(.24,.23),(.18,.15),(.135,.10)],skin,'Head','fur',27,28)
 orb((0,-1.06,.51),(.145,.055,.10),'9c8274','Head','fur',28,18)
 for s,a in [(-1,'L'),(1,'R')]:
  orb((s*.062,-1.105,.54),(.035,.013,.024),'372b29','Head','ink',13,9)
  eye((s*.176,-.83,.705),(.066,.043,.071),'Head','a99258')
  ear=joint('Ear_'+a,(s*.18,-.56,.84),'Head')
  tapered((s*.18,-.56,.84),(s*.34,-.49,1.14),.12,(0,-.025,.01),ear,'665244','b79e83','fur',(0,1,0))
  tapered((s*.18,-.60,.865),(s*.30,-.54,1.095),.072,(0,-.02,0),ear,'997a70','c5a79a','fur',(0,1,0))
  tube([(s*.072,-.94,.45),(s*.19,-.98,.43),(s*.25,-.94,.53),(s*.26,-.88,.64)],[.046,.043,.026,.004],'e0cba3','Jaw','horn',14,21)
  for j in range(5):gem((s*.307,-.16+.13*j,.70+.05*sin(j)),(.023,.037,.026),'94c2a0','Chest' if j<2 else 'Body','lume')
 orb((0,-.88,.45),(.16,.18,.064),'59453d','Jaw','fur',25,16)
 legset('boar',[
  [(.22,-.31,.50),(.23,-.33,.27),(.24,-.39,.085)],
  [(.23,.48,.48),(.26,.55,.26),(.25,.48,.085)]],[[.14,.11,.075],[.16,.11,.075]],skin,['Chest','Body'],'hoof')
 for j in range(19):
  y=-.34+j*.052;p=(0,y,.88+.07*sin(j*.26));q=(.015*sin(j),y+.08,1.04+.095*sin(j*.27))
  tapered(p,q,.055,(0,.02,0),'Chest' if j<6 else 'Body','49382e','977d58','fur',(1,0,0),8,12)
 tube([(0,.64,.59),(0,.80,.62),(.09,.89,.73),(.04,.94,.79)],[.045,.031,.023,.009],skin,'Tail','fur',12,22)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;walk_anim(k,t,r,l,sc,.34)
  if k=='Forage':r('Head',.52*h);r('Chest',.15*h);r('Jaw',.12*abs(sin(4*u))*h)
  if k=='Snort':r('Head',-.18*h);r('Jaw',.23*h);r('Tail',.27*sin(4*u)*h)
  if k=='Rest':l('Root',0,0,-.17*h);r('Leg_L0',-.53*h);r('Leg_R0',-.53*h);r('Shin_L0',.65*h);r('Shin_R0',.65*h)
  if k=='Alert':r('Head',-.21*h,0,.24*sin(u)*h);r('Ear_L',-.24*h);r('Ear_R',-.24*h)
 render_anim('VEL_F043_Bourrune',[('Idle',3.3),('Walk',1.8),('Run',1.1),('Forage',3.5),('Snort',1.5),('Rest',3.4),('Alert',2.4)],anim)
def raccoon():
 start();joint('Body',(0,.12,.43),'Root');joint('Chest',(0,-.27,.46),'Body');joint('Head',(0,-.52,.62),'Chest');joint('Tail',(0,.51,.47),'Body');joint('TailMid',(0,.84,.52),'Tail');joint('TailTip',(0,1.15,.62),'TailMid')
 def skin(t,a,p):return mix('53504a','c8c0af',.22+.50*t+.18*sin(a*7)**2)
 orb((0,.12,.45),(.23,.39,.255),skin,'Body','fur',39,26);orb((0,-.24,.47),(.23,.27,.25),skin,'Chest','fur',35,24)
 orb((0,-.51,.64),(.27,.26,.23),skin,'Head','fur',39,26);orb((0,-.714,.555),(.15,.16,.12),'dfd5bb','Head','fur',29,19);orb((0,-.858,.575),(.067,.043,.043),'292b2d','Head','ink',20,13)
 for s,a in [(-1,'L'),(1,'R')]:
  orb((s*.15,-.675,.665),(.145,.078,.099),'34363a','Head','fur',28,17);eye((s*.15,-.742,.682),(.075,.044,.077),'Head','d7b974')
  e=joint('Ear_'+a,(s*.17,-.44,.79),'Head');orb((s*.214,-.45,.875),(.105,.066,.132),skin,e,'fur',24,18);orb((s*.216,-.502,.881),(.070,.021,.085),'ac9a91',e,'fur',20,13)
  for j in range(3):ruff((s*.21,-.51,.60+.06*j),(s*(.33+.025*j),-.40,.56+.064*j),.055,'Head','75726a','cabdaa')
  for j in range(3):tube([(s*.072,-.81,.57),(s*.19,-.815,.58+j*.016),(s*.29,-.77,.57+j*.028)],[.004,.003,.001],'dfd3b9','Head','horn',7,9)
 legset('raccoon',[
  [(.16,-.26,.38),(.17,-.31,.23),(.17,-.36,.06)],
  [(.17,.37,.39),(.19,.42,.24),(.19,.36,.065)]],[[.10,.078,.052],[.12,.08,.056]],skin,['Chest','Body'])
 P=[(0,.49,.48),(0,.69,.50),(0,.86,.54),(.02,1.05,.60),(.05,1.24,.66),(.07,1.39,.67)]
 def tc(t,a,p):return mix('44474a','b9b3a5',.25+.70*(.5+.5*cos(t*tau*5))**2)
 def tw(t):return W('Tail','TailMid',S(.15,.54,t)) if t<.58 else W('TailMid','TailTip',S(.58,.98,t))
 tube(P,[.11,.15,.152,.13,.08,.004],tc,tw,'fur',27,42,repeat=2)
 gem((0,-.639,.852),(.032,.026,.043),'99d4ab','Head','lume')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;walk_anim(k,t,r,l,sc,.48)
  r('TailMid',.12*sin(u-.4),0,.25*sin(u-.5));r('TailTip',.19*sin(u-.7),0,.30*sin(u-.9))
  if k=='Investigate':r('Head',.29*h,0,.32*sin(u)*h);r('Chest',.07*h)
  if k=='Wash':r('Leg_L0',-.35*h);r('Leg_R0',-.35*h);r('Shin_L0',-.65*h+.15*sin(u*4)*h);r('Shin_R0',-.65*h-.15*sin(u*4)*h);r('Head',.18*h)
  if k=='Jump':l('Root',0,0,.27*h);r('Leg_L1',-.44*h);r('Leg_R1',-.44*h);r('Leg_L0',.38*h);r('Leg_R0',.38*h)
  if k=='Sleep':l('Root',0,0,-.12*h);r('Chest',.20*h);r('Head',.25*h);r('Tail',0,0,.35*h)
 render_anim('VEL_F044_Racelune',[('Idle',3.5),('Walk',1.5),('Run',.95),('Investigate',2.9),('Wash',3.2),('Jump',1.2),('Sleep',4)],anim)
def owl():
 start();joint('Body',(0,.02,.57),'Root');joint('Neck',(0,-.06,.82),'Body');joint('Head',(0,-.12,1.04),'Neck');joint('Tail',(0,.24,.46),'Body')
 def plum(t,a,p):return mix('645044','d7c6a9',.18+.58*t+.14*sin(a*9+t*8)**2)
 orb((0,.015,.61),(.27,.245,.35),plum,'Body','plume',40,27);orb((0,-.13,1.01),(.303,.278,.27),plum,'Head','plume',42,27)
 orb((0,-.20,.60),(.21,.105,.27),'e3dabe','Body','plume',32,24)
 for s,a in [(-1,'L'),(1,'R')]:
  orb((s*.128,-.353,1.035),(.154,.085,.155),'d9ceb5','Head','plume',31,23)
  orb((s*.126,-.421,1.042),(.102,.035,.108),'58493a','Head','fur',24,17)
  eye((s*.126,-.452,1.043),(.074,.042,.080),'Head','e7c86d')
  e=joint('Tuft_'+a,(s*.19,-.12,1.17),'Head');tapered((s*.18,-.11,1.15),(s*.265,-.04,1.38),.083,(0,.015,.01),e,'755a43','c3b294','plume',(1,0,0))
  for j in range(7):
   ang=j*2.399;yy=-.224+.012*sin(ang);x=s*(.038+.055*(j%3));z=.44+.062*j
   tapered((x,yy,z+.055),(x+s*.021,yy-.02,z-.023),.036,(0,-.012,0),'Body','aa9176','665147','plume',(1,0,0),7,8)
  # wing spread at rest partially folded, segmented feather fans
  A=joint('Wing_'+a,(s*.20,.015,.76),'Body');B=joint('WingMid_'+a,(s*.50,.06,.66),A);T=joint('WingTip_'+a,(s*.75,.10,.54),B)
  tapered((s*.20,0,.76),(s*.76,.11,.55),.18,(0,.065,.035),lambda t: A if t<.45 else B,'786047','b6a281','plume',(0,1,0),18,23)
  for j in range(8):
   x=s*(.33+j*.061);p=(x,.04+.02*j,.69-.019*j);q=(s*(.48+j*.065),.24+.023*j,.39-.014*j);bn=A if j<2 else B if j<6 else T
   tapered(p,q,.063,(0,.02,.014),bn,'8a7057','c3b192','plume',(1,0,0),11,17)
  for j in range(3):
   rockp=(s*.18,.16,.81-j*.08);gem(rockp,(.025,.026,.030),'9fbf91','Body','lume')
  leg=joint('Leg_'+a,(s*.115,-.035,.38),'Body');ft=joint('Foot_'+a,(s*.115,-.04,.10),leg)
  tube([(s*.115,-.035,.38),(s*.13,-.04,.22),(s*.13,-.05,.09)],[.046,.033,.031],'aa8d64',leg,'horn',12,15)
  for j in range(3):
   x=s*.13+(j-1)*.041;tube([(x,-.045,.10),(x,-.13,.067),(x,-.19,.049),(x,-.21,.025)],[.027,.023,.013,.003],'c9af7c',ft,'horn',9,11)
 tube([(0,-.35,.96),(0,-.47,.96),(0,-.48,.89)],[.065,.047,.004],'c0a463','Head','horn',15,15)
 for j in range(7):tapered(((j-3)*.035,.23,.47),((j-3)*.067,.51,.275),.047,(0,.03,.013),'Tail','816a53','c5b393','plume',(1,0,0),10,14)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u));r('Neck',.07*sin(u));r('Head',.06*sin(u),0,.23*sin(u));r('Tail',.08*sin(u));l('Root',0,0,.012*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   # wing rotation around forward-axis: full wings while flying, fold near body at rest.
   r('Wing_'+a,0,s*(.63+.055*sin(u+s)));r('WingMid_'+a,.06*sin(u),s*.32);r('WingTip_'+a,0,s*.14)
   r('Tuft_'+a,.07*sin(u+s));r('Leg_'+a,.025*sin(u));r('Foot_'+a,.035*sin(u))
   if k in ['Fly','Take_Off','Land']:
    m=1.0 if k=='Fly' else h;r('Wing_'+a,0,s*(.65*(1-m)+m*.64*sin(2*u)));r('WingMid_'+a,0,s*(.32*(1-m)+m*.31*sin(2*u-.5)));r('WingTip_'+a,0,s*.26*m*sin(2*u-.85));r('Leg_'+a,-.27*m)
  if k=='Fly':l('Root',0,0,.16+.075*cos(2*u))
  if k=='Take_Off':l('Root',0,0,.40*h)
  if k=='Land':l('Root',0,0,.24*h);r('Body',.14*h)
  if k=='Look_Around':r('Head',.05*sin(u),0,1.05*sin(u))
  if k=='Hoot':r('Head',-.14*h);sc('Body',1+.09*h,1+.07*h,1+.03*h)
  if k=='Hop':l('Root',0,0,.13*h)
 render_anim('VEL_F045_Chouelune',[('Idle_Perch',3.2),('Fly',1.6),('Take_Off',2.0),('Land',2.1),('Look_Around',3.5),('Hoot',2.4),('Hop',1.1)],anim)
if __name__=='__main__':
 for k in sys.argv[1:] or ['boar','raccoon','owl']:globals()[k]()
