"""Velumi · Éclat de sève | original textured, skinned model | Sync 30 Numérique"""
import os,json,struct,itertools,math
from pathlib import Path
from math import *
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline, PchipInterpolator
from functools import lru_cache
os.chdir(Path(__file__).parent)
def V(x):return np.array(x,float)
def norm(x):return x/max(1e-10,np.linalg.norm(x))
def xyz(p):return V(p)[...,[0,2,1]]*V([1,1,-1])
def sat(t):return min(1.,max(0.,t))
def S(a,b,x):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
@lru_cache(None)
def C(h):
 c=V([int(h[i:i+2],16)/255 for i in [0,2,4]])
 return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def col(c):return C(c) if isinstance(c,str) else c
def mix(a,b,t):return col(a)*(1-sat(t))+col(b)*sat(t)
def pal(stops,t):
 for (a,x),(b,y) in zip(stops,stops[1:]):
  if t<=b:return mix(x,y,S(a,b,t))
 return col(stops[-1][1])
def W(a,b,t):
 t=sat(t);return {a:1-t,b:t}
bones={}
def bone(k,h,p=None):bones[k]=(V(h),p);return k
bone('Root',[0,0,0]);bone('Hips',[0,.29,.45],'Root');bone('Spine',[0,.1,.52],'Hips');bone('Chest',[0,-.22,.55],'Spine')
zc=.965;yc=-.52
bone('Head',[0,-.399,.785],'Chest')
for sign,side in [(-1,'L'),(1,'R')]:
 bone('Ear_'+side,[sign*.237,-.469,1.176],'Head')
 bone('Eye_'+side,[sign*.192,-.84,zc+.027],'Head')
 for k,y in [('Front',-.308),('Hind',.326)]:
  bone(k+'_'+side,[sign*.166,y,.486],'Chest' if k=='Front' else 'Hips')
  bone(k+'Shin_'+side,[sign*.168,y+(.032 if k=='Front' else -.043),.265],k+'_'+side)
  bone(k+'Paw_'+side,[sign*.17,y-.015,.111],k+'Shin_'+side)
bone('Bell',[0,-.653,.622],'Chest')
bone('Kerchief',[-.072,-.145,.813],'Chest')
tail_pts=[[0,.435,.514],[.005,.68,.513],[.035,.887,.635],[.083,1.032,.85],[.147,1.06,1.084],[.204,.965,1.255],[.24,.829,1.33],[.245,.72,1.419]]
for i,k in enumerate(['A','B','C','D','E']):bone('Tail_'+k,tail_pts[[0,1,2,4,5][i]],'Hips' if not i else 'Tail_'+'ABCDE'[i-1])
bone('Seed',tail_pts[6],'Tail_E')
class Group:
 def __init__(self):self.p=[];self.c=[];self.uv=[];self.w=[];self.faces=[];self.seams=[]
 def pt(self,p,c,uv,w):
  self.p.append(np.array(p));self.c.append(col(c));self.uv.append(uv);self.w.append({w:1} if isinstance(w,str) else w);return len(self.p)-1
 def tri(self,a,b,c):self.faces.append((a,b,c))
 def quad(self,a,b,c,d,rev=False):
  if rev:a,b,c,d=d,c,b,a
  self.tri(a,b,c);self.tri(a,c,d)
 def grid(self,n,m,fn,rev=False,loop=False):
  start=len(self.p)
  for j in range(m+1):
   for i in range(n+1):
    p,c,uv,w=fn(i/n,j/m); self.pt(p,c,uv,w)
    if i and j:
     a=start+(j-1)*(n+1)+i-1
     self.quad(a,a+1,a+n+2,a+n+1,rev)
   if loop:self.seams.append((len(self.p)-1-n,len(self.p)-1))
gs=defaultdict(Group)
def tube(P,R,c,w='Head',mat='fur',n=10,m=7,axis=(1,0,0),twist=0,repeat=1):
 if n<=12:n=max(5,n-2);m=max(4,round(.78*m))
 pts=V(P); radii=np.array([[r,r] if np.isscalar(r) else r for r in R]);T=np.linspace(0,1,len(pts))
 path=CubicSpline(T,pts,bc_type='natural'); widths=PchipInterpolator(T,radii)
 U=np.linspace(0,1,m+1);q=path(U); tang=path(U,1);rad=widths(U)
 ax=V(axis);axes=[]
 for j in range(m+1):
  z=norm(tang[j]);ax=ax-z*ax.dot(z)
  if np.linalg.norm(ax)<.0001:ax=np.cross(z,V((0,0,1)) if abs(z[2])<.9 else V((0,1,0)))
  ax=norm(ax);ay=np.cross(z,ax);axes.append((ax,ay))
 def fn(u,t):
  a=u*tau+twist*t;j=round(m*t);vx,vy=axes[j]
  p=q[j]+rad[j,0]*cos(a)*vx+rad[j,1]*sin(a)*vy
  return p,c(t,a,p) if callable(c) else c,(u*repeat,1-t*repeat),w(t) if callable(w) else w
 gs[mat].grid(n,m,fn,False,True)
