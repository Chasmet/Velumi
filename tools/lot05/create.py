"""VELUMI lot 05 — Les crêtes de givre, faune et monument originaux."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
import importlib.util
spec=importlib.util.spec_from_file_location("velumi_lot02",Path(__file__).resolve().parent.parent/"lot02"/"create.py")
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
from meshkit import *
from PIL import Image
import random
M=base.M;start=base.start;orb=base.orb;joint=base.joint;limb=base.limb;gem=base.gem;eye=base.eye;ruff=base.ruff;vine=base.vine;render_anim=base.render_anim
# New textured icy surfaces; standard glTF materials intentionally avoid engine extensions.
M.update({'ice':('Glace nervurée',.30,.16,'stone',None),'snow':('Neige sculptée',.87,0,'fur',None),'aurora':('Cristal boréal',.27,.20,None,[.13,.37,.65])})
def hare():
 start();joint('Hips',(0,.30,.34),'Root');joint('Chest',(0,-.17,.48),'Hips');joint('Head',(0,-.40,.69),'Chest');joint('Tail',(0,.60,.37),'Hips')
 def coat(t,a,p):return mix('b7c8cd','fff2e4',.32+.54*t+.08*sin(a*5))
 orb((0,.19,.38),(.29,.40,.31),coat,'Hips','fur',44,26)
 orb((0,-.14,.46),(.27,.29,.30),coat,'Chest','fur',38,24)
 orb((0,-.32,.42),(.23,.135,.21),'f8ebdf','Chest','fur',30,20)
 orb((0,-.39,.72),(.30,.29,.27),coat,'Head','fur',44,26)
 orb((0,-.58,.65),(.20,.17,.13),'f6e8df','Head','fur',34,20)
 orb((0,-.73,.69),(.066,.038,.033),'77626e','Head','ink',24,14)
 line([(-.095,-.71,.626),(0,-.75,.603),(.095,-.71,.626)],.009,'88727a','Head','ink',8,16)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.168,-.604,.782),(.114,.064,.13),'Head','e7f7ff')
  orb((s*.184,-.584,.65),(.071,.032,.045),'e8b6b1','Head','fur',20,12)
  # Long curved ears with nested inner velvet surface and tipped frost.
  e=joint('Ear_'+side,(s*.155,-.33,.90),'Head');t=joint('EarTip_'+side,(s*.24,-.26,1.24),e)
  p=V([s*.155,-.33,.90]);q=V([s*.24,-.26,1.24]);tip=V([s*.365,-.16,1.63])
  limb([p,(p+q)*.52+V([s*.02,0,0]),q,tip],[(.105,.075),(.124,.068),(.09,.052),(.002,.003)],lambda t,a,p:pal([(0,'b9c9cd'),(.25,'f0e5de'),(.82,'f7eadd'),(1,'7f9ba9')],t),e,t,'fur',29,28)
  leaf(p+V([0,-.072,.035]),tip+V([0,-.025,-.09]),.088,(0,-.032,0),(1,0,0),'ad8290','f3ccc2',e,False,'fur',18)
  for j in range(3):ruff((s*(.22+.027*j),-.44,.60+.065*j),(s*(.32+.018*j),-.25,.56+.055*j),.052,'Head','d1dce0','fff4e8')
  a=joint('Thigh_'+side,(s*.21,.19,.33),'Hips');b=joint('Shin_'+side,(s*.25,.23,.17),a);f=joint('Foot_'+side,(s*.25,-.02,.08),b)
  orb((s*.234,.23,.30),(.175,.26,.23),coat,a,'fur',32,20)
  limb([(s*.24,.27,.25),(s*.27,.17,.14),(s*.25,-.02,.085)],[.10,.075,.05],coat,a,b,'fur',18,16)
  orb((s*.25,-.12,.071),(.104,.213,.061),'d9e3e3',f,'fur',29,18)
  for i in range(3):orb((s*.25+(i-1)*.056,-.275,.064),(.035,.05,.034),'e5ece8',f,'fur',13,9)
  c=joint('Arm_'+side,(s*.20,-.23,.43),'Chest');g=joint('Paw_'+side,(s*.21,-.37,.11),c)
  limb([(s*.20,-.23,.44),(s*.24,-.30,.25),(s*.21,-.37,.11)],[.082,.071,.042],coat,c,g,'fur',19,17)
  orb((s*.21,-.43,.078),(.070,.115,.065),'cfdddf',g,'fur',22,14)
  for j in range(3):ruff((s*.21+(j-1)*.03,-.43,.085),(s*.21+(j-1)*.03,-.48,.06),.021,g,'e1e9e9','fff2e9')
  # Wispy white moustache curls made of actual geometry.
  for j in range(3):
   pp=V([s*.145,-.674,.65+j*.028]);qq=pp+V([s*.15,-.035,.035-j*.027])
   tube([pp,(pp+qq)*.5+V([0,-.012,.013]),qq],[.0035,.0025,.0005],'ded7d4','Head','fur',7,9)
 for j in range(6):
  x=(j-2.5)*.064;ruff((x,-.32,.57),(x,-.40,.35-.02*abs(x)),.059,'Chest','cfdcdb','fff5e8')
 orb((0,.63,.40),(.162,.16,.15),coat,'Tail','fur',28,18)
 for j in range(6):
  a=tau*j/6;ruff((.09*cos(a),.68,.4+.09*sin(a)),(.17*cos(a),.78,.40+.17*sin(a)),.044,'Tail','cbdcde','fff8eb')
 # small blue wool scarf, frosted seed pendant
 tube([(0,-.15,.55),(0,-.17,.62),(0,-.20,.69)],[(.245,.24),(.238,.235),(.228,.22)],'426b91','Chest','fabric',28,14)
 leaf((.12,-.36,.63),(.22,-.41,.35),.078,(0,-.03,0),(1,0,0),'486e97','adc5cf','Chest',True,'fabric',16)
 gem((0,-.415,.579),(.055,.032,.075),'98d9e7','Chest','aurora')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Chest',.025*sin(u));r('Head',.045*sin(u),0,.085*sin(u));r('Tail',.12*sin(u),0,.18*sin(u));l('Root',0,0,.37*h if k=='Jump' else .04*(1-cos(u*2)) if k=='Hop' else 0)
  for s,side in [(-1,'L'),(1,'R')]:
   v=sin(u+s*pi/2);r('Ear_'+side,.13*sin(u+s),s*.09*sin(u));r('EarTip_'+side,.11*sin(u+.5*s),s*.08*sin(u));r('Thigh_'+side,.04*sin(u));r('Shin_'+side,-.04*sin(u));r('Foot_'+side,.025*sin(u));r('Arm_'+side,.06*sin(u+s));r('Paw_'+side,-.045*sin(u+s))
   if k=='Hop':r('Thigh_'+side,-.42*sin(u));r('Shin_'+side,.43*max(0,sin(u)));r('Arm_'+side,.39*sin(u))
   if k=='Jump':r('Thigh_'+side,-.58*h);r('Shin_'+side,.73*h);r('Arm_'+side,.44*h);r('Ear_'+side,-.36*h)
   if k=='Alert':r('Ear_'+side,-.15*h,0,s*.27*h);r('EarTip_'+side,.18*h)
  if k=='Sniff':r('Chest',.16*h);r('Head',.32*h,0,.13*sin(3*u)*h)
 render_anim('VEL_F010_Nivrel',[('Idle_Breathing',3.6),('Hop',.95),('Jump',1.25),('Sniff',2.4),('Alert',2.1)],anim)

def penguin():
 start();joint('Body',(0,.025,.48),'Root');joint('Head',(0,-.035,.93),'Body');joint('Tail',(0,.27,.28),'Body')
 def feather(t,a,p):return mix('24485b','698c9b',.18+.51*t)
 orb((0,.05,.51),(.36,.34,.52),feather,'Body','fur',44,28)
 orb((0,-.20,.51),(.298,.205,.415),'f1ebde','Body','fur',40,24)
 orb((0,-.035,1.00),(.32,.33,.32),feather,'Head','fur',42,24)
 for s,side in [(-1,'L'),(1,'R')]:
  orb((s*.145,-.288,1.02),(.172,.125,.20),'f2e9e3','Head','fur',32,20)
  eye((s*.145,-.397,1.052),(.102,.054,.116),'Head','d6f3ff')
  orb((s*.236,-.305,.934),(.047,.036,.034),'ebac9c','Head','fur',16,10)
  # swept crest: fluffy short white-blue quills
  for i in range(4):p=V([s*(.13+.036*i),-.04,1.25-.023*i]);ruff(p,p+V([s*.09,.07,.15-.016*i]),.050,'Head','5c849a','d9e9e5','fur')
  a=joint('Flipper_'+side,(s*.285,.025,.70),'Body');b=joint('FlipperTip_'+side,(s*.43,.08,.40),a)
  p=V([s*.29,.025,.70]);q=V([s*.44,.09,.39]);tip=V([s*.55,.16,.19])
  limb([p,(p+q)*.5,q,tip],[(.13,.10),(.115,.075),(.088,.054),(.003,.003)],feather,a,b,'fur',25,24)
  leaf(p+V([0,-.072,-.02]),tip+V([0,-.025,.035]),.077,(0,-.015,0),(1,0,0),'b8ccd2','e0e5e2',a,False,'fur',13)
  f=joint('Foot_'+side,(s*.145,-.02,.11),'Body')
  orb((s*.145,-.12,.067),(.126,.19,.06),'b68b65',f,'scale',28,16)
  for i in range(3):
   x=s*.145+(i-1)*.069;orb((x,-.235,.055),(.045,.074,.042),'d7b08a',f,'scale',16,11)
   ruff((x,-.266,.057),(x,-.306,.043),.021,f,'c7ad95','f2ddc7','rock')
 # beak and little knitted blue nightcap tassel
 tube([(0,-.335,.98),(0,-.465,.951),(0,-.565,.943)],[(.104,.065),(.094,.048),(.002,.002)],'d6a06b','Head','scale',24,18)
 tube([(0,-.351,.931),(0,-.465,.918),(0,-.55,.942)],[(.087,.038),(.066,.028),(.002,.002)],'af805e','Head','scale',22,14)
 for j in range(5):x=(j-2)*.054;ruff((x,.27,.34),(x*1.1,.48,.19),.059,'Tail','405e74','90acb8')
 # embroidered sash with snow-drop talisman
 tube([(0,-.01,.71),(0,-.015,.75),(0,-.022,.79)],[(.322,.32),(.32,.315),(.305,.30)],'597f9f','Body','fabric',29,12)
 leaf((-.20,-.272,.77),(-.28,-.35,.49),.088,(0,-.025,0),(1,0,0),'42668e','91c1da','Body',True,'fabric',15)
 gem((.02,-.358,.75),(.055,.043,.079),'aaedee','Body','aurora')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Root',.025*sin(u) if k=='Waddle' else 0,.10*h if k=='Jump' else 0,0)
  # root translation is in authoring X,Y,Z (Z up).
  l('Root',.020*sin(u) if k=='Waddle' else 0,0,.13*h if k=='Jump' else .025*(1-cos(2*u)) if k=='Waddle' else 0)
  r('Body',.025*sin(u),0,.08*sin(u) if k=='Waddle' else .02*sin(u));r('Head',.06*cos(u),0,.12*sin(u));r('Tail',.08*sin(u))
  for s,side in [(-1,'L'),(1,'R')]:
   v=sin(u+s*pi/2);r('Flipper_'+side,.08*sin(u+s),0,s*(.42*sin(u) if k=='Swim' else .12*sin(u+s)));r('FlipperTip_'+side,.08*sin(u+s),0,s*.14*sin(u+s));r('Foot_'+side,.35*v if k=='Waddle' else .04*v)
   if k=='Jump':r('Flipper_'+side,0,0,s*.50*h)
   if k=='Slide':r('Flipper_'+side,.44*h,0,s*.25*h);r('Foot_'+side,.25*h)
  if k=='Swim':r('Body',.75*h);r('Head',-.26*h)
  if k=='Slide':r('Body',.87*h);r('Head',-.34*h);l('Root',0,-.16*h,-.28*h)
 render_anim('VEL_F011_Pingoivre',[('Idle',3.2),('Waddle',1.3),('Swim',1.65),('Slide',1.85),('Jump',1.2)],anim)

def seal():
 start();joint('Body',(0,.04,.37),'Root');joint('Head',(0,-.55,.47),'Body');joint('Tail',(0,.69,.27),'Body')
 def skin(t,a,p):
  x,y,z=p;spot=sin(26*x+14*y)*sin(21*y+7*z);return mix('729ba9','dbe2dd',.24+.50*t+.15*spot)
 orb((0,.15,.39),(.41,.70,.34),skin,'Body','fur',44,26)
 limb([(0,.46,.39),(0,.80,.30),(0,1.04,.24)],[.31,.22,.11],skin,'Body','Tail','fur',30,22)
 orb((0,-.38,.48),(.34,.32,.32),skin,'Body','fur',38,23)
 orb((0,-.56,.60),(.33,.31,.29),'c7d9da','Head','fur',42,26)
 orb((0,-.78,.56),(.23,.20,.14),'eddfd7','Head','fur',32,20)
 orb((0,-.923,.607),(.093,.046,.039),'53697a','Head','ink',24,14)
 line([(-.13,-.903,.526),(0,-.941,.506),(.13,-.903,.526)],.009,'687f86','Head','ink',9,16)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.195,-.79,.663),(.120,.067,.135),'Head','e6f4f4')
  orb((s*.19,-.80,.544),(.055,.025,.034),'e4bfba','Head','fur',18,12)
  for j in range(5):
   p=V([s*.17,-.875,.53+.022*j]);q=p+V([s*(.22+.014*j),-.08+.016*j,-.06+.027*j]);tube([p,(p+q)*.5+V([0,-.023,.008]),q],[.004,.003,.001],'f4ede0','Head','fur',7,11)
  a=joint('Flipper_'+side,(s*.33,-.31,.32),'Body')
  p=V([s*.32,-.33,.36]);q=V([s*.61,-.04,.17]);tip=V([s*.74,.26,.085])
  tube([p,(p+q)*.5,q,tip],[(.16,.11),(.16,.075),(.13,.05),(.003,.003)],skin,a,'fur',26,22)
  for j in range(3):
   v=.35+j*.21;pt=p*(1-v)+tip*v;leaf(pt,pt+V([s*.09,.11,.015]),.041,(0,0,.015),(0,1,0),'849fa9','d5e0dc',a,False,'fur',8)
  b=joint('TailFin_'+side,(s*.08,.92,.24),'Tail')
  p=V([s*.08,.91,.24]);q=V([s*.38,1.43,.19])
  for j in range(3):
   pp=p+V([s*.035*j,0,0]);qq=q+V([s*.07*j,-.08*j,.025*j]);leaf(pp,qq,.110,(0,0,.045),(1,0,0),'6f99a9','b6d2d7',b,True,'wing',17)
  # little arctic star-speckles patterned along body sides
  for j in range(12):
   y=-.12+.072*j;z=.48+.095*sin(j*2.7);x=s*(.38-.12*max(0,y-.35));orb((x,y,z),(.011,.026,.018),'e6eddf','Body','fur',10,7)
 for j in range(4):
  x=(j-1.5)*.07;ruff((x,-.61,.80),(x*1.1,-.52,.91),.046,'Head','abbec6','f0ede5')
 gem((0,-.70,.837),(.052,.031,.072),'98e2e8','Head','aurora')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Root',0,0,.055*sin(2*u) if k=='Swim' else .04*(1-cos(2*u)) if k=='Wriggle' else 0);r('Body',.035*sin(u),0,.07*sin(u));r('Head',.06*sin(u),0,.14*sin(u));r('Tail',.12*sin(u),0,.18*sin(u))
  for s,side in [(-1,'L'),(1,'R')]:
   r('Flipper_'+side,.16*sin(u+s),s*.10*sin(u),s*(.42*sin(u) if k=='Swim' else .11*sin(u+s)));r('TailFin_'+side,.13*sin(u+s),s*.25*sin(u) if k=='Swim' else s*.06*sin(u))
  if k=='Wriggle':r('Body',.11*sin(2*u));r('Head',-.16*sin(2*u));r('Tail',.25*sin(2*u))
  if k=='Playful':r('Head',-.29*h,0,.43*sin(u)*h);r('Body',-.12*h)
  if k=='Dive':r('Body',.55*h);r('Head',.25*h);l('Root',0,-.20*h,-.20*h)
 render_anim('VEL_F012_Selko',[('Idle_Breathing',3.6),('Swim',1.55),('Wriggle',1.8),('Playful',2.2),('Dive',1.65)],anim)
def mammoth():
 start();joint('Hips',(0,.79,1.58),'Root');joint('Chest',(0,-.67,1.77),'Hips');joint('Head',(0,-1.30,2.25),'Chest')
 def wool(t,a,p):
  x,y,z=p;return mix('655661','b7c8ca',.27+.41*t+.14*sin(9*a+10*t)**2)
 orb((0,.24,1.68),(.84,1.35,.94),wool,'Hips','fur',48,28)
 orb((0,-.67,1.84),(.83,.83,.98),wool,'Chest','fur',46,28)
 orb((0,-1.39,2.17),(.65,.67,.67),'a3b2b6','Head','fur',44,26)
 orb((0,-1.76,2.05),(.39,.38,.48),'8d9fa8','Head','fur',36,24)
 # shaggy frost-edged mantle made of overlapping curves, especially the shoulders and flanks
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.378,-1.885,2.34),(.165,.085,.157),'Head','e8fafa')
  tube([(s*.20,-1.88,2.47),(s*.39,-1.91,2.51),(s*.51,-1.72,2.56)],[.071,.11,.041],'7b8d9f','Head','fur',21,15)
  e=joint('Ear_'+side,(s*.49,-1.31,2.23),'Head')
  p=V([s*.47,-1.29,2.22]);q=V([s*.96,-.95,2.58]);tip=V([s*.96,-.83,1.76])
  # sculpted outer ear and recessed pink-grey inner.
  orb((s*.74,-1.16,2.20),(.29,.145,.42),wool,e,'fur',34,22)
  leaf(p+V([0,-.13,.14]),tip+V([0,-.066,.04]),.23,(0,-.04,.04),(1,0,0),'807887','d2b7bb',e,False,'fur',18)
  for j in range(5):ruff((s*(.65+.043*j),-1.10,2.41-.105*j),(s*(.99+.025*sin(j)),-.92,2.30-.108*j),.087,e,'9daeb5','e4e6df')
  # massive spiraling ivory tusks, dark radial ridges from frost
  p=V([s*.42,-1.83,1.94]);q=V([s*.60,-2.36,1.46]);r=V([s*.90,-2.85,1.57]);tip=V([s*.99,-3.04,2.27])
  tube([p,(p+q)*.5+V([0,-.05,-.05]),q,r,tip],[(.20,.18),(.17,.14),(.135,.12),(.08,.07),(.002,.002)],lambda t,a,p:mix('b6aba0','fff2da',.21+.75*t),'Head','wood',29,32,twist=.12)
  for j in range(3):gem((s*(.45+.055*j),-1.78-.04*j,2.05-.13*j),(.08,.057,.12),'a1e2f5','Head','aurora')
  # layered wool mane: individual teardrop strands with diffuse fur grain
  for i in range(5):
   for j in range(6):
    y=-.97+j*.29;z=1.28+i*.235;xx=s*(.76-.045*max(0,i-2)+.018*sin(j*2.7));p=V([xx,y,z+.12]);q=p+V([s*.11,.05+.045*sin(i+j),-.37-.04*sin(i*2+j)])
    ruff(p,q,.114+.018*sin(j), 'Chest' if y<-.22 else 'Hips','85979e','d9e3df')
  # four robust legs with knee joints, snow boots and sculpted nails
  for k,y,z in [('Front',-.68,1.49),('Hind',.91,1.43)]:
   x=.47;par='Chest' if k=='Front' else 'Hips'
   a=joint(k+'_'+side,(s*x,y,z),par);b=joint(k+'Shin_'+side,(s*.52,y+.055,.65),a);f=joint(k+'Foot_'+side,(s*.55,y-.03,.22),b)
   limb([(s*x,y,z),(s*.49,y,.97),(s*.52,y+.055,.65),(s*.55,y-.03,.22)],[.32,.29,.23,.21],wool,a,b,'fur',28,23)
   orb((s*.55,y-.12,.17),(.30,.39,.155),'5c7483',f,'scale',30,20)
   for j in range(3):
    x=s*.55+(j-1)*.164;orb((x,y-.39,.12),(.098,.094,.084),'c1cbd0',f,'rock',20,13)
   for j in range(5):
    ang=tau*j/5;p=V([s*.54+.24*cos(ang),y+.24*sin(ang),.70]);q=p+V([.08*cos(ang),.08*sin(ang),-.25])
    ruff(p,q,.10,b,'9eaeb3','e2e8e4')
   # frost pauldrons and anklet crystals
   if k=='Front':
    orb((s*.77,y,1.82),(.32,.44,.47),'7699ab',a,'ice',31,20)
    for j in range(5):p=V([s*(.94+.045*sin(j)),y-.25+.11*j,1.82+.24*sin(pi*j/4)]);gem(p,(.10,.086,.18),'94dff1',a,'aurora')
   for j in range(3):gem((s*(.76+.02*j),y-.13+.12*j,.34),(.057,.054,.096),'a7dce8',f,'aurora')
 # Trunk, two nostrils, flexible skin weighting with six anatomically aligned joints
 pts=V([(0,-1.77,2.12),(0,-2.02,1.83),(0,-2.21,1.48),(.015,-2.35,1.07),(.075,-2.58,.81),(.13,-2.83,.79),(.15,-3.01,1.01)])
 for i,p in enumerate(pts):joint('Trunk'+str(i),p,'Head' if i==0 else 'Trunk'+str(i-1))
 def wt(t):
  f=t*6;i=min(5,int(f));return W('Trunk'+str(i),'Trunk'+str(i+1),f-i)
 tube(pts,[(.24,.23),(.22,.20),(.195,.17),(.16,.15),(.135,.12),(.10,.09),(.095,.086)],lambda t,a,p:mix('7a8d98','c8d6d6',.22+.35*t+.12*sin(40*t)),wt,'scale',34,49,repeat=3)
 p=pts[-1];orb(p,(.104,.094,.093),'8c9da7','Trunk6','scale',24,15)
 for s in [-1,1]:orb(p+V([s*.039,-.067,.02]),(.025,.025,.023),'435868','Trunk6','ink',14,10)
 for j in range(9):x=(j-4)*.078;ruff((x,-1.71,2.68),(x*1.03,-1.81,2.37+.065*abs(x)),.078,'Head','b4c6c8','efede3')
 # Crown of icy shards anchored in the head; articulated trunk, tail and ears.
 for j in range(7):
  x=(j-3)*.125;z=2.76-.07*abs(j-3);gem((x,-1.48,z),(.095,.078,.20-.025*abs(j-3)),'ace8f1','Head','aurora')
 gem((0,-1.91,2.53),(.13,.058,.17),'b9e8f3','Head','aurora')
 ta=joint('Tail',(0,1.38,1.54),'Hips');tube([(0,1.38,1.54),(.08,1.65,1.30),(.15,1.86,.94)],[.10,.082,.038],'929fa8',ta,'fur',19,17)
 ruff((.15,1.85,.94),(.17,1.91,.73),.10,ta,'b2c2c7','e5e7db')
 # protective spine armor, split plates instead of duplicated huge mesh
 for j in range(7):
  y=-.67+.36*j;z=2.60-.05*j;b='Chest' if j<3 else 'Hips'
  orb((0,y,z),(.28,.22,.12),'80a3b2',b,'ice',20,12)
  gem((0,y,z+.13),(.13,.18,.23-.016*j),'99e6f4',b,'aurora')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Chest',.023*sin(u));r('Head',.043*sin(u),0,.085*sin(u));r('Tail',.07*sin(u),0,.19*sin(u));l('Root',0,0,.045*(1-cos(2*u)) if k=='Walk_Heavy' else 0)
  for j in range(7):r('Trunk'+str(j),.07*sin(u-j*.43),0,.07*sin(u-j*.4))
  for s,side in [(-1,'L'),(1,'R')]:
   r('Ear_'+side,0,s*.14*sin(u+s))
   for k2 in ['Front','Hind']:
    v=sin(u+s*pi/2+(pi if k2=='Hind' else 0));amp=.28 if k=='Walk_Heavy' else .025
    r(k2+'_'+side,amp*v);r(k2+'Shin_'+side,-amp*.72*max(v,0));r(k2+'Foot_'+side,-amp*.22*v)
    if k=='Stomp' and k2=='Front':r(k2+'_'+side,-.43*h);r(k2+'Shin_'+side,.50*h)
   if k=='Roar':r('Ear_'+side,0,s*.45*h)
  if k=='Roar':r('Head',-.22*h);r('Chest',-.14*h)
  if k=='Trunk_Sweep':
   for j in range(7):r('Trunk'+str(j),.17*h,0,.32*sin(u)*h)
  if k=='Frost_Charge':l('Root',0,-.32*h,.05*h);r('Head',.21*h);r('Chest',.10*h)
  if k=='Stomp':l('Root',0,0,.13*h);r('Chest',-.20*h);r('Head',.14*h)
  if k=='Stagger':r('Chest',-.21*h,0,.21*sin(u)*h);r('Head',.22*h)
 render_anim('VEL_B005_Givremorne',[('Idle_Guard',3.6),('Walk_Heavy',2.4),('Roar',2.5),('Trunk_Sweep',2.0),('Frost_Charge',1.8),('Stomp',1.85),('Stagger',1.4)],anim)

def bridge():
 start();rng=random.Random(30105)
 # modular bridge across a narrow chasm, glazed stone piers and wooden deck.
 def zdeck(y):return 1.07+.10*cos(y*pi/3.3)
 def crag(t,a,p):return mix('5e8398','a9ccd1',.22+.46*t+.12*sin(9*a+t*8)**2)
 def rockshape(cx,cy,cz,rx,ry,rz,col,b='Root',mat='ice'):
  orb((cx,cy,cz),(rx,ry,rz),col,b,mat,18,12)
 def block(center,H,c,mat='wood',b='Root'):
  # beveled rectangular solid, 8-point chamfered section, 4 rings along Z.
  x,y,z=center;hx,hy,hz=H;be=.085
  outline=[(-1+be,-1),(1-be,-1),(1,-1+be),(1,1-be),(1-be,1),(-1+be,1),(-1,1-be),(-1,-1+be)]
  def fn(u,t):
   a=round(u*8)%8;px,py=outline[a];f=.94 if t in [0,1] else 1;return V([x+hx*px*f,y+hy*py*f,z+hz*(2*t-1)]),c,(u,t),b
  g=gs[mat];g.grid(8,3,fn,False,True)
  for side in [-1,1]:
   zz=z+hz*side;mid=g.pt((x,y,zz),c,(.5,.5),b)
   ids=[g.pt((x+hx*.94*px,y+hy*.94*py,zz),c,((px+1)/2,(py+1)/2),b) for px,py in outline]
   for j in range(8):
    if side==1:g.tri(mid,ids[j],ids[(j+1)%8])
    else:g.tri(mid,ids[(j+1)%8],ids[j])
 # substantial ice-clad end abutments
 for s in [-1,1]:
  y=s*2.85
  for i in range(8):
   a=tau*i/8;rockshape(.65*cos(a),y+.35*sin(a),.30+.1*rng.random(),.45+.15*rng.random(),.45,.38,crag)
  block((0,y,.72),(1.05,.43,.26),'799caa','rock')
  block((0,y,.995),(1.06,.40,.075),'cadfdf','snow')
  for j in range(5):
   p=V([s*.87+(j%2)*.12,y-.32+.15*j,.60]);gem(p,(.13,.10,.27),'8ccddd','Root','aurora')
 # arched twin structural supports under the path
 for s in [-1,1]:
  x=s*.86;pts=[(x,-2.76,.82),(x,-1.80,.51),(x,0,.19),(x,1.80,.51),(x,2.76,.82)]
  tube(pts,[(.17,.16),(.15,.16),(.15,.15),(.15,.16),(.17,.16)],'49697b','Root','wood',19,32,repeat=3)
  tube([(x,-2.76,zdeck(-2.76)-.13),(x,-1.38,zdeck(-1.38)-.13),(x,0,zdeck(0)-.13),(x,1.38,zdeck(1.38)-.13),(x,2.76,zdeck(2.76)-.13)],[.13]*5,'677e8b','Root','wood',18,30,repeat=3)
  for j in range(10):
   y=-2.46+j*.54;z=zdeck(y)-.15
   p=V([x,y,.34+.43*(abs(y)/2.8)**1.3]);q=V([x,y+.22,z]);tube([p,(p+q)*.5,q],[.065,.058,.055],'668594','Root','wood',10,10)
 # full-width walkable deck; individual irregular snow ridges not blocking central route.
 for j in range(23):
  y=-2.64+j*.24;z=zdeck(y);col=mix('77959b','b8c5bd',.25+.35*rng.random())
  block((0,y,z),(1.00,.112,.066),col,'wood')
  for s in [-1,1]:
   if j%2==0:
    orb((s*.73,y,z+.066),(.24,.116,.032+.012*rng.random()),'e1e9e5','Root','snow',15,9)
   for i in range(2):orb((s*.85+s*.044*i,y,z+.068),(.016,.017,.007),'526776','Root','trim',9,6)
 # carved handrail posts and frozen rope, ornamental lights on four points.
 for s,side in [(-1,'L'),(1,'R')]:
  x=s*1.02
  for j in range(7):
   y=-2.64+j*.88;z=zdeck(y)
   tube([(x,y,z-.08),(x,y,z+.30),(x,y,z+.63)],[.102,.085,.073],'627f94','Root','wood',14,15)
   orb((x,y,z+.64),(.12,.12,.08),'b5d7e0','Root','ice',18,12)
   for k in range(3):
    a=tau*k/3;gem((x+.10*cos(a),y+.10*sin(a),z+.34),(.038,.037,.080),'8fdcdd','Root','aurora')
   if j<6:
    yy=y+.88;zz=zdeck(yy);tube([(x,y,z+.54),(x,y+.44,(z+zz)*.5+.45),(x,yy,zz+.54)],[.042,.042,.042],'9eaaa5','Root','wood',12,14,repeat=3)
    tube([(x,y,z+.30),(x,y+.44,(z+zz)*.5+.22),(x,yy,zz+.30)],[.027,.028,.027],'b5c5c6','Root','wood',10,14,repeat=3)
   if j in [0,3,6]:
    # pendant lantern swings on its own pivot; metal ribs enclose glowing crystal.
    pivot=V([x,y,z+.94]);b=joint('Lantern_'+side+str(j),pivot,'Root')
    tube([(x,y,z+.61),(x,y,z+.91),pivot],[.044,.033,.026],'7892a6','Root','trim',10,10)
    p=pivot+V([0,0,-.16]);tube([pivot,(pivot+p)*.5,p],[.018,.017,.025],'b7c7c7',b,'trim',9,8)
    gem(p+V([0,0,-.12]),(.106,.092,.17),'c4f6e8',b,'aurora')
    for k in range(4):
     a=tau*k/4;rr=.102;pp=p+V([rr*.65*cos(a),rr*.65*sin(a),.01]);q=p+V([rr*cos(a),rr*sin(a),-.13]);tip=p+V([rr*.65*cos(a),rr*.65*sin(a),-.27]);tube([pp,q,tip],[.012,.013,.012],'abbcca',b,'trim',7,9)
    orb(p+V([0,0,.016]),(.075,.075,.032),'a0b6c1',b,'trim',18,10)
    orb(p+V([0,0,-.276]),(.073,.073,.03),'a0b6c1',b,'trim',18,10)
    for k in range(2):
     p2=p+V([.042*(-1)**k,.025,.0]);tube([p2,p2+V([0,0,-.1]),p2+V([0,0,-.20])],[.019,.012,.002],'8dd6e6',b,'ice',8,8)
 # icicles hanging below the bridge, thin growths around foundations
 for j in range(22):
  y=-2.70+j*.245;x=(1 if j%2==0 else -1)*(.88+.08*rng.random());z=zdeck(y)-.08;h=.12+.34*rng.random();p=V([x,y,z]);q=p+V([.02*sin(j),.02*cos(j),-h]);tube([p,(p+q)*.5,q],[.049+.025*rng.random(),.033,.001],'88b8c9','Root','ice',8,9)
 # frost marker on each side, low crystal cluster for player navigation
 for s in [-1,1]:
  for j in range(4):
   x=s*(.97+.1*j);y=s*2.97+.13*sin(j);p=V([x,y,.91]);q=p+V([.085*s,0,.34+.07*j]);tube([p,(p+q)*.5,q],[.10,.07,.001],lambda t,a,p:mix('7c9fae','a8e8ed',t),'Root','aurora',7,9)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2
  for s,side in [(-1,'L'),(1,'R')]:
   for j in [0,3,6]:
    b='Lantern_'+side+str(j);amp=.24 if k=='Blizzard' else .065
    r(b,amp*sin(u+j*.4+s),amp*.7*cos(u+j*.6),.07*sin(u+j))
    if k=='Beacon_Awake':sc(b,1+.07*h,1+.07*h,1+.07*h)
 render_anim('VEL_E003_Passerelle_des_Aurores',[('Gentle_Wind',4.2),('Blizzard',2.8),('Beacon_Awake',3.3)],anim)

if __name__=='__main__':
 for fn in sys.argv[1:] or ['hare','penguin','seal','mammoth','bridge']:globals()[fn]()
