"""VELUMI lot 06 — Les abysses de nacre. Original game-ready rigs."""
import sys, importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
spec=importlib.util.spec_from_file_location('velumi_lot02',Path(__file__).resolve().parent.parent/'lot02'/'create.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
from meshkit import *
M=base.M;start=base.start;orb=base.orb;joint=base.joint;limb=base.limb;gem=base.gem;eye=base.eye;ruff=base.ruff;render_anim=base.render_anim
M.update({'pearl':('Nacre polie',.28,.19,'scale',None),'glow':('Lueur abyssale',.27,.1,None,[.16,.65,.78]),'gold':('Or marin ancien',.31,.48,'stone',None),'coral':('Corail poreux',.77,0,'stone',None),'soft':('Peau marine satinée',.49,.02,'scale',None)})
def fin(p,q,width,bend,a,b,c1,c2,axis=(0,1,0),n=18,m=15):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*V(axis).dot(d)/d.dot(d));no=norm(np.cross(ax,d))
 def fn(u,t):
  w=sin(pi*t)**.65;v=u*tau;pos=p+d*t+bend*sin(pi*t)+ax*cos(v)*w*width+no*sin(v)*w*width*.16
  return pos,mix(c1,c2,.8*t+.12*cos(v)),(u,t),W(a,b,S(.3,.75,t))
 gs['wing'].grid(n,m,fn,False,True)
 for j in range(3):
  v=(j-1)*.52;pts=[p+d*t+bend*sin(pi*t)+ax*v*sin(pi*t)**.65*width+no*sin(pi*t)**.65*width*.165 for t in [.04,.21,.45,.72,.95]]
  tube(pts,[.002,.013*width,.02*width,.012*width,.001],mix(c1,c2,.4),lambda t:W(a,b,S(.3,.75,t)),'trim',7,12)
def disk(p,r,normal,mat,c,b,n=22,m=8):
 p=V(p);normal=norm(V(normal));ax=norm(np.cross(normal,V([0,1,0]) if abs(normal[1])<.9 else V([1,0,0])));ay=np.cross(normal,ax)
 def f(u,t):
  a=u*tau;rr=r*(.48+.52*t);h=r*.14*sin(pi*t)
  return p+rr*(ax*cos(a)+ay*sin(a))+normal*h,mix(c,'fff2c9',.18+.25*sin(t*pi)),(u,t),b
 gs[mat].grid(n,m,f,False,True)
 orb(p-normal*.012,(r*.45,r*.45,r*.45),'663d6a',b,'ink',8,5)
