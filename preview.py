"""Matched lengthwise view of actual corridor linings, floor, and lanterns."""
import bpy,sys,math
from mathutils import Vector
sc=bpy.context.scene
output=sys.argv[sys.argv.index('--')+1]
names=('V012 | west north corridor stone lining','V012 | east north corridor stone lining','V012 | north corridor ceiling lining','V013 | turn ','V013 | corridor ','S257 | ')
dg=bpy.context.evaluated_depsgraph_get()
hit,loc,n,i,floor,x=sc.ray_cast(dg,Vector((4.45,42.1,30)),Vector((0,0,-1)),distance=2)
assert hit
for o in sc.objects:
 if o.type in ('MESH','CURVE','FONT','VOLUME','LIGHT') and not(o==floor or o.name.startswith(names)):
  o.hide_render=True
cam=bpy.data.cameras.new('Corridor match');o=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(o)
o.location=(4.45,39.76,30.57);o.rotation_euler=(Vector((4.45,44.6,30.93))-o.location).to_track_quat('-Z','Y').to_euler()
cam.lens=16.0;cam.clip_start=.035;cam.clip_end=5.62;sc.camera=o
def area(name,loc,target,energy,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.color=color;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('South fill',(4.45,39.79,30.21),(4.45,41.15,31.35),82,(.77,.88,1),1.0)
area('Central grazing light',(4.33,42.2,30.06),(4.55,42.9,31.40),105,(1,.81,.59),.64)
area('North reflected light',(4.45,45.12,30.40),(4.45,43.5,31.2),96,(.67,.81,1),.69)
if sc.world is not None:
 sc.world=bpy.data.worlds.new('Preview world')
sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.15
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True
sc.render.resolution_x=920;sc.render.resolution_y=690;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.filepath=output
bpy.ops.render.render(write_still=True)
