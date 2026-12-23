from pathlib import Path
src=Path(__file__).parent.parent/'showcase'/'studio.py'
s=src.read_text().split('for i in frames:')[0].replace("Path(__file__).with_name('look.py')","(Path(__file__).parent.parent/'showcase'/'look.py')").replace("cam.data.lens=80","cam.data.lens=68")
exec(compile(s,__file__,'exec'))
span=float(max(hi-lo));sc.render.resolution_y=sc.render.resolution_x
for i in [0,1]:
 a=math.radians(26 if not i else -130);e=math.radians(48 if 'Luminelle' in str(args.glb) else 17)
 view=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
 center=c;cam.location=center+view*float(2.8*span);cam.data.type='ORTHO';right=Vector((cos(a),sin(a),0));up=view.cross(right)
 xx=initial@np.asarray(right);yy=initial@np.asarray(up);cam.data.ortho_scale=float(max(xx.max()-xx.min(),yy.max()-yy.min())*1.22)
 aim(cam,center);sc.render.filepath=str(args.out/f'view{i}.png');bpy.ops.render.render(write_still=True)
