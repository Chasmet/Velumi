"""VELUMI forest library — 35 original reusable botanical assets, wind rigs."""
from pathlib import Path
import sys,random,math
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lot02'))
from create import *
from PIL import ImageDraw
import struct,json
M.update({'cards':('Canopée feuillue',.88,0,'canopyleaf',None),'needlec':('Canopée aiguilles',.88,0,'canopyneedle',None),'shell':('Peau végétale',.78,0,'leaf',None),'bark2':('Écorce veinée et fissurée',.94,0,'bark',None),'foliage':('Feuilles nervurées',.83,0,'leaf',None),'flower':('Pétales',.73,0,'wing',None),'stem':('Tiges',.87,0,'leaf',None),'moss':('Mousse humide',.98,0,'fur',None),'fungi':('Surface fongique',.78,0,'stone',None),'glow':('Bioluminescence',.40,.0,None,[.13,.37,.22]),'birch':('Écorce bouleau',.90,0,'birch',None),'soil':('Terre et humus',.96,0,'stone',None),'needle':('Aiguilles',.87,0,'leaf',None)})
# Authored non-photographic procedural birch bark: high-contrast horizontal lenticels.
def birch_texture():
 rng=np.random.default_rng(16);a=np.ones((512,512))*0.88
 a+=gaussian_filter(rng.normal(0,.15,(512,512)),.8)
 for _ in range(320):
  y=int(rng.integers(0,512));x=int(rng.integers(0,512));w=int(rng.integers(3,55));h=int(rng.integers(1,5));a[y:min(512,y+h),x:min(512,x+w)]*=float(rng.uniform(.25,.8))
 Image.fromarray(np.repeat(np.clip(a[...,None]*255,0,255).astype('uint8'),3,axis=2)).save('birch.jpg',quality=90)
def atlas():
 for name,needle in [('canopyleaf',False),('canopyneedle',True)]:
  rng=random.Random(241 if not needle else 242);im=Image.new('RGBA',(512,512));d=ImageDraw.Draw(im)
  for j in range(165):
   a=rng.uniform(0,tau);rr=math.sqrt(rng.random())*.45;cx=256+rr*512*cos(a);cy=256+rr*512*sin(a)
   ang=rng.uniform(0,tau);L=rng.uniform(37,84) if not needle else rng.uniform(55,105);w=L*rng.uniform(.19,.28) if not needle else L*.043
   dx,dy=cos(ang),sin(ang);sx,sy=-dy,dx;pts=[]
   for sign in [1,-1]:
    seq=np.linspace(0,1,13) if sign==1 else np.linspace(1,0,13)
    for t in seq:
     v=w*sin(pi*t)**.77*(1+.06*sin(t*9*pi));pts.append((cx+(t-.5)*L*dx+sign*v*sx,cy+(t-.5)*L*dy+sign*v*sy))
   val=rng.randint(126,242);d.polygon(pts,fill=(val,val,val,255))
   d.line([(cx-.44*L*dx,cy-.44*L*dy),(cx+.44*L*dx,cy+.44*L*dy)],fill=(min(255,val+22),)*3+(255,),width=2 if not needle else 1)
  im.save(name+'.png');im.convert('RGB').resize((8,8)).save(name+'.jpg',quality=78)
def canopy_card(center,rad,angle,elev,b,c1,c2,needle=False):
 p=V(center);ax=V([cos(angle),sin(angle),0]);ay=V([-sin(angle)*sin(elev),cos(angle)*sin(elev),cos(elev)])
 def f(u,t):return p+ax*(u-.5)*rad*2+ay*(t-.5)*rad*2, mix(c1,c2,.30+.32*t),(u,t),b
 gs['needlec' if needle else 'cards'].grid(1,1,f)
def alpha_patch(name):
 f=Path(name+'.glb');raw=f.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n]);buf=bytearray(raw[28+n:])
 for im in doc['images']:
  if im['name'] not in ['canopyleaf','canopyneedle']:continue
  png=Path(im['name']+'.png').read_bytes()
  while len(buf)%4:buf.append(0)
  im['bufferView']=len(doc['bufferViews']);im['mimeType']='image/png'
  doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(png)));buf.extend(png)
 for m in doc['materials']:
  if m['name'] in ['Canopée feuillue','Canopée aiguilles']:m.update(alphaMode='MASK',alphaCutoff=.45,doubleSided=True)
 while len(buf)%4:buf.append(0)
 doc['buffers'][0]['byteLength']=len(buf);js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
 f.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(js),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
