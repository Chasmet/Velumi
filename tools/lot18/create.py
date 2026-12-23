"""VELUMI adventure kit — 50 original static GLBs; all scale in meters."""
from pathlib import Path
import sys,importlib.util
p=Path(__file__).resolve().parents[1]/'lot17'/'create.py'
spec=importlib.util.spec_from_file_location('structures',p);env=importlib.util.module_from_spec(spec);spec.loader.exec_module(env)
from math import *
from random import Random
from meshkit import *
M=env.M;block=env.block;timber=env.timber;rod=env.rod;rock=env.rock;stone=env.stone;face=env.face;moss=env.moss;ROOT=env.ROOT
M.update({
 'leather':('Cuir souple',.78,0,'hide',None),'cloth':('Tissu tissé',.89,0,'woven',None),'paper':('Papier ancien',.94,0,'parchment',None),'gold':('Laiton gravé',.37,.68,None,None),
 'ceramic':('Céramique artisanale',.58,0,'clay',None),'wicker':('Osier tressé',.86,0,'woven',None),'food':('Aliment',.84,0,'leaf',None),'crystal':('Cristal taillé',.26,.12,None,[.055,.15,.13]),'wax':('Cire',.74,0,None,None),'coal':('Charbon',.96,0,'stone',None),'flame':('Flamme stylisée',.46,0,None,[.84,.28,.045]),
})
M['wood']=('Bois vieilli',.88,0,'woodgrain',None);M['rope']=('Corde de chanvre',.88,0,'woven',None)
rng=Random(5)
def orb(p,r,c,mat='food',n=20,m=13):pearl(p,r,c,ROOT,mat,n,m)
def lathe(p,profile,c,mat='ceramic',n=32):
 p=V(p)
 def f(u,t):
  a=u*tau;pos=t*(len(profile)-1);i=min(int(pos),len(profile)-2);k=pos-i;r=profile[i][0]*(1-k)+profile[i+1][0]*k;z=profile[i][1]*(1-k)+profile[i+1][1]*k
  tone=mix(c,'d5b98b',.06+.10*sin(a*8+t*4)**2) if mat not in ['gold','metal','crystal','glass','flame'] else c
  return p+V([r*cos(a),r*sin(a),z]),tone,(u,t),ROOT
 gs[mat].grid(n,len(profile)-1,f,False,True)
def ring(p,R,r,mat='gold',c='ceab5a',axis='z',n=28,m=9):
 p=V(p)
 def f(u,t):
  a=u*tau;b=t*tau;v=V([(R+r*cos(b))*cos(a),(R+r*cos(b))*sin(a),r*sin(b)])
  if axis=='y':v=v[[0,2,1]]
  if axis=='x':v=v[[2,0,1]]
  return p+v,c,(u,t),ROOT
 gs[mat].grid(n,m,f,False,True)
def crystal(p,size,c='63c49d',n=6):
 x,y,z=size;p=V(p);rings=[]
 for zz,rr,ang in [(0,.18,0),(.16,1,0),(.72,.88,0),(1,.06,.37)]:
  rings.append([p+V([x*rr*cos(a+ang),y*rr*sin(a+ang),z*zz]) for a in np.linspace(0,tau,n,endpoint=False)])
 for j in range(3):
  for i in range(n):face([rings[j][i],rings[j][(i+1)%n],rings[j+1][(i+1)%n],rings[j+1][i]],'crystal',mix(c,'ddfff0',.10+.47*((i+j)%3)/2))
 face(rings[0][::-1],'crystal',c);face(rings[-1],'crystal','cbfff4')
def disc(p,R,H,c,mat='gold',n=32):lathe(p,[(0,0),(R*.94,0),(R,.05*H),(R,H*.95),(R*.94,H),(0,H)],c,mat,n)
def band(p,size,mat='metal',c='777b77'):block(p,size,mat,c,bevel=.13)
def plate(points,depth,mat,c):
 """Flat XY silhouette extruded in Z."""
 a=[(*p,0) for p in points];b=[(*p,depth) for p in points];face(a[::-1],mat,c);face(b,mat,c)
 for i in range(len(a)):face([a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]],mat,mix(c,'473b2c',.19))