def manta():
 start();joint('Body',(0,0,.92),'Root');joint('Head',(0,-.55,1.0),'Body');joint('Tail',(0,.52,.88),'Body');joint('TailTip',(0,1.18,.88),'Tail')
 def skin(t,a,p):return mix('225e78','8ac3c2',.10+.56*t+.09*sin(a*7)**2)
 orb((0,.03,.91),(.58,.88,.18),skin,'Body','soft',48,28)
 orb((0,-.13,.825),(.44,.67,.15),'e2e8e4','Body','pearl',42,24)
 orb((0,-.52,.98),(.47,.37,.18),skin,'Head','soft',42,24)
 for s,side in [(-1,'L'),(1,'R')]:
  a=joint('Wing_'+side,(s*.37,-.02,.93),'Body');b=joint('WingMid_'+side,(s*1.03,.12,.91),a);c=joint('WingTip_'+side,(s*1.65,.18,1.12),b)
  def f(u,t):
   x=s*(.27+1.85*t);front=-.64+.65*t-.18*sin(pi*t);back=.72-.27*t+.12*sin(pi*t);th=tau*u
   y=(front+back)*.5+(back-front)*.5*cos(th)*max(.002,(1-t)**.60);z=.94+.30*t*t+.115*(1-t)*sin(th)
   w=W(a,b,S(.1,.55,t)) if t<.58 else W(b,c,S(.58,.98,t))
   color=pal([(0,'24637e'),(.48,'517f9c'),(1,'9dd9d7')],t) if sin(th)>=0 else mix('c0e0df','f2eddb',1-t)
   return V([x,y,z]),color,(u,t),w
  gs['soft'].grid(40,38,f,s<0,True)
  for j in range(12):
   t=.14+j*.062;x=s*(.27+1.85*t);z=.94+.30*t*t+.11*(1-t);y=.08-.24*(1-t)
   bb=a if t<.3 else b if t<.73 else c
   orb((x,y,z),(.032,.050,.016),'96e3e1',bb,'glow',12,9)
  eye((s*.277,-.777,1.02),(.119,.071,.104),'Head','e3fff8')
  orb((s*.40,-.64,.96),(.085,.12,.055),'e7a6a7','Head','pearl',18,12)
  horn=joint('Horn_'+side,(s*.33,-.74,.96),'Head')
  tube([(s*.34,-.67,.96),(s*.39,-.92,.93),(s*.49,-1.05,1.04),(s*.52,-1.09,1.13)],[.085,.067,.042,.005],'8bc7c3',horn,'soft',20,18)
  for j in range(4):line([(s*(.12+j*.077),.07,.744),(s*(.13+j*.077),.19,.75),(s*(.17+j*.077),.22,.767)],.009,'627b82','Body','ink',8,8)
 tube([(0,.49,.89),(0,.88,.85),(0,1.18,.9),(0,1.75,1.01),(0,2.1,1.07)],[.084,.060,.036,.022,.001],'4a8197',lambda t:W('Tail','TailTip',S(.3,.65,t)),'soft',18,28)
 fin((0,1.26,.89),(0,1.74,1.18),.13,(0,.02,.08),'TailTip','TailTip','477e96','b6dfcf',(1,0,0),14,11)
 gem((0,-.53,1.17),(.055,.058,.075),'8ef1db','Head','glow')
 line([(-.106,-.814,.912),(0,-.86,.89),(.106,-.814,.912)],.009,'5a717a','Head','ink',8,12)
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Body',.05*sin(u),.05*cos(u),.04*sin(u));r('Head',.065*sin(u));r('Tail',.12*sin(u),0,.19*sin(u));r('TailTip',.13*sin(u-.5),0,.22*sin(u-.5));l('Root',0,0,.10*sin(u))
  for s,a in [(-1,'L'),(1,'R')]:
   amp=.48 if k=='Swim' else .2 if k=='Glide' else .34
   r('Wing_'+a,0,s*amp*sin(u),0);r('WingMid_'+a,0,s*amp*.67*sin(u-.65),0);r('WingTip_'+a,0,s*amp*.55*sin(u-1.1),0);r('Horn_'+a,.12*sin(u+s))
  if k=='Dive':r('Root',-.45*h);l('Root',0,0,-.46*h)
  if k=='Turn':r('Root',0,0,.70*sin(u))
 render_anim('VEL_F013_Nacraya',[('Idle_Float',4),('Swim',1.8),('Glide',3.2),('Dive',2.5),('Turn',2.2)],anim)
