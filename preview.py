import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched southeast scree fan camera');c=bpy.data.objects.new('Temporary S504 record view',C);S.collection.objects.link(c);S.camera=c
c.location=(105.2,-43.1,36.3);c.rotation_euler=(Vector((84.6,-21.8,20.8))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=29.5;C.clip_end=80
keep=('V008 | coastal rock','V010 | headland','Open sea |','S300 |','S314 |','S382 |','S484 |','S504 |','S292 |','S339 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S382 |') and 'Multi stem rowan' not in o.name and 'Root flare' not in o.name:o.hide_render=True;continue
 if o.name.startswith(('S484 |','S504 |')):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.split(' |')[0]);m=copies.get(key)
  if m is not None:slot.link='OBJECT';slot.material=m;continue
  m=slot.material.copy();copies[key]=m
  if o.name.startswith(('V008 |','V010 |')):t=(.318,.349,.267)
  elif o.name.startswith('Open sea |'):t=(.114,.279,.300)
  else:t=tuple(.76*v+.049 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
