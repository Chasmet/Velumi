"""VELUMI lot 04 — Faune et gardien des grottes luminescentes."""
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
def bat():
 start();joint('Body',(0,.04,.62),'Root');joint('Head',(0,-.17,.91),'Body');joint('Tail',(0,.25,.38),'Body')
 def fur(t,a,p):return mix('4a304e','af8299',.26+.54*t)
 orb((0,.055,.61),(.25,.22,.33),fur,'Body','fur',40,24)
 orb((0,-.14,.61),(.195,.12,.25),'c9a6b0','Body','fur',30,20)
 orb((0,-.19,.94),(.31,.25,.27),fur,'Head','fur',42,24)
 orb((0,-.384,.86),(.132,.14,.12),'dfbac1','Head','fur',26,18)
 orb((0,-.49,.90),(.066,.031,.034),'583547','Head','ink',22,14)
 line([(-.10,-.475,.827),(0,-.494,.804),(.10,-.475,.827)],.009,'533443','Head','ink',8,15)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.177,-.365,.988),(.112,.065,.132),'Head','f5dec8')
  orb((s*.12,-.41,.84),(.041,.025,.023),'eab5aa','Head','fur',18,12)
  e=joint('Ear_'+side,(s*.185,-.11,1.08),'Head')
  p=V([s*.18,-.12,1.09]);q=V([s*.41,-.04,1.66])
  tube([p,(p+q)*.5+V([s*.035,0,.03]),q],[(.16,.11),(.12,.06),(.004,.004)],'8c647e',e,'fur',25,20)
  leaf(p+V([0,-.105,.02]),q+V([0,-.05,-.07]),.112,(0,-.04,.02),(1,0,0),'915a78','f2bdca',e,False,'fur',15)
  a=joint('Wing_'+side,(s*.205,.035,.78),'Body');b=joint('Finger_'+side,(s*.83,-.03,.86),a);c=joint('WingTip_'+side,(s*1.35,.04,.65),b)
  # articulated membrane with curved scallops, radial anatomy and purple iridescence
  p=V([s*.20,.055,.78]);w=V([s*.83,-.03,.86]);tip=V([s*1.65,.12,.76]);edge=V([s*.22,.43,.39])
  limb([p,(p+w)*.5+V([0,-.05,.05]),w],[.055,.046,.023],'866688',a,b,'fur',14,14)
  limb([w,(w+tip)*.5+V([0,-.05,.02]),tip],[.024,.018,.004],'ac7a9c',b,c,'fur',13,17)
  def surface(u,v):
   outer=V([s*(.22+1.43*sin(pi*u/2)),.43-.31*u+.07*sin(5*pi*u)**2,.39+.37*u-.058*sin(6*pi*u)**2])
   anchor=p*(1-u)+tip*u
   pp=anchor*(1-v)+outer*v+V([0,.045*sin(pi*v)*sin(pi*u),-.03*sin(pi*v)])
   wt=W(a,b,S(.22,.62,u)) if u<.63 else W(b,c,S(.63,.97,u))
   clr=pal([(0,'4f385e'),(.24,'795477'),(.64,'b77da1'),(.87,'e6a99b'),(1,'563c61')],v)
   clr=mix(clr,'482e50',.32*sin(pi*u*5)**8)
   return pp,clr,(u,v),wt
  gs['wing'].grid(55,24,surface,s==1)
  for j in range(1,7):
   u=j/6;ww=[surface(u,v)[0]+V([0,-.006,.002]) for v in np.linspace(.04,1,11)]
   tube(ww,[.013*(1-v)+.003 for v in np.linspace(0,1,len(ww))],'c78ea9',surface(u,.2)[3],'trim',8,13)
  # rear edge follows the scalloped outline, blending with moving skeletal segments
  for j in range(5):
   lo=j/5;hi=(j+1)/5;ps=[surface(u,1)[0] for u in np.linspace(lo,hi,13)]
   tube(ps,[.010]*len(ps),'a17596',surface((lo+hi)*.5,1)[3],'trim',8,16)
  foot=joint('Foot_'+side,(s*.13,.09,.38),'Body')
  tube([(s*.13,.08,.42),(s*.14,.04,.225),(s*.15,-.02,.16)],[.045,.031,.025],'af829e',foot,'fur',14,14)
  for j in range(3):ruff((s*.15+(j-1)*.025,-.02,.17),(s*.15+(j-1)*.028,-.075,.115),.019,foot,'907786','e9c8b3','rock')
 for j in range(5):
  x=(j-2)*.064;ruff((x,-.21,.70),(x,-.24,.48+.025*abs(j-2)),.047,'Body','e1b4bd','f6d2c2')
 gem((0,-.405,1.16),(.055,.027,.083),'a5eacf','Head')
 leaf((0,.25,.42),(0,.48,.21),.18,(0,0,.025),(1,0,0),'5a405c','b792ad','Tail',True,'wing',15)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.035*sin(u),0,.025*sin(u));r('Head',.06*cos(u),0,.13*sin(u));r('Tail',.12*sin(u));l('Root',0,0,.08*sin(u*2) if k=='Flutter' else 0)
  for s,side in [(-1,'L'),(1,'R')]:
   v=1.0*sin(3*u) if k=='Flutter' else .17*sin(u) if k=='Glide' else -.84+.06*sin(u)
   r('Wing_'+side,0,s*v,s*(.42 if k in ['Perch','Listen'] else .05*sin(u)));r('Finger_'+side,0,s*.27*sin(3*u) if k=='Flutter' else s*.12,s*.10*sin(u));r('WingTip_'+side,0,s*.35*sin(3*u+.4) if k=='Flutter' else s*.12)
   r('Ear_'+side,.13*sin(u+s),s*.09*sin(u));r('Foot_'+side,.16*sin(u+s))
  if k=='Listen':r('Head',-.25*h,0,.63*sin(u)*h)
 render_anim('VEL_F007_Vesperelle',[('Flutter',1.25),('Glide',2.4),('Perch',3.3),('Listen',2.7)],anim)