# thin, bent, asymmetric leaf with central vein and subtle serration
def blade(p,q,width,b,c1,c2,axis=None,mat='foliage',curl=.13,serr=0,steps=6):
 p,q=V(p),V(q);d=q-p;L=np.linalg.norm(d)
 if L<1e-5:return
 e=norm(d)
 if axis is None:axis=norm(np.cross(e,[0,0,1] if abs(e[2])<.9 else [0,1,0]))
 ax=norm(V(axis)-e*V(axis).dot(e))
 if np.linalg.norm(ax)<.01:ax=norm(np.cross(e,[0,1,0] if abs(e[1])<.9 else [1,0,0]))
 no=norm(np.cross(ax,e))
 def f(u,t):
  w=sin(pi*t)**.73*(1+.07*sin(8*pi*t)*serr);x=2*u-1
  pos=p+d*t+ax*width*w*x+no*L*(curl*sin(pi*t)-.045*x*x*w)
  c=mix(c1,c2,.30+.46*t+.10*abs(x)+.08*sin(t*24+x*2));c=c*(1.09 if abs(x)<.1 else .94+.06*abs(x))
  return pos,c,(u,t),b
 gs[mat].grid(2,3,f) if steps==5 else gs[mat].grid(4,steps,f)
def stalk(P,R,c,b,mat='stem',n=9,m=12):
 tube(P,R,c,b,mat,n,m)
def stone(p,rad,b,c1='60705c',c2='99967d',mat='rock',n=16,m=13):
 p=V(p);rad=V(rad)
 def fn(u,t):
  a=u*tau;v=pi*(t-.5);w=V([cos(a)*cos(v),sin(a)*cos(v),sin(v)])
  f=1+.09*sin(5*a+3*v)+.06*cos(7*a-5*v)
  return p+rad*w*f,mix(c1,c2,.30+.44*t+.12*sin(7*a+4*t)),(u,t),b
 gs[mat].grid(n,m,fn,False,True)
def flower(p,size,b,c1,c2,num=5,shape='open',center='e1c87d'):
 p=V(p)
 for j in range(num):
  a=j*tau/num;d=V([cos(a),sin(a),0])
  q=p+d*size*(.84 if shape=='bell' else 1)+V([0,0,size*(.50 if shape=='bell' else .18)])
  blade(p+d*size*.10,q,size*(.30 if num<8 else .18),b,c1,c2,(-sin(a),cos(a),0),'flower',.15,0,6)
 orb(p+V([0,0,.03*size]),(size*.22,size*.22,size*.14),center,b,'flower',15,10)
 for j in range(5):
  a=tau*j/5;gem(p+V([size*.12*cos(a),size*.12*sin(a),size*.15]),(size*.025,size*.025,size*.05),'e9dc9d',b,'trim')
def leafspray(p,q,c1,c2,b,rng,num=8,size=.15,shape='broad',droop=0):
 p,q=V(p),V(q);d=q-p
 stalk([p,p*.5+q*.5,q],[size*.07,size*.04,.001],c1,b,'stem',7,10)
 for j in range(num):
  t=(j+.6)/(num+.5);a=j*2.399+rng.uniform(-.25,.25);base=p+d*t
  side=norm(np.cross(d,[0,0,1] if abs(norm(d)[2])<.9 else [0,1,0]))
  v=norm(side*cos(a)+np.cross(norm(d),side)*sin(a)+norm(d)*.35)
  tip=base+v*size*rng.uniform(.8,1.3)+V([0,0,-droop*size])
  blade(base,tip,size*(.075 if shape=='needle' else .23 if shape=='narrow' else .34),b,c1,c2,mat='needle' if shape=='needle' else 'foliage',curl=.09,serr=shape=='serrated',steps=5)
