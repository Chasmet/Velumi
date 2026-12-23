from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,struct,hashlib,sys
p=Path(sys.argv[1] if len(sys.argv)>1 else '.');lot=sys.argv[2] if len(sys.argv)>2 else '20';title=sys.argv[3] if len(sys.argv)>3 else 'Habitants et métiers';out=[]
for f in sorted(p.glob('VEL_*.glb')):
 b=f.read_bytes();doc=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);qa=json.loads(next(l[9:] for l in f.with_suffix('.qa').read_text().splitlines() if l.startswith('GODOT_QA ')))
 assert qa['ok'] and not qa['warnings'] and qa['animated_clips']==len(doc['animations'])
 assert (p/(f.stem+'-preview')/'view1.png').exists()
 out.append(dict(file=f.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),triangles=qa['triangles'],bones=qa['bones'],clips=[a['name'] for a in doc['animations']],godot=qa))
(p/'manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));(p/'manifest_compact.json').write_text(json.dumps([{k:v for k,v in m.items() if k!='godot'} for m in out],ensure_ascii=False,indent=2))
fnt=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',23);sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
def sheet(items,path,cols,W,H,view=0):
 im=Image.new('RGB',(cols*W,((len(items)+cols-1)//cols)*H+60),'#151c1b');d=ImageDraw.Draw(im);d.text((20,16),'VELUMI  |  LOT '+lot+' – '+title,font=fnt,fill='#dce7dc')
 for i,m in enumerate(items):
  x=(i%cols)*W;y=i//cols*H+60;f=p/(m['file'][:-4]+'-preview')/f'view{view}.png';png=Image.open(f).convert('RGB');png.thumbnail((W-14,H-48));im.paste(png,(x+(W-png.width)//2,y+5))
  name=m['file'][4:-4].replace('_',' ');d.text((x+10,y+H-39),name,font=sm,fill='#e8f4eb');d.text((x+10,y+H-20),str(len(m['clips']))+' clips • '+format(m['triangles'],',')+' triangles',font=sm,fill='#98ab9f')
 im.save(path,quality=92)
sheet(out,'/mnt/data/VELUMI-Lot-'+lot+'.jpg',5,310,286)
sheet(out,'/tmp/velumi-lot'+lot+'-back.jpg',5,215,200,1)
sheet(out,'/tmp/velumi-lot'+lot+'-front.jpg',5,215,200,0)
print('TOTAL',len(out),sum(m['bytes'] for m in out),sum(len(m['clips']) for m in out))