def pearl(center,r,c,w='Head',mat='ink',n=12,m=7,fun=None):
 def f(u,t):
  a=u*tau;b=pi*(t-.5);v=V([cos(a)*cos(b),sin(a)*cos(b),sin(b)])
  if fun is not None:v=fun(v)
  p=V(center)+V(r)*v
  return p,c(t,a,p) if callable(c) else c,(u,t),w
 gs[mat].grid(max(6,round(n*.84)),max(4,round(m*.85)),f,False,True)
def line(pts,r,c,w='Head',mat='ink',n=6,m=10):
 tube(pts,[.0001]+[r]*(len(pts)-2)+[.0001],c,w,mat,n,m)
def leaf(p,q,wid,bend,axis,c1,c2,bone,vein=True,mat='fabric',m=9):
 p,q,bend=map(V,[p,q,bend]);d=q-p;ax=norm(V(axis)-d*np.dot(axis,d)/d.dot(d));nor=norm(np.cross(ax,d))
 def pos(u,t):
  a=sin(pi*t)**.82*(1.15-.35*t);return p+d*t+sin(pi*t)*bend+wid*a*(ax*u+nor*(.29*(1-abs(u))-.23*u*u))
 def fn(u,t):
  v=2*u-1;cc=mix(c1,c2,.8*t+.16*abs(v));return pos(v,t),cc*(1.15 if u==.5 else .93),(u,1-t),bone
 gs[mat].grid(4,m,fn)
 if vein:
  line([pos(0,t)+nor*.0008 for t in [.015,.20,.53,.80,.97]],wid*.047,mix(c2,'ffce72',.43),bone,'trim',5,8)
# Sculpted head and markings
def front(x,h):
 s=h/.37;rad=max(.00001,1-s*s-(x/(.45-.032*s))**2)**.5
 return yc-.368*rad-.088*exp(-(x/.144)**2-((h+.089)/.090)**2)-.024*exp(-((abs(x)-.242)/.158)**2-((h+.077)/.091)**2)+.026*exp(-((abs(x)-.193)/.115)**2-((h-.022)/.117)**2)
def facepos(x,h,d=0):return V([x,front(x,h)-d,zc+h])
def skull(u,t):
 phi=(t-.5)*pi;a=(u-.5)*tau;s=sin(phi);x=(.45-.032*s)*sin(a)*cos(phi);z=s*.37
 y=yc-.368*cos(a)*cos(phi);y+=S(0,.35,cos(a))*(front(x,z)-(yc-.368*abs(cos(a))*cos(phi)))
 return (x,y,zc+z),'ffffff',(u,t),'Head'
gs['face'].grid(84,42,skull,False,True)
for s,side in [(-1,'L'),(1,'R')]:
 eye='Eye_'+side
 def ep(a,r,d=0,iris=False):
  x=.192+.106*r*cos(a);h=.022+.106*r*sin(a)+.008*r*cos(a)
  return facepos(s*x,h,.004+.056*(1-r*r)+d)
 def layer(m,ra,rb,color,steps=4,iris=False,extra=0):
  def fn(u,t):
   a=tau*u;r=ra+(rb-ra)*t;p=ep(a,r,extra)
   uv=(.5+.5*t*cos(a),.5+.5*t*sin(a)) if iris else (u,t)
   return p,color,(uv),eye
  gs[m].grid(30,steps,fn,s==1,True)
 layer('ink',.80,1.06,'291722',4)
 layer('iris',0,.875,'ffffff',7,True,.001)
 # The pupil retracts behind the curved eyelid during each blink.
 line([facepos(s*(.192+q*.087),.038-.035*q*q+.006*q,.0034) for q in np.linspace(-1,1,7)],.0072,'441622','Head','ink',6,10)
 # raised tapered upper eyelid, winged outer corner
 line([ep(a,1,.003) for a in [3.02,2.52,1.97,1.44,.95,.53,.14]]+[facepos(s*.326,.058,.004)],.011,'311624',eye,'ink',8,20)
 for xx,zz,r in [(-.030,.051,.021),(.018,.069,.0078),(.039,-.049,.006)]:
  x=s*.192+xx;h=.022+zz;d=.005+.056*(1-(xx/.106)**2-((zz-xx*s*.077)/.106)**2)
  pearl(facepos(x,h,d+.002),(r,r*.53,r),'faffff',eye,'spark',12,7)
 for j,(xx,hh) in enumerate([(.078,-.093),(.106,-.086),(.098,-.109)]):
  pearl(facepos(s*xx,hh,.001),(.004,.003,.004),'ad6940','Head','fur',6,4)
 line([facepos(s*x,h,.0035) for x,h in [(0,-.116),(.021,-.131),(.048,-.135),(.071,-.125),(.085,-.110)]],.0042,'693325','Head','ink',7,13)
 # swept cheek ruffs. Tips also visible in silhouette from behind.
 for j,(z,x,y,dl,dz) in enumerate([(.002,.338,-.643,.166,.024),(-.052,.317,-.65,.185,-.018),(-.115,.301,-.618,.166,-.05),(-.166,.239,-.625,.147,-.058)]):
  p=V([s*x,y,zc+z])
  tube([p,p+V([s*dl*.45,.036,-.006]),p+V([s*dl*.81,.095,dz-.006]),p+V([s*dl,.143,dz+.029])],[(.067,.079),(.063,.074),(.029,.033),.0003],lambda t,a,p:mix('d66025' if j==0 else 'f2be79','ffefd0' if j else 'ffb353',t),'Head','fur',11,8,(0,0,1))