def wind(name,moves,kind='wind'):
 def anim(k,t,r,l,sc):
  u=t*tau;amp=.075 if k=='Breeze' else .16
  for i,b in enumerate(moves):
   x=amp*sin(u-.63*i);y=amp*.66*cos(u-.47*i)
   r(b,x,y,.012*sin(u-i))
 render_anim(name,[('Breeze',4.2),('Wind_Gust',2.8)],anim)
# Distinct tree architectures. Full individual foliage geometry, planted origins.
TREES=[
 ('Chene_ancien',5.9,.46,7,3.0,'oak','584b35','718744','bad083'),
 ('Bouleau_argente',5.8,.22,7,1.85,'birch','d1c9b9','5f8c46','c0d28b'),
 ('Saule_rivierain',5.1,.35,6,2.7,'willow','675740','658a4f','aabf75'),
 ('Pin_rocheux',6.8,.32,9,2.2,'pine','6c5440','3c6348','799e67'),
 ('Erable_ambre',5.6,.33,7,2.7,'maple','615345','976c39','edbd71'),
 ('Paletuvier',4.7,.32,6,2.5,'mangrove','605243','58874e','afd088'),
 ('Cypres_elance',6.1,.26,9,1.40,'cypress','71614a','416e51','8eb18a'),
 ('Tronc_mort',4.6,.44,6,2.1,'dead','7c6c56','677649','92a666')]
