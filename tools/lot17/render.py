"""Studio for a Velumi hero, Blender 4.3 or later. Geometry, clips and materials come from the supplied GLB."""
import sys, os, math, bpy, argparse, numpy as np
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi, asin
parser=argparse.ArgumentParser()
parser.add_argument("glb",type=Path)
parser.add_argument("--out",type=Path,default=Path(__file__).parent / "render")
parser.add_argument('--physical',action='store_true')
parser.add_argument("--clip",default="Idle_Breathing")
parser.add_argument("--spp",type=int,default=4)
parser.add_argument("--width",type=int,default=1280)
parser.add_argument("--fps",type=int,default=18)
parser.add_argument("--seconds",type=float,default=5.5)
parser.add_argument("--frames",default="0",help="0,10,20 for previews or all")
parser.add_argument("--head",help="manual head center in Blender world coordinates x,y,z")
parser.add_argument("--close",type=float,default=.70,help="end frame height, fraction of hero height")
parser.add_argument("--exposure",type=float,default=0.0)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]); args.out=args.out.resolve();args.out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(args.glb.resolve()))
for ob in list(sc.objects):
 if ob.type=='LIGHT' or ob.type=='CAMERA': ob.hide_render=True
meshes=[o for o in sc.objects if o.type=='MESH']
def cloud():
 dg=bpy.context.evaluated_depsgraph_get(); xs=[]
 for ob in meshes:
  ev=ob.evaluated_get(dg);v=ev.data.vertices
  p=np.zeros(len(v)*3,dtype=np.float32);v.foreach_get('co',p);m=np.array(ev.matrix_world)
  xs.append(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])
 return np.concatenate(xs)
initial=cloud()
lo,hi=initial.min(axis=0),initial.max(axis=0);h=float(max(hi-lo));c=Vector((lo+hi)*.5)
headc=Vector((c.x,c.y,lo[2]+h*.63))
if args.head:headc=Vector(tuple(float(n) for n in args.head.split(',')))
print('Stage',list(lo),list(hi),list(c),'Head',list(headc),flush=True)
# Neutral continuous cyclorama. Large floor in a soft cool pool with controlled falloff.
def mat_base(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear()
 return m, m.node_tree.nodes.new,m.node_tree.links.new
m,N,L=mat_base('Studio / teal slate')
p=N('ShaderNodeBsdfDiffuse')
p.inputs['Roughness'].default_value=.85
xyz=N('ShaderNodeNewGeometry').outputs['Position']
dist=N('ShaderNodeVectorMath');dist.operation='DISTANCE';L(xyz,dist.inputs[0]);dist.inputs[1].default_value=(c.x,c.y+.38*h,lo[2])
sm=N('ShaderNodeMath');sm.operation='MULTIPLY';L(dist.outputs['Value'],sm.inputs[0]);sm.inputs[1].default_value=.40/h
pal=N('ShaderNodeValToRGB');L(sm.outputs[0],pal.inputs[0]);cr=pal.color_ramp;cr.interpolation='EASE';cr.elements[0].color=(.088,.159,.18,1);cr.elements[1].color=(.012,.037,.054,1);L(pal.outputs[0],p.inputs['Color'])
L(p.outputs[0],N('ShaderNodeOutputMaterial').inputs[0])
bpy.ops.mesh.primitive_plane_add(size=h*400,location=(*c[:2],float(np.quantile(initial[:,2],.002))+.002*h));bpy.context.object.data.materials.append(m)
world=bpy.data.worlds.new("Studio ambience");sc.world=world;world.use_nodes=True
bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.23,.31,.405,1);bg.inputs[1].default_value=.7
def aim(ob,t):ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,xyz,strength,col,radius):
 ob=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'));sc.collection.objects.link(ob)
 ob.location=c+h*Vector(xyz);aim(ob,c);ob.data.shape='DISK';ob.data.size=h*radius;ob.data.color=col;ob.data.energy=strength*h*h
 return ob
lamp("Key",(-1.45,-1.78,2.1),158,(1,.86,.72),1.85)
lamp("Fill",(1.52,-1.20,.95),71,(.69,.87,1),2.1)
lamp("Edge",(-.75,1.58,1.28),192,(.73,.98,1.),1.22)
if not args.physical:exec(compile((Path(__file__).parent.parent/'showcase'/'look.py').read_text(),'look.py','exec'))
cam=bpy.data.objects.new('Velumi studio',bpy.data.cameras.new('Studio lens'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=68;cam.data.clip_start=h*.01;cam.data.clip_end=h*500
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=args.spp;sc.cycles.use_denoising=False;sc.cycles.max_bounces=1 if args.physical else 0;sc.cycles.diffuse_bounces=0;sc.cycles.glossy_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.sample_clamp_direct=8;sc.cycles.sample_clamp_indirect=1;sc.cycles.use_adaptive_sampling=False
sc.cycles.use_animated_seed=False
sc.render.use_persistent_data=True
sc.render.resolution_x=args.width;sc.render.resolution_y=int(args.width*9/16);sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=12
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=args.exposure
def ease(t):t=min(max(0,t),1);return t*t*(3-2*t)
n=round(args.seconds*args.fps)
frames=range(n) if args.frames=='all' else [int(f) for f in args.frames.split(',')]

span=float(max(hi-lo));sc.render.resolution_y=sc.render.resolution_x
for i in [0,1]:
 a=math.radians(26 if not i else -130);e=math.radians(24 if not i else 35)
 view=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));center=c;cam.location=center+view*float(2.8*span);cam.data.type='ORTHO';right=Vector((cos(a),sin(a),0));up=view.cross(right)
 xx=initial@np.asarray(right);yy=initial@np.asarray(up);cam.data.ortho_scale=float(max(xx.max()-xx.min(),yy.max()-yy.min())*1.14)
 aim(cam,center);sc.render.filepath=str(args.out/f'view{i}.png');bpy.ops.render.render(write_still=True)
