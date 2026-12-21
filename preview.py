import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched north tower changeover record camera');c=bpy.data.objects.new('Temporary S540 record camera',C);S.collection.objects.link(c);S.camera=c
c.location=(36.76,58.02,47.63);c.rotation_euler=(Vector((34.50,56.02,46.62))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='PERSP';C.lens=33;C.clip_end=24
keep=('S91 | watch floor','S91 | relief partition south','S91 | east wall','S91 | watch south','S91 | north low','S91 | duty','S91 | locker','S91 | equipment locker','S128 |','S323 |','S259 |','S540 |')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S540 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  k=slot.material.name
  if k not in mats:
   m=slot.material.copy();m.diffuse_color=(*(.77*v+.071 for v in m.diffuse_color[:3]),1);mats[k]=m
  slot.link='OBJECT';slot.material=mats[k]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