pearl(facepos(0,-.077,.010),(.053,.027,.032),lambda t,a,p:mix('1e101a','542931',t),'Head','ink',24,12,lambda v:v*V([.96+.36*v[2],1,1]))
line([facepos(0,h,.003) for h in [-.092,-.102,-.115,-.121]],.0033,'5f2d2b')
# swept forelock
for i,(x,y,z,dx,dz,b) in enumerate([(-.105,-.578,1.295,-.062,.07,.07),(-.038,-.625,1.293,.085,.133,.085),(.060,-.610,1.29,.135,.085,.07),(.13,-.559,1.281,.127,.045,.043)]):
 tube([(x,y,z-.043),(x+dx*.16,y+.016,z+.014),(x+dx*.56,y+.082,z+dz*.84),(x+dx,y+.146,z+dz)],[(b,.064),(b,.060),(b*.47,.029),.0002],lambda t,a,p:mix('d9581c','ffa13d',t),'Head','fur',12,9)
# Recessed petal-shaped ears. Single continuous shell, curled rim.
for s,side in [(-1,'L'),(1,'R')]:
 e='Ear_'+side
 def ear(t,u,back=False):
  p=V([s*(.225+.355*t+.013*sin(2*pi*t)),-.467+.118*t*t,1.142+.482*t+.019*sin(pi*t)])
  width=(.14*(1-t)**.72+.082*sin(pi*t))*(1-.09*t)
  p+=V([s*.847,.15,-.532])*width*u
  b=sqrt(max(0,1-u*u))
  if back:p[1]+=.76*b*width
  else:p[1]+=width*(-.70*b+.67*exp(-(u/.56)**4)*sin(pi*t)**.54)
  return p
 def ef(u,t):
  a=tau*u;x=cos(a);back=sin(a)>0;p=ear(t,x,back)
  out=pal([(0,'b73a13'),(.43,'f57928'),(.72,'ad381d'),(.93,'512234'),(1,'2b182f')],t)
  if back:
   # honey leaf markings on the backs of the ears
   taper=.072*(max(0,sin(pi*sat((t-.21)/.57)))**.6)
   co=mix(out,'ffb649',S(taper+.025,taper-.03,abs(x-.05*sin(6*t)))*S(.21,.33,t)*S(.76,.68,t)*.68)
   co=mix(co,'ffcc75',S(.155,.04,hypot(x-.35,.92*(t-.46)*2))*.7)
  else:
   co=pal([(0,'8d2940'),(.39,'d65b50'),(.72,'ffac72'),(1,'73302e')],t)
   co=mix(co,'ffe1a3',S(.43,.69,abs(x)))
   co=mix(co,out,max(S(.74,.97,abs(x)),S(.74,.93,t)))
  return p,co,(u,1-t),e
 gs['fur'].grid(24,16,ef,s<0,True)
 for j in range(3):
  st=ear(.11,.12*(j-1));st[1]-=.027;tip=ear([.40,.53,.35][j],[-.34,.10,.41][j]);tip[1]-=.053
  tube([st,st*.66+tip*.34+V([0,-.038,.017]),tip*.74+st*.26+V([0,-.018,.014]),tip],[.044,.049,.021,.0003],lambda t,a,p:mix('d77742','ffeaba',t),e,'fur',9,7)
 for j in range(2):
  p=ear(.20+j*.095,.87);q=p+V([s*(.142-.032*j),.052,.096+.063*j])
  leaf(p,q,.055-j*.012,(s*.014,-.028,.00),(s*.25,0,-.89),'0f5142','55cf88',e)
 # Tiny graduated ear cuff on one side
 if s==1:
  for t in [.67,.718]:
   a=tube([ear(t,u)-V([0,.0055,0]) for u in [-.99,-.92,-.80,-.69]]+[ear(t+.017,-.57)], [.007,.008,.007,.006,.0001],'ffcf61',e,'trim',7,8)
# Smooth union of the ribcage, shoulders, legs and toes, extracted as a single skin.
def soft(a,b,d):
 h=np.maximum(d-np.abs(a-b),0)/d
 return np.minimum(a,b)-.25*h*h*d
