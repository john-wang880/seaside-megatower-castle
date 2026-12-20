import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched family harp music corner');c=bpy.data.objects.new('Temporary family harp record',C);S.collection.objects.link(c);S.camera=c
c.location=(15.97,46.52,31.48);c.rotation_euler=(Vector((14.15,42.91,30.075))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=4.22;C.clip_end=10
keep=('S89 | family sitting room floor border','S89 | north wing continuous floor','S89 | window side settee','S94 | excavated S89 | south domestic interior lining','S149 |','S189 |','S263 |','S463 | window cover 1','S497 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S497 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.split(' |')[0]);m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*(tuple(.81*v+.051 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