def pouch(p=(0,0,0),color='8c613b',scale=1):
 x,y,z=p;s=scale;orb((x,y,z+.17*s),(.20*s,.135*s,.19*s),color,'leather')
 lathe((x,y,z+.30*s),[(.11*s,0),(.085*s,.06*s),(.12*s,.10*s)],color,'leather',24)
 ring((x,y,z+.355*s),.090*s,.015*s,'rope','bba27a')
 for dx in [-.10,.10]:rod((x,y,z+.36*s),(x+dx*s,y-.12*s,z+.265*s),.008*s,'rope','c7ac82')
def strap(p,size,c='8b6038'):block(p,size,'leather',c,bevel=.15)
def chest():
 for j in range(5):timber((0,(j-2)*.108,.045),(.82,.10,.09))
 # wooden sides, arch lid made of curved segments
 for j in range(4):
  z=.09+j*.10
  for s in [-1,1]:
   timber((0,s*.27,z),(.88,.09,.095));timber((s*.44,0,z),(.085,.51,.095))
 for i in range(10):
  a=pi*i/10;b=pi*(i+1)/10;rr=.283
  pts=[(-.45,rr*cos(a),.44+rr*sin(a)),(.45,rr*cos(a),.44+rr*sin(a)),(.45,rr*cos(b),.44+rr*sin(b)),(-.45,rr*cos(b),.44+rr*sin(b))]
  face(pts,'wood',env.colj('684927','a87948'))
 for s in [-1,1]:
  P=[(s*.34,.285*cos(a),.44+.285*sin(a)) for a in np.linspace(0,pi,15)];tube(P,[.030]*15,'9a8757',ROOT,'gold',8,20)
  for y in [-.29,.29]:band((s*.34,y,.23),(.075,.035,.43),'gold','988359')
 for x in [-.45,.45]:
  pts=[(x,.278*cos(a),.44+.278*sin(a)) for a in np.linspace(0,pi,17)];face(pts,'wood','735130')
 band((0,-.325,.43),(.19,.035,.19),'gold','c5a366');orb((0,-.354,.43),(.028,.014,.042),'3d3121','metal',12,9)
def lantern():
 lathe((0,0,0),[(0,0),(.16,0),(.17,.04),(.13,.065),(.12,.10)],'a98d54','gold')
 for s in [-1,1]:
  for t in [-1,1]:rod((s*.095,t*.095,.08),(s*.095,t*.095,.33),.014,'gold','bca268')
 # luminous enclosed core with cage
 lathe((0,0,.07),[(.115,0),(.112,.25),(.115,.26)],'d3a158','glass')
 lathe((0,0,.33),[(.17,0),(.16,.035),(.10,.105),(.035,.12),(0,.12)],'a99057','gold')
 ring((0,0,.49),.066,.012,'metal','7d7258','y')
def bottle(color='5da9a0',label=True):
 lathe((0,0,0),[(0,0),(.11,0),(.14,.035),(.15,.16),(.12,.23),(.057,.28),(.055,.37),(.072,.38),(.072,.41),(.041,.41)],color,'ceramic')
 disc((0,0,.398),.047,.07,'956d3f','wood')
 if label:
  lathe((0,0,.075),[(.152,0),(.153,.085)],'cfb789','paper')
  ring((0,0,.117),.154,.006,'gold','a78a50')
def barrel():
 lathe((0,0,0),[(0,0),(.27,0),(.30,.09),(.36,.34),(.36,.47),(.30,.73),(.27,.80),(0,.80)],'9a7447','wood',36)
 for z,r in [(.09,.303),(.31,.353),(.50,.353),(.72,.303)]:lathe((0,0,z),[(r,0),(r+.015,.014),(r+.015,.064),(r,.076)],'7d7a63','metal')
def crate():
 for k in range(5):timber((0,(k-2)*.14,.05),(.71,.133,.085))
 for k in range(5):
  z=.12+k*.14
  for s in [-1,1]:
   timber((0,s*.35,z),(.77,.08,.133));timber((s*.35,0,z),(.08,.70,.133))
 for s in [-1,1]:
  for yy in [-.355,.355]:timber((s*.355,yy,.39),(.12,.12,.76),c='684f31')
  rod((-.32,s*.402,.13),(.32,s*.402,.66),.045)