def bulk(x,y,z):
 def oval(a,b,c,rx,ry,rz):return (np.sqrt(((x-a)/rx)**2+((y-b)/ry)**2+((z-c)/rz)**2)-1)*min(rx,ry,rz)
 def link(a,b,r,s):
  u,v,w=a;dx,dy,dz=V(b)-V(a);t=np.clip(((x-u)*dx+(y-v)*dy+(z-w)*dz)/(dx*dx+dy*dy+dz*dz),0,1)
  return np.sqrt((x-u-dx*t)**2+(y-v-dy*t)**2+(z-w-dz*t)**2)-(r+(s-r)*t)
 body=soft(oval(0,.026,.519,.257,.584,.248),oval(0,-.303,.56,.248,.278,.27),.075)
 body=soft(body,oval(0,.286,.535,.264,.321,.26),.072)
 body=soft(body,link((0,-.30,.574),(0,-.425,.82),.211,.205),.07)
 x=abs(x)
 for hind,cy in [(False,-.308),(True,.326)]:
  knee=(.172,cy+(-.043 if hind else .032),.268);elbow=(.17,cy+(.052 if hind else .009),.187)
  leg=link((.145,cy,.48),knee,.132 if hind else .117,.077)
  if hind:leg=soft(leg,oval(.142,.355,.438,.144,.171,.194),.056)
  leg=soft(leg,link(knee,elbow,.072,.062),.033)
  leg=soft(leg,link(elbow,(.17,cy-.024,.098),.063,.078),.019)
  leg=soft(leg,oval(.170,cy-.056,.079,.098,.124,.078),.026)
  for k in (-1,0,1):
   leg=soft(leg,oval(.17+k*.054,cy-.137+.016*abs(k),.060,.047,.061,.052),.012)
  body=soft(body,leg,.073)
 return body
def net():
 ds=.0258;org=V([-.387,-.73,-.051]);dims=(31,56,45)
 x,y,z=np.ogrid[0:dims[0],0:dims[1],0:dims[2]];field=bulk(x*ds+org[0],y*ds+org[1],z*ds+org[2])
 valid=(field<0)
 Vdim=tuple(np.array(dims)-1)
 idx=np.full(Vdim,-1,int);acc=np.zeros(Vdim+(3,));num=np.zeros(Vdim)
 faces=[]
 for i in range(3):
  u=np.eye(3,dtype=int)[(i+1)%3];v=np.eye(3,dtype=int)[(i+2)%3];axis=np.eye(3,dtype=int)[i]
  p=np.argwhere(np.diff(valid,axis=i));a=field[tuple(p.T)];b=field[tuple((p+axis).T)]
  q=p+axis*(a/(a-b))[:,None];f=[]
  for t in [p,p-u,p-u-v,p-v]:
   acc[tuple(t.T)]+=q;num[tuple(t.T)]+=1;f.append(t)
  faces.append((np.stack(f,axis=1),a>0))
 occ=num>0;idx[occ]=np.arange(np.count_nonzero(occ));pos=acc[occ]/num[occ,None]*ds+org;quads=[]
 for f,reverse in faces:
  a=idx[tuple(f.transpose(2,0,1))];a[reverse]=a[reverse,::-1];quads.extend(a)
 g=gs['fur'];off=len(g.p);pos[:,2]-=pos[:,2].min()
 for x,y,z in pos:
  fore=y<0;cy=-.308 if fore else .326
  side='L' if x<0 else 'R';k='Front' if fore else 'Hind'
  wing=S(.565,.32,z)*S(.006,.123,abs(x))
  knee=S(.334,.201,z);paw=S(.170,.087,z)
  weights={k+'_'+side:wing*(1-knee),k+'Shin_'+side:wing*knee*(1-paw),k+'Paw_'+side:wing*paw}
  axle='Chest' if y<0 else 'Hips';r=S(.015,.254,abs(y))
  weights[axle]=(1-wing)*r;weights['Spine']=(1-wing)*(1-r)
  base=mix('dc5419','ff9032',S(.77,.43,z))
  base=mix(base,'af381a',.35*S(.36,.6,y)+.26*S(.57,.74,z))
  belly=S(.467,.328,z)*S(.204,.064,abs(x))
  bib=S(-.394,-.511,y)*S(.21,.089,abs(x))
  c=mix(base,'ffe6b7',max(bib,belly))
  low=S(.374,.237,z-.022*sin(x*24))*S(.05,.13,abs(x))
  c=mix(c,mix('642533','321f2b',S(.291,.112,z)),low)
  c=mix(c,'fff0cd',S(.151,.073,z+.017*cos(22*x)+.036*sin((y-cy)*11)))
  spots=0
  if z>.49:
   for j in range(4):
    a=.121+.082*j;h=.637+.056*sin(j*1.35);spots=max(spots,S(.037,.013,hypot((y-a)*.84,z-h))*.9*S(.075,.178,abs(x)))
   c=mix(c,'ffe195',spots)
  g.pt((x,y,z),c,((x+y*.3)*2.85,2.1*z-.58*y),weights)
 for f in quads:g.quad(*(f+off))
