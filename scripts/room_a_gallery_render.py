"""Render room geometry as dimensional reference for photo-style refinements."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'04_Rooms/RA001_Bedroom_A/models/BASE01'
OUT=BASE/'gallery';OUT.mkdir(exist_ok=True)
data=json.loads((BASE/'geometry_mm.json').read_text(encoding='utf-8'))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1280;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.world.color=(.3,.3,.3)
scene.view_settings.view_transform='AgX'
def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
mats={}
for name,h in data['colors'].items():
 m=bpy.data.materials.new(name);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=tuple(linear(int(h[i:i+2],16)/255) for i in (1,3,5))+(1,)
 bs.inputs['Roughness'].default_value=.7
 mats[name]=m
faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
for p in data['parts']:
 mesh=bpy.data.meshes.new(p['name']);mesh.from_pydata([(x/1000,-y/1000,z/1000) for x,y,z in p['vertices_mm']],[],[list(reversed(f)) for f in p.get('faces',faces)]);mesh.update()
 obj=bpy.data.objects.new(p['name'],mesh);scene.collection.objects.link(obj);obj.data.materials.append(mats[p['material']])
 if p['group'] in ('Bed','Nordkisa'):
  mod=obj.modifiers.new('Subtle edge softness','BEVEL');mod.width=.003;mod.segments=2
  obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
def area(name,pos,target,power,size):
 lamp=bpy.data.lights.new(name,'AREA');lamp.energy=power;lamp.shape='DISK';lamp.size=size
 obj=bpy.data.objects.new(name,lamp);scene.collection.objects.link(obj);obj.location=pos;obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
area('Window daylight',(5.35,-1.6,1.8),(3.1,-1.6,.8),150,1.8)
area('Ceiling diffuse',(4.1,-1.5,2.42),(4.1,-1.5,0),110,2.2)
area('Entrance bounce',(2,-2.8,2.1),(4.8,-2.8,1),70,1.4)
camdata=bpy.data.cameras.new('Room camera');camera=bpy.data.objects.new('Room camera',camdata);scene.collection.objects.link(camera);scene.camera=camera
camdata.lens=22;camdata.clip_start=.025
views={
 'entry':dict(position=[3.18,-1.1,1.7],target=[4.65,-2.75,1.0],label='走道斜看床尾'),
 'bed':dict(position=[4.585,-.65,1.2],target=[4.585,-2.9,1.08],label='從床上看床尾'),
 'window':dict(position=[5.2,-1.6,1.6],target=[4.42,-2.9,1.0],label='窗側斜看床尾')}
for name,v in views.items():
 camera.location=v['position'];camera.rotation_euler=(Vector(v['target'])-camera.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(OUT/f'{name}_cad.png');bpy.ops.render.render(write_still=True)
 print('FINISHED',name,flush=True)
(OUT/'cad_manifest.json').write_text(json.dumps(dict(views=views,checks=data['checks'],placement=data['parameters']['nordkisa'],purpose='CAD geometry reference, not actual photography'),ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'room_a_trial.blend'))