def seahorse():
 start();joint('Body',(0,0,.78),'Root');joint('Neck',(0,-.025,1.17),'Body');joint('Head',(0,-.19,1.49),'Neck')
 T=[(0,.17,.60),(0,.23,.35),(0,.36,.15),(0,.23,-.025),(0,.04,.05),(0,.015,.21),(0,.14,.27)]
 for i in range(5):joint('Tail'+str(i),T[i+1],'Body' if i==0 else 'Tail'+str(i-1))
 def skin(t,a,p):return mix('c57067','f0b179',.22+.42*sin(a*2)**2+.16*t)
 tube([(0,.19,.61),(0,.06,.75),(0,-.04,.98),(0,.001,1.17),(0,-.13,1.36)],[.14,.28,.25,.135,.11],skin,lambda t:W('Body','Neck',S(.45,.82,t)),'soft',32,30)
 orb((0,-.10,.88),(.195,.21,.34),'f0d7a2','Body','pearl',36,24)
 for j in range(7):
  z=.66+.07*j;y=-.28+.07*((z-.94)/.3)**2
  tube([(-.155,y+.045,z),(0,y-.023,z-.012),(.155,y+.045,z)],[.014,.018,.014],'e1b87c','Body','gold',10,13)
 def tw(t):
  pos=t*5;idx=min(4,int(pos));return W('Body' if idx==0 else 'Tail'+str(idx-1),'Tail'+str(idx),pos-idx)
 tube(T,[.14,.116,.093,.074,.058,.042,.005],skin,tw,'soft',23,46)
 orb((0,-.18,1.43),(.255,.255,.24),skin,'Head','soft',42,26)
 tube([(0,-.31,1.39),(0,-.48,1.39),(0,-.62,1.42)],[.11,.074,.085],'eac09a','Head','pearl',24,18)
 orb((0,-.646,1.42),(.061,.026,.041),'8c5553','Head','ink',22,14)
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.16,-.343,1.51),(.104,.061,.118),'Head','fff8d9')
  orb((s*.22,-.30,1.36),(.056,.04,.039),'dc8f8e','Head','soft',18,12)
  a=joint('Fin_'+side,(s*.18,.04,1.13),'Neck')
  fin((s*.17,.055,1.16),(s*.45,.29,1.30),.15,(s*.03,.02,.015),a,a,'af6377','efc9ab',(0,0,1),20,20)
  for j in range(4):ruff((s*.16,.05,1.43-j*.075),(s*(.27+.02*sin(j)),.16,1.5-j*.075),.049,'Head','db9476','eed5aa','pearl')
 for j in range(6):
  z=1.48+j*.055;ruff((0,.01-j*.016,z),(0,.13-j*.018,z+.13),.074*(1-j*.07),'Head','b36579','e0b0a7','pearl')
 a=joint('Dorsal',(0,.23,.92),'Body')
 fin((0,.21,.70),(0,.44,1.18),.18,(0,.13,.0),a,a,'aa777d','e9c9ae',(0,1,0),20,20)
 gem((0,-.32,1.20),(.069,.04,.094),'c1ffdd','Neck','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Root',0,0,.10*sin(u));r('Body',.04*sin(u),.08*sin(u));r('Neck',.09*sin(u));r('Head',.12*sin(u),.04*cos(u),.08*sin(u))
  for i in range(5):r('Tail'+str(i),.13*sin(u-i*.4),.15*sin(u-i*.65),.08*cos(u-i*.5))
  for s,a in [(-1,'L'),(1,'R')]:r('Fin_'+a,0,s*(.42 if k=='Swim' else .15)*sin(3*u),s*.10*sin(u))
  r('Dorsal',0,.23*sin(4*u))
  if k=='Curious':r('Head',-.25*h,0,.3*sin(u))
  if k=='Dash':l('Root',0,-.38*h,.13*h);r('Body',-.28*h)
  if k=='Hide':r('Neck',.28*h);r('Tail0',-.35*h)
 render_anim('VEL_F014_Coralin',[('Idle_Float',3.6),('Swim',1.6),('Curious',2.4),('Dash',1.2),('Hide',2.5)],anim)
