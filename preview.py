import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched view into the north watch reveals');c=bpy.data.objects.new('Temporary S527 watch reveal camera',C);S.collection.objects.link(c);S.camera=c
c.location=(37.55,55.62,48.26);c.rotation_euler=(Vector((37.53,61.56,47.46))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='PERSP';C.lens=42;C.clip_end=45
if 'S527 right leaf angle' in S:
 S['S527 right leaf angle']=0.;S['S527 left leaf angle']=87.;S.update_tag();bpy.context.view_layer.update()
mats={}
prefix=('S91 | north low wall','S91 | north upper wall','S91 | north pier lining','S91 | watch floor','S91 | window 1 ','S91 | window 2 ','S198 | Bay 1 ','S198 | Bay 2 ','S259 |','S299 |','S527 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(prefix):o.hide_render=True;continue
 if o.name.startswith('S527 |'):continue
 if o.name.startswith('S91 | window') and 'glass' in o.name:
  o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  typ=0 if o.name.startswith(('S91 | north','S91 | window')) else 1
  key=(slot.material.name,typ)
  if key not in mats:
   m=slot.material.copy()
   if typ==0 and sum(m.diffuse_color[:3])>2.22:m.diffuse_color=(.585,.549,.471,1)
   else:m.diffuse_color=(*[.81*v+.06 for v in m.diffuse_color[:3]],1)
   mats[key]=m
  slot.link='OBJECT';slot.material=mats[key]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1320;S.render.resolution_y=940;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