def tree(i,data):
 name,H,R,N,spread,style,bark,c1,c2=data;rng=random.Random(310+i);start();moves=[]
 # asymmetric trunk with buttress roots, vertical taper and ridged texture
 P=[(0,0,0),(.09*R,-.10*R,.18*H),(-.25*R,.18*R,.43*H),(.20*R,-.15*R,.69*H),(.05*R,.18*R,.90*H),(0,.22*R,H)]
 mat='birch' if style=='birch' else 'bark2'
 tube(P,[R*1.35,R*.96,R*.75,R*.51,R*.23,.015],lambda t,a,p:mix(bark,'a69c7b',.13+.20*t+.16*sin(a*7+t*4)**2),'Root',mat,22,33,repeat=3)
 for j in range(7 if style=='mangrove' else 6):
  a=tau*j/6+rng.uniform(-.15,.15);d=V([cos(a),sin(a),0]);length=R*rng.uniform(2.1,3.8)
  if style=='mangrove':pp=[d*.73*R+V([0,0,.9]),d*length*.58+V([0,0,.52]),d*length+V([0,0,.03])]
  else:pp=[d*.3*R+V([0,0,.38]),d*length*.40+V([0,0,.14]),d*length+V([0,0,.01])]
  tube(pp,[R*.45,R*.23,.012],bark,'Root',mat,10,14)
 # split canopy: branches have silhouettes specific to species, 3-5 twig clusters each
 for j in range(N):
  a=j*2.399+rng.uniform(-.22,.22);d=V([cos(a),sin(a),0]);z=H*(.36+.52*j/max(1,N-1));p=V([0,0,z]);b=joint('Bough_'+str(j),p,'Root');moves.append(b)
  if style in ['pine','cypress']:L=spread*(1-.74*j/(N-1));rise=H*.055 if style=='pine' else H*.16
  else:L=spread*rng.uniform(.62,1.02)*(1-.18*j/(N-1));rise=H*rng.uniform(.12,.22) if style!='willow' else H*.13
  q=p+d*L*.95+V([0,0,rise]);mid=p+d*L*.47+V([0,0,rise*.46]);tube([p,mid,q],[R*.43*(1-.46*j/N),R*.26*(1-.4*j/N),.012],bark,lambda t:W('Root',b,S(.06,.25,t)),mat,13,22)
  if style!='dead':
   for k in range(15 if style not in ['pine','cypress'] else 13):
    f=rng.uniform(.35,1.05);pos=p+(q-p)*f+V([rng.uniform(-.34,.34)*L,rng.uniform(-.34,.34)*L,rng.uniform(-.12,.28)*L])
    radius=L*rng.uniform(.28,.44) if style not in ['pine','cypress'] else L*rng.uniform(.36,.60)
    if style=='willow':pos[2]-=rng.uniform(.02,.38)*H
    canopy_card(pos,radius,rng.uniform(0,tau),rng.uniform(-.65,.65),b,c1,c2,style in ['pine','cypress'])
  for k in range(3 if style!='dead' else 3):
   a2=a+(k-1.5)*.49;dd=V([cos(a2),sin(a2),0]);base=p*.36+q*.64+V([0,0,.08*k]);tip=base+dd*L*.30+V([0,0,rise*.46+.10*k]);tube([base,base*.5+tip*.5,tip],[R*.10,R*.058,.002],bark,b,mat,8,11)
   if style=='dead':
    for n in range(2):
     t=base*.25+tip*.75;twig=t+V([-.24*sin(a2+n),.24*cos(a2+n),.27]);tube([t,twig],[R*.045,.002],bark,b,mat,7,8)
    continue
   if style=='willow':
    for n in range(4):
     th=a2+n*tau/4;pos=tip+V([.22*cos(th),.22*sin(th),.04]);end=pos+V([.18*cos(th),.18*sin(th),-H*.23-.09*n]);leafspray(pos,end,c1,c2,b,rng,11,.22,'narrow',.15)
   elif style in ['pine','cypress']:
    for n in range(5):
     th=a2+(n-2)*.40;pos=base*.25+tip*.75;end=pos+V([.45*cos(th),.45*sin(th),.25+.075*n]);leafspray(pos,end,c1,c2,b,rng,11,.20 if style=='pine' else .14,'needle')
   else:
    for n in range(5):
     th=a2+n*2.399;pos=base*.25+tip*.75;end=pos+V([.45*cos(th),.45*sin(th),.40+.13*sin(n)]);leafspray(pos,end,c1,c2,b,rng,8,.35 if style=='maple' else .28,'serrated' if style=='maple' else 'broad')
 # crown top small branches for living trees, and visible moss on roots
 if style!='dead':
  for j in range(5):
   a=j*tau/5;p=V([0,0,H*.86]);b=joint('Crown_'+str(j),p,'Root');moves.append(b);q=p+V([.6*cos(a),.6*sin(a),.44]);leafspray(p,q,c1,c2,b,rng,12,.26 if style not in ['pine','cypress'] else .18,'needle' if style in ['pine','cypress'] else 'broad')
 if style!='dead':
  for j in range(13):
   a=j*2.399;p=(.57*cos(a),.57*sin(a),H*.89+.40*sin(j));bb='Crown_'+str(j%5)
   canopy_card(p,spread*.30,a,.27*sin(j),bb,c1,c2,style in ['pine','cypress'])
 for j in range(5):
  a=tau*j/5;p=(R*.90*cos(a),R*.90*sin(a),.08);stone(p,(.28*R,.29*R,.105*R),'Root','546c47','819957','moss',12,9)
 wind(f'VEL_V{i:03d}_{name}',moves)
 if style!='dead':alpha_patch(f'VEL_V{i:03d}_{name}')
# 27 distinct smaller plants with unique architecture/scale, no skins shared by mere color swaps.
SMALL=[
 ('Fougere_royale','fern',.92,'385b37','8ab86a',13),
 ('Fougere_arborescente','treefern',1.80,'426e42','a3cd7a',11),
 ('Lierre_grimpant','ivy',1.85,'41683c','9cc477',8),
 ('Ronce_sauvage','bramble',.88,'577340','a9b97a',7),
 ('Bruyere_rose','heather',.55,'654c84','c99ab3',12),
 ('Rose_sauvage','rose',.90,'ba7792','ebc5bc',7),
 ('Romarin_sauvage','rosemary',.75,'416b56','9bb8a4',11),
 ('Palmier_nain','palm',1.36,'537f4b','bdcb7c',9),
 ('Herbes_hautes','grass',.78,'58794a','c9cd8d',16),
 ('Carex_riviere','sedge',.84,'64865b','c6d696',12),
 ('Roseaux','reed',1.60,'6c8856','bda66e',8),
 ('Mousse_tapis','moss',.15,'426442','83a35b',17),
 ('Trefles','clover',.30,'49834b','a4c179',19),
 ('Jacinthe_bleue','bells',.50,'536ab2','a5b4e8',8),
 ('Digitale','foxglove',1.18,'9374a9','dfbace',6),
 ('Marguerite','daisy',.48,'d7d9bb','f5eedb',9),
 ('Coquelicot','poppy',.58,'af524c','e39075',7),
 ('Orchidee_des_bois','orchid',.64,'aa7caa','ebd0ea',5),
 ('Nenuphar_lotus','lotus',.18,'567b51','bed084',7),
 ('Champignon_bois','fungus',.44,'977a59','d6bb92',7),
 ('Mousseron_lumineux','glowfungus',.58,'638d87','b0d9c6',7),
 ('Amanite_geante','giantfungus',1.75,'a9635b','e9b18f',1),
 ('Fleur_cristalline','crystal',.84,'6e9a9b','b8e4d7',7),
 ('Liane_fruits','vinefruit',1.65,'5b854c','bcce73',8),
 ('Cactus_fleur','cactus',1.1,'59866a','aad093',5),
 ('Succulente_rosette','succulent',.37,'789b86','bfd6a9',12),
 ('Racines_entrelacees','roots',.43,'6b5740','a48e67',8)]