def lanternfish():
 start();joint('Body',(0,-.07,.55),'Root');joint('Head',(0,-.41,.63),'Body');joint('Jaw',(0,-.46,.40),'Head');joint('Tail',(0,.36,.56),'Body');joint('TailTip',(0,.71,.56),'Tail');joint('Lure',(0,-.26,.88),'Head');joint('Lantern',(0,-.67,1.16),'Lure')
 def skin(t,a,p):return mix('29365e','7488b1',.16+.62*t+.09*sin(a*5))
 orb((0,.08,.56),(.40,.58,.35),skin,'Body','soft',46,28)
 orb((0,-.37,.64),(.415,.36,.39),skin,'Head','soft',46,27)
 orb((0,-.40,.38),(.32,.33,.13),'c6b7c7','Jaw','pearl',40,24)
 orb((0,-.63,.43),(.28,.11,.08),'423041','Head','ink',28,18)
 for j in range(7):
  x=(j-3)*.07;ruff((x,-.705,.46),(x,-.726,.398),.028,'Head','c9c5c5','fff3ce','pearl')
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.236,-.615,.73),(.138,.083,.15),'Head','def9ff')
  orb((s*.30,-.60,.55),(.072,.04,.054),'b0a6bc','Head','soft',22,15)
  a=joint('Fin_'+side,(s*.31,-.02,.59),'Body')
  fin((s*.32,.005,.60),(s*.65,.36,.47),.20,(s*.06,0,-.035),a,a,'596b99','9fd4cf',(0,0,1),22,20)
  for j in range(7):
   p=(s*(.36-.018*j),-.12+j*.08,.55-.02*sin(j))
   orb(p,(.026,.03,.037),'82e1ed','Body','glow',13,9)
   disk(p,.043,(s,0,0),'pearl','8098b1','Body',14,5)
 tube([(0,.35,.55),(0,.65,.56),(0,.83,.57)],[.20,.105,.065],skin,lambda t:W('Tail','TailTip',t),'soft',21,20)
 fin((0,.73,.56),(0,1.16,.87),.21,(0,.10,.03),'TailTip','TailTip','4d6590','9dd9d1',(0,0,1),22,22)
 fin((0,.73,.56),(0,1.14,.25),.19,(0,.10,-.03),'TailTip','TailTip','526691','98d5d0',(0,0,1),22,22)
 for j in range(5):ruff((0,-.09+j*.12,.88-.028*j),(0,-.01+j*.13,1.04-.033*j),.063,'Body','586c9a','aab7bf','pearl')
 limb([(0,-.25,.91),(0,-.30,1.2),(0,-.54,1.31),(0,-.67,1.16)],[.052,.044,.035,.026],'7583ab','Lure','Lantern','soft',18,24)
 orb((0,-.67,1.15),(.105,.10,.115),'b9ffff','Lantern','glow',32,20)
 for j in range(5):
  ang=j*tau/5;p=(.055*cos(ang),-.67+.055*sin(ang),1.25);q=(.12*cos(ang),-.67+.12*sin(ang),1.11)
  ruff(p,q,.032,'Lantern','7289aa','b9d1d1','pearl')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Root',0,0,.07*sin(u));r('Body',.05*cos(u),0,.05*sin(u));r('Head',.04*sin(u));r('Jaw',.045*sin(u));r('Tail',0,0,.27*sin(u));r('TailTip',0,0,.40*sin(u-.65));r('Lure',.14*sin(u),.12*sin(u));r('Lantern',.13*sin(u-.6));sc('Lantern',1+.09*h,1+.09*h,1+.09*h)
  for s,a in [(-1,'L'),(1,'R')]:r('Fin_'+a,0,s*.23*sin(2*u),s*.13*cos(u))
  if k=='Dash':l('Root',0,-.40*h,.09*h);r('Tail',0,0,.49*sin(3*u))
  if k=='Lure_Pulse':sc('Lantern',1+.36*h,1+.36*h,1+.36*h);r('Lure',.19*sin(u))
  if k=='Nibble':r('Jaw',.30*h)
 render_anim('VEL_F015_Lanterelle',[('Idle_Float',3.8),('Swim',1.5),('Dash',1.25),('Lure_Pulse',2.7),('Nibble',1.6)],anim)
