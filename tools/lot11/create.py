"""VELUMI lot 11 — Archipel des Nuages. Original skinned game assets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'skin':('Peau végétale',.69,.02,'scale',None),'plume':('Fibre végétale',.63,.02,'leaf',None),'cloud':('Quartz nuageux',.68,.04,'stone',None),'gold':('Laiton céleste',.35,.45,'stone',None),'glow':('Lumière du vent',.25,.04,None,[.37,.85,.66]),'wool':('Laine brumeuse',.85,0,'fur',None),'sail':('Toile de graines',.56,0,'wing',None)})
def leafsolid(p,q,w,bend,a,b,c1,c2,axis=(1,0,0),n=11,m=14,mat='plume'):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def pos(u,t):
  w0=sin(pi*t)**.68;v=u*tau;return p+d*t+bend*sin(pi*t)+ax*cos(v)*w0*w+no*sin(v)*w0*w*.19
 def fn(u,t):return pos(u,t),mix(c1,c2,.55*t+.10*cos(t*37)+.19*abs(cos(u*tau))),(u,t),W(a,b,S(.22,.80,t))
 gs[mat].grid(n,m,fn,False,True)
 line([pos(.25,t)+no*.002 for t in [.015,.20,.45,.72,.92]],w*.043,mix(c1,c2,.55),a,'trim',6,11)
def dragon():
 start();joint('Body',(0,.30,1.30),'Root');joint('Chest',(0,-.55,1.53),'Body');joint('Neck',(0,-.96,1.85),'Chest');joint('Head',(0,-1.35,2.25),'Neck');joint('Jaw',(0,-1.52,2.04),'Head');joint('Tail',(0,1.11,1.13),'Body');joint('Tail2',(0,1.85,1.12),'Tail');joint('Tail3',(.13,2.62,1.40),'Tail2');joint('Tail4',(.43,3.20,1.68),'Tail3')
 def skin(t,a,p):return mix('326b59','a1bf88',.13+.48*t+.12*sin(6*a+4*t)**2)
 orb((0,.24,1.34),(.66,1.02,.52),skin,'Body','skin',44,27)
 orb((0,-.56,1.53),(.61,.70,.59),skin,'Chest','skin',42,27)
 orb((0,-.65,1.29),(.46,.51,.34),'c1cf9e','Chest','skin',34,22)
 limb([(0,-.75,1.52),(0,-.91,1.86),(0,-1.19,2.14),(0,-1.35,2.25)],[.39,.33,.28,.30],skin,'Neck','Head','skin',26,28)
 orb((0,-1.34,2.27),(.51,.52,.43),skin,'Head','skin',43,27)
 orb((0,-1.72,2.15),(.39,.39,.20),'a9be8d','Head','skin',34,23)
 orb((0,-1.72,1.99),(.36,.34,.11),'869a76','Jaw','skin',32,20)
 orb((0,-1.95,2.045),(.32,.13,.06),'31463a','Head','ink',28,16)
 P=[(0,.98,1.25),(0,1.55,1.14),(0,2.02,1.17),(.10,2.50,1.37),(.27,2.91,1.51),(.50,3.32,1.74),(.76,3.69,2.04)]
 def tw(t):
  p=t*4;i=min(3,int(p));B=['Body','Tail','Tail2','Tail3','Tail4'];return W(B[i],B[i+1],p-i)
 tube(P,[.39,.31,.23,.17,.12,.08,.008],skin,tw,'skin',26,46,repeat=2)
 for j in range(7):
  t=.08+.12*j;p=CubicSpline(np.linspace(0,1,len(P)),V(P),axis=0)(t);bb=['Tail','Tail2','Tail3','Tail4'][min(3,int(t*4))]
  leafsolid(p+V([0,0,.24*(1-t)+.025]),p+V([0,.20,.49*(1-t)+.18]),.095*(1-t)+.04,(0,.02,.025),bb,bb,'4f8358','c5db9f')
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.31,-1.68,2.39),(.16,.085,.16),'Head','e4ffb9')
  tube([(s*.15,-1.71,2.53),(s*.31,-1.76,2.58),(s*.48,-1.49,2.52)],[.04,.105,.032],'42684e','Head','bark',17,17)
  orb((s*.135,-2.085,2.18),(.043,.024,.027),'3b5549','Head','ink',16,11)
  horn=joint('Horn_'+a,(s*.35,-1.15,2.52),'Head')
  Q=[(s*.34,-1.15,2.52),(s*.52,-.96,2.76),(s*.61,-.77,3.04),(s*.53,-.55,3.17)]
  tube(Q,[.115,.086,.055,.003],lambda t,a,p:mix('735c41','b8a86d',t),horn,'bark',20,25)
  for j in range(3):
   p=V(Q[1])+V([s*.025*j,.06*j,.10*j]);q=p+V([s*(.19+.03*j),.06,.15]);leafsolid(p,q,.07,(0,.02,.02),horn,horn,'477d52','bad992',(0,1,0),9,12)
  for j in range(3):leafsolid((s*(.32+.045*j),-1.22+.12*j,2.23),(s*(.62+.04*j),-.90+.15*j,2.15+.09*j),.10,(0,.025,.03),'Head','Head','60966d','b8d39b',(0,0,1),11,12)
  # massive leaf membranes spanning three hinged wing sections
  w=joint('Wing_'+a,(s*.43,-.23,1.77),'Chest');m=joint('WingMid_'+a,(s*1.35,-.11,2.08),w);tip=joint('WingTip_'+a,(s*2.35,.11,2.19),m)
  path=[(s*.43,-.23,1.77),(s*.86,-.18,1.99),(s*1.35,-.11,2.08),(s*1.9,.02,2.20),(s*2.41,.11,2.19)]
  tube(path,[.145,.122,.091,.058,.020],'8b9368',lambda t:W(w,m,S(.18,.58,t)) if t<.65 else W(m,tip,S(.65,.97,t)),'bark',22,28)
  # Seven overlapping leaf blades form broad swept silhouette
  for j in range(8):
   f=j/7;x=.47+1.90*f;y=-.19+.30*f;z=1.79+.41*f
   q=(s*(x+.27+.48*f),y+1.35-.64*f,z-.24+.24*f)
   p=(s*x,y,z);bb=w if f<.42 else m if f<.76 else tip;bn=m if f<.42 else tip
   leafsolid(p,q,.23*(1-.25*f),(s*.05,.09,.13),bb,bn,'377958','b6cf80',(0,1,0),16,18)
  for j in range(6):
   f=j/5;p=(s*(.50+1.75*f),-.19+.29*f,1.90+.35*f);q=(s*(.82+1.90*f),.22+.12*f,1.99+.39*f)
   leafsolid(p,q,.14,(0,.055,.06),w if f<.45 else m,m if f<.45 else tip,'6b9b66','d0dca1',(0,1,0),11,14)
  # clawed feet; front and rear articulated separately
  for j,y in enumerate([-.61,.67]):
   le=joint('Leg_'+a+str(j),(s*.48,y,1.31),'Chest' if not j else 'Body');sh=joint('Shin_'+a+str(j),(s*.74,y+.10,.64),le);ft=joint('Foot_'+a+str(j),(s*.87,y-.16,.23),sh)
   if j:orb((s*.60,y,1.11),(.27,.34,.29),skin,le,'skin',31,20)
   limb([(s*.48,y,1.31),(s*.66,y+.10,.96),(s*.74,y+.10,.64)],[.19,.17,.12],skin,le,sh,'skin',18,22)
   limb([(s*.74,y+.10,.64),(s*.84,y-.04,.38),(s*.87,y-.16,.23)],[.12,.10,.08],skin,sh,ft,'skin',18,18)
   orb((s*.87,y-.22,.19),(.17,.21,.115),'71926e',ft,'skin',24,16)
   for k in range(3):
    x=s*.87+(k-1)*.095;tube([(x,y-.27,.19),(x,y-.48,.16),(x+(k-1)*.025,y-.58,.10)],[.052,.04,.004],'d7cc96',ft,'bark',12,13)
  for j in range(6):
   y=-.65+.26*j;z=1.69+.08*sin(j);bb='Chest' if y<-.10 else 'Body'
   leafsolid((s*.47,y,z),(s*.76,y+.20,z+.22),.118,(0,.02,.025),bb,bb,'537b50','a4c481',(0,1,0),10,12)
 for j in range(7):
  y=-1.05+.28*j;z=2.18-.14*j if j<3 else 1.86;b='Neck' if j<2 else 'Chest' if j<4 else 'Body'
  leafsolid((0,y,z),(0,y+.14,z+.30),.13,(0,.018,.02),b,b,'4f865a','becd83',(1,0,0),12,14)
 gem((0,-1.65,2.65),(.12,.085,.19),'a6efaa','Head','glow')
 gem((0,-1.05,1.48),(.15,.09,.24),'aaffaa','Chest','glow')
 for j in range(5):
  ang=j*tau/5;p=V([.66,.08,1.70]);leafsolid(p,p+V([.19*cos(ang),.12*sin(ang),.22]),.085,(0,.02,.024),'Body','Body','447652','b5d68e')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u),0,.05*sin(u));r('Chest',.048*sin(u),0,.055*sin(u));r('Neck',.09*sin(u-.3),0,.10*sin(u));r('Head',.065*sin(u),0,.12*sin(u));r('Jaw',.045*sin(u));l('Root',0,0,.045*sin(u))
  for j,b in enumerate(['Tail','Tail2','Tail3','Tail4']):r(b,.065*sin(u-j*.4),.065*sin(u-j*.5),.17*sin(u-j*.5))
  for s,a in [(-1,'L'),(1,'R')]:
   amp=.78 if k=='Fly' else .50 if k=='Takeoff' else .13 if k=='Glide' else .085
   r('Wing_'+a,0,s*amp*sin(2*u),s*.09*sin(u));r('WingMid_'+a,0,s*.48*amp*sin(2*u-.5));r('WingTip_'+a,0,s*.33*amp*sin(2*u-.85));r('Horn_'+a,.04*sin(u))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);r('Leg_'+a+str(j),.28*v if k=='Walk' else -.16*h if k in ['Fly','Glide'] else .05*v);r('Shin_'+a+str(j),-.22*max(v,0) if k=='Walk' else .08*sin(u));r('Foot_'+a+str(j),.13*v if k=='Walk' else .04*v)
  if k=='Fly':l('Root',0,0,.22+.10*sin(u));r('Body',-.09*sin(u))
  if k=='Takeoff':l('Root',0,0,.63*h);r('Chest',-.25*h)
  if k=='Wind_Breath':r('Head',-.18*h);r('Neck',-.13*h);r('Jaw',.43*h)
  if k=='Vine_Lash':r('Tail',0,0,.70*sin(u));r('Tail2',0,0,.49*sin(u-.4));r('Body',0,0,.28*sin(u))
  if k=='Roar':r('Jaw',.39*h);r('Head',-.22*h)
  if k=='Stagger':r('Root',.14*sin(u),.12*sin(u),.14*sin(u));r('Head',.20*h)
 render_anim('VEL_B011_Orvane',[('Idle_Guard',4.2),('Walk',2.2),('Fly',1.55),('Glide',3.3),('Takeoff',2.3),('Wind_Breath',2.8),('Vine_Lash',2.1),('Roar',2.4),('Stagger',1.4)],anim)
def seed():
 start();joint('Body',(0,0,.52),'Root');joint('Head',(0,-.21,.66),'Body');joint('Seed_Crown',(0,0,.76),'Body')
 def skin(t,a,p):return mix('689b78','d4deac',.20+.50*t+.08*sin(a*7))
 orb((0,.05,.52),(.25,.26,.34),skin,'Body','fabric',40,25)
 orb((0,-.19,.67),(.24,.23,.21),'dce3bf','Head','fabric',37,24)
 orb((0,-.37,.57),(.14,.08,.08),'a7c7a6','Head','fabric',28,17)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.135,-.391,.70),(.087,.054,.096),'Head','e6ffc7')
  for j in range(3):
   p=V([s*.17,.05+j*.05,.58-j*.08]);bb=joint('Leaf_'+a+str(j),p,'Body')
   leafsolid(p,p+V([s*(.25+.04*j),.08+.02*j,.11-.02*j]),.085,(0,.025,.02),bb,bb,'5e9570','cddca2',(0,0,1),12,15)
  e=joint('Tendril_'+a,(s*.10,.07,.29),'Body');tube([(s*.10,.07,.29),(s*.16,.07,.15),(s*.21,.13,-.01),(s*.19,.22,-.13)],[.034,.024,.018,.004],'a7c194',e,'fabric',12,22)
  gem((s*.19,.22,-.13),(.035,.035,.058),'9cecb9',e,'glow')
 # radiating winged seed blades: pale translucent-looking fabric
 for j in range(9):
  a=j*tau/9;p=V([.06*cos(a),.04+.06*sin(a),.78]);q=p+V([.54*cos(a),.54*sin(a),.20+.06*sin(j)]);b=joint('Blade_'+str(j),p,'Seed_Crown')
  leafsolid(p,q,.087,(0,0,.055),b,b,'b6cba8','f4e9bb',(0,0,1),13,18,'sail')
 gem((0,.04,.89),(.10,.10,.13),'c5ffcf','Seed_Crown','glow')
 line([(-.06,-.426,.60),(0,-.438,.58),(.06,-.426,.60)],.009,'668e77','Head','ink',7,11)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.04*sin(u),.07*cos(u));r('Head',.06*sin(u),0,.11*sin(u));r('Seed_Crown',0,0,.26*sin(u));l('Root',0,0,.13*sin(u))
  for j in range(9):r('Blade_'+str(j),.11*sin(u+j*.66),.12*cos(u+j*.66))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Tendril_'+a,.19*sin(u+s),s*.12*cos(u))
   for j in range(3):r('Leaf_'+a+str(j),0,s*.24*sin(u+j*.6))
  if k=='Spiral':r('Root',0,0,tau*t);l('Root',0,0,.19*sin(u))
  if k=='Drift':l('Root',.20*sin(u),0,.16*sin(u));r('Body',0,.15*sin(u))
  if k=='Close':sc('Seed_Crown',1-.3*h,1-.3*h,1+.13*h);r('Head',.16*h)
  if k=='Pulse':sc('Seed_Crown',1+.13*h,1+.13*h,1+.13*h)
 render_anim('VEL_F028_Plumegraine',[('Idle_Float',3.7),('Drift',3.2),('Spiral',2.7),('Close',2.1),('Pulse',2.8)],anim)
def squirrel():
 start();joint('Body',(0,.05,.48),'Root');joint('Head',(0,-.33,.68),'Body');joint('Tail',(0,.36,.48),'Body');joint('TailMid',(0,.72,.72),'Tail');joint('TailTip',(0,.92,1.06),'TailMid')
 def fur(t,a,p):return mix('827c99','d9ccd2',.20+.48*t+.09*sin(a*5))
 orb((0,.08,.48),(.24,.35,.23),fur,'Body','fur',38,24)
 orb((0,-.12,.40),(.19,.27,.15),'f0e2d5','Body','fur',33,21)
 orb((0,-.35,.69),(.26,.26,.25),fur,'Head','fur',40,25);orb((0,-.55,.61),(.14,.13,.10),'e9d9cf','Head','fur',28,18);orb((0,-.67,.64),(.056,.041,.045),'665363','Head','ink',18,12)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.16,-.52,.75),(.10,.060,.11),'Head','f5f0d7')
  e=joint('Ear_'+a,(s*.17,-.28,.87),'Head');orb((s*.19,-.25,.96),(.085,.075,.15),fur,e,'fur',23,16);orb((s*.19,-.31,.96),(.055,.027,.107),'dcb4c6',e,'fur',20,13)
  arm=joint('Arm_'+a,(s*.18,-.21,.56),'Body');hand=joint('Hand_'+a,(s*.53,-.25,.47),arm)
  leg=joint('Leg_'+a,(s*.17,.27,.48),'Body');foot=joint('Foot_'+a,(s*.38,.41,.35),leg)
  limb([(s*.18,-.21,.56),(s*.36,-.23,.51),(s*.53,-.25,.47)],[.083,.065,.037],fur,arm,hand,'fur',17,19)
  limb([(s*.17,.27,.48),(s*.29,.35,.42),(s*.38,.41,.35)],[.09,.07,.05],fur,leg,foot,'fur',17,19)
  orb((s*.55,-.28,.46),(.065,.09,.042),'e8d5d4',hand,'fur',20,13);orb((s*.39,.41,.34),(.066,.093,.047),'e8d5d4',foot,'fur',20,13)
  # thin curved gliding membrane weighted continuously between limbs and torso
  def f(u,t):
   p0=V([s*.17,-.20+.47*t,.49-.01*t]);q0=V([s*(.53-.15*t),-.25+.66*t,.47-.12*t]);pos=p0+(q0-p0)*u+V([0,0,-.07*sin(pi*u)*sin(pi*t)])
   c=mix('bda8c8','ebd7d1',.12+.55*u+.10*sin(t*12));a0=hand if t<.5 else foot
   f0=S(.15,.93,u);return pos,c,(u,t),{'Body':1-f0,hand:f0*(1-t),foot:f0*t}
  gs['sail'].grid(23,24,f,s==1)
  tube([(s*.53,-.25,.47),(s*.48,-.03,.43),(s*.43,.19,.39),(s*.38,.41,.35)],[.017,.015,.013,.012],'aa91ad',lambda t:W(hand,foot,t),'fur',10,20)
  for j in range(3):
   p=V([s*.09,-.59,.60-.023*j]);q=p+V([s*.18,-.09+.04*j,.02-.03*j]);line([p,p*.45+q*.55,q],.0042,'e6d9d3','Head','trim',6,10)
 tube([(0,.34,.49),(0,.57,.60),(0,.77,.83),(0,.93,1.09),(0,.90,1.32),(0,.70,1.45)],[.07,.15,.19,.16,.09,.002],fur,lambda t:W('Tail','TailMid',S(.15,.48,t)) if t<.54 else W('TailMid','TailTip',S(.54,.91,t)),'fur',28,38)
 gem((0,-.49,.89),(.055,.035,.073),'b6ebd0','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Head',.06*sin(u),0,.12*sin(u));r('Tail',.12*sin(u),0,.11*sin(u));r('TailMid',.14*sin(u-.5),0,.16*sin(u-.7));r('TailTip',.16*sin(u-.8),0,.21*sin(u-1));l('Root',0,0,.025*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.10*sin(u+s));r('Arm_'+a,0,s*(.42*h if k=='Climb' else .10*sin(u)));r('Hand_'+a,.15*sin(u));r('Leg_'+a,.11*sin(u+s));r('Foot_'+a,.12*sin(u))
  if k=='Glide':l('Root',0,-.24*h,.19*sin(u));r('Body',-.09*h);r('Tail',.18*sin(u))
  if k=='Leap':l('Root',0,-.24*h,.35*h);r('Body',-.22*sin(u))
  if k=='Climb':r('Body',-.54*h);l('Root',0,0,.26*h)
  if k=='Forage':r('Head',.21*h);[r('Arm_'+a,-.25*h) for a in ['L','R']]
 render_anim('VEL_F029_Aerelys',[('Idle',3.4),('Glide',3.0),('Leap',1.7),('Climb',2.2),('Forage',2.5)],anim)
def sheep():
 start();joint('Body',(0,.07,.61),'Root');joint('Head',(0,-.46,.79),'Body');joint('Tail',(0,.46,.61),'Body')
 def wool(t,a,p):return mix('d4d8d1','fff1d9',.22+.56*t+.06*sin(a*5))
 orb((0,.07,.62),(.33,.46,.34),wool,'Body','wool',40,26)
 # individually placed wool tufts, varied scale and natural overlapping surface
 for j in range(5):
  y=-.21+j*.145;rad=.29*sqrt(max(.2,1-(y/.56)**2))
  for k in range(9):
   a=k*tau/9+.31*j;x=rad*cos(a);z=.62+rad*sin(a);r=.124+.014*sin(j+k)
   orb((x,y,z),(r,r*1.12,r*.92),wool,'Body','wool',17,12)
 orb((0,-.41,.77),(.23,.25,.23),'a4b4ba','Head','fur',36,24)
 orb((0,-.61,.71),(.19,.14,.12),'d0d6ca','Head','fur',28,19)
 orb((0,-.742,.74),(.064,.037,.039),'5b6371','Head','ink',19,12)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.15,-.59,.84),(.091,.054,.100),'Head','f5ffe7')
  e=joint('Ear_'+a,(s*.17,-.39,.84),'Head');leafsolid((s*.17,-.39,.84),(s*.36,-.33,.77),.082,(0,.015,.014),e,e,'a1b5b4','e7d9d0',(0,0,1),13,16,'wool')
  horn=joint('Horn_'+a,(s*.14,-.34,.94),'Head')
  P=[(s*.14,-.34,.94),(s*.22,-.27,1.05),(s*.31,-.17,1.04),(s*.33,-.18,.92),(s*.25,-.27,.87)]
  tube(P,[.061,.058,.047,.03,.002],lambda t,a,p:mix('9b8c76','e5cf9f',t),horn,'cloud',17,23)
  for j,y in enumerate([-.23,.31]):
   le=joint('Leg_'+a+str(j),(s*.18,y,.43),'Body');sh=joint('Shin_'+a+str(j),(s*.20,y+.02,.25),le);ft=joint('Foot_'+a+str(j),(s*.20,y-.01,.10),sh)
   limb([(s*.18,y,.43),(s*.20,y+.02,.34),(s*.20,y+.02,.25)],[.075,.058,.043],'b7c4c5',le,sh,'fur',16,17)
   limb([(s*.20,y+.02,.25),(s*.20,y,.16),(s*.20,y-.01,.10)],[.043,.036,.034],'b4c3c4',sh,ft,'fur',15,15)
   for k in [-1,1]:orb((s*.20+k*.026,y-.045,.065),(.027,.055,.048),'7b788a',ft,'cloud',16,11)
 for j in range(5):
  x=(j-2)*.074;orb((x,-.38,.99),(.10,.11,.094),wool,'Head','wool',19,13)
 orb((0,.50,.65),(.13,.15,.11),wool,'Tail','wool',24,16)
 gem((0,-.55,.986),(.051,.035,.074),'c1ffd0','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.04*sin(u));r('Head',.06*sin(u),0,.12*sin(u));r('Tail',.12*sin(u));l('Root',0,0,.023*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.11*sin(u+s));r('Horn_'+a,.022*sin(u))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);r('Leg_'+a+str(j),(.31 if k=='Walk' else .045)*v);r('Shin_'+a+str(j),-.31*max(v,0) if k=='Walk' else .04*v);r('Foot_'+a+str(j),.15*v if k=='Walk' else .03*v)
  if k=='Bounce':l('Root',0,-.16*h,.30*h);r('Body',-.18*sin(u))
  if k=='Graze':r('Head',.45*h);l('Head',0,-.04*h,-.07*h)
  if k=='Shake':r('Body',0,.18*sin(3*u),.10*sin(3*u))
 render_anim('VEL_F030_Nueber',[('Idle',3.5),('Walk',1.5),('Bounce',1.7),('Graze',2.7),('Shake',1.5)],anim)
def village():
 start();joint('Island_L',(-1.22,0,.68),'Root');joint('Island_R',(1.25,.10,.82),'Root');joint('Mill',(1.12,.29,2.03),'Island_R');joint('Bridge',(0,-.13,.77),'Root')
 def rock(t,a,p):return mix('536779','a3b2bb',.16+.48*t+.10*sin(a*7+t*6)**2)
 for s,b,center,z0 in [(-1,'Island_L',-1.22,.68),(1,'Island_R',1.25,.82)]:
  def f(u,t):
   a=u*tau;rad=sin(pi*.5*t)**.84*(1+.07*sin(5*a+2*t)+.06*cos(9*a-2*t));z=z0-1.31+1.31*t+.055*sin(4*a)*t
   return V([center+.91*rad*cos(a),.10+ .92*rad*sin(a),z]),rock(t,a,None),(u*2,t*2),b
  gs['rock'].grid(46,27,f,False,True)
  orb((center,.10,z0),(.91,.92,.11),lambda t,a,p:mix('69947d','b4c6a9',t),b,'fabric',43,21)
  for j in range(6):
   a=j*tau/6;p=(center+.76*cos(a),.10+.76*sin(a),z0-.13);gem(p,(.11,.12,.20),'a3d8d6',b,'cloud')
  # circular moss-plastered hut with a woven leaf roof
  px=center+(-.22 if s<0 else .19);py=.30;zz=z0+.08
  orb((px,py,zz+.31),(.36,.35,.35),'dabd8d',b,'wood',31,20)
  # arched doorway and recessed windows
  tube([(px-.15,py-.32,zz+.01),(px-.15,py-.36,zz+.25),(px,py-.37,zz+.42),(px+.15,py-.36,zz+.25),(px+.15,py-.32,zz+.01)],[.037,.034,.034,.034,.037],'927c58',b,'bark',11,23)
  orb((px,py-.340,zz+.19),(.12,.045,.19),'554f4b',b,'ink',20,16)
  for t in [-1,1]:
   orb((px+t*.24,py-.22,zz+.36),(.077,.037,.078),'665d51',b,'ink',16,12)
   gem((px+t*.24,py-.268,zz+.36),(.043,.023,.051),'ccf4ba',b,'glow')
  for j in range(12):
   a=j*tau/12;p=V([px,.30,zz+.73]);q=V([px+.48*cos(a),py+.46*sin(a),zz+.37]);leafsolid(p,q,.133,(0,0,.08),b,b,'4e8b6c','acd49a',(cos(a+pi/2),sin(a+pi/2),.1),11,15)
  gem((px,py,zz+.79),(.067,.067,.11),'d1ffbe',b,'glow')
  for j in range(5):
   a=j*tau/5; p=V([center+.63*cos(a),.10+.63*sin(a),z0+.08]);bb=joint('Grass_'+str(s)+'_'+str(j),p,b)
   for k in range(3):
    q=p+V([.13*cos(k*tau/3),.15*sin(k*tau/3),.19+.035*k]);leaf(p,q,.033,(0,0,.025),(1,0,.2),'478d76','bcd5a3',bb,True,'fabric',9)
 # gently arched hanging walkway with planks and braided rails
 for j in range(9):
  t=j/8;x=-.58+1.18*t;z=.75+.105*(2*t-1)**2+.09*t;orb((x,-.13,z),(.086,.29,.035),'ad936a','Bridge','wood',18,12)
 for s in [-1,1]:
  P=[(-.65,-.13+s*.26,.91),(-.32,-.13+s*.27,.83),(0,-.13+s*.28,.80),(.32,-.13+s*.27,.85),(.66,-.13+s*.26,1.01)]
  tube(P,[.025]*5,'ad9770','Bridge','bark',12,27)
  for j in range(5):
   t=j/4;x=-.64+1.28*t;z=.75+.09*(2*t-1)**2+.08*t;tube([(x,-.13+s*.26,z),(x,-.13+s*.26,z+.16)],[.022,.022],'998760','Bridge','bark',9,9)
 # windmill on second island: decorative tower and sail rotor
 tube([(1.12,.29,.95),(1.12,.29,1.49),(1.12,.29,2.03)],[.105,.075,.055],'a68d67','Island_R','wood',17,20)
 orb((1.12,.22,2.03),(.125,.095,.125),'c2ad7a','Mill','gold',22,16)
 for j in range(4):
  a=j*tau/4+.2;p=V([1.12,.20,2.03]);q=p+V([.56*cos(a),0,.56*sin(a)]);tube([p,q],[.022,.015],'957b59','Mill','wood',11,14)
  q2=p+(q-p)*.95;leafsolid(p+(q-p)*.18,q2,.128,(0,-.035,.04),'Mill','Mill','b1d0ca','e8e8d4',(cos(a+pi/2),0,sin(a+pi/2)),12,18,'sail')
 gem((1.12,.115,2.03),(.075,.049,.075),'c3ffdc','Mill','glow')
 for j in range(5):
  a=j*tau/5;p=(2.25*cos(a),.82*sin(a),.07+.13*sin(2*a));bb=joint('Debris_'+str(j),p,'Root');gem(p,(.12,.11,.18),'819cab',bb,'cloud')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Island_L',0,0,.025*sin(u));l('Island_R',0,0,.025*sin(u+.5));l('Bridge',0,0,.016*sin(u));r('Mill',0,tau*t)
  for j in range(5):r('Debris_'+str(j),.16*sin(u+j),.18*cos(u+j));l('Debris_'+str(j),0,0,.05*sin(u+j))
  for s in [-1,1]:
   for j in range(5):r('Grass_'+str(s)+'_'+str(j),.12*sin(u+j*.3),s*.15*sin(u+j*.5))
  if k=='Wind_Gust':r('Mill',0,2*tau*t);[r('Grass_'+str(s)+'_'+str(j),.24*sin(u+j*.3),s*.25*sin(u+j*.5)) for s in [-1,1] for j in range(5)]
  if k=='Float_Up':l('Island_L',0,0,.14*h);l('Island_R',0,0,.14*h);l('Bridge',0,0,.14*h)
 render_anim('VEL_E009_Hameau_suspendu',[('Idle_Wind',4.2),('Wind_Gust',2.8),('Float_Up',3.3)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['dragon','seed','squirrel','sheep','village']:globals()[fn]()