def salamander():
 start();joint('Body',(0,.13,.31),'Root');joint('Neck',(0,-.32,.37),'Body');joint('Head',(0,-.55,.40),'Neck')
 p=V([(0,.34,.30),(0,.64,.27),(.06,.98,.25),(.19,1.30,.26),(.31,1.56,.31),(.28,1.80,.39)])
 for i,v in enumerate(p):joint('Tail'+str(i),v,'Body' if i==0 else 'Tail'+str(i-1))
 def wt(t):
  f=t*5;i=min(4,int(f));return W('Tail'+str(i),'Tail'+str(i+1),f-i)
 def skin(t,a,p):
  x,y,z=p;spot=sin(21*x+9*y)*sin(20*y+7*z);return mix('1a6570','7adbc1',.30+.32*t+.19*spot)
 orb((0,.12,.32),(.285,.54,.24),skin,'Body','scale',40,25)
 tube(p,[(.19,.18),(.17,.145),(.13,.12),(.085,.085),(.055,.055),(.003,.004)],skin,wt,'scale',34,35,repeat=2)
 orb((0,-.50,.40),(.30,.34,.22),skin,'Head','scale',42,26)
 orb((0,-.63,.285),(.24,.25,.12),'e7d4be','Head','fur',30,18)
 line([(-.23,-.68,.37),(-.14,-.77,.335),(0,-.83,.33),(.14,-.77,.335),(.23,-.68,.37)],.009,'23535a','Head','ink',9,20)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.196,-.701,.464),(.098,.055,.114),'Head','ddffd3')
  orb((s*.243,-.65,.345),(.044,.027,.023),'eec2a8','Head','fur',16,10)
  # six feathery branchial fronds give the cave-creature silhouette
  for j in range(3):
   a=joint('Gill_'+side+str(j),(s*.24,-.39+.10*j,.43-.075*j),'Head')
   st=V([s*.24,-.39+.10*j,.43-.075*j]);q=st+V([s*(.33-.035*j),.18+.08*j,.22-.04*j])
   tube([st,(st+q)*.5+V([0,0,.035]),q],[.045,.034,.002],'dd8ea5',a,'scale',16,14)
   for i in range(6):
    v=.15+.13*i;k=st*(1-v)+q*v;f=k+V([s*.10,.04+.025*i,.115-.012*i])
    leaf(k,f,.041,(0,.02,0),(0,1,0),'b8618c','f2bcb5',a,True,'wing',10)
  for k,y in [('Front',-.26),('Hind',.42)]:
   a=joint(k+'_'+side,(s*.235,y,.275),'Body');b=joint(k+'Foot_'+side,(s*.43,y-.03,.115),a)
   limb([(s*.235,y,.30),(s*.37,y+.02,.21),(s*.43,y-.03,.115)],[.072,.061,.041],skin,a,b,'scale',18,15)
   orb((s*.43,y-.075,.095),(.086,.098,.060),'75bfa0',b,'scale',22,14)
   for j in range(4):
    x=s*.43+(j-1.5)*.045;st=V([s*.43,y-.10,.095]);q=V([x+s*.018,y-.235+.014*abs(j-1.5),.045]);tube([st,(st+q)*.5,q],[.022,.018,.012],'a6dcc1',b,'scale',9,8);orb(q,(.017,.020,.013),'ddf4d0',b,'scale',12,8)
  for i in range(10):
   y=-.30+.08*i;z=.42+.05*sin(i);p1=V([s*(.23-.05*sin(i)),y,z]);orb(p1,(.013,.028,.016),'b4f8d7','Body','gem',10,7)
 # flexible dorsal leaf-shaped fin extending along tail
 for i in range(12):
  t=i/11;f=t*5;j=min(4,int(f));v=f-j;pt=p[j]*(1-v)+p[j+1]*v+V([0,0,.15*(1-t)])
  leaf(pt,pt+V([.015,.15,.13*(1-t)+.025]),.057*(1-t)+.014,(0,0,.018),(1,0,0),'288a89','b0e2b0','Tail'+str(j),True,'wing',10)
 gem((0,-.54,.616),(.037,.032,.055),'9af2c1','Head')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.023*sin(u),0,.09*sin(u));r('Neck',.035*sin(u),0,.12*sin(u+.6));r('Head',.044*sin(u),0,.08*sin(u));l('Root',0,0,.02*sin(2*u) if k=='Walk' else 0)
  for i in range(6):r('Tail'+str(i),.03*sin(u-i*.5),0,(.33 if k=='Swim' else .12)*sin(u-i*.65))
  for s,side in [(-1,'L'),(1,'R')]:
   for i in range(3):r('Gill_'+side+str(i),.075*sin(u+i),s*.17*sin(u+i*.3),s*.06*sin(u))
   for k2 in ['Front','Hind']:
    v=sin(u+s*pi/2+(pi if k2=='Hind' else 0));amp=.45 if k=='Walk' else .28 if k=='Swim' else 0
    r(k2+'_'+side,amp*v,0,s*.21*amp*v);r(k2+'Foot_'+side,-amp*.65*v)
  if k=='Alert':r('Neck',-.30*h);r('Head',-.14*h,0,.36*sin(u)*h)
 render_anim('VEL_F008_Axolune',[('Idle_Breathing',3.4),('Walk',1.55),('Swim',1.4),('Alert',2.0)],anim)

