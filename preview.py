import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched sea arcade water set view');c=bpy.data.objects.new('Temporary S547 documentation',C);S.collection.objects.link(c);S.camera=c
c.location=(4.44,71.85,34.48);c.rotation_euler=(Vector((5.08,69.21,33.35))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='ORTHO';C.ortho_scale=3.24;C.clip_end=14
keep=('S90 | excavated V012 | terrace ledges','S106 |','S120 | Pointed','S387 |','S547 |')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S547 |'):continue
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
