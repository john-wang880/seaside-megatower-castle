import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary western transition comparison',bpy.data.cameras.new('Matched meadow link lens'));S.collection.objects.link(c);S.camera=c
c.location=(-177.1,-99.1,41.3);c.rotation_euler=(Vector((-148.5,-64.0,21.15))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=56;c.data.clip_end=100
R=((-181,-119),(-93,-40))
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s450 |'):continue
 Q=[o.matrix_world@Vector(v) for v in o.bound_box]
 if not n.startswith(('v002 | western headland','s436 |','s226 |','s268 |','s440 |','s429 |','s313 |','s113 |')) or any(max(p[i] for p in Q)<a or min(p[i] for p in Q)>b for i,(a,b) in enumerate(R)):o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if n.startswith('v002 |'):t=(.358,.392,.279)
  elif 'rock' in n or 'erratic' in n:t=(.355,.36,.329)
  else:t=tuple(.83*x+.045 for x in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1490;S.render.resolution_y=960;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