def beetle():
 start();joint('Body',(0,.08,.36),'Root');joint('Head',(0,-.25,.36),'Body')
 def shell(t,a,p):return pal([(0,'2c324c'),(.35,'3c637e'),(.67,'9182b7'),(1,'e2c3a1')],t)
 orb((0,.13,.38),(.34,.55,.31),shell,'Body','scale',40,26)
 orb((0,-.27,.39),(.25,.25,.20),'4a536f','Head','rock',36,22)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.141,-.46,.43),(.09,.052,.095),'Head','e7e8d1')
  a=joint('Antenna_'+side,(s*.10,-.38,.54),'Head')
  tube([(s*.10,-.38,.54),(s*.19,-.51,.68),(s*.30,-.60,.78),(s*.35,-.65,.72)],[.024,.018,.014,.003],'c2adc5',a,'trim',12,18)
  gem((s*.35,-.65,.72),(.035,.035,.055),'c1e9e9',a)
  # domed hinged elytra with nested decorative shell ribs
  b=joint('Shell_'+side,(s*.07,-.15,.62),'Body')
  def cap(u,v):
   a=pi*u/2;f=sin(pi*v)**.68;x=s*(.020+.34*sin(a)*f);y=-.18+.80*v;z=.42+.275*max(0,cos(a)*f)**.7;colr=mix('455575','a291b5',.29+.46*cos(a)*f);colr=mix(colr,'d7bc91',.22*sin(v*34*pi)**6)
   return V([x,y,z]),colr,(u,v),b
  gs['scale'].grid(40,34,cap,s==1)
  for j in range(4):
   u=.20+.19*j;ps=[cap(u,v)[0]+V([0,0,.008]) for v in np.linspace(.05,.95,21)]
   tube(ps,[.009+.003*sin(pi*v) for v in np.linspace(0,1,21)],'bda6ad',b,'trim',8,20)
  c=joint('FlightWing_'+side,(s*.10,-.04,.49),'Body')
  leaf((s*.10,-.04,.50),(s*.86,.35,.47),.215,(0,0,.05),(0,1,0),'506284','e9c9b9',c,True,'wing',24)
  for j in range(3):
   y=-.21+j*.28;k=joint('Leg_'+side+str(j),(s*.25,y,.32),'Body');f=joint('Foot_'+side+str(j),(s*.46,y+.03,.17),k)
   limb([(s*.25,y,.32),(s*.40,y+.04,.29),(s*.46,y+.03,.17)],[.046,.039,.025],'6e6682',k,f,'scale',14,12)
   tube([(s*.46,y+.03,.17),(s*.53,y+.06,.07),(s*.61,y+.04,.03)],[.028,.021,.003],'c0a49d',f,'rock',12,13)
  for j in range(3):
   p=V([s*.23,-.14+.26*j,.61]);gem(p,(.047,.048,.083),'9ee5d5',b)
 gem((0,-.22,.58),(.058,.041,.087),'afecdb','Head')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.025*sin(u));r('Head',.05*cos(u),0,.07*sin(u));l('Root',0,0,.055*sin(2*u) if k=='Flight' else 0)
  for s,side in [(-1,'L'),(1,'R')]:
   r('Antenna_'+side,.12*sin(u+s),s*.10*sin(u))
   r('Shell_'+side,0,s*(-.9+.08*sin(u) if k=='Flight' else .04*sin(u)))
   r('FlightWing_'+side,0,s*(1.15*sin(4*u) if k=='Flight' else 1.24),s*(.12*sin(u) if k=='Flight' else .95))
   for j in range(3):
    v=sin(u+j*pi+s*pi/2);amp=.30 if k=='Walk' else .025
    r('Leg_'+side+str(j),.05*v,0,s*amp*v);r('Foot_'+side+str(j),-.14*amp*v,s*.06*v)
  if k=='Threat':r('Body',-.15*h);r('Head',-.15*h)
 render_anim('VEL_F009_Opalys',[('Idle',3.0),('Walk',1.2),('Flight',1.1),('Threat',2)],anim)