net()
# Golden-throated chest ruff
for j in range(-2,3):
 p=V([.076*j,-.512+.025*abs(j),.593]);q=V([j*.102,-.551+.022*abs(j),.326+.04*abs(j)])
 tube([p,(p+q)*.5+V([0,-.007,0]),q*.8+p*.2,q],[(.067,.046),(.072,.043),(.038,.021),.0002],lambda t,a,p:mix('f4b473','fff2d6',.4+t*.6),'Chest','fur',10,7)
# Folded collar scarf and its free trailing end
def collar(a,t):
 r=.031*sin(pi*t)+.010*sin(3*pi*t+.56*sin(3*a))
 return V([(.266+r)*sin(a),-.336-(.278+r)*cos(a),.613+.146*t-.059*cos(a)+.019*sin(2*a+.52+t*1.3)])
def cuff(u,t):
 a=u*tau;return collar(a,t),pal([(0,'063742'),(.17,'006463'),(.28,'148477'),(.47,'03454e'),(.66,'0a7372'),(.89,'1d9982'),(1,'004853')],t),(2*u,t),'Chest'
gs['fabric'].grid(36,9,cuff,False,True)
for t in [.066,.87]:
 pts=[collar(a,t)+V([.0035*sin(a),-.0035*cos(a),0]) for a in np.linspace(0,tau,49)]
 tube(pts,[.004]*len(pts),'ffc971','Chest','trim',6,60,(0,0,1))
def shawl(u,t):
 x=(u-.5)*.436*(1-.74*t**2)+.087*sin(t*3)-.124*t;y=-.201+.485*t-.091*abs(2*u-1)*t**3
 z=.803-.088*t**4+.034*sin(t*4)-.045*(2*u-1)**2+.02*cos(u*pi*4+t*3)*t
 return V([x,y,z])
def band(u,t):
 d=min(u,1-u);return shawl(u,t),mix('0c4952','25a68d',.5+.40*cos(u*3*pi+t*3)),(u,t),W('Chest','Kerchief',S(.14,.66,t))
gs['fabric'].grid(14,13,band)
for u in [.036,.964]:
 pts=[shawl(u,t)+V([0,0,.001]) for t in np.linspace(.1,1,16)]
 tube(pts,[.004]*16,'ffcc61',lambda t:W('Chest','Kerchief',S(.04,.64,t)),'trim',6,19)
# Embroidery follows the curved kerchief in the same skin weights.
for side in [-1,1]:
 for j in range(2):
  outline=[(.5+side*.30,.47),(.5+side*.145,.668),(.5,.835)] if not j else [(.5+side*.204,.48),(.5+side*.139,.544),(.5,.666)]
  pts=[shawl(u,t)+V([0,0,.0036]) for u,t in outline]
  tube(pts,[.001,.005 if j==0 else .003,.002],'ffd374',lambda t:W('Chest','Kerchief',S(.14,.66,.47+(.365 if not j else .196)*t)),'trim',5,9)
for i in [-1,1]:
 tube([(i*.056,-.607,.599),(i*.042,-.627,.571),(i*.026,-.622,.535)],[.017,.015,.013],'23534c','Chest','fabric',8,6)
pearl([0,-.606,.563],[.059,.063,.050],'076965','Chest','fabric',12,7)
# Pendant with a sunburst bezel and glowing emerald heart
for m,r,y,cc in [('trim',.076,-.645,'a84b15'),('trim',.067,-.66,'ffcf64'),('fabric',.054,-.67,'07383d')]:
 pearl([0,y+.016,.548],[r,.016,r*1.12],cc,'Bell',m,20,10)
for j in range(4):
 a=j*pi*.5;v=V([sin(a),0,cos(a)]);p=V([0,-.674,.548]);tube([p,p+.023*v,p+.053*v],[.007,.014,.0002],'ffe595','Bell','trim',7,6,(0,1,0))
pearl([0,-.684,.548],[.020,.011,.021],'79fff1','Bell','gem',10,7)
# Flame-shaped brush with a glowing seed cradled by folded leaves
P=V(tail_pts)
tail=CubicSpline(np.linspace(0,1,len(P)),P,bc_type='natural')
def wt(t):
 a=[0,.168,.321,.578,.802,1];names=['Tail_A','Tail_B','Tail_C','Tail_D','Tail_E','Seed']
 for i in range(len(a)-1):
  if t<=a[i+1]:return W(names[i],names[i+1],S(a[i],a[i+1],t))
 return 'Seed'
def tailc(t,a,p):
 u=t+.022*sin(5*a+7*t)+.014*sin(a*7-t*9)
 return pal([(0,'99301e'),(.17,'d54c19'),(.32,'f5882e'),(.44,'da511b'),(.54,'c1451a'),(.575,'ffac41'),(.62,'fff0bf'),(.745,'ffebba'),(.92,'ffe28b'),(1,'fffcd7')],u)