def book(opened=False):
 if not opened:
  block((0,0,.04),(.37,.48,.073),'paper','d5c297');strap((0,0,.085),(.41,.51,.035),'344e39');strap((0,0,.005),(.41,.51,.027),'344e39')
  strap((-.207,0,.046),(.044,.51,.12),'78603b')
  for y in [-.16,.16]:band((-.20,y,.052),(.056,.035,.13),'gold','bd9d59')
  ring((0,0,.108),.10,.010,'gold','c6ab67');crystal((0,0,.11),(.035,.035,.055),'89bd93')
 else:
  for s in [-1,1]:
   pos=(s*.205,0,.04);block(pos,(.405,.50,.07),'paper','d0c49d',bevel=.03)
   strap((s*.21,0,.005),(.43,.53,.025),'664139')
   for k in range(8):band((s*.20,-.16+k*.044,.078),(.30,.009,.006),'wood','7e694e')
  rod((0,-.25,.04),(0,.25,.04),.028,'leather','6f4a32')
def make(i,name):
 gs.clear();bones.clear();bone(ROOT,(0,0,0));env.rng.seed(5100+i);rng.seed(5100+i)
 if i==1:chest()
 elif i==2:crate()
 elif i==3:barrel()
 elif i==4:
  # wicker basket with weave and carry handle
  lathe((0,0,0),[(0,0),(.17,0),(.24,.10),(.29,.26),(.30,.32),(.265,.32),(.25,.27),(.17,.06),(0,.06)],'b5935f','wicker')
  for j in range(7):ring((0,0,.05+j*.044),.19+j*.016,.013,'rope','c1a16d')
  for k in range(18):
   a=tau*k/18;rod((.18*cos(a),.18*sin(a),.05),(.298*cos(a),.298*sin(a),.32),.012,'rope','93703e')
  P=[(.30*cos(a),0,.31+.34*sin(a)) for a in np.linspace(0,pi,20)];tube(P,[.026]*20,'b2925d',ROOT,'rope',10,20)
 elif i==5:pouch()
 elif i==6:
  orb((0,0,.30),(.26,.17,.29),'796145','leather');strap((0,-.15,.32),(.45,.09,.44),'765436');strap((0,-.203,.43),(.46,.065,.22),'a28156')
  for s in [-1,1]:strap((s*.15,-.245,.32),(.052,.026,.29),'5b4431');band((s*.15,-.265,.28),(.075,.023,.070),'gold','b49b60');ring((s*.15,.12,.36),.16,.023,'leather','654b34','x')
  rod((-.13,.15,.56),(.13,.15,.56),.028,'leather','58422f')
 elif i==7:lantern()
 elif i==8:
  rod((0,0,.02),(0,0,.48),.035,'wood','795b37')
  lathe((0,0,.36),[(.05,0),(.075,.10),(.08,.16),(.055,.18)],'c2a277','cloth')
  lathe((0,0,.49),[(.045,0),(.071,.07),(.053,.17),(.024,.23),(0,.27)],'ffad53','flame',16)
 elif i==9:
  lathe((0,0,0),[(0,0),(.085,0),(.091,.018),(.09,.21),(.081,.24),(.015,.237),(0,.24)],'e5cf93','wax')
  rod((0,0,.23),(0,0,.28),.008,'coal','37332c');orb((.007,0,.32),(.025,.025,.052),'ffb95a','flame',14,10)
 elif i==10:
  disc((0,0,0),.24,.045,'93764a','wood')
  for k in range(9):
   a=tau*k/9;rock((.19*cos(a),.19*sin(a),.065),(.08,.073,.064))
  for k in range(4):
   a=tau*k/4;rod((-.11*cos(a),-.11*sin(a),.055),(.11*cos(a),.11*sin(a),.16),.036,'wood','65482e')
  for j in range(3):lathe((.04*cos(j*2.1),.04*sin(j*2.1),.14),[(.04,0),(.065,.065),(.024,.17),(0,.25)],'ee9650','flame',14)
 elif i==11:bottle('557b69')
 elif i==12:
  lathe((0,0,0),[(0,0),(.07,0),(.082,.036),(.083,.30),(.064,.35),(.042,.39),(.041,.48),(.056,.495),(.037,.50)],'ad4853','ceramic',24)
  disc((0,0,.49),.042,.059,'a37d4d','wood');ring((0,0,.285),.085,.009,'gold','be9660')
  for j in range(4):ring((0,0,.09+j*.027),.085,.005,'gold','bca369')
 elif i==13:
  lathe((0,0,0),[(0,0),(.097,.0),(.145,.038),(.198,.10),(.205,.18),(.167,.25),(.071,.29),(.046,.33),(.055,.37),(.077,.38),(.053,.40)],'5276bc','ceramic',32)
  disc((0,0,.39),.057,.05,'a37d4d','wood');ring((0,0,.18),.209,.011,'gold','bd9d59')
  crystal((0,-.196,.16),(.040,.026,.07),'8bcbe9')
 elif i==14:
  lathe((0,0,0),[(0,0),(.12,0),(.19,.03),(.22,.15),(.18,.26),(.075,.29),(.075,.34),(.12,.36),(.12,.40),(.082,.40),(.07,.34),(.11,.27),(.17,.15),(.12,.03),(0,.03)],'b07c55','ceramic')
  ring((0,0,.18),.219,.008,'gold','a38249')
 elif i==15:
  lathe((0,0,0),[(0,0),(.095,0),(.12,.027),(.17,.12),(.18,.29),(.15,.39),(.12,.43),(.11,.45),(.085,.45),(.085,.39),(.12,.27),(.11,.065),(0,.035)],'886d55','ceramic')
  ring((.18,0,.25),.11,.025,'ceramic','8c6b4d','y')
 elif i==16:
  lathe((0,0,0),[(0,0),(.14,0),(.22,.035),(.27,.10),(.31,.18),(.285,.18),(.24,.11),(.16,.055),(0,.04)],'ab9065','wood',40)
  ring((0,0,.18),.298,.012,'gold','b39c6c')
 elif i==17:
  lathe((0,0,0),[(0,0),(.11,0),(.20,.045),(.27,.18),(.28,.29),(.251,.30),(.23,.24),(.21,.10),(.12,.04),(0,.04)],'4e564f','metal')
  for s in [-1,1]:ring((s*.27,0,.23),.065,.017,'metal','6f6b56','y')
  P=[(.30*cos(a),0,.24+.34*sin(a)) for a in np.linspace(0,pi,22)];tube(P,[.013]*22,'8c8871',ROOT,'metal',8,22)
 elif i==18:
  # rolled parchment, band and seal
  rod((-.23,0,.08),(.23,0,.08),.068,'paper','dcca99',28)
  ring((0,0,.08),.071,.015,'cloth','663b34','x');disc((0,-.035,.10),.042,.024,'8c3d34','wax')
  for s in [-1,1]:ring((s*.235,0,.08),.042,.008,'paper','9e8154','x')
 elif i==19:book()
 elif i==20:book(True)
 elif i==21:
  # map unrolled with marked topographic routes
  def f(u,v):
   return ((u-.5)*.62,(v-.5)*.42,.022+.028*cos(tau*u)**6),mix('c8aa79','e3d2a4',.35+.20*sin(u*13+v*9)),(u,v),ROOT
  gs['paper'].grid(22,16,f)
  for j in range(6):
   P=[(.26*cos(a),.17*sin(a)+.012*j,.055) for a in np.linspace(.25+j*.2,2.1+j*.31,12)];tube(P,[.0035]*12,'758160',ROOT,'wood',6,10)
  P=[(-.23,-.14,.057),(-.10,-.01,.058),(.03,.02,.061),(.13,.12,.057),(.23,.10,.062)];tube(P,[.005]*5,'8b4739',ROOT,'cloth',6,12)
 elif i==22:
  # compass, bezel and directional needle
  disc((0,0,0),.145,.04,'a78a4f','gold');disc((0,0,.042),.128,.009,'d5c397','paper');ring((0,0,.055),.127,.011,'gold','d0ad60')
  for k in range(16):
   a=tau*k/16;rod((.112*cos(a),.112*sin(a),.058),(.121*cos(a),.121*sin(a),.058),.003,'metal','494737')
  plate([(0,.108),(-.022,-.02),(0,.02),(.022,-.02)],.01,'cloth','b0443c')
  # shift needle to dial
  for p0 in gs['cloth'].p:p0[2]+=.061
  ring((0,.178,.025),.040,.010,'gold','b9a16c','y')
 elif i==23:
  # old key with bow and bit
  ring((0,-.15,.022),.093,.025,'gold','b39959')
  rod((0,-.06,.025),(0,.24,.025),.023,'gold','ba9a55')
  band((.055,.18,.025),(.110,.045,.045),'gold','b79b5a');band((.028,.24,.025),(.065,.040,.045),'gold','c3a45d')
 elif i==24:
  disc((0,0,0),.11,.025,'b39a54','gold',40);ring((0,0,.028),.093,.007,'gold','d7b76b')
  for j in range(8):
   a=tau*j/8;rod((0,0,.029),(.065*cos(a),.065*sin(a),.029),.008,'gold','d6b971')
 elif i==25:
  for j in range(12):
   x=rng.uniform(-.13,.14);y=rng.uniform(-.13,.12);z=.012*j;disc((x,y,z),.075,.012,'bca15c','gold',24)
 elif i==26:crystal((0,0,0),(.105,.080,.31),'67ba9e')
 elif i==27:
  for j in range(7):
   a=tau*j/7;rad=.12 if j else 0;crystal((rad*cos(a),rad*sin(a),0),(.07,.058,.17+rng.random()*.17),'6f99c1')
  rock((0,0,.025),(.25,.20,.068))
 elif i==28:
  rock((0,0,.10),(.23,.21,.13),'494c49','71766b')
  for j in range(6):
   a=j*2.399;crystal((.13*cos(a),.13*sin(a),.16+rng.random()*.04),(.047,.036,.10),'d5b969')
 elif i==29:
  for j in range(6):
   rock((rng.uniform(-.15,.15),rng.uniform(-.15,.15),.065),(.10,.08,.095),'2c3131','58534b','coal',8,6)
 elif i==30:
  for j in range(5):
   x=(j%3-1)*.11;y=(j//3)*.10;rod((x,-.27+y,.055),(x,.23+y,.055),.060,'wood','8f6e45',12)
  ring((0,0,.055),.20,.021,'rope','99835b','x')
 elif i==31:
  for j in range(8):ring((0,0,.021+j*.017),.13-(j%2)*.019,.011,'rope','b9a27a')
  P=[(.13,0,.05),(.21,-.06,.03),(.26,-.13,.02),(.31,-.17,.02)];tube(P,[.011]*4,'b19a70',ROOT,'rope',8,10)
 elif i==32:
  orb((0,0,.11),(.105,.098,.11),'b6503b','food')
  rod((0,0,.20),(.015,0,.28),.011,'wood','644a29');leaf((.01,0,.25),(.105,.01,.28),.032,(0,.01,.018),(0,1,0),'487940','88ad5b',ROOT,False,'moss',6)
 elif i==33:
  orb((0,0,.079),(.20,.105,.079),'c18b49','food',26,18)
  for x in [-.10,0,.10]:
   P=[(x+.035*sin(a),.087*cos(a),.095+.056*sin(a)) for a in np.linspace(.10,3.04,12)];tube(P,[.008]*12,'e6c286',ROOT,'food',6,12)
 elif i==34:
  for j in range(10):
   a=j*2.399;r=.022*j**.43;orb((r*cos(a),r*sin(a),.045+.018*(j//3)),(.039,.038,.038),'613d79','food',14,10)
  rod((0,0,.12),(.03,.01,.20),.009,'wood','536e38')
 elif i==35:
  lathe((0,0,0),[(0,0),(.04,0),(.045,.15),(.05,.20)],'d3c09d','food',24)
  lathe((0,0,.13),[(.045,0),(.16,.008),(.17,.04),(.12,.105),(.04,.145),(0,.15)],'b87553','food',32)
  for j in range(7):
   a=tau*j/7;orb((.11*cos(a),.11*sin(a),.21),(.024,.023,.013),'e2c29b','food',12,8)
 elif i==36:
  # flower seed pod
  lathe((0,0,0),[(0,0),(.035,.025),(.09,.12),(.08,.19),(.03,.26),(0,.28)],'b29d57','food')
  for k in range(6):
   a=tau*k/6;leaf((.03*cos(a),.03*sin(a),.08),(.14*cos(a),.14*sin(a),.22),.025,(0,0,.02),(-sin(a),cos(a),0),'637a46','a9b866',ROOT,False,'moss')
 elif i==37:
  # fantasy wooden training blade, engraved guard; not sharp, ornamental
  plate([(-.040,-.02),(.040,-.02),(.056,.36),(0,.47),(-.056,.36)],.038,'wood','b89055')
  band((0,-.02,.024),(.25,.048,.045),'gold','b39a5a');rod((0,-.047,.024),(0,-.24,.024),.037,'leather','5c4331');disc((0,-.25,.003),.049,.042,'a89254','gold')
 elif i==38:
  # round wooden shield, central decorative motif
  disc((0,0,0),.30,.060,'8b6941','wood',40);ring((0,0,.054),.285,.022,'gold','a89156')
  orb((0,0,.074),(.106,.106,.064),'a18a54','gold',24,14)
  for j in range(8):
   a=tau*j/8;orb((.254*cos(a),.254*sin(a),.07),(.017,.017,.013),'c2a66c','gold',12,8)
  for x in [-.10,.10]:strap((x,0,-.016),(.05,.22,.025),'6a4b31')
 elif i==39:
  # curved explorer's staff
  P=[(0,0,.02),(.025,0,.32),(-.02,0,.74),(.015,.02,1.08),(.10,0,1.22),(.18,0,1.19)];tube(P,[.031,.037,.036,.042,.034,.018],'8e6840',ROOT,'wood',14,34,repeat=3)
  crystal((.10,0,1.19),(.049,.046,.16),'64bb8d')
  for j in range(5):ring((.02,0,.74+j*.026),.043,.010,'leather','54412e')
 elif i==40:
  rod((0,0,.025),(0,0,.60),.030,'wood','95663c');band((0,0,.60),(.28,.12,.15),'metal','757972')
  for s in [-1,1]:band((s*.15,0,.60),(.045,.14,.16),'metal','989b83')
 elif i==41:
  rod((0,0,.02),(0,0,.62),.031,'wood','8c6b41')
  P=[(-.26,0,.54),(-.15,0,.66),(0,0,.72),(.15,0,.66),(.26,0,.54)];tube(P,[.012,.045,.061,.045,.012],'90948a',ROOT,'metal',12,16)
 elif i==42:
  rod((0,0,.02),(0,0,.53),.025,'wood','86613a');band((0,0,.55),(.072,.065,.14),'metal','85867d')
  block((0,0,.66),(.25,.19,.16),'metal','777b72',bevel=.32)
 elif i==43:
  # watering can with spout and handle
  lathe((0,0,0),[(0,0),(.17,0),(.21,.04),(.21,.28),(.15,.32),(.10,.32),(.10,.29),(.17,.25),(.17,.06),(0,.04)],'719075','metal')
  P=[(.16,0,.10),(.28,0,.14),(.40,0,.32)];tube(P,[.042,.032,.025],'77947a',ROOT,'metal',12,16)
  orb((.40,0,.32),(.063,.056,.038),'a6b0a1','metal')
  ring((-.19,0,.24),.135,.018,'metal','687f6c','y')
 elif i==44:
  # wooden signpost with arrow board
  rod((0,0,.02),(0,0,1.28),.063,'wood','84613b')
  band((0,0,1.11),(.61,.10,.19),'wood','ad8a52')
  face([(.30,-.06,1.205),(.44,-.06,1.11),(.30,-.06,1.015)],'wood','a8844d')
  for x in [-.19,.16]:orb((x,-.061,1.11),(.022,.016,.022),'55594c','metal',10,8)
 elif i==45:
  for x in [-.34,.34]:
   for y in [-.20,.20]:timber((x,y,.27),(.09,.09,.54))
  for j in range(4):timber((0,(j-1.5)*.14,.54),(.87,.133,.09))
  for y in [-.20,.20]:timber((0,y,.13),(.72,.08,.10))
 elif i==46:
  for x in [-.35,.35]:
   for y in [-.14,.14]:timber((x,y,.20),(.08,.08,.40))
  for k in range(3):timber((0,(k-1)*.115,.42),(.91,.109,.085))
  for x in [-.38,.38]:timber((x,.16,.68),(.075,.08,.49))
  for z in [.63,.79]:timber((0,.17,z),(.87,.07,.12))
 elif i==47:
  timber((0,0,.10),(.79,.43,.20))
  for j in range(5):timber((0,-.185+j*.092,.25),(.82,.087,.13))
  for x in [-.32,.32]:timber((x,0,.37),(.10,.46,.15))
  orb((0,0,.46),(.26,.14,.11),'9b7350','cloth')
  ring((-.43,0,.20),.20,.036,'wood','735336','x');ring((.43,0,.20),.20,.036,'wood','735336','x')
  for x in [-.43,.43]:
   for j in range(6):
    a=tau*j/6;rod((x,0,.20),(x,.17*cos(a),.20+.17*sin(a)),.015,'wood','b18b5f')
  for s in [-1,1]:rod((s*.30,-.20,.27),(s*.30,-.85,.30),.032,'wood','80603c')
 elif i==48:
  # small rowboat with open interior, hull, benches
  def f(u,t):
   a=pi*u;rr=.63*sin(pi*t)**.72;z=.10+.24*abs(cos(a))**1.5+.11*abs(2*t-1)
   return (rr*cos(a),1.28*(t-.5)*2,z),mix('755135','ad8252',.30+.24*sin(u*26+t*5)),(u,t),ROOT
  gs['wood'].grid(24,30,f)
  for y in [-.43,.10,.57]:timber((0,y,.32),(.67*(1-.45*abs(y)),.16,.09))
  for s in [-1,1]:
   P=[(s*.63*sin(pi*t)**.72,1.28*(t-.5)*2,.32+.11*abs(2*t-1)) for t in np.linspace(0,1,20)];tube(P,[.036]*20,'ba9564',ROOT,'wood',8,28)
 elif i==49:
  # bedroll with woven straps
  rod((-.32,0,.17),(.32,0,.17),.16,'cloth','8d9675',32)
  for x in [-.20,.20]:ring((x,0,.17),.163,.026,'leather','654c37','x')
  for s in [-1,1]:
   for r in [.055,.10,.143]:ring((s*.326,0,.17),r,.008,'cloth','b2b395','x')
 elif i==50:
  # standing quest marker, carved wooden totem and luminous runic shard
  stone((0,0,.10),(.52,.46,.20));lathe((0,0,.20),[(.17,0),(.14,.12),(.13,.50),(.20,.66),(.12,.72)],'836141','wood',8)
  for j in range(3):
   ring((0,0,.35+j*.15),.144,.013,'gold','bfa05b',n=12)
  crystal((0,0,.92),(.12,.11,.31),'77d4b0')
 else:raise ValueError(i)
 env.static_save('VEL_A%03d_%s'%(i,name))
names=['Coffre_ancien','Caisse_marchand','Tonneau','Panier_tresse','Bourse_cuir','Sac_exploration','Lanterne','Torche','Bougie','Feu_camp','Elixir_soin','Elixir_vigueur','Elixir_energie','Jarre','Cruche','Bol_bois','Chaudron','Parchemin','Livre_runes','Registre_quete','Carte_foret','Boussole','Cle_ancienne','Piece_or','Tas_pieces','Cristal_souffle','Amas_cristaux','Minerai_dore','Charbon','Fagot','Corde_enroulee','Pomme','Pain','Baies_lune','Champignon_comestible','Graine_rare','Lame_entrainement','Bouclier_foret','Baton_voyage','Maillet','Pioche','Marteau_forge','Arrosoir','Panneau_direction','Table_rustique','Banc_village','Charrette','Barque','Rouleau_couchage','Balise_quete']
if __name__=='__main__':
 for i,name in enumerate(names,1):
  if len(sys.argv)==1 or str(i) in sys.argv[1:]:make(i,name)
