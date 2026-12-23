"""VELUMI lot 12 — Cœur d'Elyr. Original procedural geometry, skins and animations."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
M.update({'obsidian':('Obsidienne fumée',.58,.22,'stone',None),'silver':('Métal stellaire',.34,.42,'stone',None),'mist':('Brume solidifiée',.68,.04,'wing',None),'violet':('Cristal nocturne',.28,.16,None,[.50,.11,.73]),'teal':('Lueur d’Elyr',.24,.12,None,[.16,.65,.52]),'cream':('Porcelaine ancienne',.74,.07,'stone',None),'gold':('Or patiné',.39,.53,'stone',None)})
def blade(p,q,width,bend,a,b,c1,c2,axis=(1,0,0),mat='obsidian',n=14,m=19):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  w=sin(pi*t)**.66;v=u*tau;pos=p+d*t+bend*sin(pi*t)+ax*cos(v)*w*width+no*sin(v)*w*width*.20
  return pos,mix(c1,c2,.18+.53*t+.20*abs(cos(v))),(u,t),W(a,b,S(.28,.83,t))
 gs[mat].grid(n,m,fn,False,True)
def ring(center,rad,thick,c,b,mat='gold',axis='z',n=64,m=12):
 p=V(center)
 def fn(u,t):
  a=u*tau;v=t*tau;R=rad+thick*cos(v);q=V([R*cos(a),R*sin(a),thick*sin(v)])
  if axis=='y':q=q[[0,2,1]]
  if axis=='x':q=q[[2,0,1]]
  return p+q,c,(u*3,t),b
 gs[mat].grid(n,m,fn,False,True)
def crystal(p,q,w,b,c,mat='teal'):
 p,q=V(p),V(q);d=q-p;ax=norm(np.cross(d,[0,1,0] if abs(norm(d)[1])<.9 else [1,0,0]));ay=norm(np.cross(d,ax))
 def fn(u,t):
  a=u*tau;f=min(t/.22,1,(1-t)/.24);return p+d*t+w*f*(cos(a)*ax+sin(a)*ay),mix(c,'d5e9f4',.16+.2*cos(a*3)+.2*t),(u,t),b
 gs[mat].grid(6,5,fn,False,True)
def disk(center,r,z,b,mat,c):
 x,y=center;R=r
 def f(u,t):
  a=u*tau;rad=R*t;return (x+rad*cos(a),y+rad*sin(a),z),c,(.5+.5*t*cos(a),.5+.5*t*sin(a)),b
 gs[mat].grid(72,10,f,True,True)
def boss():
 start();joint('Body',(0,0,2.50),'Root');joint('Chest',(0,0,3.35),'Body');joint('Head',(0,-.055,4.05),'Chest');joint('Crown',(0,0,4.34),'Head');joint('Heart',(0,-.38,3.29),'Chest');joint('Halo',(0,.30,3.97),'Chest')
 def stone(t,a,p):return mix('201c39','635775',.10+.47*t+.18*sin(a*5+5*t)**2)
 tube([(0,.10,1.20),(0,.08,1.75),(0,.03,2.45),(0,.03,3.22),(0,.07,3.61)],[(.055,.06),(.29,.26),(.43,.32),(.68,.43),(.34,.28)],stone,lambda t:W('Body','Chest',S(.45,.88,t)),'mist',36,32,repeat=2)
 orb((0,.02,3.33),(.67,.45,.52),stone,'Chest','obsidian',40,25)
 # Heart visible in a dark recessed chest.
 orb((0,-.435,3.33),(.37,.105,.40),'211e35','Chest','ink',30,20)
 ring((0,-.51,3.33),.32,.044,'a58aaf','Chest','silver','y',48,10)
 crystal((0,-.56,2.96),(0,-.58,3.74),.19,'Heart','d7a2ff','violet')
 orb((0,-.035,4.03),(.35,.29,.43),stone,'Head','obsidian',37,25)
 # Mask: sharp cheeks, no human likeness. Glowing pair of eyes inset in brow ridge.
 for s,a in [(-1,'L'),(1,'R')]:
  blade((s*.05,-.28,4.40),(s*.24,-.25,3.89),.18,(s*.05,-.08,.03),'Head','Head','a292ab','d5ccd5',(1,0,0),'silver',15,22)
  blade((s*.24,-.21,4.20),(s*.10,-.29,3.83),.09,(s*.055,-.055,0),'Head','Head','57516c','a59bb0',(1,0,0))
  orb((s*.135,-.335,4.13),(.092,.04,.040),'281e40','Head','ink',22,15)
  orb((s*.135,-.375,4.13),(.083,.032,.029),'eac9ff','Head','violet',20,13)
  # Crown three rising swept obsidian spires per side
  for j in range(3):
   p=V([s*(.12+.09*j),.02+.035*j,4.27]);q=V([s*(.25+.17*j),.09+.08*j,4.97-.16*j])
   blade(p,q,.117-.015*j,(s*.045,.04,.10),'Crown','Crown','514666','a7a5bc',(1,0,0),'obsidian',15,21)
   crystal(p+V([0,-.035,.10]),q-V([0,.045,.045]),.035,'Crown','c9a1f2','violet')
  ar=joint('Arm_'+a,(s*.56,0,3.42),'Chest');el=joint('Elbow_'+a,(s*1.07,-.04,2.76),ar);ha=joint('Claw_'+a,(s*1.39,-.16,2.10),el)
  limb([(s*.55,0,3.42),(s*.86,-.02,3.12),(s*1.07,-.04,2.76)],[.18,.155,.13],stone,ar,el,'mist',22,24)
  limb([(s*1.07,-.04,2.76),(s*1.27,-.11,2.40),(s*1.39,-.16,2.10)],[.14,.20,.10],stone,el,ha,'obsidian',22,24)
  orb((s*.65,.015,3.41),(.31,.28,.27),stone,ar,'obsidian',30,20)
  for j in range(3):
   p=(s*(.49+.07*j),-.17+.09*j,3.37);q=(s*(.94+.10*j),.07+.075*j,3.76+.08*j);blade(p,q,.16,(s*.055,.04,.13),ar,ar,'453a60','9c8fb0',(0,1,0),'obsidian',13,17)
  orb((s*1.40,-.18,2.06),(.21,.17,.22),stone,ha,'obsidian',28,18)
  for j in range(4):
   p=V([s*(1.29+.065*j),-.20,2.03]);q=p+V([s*(.09+.023*j),-.19-(3-j)*.015,-.35+abs(j-1.5)*.045])
   tube([p,p*.50+q*.5+V([s*.07,-.02,-.05]),q],[.061,.045,.001],'9b91ab',ha,'silver',13,16)
  ring((s*1.09,-.046,2.76),.19,.027,'a38fb8',el,'silver','z',30,9)
  # Trailing mantle: three broad articulated leaf-like dark mist ribbons per side.
  for j in range(3):
   p=V([s*(.39+.10*j),.28,3.38-.12*j]);q=V([s*(1.73+.22*j),.69+.14*j,1.46+.47*j])
   b=joint('Mantle_'+a+str(j),p,'Chest');tip=joint('MantleTip_'+a+str(j),p*.45+q*.55,b)
   blade(p,q,.28-.035*j,(s*.27,.16,.36),b,tip,'32294d','8979a0',(0,0,1),'mist',21,29)
   line([p,p*.65+q*.35+V([s*.18,.12,.17]),p*.30+q*.70+V([s*.18,.12,.18]),q],.022,'af8fe3',lambda t:W(b,tip,S(.3,.8,t)),'violet',9,23)
 for j in range(7):
  a=j*tau/7;rad=.29+.06*sin(j)
  p=V([rad*cos(a),rad*sin(a),2.50-.06*(j%3)]);q=V([.65*cos(a+.35),.63*sin(a+.35),.45+.12*(j%3)])
  b=joint('Wisp_'+str(j),p,'Body');blade(p,q,.18,(.12*cos(a),.12*sin(a),-.04),b,b,'29243d','74658e',(cos(a+pi/2),sin(a+pi/2),0),'mist',14,24)
 # Broken crown orbit, six individual shards. Ring segments rather than complete disk.
 for j in range(7):
  a=j*tau/7;P=V([1.00*cos(a),.40,3.95+1.00*sin(a)]);b=joint('Shard_'+str(j),P,'Halo')
  crystal(P-V([.08,0,.19]),P+V([.11,0,.24]),.11,b,'b994df','violet')
  tube([P+V([.13*cos(a),.02,.13*sin(a)]),P+V([.21*cos(a),.03,.21*sin(a)])],[.055,.005],'7d6a99',b,'silver',9,10)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2
  l('Root',0,0,.10*sin(u));r('Body',.035*sin(u),0,.05*sin(u));r('Chest',.045*sin(u),0,.08*sin(u));r('Head',.055*sin(u),0,.12*sin(u));r('Crown',.03*sin(u));r('Heart',0,.28*sin(u));sc('Heart',1+.09*sin(u),1+.09*sin(u),1+.09*sin(u));r('Halo',0,u)
  for s,a in [(-1,'L'),(1,'R')]:
   spread=.12*sin(u)
   if k in ['Mist_Storm','Phase_Ascend','Core_Expose']:spread+=.83*h
   if k=='Claw_Sweep':spread+=s*.51*sin(u)*h
   r('Arm_'+a,-.10*sin(u+s),s*spread,s*.08*sin(u));r('Elbow_'+a,.12*sin(u)+(.52*h if k=='Claw_Sweep' else 0),s*.13*sin(u));r('Claw_'+a,.12*sin(u+s))
   for j in range(3):
    v=u-j*.54;r('Mantle_'+a+str(j),.11*sin(v),s*(.13*sin(v)+(.43*h if k=='Mist_Storm' else 0)),s*.10*cos(v));r('MantleTip_'+a+str(j),.22*sin(v-.7),s*.13*cos(v))
  for j in range(7):
   v=u+j*tau/7;r('Wisp_'+str(j),.13*sin(v),.12*cos(v),.19*sin(v));r('Shard_'+str(j),.18*sin(v),.20*cos(v));l('Shard_'+str(j),.07*cos(v),.04*sin(v),.08*sin(v))
  if k=='Glide':
   l('Root',0,-.34*h,.27*h);r('Body',-.20*h)
   for s,a in [(-1,'L'),(1,'R')]:
    r('Arm_'+a,0,s*.60*h);r('Elbow_'+a,.26*h);r('Mantle_'+a+'0',.26*h,s*.40*h)
  if k=='Roar':
   r('Head',-.26*h);r('Chest',-.15*h);sc('Heart',1+.27*h,1+.27*h,1+.27*h)
   for s,a in [(-1,'L'),(1,'R')]:r('Arm_'+a,-.27*h,s*.70*h);r('Claw_'+a,-.24*h)
  if k=='Phase_Ascend':l('Root',0,0,1.0*h);r('Chest',-.20*h)
  if k=='Mist_Storm':r('Root',0,0,tau*t);sc('Heart',1+.36*h,1+.36*h,1+.36*h)
  if k=='Dive':l('Root',0,-.72*h,-.43*h);r('Body',.42*h)
  if k=='Claw_Sweep':r('Chest',0,0,.39*sin(u)*h)
  if k=='Core_Expose':sc('Heart',1+.30*h,1+.30*h,1+.30*h);l('Heart',0,-.23*h,0)
  if k=='Stagger':r('Root',.14*sin(2*u)*h,.11*sin(u)*h,.19*sin(u)*h)
  if k=='Restore':l('Root',0,0,.35*h);r('Head',.22*h);sc('Heart',1+.5*h,1+.5*h,1+.5*h)
 render_anim('VEL_B012_Umbrelith',[('Idle_Mist',4),('Claw_Sweep',2.1),('Mist_Storm',3.3),('Phase_Ascend',2.7),('Dive',2.4),('Core_Expose',3),('Stagger',1.5),('Restore',4),('Glide',3.1),('Roar',2.4)],anim)
def antelope():
 start();joint('Body',(0,.05,.80),'Root');joint('Neck',(0,-.38,.96),'Body');joint('Head',(0,-.58,1.24),'Neck');joint('Tail',(0,.50,.84),'Body')
 def fur(t,a,p):return mix('8d827d','fff0cd',.22+.56*t+.09*sin(a*5+3*t))
 orb((0,.08,.82),(.25,.48,.27),fur,'Body','fur',43,29)
 orb((0,-.35,.90),(.23,.27,.25),fur,'Body','fur',33,21)
 limb([(0,-.32,.88),(0,-.45,1.04),(0,-.58,1.24)],[.18,.14,.13],fur,'Neck','Head','fur',23,20)
 orb((0,-.58,1.26),(.18,.22,.21),fur,'Head','fur',36,24)
 orb((0,-.78,1.18),(.12,.16,.11),'ddc5ad','Head','fur',27,18)
 orb((0,-.91,1.21),(.055,.032,.033),'5b5265','Head','ink',17,12)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.125,-.73,1.29),(.075,.048,.077),'Head','f8f6cd')
  e=joint('Ear_'+a,(s*.135,-.54,1.37),'Head');blade((s*.135,-.54,1.37),(s*.37,-.43,1.53),.086,(0,.02,.025),e,e,'baac9c','e5c7be',(0,0,1),'fur',12,16)
  horn=joint('Antler_'+a,(s*.11,-.52,1.40),'Head')
  p=[(s*.11,-.52,1.40),(s*.24,-.48,1.59),(s*.21,-.37,1.80),(s*.34,-.32,1.94)]
  tube(p,[.053,.040,.026,.002],'b9ddc9',horn,'cream',16,26)
  for j in range(2):
   p0=V(p[j+1]);q=p0+V([s*.14,.05,.17]);tube([p0,p0*.5+q*.5,q],[.029,.021,.001],'c6e8d1',horn,'cream',11,14);gem(q,(.025,.025,.044),'a6f2d6',horn,'teal')
  for j,y in enumerate([-.28,.39]):
   a1=joint('Leg_'+a+str(j),(s*.17,y,.76),'Body');a2=joint('Shin_'+a+str(j),(s*.19,y+.065,.37),a1);a3=joint('Foot_'+a+str(j),(s*.19,y-.045,.10),a2)
   limb([(s*.17,y,.76),(s*.20,y+.04,.56),(s*.19,y+.065,.37)],[.091,.068,.038],fur,a1,a2,'fur',17,19)
   limb([(s*.19,y+.065,.37),(s*.19,y+.01,.22),(s*.19,y-.045,.10)],[.039,.028,.034],'beb6ab',a2,a3,'fur',15,17)
   orb((s*.19,y-.077,.065),(.051,.078,.050),'63677b',a3,'cream',20,15)
  for j in range(6):
   y=-.12+j*.092;z=.94+.055*sin(j);x=s*.235*sqrt(max(.15,1-((y-.08)/.53)**2))
   orb((x,y,z),(.015,.031,.023),'e4ffd8','Body','teal',12,9)
 blade((0,.45,.84),(0,.70,.94),.10,(0,0,.065),'Tail','Tail','b3ad9c','f8e6d1',(1,0,0),'fur',14,19)
 gem((0,-.765,1.43),(.040,.024,.062),'b7efd9','Head','teal')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u));r('Neck',.07*sin(u));r('Head',.045*sin(u),0,.10*sin(u));r('Tail',.14*sin(u),0,.16*sin(u));l('Root',0,0,.023*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.14*sin(u+s),s*.07*sin(u));r('Antler_'+a,.02*sin(u))
   for j in range(2):
    v=sin(u+s*pi/2+j*pi);amp=.58 if k=='Run' else .31 if k=='Walk' else .045
    r('Leg_'+a+str(j),amp*v);r('Shin_'+a+str(j),-.72*amp*max(v,0));r('Foot_'+a+str(j),.35*amp*v)
  if k=='Leap':l('Root',0,-.24*h,.47*h);r('Body',-.15*sin(u))
  if k=='Graze':r('Neck',.75*h);r('Head',.42*h)
 render_anim('VEL_F031_Elyrane',[('Idle',3.8),('Walk',1.6),('Run',1.15),('Leap',1.8),('Graze',3.1)],anim)
def moth():
 start();joint('Body',(0,.05,.43),'Root');joint('Head',(0,-.28,.56),'Body');joint('Abdomen',(0,.20,.39),'Body')
 def skin(t,a,p):return mix('8f829a','e6d4ba',.16+.60*t+.07*sin(a*8))
 orb((0,.05,.43),(.15,.31,.16),skin,'Body','fur',34,23);orb((0,-.27,.55),(.19,.18,.17),skin,'Head','fur',33,22)
 tube([(0,.12,.43),(0,.32,.39),(0,.56,.33),(0,.68,.30)],[.13,.14,.10,.003],skin,'Abdomen','fur',25,24)
 for s,a in [(-1,'L'),(1,'R')]:
  eye((s*.117,-.398,.59),(.091,.059,.093),'Head','e7f4e3')
  b=joint('Antenna_'+a,(s*.075,-.30,.68),'Head')
  tube([(s*.075,-.30,.68),(s*.14,-.38,.82),(s*.24,-.40,.91),(s*.31,-.42,.96)],[.027,.023,.014,.002],'b9a2c2',b,'fur',12,19);gem((s*.31,-.42,.96),(.032,.032,.046),'e6bdf6',b,'violet')
  for j in range(2):
   w=joint('Wing_'+a+str(j),(s*.13,.00+j*.15,.49-j*.06),'Body')
   p=V([s*.13,.00+j*.15,.49-j*.06]);q=V([s*(.97-.15*j),-.34+.87*j,.55-.10*j])
   # closed lobed wing membranes, eye-spots on dorsal surface
   def fn(u,t):
    theta=u*tau;wid=sin(pi*t)**.65;v=cos(theta)*wid
    pos=p+(q-p)*t+V([s*.05,.00,.075])*sin(pi*t)+V([s*(.12 if j==0 else -.10),.35,.015])*v+V([0,0,sin(theta)*wid*.021])
    cc=mix('49385f','e8d7c2',.43+.36*cos(3*pi*t)*cos(v*pi)+.14*abs(v))
    return pos,cc,(u,t),w
   gs['wing'].grid(28,32,fn,False,True)
   line([p,p*.60+q*.40+V([0,0,.075]),p*.24+q*.76+V([0,0,.058]),q],.014,'bfabca',w,'trim',9,18)
   for k in range(3):
    P=p+(q-p)*(.45+.17*k)+V([0,0,.052-.012*k])
    orb(P,(.043,.061,.014),'a19ac2',w,'violet',16,12)
   for z in range(2):
    P=p+(q-p)*(.72+.07*z)+V([s*.02,.12*(-1)**z,.036])
    orb(P,(.05,.065,.016),'d3e8d0',w,'teal',19,13)
  for j in range(3):
   p=(s*.10,-.10+j*.14,.37);r0=V(p);q=r0+V([s*.23,.06+j*.02,-.16]);b=joint('Leg_'+a+str(j),p,'Body');tube([r0,r0*.45+q*.55+V([0,0,.05]),q],[.027,.019,.005],'a79baa',b,'fur',10,14)
 gem((0,.02,.60),(.075,.075,.09),'d3d9fc','Body','violet')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.09*sin(u),0,.08*sin(u));r('Head',.06*sin(u));r('Abdomen',.12*sin(u-.4));l('Root',0,0,.12*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Antenna_'+a,.13*sin(u+s),.14*cos(u))
   for j in range(2):
    amp=.90 if k=='Fly' else .43 if k=='Hover' else .18
    r('Wing_'+a+str(j),0,s*(amp*sin(3*u-j*.38)+(.65*h if k=='Fold' else 0)),s*.09*sin(u))
   for j in range(3):r('Leg_'+a+str(j),.12*sin(u+j*.36))
  if k=='Drift':l('Root',.18*sin(u),-.20*h,.15*sin(u))
  if k=='Glow_Pulse':sc('Body',1+.11*h,1+.11*h,1+.11*h)
 render_anim('VEL_F032_Noctilume',[('Hover',3.0),('Fly',1.5),('Fold',2.2),('Drift',3.1),('Glow_Pulse',2.8)],anim)
def snail():
 start();joint('Body',(0,0,.20),'Root');joint('Neck',(0,-.45,.29),'Body');joint('Head',(0,-.65,.43),'Neck');joint('Shell',(0,.19,.52),'Body');joint('Spiral_Core',(0,.20,.74),'Shell')
 def skin(t,a,p):return mix('659b87','d5e7bc',.19+.57*t+.10*sin(a*4+5*t))
 orb((0,.01,.18),(.29,.73,.16),skin,'Body','scale',40,26)
 limb([(0,-.36,.20),(0,-.48,.33),(0,-.64,.43)],[.20,.16,.13],skin,'Neck','Head','scale',23,23)
 orb((0,-.64,.44),(.22,.23,.18),skin,'Head','scale',33,24)
 # Shell coiling continuously in X-Z plane; ridges and pearlescent deposits.
 P=[];R=[]
 for j in range(33):
  t=j/32;a=t*tau*2.35;rad=.038+.41*t**1.12;P.append((rad*cos(a),.15+.09*sin(t*pi),.67+rad*sin(a)));R.append(.017+.17*t**1.3)
 R[-3:]=[R[-3],.105,.001]
 tube(P,R,lambda t,a,p:mix('6e7c92','dfc9aa',.23+.46*t+.16*cos(a*4+12*t)),'Shell','cream',29,82,repeat=3)
 orb((0,.19,.58),(.35,.39,.39),'aaada4','Shell','cream',32,24)
 # Exterior crystal spiral visible over shell surface, at front and rear.
 for s in [-1,1]:
  P=[]
  for j in range(36):
   t=j/35;a=t*tau*1.7;rad=.045+.33*t;P.append((rad*cos(a),.19+s*(.30+.055*(1-t)),.67+rad*sin(a)))
  tube(P,[.018+.016*j/35 for j in range(36)],'9ce3ce','Spiral_Core','teal',10,78)
 for j in range(6):
  a=.6+j*.90;p=(.31*cos(a),.20+.10*sin(j),.67+.34*sin(a));q=V(p)+V([.12*cos(a),0,.16*sin(a)]);crystal(p,q,.085,'Shell','b6dfd5','teal')
 for s,a in [(-1,'L'),(1,'R')]:
  p=(s*.12,-.67,.54);b=joint('Feelers_'+a,p,'Head');q=(s*.24,-.72,.83);tube([p,(s*.17,-.70,.69),q],[.044,.034,.027],skin,b,'scale',15,19)
  orb(q,(.071,.058,.075),skin,b,'scale',24,17);eye((q[0],q[1]-.045,q[2]+.01),(.052,.031,.054),b,'e5f7c3')
  b=joint('Short_Feeler_'+a,(s*.14,-.76,.46),'Head');tube([(s*.14,-.76,.46),(s*.24,-.83,.48),(s*.30,-.85,.49)],[.031,.020,.002],skin,b,'scale',11,16)
  for j in range(6):
   y=-.51+j*.18;orb((s*.22,y,.18),(.060,.055,.034),'c6e8bc','Body','teal',15,12)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.025*sin(u));sc('Body',1-.035*sin(u),1+.08*sin(u),1-.025*sin(u));r('Neck',.09*sin(u),0,.07*sin(u));r('Head',.07*sin(u));r('Shell',.04*sin(u),.04*sin(u));r('Spiral_Core',0,.035*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Feelers_'+a,.13*sin(u+s),s*.12*sin(u));r('Short_Feeler_'+a,.15*sin(u))
  if k=='Crawl':l('Root',0,-.11*h,0);r('Neck',.20*sin(u))
  if k=='Retreat':l('Head',0,.32*h,-.14*h);r('Neck',.36*h);[sc('Feelers_'+a,1,1,1-.55*h) for a in ['L','R']]
  if k=='Scan':r('Head',0,0,.40*sin(u))
  if k=='Glow_Pulse':sc('Spiral_Core',1+.10*h,1+.10*h,1+.10*h)
 render_anim('VEL_F033_Spiralys',[('Idle',4.0),('Crawl',2.6),('Retreat',2.2),('Scan',3.2),('Glow_Pulse',3.0)],anim)
def sanctuary():
 start();joint('Core',(0,0,2.55),'Root');joint('Orbit_A',(0,0,2.55),'Root');joint('Orbit_B',(0,0,2.55),'Root')
 # Tiered circular sanctuary, walking platform and illuminated engraved channels.
 def stone(t,a,p):return mix('8d8d85','d5c9b0',.18+.48*t+.12*sin(7*a+3*t)**2)
 for j,(radius,z) in enumerate([(3.40,.08),(3.25,.25),(3.05,.42),(2.84,.59)]):
  tube([(0,0,z-.08),(0,0,z+.065)],[radius,radius],stone,'Root','cream',78,5)
  disk((0,0),radius,z+.066,'Root','cream','b7b3a5')
  ring((0,0,z+.07),radius-.04,.038,'8c907f','Root','gold','z',80,8)
 ring((0,0,.673),2.64,.034,'b9ead2','Root','teal','z',84,10)
 ring((0,0,.679),1.45,.025,'a9cbb9','Root','teal','z',64,8)
 for j in range(16):
  a=j*tau/16;p=V([1.49*cos(a),1.49*sin(a),.675]);q=V([2.56*cos(a),2.56*sin(a),.675])
  line([p,p*.55+q*.45,q],.017,'c9d9b8','Root','gold',8,12)
 # Eight columns, alternating lit gems and roots; three broad archways.
 for j in range(8):
  a=(j+.5)*tau/8;p=V([2.46*cos(a),2.46*sin(a),.65]);c='Root'
  orb(p+V([0,0,.13]),(.31,.31,.16),stone,c,'cream',27,18)
  tube([p+V([0,0,.16]),p+V([0,0,.5]),p+V([0,0,1.68]),p+V([0,0,1.96])],[.26,.19,.17,.26],stone,c,'cream',24,31)
  for height in [.25,.48,1.66,1.90]:ring(p+V([0,0,height]),.205 if height in [.48,1.66] else .265,.025,'b2a183',c,'gold','z',32,8)
  gem(p+V([0,0,2.11]),(.16,.16,.24),'a9edc9',c,'teal')
  for k in range(2):
   b=joint('Vine_'+str(j)+'_'+str(k),p+V([0,0,.32+.64*k]),'Root')
   points=[]
   for n in range(8):
    t=n/7;th=a+tau*t*.73+k*pi;points.append(p+V([.22*cos(th),.22*sin(th),.31+.64*k+t*.90]))
   tube(points,[.034]*7+[.013],'507b67',b,'bark',10,22)
   for n in [2,4,6]:
    x=V(points[n]);v=x-p-V([0,0,x[2]-p[2]]);blade(x,x+norm(v)*.23+V([0,0,.16]),.080,(0,0,.025),b,b,'5c9072','bcd5a5',(0,0,1),'fabric',11,14)
 for j in [0,2,4,6]:
  a=(j+.5)*tau/8;b=(j+1.5)*tau/8;P=[]
  for n in range(13):
   t=n/12;P.append((2.46*cos(a+(b-a)*t),2.46*sin(a+(b-a)*t),2.62+.58*sin(pi*t)))
  tube(P,[.20]*len(P),stone,'Root','cream',25,32)
  tube([V(p)+V([0,0,.13]) for p in P],[.047]*len(P),'c6a981','Root','gold',12,29)
 # Central altar with floating elongated heart, crossed orbit rings and eight little stones.
 for rad,z in [(.94,.77),(.78,.97),(.53,1.18)]:
  tube([(0,0,z-.10),(0,0,z+.085)],[rad,rad],stone,'Root','cream',50,5);disk((0,0),rad,z+.086,'Root','cream','d2c9ad');ring((0,0,z+.09),rad,.032,'b8a47f','Root','gold','z',48,10)
 crystal((0,0,1.48),(0,0,3.54),.46,'Core','c3f6d4','teal')
 for j in range(6):
  a=j*tau/6;P=V([.45*cos(a),.45*sin(a),2.49]);Q=V([.27*cos(a+.18),.27*sin(a+.18),3.21]);crystal(P,Q,.10,'Core','d1eed9','cream')
 ring((0,0,2.55),.86,.047,'c5b88a','Orbit_A','gold','y',70,12)
 ring((0,0,2.55),1.02,.032,'a7dec8','Orbit_B','teal','x',70,12)
 for j in range(4):
  a=j*tau/4;P=V([.86*cos(a),0,2.55+.86*sin(a)]);crystal(P-V([.04,0,.11]),P+V([.04,0,.14]),.07,'Orbit_A','d7ffc8','teal')
 for j in range(8):
  a=j*tau/8;p=V([1.12*cos(a),1.12*sin(a),.94]);b=joint('Float_'+str(j),p,'Root');crystal(p,p+V([.10*cos(a),.10*sin(a),.37]),.095,b,'bcebd7','teal')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Core',0,0,u);l('Core',0,0,.10*sin(u));r('Orbit_A',.3*sin(u),0,u);r('Orbit_B',u,0,.13*sin(u))
  for j in range(8):
   l('Float_'+str(j),0,0,.10*sin(u+j*.7));r('Float_'+str(j),.13*sin(u+j),.19*cos(u+j))
   for n in range(2):r('Vine_'+str(j)+'_'+str(n),.04*sin(u+j*.3),.045*cos(u+n))
  if k=='Awaken':l('Core',0,0,.30*h);sc('Core',1+.10*h,1+.10*h,1+.1*h);r('Orbit_A',0,0,2*u);r('Orbit_B',2*u,0,0)
  if k=='Restore_Pulse':sc('Core',1+.2*h,1+.2*h,1+.2*h);[l('Float_'+str(j),0,0,.26*h) for j in range(8)]
 render_anim('VEL_E010_Sanctuaire_Elyr',[('Idle_Sanctuary',5.0),('Awaken',4.0),('Restore_Pulse',3.2)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['boss','antelope','moth','snail','sanctuary']:globals()[fn]()