tube(P,[.082,.139,.189,.214,.177,.125,.061,.009],tailc,wt,'fur',27,27,(1,0,0),twist=1.27,repeat=2)
for i in range(12):
 a=tau*i/12;t=.345+.048*sin(i*3.2);p=tail(t);d=norm(tail(t,1));ax=norm(np.cross(d,[1,0,0]));ay=np.cross(d,ax);v=cos(a)*ax+sin(a)*ay
 q=[p+v*.132,p+v*.179+d*.064,p+v*.207+d*.151,p+v*.212+d*.244]
 tube(q,[.040,.038,.023,.00001],lambda r,b,p:tailc(t+.12*r,a,p),lambda r:wt(t+.13*r),'fur',7,5)
# papery calyx
O=V([.245,.725,1.435]);N=norm(V([0,-.335,.944]))
for i in range(6):
 a=tau*i/6;d=V([cos(a),.944*sin(a),.335*sin(a)])
 leaf(O-N*.131,O+d*.097+N*(.03+.048*(i%2)),.042,.024*d+.008*N,np.cross(d,N),'064f42','40ffc7','Seed')
tube([O-N*.10,O-N*.023,O+N*.054,O+N*.143,O+N*.195],[.002,.074,.085,.044,.0004],lambda t,a,p:mix('ff9923','ffef91',.22+.66*t+.13*sin(6*a)),'Seed','lantern',18,12)
# Spiral linework on gold seed.
for i in range(4):
 def point(t):
  a=tau*i/4+t*1.65;return O+N*(.295*t-.10)+V([cos(a),.944*sin(a),.335*sin(a)])*(.087*sin(pi*(t**.8))**.81)
 line([point(t) for t in np.linspace(.27,.96,8)],.0038,'ffee93','Seed','trim',5,9)
# Geometry + portable material definitions.
M={'face':('Porcelaine rousse',.76,0,'forest_face',None),'ink':('Cacao',.34,0,None,None),'iris':('Iris lagon',.27,0,'iris',None),'spark':('Reflets',.17,0,None,[.82,.91,1.]),'fur':('Duvet ambre',.79,0,'fur',None),'fabric':('Mousse et soie',.66,0,None,None),'trim':('Or des bois',.29,.53,None,None),'gem':('Coeur de rosée',.2,.12,None,[.04,.45,.32]),'lantern':('Graine solaire',.29,.04,None,[.59,.195,.015])}
doc={'asset':{'version':'2.0','generator':'Sync 30 Numérique | Velumi 2.0','copyright':'Sync 30 Numérique'},'scene':0,'scenes':[{'nodes':[0,1],'name':'Velumi'}],'nodes':[{'name':'VEL_H001_Velumi_V2','skin':0,'mesh':0}],'meshes':[{'name':'Velumi','primitives':[]}],'materials':[],'accessors':[],'bufferViews':[],'images':[],'textures':[],'animations':[]}
buf=bytearray()
def blob(data,target=None):
 while len(buf)%4:buf.append(0)
 b={'buffer':0,'byteLength':len(data),'byteOffset':len(buf)}
 if target:b['target']=target
 doc['bufferViews'].append(b);buf.extend(data);return len(doc['bufferViews'])-1
def acc(a,tp,dt='<f4',bounds=False,target=None,normed=False):
 a=np.ascontiguousarray(a,dtype=dt)
 assert np.all(np.isfinite(a))
 k={'bufferView':blob(a.tobytes(),target),'count':len(a),'componentType':{'<f4':5126,'<u2':5123,'u1':5121,'<u4':5125}[dt],'type':tp}
 if bounds:k.update(min=a.reshape(len(a),-1).min(axis=0).tolist(),max=a.reshape(len(a),-1).max(axis=0).tolist())
 if normed:k['normalized']=True
 doc['accessors'].append(k);return len(doc['accessors'])-1
images={}
for k in ['forest_face','fur','iris']:
 i=len(doc['images']);doc['images'].append(dict(name=k,bufferView=blob(Path(k+'.jpg').read_bytes()),mimeType='image/jpeg'));doc['textures'].append(dict(source=i));images[k]=i
names=list(bones); bind=[]
for name,(p,parent) in bones.items():
 offset=xyz(p-(bones[parent][0] if parent else V([0,0,0])))
 if parent:doc['nodes'][1+names.index(parent)].setdefault('children',[]).append(len(doc['nodes']))
 doc['nodes'].append(dict(name=name,translation=offset.tolist()))
 a=np.eye(4);a[:3,3]=-xyz(p);bind.append(a.T.reshape(-1))