def dragon():
 start();joint('Hips',(0,.52,1.12),'Root');joint('Chest',(0,-.52,1.33),'Hips');joint('Neck',(0,-.92,1.61),'Chest');joint('Head',(0,-1.24,2.12),'Neck');joint('Jaw',(0,-1.54,1.93),'Head')
 def hide(t,a,p):return mix('273e50','678c93',.25+.43*t+.17*sin(a*5+t*9))
 def stone(t,a,p):return mix('304658','9da6b6',.18+.65*t)
 orb((0,.17,1.14),(.66,1.10,.67),hide,'Hips','scale',48,28)
 orb((0,-.56,1.37),(.70,.65,.71),hide,'Chest','scale',44,26)
 limb([(0,-.60,1.43),(0,-.84,1.73),(0,-1.12,2.02),(0,-1.21,2.14)],[.48,.39,.33,.31],hide,'Chest','Neck','scale',35,24)
 # throat armored ridges
 for i in range(7):
  y=-.87-.065*i;z=1.28+.125*i;orb((0,y,z),(.32-.014*i,.13,.095),'a9b5b3','Chest' if i<3 else 'Neck','rock',24,14)
 orb((0,-1.29,2.15),(.47,.53,.42),hide,'Head','scale',44,26)
 tube([(0,-1.48,2.13),(0,-1.77,2.09),(0,-2.14,2.03)],[(.40,.26),(.30,.20),(.24,.16)],'758f8d','Head','scale',33,20)
 orb((0,-1.83,1.91),(.30,.44,.155),'293746','Jaw','scale',32,20)
 orb((0,-2.10,2.03),(.225,.135,.105),'4d5b68','Head','rock',28,16)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.277,-1.70,2.29),(.141,.063,.137),'Head','fff1c7')
  tube([(s*.11,-1.72,2.42),(s*.29,-1.73,2.46),(s*.46,-1.50,2.49)],[.067,.095,.032],'566d7c','Head','rock',18,13)
  orb((s*.135,-2.19,2.075),(.052,.031,.034),'273746','Head','ink',16,11)
  for j in range(4):
   p=V([s*(.22+.023*j),-2.03+.132*j,1.98]);ruff(p,p+V([0,-.016,-.12+.011*j]),.034,'Head','d2c7af','f5ebd6','rock')
  # swept brow horn and extra jaw / crown crystals
  p=V([s*.31,-1.16,2.42]);q=V([s*.54,-.74,2.99])
  tube([p,(p+q)*.5+V([s*.06,0,.04]),q],[.14,.095,.002],stone,'Head','rock',25,20)
  p=V([s*.38,-1.23,2.12]);q=p+V([s*.34,.32,.13]);ruff(p,q,.12,'Head','587386','c4b8ca','rock')
  gem((s*.41,-1.21,2.28),(.10,.10,.18),'8fd9e5','Head','gem')
  # weight-bearing quadruped legs; paw and claws
  for k,y,z in [('Front',-.58,1.20),('Hind',.65,1.09)]:
   x=.48;par='Chest' if k=='Front' else 'Hips'
   a=joint(k+'_'+side,(s*x,y,z),par);b=joint(k+'Shin_'+side,(s*.64,y+(.08 if k=='Front' else -.19),.54),a);f=joint(k+'Paw_'+side,(s*.67,y-.08,.15),b)
   orb((s*.49,y,z-.19),(.30,.30,.39),hide,a,'scale',30,20)
   limb([(s*x,y,z),(s*.59,y,.86),(s*.64,y+(.08 if k=='Front' else -.19),.54),(s*.67,y-.08,.15)],[.24,.19,.15,.10],hide,a,b,'scale',23,20)
   orb((s*.67,y-.14,.13),(.23,.30,.12),'4c6472',f,'scale',29,17)
   for i in range(3):ruff((s*.67+(i-1)*.14,y-.35,.11),(s*.67+(i-1)*.14,y-.51,.044),.064,f,'c4c6b7','eee0cb','rock')
   for i in range(3):
    p=V([s*(.65+.045*i),y-.04,z-.12-.15*i]);gem(p,(.09,.08,.14),'85b7d0',a,'gem')
  # wings: weighted arm, two ribs, layered crystalline webbed membrane
  a=joint('Wing_'+side,(s*.54,-.35,1.78),'Chest');b=joint('WingElbow_'+side,(s*1.29,-.13,2.42),a);c=joint('WingTip_'+side,(s*1.98,.20,2.33),b)
  p=V([s*.54,-.35,1.78]);w=V([s*1.29,-.13,2.42]);tip=V([s*2.85,.45,2.35])
  limb([p,(p+w)*.5,w],[.16,.11,.08],hide,a,b,'scale',22,20)
  limb([w,V([s*2.0,.13,2.50]),tip],[.085,.06,.008],stone,b,c,'rock',20,24)
  def surface(u,v):
   an=p*(1-u)+tip*u;an+=V([0,-.20*sin(pi*u),.47*sin(pi*u)])
   ou=V([s*(.56+2.29*u),.69+.66*sin(pi*u)-.24*u,.99+.51*u-.16*sin(4*pi*u)**2])
   pp=an*(1-v)+ou*v+V([0,.12*sin(pi*v)*sin(pi*u),.10*sin(pi*v)])
   wt=W(a,b,S(.12,.58,u)) if u<.56 else W(b,c,S(.56,.97,u))
   clr=pal([(0,'3f526b'),(.24,'527b86'),(.55,'789fa6'),(.83,'adbec0'),(1,'615f84')],v)
   clr=mix(clr,'bdc5cc',.23*sin(13*pi*u)**8)
   return pp,clr,(u,v),wt
  gs['wing'].grid(60,26,surface,s==1)
  for j in range(1,8):
   u=j/8;ps=[surface(u,v)[0]+V([0,-.014,.007]) for v in np.linspace(.0,1,16)];tube(ps,[.057*(1-v)+.007 for v in np.linspace(0,1,16)],'829aa9',surface(u,.2)[3],'rock',11,18)
  for j in range(5):u=(j+.5)/5;pt=surface(u,.19)[0];gem(pt,(.067,.053,.12),'86d2dd', 'Wing_'+side if u<.35 else 'WingElbow_'+side if u<.72 else 'WingTip_'+side)
  # wing claw at leading apex
  ruff(w,w+V([s*.065,-.20,.20]),.063,b,'626d81','ddd1c1','rock')
 # serpentine articulated tail with crystalline dorsal plates
 pts=V([(0,1.06,1.06),(.02,1.54,.88),(.16,2.02,.68),(.42,2.48,.66),(.75,2.91,.80),(1.05,3.22,1.12),(1.18,3.35,1.44)])
 for i,p in enumerate(pts):joint('Tail'+str(i),p,'Hips' if i==0 else 'Tail'+str(i-1))
 def wt(t):
  f=t*6;i=min(5,int(f));return W('Tail'+str(i),'Tail'+str(i+1),f-i)
 tube(pts,[.40,.33,.26,.20,.14,.085,.003],hide,wt,'scale',36,44,repeat=3)
 for i in range(14):
  if i<7:
   y=-.70+.29*i;z=1.87-.08*i;p=V([.0,y,z+.09]);b='Chest' if i<3 else 'Hips';r=.13
  else:
   x=(i-7)*.99;j=min(5,int(x));v=x-j;p=pts[j]*(1-v)+pts[j+1]*v+V([0,0,.34-.045*j]);b='Tail'+str(j);r=.13-.012*j
  gem(p,(r,r*.73,r*1.8),'83cbd8',b)
 gem((0,-1.51,2.54),(.11,.085,.16),'b8e4de','Head')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Chest',.03*sin(u));r('Neck',.05*sin(u));r('Head',.045*sin(u),0,.085*sin(u));r('Jaw',.045*sin(u));l('Root',0,0,.06*sin(2*u) if k=='Walk_Heavy' else .14*(1-cos(u)) if k=='Wing_Buffet' else 0)
  for i in range(7):r('Tail'+str(i),.05*sin(u-i*.4),0,.14*sin(u-i*.4))
  for s,side in [(-1,'L'),(1,'R')]:
   for k2 in ['Front','Hind']:
    v=sin(u+s*pi/2+(pi if k2=='Hind' else 0));amp=.37 if k=='Walk_Heavy' else .025
    r(k2+'_'+side,amp*v);r(k2+'Shin_'+side,-amp*.65*max(v,0));r(k2+'Paw_'+side,-amp*.17*v)
   amp=.68*sin(2*u) if k=='Wing_Buffet' else .08*sin(u)
   r('Wing_'+side,0,s*amp,s*.05*sin(u));r('WingElbow_'+side,0,s*.23*sin(u));r('WingTip_'+side,0,s*.18*sin(u))
  if k=='Roar':r('Neck',-.23*h);r('Head',-.22*h);r('Jaw',.64*h)
  if k=='Crystal_Breath':r('Neck',.22*h);r('Head',.20*h);r('Jaw',.42*h);l('Root',0,-.22*h,.02*h)
  if k=='Stagger':r('Chest',-.12*h,0,.20*sin(u)*h);r('Head',.27*h)
 render_anim('VEL_B004_Litharion',[('Idle_Guard',3.6),('Walk_Heavy',2.1),('Wing_Buffet',1.8),('Roar',2.3),('Crystal_Breath',2.5),('Stagger',1.4)],anim)

