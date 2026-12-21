import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched tower stair floor cutaway');c=bpy.data.objects.new('Temporary S525 stair record view',C);S.collection.objects.link(c);S.camera=c
c.location=(49.3,43.6,58.6);c.rotation_euler=(Vector((42.31,54.72,43.54))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='ORTHO';C.ortho_scale=11.0;C.clip_end=47
keep=('flight 1 monolithic','flight 2 monolithic','turn landing','lower landing','upper landing','turn west wall','flight 1 wall lining 40.','lower north landing wall','upper north landing wall','turn south continuous handrail','flight 1 handrail','flight 2 handrail')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if o.name.startswith('S525 |'):continue
 if not (o.name.startswith('S91 |') and o.name[6:].lstrip().startswith(keep) and 'ceiling' not in o.name):
  o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  old=slot.material.name
  if old not in mats:
   m=slot.material.copy();m.diffuse_color=(*[.79*v+.065 for v in m.diffuse_color[:3]],1);mats[old]=m
  slot.link='OBJECT';slot.material=mats[old]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=880;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
