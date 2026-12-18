import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary east coast inspection',bpy.data.cameras.new('Matched eastern slate pool lens'));S.collection.objects.link(c);S.camera=c
c.location=(133.2,6.0,15.7);c.rotation_euler=(Vector((111.57,17.85,1.25))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=24.0;c.data.clip_end=53
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s449 |'):continue
 if not n.startswith(('v008 | coastal rock','s363 |','s250 |','open sea |','broken coastal surf')):o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if 'open sea |' in n:t=(.146,.317,.379)
  elif 'coastal surf' in n:t=(.61,.73,.72)
  elif 'retained water' in n:t=(.218,.507,.485)
  elif 'v008 |' in n:t=(.328,.356,.339)
  else:t=tuple(.78*c+.076 for c in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=940;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