doc['skins']=[dict(name='Velumi_Rig',joints=list(range(1,1+len(names))),inverseBindMatrices=acc(bind,'MAT4'),skeleton=1)]
tris=verts=0
for mat,g in gs.items():
 title,rough,metal,texture,emission=M[mat]
 pbr=dict(metallicFactor=metal,roughnessFactor=rough)
 if texture:pbr['baseColorTexture']={'index':images[texture]}
 m={'name':title,'pbrMetallicRoughness':pbr,'doubleSided':mat in ('fabric','trim')}
 if emission:m['emissiveFactor']=emission
 doc['materials'].append(m)
 X=xyz(g.p);F=np.array(g.faces);N=np.zeros_like(X);A,B,D=X[F].transpose(1,0,2);fn=np.cross(B-A,D-A);good=np.linalg.norm(fn,axis=1)>1.e-12;fn=fn[good];F=F[good]
 for indices in F.T:np.add.at(N,indices,fn)
 for a,b in g.seams:N[a]=N[b]=N[a]+N[b]
 length=np.linalg.norm(N,axis=1);N[length<1e-14]=[0,1,0];N/=np.linalg.norm(N,axis=1)[:,None]
 J=np.zeros((len(X),4),dtype='u1');weights=np.zeros(J.shape,float)
 for j,ws in enumerate(g.w):
  items=sorted([(wtv,names.index(b)) for b,wtv in ws.items() if wtv>1.e-6],reverse=True)[:4]
  for k,(wtv,i) in enumerate(items):J[j,k]=i;weights[j,k]=wtv
 weights/=weights.sum(axis=1)[:,None]
 # glTF uses top-left corner as texture origin.
 uv=np.array(g.uv);uv[:,1]=1-uv[:,1]
 attrs={'POSITION':acc(X,'VEC3',bounds=True,target=34962),'NORMAL':acc(N,'VEC3',target=34962),'JOINTS_0':acc(J,'VEC4','u1',target=34962),'WEIGHTS_0':acc(weights,'VEC4',target=34962)}
 if texture:attrs['TEXCOORD_0']=acc(uv,'VEC2',target=34962)
 if mat not in ('face','iris'):attrs['COLOR_0']=acc(np.rint(np.clip(np.column_stack([g.c,np.ones(len(X))]),0,1)*65535),'VEC4','<u2',target=34962,normed=True)
 doc['meshes'][0]['primitives'].append(dict(attributes=attrs,indices=acc(F.ravel(),'SCALAR','<u2',target=34963),material=len(doc['materials'])-1))
 tris+=len(F);verts+=len(X)
print('Mesh',tris,verts,len(bones),flush=True)
def stride(phi,fast,front,bob):
 # Inverse kinematics for the four feet in the sagittal plane, contact then lift.
 v=phi%1.;support=.36 if fast else .571
 width=.165 if fast else .119
 rel=sat((v-support)/(1-support))
 lift=(sin(pi*rel)**2)*(.122 if fast else .074)
 disp=width*((2*v/support-1) if v<support else cos(pi*rel))
 if fast:disp-=.072*sin(tau*rel)
 dy=disp-.015;down=.375+bob-lift
 knee_y=(.032 if front else -.043)
 n=1 if front else -1
 a=hypot(.221,knee_y);b=hypot(.154,.015+knee_y)
 phi1=atan2(knee_y,.221);phi2=atan2(-.015-knee_y,.154)
 bend=-n*acos(np.clip((dy*dy+down*down-a*a-b*b)/(2*a*b),-1.,1.))
 alpha=atan2(dy,down)-atan2(b*sin(bend),a+b*cos(bend))
 hip=alpha-phi1;shin=bend+phi1-phi2
 paw=-hip-shin+.24*sin(tau*rel)*sin(pi*rel)
 return hip,shin,paw