def octopus():
 start();joint('Mantle',(0,.10,1.66),'Root');joint('Head',(0,-.17,2.13),'Mantle');joint('Brow',(0,-.61,2.37),'Head');joint('Jaw',(0,-.58,1.83),'Head')
 def skin(t,a,p):return mix('44365e','9a7199',.22+.43*t+.12*sin(5*a+2*t)**2)
 orb((0,.20,2.18),(.82,.73,1.04),skin,'Mantle','soft',54,32)
 orb((0,-.45,2.03),(.79,.48,.68),skin,'Head','soft',48,28)
 orb((0,-.38,1.58),(.61,.5,.36),'594265','Mantle','pearl',42,24)
 # crown of shell plates, ridge, opal central jewel
 for j in range(7):
  a=(j-3)*.33;p=V([.65*sin(a),-.38+.15*abs(sin(a)),2.55+.18*cos(a)]);q=p+V([.40*sin(a),.18,.48+.17*cos(a)])
  ruff(p,q,.17,'Head','8c708d','e5c4a4','pearl')
  gem(p+V([0,-.15,.10]),(.065,.045,.115),'b7f4e3','Head','glow')
 tube([(-.64,-.39,2.51),(-.39,-.67,2.61),(0,-.76,2.68),(.39,-.67,2.61),(.64,-.39,2.51)],[.065,.08,.096,.08,.065],'b79577','Head','gold',20,24)
 gem((0,-.86,2.70),(.17,.11,.24),'a3f6e5','Head','glow')
 for s,side in [(-1,'L'),(1,'R')]:
  eye((s*.34,-.81,2.16),(.222,.137,.226),'Head','e4ddff')
  tube([(s*.10,-.92,2.40),(s*.31,-.97,2.45),(s*.59,-.76,2.53)],[.052,.131,.037],'6e526e','Brow','soft',22,18)
  for j in range(5):
   z=1.88+j*.13;x=s*(.64+.05*sin(j))
   ruff((x,-.58,z),(x+s*.30,-.18,z+.19),.116,'Head','755877','bc90a1','pearl')
   orb((x,-.69+.02*j,z),(.041,.045,.048),'83f6ed','Head','glow',12,9)
 orb((0,-.76,1.82),(.31,.17,.13),'30263b','Head','ink',32,20)
 orb((0,-.85,1.73),(.25,.11,.105),'7e647c','Jaw','soft',28,18)
 for j in range(5):
  x=(j-2)*.09;ruff((x,-.907,1.86),(x,-.927,1.77),.036,'Head','ceb89f','fff0c7','pearl')
 # eight distinct curved tentacles: five deforming joints per arm; suction cups on raised surface
 for i in range(8):
  a=tau*i/8+pi/8;d=V([cos(a),sin(a),0]);v=V([-sin(a),cos(a),0])
  P=[d*.47+V([0,.09,1.51]),d*.80+V([0,.09,.94]),d*1.25+v*.12+V([0,.08,.42]),d*1.86+v*.29+V([0,.08,.31]),d*2.35+v*.53+V([0,.08,.53]),d*2.45+v*.83+V([0,.08,1.02])]
  if i in [5,6]:P[-1]+=V([0,-.02,.37])
  names=[]
  for j in range(5):names.append(joint(f'Arm{i+1}_{j+1}',P[j],'Mantle' if j==0 else names[-1]))
  def weight(t):
   x=t*5;i0=min(4,int(x));return W(names[i0],names[min(4,i0+1)],x-i0)
  tube(P,[.32,.30,.245,.18,.10,.003],skin,weight,'soft',27,48,axis=v,repeat=2)
  curve=CubicSpline(np.linspace(0,1,len(P)),V(P),axis=0)
  for j in range(9):
   t=.13+j*.083;p=curve(t);tan=norm(curve(t,1));up=norm(V([0,0,1])-tan*tan[2]);radius=.31*(1-t)**.70
   for s in [-1,1]:
    q=p+up*radius*.84+v*s*radius*.48
    b=names[min(4,int(t*5+.35))]
    disk(q,radius*.35,up,'pearl','bd8b95',b,12,4)
   if j%2==0:
    q=p+v*radius*.82;orb(q,(radius*.17,radius*.18,radius*.16),'77e1dd',b,'glow',12,8)
 # shell embellishments around back
 for j in range(12):
  a=tau*j/12;p=(.67*cos(a),.20+.59*sin(a),2.52)
  ruff(p,(.88*cos(a),.20+.76*sin(a),2.86),.105,'Mantle','75628a','bea6a4','pearl')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;l('Root',0,0,.08*sin(u));r('Mantle',.035*sin(u),.04*cos(u));r('Head',.06*sin(u));r('Brow',.08*sin(u));r('Jaw',.045*sin(u))
  for i in range(8):
   a=tau*i/8+pi/8
   for j in range(5):
    phase=u-i*.42-j*.55;mag=.12+.03*j
    if k=='Patrol_Swim':mag=.27+.035*j
    if k=='Maelstrom':mag=.36+.045*j;phase=2*u-i*.78-j*.48
    x=mag*sin(phase)*sin(a);y=-mag*sin(phase)*cos(a);z=.12*mag*sin(phase)
    if k=='Tentacle_Slam' and i in [4,5,6,7]:x+=.38*h*sin(a);y-=.38*h*cos(a)
    if k=='Ink_Burst':x-=.24*h*sin(a);y+=.24*h*cos(a)
    if k=='Stagger':x+=.19*h*sin(a);y-=.19*h*cos(a)
    r(f'Arm{i+1}_{j+1}',x,y,z)
  if k=='Tentacle_Slam':r('Head',.20*h);l('Root',0,0,.15*h)
  if k=='Ink_Burst':r('Jaw',.42*h);sc('Mantle',1+.09*h,1+.09*h,1+.09*h)
  if k=='Maelstrom':r('Root',0,0,.5*sin(u));l('Root',0,0,.32*h)
  if k=='Patrol_Swim':l('Root',0,0,.24*sin(u))
  if k=='Roar':r('Jaw',.35*h);r('Brow',-.14*h)
  if k=='Stagger':r('Root',.17*sin(u))
 render_anim('VEL_B006_Abysmare',[('Idle_Guard',4.4),('Patrol_Swim',2.5),('Tentacle_Slam',2.2),('Ink_Burst',2.6),('Maelstrom',3.3),('Roar',2.4),('Stagger',1.45)],anim)
