import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched western shore driftwood view');c=bpy.data.objects.new('Temporary S543 documentation',C);S.collection.objects.link(c);S.camera=c
c.location=(-286.60,-101.36,15.2);c.rotation_euler=(Vector((-274.76,-93.81,5.50))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='ORTHO';C.ortho_scale=13.8;C.clip_end=70
keep=('V002 | western headland','S360 |','S543 |','Open sea |','S514 |')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S543 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  k=slot.material.name
  if k not in mats:
   m=slot.material.copy();m.diffuse_color=((.378,.395,.328,1) if o.name.startswith('V002') else (.244,.381,.420,1) if o.name.startswith('Open sea') else (*(.78*v+.065 for v in m.diffuse_color[:3]),1));mats[k]=m
  slot.link='OBJECT';slot.material=mats[k]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