def pose(clip,t):
 u=t*tau;h=sin(pi*t)**2
 rotations={};locations={};scales={}
 def R(k,x=0,y=0,z=0):rotations[k]=xyz([x,y,z])
 def L(k,x=0,y=0,z=0):locations[k]=xyz([x,y,z])+V(doc['nodes'][1+names.index(k)]['translation'])
 def scale(k,x,y,z):scales[k]=[x,z,y]
 def blink(c,d=.036):
  return 1-S(0,d,abs(t-c))
 close=0;speed=1;wag=.20;raise_tail=0;turn=0;tip=.0;swing=.0;shake=.0
 if clip in ('Idle_Breathing','Curious','Happy'):
  close=max(blink(.306),blink(.785,.032))
  R('Spine',-.019*sin(u*2));R('Chest',-.018*sin(u*2))
  R('Head',-.049*sin(u*2),.055*sin(u),.14*sin(u))
  scale('Chest',1+.013*sin(2*u),1,1+.019*sin(2*u))
  if clip=='Curious':
   R('Head',-.15*h,.30*h,.52*h);shake=.3*h
  if clip=='Happy':
   close=max(close,S(.45,.665,h));wag=.47;speed=3
   R('Head',-.17*h+.068*sin(3*u),.10*sin(u),.12*sin(2*u));R('Chest',.060*sin(3*u))
 elif clip in ('Walk','Run','Swim','Glide_Pose','Jump_InPlace'):
  running=clip=='Run';swim=clip=='Swim';jump=clip=='Jump_InPlace';glide=clip=='Glide_Pose'
  R('Head',.048*sin(2*u+.6));R('Chest',-.042*sin(2*u));swing=.16*sin(u);wag=.123 if running else .18
  if swim:
   L('Hips',0,0,.026*sin(u));R('Spine',-.13,0,.11*sin(u));R('Head',-.06,0,-.095*sin(u));raise_tail=-.37;wag=.30
  if glide:
   R('Spine',.055*sin(u));R('Head',.093);L('Hips',0,0,.034*sin(u));raise_tail=-.42
  if jump:
   L('Hips',0,0,.30*h-.036*sin(2*pi*t)**2);R('Spine',-.23*sin(2*pi*t)*h);R('Head',.19*sin(u)*h);raise_tail=-.33*h
  if clip in ('Run','Walk'):
   bob=(-.008-.044*cos(2*u-2.67)) if running else (-.019-.011*cos(2*u-.41))
   L('Hips',0,0,bob);R('Spine',0,0,.027*sin(u));R('Chest',0,0,-.027*sin(u));R('Head',-.03*sin(u),.022*sin(u));raise_tail=-.18 if running else 0
  for s,side in [(-1,'L'),(1,'R')]:
   for k in ['Front','Hind']:
    if clip in ('Run','Walk'):
     phase=(t if s>0 else t-(.076 if running else .5))-(0 if k=='Front' else (.50 if running else .411))
     hip,knee,paw=stride(phase,running,k=='Front',bob)
     R(k+'_'+side,hip);R(k+'Shin_'+side,knee);R(k+'Paw_'+side,paw);continue
    a=u+(0 if s==1 else (.54 if running else pi))+(pi if k=='Hind' else 0)
    if running:a+=.42 if k=='Hind' else 0
    lift=max(0,cos(a));knee=(1 if k=='Front' else -1)*(.57 if running else .42)*lift
    angle=(.78 if swim else .72 if running else .39)*sin(a)-.45*knee
    spread=0
    if glide:
     angle=-.95 if k=='Front' else .66;spread=-s*(.87 if k=='Front' else .43);knee=.13
    if jump:
     angle=(-.96 if k=='Front' else .63)*h;knee=(.82 if k=='Front' else -.59)*h
    R(k+'_'+side,angle,spread);R(k+'Shin_'+side,knee)
    R(k+'Paw_'+side,-.86*(angle+knee)+lift*.20*(not glide and not jump))
 for s,side in [(-1,'L'),(1,'R')]:
  ear=s*.065*sin(u+.5*s)+s*.23*exp(-((t-.52-.12*s)/.045)**2)+shake*s
  R('Ear_'+side,-.032*sin(u*2)+tip,ear,.035*sin(u*2)+swing*s)
  scale('Eye_'+side,1,1,1-.991*close)
  L('Eye_'+side,0,.085*S(.735,.964,close),0)
 for i,b in enumerate('ABCDE'):
  R('Tail_'+b,(.031+.011*i)*sin(u*speed-i*.62)+raise_tail*(.47 if i in (0,1) else .02),.033*sin(u*speed-i*.75),wag*(.60 if not i else .25)*sin(u*speed-i*.62))
 R('Seed',.087*sin(u*2),.11*sin(u),.062*cos(u))
 R('Bell',-.06+.046*sin(2*u),.082*sin(u),.041*sin(u));R('Kerchief',.087+.088*sin(u*2),.039*cos(u),.045*sin(u))
 return rotations,locations,scales
for key,duration in [('Idle_Breathing',4),('Walk',1.04),('Run',.64),('Jump_InPlace',1.0),('Swim',1.54),('Glide_Pose',2.45),('Curious',3.3),('Happy',2.6)]:
 t=np.linspace(0,1,round(duration*30)+1);an={'name':key,'channels':[],'samplers':[]};tim=acc(t*duration,'SCALAR',bounds=True)
 frames=[pose(key,v) for v in t]
 for n,prop in enumerate(['rotation','translation','scale']):
  for b in frames[0][n]:
   values=np.array([p[n][b] for p in frames])
   if n==0:values=Rotation.from_rotvec(values).as_quat()
   values[-1]=values[0]
   an['channels'].append({'sampler':len(an['samplers']),'target':{'node':1+names.index(b),'path':prop}})
   an['samplers'].append({'input':tim,'output':acc(values,'VEC4' if n==0 else 'VEC3'),'interpolation':'LINEAR'})
 doc['animations'].append(an)
while len(buf)%4:buf.append(0)
doc['buffers']=[{'byteLength':len(buf)}]
js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
js+=b' '*(-len(js)%4)
out=Path('VEL_H001_Velumi_V2.glb')
out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(js),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
print(out,out.stat().st_size)
