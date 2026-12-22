import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched sea-step passing bay view');c=bpy.data.objects.new('Temporary S550 documentation',C);S.collection.objects.link(c);S.camera=c
c.location=(-141.9,-153.7,10.71);c.rotation_euler=(Vector((-137.21,-147.21,6.53))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='ORTHO';C.ortho_scale=10.8;C.clip_end=14
keep=('V002 |','S199 |','S317 |','S550 |')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S550 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  k=slot.material.name
  if k not in mats:
   m=slot.material.copy();m.diffuse_color=(*(.78*v+.065 for v in m.diffuse_color[:3]),1);mats[k]=m
  slot.link='OBJECT';slot.material=mats[k]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
