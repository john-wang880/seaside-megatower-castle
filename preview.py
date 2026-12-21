import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched western perch pools survey');c=bpy.data.objects.new('Temporary western pools orthographic camera',C);S.collection.objects.link(c);S.camera=c
c.location=(-292.6,-41.0,23.5);c.rotation_euler=(Vector((-271.8,-30.8,5.3))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=26.9;C.clip_end=100
keep=('V002 | western headland','Open sea |','S232 |','S496 |','S514 |','S536 |','Broken coastal surf')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S536 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.split(' |')[0]);m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.304,.346,.269) if key[1]=='V002' else (.118,.298,.322) if key[1]=='Open sea' else tuple(.82*v+.043 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