def small(i,data):
 name,kind,H,c1,c2,N=data;rng=random.Random(510+i);start();moves=[]
 def bone_at(j,p):
  b=joint('Growth_'+str(j),p,'Root');moves.append(b);return b
 if kind in ['fern','treefern','palm']:
  z=.0
  if kind=='treefern' or kind=='palm':
   z=H*.43;stalk([(0,0,0),(.025,0,z*.45),(0,0,z)],[H*.075,H*.064,H*.048],'79684a','Root','bark2',16,20)
  for j in range(N):
   a=j*2.399;d=V([cos(a),sin(a),0]);p=V([0,0,z]);b=bone_at(j,p)
   L=H*(.68 if kind=='treefern' else .83)*rng.uniform(.8,1.10)
   mid=p+d*L*.46+V([0,0,L*.50]);tip=p+d*L+V([0,0,L*.17 if kind=='palm' else L*.29])
   P=[p,mid,tip];stalk(P,[L*.018,L*.013,.002],c1,b)
   for k in range(10):
    t=(k+1)/11;v=CubicSpline([0,.5,1],V(P),axis=0)(t);w=L*(.19 if kind!='palm' else .24)*sin(pi*t)**.85
    for s in [-1,1]:
     end=v+V([-sin(a)*s,cos(a)*s,0])*w+d*L*.09+V([0,0,-L*.04])
     blade(v,end,w*.24,b,c1,c2,mat='foliage',curl=.10,serr=1,steps=5)
 elif kind in ['ivy','vinefruit']:
  for j in range(N):
   x=(j-(N-1)/2)*.09;p=V([x,0,H]);b=bone_at(j,p);q=p+V([rng.uniform(-.18,.18),.09,-H*rng.uniform(.63,.98)])
   leafspray(p,q,c1,c2,b,rng,13,H*.16,'broad',.13)
   if kind=='vinefruit':
    for k in range(3):
     t=.27+k*.21;v=p+(q-p)*t;orb(v+V([.03,-.04,-.055]),(.054,.052,.066),'d7b674',b,'flower',15,10)
 elif kind in ['bramble','rose','rosemary','heather']:
  for j in range(N):
   a=j*2.399;d=V([cos(a),sin(a),0]);p=d*.03;b=bone_at(j,p)
   q=d*H*.46+V([0,0,H*rng.uniform(.58,1.0)]);leafspray(p,q,'497a4e' if kind in ['rose','heather'] else c1,'99b47e' if kind in ['rose','heather'] else c2,b,rng,11,H*.18,'needle' if kind=='rosemary' else 'serrated')
   if kind=='bramble':
    for k in range(4):
     pos=p+(q-p)*(.25+.16*k);orb(pos+V([0,-.045,.03]),(.035,.035,.038),'4c435d',b,'flower',12,9)
   if kind=='rose':flower(q,H*.15,b,c1,c2,8)
   if kind=='heather':
    for k in range(5):
     pos=p+(q-p)*(.48+k*.105);flower(pos,H*.075,b,c1,c2,5,'bell')
 elif kind in ['grass','sedge','reed']:
  for j in range(N):
   a=j*2.399;p=V([rng.uniform(-.18,.18)*H,rng.uniform(-.18,.18)*H,.01]);b=bone_at(j,p);h=H*rng.uniform(.58,1.0);q=p+V([.22*cos(a)*h,.22*sin(a)*h,h])
   if kind=='reed':
    stalk([p,p*.4+q*.6,q],[.018,.013,.008],c1,b);orb(q,(.034,.035,.15),'917956',b,'fungi',15,17)
    for k in range(3):blade(p+(q-p)*(.35+k*.15),p+(q-p)*(.60+k*.12)+V([.21*cos(a+k),.21*sin(a+k),.07]),.055,b,'5a8154','b4bf72')
   else:
    blade(p,q,H*(.041 if kind=='grass' else .065),b,c1,c2,curl=.18,steps=9)
    if kind=='sedge':orb(q,(.027,.023,.066),'a68d67',b,'fungi',12,10)
 elif kind=='moss':
  for j in range(N):
   a=j*2.399;rr=.45*sqrt((j+.5)/N);p=V([rr*cos(a),rr*sin(a),0]);b=bone_at(j,p)
   stone(p+V([0,0,.045]),(.17,.14,.08),b,c1,c2,'moss',14,10)
   for k in range(5):
    q=p+V([.07*cos(k*tau/5),.07*sin(k*tau/5),.12]);blade(p+V([0,0,.055]),q,.015,b,c1,c2,curl=.08,steps=5)
 elif kind=='clover':
  for j in range(N):
   p=V([rng.uniform(-.33,.33),rng.uniform(-.33,.33),0]);b=bone_at(j,p);q=p+V([rng.uniform(-.05,.05),rng.uniform(-.05,.05),H*rng.uniform(.55,1)]);stalk([p,q],[.009,.005],c1,b)
   for k in range(3):
    a=k*tau/3+j;blade(q,q+V([.078*cos(a),.078*sin(a),.015]),.041,b,c1,c2,mat='foliage',curl=.08)
 elif kind in ['bells','foxglove','daisy','poppy','orchid']:
  for j in range(N):
   a=j*2.399;p=V([.16*cos(a),.16*sin(a),0]);b=bone_at(j,p);q=p+V([.12*cos(a),.12*sin(a),H*rng.uniform(.65,1)])
   stalk([p,p*.5+q*.5,q],[H*.024,H*.017,.005], '668751',b)
   for k in range(3):
    t=.25+.18*k;v=p+(q-p)*t;blade(v,v+V([.14*cos(a+k*2),.14*sin(a+k*2),.08]),.045,b,'507b4b','a9bd7a')
   if kind in ['bells','foxglove']:
    for k in range(4 if kind=='bells' else 6):
     t=.53+.08*k;v=p+(q-p)*t;tip=v+V([.085*cos(a+k*2),.085*sin(a+k*2),-.035]);stalk([v,tip],[.009,.006],'759857',b)
     flower(tip,.071 if kind=='bells' else .091,b,c1,c2,5,'bell')
   elif kind=='orchid':
    for k in range(3):
     v=q+V([.10*cos(a+k*2.1),.10*sin(a+k*2.1),-.12*k]);flower(v,.12,b,c1,c2,5,'open','d1b172')
   elif kind=='poppy':flower(q,.15,b,c1,c2,5,'open','61564b')
   else:flower(q,.12,b,c1,c2,11,'open','e6c45f')
 elif kind=='lotus':
  for j in range(N):
   a=j*tau/N;p=V([.21*cos(a),.21*sin(a),.035]);b=bone_at(j,p)
   # notched floating leaf
   def fan(u,t):
    th=.12+(tau-.24)*u;rr=.23*t;return p+V([rr*cos(th),rr*sin(th),.018*sin(pi*t)]),mix(c1,c2,.24+.4*t+.13*sin(th*7)),(u,t),b
   gs['foliage'].grid(26,9,fan)
  b=bone_at(N,(0,0,0));stalk([(0,0,0),(0,0,.22)],[.016,.009],c1,b);flower((0,0,.22),.19,b,'bfa2c8','eed1df',9,'bell')
 elif kind in ['fungus','glowfungus','giantfungus']:
  for j in range(N):
   p=V([rng.uniform(-.26,.26)*H,rng.uniform(-.26,.26)*H,0]);b=bone_at(j,p);h=H*rng.uniform(.60,1.0);radius=h*(.38 if kind=='giantfungus' else .30)
   stalk([p,p+V([0,0,h*.45]),p+V([0,0,h*.79])],[radius*.22,radius*.14,radius*.20],'d7c8a9',b,'fungi',14,20)
   def cap(u,t):
    a=u*tau;rr=radius*sin(pi*.5*t)**.84;z=h*(1-.24*t)+.03*h*sin(5*a)*t
    return p+V([rr*cos(a),rr*sin(a),z]),mix(c1,c2,.24+.48*(1-t)+.11*sin(5*a)),(u,t),b
   gs['fungi'].grid(31,17,cap,True,True)
   orb(p+V([0,0,h*.76]),(radius,radius,h*.035),'cbb99b',b,'fungi',27,12)
   for k in range(9):
    a=k*2.399;rr=radius*(.12+.72*k/9);z=h*(1-.24*(2/pi*asin((rr/radius)**(1/.84))))+.025*h
    orb(p+V([rr*cos(a),rr*sin(a),z]),(radius*.10,radius*.09,radius*.043),'e3dcca' if kind!='glowfungus' else 'afe8c9',b,'glow' if kind=='glowfungus' else 'fungi',12,9)
 elif kind in ['crystal','succulent']:
  for j in range(N):
   a=j*2.399;p=V([0,0,.035]);b=bone_at(j,p);L=H*rng.uniform(.65,1.0);q=p+V([L*.55*cos(a),L*.55*sin(a),L*.72])
   if kind=='crystal':
    stalk([p,p*.4+q*.6,q],[.046,.028,.012],'729878',b);gem(q,(.075,.075,.16),c2,b,'glow');blade(p,p*.35+q*.65,.10,b,'5c876b','c3d6aa')
   else:blade(p,q,L*.23,b,c1,c2,curl=.19,steps=9);blade(p+V([0,0,.015]),q+V([0,0,.015]),L*.10,b,'a1b99d','d0d6b1',curl=.15,steps=7)
 elif kind=='cactus':
  p=V([0,0,0]);b=bone_at(0,p);stalk([p,p+V([0,0,.5*H]),p+V([0,0,.86*H])],[H*.14,H*.13,H*.09],c1,b,'shell',20,24)
  orb(p+V([0,0,.86*H]),(H*.09,H*.09,H*.11),c2,b,'shell',19,14)
  for j in range(1,N):
   a=j*2.399;p=V([0,0,H*(.27+.11*j)]);b=bone_at(j,p);q=p+V([H*.21*cos(a),H*.21*sin(a),H*.24]);stalk([p,p*.5+q*.5,q],[H*.073,H*.065,H*.045],c1,b,'shell',15,20);orb(q,(H*.045,H*.045,H*.056),c2,b,'shell',15,10);flower(q+V([0,0,.04]),.09,b,'ce8f8d','edc7ab',5)
 elif kind=='roots':
  for j in range(N):
   a=j*2.399;p=V([-.08*cos(a),-.08*sin(a),H*.65]);b=bone_at(j,p);q=V([.75*cos(a),.75*sin(a),0.015]);d=V([.38*cos(a+.15),.38*sin(a+.15),.08]);stalk([p,d,q],[.10,.058,.004],c1,b,'bark2',13,17)
   for k in range(3):stone(p+(q-p)*(.30+.15*k)+V([0,0,.035]),(.065,.065,.028),'Root','566c49','8ca36b','moss',11,9)
 wind(f'VEL_V{i:03d}_{name}',moves)
if __name__=='__main__':
 birch_texture();atlas()
 if not sys.argv[1:] or 'trees' in sys.argv[1:]:
  for i,data in enumerate(TREES,1):tree(i,data)
 if not sys.argv[1:] or 'small' in sys.argv[1:]:
  for i,data in enumerate(SMALL,9):small(i,data)