def portal():
 start();joint('Ring',(0,0,1.9),'Root');joint('Heart',(0,-.14,1.92),'Root')
 def rock(t,a,p):return mix('324d57','879699',.18+.48*t+.16*sin(a*8+t*4)**2)
 # layered eroded stone plinth with carved rim; central open arch
 orb((0,0,.20),(1.83,.77,.24),rock,'Root','rock',44,22);orb((0,0,.34),(1.62,.65,.16),'547177','Root','rock',38,20)
 for j in range(7):
  x=(j-3)*.41;orb((x,-.52,.23),(.22,.26,.12),'738588','Root','rock',22,12)
 for s in [-1,1]:
  P=[(s*1.32,0,.38),(s*1.43,0,.90),(s*1.23,0,1.82),(s*.85,0,2.60),(s*.40,0,3.04),(0,0,3.14)]
  tube(P,[(.25,.25),(.28,.26),(.30,.23),(.27,.22),(.25,.21),(.23,.22)],rock,'Root','rock',30,37,axis=(0,1,0),repeat=3)
  # inlaid gold seam along arch
  tube([V(p)+V([0,-.25,0]) for p in P],[.045,.043,.039,.037,.036,.034],'9c8b68','Root','gold',13,27)
  for j in range(6):
   z=.52+j*.31;x=s*(1.38-.12*max(0,j-2)**1.35)
   orb((x,-.20,z),(.29,.16,.15),mix('536f79','9aa6a1',.08*j),'Root','rock',22,16)
   gem((x,-.38,z),(.067,.043,.107),'89ddc8','Root','glow')
  # coral branches with sculpted ridges, varied color
  for i in range(8):
   angle=i*2.399;p=V([s*(1.25+.28*cos(angle)),.29*sin(angle),.30+.055*(i%3)]);d=V([s*(.14+.15*cos(angle)),.13*sin(angle),.45+.13*(i%4)])
   q=p+d;colr=['a66e88','c98f93','947b9a','bd887c'][i%4];tube([p,p+.40*d,q],[.087,.064,.012],colr,'Root','coral',15,18)
   for j in range(2):
    b=p+d*(.42+.22*j);e=b+V([s*(.17+.05*j),.10*(-1)**j,.21+.045*j])
    tube([b,b*.45+e*.55,e],[.052,.036,.006],colr,'Root','coral',10,10)
   for j in range(3):gem(q+V([.045*cos(j*2.1),.05*sin(j*2.1),.025*j]),(.038,.037,.059),'c3dcd1','Root','pearl')
  for i in range(4):
   x=s*(1.49+.15*i);b=joint('Kelp_'+str(s)+'_'+str(i),(x,.05,.38),'Root');p=V([x,.05,.38]);q=p+V([s*.14,.12,.65+.16*(i%3)])
   leaf(p,q,.10,(s*.10,.17,.02),(1,0,0),'346d6e','8db7a1',b,True,'fabric',21)
 # six orbiting pearlescent seals in the open arch and central key
 for i in range(6):
  a=tau*i/6;p=(.76*cos(a),-.05,1.89+.76*sin(a));b=joint('Seal'+str(i),p,'Ring')
  gem(p,(.13,.09,.22),'99eee1',b,'glow')
  tube([(p[0]+.16*cos(j*tau/16),p[1]-.02,p[2]+.16*sin(j*tau/16)) for j in range(17)],[.023]*17,'bdab79',b,'gold',11,30,axis=(0,1,0))
 gem((0,-.15,1.9),(.25,.17,.40),'8df2e6','Heart','glow')
 for j in range(3):
  a=j*tau/3;gem((.17*cos(a),-.13,1.9+.20*sin(a)),(.085,.075,.29),'c2d7cd','Heart','pearl')
 # shell keystone
 orb((0,-.10,3.12),(.39,.25,.31),'728d91','Root','rock',32,20)
 for j in range(7):
  a=(j-3)*.27;ruff((.12*sin(a),-.31,3.03),(.36*sin(a),-.23,3.48-.12*abs(sin(a))),.075,'Root','ac8e82','e2c6af','pearl')
 gem((0,-.36,3.15),(.12,.074,.18),'94ffec','Root','glow')
 def anim(k,t,r,l,sc):
  u=t*tau;h=sin(pi*t)**2;r('Ring',0,.23*sin(u) if k!='Activate' else .7*sin(u));r('Heart',0,.15*sin(u),.15*sin(u));l('Heart',0,0,.07*sin(u));sc('Heart',1+.10*h,1+.10*h,1+.10*h)
  for i in range(6):r('Seal'+str(i),0,.38*sin(u+i*.6),.15*cos(u));sc('Seal'+str(i),1+.12*h,1+.12*h,1+.12*h)
  for s in [-1,1]:
   for i in range(4):r('Kelp_'+str(s)+'_'+str(i),.13*sin(u+i*.4),s*.17*sin(u+i*.6))
  if k=='Activate':sc('Heart',1+.32*h,1+.32*h,1+.32*h);l('Heart',0,-.15*h,.14*h)
  if k=='Current':r('Ring',0,.08*sin(u));r('Heart',0,.10*sin(u))
 render_anim('VEL_E004_Portail_des_Nacres',[('Idle_Glow',4.2),('Activate',3.4),('Current',3.1)],anim)
if __name__=='__main__':
 for fn in sys.argv[1:] or ['manta','seahorse','lanternfish','octopus','portal']:globals()[fn]()
