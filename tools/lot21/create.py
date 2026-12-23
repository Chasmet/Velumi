"""VELUMI lot 21. Eight original hostile anatomies, procedural textured skin, original motions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lot02'))
from create import *
M.update({'horn':('Chitine et ivoire',.49,.08,'scale',None),'plume':('Fibres',.8,0,'wing',None),
          'violet':('Brume violette',.45,0,None,[.34,.04,.48]),'red':('Sève corrosive',.39,0,None,[.65,.085,.025]),
          'cyan':('Cristal pâle',.35,.2,None,[.08,.32,.5]),'moss':('Mousse humide',.85,0,'leaf',None)})
# Mobile geometry sampling, preserving silhouette and skin weights.
_grid = Group.grid
def mobile_grid(self,n,m,fn,rev=False,loop=False):
 return _grid(self,max(5,round(n*.69)),max(4,round(m*.69)),fn,rev,loop)
Group.grid=mobile_grid
def gradient(a,b):return lambda t,u,p:mix(a,b,.12+.68*t+.12*sin(7*u+9*t)**2)
def tapered(p,q,w,bend,b,c1,c2,mat='fur',axis=(1,0,0),n=14,m=14):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  a=tau*u;f=sin(pi*t)**.70;pos=p+d*t+bend*sin(pi*t)+ax*cos(a)*w*f+no*sin(a)*w*f*.22
  return pos,mix(c1,c2,.20+.57*t+.16*abs(cos(a))),(u,t),b(t) if callable(b) else b
 gs[mat].grid(n,m,fn,False,True)
def horn(p,q,r,b,c1,c2,mat='horn',bend=(0,0,0)):
 p,q,d=V(p),V(q),V(bend)
 tube([p,p*.65+q*.35+d,p*.28+q*.72+d*.5,q],[r,r*.75,r*.42,.002],gradient(c1,c2),b,mat,13,16)
def teeth(x,y,z,wide,count,b,dir=1,size=.07):
 for i in range(count):
  px=x+wide*(i/(count-1)-.5)
  horn((px,y,z),(px,y-.012,z+dir*size),size*.28,b,'a59470','e9dfbc')
def eye_pair(x,y,z,r,b,c='f0b858'):
 for s in [-1,1]:eye((s*x,y,z),(r,r*.62,r*.85),b,c)
def plate(p,r,c,b,mat='horn'):
 # ridged organic shield, not an unmodified sphere
 def shape(v):
  a=atan2(v[1],v[0]);f=1+.06*cos(a*7)+.035*sin(v[2]*16);return v*f
 pearl(p,r,c,b,mat,25,18,fun=shape)
def articulated(name,side,pts,radii,parent,col,mat='scale',toe=True):
 a=joint(name+'_'+side,pts[0],parent);b=joint(name+'Mid_'+side,pts[1],a);c=joint(name+'Tip_'+side,pts[2],b)
 limb(pts[:3],radii[:3],col,a,b,mat,17,18)
 limb(pts[1:],radii[1:],col,b,c,mat,15,17)
 for idx in [1,2]:orb(pts[idx],(radii[idx]*1.04,)*3,col,b if idx==1 else c,mat,17,11)
 if toe:
  x,y,z=pts[-1];rr=radii[-1]
  for j in [-1,0,1]:horn((x+j*rr*.48,y,z),(x+j*rr*.7,y-rr*1.6,max(.015,z-rr*.45)),rr*.43,c,'544b3d','d3c7a6')
 return a,b,c
def run_pose(name,clips,style,legs=(),arms=(),wings=(),segments=(),att='Head',jaw=None,height=1):
 """Locomotion and attack styles use the articulated chains; distinct anticipation/strike trajectories."""
 def anim(k,t,r,l,sc):
  u=t*tau;env=sin(pi*t)**2;fast=sin(2*u);walk=k in ('Walk','Run','Scuttle','Crawl','Charge');flight=k in ('Fly','Dive','Hover','Dash','Swim');strike=k in ('Attack','Pounce','Sting','Bite','Spore_Burst','Crystal_Burst','Claw_Sweep','Venom_Strike','Dive');wind=k=='Anticipation';hurt=k=='Hit_Reaction';ret=k=='Retreat';down=k=='Defeat_Preview'
  moving=walk or ret;power=.62 if k in ('Run','Charge') else .34 if moving else .035
  if style=='many':power*=.66
  l('Root',0,-height*.20*env if strike else height*.11*env if ret else 0,height*((.06*sin(2*u) if moving else .018*sin(u)) + (.15*env if strike and style in ('wolf','spider') else 0) - (.26*env if down else 0)))
  if 'Body' in bones:r('Body',(.14*env if wind else -.22*env if strike else .095*sin(4*u)*env if hurt else .7*env if down else .03*sin(u)),0,(.23*sin(u)*env if hurt else .035*sin(u)))
  if att in bones:r(att,-.14*env if wind else .38*env if strike else .12*sin(u),0,.23*sin(u)*env if hurt else .06*sin(u))
  if jaw:r(jaw,.62*env if strike else .22*env if wind else .04*(1+sin(u)))
  for i,(a,b,c) in enumerate(legs):
   ph=u+pi*(i%2)+i*.55 if style in ('spider','many','insect') else u+pi*(i//2+i%2)
   v=sin(ph);side=-1 if 'L' in a else 1
   r(a,power*v-.28*env if down else power*v,0,side*(.20*env if wind else -.18*env if strike else 0))
   r(b,-power*.8*max(v,0)+(.36*env if down else 0));r(c,power*.3*v)
  for i,(a,b,c) in enumerate(arms):
   s=-1 if i%2==0 else 1
   r(a,-.42*env if wind else -1.45*env if strike else .26*sin(u)*power, s*.24*env if strike else 0,s*.22*sin(u)*power)
   r(b,-.9*env if strike else .35*env if wind else .09*sin(u));r(c,.35*env if strike else .04*sin(u))
  for i,(a,b,c) in enumerate(wings):
   s=-1 if a.endswith('_L') else 1
   amp=.70 if flight or strike else .13
   r(a,0,s*amp*sin(3*u),s*.12*cos(3*u));r(b,0,s*.35*amp*sin(3*u-.4));r(c,0,s*.22*amp*sin(3*u-.8))
  for i,b in enumerate(segments):
   amp=.29 if moving or flight else .12
   r(b,.11*sin(u-i*.31)+(.18*env if strike else 0),0,amp*sin(u-i*.52))
  if style=='fungus' and strike:
   sc('Head',1+.12*env,1+.12*env,1-.10*env)
   if 'Sack' in bones:sc('Sack',1+.31*env,1+.31*env,1+.36*env)
  if style=='insect' and 'Stinger' in bones and strike:
   r('Abdomen',.72*env);r('Stinger',-.55*env)
  if style=='insect' and 'Mandible_L' in bones:
   for s,a in [(-1,'L'),(1,'R')]:r('Mandible_'+a,0,0,s*(.30*env if wind else -.42*env if strike else .03*sin(u)))
  if style in ('spirit','fungus'): 
   if 'Body' in bones:sc('Body',1+.09*env if strike else 1+.025*sin(u),1+.09*env if strike else 1+.025*sin(u),1-.10*env if wind else 1+.035*sin(u))
  if style in ('spirit','insect') and flight:l('Root',0,0,height*(.14+.09*sin(2*u)))
  if style=='spirit' and strike:l('Root',0,-height*.14*env,height*.18*env)
 render_anim(name,clips,anim)
def clips(motion='Walk',attack='Attack'):
 return [('Idle',2.8),(motion,1.3),('Anticipation',1.05),(attack,1.2),('Hit_Reaction',.68),('Retreat',1.25),('Defeat_Preview',1.6)]
def thorn():
 start();joint('Body',(0,.03,.77),'Root');joint('Head',(0,-.12,1.42),'Body')
 skin=gradient('2b3c23','7d6940');orb((0,.03,.85),(.36,.26,.56),skin,'Body','bark',42,30)
 orb((0,-.205,1.02),(.22,.10,.245),'202d23','Body','rock',26,19);gem((0,-.30,1.03),(.13,.06,.18),'bbf474','Body','gem')
 orb((0,-.16,1.53),(.33,.25,.31),gradient('483327','a18a62'),'Head','bark',38,27)
 eye_pair(.13,-.39,1.59,.074,'Head','d7bf45')
 line([(-.18,-.399,1.44),(0,-.44,1.42),(.18,-.399,1.44)],.025,'231b13','Head','ink',12,12)
 arms=[];legs=[]
 for s,side in [(-1,'L'),(1,'R')]:
  arms.append(articulated('Briar',side,[(s*.30,0,1.2),(s*.60,-.04,.95),(s*.73,-.24,.62),(s*.71,-.30,.42)],[.15,.12,.10,.085],'Body',skin,'bark',False))
  legs.append(articulated('RootLeg',side,[(s*.22,.05,.54),(s*.32,.11,.34),(s*.30,-.04,.12),(s*.35,-.18,.065)],[.15,.12,.085,.068],'Body',skin,'bark'))
  for j in range(5):
   p=(s*(.25+.085*j),.02,1.31-j*.16);horn(p,(s*(.57+.075*j),.18,1.65-j*.16),.070,arms[-1][0] if j<2 else arms[-1][1],'523b2a','bd9373','bark')
  for j in range(4):
   p=(s*.20,.025,1.62+j*.04);q=(s*(.36+.07*j),.08,1.91+.045*j)
   horn(p,q,.07-j*.009,'Head','685439','c3ab65','bark',(0,.04,.02))
  for j in range(6):
   p=(s*(.18+.08*sin(j)),.16,.54+j*.133);q=(s*(.38+.10*sin(j)),.25,.84+j*.14)
   leaf(p,q,.075,(0,.07,0),(1,0,0),'27472b','9fa34b','Body',True,'fabric',10)
 for j in range(7):
  p=(.20*sin(j),.25,.55+j*.14);q=(.39*sin(j),.45,.76+j*.14)
  horn(p,q,.065,'Body','584734','bf8e5e','bark')
 run_pose('VEL_X001_Roncegriffe',clips('Walk','Claw_Sweep'),'biped',legs,arms,height=1.6)
def wolf():
 start();joint('Body',(0,.20,.63),'Root');joint('Chest',(0,-.30,.74),'Body');joint('Head',(0,-.57,.82),'Chest');joint('Jaw',(0,-.76,.70),'Head');joint('Tail',(0,.63,.64),'Body');joint('TailMid',(0,.94,.65),'Tail')
 skin=gradient('1b2431','596372');orb((0,.20,.65),(.27,.53,.27),skin,'Body','fur',43,29);orb((0,-.29,.73),(.32,.33,.36),skin,'Chest','fur',36,24)
 tube([(0,-.42,.78),(0,-.59,.88),(0,-.79,.815),(0,-1.035,.74)],[(.24,.25),(.26,.26),(.18,.16),(.12,.10)],skin,'Head','fur',31,27)
 orb((0,-1.02,.76),(.125,.075,.075),'242331','Head','ink',24,15);orb((0,-.85,.65),(.15,.23,.07),'3d4353','Jaw','fur',30,20)
 teeth(0,-.96,.687,.22,6,'Jaw',1,.065);teeth(0,-.93,.75,.22,6,'Head',-1,.073)
 legs=[]
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.19,-.80,.91),(.071,.044,.069),'Head','d56bf7')
  tapered((s*.16,-.51,1.02),(s*.32,-.46,1.40),.105,(0,.04,0),'Head','333a4f','848397','fur',(0,1,0))
  tapered((s*.18,-.56,1.07),(s*.30,-.51,1.35),.057,(0,-.02,0),'Head','302a39','775889','fur',(0,1,0))
  legs.append(articulated('Foreleg',side,[(s*.21,-.35,.64),(s*.23,-.33,.35),(s*.22,-.38,.13),(s*.23,-.46,.06)],[.135,.098,.069,.061],'Chest',skin,'fur'))
  legs.append(articulated('Hindleg',side,[(s*.22,.53,.62),(s*.28,.68,.35),(s*.24,.48,.12),(s*.25,.41,.06)],[.16,.105,.068,.064],'Body',skin,'fur'))
  for j in range(8):
   p=(s*(.20+.07*sin(j)),.06-.065*j,.82+.045*j);q=(s*(.42+.06*sin(j)),.14-.052*j,1.02+.045*j)
   tapered(p,q,.067,(0,.03,.025),'Chest' if j>3 else 'Body','3d4259','8992a4','fur',(0,1,0))
  for j in range(6):gem((s*.26,.48-j*.13,.68+.095*sin(j*.45)),(.026,.034,.048),'bf70f8','Body','violet')
 tube([(0,.60,.65),(0,.80,.69),(.04,1.02,.79),(.08,1.30,.85)],[.13,.14,.10,.001],skin,lambda t:W('Tail','TailMid',S(.15,.78,t)),'fur',25,27)
 for j in range(8):horn((0,-.20+.11*j,.99-.03*j),(.04,.0+.11*j,1.19-.03*j),.065,'Chest' if j<3 else 'Body','3c394e','a8a0bd','horn')
 run_pose('VEL_X002_Noctyr',clips('Run','Pounce'),'wolf',legs,segments=['Tail','TailMid'],jaw='Jaw',height=1.1)
def fungus():
 start();joint('Body',(0,0,.39),'Root');joint('Head',(0,0,.91),'Body');joint('Sack',(0,.26,.72),'Body')
 skin=gradient('55413e','ceb394')
 tube([(0,.01,.16),(0,0,.32),(0,-.06,.64),(0,0,.97)],[(.29,.25),(.30,.27),(.19,.18),(.25,.23)],skin,'Body','fur',34,31)
 # a continuous irregular cap with flared rim and concentric gill ridges
 def cap(u,t):
  a=u*tau;rad=(sin(pi*t)**.64)*(.63+.06*sin(5*a));z=.91+.53*t+.12*sin(pi*t)*cos(3*a);return (rad*cos(a),rad*sin(a),z),mix('8c452e','e0a653',.23+.6*t+.1*sin(a*8)),(u,t),'Head'
 gs['bark'].grid(48,27,cap,False,True)
 for j in range(34):
  a=j*tau/34;line([(0,0,.91),(.22*cos(a),.22*sin(a),.95),(.45*cos(a),.45*sin(a),1.01),(.55*cos(a),.55*sin(a),1.04)],.012,'d1a46b','Head','wood',8,12)
 for j in range(23):
  a=j*2.399;r=.16+.40*((j*7)%23)/23;z=1.35-.13*(r/.6)
  orb((r*cos(a),r*sin(a),z),(.073,.061,.035),gradient('b49d60','f3cf86'),'Head','rock',15,10)
 eye_pair(.115,-.224,.69,.068,'Body','dbef80')
 orb((0,-.247,.49),(.13,.065,.09),'262922','Body','ink',26,18)
 for j in range(7):
  a=(j-3)*.40;orb((.16*sin(a),-.26,.49+.09*cos(a)),(.032,.025,.042),'e2b864','Body','horn',12,7)
 legs=[]
 for j in range(4):
  a=tau*j/4+pi/4;d=V([cos(a),sin(a),0]);p=d*.20+V([0,0,.30]);q=d*.37+V([0,0,.17]);r=d*.47+V([0,0,.07]);st=d*.59+V([0,0,.035]);legs.append(articulated('Mycelium'+str(j),'L' if j%2==0 else 'R',[p,q,r,st],[.11,.087,.07,.045],'Body',skin,'fur',False))
 for j in range(7):
  a=j*2.399;p=(.19*cos(a),.19*sin(a)+.21,.66+.07*sin(j));orb(p,(.10,.09,.13),'6d623b','Sack','moss',20,16);gem((p[0],p[1],p[2]+.095),(.055,.058,.068),'badb63','Sack','gem')
 run_pose('VEL_X003_Sporox',clips('Crawl','Spore_Burst'),'fungus',legs,segments=['Sack'],height=1.3)
def sentinel():
 start();joint('Body',(0,0,.88),'Root');joint('Head',(0,-.06,1.43),'Body')
 # central quartz heart, floating crystal crown and three orbiting splinters
 gem((0,0,.94),(.28,.26,.55),'5d8793','Body','cyan')
 orb((0,-.06,1.40),(.26,.22,.21),'313e49','Head','rock',31,21)
 gem((0,-.275,1.43),(.16,.06,.09),'75e9ef','Head','cyan')
 arms=[];segments=[]
 for j in range(3):
  a=tau*j/3+pi/6;d=V([cos(a),sin(a),0]);p=d*.47+V([0,0,1.02]);q=d*.68+V([0,0,.76]);r=d*.60+V([0,0,.44])
  A=joint('Shard_'+str(j),p,'Body');B=joint('ShardMid_'+str(j),q,A);C=joint('ShardTip_'+str(j),r,B)
  gem(p,(.22,.19,.38),'788baf',A,'rock');gem(q,(.19,.13,.23),'659bb5',B,'cyan');gem(r,(.10,.12,.18),'535b8d',C,'rock');arms.append((A,B,C))
  for i in range(3):
   pp=p+d*.14+V([0,0,i*.16-.15]);gem(pp,(.082,.07,.15),'9ee4f4',A,'cyan')
 for j in range(7):
  a=tau*j/7;d=V([cos(a),sin(a),0]);p=d*.25+V([0,0,1.55]);q=d*.36+V([0,0,1.90+.10*sin(j)]);horn(p,q,.095,'Head','394b68','c7e9f4','rock')
 for j in range(11):
  a=tau*j/11;p=(.37*cos(a),.37*sin(a),.38+.06*sin(a*3));gem(p,(.085,.085,.15),'619bc7','Body','cyan')
 run_pose('VEL_X004_Quartzor',clips('Hover','Crystal_Burst'),'spirit',arms=arms,height=1.6)
def wasp():
 start();joint('Body',(0,0,.82),'Root');joint('Head',(0,-.32,.89),'Body');joint('Abdomen',(0,.23,.80),'Body');joint('Stinger',(0,.63,.60),'Abdomen')
 skin=gradient('6a4226','dca350')
 orb((0,0,.84),(.20,.29,.22),skin,'Body','scale',37,25);orb((0,-.32,.88),(.205,.205,.20),gradient('73431b','bc8a45'),'Head','horn',35,24)
 tube([(0,.20,.84),(0,.35,.80),(0,.60,.68),(0,.70,.57)],[(.12,.13),(.23,.24),(.22,.20),(.08,.10)],lambda t,a,p:mix('372322','d99b42',.15+.8*(.5+.5*cos(t*tau*4))**2),'Abdomen','scale',30,32)
 horn((0,.66,.57),(0,.84,.30),.093,'Stinger','744322','c8c0ab')
 eye_pair(.128,-.496,.94,.105,'Head','db602f')
 legs=[]; wings=[]
 for s,side in [(-1,'L'),(1,'R')]:
  ant=joint('Feel_'+side,(s*.075,-.35,1.00),'Head');horn((s*.075,-.35,1.00),(s*.27,-.63,1.22),.027,ant,'8b632b','efc076','horn',(s*.025,-.03,.12))
  for j in range(3):
   y=-.13+j*.16;legs.append(articulated('Leg'+str(j),side,[(s*.12,y,.78),(s*.31,y-.08,.68),(s*.38,y,.32),(s*.44,y-.10,.23)],[.046,.043,.033,.026],'Body',skin,'horn'))
  # two curved, venated, overlapping wing membranes per side
  for j in range(2):
   p=(s*.15,.04+j*.16,.98);q=(s*(.61-j*.10),.07+j*.16,1.19-j*.11);t=(s*(1.06-j*.22),.28+j*.25,1.22-j*.12)
   A=joint('Wing'+str(j)+'_'+side,p,'Body');B=joint('WingMid'+str(j)+'_'+side,q,A);C=joint('WingTip'+str(j)+'_'+side,t,B)
   tapered(p,t,.17-j*.035,(0,.075,.09),lambda v:W(A,B,S(.12,.63,v)) if v<.61 else W(B,C,S(.61,.97,v)),'9fa8ab','e0d9ab','wing',(0,1,0),20,22);line([p,q,t],.014,'b39d6c',A,'trim',7,18)
   for i in range(4):
    a=V(p)*(.8-i*.16)+V(t)*(.2+i*.16);line([a,a+V([s*.07,.07,.022]),a+V([s*.10,.11,.019])],.007,'d4b989',B,'trim',7,7)
   wings.append((A,B,C))
 run_pose('VEL_X005_Vespicore',clips('Fly','Sting'),'insect',legs,wings=wings,segments=['Abdomen','Stinger','Feel_L','Feel_R'],height=1.0)
def beetle():
 start();joint('Body',(0,.13,.50),'Root');joint('Head',(0,-.44,.52),'Body');joint('Jaw',(0,-.58,.44),'Head')
 skin=gradient('23372d','6f8560')
 orb((0,.18,.48),(.47,.59,.37),skin,'Body','scale',44,30);orb((0,-.41,.54),(.29,.30,.23),gradient('253c36','73928a'),'Head','horn',38,25)
 eye_pair(.19,-.66,.59,.077,'Head','eca65b')
 legs=[];arms=[]
 for s,side in [(-1,'L'),(1,'R')]:
  p=(s*.13,-.56,.52);q=(s*.26,-.86,.55);tip=(s*.10,-1.10,.62)
  A=joint('Mandible_'+side,p,'Head');B=joint('MandibleMid_'+side,q,A);C=joint('MandibleTip_'+side,tip,B)
  limb([p,(s*.36,-.72,.54),q,tip],[.11,.13,.10,.008],gradient('382c25','c49f63'),A,B,'horn',22,28);arms.append((A,B,C))
  for j in range(3):
   y=-.26+j*.36;legs.append(articulated('Leg'+str(j),side,[(s*.25,y,.42),(s*.57,y+.04,.44),(s*.68,y-.05,.15),(s*.76,y-.15,.055)],[.083,.076,.044,.035],'Body',skin,'horn'))
  # separate wing covers, layered bands and damage-resistant ridges
  e=joint('Elytron_'+side,(s*.12,-.15,.65),'Body');plate((s*.22,.22,.69),(.29,.57,.23),gradient('335147','a19e65'),e,'horn')
  for j in range(5):
   p=(s*(.08+j*.075),-.23,.80+.06*sin(j));q=(s*(.085+j*.066),.67,.67+.04*sin(j));line([p,(s*(.13+j*.081),.22,.92-.017*j),q],.023,'405c4c',e,'scale',9,20)
   gem((s*(.12+j*.06),.24,.91-.026*j),(.036,.054,.028),'c7b66a',e,'amber')
  for j in range(4):horn((s*.27,.03+j*.15,.48),(s*.57,.10+j*.15,.47),.071,'Body','47554c','b6a273')
 horn((0,-.46,.73),(0,-.83,1.00),.13,'Head','57634b','cbb582','horn',(0,-.06,.09))
 run_pose('VEL_X006_Carapax',clips('Charge','Bite'),'insect',legs,arms,segments=['Elytron_L','Elytron_R'],jaw='Jaw',height=.9)
def spider():
 start();joint('Body',(0,-.01,.50),'Root');joint('Abdomen',(0,.34,.65),'Body');joint('Head',(0,-.28,.47),'Body');joint('Jaw',(0,-.42,.39),'Head')
 skin=gradient('332a38','80616a')
 orb((0,.32,.67),(.40,.48,.34),skin,'Abdomen','fur',45,30);orb((0,-.09,.49),(.29,.33,.22),gradient('433547','876775'),'Body','scale',38,26);orb((0,-.32,.48),(.24,.23,.17),skin,'Head','fur',34,23)
 for j in range(6):
  a=(j-2.5)*.33;eye((.23*sin(a),-.512-.03*cos(a),.49+.12*cos(a)),(.047,.031,.048),'Head','d84d4a')
 legs=[]
 for s,side in [(-1,'L'),(1,'R')]:
  for j in range(4):
   y=-.28+j*.17;d=(j-1.6)*.20
   pts=[(s*.17,y,.54),(s*(.53+.07*sin(j)),y+d,.84-.06*j),(s*(.83+.08*sin(j)),y+d*1.5,.20),(s*(.96+.12*sin(j)),y+d*1.9,.025)]
   legs.append(articulated('Leg'+str(j),side,pts,[.075,.062,.047,.029],'Body',skin,'fur',False))
   for k in range(4):
    p=V(pts[1])*.7+V(pts[2])*.3+V([s*.013,0,-.045*k]);horn(p,p+V([s*.10,.01,.04]),.019,legs[-1][1],'6e5469','ad8991','horn')
  for j in range(3):gem((s*(.13+.07*j),.36,.98-.04*j),(.055,.067,.039),'d86582','Abdomen','red')
  horn((s*.11,-.43,.41),(s*.19,-.65,.22),.076,'Jaw','56404b','d3bdac','horn',(s*.07,-.04,.01))
 for j in range(6):horn((0,.05+j*.10,.92-.015*j),(.02,.13+j*.10,1.11-.025*j),.07,'Abdomen','5b4558','a67483')
 run_pose('VEL_X007_Araknyx',clips('Scuttle','Venom_Strike'),'spider',legs,segments=['Abdomen'],jaw='Jaw',height=.9)
def centipede():
 start();joint('Body',(0,-.45,.31),'Root');joint('Head',(0,-.68,.37),'Body');joint('Jaw',(0,-.83,.29),'Head')
 skin=gradient('372d2b','ae673b');segments=[];legs=[]
 orb((0,-.68,.37),(.22,.23,.18),skin,'Head','scale',34,24);eye_pair(.125,-.86,.44,.066,'Head','ed9270')
 for j in range(9):
  y=-.41+j*.22;p=(0,y,.31+.025*sin(j));par='Body' if j==0 else segments[-1];b=joint('Segment_'+str(j),p,par);segments.append(b)
  r=.21-.009*j;plate(p,(r,.151,r*.80),gradient('624033','c19258'),b,'scale')
  plate((0,y,.31+r*.63),(r*.91,.123,.068),'9a683d',b,'horn')
  for s,side in [(-1,'L'),(1,'R')]:
   legs.append(articulated('Leg'+str(j),side,[(s*r*.77,y,.31),(s*(r+.10),y-.036,.25),(s*(r+.19),y+.08,.06),(s*(r+.25),y+.035,.018)],[.041,.035,.025,.015],b,skin,'horn',False))
   horn((s*r*.72,y,.40),(s*(r+.07),y+.09,.49),.046,b,'50332b','e9a365')
  gem((0,y-.025,.31+r*.92),(.046,.065,.029),'ed9e49',b,'amber')
 for s,side in [(-1,'L'),(1,'R')]:
  horn((s*.13,-.79,.34),(s*.27,-1.05,.21),.074,'Jaw','6e4935','e4c29b','horn',(s*.08,-.04,0))
  horn((s*.07,-.72,.46),(s*.30,-1.12,.68),.027,'Head','9c673d','f1ba6d','horn',(s*.04,-.06,.12))
  horn((s*.085,1.31,.31),(s*.29,1.65,.51),.056,segments[-1],'8a5737','dba976')
 run_pose('VEL_X008_Millebraise',clips('Crawl','Bite'),'many',legs,segments=segments,jaw='Jaw',height=.65)
if __name__=='__main__':
 for k in sys.argv[1:] or ['thorn','wolf','fungus','sentinel','wasp','beetle','spider','centipede']:globals()[k]()
