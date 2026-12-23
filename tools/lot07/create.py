"""VELUMI lot 07 — Le royaume céleste. Original skinned assets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'plume':('Plume soyeuse',.58,.05,'wing',None),'cloud':('Quartz nuageux',.68,.04,'stone',None),'gold':('Laiton céleste',.32,.62,'stone',None),'glow':('Cristal du vent',.27,.1,None,[.36,.70,.9])})
def feather(p,q,width,bend,a,b,c1,c2,axis=(0,1,0),n=10,m=14):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def pos(u,t):
  w=sin(pi*t)**.68*(1-.28*t);return p+d*t+bend*sin(pi*t)+ax*u*w*width+no*(1-u*u)*w*width*.16
 def f(u,t):return pos(u*2-1,t),mix(c1,c2,.55*t+.10*cos(t*37)+.19*abs(u*2-1)),(u,t),W(a,b,S(.22,.80,t))
 gs['plume'].grid(n,m,f)
 line([pos(0,t)+no*.002 for t in [.015,.20,.45,.72,.92]],width*.043,mix(c1,c2,.55),a,'trim',6,11)
def bird(boss=False):
 start(); SCL=2.15 if boss else .60
 def P(p):return V(p)*SCL
 def O(p,r,c,b,mat='plume',n=30,m=17):orb(P(p),P(r),c,b,mat,n,m)
 def J(k,p,parent):return joint(k,P(p),parent)
 def F(p,q,w,bend,a,b,c1,c2,axis=(0,1,0),n=9,m=12):feather(P(p),P(q),w*SCL,P(bend),a,b,c1,c2,axis,n,m)
 def T(p,r,c,b,mat='plume',n=14,m=14):tube([P(x) for x in p],[x*SCL for x in r],c,b,mat,n,m)
 dark,mid,tip=('26334e','778da7','cedce5') if boss else ('277e80','70baa7','ffd588')
 J('Body',(0,0,.81),'Root');J('Neck',(0,-.37,.96),'Body');J('Head',(0,-.61,1.14),'Neck');J('Jaw',(0,-.77,1.045),'Head');J('Tail',(0,.43,.84),'Body')
 O((0,.06,.82),(.38,.60,.37) if boss else (.32,.48,.33),lambda t,a,p:mix(dark,mid,.13+.58*t),'Body','plume',45,30)
 O((0,-.34,.83),(.25,.30,.31),tip,'Neck','plume',34,23)
 O((0,-.53,1.03),(.225,.26,.27),mid,'Neck','plume',34,22)
 O((0,-.66,1.17),(.27,.29,.26) if boss else (.29,.28,.29),tip,'Head','plume',38,25)
 # carved raptor beak with separate lower jaw and curved point
 T([(0,-.82,1.17),(0,-1.02,1.14),(0,-1.14,1.07),(0,-1.12,.99)],[.12,.10,.060,.002],'be9864','Head','gold',20,20)
 O((0,-.92,1.055),(.084,.145,.045),'89623f','Jaw','gold',25,15)
 for s,side in [(-1,'L'),(1,'R')]:
  eye(P((s*.154,-.842,1.206)),P((.084,.046,.083)),'Head','ffdaa0' if boss else 'e6f4f2')
  T([(s*.064,-.86,1.29),(s*.164,-.86,1.31),(s*.24,-.72,1.28)],[.026,.061,.008],dark,'Head','plume',13,14)
  for j in range(5):
   F((s*(.12+.018*j),-.48,1.15-.08*j),(s*(.26+.018*j),-.22,1.15-.06*j),.063,(0,-.022,.028),'Neck','Neck',mid,tip,(1,0,0))
  a=J('Wing_'+side,(s*.25,.0,.91),'Body');b=J('WingMid_'+side,(s*.91,.06,.98),a);c=J('WingTip_'+side,(s*1.52,.14,1.04),b)
  T([(s*.23,-.05,.90),(s*.55,-.03,.96),(s*.91,.06,.98),(s*1.25,.13,1.04),(s*1.53,.14,1.04)],[.172,.18,.13,.09,.028],mid,lambda t:W(a,b,S(.23,.66,t)),'plume',22,28)
  # broad overlapping flight feathers, separate finger-like primaries
  for j in range(17):
   f=j/16;x=.30+1.30*f;y=.06+.10*f;z=.93+.11*f
   q=(s*(x+.13+(.68 if boss else .30)*f),y+(.81 if boss else .50)*(1-.20*f)-.45*f**3,z-.045+.07*f)
   p=(s*x,y,z);bb=a if f<.44 else b if f<.79 else c;bn=b if f<.44 else c
   F(p,q,.112*(.88+.20*sin(f*pi)),(s*.02,.035,.035),bb,bn,dark,tip)
  for j in range(13):
   f=j/12;x=.29+1.22*f;p=(s*x,-.03+.13*f,.99+.10*f)
   F(p,(s*(x+.19+.14*f),.32+.09*f,.99+.12*f),.09,(s*.015,.028,.05),a if f<.45 else b,b if f<.45 else c,mid,tip)
  for j in range(6):
   f=j/5;F((s*(.30+.20*j),-.10+.04*j,1.04+.02*j),(s*(.48+.21*j),.17+.045*j,1.05+.025*j),.065,(0,.02,.025),a if f<.42 else b,b if f<.42 else c,tip,'ffffe0')
  # jointed legs and gripping talons tucked beneath body
  le=J('Leg_'+side,(s*.17,.08,.59),'Body');ft=J('Foot_'+side,(s*.20,.09,.34),le)
  T([(s*.17,.08,.60),(s*.19,.14,.41),(s*.20,.09,.34)],[.088,.065,.045],mid,le)
  T([(s*.20,.09,.36),(s*.20,-.03,.25),(s*.20,-.10,.19)],[.058,.046,.037],'a29a68',ft,'gold')
  for j in range(3):
   x=s*.20+(j-1)*.056;T([(x,-.08,.22),(x,-.22,.19),(x,-.29,.135),(x,-.25,.09)],[.025,.023,.014,.002],'816d4a',ft,'gold',11,12)
 for j in range(9):
  x=(j-4)*.058;F((x,.39,.86),(x*2.7,.98+.11*(1-abs(j-4)/4),.84+abs(x)*.25),.085,(x*.3,.03,.035),'Tail','Tail',dark,tip,(1,0,0))
 for j in range(5 if boss else 3):
  x=(j-2)*.07;F((x,-.58,1.33),(x*1.55,-.38,1.73-.08*abs(j-2)),.085,(0,.035,.03),'Head','Head',mid,tip,(1,0,0))
 if not boss:
  for s,a in [(-1,'L'),(1,'R')]:
   O((s*.19,-.74,1.12),(.083,.071,.052),'f4b47d','Head','plume',20,13)
   for j in range(3):F((s*.15,-.38,1.01-j*.08),(s*.29,-.26,.98-j*.07),.06,(0,.02,.025),'Neck','Neck','d4b768','f4e3b2',(1,0,0))
 if boss:
  # elaborate crown, breast shield, sweeping secondary plume mantle
  O((0,-.413,.86),(.26,.12,.27),'53617c','Neck','gold',33,20)
  gem(P((0,-.548,.88)),P((.14,.08,.23)),'8de5fa','Neck','glow')
  for s,a in [(-1,'L'),(1,'R')]:
   T([(s*.14,-.50,1.32),(s*.28,-.38,1.57),(s*.36,-.24,1.76),(s*.29,-.12,1.93)],[.081,.065,.037,.002],'8f9aaf','Head','gold',17,23)
   for j in range(5):
    F((s*(.22+.11*j),.015,.95+.026*j),(s*(.45+.19*j),.42,1.13+.10*j),.13,(0,.04,.08),'Wing_'+a,'WingMid_'+a,'536e8b','c5e1e9')
   for j in range(3):
    F((s*(.07+.10*j),.48,.86),(s*(.17+.20*j),1.48-.12*j,.97+.08*j),.11,(0,.09,.08),'Tail','Tail','4d6885','bce1ec',(1,0,0))
  gem(P((0,-.89,1.34)),P((.085,.06,.14)),'acefff','Head','glow')
  for s,a in [(-1,'L'),(1,'R')]:
   for j in range(4):gem(P((s*(.31+j*.21),-.10+j*.02,1.11+j*.025)),P((.059,.045,.095)),'62cfeb','Wing_'+a if j<2 else 'WingMid_'+a,'glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;freq=2 if k in ['Flight','Storm_Burst','Takeoff'] else 1
  amp=.76 if k in ['Flight','Storm_Burst','Takeoff'] else .10 if k in ['Glide','Dive'] else .19
  l('Root',0,0,SCL*.085*sin(u));r('Body',.065*sin(u));r('Neck',.07*sin(u-.3));r('Head',.045*sin(u),0,.10*sin(u));r('Jaw',.045*sin(u));r('Tail',.12*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Wing_'+a,0,s*amp*sin(freq*u),s*.09*sin(u));r('WingMid_'+a,0,s*amp*.48*sin(freq*u-.5),s*.08*sin(u));r('WingTip_'+a,0,s*amp*.32*sin(freq*u-.85),s*.07*sin(u))
   r('Leg_'+a,-.25*h if k in ['Glide','Dive','Flight'] else .15*sin(u));r('Foot_'+a,.12*sin(u))
  if k=='Dive':r('Root',.58*h);l('Root',0,-SCL*.35*h,-SCL*.54*h)
  if k=='Takeoff':l('Root',0,0,SCL*.43*h);r('Body',-.22*h)
  if k=='Talon_Strike':r('Body',-.22*h);l('Root',0,-SCL*.28*h,SCL*.16*h);[r('Leg_'+a,.80*h) for a in ['L','R']]
  if k=='Storm_Burst':r('Jaw',.38*h);r('Head',-.18*h);l('Root',0,0,SCL*.4*h)
  if k=='Stagger':r('Root',0,.28*sin(u),.28*sin(u));r('Head',.25*h)
  if k=='Call':r('Jaw',.32*h);r('Head',-.16*h)
 clips=[('Hover',3.3),('Flight',1.45),('Glide',3.0),('Dive',2.2),('Takeoff',2.1),('Call',2.4)]
 if boss:clips += [('Talon_Strike',1.85),('Storm_Burst',2.8),('Stagger',1.3)]
 render_anim('VEL_B007_Aerovyr' if boss else 'VEL_F016_Azuriel',clips,anim)
def dragonfly():
 start();joint('Body',(0,0,.36),'Root');joint('Head',(0,-.32,.43),'Body');joint('Abdomen',(0,.23,.34),'Body');joint('Tail',(0,.66,.30),'Abdomen')
 orb((0,.03,.37),(.15,.26,.14),'705e95','Body','scale',32,20)
 orb((0,-.32,.43),(.20,.20,.175),'b5a4ce','Head','scale',34,22)
 tube([(0,.17,.34),(0,.50,.31),(0,.86,.27),(0,1.14,.28)],[.11,.083,.045,.007],lambda t,a,p:mix('544e8f','c8c0eb',t),lambda t:W('Abdomen','Tail',S(.3,.7,t)),'scale',20,30)
 for j in range(7):
  y=.23+j*.113;r=.103-.009*j;orb((0,y,.34-.009*j),(r,.026,r*.8),'cfb67e','Abdomen' if j<3 else 'Tail','gold',16,10)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.13,-.45,.49),(.116,.08,.122),'Head','b2f3ef')
  q=joint('Antenna_'+a,(s*.072,-.42,.51),'Head');tube([(s*.072,-.42,.51),(s*.17,-.55,.61),(s*.18,-.64,.70)],[.014,.009,.002],'beae87',q,'gold',10,12)
  for j in range(3):
   x=s*.10;y=-.13+.14*j;z=.32;a0=joint('Foot_'+a+str(j),(x,y,z),'Body')
   tube([(x,y,z),(x+s*.12,y+.01,.23),(x+s*.18,y-.03,.15)],[.022,.017,.004],'aaa0ba',a0,'scale',9,12)
  for j in range(2):
   p=V([s*.105,-.08+.24*j,.40]);bb=joint('Wing'+str(j)+a,p,'Body')
   def pos(u,v):
    a0=pi*u;return p+V([s*(1.14-.13*j)*v*sin(a0)**.68,(-.27*cos(a0)+.16*j)*v,.08*sin(pi*v)*sin(a0)])
   def f(u,v):
    c=pal([(0,'475b8b'),(.27,'9baace'),(.64,'b3e1df'),(.85,'ecd5ae'),(1,'9f85bc')],v)
    c=mix(c,'fff2d6',.22*sin(u*6*pi)**4);return pos(u,v),c,(u,v),bb
   gs['wing'].grid(42,19,f,s==1)
   for k in range(1,10):
    line([pos(k/10,v)+V([0,0,.004]) for v in [.05,.26,.48,.74,.98]],.0048,'ac9bc3',bb,'trim',7,11)
   line([pos(u,.98)+V([0,0,.003]) for u in np.linspace(0,1,34)],.006,'ad9bca',bb,'trim',7,34)
 for s in [-1,1]:orb((s*.053,-.44,.37),(.05,.038,.03),'edc4bc','Head','scale',20,12)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Root',0,0,.06*sin(u));r('Head',.08*sin(u),0,.10*sin(u));r('Body',.06*cos(u));r('Abdomen',.12*sin(u));r('Tail',.13*sin(u-.45))
  for s,a in [(-1,'L'),(1,'R')]:
   for j in range(2):r('Wing'+str(j)+a,0,s*(.85 if k=='Hover' else .50 if k=='Dash' else .15)*sin(3*u+j*.65))
   r('Antenna_'+a,.15*sin(u+s));[r('Foot_'+a+str(i),.15*sin(u+i)) for i in range(3)]
  if k=='Dash':l('Root',0,-.38*h,.13*h)
  if k=='Circle':r('Root',0,.28*sin(u),.58*sin(u))
  if k=='Rest':l('Root',0,0,-.08*h)
 render_anim('VEL_F017_Iriscelle',[('Hover',1.3),('Glide',2.8),('Dash',1.2),('Circle',2.1),('Rest',2.7)],anim)
def cloudfox():
 start();joint('Body',(0,.04,.57),'Root');joint('Head',(0,-.36,.72),'Body');joint('Tail',(0,.44,.60),'Body');joint('TailTip',(0,.85,.82),'Tail')
 orb((0,.09,.56),(.265,.42,.25),'c9d6d4','Body','fur',37,24);orb((0,-.39,.72),(.29,.27,.27),'e3dfd0','Head','fur',39,25);orb((0,-.59,.66),(.14,.14,.10),'f9eed8','Head','fur',30,20)
 orb((0,-.723,.69),(.062,.04,.043),'473d56','Head','ink',19,14)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.183,-.57,.79),(.105,.055,.116),'Head','c9f9ff')
  e=joint('Ear_'+a,(s*.18,-.30,.90),'Head');feather((s*.18,-.31,.91),(s*.28,-.24,1.33),.14,(s*.03,.02,.02),e,e,'a9b5c8','f8eadd',(1,0,0),15,18)
  leaf((s*.18,-.38,.95),(s*.27,-.32,1.23),.071,(0,-.015,.00),(1,0,0),'ad96b4','e7c7cf',e,False,'plume',12)
  for j in range(3):ruff((s*.20,-.42,.71-j*.056),(s*(.34+.035*j),-.29,.68-j*.045),.069,'Head','bacbd1','fdf1dd','fur')
  for j in range(2):
   y=(-.19,.28)[j];le=joint('Leg_'+a+str(j),(s*.18,y,.48),'Body');ft=joint('Foot_'+a+str(j),(s*.20,y,.20),le)
   limb([(s*.18,y,.50),(s*.22,y+.03,.34),(s*.20,y,.2)],[.085,.067,.042],'b4c6cf',le,ft,'fur',15,18);orb((s*.2,y-.035,.17),(.064,.095,.052),'f4e4d7',ft,'fur',20,14)
  # dual feathery floating wings
  w=joint('Wing_'+a,(s*.20,.02,.67),'Body');wt=joint('WingTip_'+a,(s*.59,.12,.87),w)
  T=[(s*.2,.04,.68),(s*.40,.07,.77),(s*.64,.12,.89)];tube(T,[.09,.076,.025],'c9d5d9',lambda t:W(w,wt,t),'fur',17,17)
  for j in range(8):
   f=j/7;x=.23+.40*f;feather((s*x,.04+.08*f,.69+.2*f),(s*(x+.09+.20*f),.38+.10*f,.65+.32*f),.073,(s*.02,.03,.024),w if f<.5 else wt,wt,'9fb8d0','f8f2e3')
  for j in range(5):
   f=j/4;feather((s*(.24+.38*f),.03+.06*f,.74+.21*f),(s*(.33+.42*f),.23+.065*f,.75+.24*f),.061,(0,.025,.02),w if f<.5 else wt,wt,'d3e2e4','ffedd9')
 tube([(0,.38,.60),(0,.57,.67),(0,.88,.84),(0,1.05,.99),(0,1.02,1.17)],[.10,.19,.205,.135,.002],lambda t,a,p:mix('b6c4d2','f8ead6',.2+.67*t),lambda t:W('Tail','TailTip',S(.27,.72,t)),'fur',32,38)
 for j in range(3):gem((0,-.605,.92+j*.025),(.029,.022,.035),'c1e9fa','Head','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Root',0,0,.09*sin(u));r('Head',.08*sin(u),0,.12*sin(u));r('Tail',.13*sin(u),.1*sin(u));r('TailTip',.17*sin(u-.5),0,.21*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.09*sin(u+s),s*.11*sin(u));r('Wing_'+a,0,s*(.65 if k=='Flight' else .13)*sin(2*u));r('WingTip_'+a,0,s*.27*sin(2*u-.4))
   for j in range(2):
    v=sin(u+s*pi*.5+j*pi);r('Leg_'+a+str(j),.25*v if k=='Trot' else -.13*h);r('Foot_'+a+str(j),.15*v)
  if k=='Leap':l('Root',0,-.19*h,.30*h);r('Body',-.22*sin(u))
  if k=='Look_Around':r('Head',.07*sin(u),0,.65*sin(u))
 render_anim('VEL_F018_Nuavelle',[('Hover',3.3),('Flight',1.5),('Trot',1.2),('Leap',1.6),('Look_Around',2.4)],anim)
def island():
 start();joint('Island',(0,0,.8),'Root');joint('Crystal',(0,0,1.40),'Island');joint('Ring',(0,0,1.50),'Island')
 # irregular floating stone chunk: continuous tapered cliff, carved strata, grassy top
 def rock(t,a,p):return mix('455569','a0a9b4',.16+.58*t+.12*sin(7*a+4*t)**2)
 def f(u,t):
  a=u*tau;rad=sin(pi*.5*t)**.82*(1+.085*sin(5*a+2*t)+.06*cos(9*a-2*t));z=-.93+1.7*t+.075*sin(4*a)*t
  return V([1.54*rad*cos(a),1.25*rad*sin(a),z]),rock(t,a,None),(u*3,t*2),'Island'
 gs['rock'].grid(65,35,f,False,True)
 orb((0,0,.75),(1.54,1.24,.15),lambda t,a,p:mix('668778','a6bda1',t),'Island','fabric',65,24)
 # carved stone path, suspended crystals, arch framing
 for j in range(6):
  y=-1.05+j*.35;orb((.10*sin(j),y,.89),(.30,.20,.065),'a5a9ae','Island','cloud',24,14)
 for s in [-1,1]:
  P=[(s*.82,.23,.81),(s*.85,.23,1.28),(s*.72,.23,1.75),(s*.45,.23,2.14),(0,.23,2.28)]
  tube(P,[.18,.19,.17,.15,.13],rock,'Island','rock',25,30)
  tube([V(p)+V([0,-.15,0]) for p in P],[.038,.033,.031,.029,.028],'c4b376','Island','gold',12,25)
  for j in range(4):
   p=(s*(.85-.10*j),.07,1.02+.27*j);gem(p,(.062,.037,.10),'8adbe9','Island','glow')
  for i in range(6):
   p=V([s*(.94+.28*cos(i*2.4)),.32*sin(i*2.4)-.25,.86]);b=joint('Grass_'+str(s)+'_'+str(i),p,'Island')
   for j in range(4):
    a=j*tau/4;q=p+V([.15*cos(a),.16*sin(a),.25+.06*(j%2)])
    leaf(p,q,.039,(.025*cos(a),.02*sin(a),.035),(1,0,.2),'478c75','c8d6a0',b,True,'fabric',9)
 for j in range(9):
  a=j*tau/9;p=(1.34*cos(a),1.09*sin(a),.56+.04*sin(j));gem(p,(.12,.15,.32),'9ad2dd','Island','cloud')
 for j in range(5):
  a=j*tau/5;p=(.54*cos(a),.23,.52*sin(a)+1.62);b=joint('Rune_'+str(j),p,'Ring');gem(p,(.095,.075,.16),'b4f4fa',b,'glow')
 gem((0,.19,1.60),(.22,.14,.33),'bcf2fa','Crystal','glow')
 gem((0,.08,2.32),(.10,.08,.16),'a0eafa','Island','glow')
 for j in range(5):
  a=j*tau/5;p=(1.85*cos(a),1.52*sin(a),-.13+.20*sin(2*a));b=joint('Debris_'+str(j),p,'Root');gem(p,(.15+.04*(j%3),.15,.22+.04*(j%2)),'8899ad',b,'rock')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Island',0,0,.035*sin(u));r('Ring',0,.22*sin(u));r('Crystal',0,.12*sin(u),.18*sin(u));sc('Crystal',1+.09*h,1+.09*h,1+.09*h)
  for i in range(5):r('Rune_'+str(i),0,.25*sin(u+i*.5));l('Debris_'+str(i),0,0,.08*sin(u+i*.7));r('Debris_'+str(i),.21*sin(u+i),.12*sin(u))
  for s in [-1,1]:
   for i in range(6):r('Grass_'+str(s)+'_'+str(i),.11*sin(u+i*.4),s*.18*sin(u+i*.5))
  if k=='Activate':sc('Crystal',1+.30*h,1+.30*h,1+.30*h);r('Ring',0,.75*sin(u));l('Crystal',0,0,.17*h)
  if k=='Wind_Gust':l('Island',0,0,.08*sin(u));r('Island',.035*sin(u),.04*sin(u))
 render_anim('VEL_E005_Sanctuaire_des_Vents',[('Idle_Float',4.2),('Activate',3.2),('Wind_Gust',2.8)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['bird','dragonfly','cloudfox','island','boss']:
  if fn=='boss':bird(True)
  else:globals()[fn]()
