"""14 original NPC species/roles, individually modeled clothing and equipment.
Anatomical proportions vary; rig clips remain stable, designed for Godot AnimationTree."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lot02'))
from create import *
M.update({'cloth':('Tissu naturel',.86,0,'wing',None),'leather':('Cuir',.78,0,'stone',None),'metal':('Métal patiné',.52,.48,'stone',None),'gold':('Laiton',.43,.5,None,None),'horn':('Corne',.65,0,'stone',None),'plume':('Plumage',.84,0,'wing',None),'mush':('Peau fongique',.8,0,'stone',None),'lume':('Sève enchantée',.40,0,None,[.13,.37,.22])})
# id, name, species, profession, height, body width, head radii, base fur, light fur, clothes, accents
DATA=[
 (7,'Tivren','hare','messager',1.33,.24,(.25,.23,.27),'8f806b','d8cbb1','486b6d','b09961'),
 (8,'Bardoc','badger','charpentier',1.37,.32,(.31,.27,.25),'5b5e5e','c9c4b8','896441','bba07b'),
 (9,'Mourvan','bear','gardien',1.91,.43,(.34,.33,.32),'71513a','c39b75','475a50','c7a263'),
 (10,'Felyra','fox','cartographe',1.54,.22,(.26,.27,.26),'a66c42','e5cda9','526b68','cfa96c'),
 (11,'Corvyn','raven','archiviste',1.57,.23,(.26,.23,.28),'414d57','9faaa3','4b4665','ba9c59'),
 (12,'Nymara','frog','herboriste',1.14,.28,(.33,.24,.21),'62866a','c3d6a0','776a3d','d0c393'),
 (13,'Piprel','mouse','aubergiste',.98,.20,(.24,.20,.23),'998a78','d9cbbb','a47654','e3c28d'),
 (14,'Oryvan','goat','berger',1.67,.27,(.25,.27,.30),'8f8271','e2d9c1','7f7252','be9f65'),
 (15,'Tortelis','turtle','potier',1.20,.32,(.24,.25,.25),'778a5a','c2ce9b','8e6650','c8af79'),
 (16,'Serevane','deer','druide',1.80,.24,(.25,.30,.28),'aa7954','ead6b2','47664b','bca568'),
 (17,'Virelio','weasel','marchand',1.38,.19,(.23,.25,.24),'a07753','eee0bd','794854','ccae6b'),
 (18,'Mycora','mushroom','apothicaire',1.12,.28,(.25,.23,.23),'c6b896','eee0b9','5f7862','c8ae7b'),
 (19,'Mossin','golem','jardinier',1.62,.40,(.31,.28,.28),'646c54','a9b28a','677350','c0a76e'),
 (20,'Lizor','lizard','veilleur',1.52,.22,(.25,.28,.25),'648a70','c2cba0','435f71','bba66e'),
]
def plate(p,q,w,bend,b,c1,c2,mat='fur',axis=(1,0,0),n=11,m=14):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  a=tau*u;f=sin(pi*t)**.69;pos=p+d*t+bend*sin(pi*t)+ax*cos(a)*w*f+no*sin(a)*w*f*.22
  return pos,mix(c1,c2,.20+.57*t+.16*abs(cos(a))),(u,t),b
 gs[mat].grid(n,m,fn,False,True)
def band(p,R,r,c,b,mat='gold',axis='z',ratio=1,n=24,m=8):
 p=V(p)
 def f(u,t):
  a=tau*u;v=t*tau;rr=R+r*cos(v);q=V([rr*cos(a),rr*sin(a)*ratio,r*sin(v)])
  if axis=='y':q=q[[0,2,1]]
  if axis=='x':q=q[[2,0,1]]
  return p+q,c,(u,t),b
 gs[mat].grid(n,m,f,False,True)
def cube(p,size,c,b,mat='wood',yaw=0):
 p=V(p);r=V(size)/2;R=Rotation.from_euler('z',yaw).as_matrix()
 # Six separate bevel-like face panels.
 g=gs[mat]
 for axis in range(3):
  for s in [-1,1]:
   j=(axis+1)%3;k=(axis+2)%3;ii=[]
   for a,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    q=V([0,0,0]);q[axis]=s*r[axis];q[j]=a*r[j];q[k]=v*r[k];ii.append(g.pt(p+R@q,mix(c,'d5c9a6',.08 if s>0 else .03),((a+1)*.5,(v+1)*.5),b))
   g.quad(*ii,rev=s<0)
def cap(p,r,h,b,c1,c2):
 p=V(p)
 def f(u,t):
  a=tau*u;q=sin(pi*t*.5);return p+V([r*q*cos(a),r*q*sin(a),h*cos(pi*t*.5)]),mix(c1,c2,.14+.55*t+.15*sin(a*7)**2),(u,t),b
 gs['mush'].grid(34,20,f,False,True)
 orb(p,(r,r,.035),c1,b,'mush',27,12)
def build(row):
 i,name,species,role,H,Wd,hr,F,L,Clo,Accent=row;start();rng=random.Random(920+i)
 # height-dependent proportions, body width is separate. Anthropomorphic body.
 unit=H/1.5
 def P(x,y,z):return V([x*unit,y*unit,z*unit])
 def R(x,y,z):return (x*unit,y*unit,z*unit)
 hipz=.69;chestz=.99;headz=1.35;w=Wd/unit
 if species in ['bear','badger','golem','turtle']:hipz=.62;chestz=.96;headz=1.31
 if species in ['frog','mushroom','mouse']:hipz=.58;chestz=.90;headz=1.28
 for b,p,parent in [('Hips',P(0,0,hipz),'Root'),('Chest',P(0,0,chestz),'Hips'),('Neck',P(0,-.015,headz-.23),'Chest'),('Head',P(0,-.03,headz),'Neck'),('Jaw',P(0,-.15,headz-.12),'Head'),('Tail',P(0,.15,hipz),'Hips'),('TailMid',P(0,.38,hipz-.04),'Tail'),('Bag',P(0,.22,chestz-.05),'Chest'),('Crest',P(0,0,headz+.16),'Head')]:joint(b,p,parent)
 skinmat='rock' if species=='golem' else 'scale' if species in ['lizard','turtle'] else 'plume' if species=='raven' else 'mush' if species=='mushroom' else 'fur'
 def skin(t,a,p):return mix(F,L,.12+.53*t+.13*sin(7*a+t*3)**2)
 # fitted torso, split tunic/skirt with hem, contrasting seams; shaped heads below.
 tube([P(0,0,hipz-.08),P(0,0,hipz+.03),P(0,.015,chestz-.12),P(0,0,chestz+.09),P(0,-.01,headz-.23)],[(w*.92*unit,.18*unit),(w*.95*unit,.18*unit),(w*.82*unit,.16*unit),(w*unit,.18*unit),(.11*unit,.10*unit)],lambda t,a,p:mix(Clo,Accent,.06+.10*sin(a*10)**2),lambda t:W('Hips','Chest',S(.15,.80,t)),'cloth',30,26,repeat=2)
 for j in range(2):
  band(P(0,0,hipz-.085+j*.045),w*unit*.95,.014*unit,Accent,'Hips','leather',ratio=.70)
 band(P(0,-.003,chestz+.095),w*unit*.56,.017*unit,Accent,'Chest','gold',ratio=.70)
 # panel of stitched material and individually placed buttons
 for j in range(4):orb(P(0,-.173,hipz+.11+j*.085),R(.026,.016,.026),Accent,'Chest','gold',14,10)
 for s in [-1,1]:
  Ptail=[P(s*w*.71,-.13,hipz-.06),P(s*w*.66,-.155,hipz+.22),P(s*w*.78,-.125,chestz+.01)]
  tube(Ptail,[.013*unit,.012*unit,.007*unit],Accent,'Chest','cloth',8,14)
 # lower and upper limbs with tailored sleeves, paw hands and boots
 for s,a in [(-1,'L'),(1,'R')]:
  lx=w*.53;A=joint('Leg_'+a,P(s*lx,.01,hipz-.02),'Hips');B=joint('Shin_'+a,P(s*lx,.027,hipz*.47),A);Ft=joint('Foot_'+a,P(s*lx,-.015,.10),B)
  limb([P(s*lx,.01,hipz-.02),P(s*lx,.015,hipz*.47),P(s*lx,-.015,.10)],[.105*unit if w<.28 else .14*unit,.084*unit,.072*unit],Clo,A,B,'cloth',18,20)
  orb(P(s*lx,-.040,.085),R(.106,.165,.085),'5d4b39',Ft,'leather',23,15)
  band(P(s*lx,-.02,.16),.081*unit,.012*unit,Accent,Ft,'leather',ratio=.9)
  sx=w*.87;ax=w*1.28
  U=joint('Arm_'+a,P(s*sx,.0,chestz+.035),'Chest');E=joint('Forearm_'+a,P(s*ax,-.005,chestz-.22),U);Hand=joint('Hand_'+a,P(s*(ax+.02),-.06,chestz-.46),E)
  limb([P(s*sx,0,chestz+.035),P(s*ax,-.005,chestz-.22),P(s*(ax+.015),-.04,chestz-.37)],[.11*unit,.089*unit,.072*unit],Clo,U,E,'cloth',18,21)
  limb([P(s*ax,-.005,chestz-.22),P(s*(ax+.01),-.03,chestz-.36),P(s*(ax+.02),-.06,chestz-.46)],[.075*unit,.065*unit,.071*unit],skin,E,Hand,skinmat,17,17)
  orb(P(s*(ax+.02),-.055,chestz-.49),R(.080,.076,.109),skin,Hand,skinmat,24,17)
  orb(P(s*(ax-.035),-.103,chestz-.45),R(.042,.038,.061),L,Hand,skinmat,13,10)
  band(P(s*(ax+.014),-.043,chestz-.38),.077*unit,.012*unit,Accent,E,'cloth')
  if species=='golem':
   for j in range(3):gem(P(s*(ax+.035),-.04,chestz-.22+j*.04),R(.034,.026,.046),'8fc88e',E,'lume')
 # neck/head shape with individually authored facial profiles
 hx,hy,hz=hr
 orb(P(0,-.01,headz),hr,skin,'Head',skinmat,41,28)
 orb(P(0,-.016,headz-.21),R(.12,.12,.17),skin,'Neck',skinmat,25,17)
 if species in ['fox','weasel','deer','goat','lizard']:
  # taper forward into long snout, broad cheek to narrow nose
  q=hy/unit
  tube([P(0,-q*.44,headz-.03),P(0,-q*.82,headz-.07),P(0,-q*1.36,headz-.10)],[(hx*.75,hz*.57),(hx*.59,hz*.44),(hx*.29,hz*.23)],L if species!='lizard' else F,'Head',skinmat,26,20)
  orb(P(0,-q*1.38,headz-.10),R(.06,.040,.042),'3d3833' if species!='lizard' else '556f53','Head','ink',19,13)
 elif species=='raven':
  tube([P(0,-.16,headz-.02),P(0,-.30,headz-.03),P(0,-.44,headz-.075)],[R(.125,.075,.075)[:2],(.084*unit,.052*unit),(.003,.003)],'8e8366','Head','horn',20,18)
 elif species=='frog':
  orb(P(0,-.18,headz-.075),R(.22,.15,.11),L,'Head',skinmat,31,20)
 elif species=='golem':
  for s in [-1,1]:
   gem(P(s*.18,-.18,headz+.01),R(.088,.063,.17),'8aaf79','Head','rock')
 else:
  orb(P(0,-hy/unit*.88,headz-.095),R(.135,.12,.103),L,'Head',skinmat,27,18)
  if species!='mushroom':orb(P(0,-hy/unit*1.31,headz-.085),R(.057,.041,.046),'4d4036','Head','ink',21,15)
 # expressive cheeks, eyes set differently by species (not copy-pasted faces)
 for s,a in [(-1,'L'),(1,'R')]:
  xx=s*hx*.54/unit;yy=-(hy*.76)/unit;zz=headz+hz/unit*.20
  if species=='frog':xx=s*hx*.68/unit;zz=headz+.15
  if species=='badger':orb(P(xx,yy+.018,zz),R(.105,.058,.15),'3b4141','Head','fur',23,18)
  elif species in ['fox','weasel','bear','mouse','deer','hare']:orb(P(xx,yy+.017,zz-.025),R(.098,.052,.11),L,'Head',skinmat,22,17)
  elif species=='raven':orb(P(xx,yy+.02,zz),R(.095,.06,.10),'89968d','Head','plume',20,15)
  if species=='golem':orb(P(xx,yy-.026,zz),R(.073,.035,.063),'a9ffb9','Head','lume',20,14)
  else:eye(P(xx,yy-.053,zz),R(.074,.042,.080),'Head',Accent)
  e=joint('Ear_'+a,P(s*hx*.65/unit,-.01,headz+hz*.58/unit),'Head')
  if species=='hare':
   plate(P(s*.15,-.015,headz+.16),P(s*.24,.01,headz+.62),.100*unit,P(0,.025,0),e,F,L,'fur',(0,1,0),15,23)
   plate(P(s*.16,-.052,headz+.20),P(s*.23,-.025,headz+.56),.061*unit,P(0,-.02,0),e,'b99a8f','e3c0ab','fur',(0,1,0),12,20)
  elif species in ['bear','mouse','badger','weasel']:
   rr=.125 if species=='mouse' else .095
   orb(P(s*hx*.86/unit,-.018,headz+hz*.75/unit),R(rr,.068,rr*1.1),F,e,'fur',25,18)
   orb(P(s*hx*.86/unit,-.069,headz+hz*.75/unit),R(rr*.65,.023,rr*.70),'baa095',e,'fur',20,14)
  elif species in ['fox','deer','goat','lizard']:
   plate(P(s*hx*.65/unit,.0,headz+.10),P(s*(hx*.85/unit+.15),.015,headz+.34),.085*unit,P(0,.025,0),e,F,L,skinmat,(0,1,0),12,17)
  elif species=='raven':
   plate(P(s*.14,.0,headz+.13),P(s*.23,.06,headz+.30),.061*unit,P(0,.02,0),e,F,L,'plume',(1,0,0),10,14)
  elif species=='frog':
   orb(P(s*.24,-.08,headz+.13),R(.072,.10,.08),F,e,'fur',20,14)
  else:orb(P(s*hx*.87/unit,0,headz),R(.060,.060,.08),F,e,skinmat,20,13)
  if species=='goat':
   tube([P(s*.14,.02,headz+.17),P(s*.22,.08,headz+.37),P(s*.18,.18,headz+.52)],[.064*unit,.039*unit,.004],Accent,'Crest','horn',14,20)
  if species=='deer':
   p0=P(s*.13,.03,headz+.18);q=P(s*.22,.06,headz+.48);v=P(s*.34,.09,headz+.65);tube([p0,q,v],[.047*unit,.030*unit,.006],'c3ae82','Crest','horn',12,17)
   for j in range(3):tube([q+P(s*.035*j,0,.045*j),q+P(s*(.12+.05*j),.01,.14+.03*j)],[.027*unit,.004],'c0ae86','Crest','horn',10,11)
  if species=='lizard':
   for j in range(4):gem(P(s*.20,.09,headz+.10-.06*j),R(.036,.024,.044),'a6b981','Crest','scale')
 # Mouth/jaw movement visible; tail specific to anatomy.
 orb(P(0,-hy/unit*.77,headz-.17),R(.11,.07,.040),F,'Jaw',skinmat,20,13)
 if species in ['fox','weasel','mouse','lizard','hare','raven','goat','deer']:
  long=species in ['fox','weasel','mouse','lizard'];Ltail=.67 if long else .20
  if species=='raven':Ltail=.33
  thick=.12 if species=='fox' else .05 if species=='mouse' else .08
  def tc(t,a,p):return mix(F,L,.25+.65*S(.64,.99,t))
  tube([P(0,.16,hipz),P(0,.16+Ltail*.50,hipz-.10),P(.055,.16+Ltail,hipz+.06)],[thick*unit,thick*unit*.78,.006],tc,lambda t:W('Tail','TailMid',S(.27,.88,t)),skinmat,17,26)
 elif species in ['bear','badger']:orb(P(0,.23,hipz-.05),R(.095,.09,.10),F,'Tail','fur')
 if species=='turtle':
  orb(P(0,.23,chestz-.17),R(.32,.23,.40),'6e7446','Bag','scale',37,25)
  for j in range(6):
   a=tau*j/6;gem(P(.20*cos(a),.40,chestz-.17+.24*sin(a)),R(.10,.055,.10),'b1b071','Bag','shell' if 'shell' in M else 'scale')
 if species=='mushroom':
  cap(P(0,.0,headz+.12),.41*unit,.21*unit,'Crest','a16b55','e0bda1')
  for j in range(7):
   a=tau*j/7;orb(P(.28*cos(a),.28*sin(a),headz+.265),R(.048,.045,.02),'eedcc3','Crest','mush',15,11)
 if species=='golem':
  for j in range(5):gem(P(.22*cos(j*2.399),.02+.14*sin(j*2.399),headz+.22+.05*sin(j)),R(.070,.065,.09),'92ad69','Crest','rock')
 # Profession-specific geometry and clothes. Each role has a different object/silhouette.
 handx=-(w*1.28+.02);handz=chestz-.49
 def pack(color=Clo,sz=(.24,.12,.25)):
  orb(P(0,.24,chestz-.06),R(*sz),color,'Bag','leather',25,18)
  for s in [-1,1]:tube([P(s*.13,.19,chestz+.12),P(s*.16,-.10,chestz+.12),P(s*.17,-.18,chestz-.14),P(s*.09,.13,hipz)], [.024*unit]*4,Accent,'Chest','leather',9,14)
 def stick(length=1.05,c='92734b'):
  tube([P(handx,-.06,.08),P(handx,-.06,handz),P(handx,-.06,length)],[.024*unit,.028*unit,.022*unit],c,'Hand_L','wood',12,20)
 if role=='messager':
  pack('81613f',(.26,.13,.25));tube([P(.16,-.08,headz+.17),P(0,-.04,headz+.25),P(-.18,-.08,headz+.19)],[.035*unit,.055*unit,.026*unit],Clo,'Crest','cloth',12,14)
 elif role=='charpentier':
  # broad apron, mallet
  cube(P(0,-.175,hipz+.02),R(w*1.55,.055,.55),'9b744d','Chest','leather');stick(.90);cube(P(handx,-.06,.89),R(.25,.13,.13),'99764d','Hand_L','wood')
 elif role=='gardien':
  for s,a in [(-1,'L'),(1,'R')]:
   orb(P(s*w*.84,.01,chestz+.06),R(.17,.17,.13),Accent,'Arm_'+a,'metal')
  orb(P(handx,-.14,handz+.07),R(.24,.055,.28),Accent,'Hand_L','wood',32,21);band(P(handx,-.195,handz+.07),.19*unit,.015*unit,'c8ac72','Hand_L','gold','y');gem(P(handx,-.218,handz+.07),R(.048,.025,.060),'b6d89e','Hand_L','lume')
 elif role=='cartographe':
  pack('69523e',(.21,.105,.25));cube(P(handx,-.1,handz),R(.24,.045,.30),'d8c39b','Hand_L','cloth')
  for j in range(3):tube([P(handx-.07,-.126,handz-.08+j*.06),P(handx+.08,-.126,handz-.06+j*.06)],[.005*unit,.005*unit],'7a805b','Hand_L','wood',7,8)
 elif role=='archiviste':
  # tall cloak and an archival volume
  for s in [-1,1]:plate(P(s*.10,.12,chestz+.13),P(s*.23,.20,.29),.20*unit,P(0,.07,0),'Chest',Clo,'3d3d53','cloth',(1,0,0),15,22)
  cube(P(handx,-.12,handz),R(.24,.07,.33),'624c63','Hand_L','leather');cube(P(handx,-.157,handz),R(.20,.015,.29),'d5c29b','Hand_L','cloth')
 elif role=='herboriste':
  for s in [-1,1]:
   for j in range(4):leaf(P(s*.16,-.12,chestz+.04),P(s*(.12+.05*j),-.13,chestz+.23+.02*j),.045*unit,P(0,.025,0),(0,1,0),'4a713d','a8bc69','Chest',True,'fabric',7)
  orb(P(handx,-.08,handz-.05),R(.13,.11,.14),'a68b57','Hand_L','wood')
 elif role=='aubergiste':
  cube(P(0,-.175,hipz+.1),R(w*1.4,.04,.48),'d0bfa1','Chest','cloth')
  orb(P(0,.0,headz+.24),R(.22,.18,.08),'e6d9bb','Crest','cloth',25,15)
  orb(P(handx,-.08,handz+.04),R(.11,.12,.14),'ba956d','Hand_L','wood');band(P(handx,-.08,handz+.15),.103*unit,.016*unit,'c3a36a','Hand_L','wood')
 elif role=='berger':
  stick(1.47);P0=[P(handx,-.06,1.47),P(handx-.08,-.06,1.58),P(handx-.17,-.06,1.54)];tube(P0,[.031*unit,.026*unit,.007],'947752','Hand_L','wood',11,14)
  pack('9b825a',(.24,.11,.24))
 elif role=='potier':
  orb(P(handx,-.12,handz),R(.15,.13,.22),'b58b6a','Hand_L','rock');band(P(handx,-.12,handz+.19),.08*unit,.024*unit,'b58b6a','Hand_L','rock')
 elif role=='druide':
  stick(1.51);gem(P(handx,-.06,1.60),R(.08,.07,.14),'77d19b','Hand_L','lume')
  for j in range(8):
   a=tau*j/8;leaf(P(.20*cos(a),.12*sin(a),chestz+.07),P(.33*cos(a),.15*sin(a),chestz-.16),.07*unit,P(0,.018,0),(-sin(a),cos(a),0),'4e6f3c','9dbd77','Chest',True,'fabric',7)
 elif role=='marchand':
  pack('875d3c',(.22,.15,.27));orb(P(handx,-.06,handz),R(.13,.09,.15),'a98254','Hand_L','leather');band(P(handx,-.06,handz+.11),.072*unit,.015*unit,Accent,'Hand_L','gold')
 elif role=='apothicaire':
  orb(P(handx,-.1,handz),R(.10,.10,.14),'7cbb88','Hand_L','lume');tube([P(handx,-.1,handz+.08),P(handx,-.1,handz+.18)],[.039*unit,.046*unit],'aa8860','Hand_L','wood',12,10)
  for s in [-1,1]:gem(P(s*.14,-.16,hipz+.04),R(.034,.02,.075),'a0cba1','Hips','lume')
 elif role=='jardinier':
  stick(.90);plate(P(handx,-.06,.16),P(handx,-.06,-.02),.12*unit,P(0,-.025,0),'Hand_L','8b9380','d2c7a3','metal',(1,0,0),14,17)
  for j in range(6):
   a=tau*j/6;leaf(P(.21*cos(a),.16*sin(a),chestz+.04),P(.35*cos(a),.22*sin(a),chestz+.17),.09*unit,P(0,.04,0),(-sin(a),cos(a),0),'387348','a4bd74','Chest',True,'fabric',8)
 elif role=='veilleur':
  stick(1.25);orb(P(handx,-.06,1.29),R(.095,.095,.105),'d5ad68','Hand_L','lume')
  for j in range(4):band(P(handx,-.06,1.20+j*.055),.105*unit,.012*unit,'a68d62','Hand_L','gold')
 # distinctive dialog and occupation clips; standardized animation names for engine.
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Hips',.024*sin(u));r('Chest',.035*sin(u),.022*sin(u),.035*cos(u));r('Neck',.025*sin(u));r('Head',.055*sin(u),0,.10*sin(u));r('Jaw',.025*sin(u));r('Tail',.08*sin(u),0,.18*sin(u));r('TailMid',.12*sin(u-.4),0,.20*sin(u-.5));r('Bag',.04*sin(u));r('Crest',.026*sin(u),.03*cos(u));l('Root',0,0,.012*unit*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   r('Ear_'+a,.075*sin(u+s));v=sin(u+s*pi/2);amp=.30 if k=='Walk' else .47 if k=='Run' else .027
   r('Leg_'+a,amp*v);r('Shin_'+a,-.62*amp*max(v,0));r('Foot_'+a,.24*amp*v)
   r('Arm_'+a,-(.72 if a=='R' else .20)*amp*v,s*.04*sin(u));r('Forearm_'+a,.09*sin(u));r('Hand_'+a,.05*sin(u))
  if k=='Talk':r('Jaw',.13*abs(sin(4*u))*h);r('Head',.10*sin(u));r('Forearm_R',-.48*h,.10*sin(u));r('Arm_R',-.20*h)
  if k=='Wave':r('Arm_R',-.34*h,.73*h);r('Forearm_R',-.95*h,.15*sin(3*u)*h);r('Hand_R',0,.28*sin(4*u)*h)
  if k=='Point':r('Arm_R',-.82*h,.18*h);r('Forearm_R',-.28*h);r('Head',0,0,-.22*h)
  if k=='Give':r('Arm_R',-.65*h);r('Forearm_R',-.51*h);r('Hand_R',-.22*h)
  if k=='Work':
   strength=.67 if role in ['charpentier','jardinier','gardien'] else .36
   r('Chest',.12*h);r('Head',.18*h);r('Arm_L',-strength*h+.17*sin(3*u)*h);r('Forearm_L',-.52*h+.22*sin(4*u)*h);r('Arm_R',-.29*h);r('Forearm_R',-.28*h+.12*cos(3*u)*h)
  if k=='Rest':l('Root',0,0,-.12*unit*h);r('Leg_L',-.50*h);r('Leg_R',-.50*h);r('Shin_L',.70*h);r('Shin_R',.70*h)
  if k=='Look_Around':r('Head',.07*sin(u),0,.45*sin(u));r('Chest',0,0,.10*sin(u))
  if k=='Celebrate':r('Arm_R',-.55*h,.85*h);r('Forearm_R',-.73*h);l('Root',0,0,.12*unit*h)
 render_anim('VEL_P%03d_%s'%(i,name),[('Idle',3.8),('Walk',1.8),('Run',1.12),('Talk',3.2),('Wave',2.4),('Point',2.3),('Give',2.6),('Work',3.2),('Rest',3.5),('Look_Around',3.4),('Celebrate',2.5)],anim)
_grid=Group.grid
def mobile_grid(self,n,m,fn,rev=False,loop=False):
 return _grid(self,max(7,round(n*.74)) if n>8 else n,max(6,round(m*.74)) if m>7 else m,fn,rev,loop)
if __name__=='__main__':
 Group.grid=mobile_grid
 for row in DATA:
  if len(sys.argv)==1 or str(row[0]) in sys.argv[1:]:build(row)