def gate():
 start();rng=random.Random(741)
 # natural basalt arch standing on chunky fractured foundation, crystal vein trim
 def crag(t,a,p):return mix('293f4d','889aa0',.26+.32*t+.19*sin(8*a+11*t)**2)
 for s,side in [(-1,'L'),(1,'R')]:
  for j in range(4):
   x=s*(1.60+.37*cos(j*2.4));y=.18+.42*sin(j*2.4);rr=.63+.1*sin(j)
   orb((x,y,.27),(rr,.70,.32),crag,'Root','rock',19,12)
  pts=[(s*1.62,0,.20),(s*1.64,.01,1.0),(s*1.54,.02,1.96),(s*1.29,.03,2.76),(s*.75,.03,3.32),(s*.06,.02,3.52)]
  tube(pts,[(.62,.50),(.58,.47),(.52,.46),(.54,.44),(.47,.40),(.45,.39)],crag,'Root','rock',17,39,twist=.26,repeat=3)
  # asymmetric stone strata and faceted protrusions along the arch
  for j in range(8):
   t=.09+j*.11;f=t*5;i=min(4,int(f));v=f-i;p=V(pts[i])*(1-v)+V(pts[i+1])*v
   for k in range(3):
    a=k*2.3+j*.9;q=p+V([.23*cos(a),.25*sin(a),.10*sin(k)])
    orb(q,(.33+.10*rng.random(),.32,.23+.08*rng.random()),crag,'Root','rock',14,10)
   if j%2==0:
    q=p+V([s*.39,-.07,.04]);gem(q,(.115,.10,.24),'7ed7d5','Root')
  # layered blue-green crystal clusters on both flanks
  for i in range(12):
   a=tau*i/12;rs=.35+.26*rng.random();p=V([s*1.70+rs*cos(a),rs*sin(a),.38+.10*rng.random()])
   h=.24+.76*rng.random();q=p+V([.16*cos(a),.16*sin(a),h]);tube([p,p*.21+q*.79,q],[(.10+.07*rng.random(),.085),(.09,.07),(.001,.001)],lambda t,a,p:mix('446e85','9fe5dc',t),'Root','gem',7,9,twist=.04)
  # curving vine outlines on the front face
  vine([(s*1.57,-.56,.31),(s*1.69,-.47,.76),(s*1.41,-.49,1.18),(s*1.53,-.42,1.65),(s*1.34,-.41,2.15),(s*1.11,-.39,2.65)],'Root','416d60')
  # side hanging mineral needles, each with articulated soft hanging plant
  for j in range(3):
   startp=V([s*(1.08-.25*j),.07,2.93+.17*j]);end=startp+V([.035*sin(j),.02,-.31-.16*j])
   tube([startp,(startp+end)*.5,end],[.12,.07,.002],crag,'Root','rock',9,10)
   b=joint('Tendril_'+side+str(j),startp,'Root');st=startp+V([0,-.18,.03]);q=st+V([s*.06,-.06,-.55-.05*j]);tube([st,(st+q)*.5+V([s*.07,0,0]),q],[.017,.014,.002],'61998d',b,'fabric',9,12)
   for k in range(4):
    p=st*(1-k/4)+q*(k/4);leaf(p,p+V([.15*(-1)**k,.01,-.16]),.055,(0,-.01,0),(1,0,0),'387a74','b0d7b0',b,True,'fabric',9)
   gem(q,(.043,.044,.09),'d1f6dc',b)
 # inscribed floating keypiece, central stone plinth, ring of levitating shards
 for j in range(7):
  a=tau*j/7;orb((.51*cos(a),.41*sin(a),.16),(.30,.24,.18),'576c75','Root','rock',16,11)
 orb((0,0,.27),(.40,.39,.24),crag,'Root','rock',26,15)
 joint('Keystone',(0,0,1.94),'Root');gem((0,0,1.94),(.31,.22,.59),'9cefe2','Keystone')
 gem((0,0,1.94),(.18,.15,.40),'c4f7dc','Keystone','gem')
 for j in range(8):
  a=tau*j/8;p=V([.64*cos(a),.08,.64*sin(a)+1.94]);b=joint('Shard'+str(j),p,'Keystone');gem(p,(.070,.048,.12),'90d5d9',b)
 # hand-carved decorative stones at top of arch
 for j in range(5):
  x=(j-2)*.215;p=V([x,-.375,3.48-.04*abs(j-2)]);gem(p,(.070,.045,.125),'a8e8d9','Root')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Keystone',.045*sin(u),.36*sin(u),.03*sin(u));l('Keystone',0,0,.095*sin(u)+(.22*h if k=='Activate' else 0))
  sc('Keystone',1+.04*sin(u)+( .15*h if k=='Activate' else 0),1+.04*sin(u),1+.04*sin(u))
  for j in range(8):
   a=j*tau/8;r('Shard'+str(j),.15*sin(u+a),.10*cos(u+a));l('Shard'+str(j),.045*cos(u+a),.035*sin(u+a),.06*sin(u+a))
  for s,side in [(-1,'L'),(1,'R')]:
   for j in range(3):r('Tendril_'+side+str(j),.11*sin(u+j+s),.07*cos(u+j),.06*sin(u))
  if k=='Dormant':r('Keystone',.015*sin(u),.07*sin(u));l('Keystone',0,0,.025*sin(u))
 render_anim('VEL_E002_Porte_des_Cristaux',[('Dormant',4.4),('Awake',4.0),('Activate',3.0)],anim)

if __name__=='__main__':
 for fn in sys.argv[1:] or ['bat','salamander','beetle','dragon','gate']:globals()[fn]()
