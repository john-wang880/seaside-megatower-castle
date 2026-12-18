import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary refectory tray comparison',bpy.data.cameras.new('Matched refectory dry shelf'));S.collection.objects.link(c);S.camera=c
c.location=(28.46,50.81,31.48);c.rotation_euler=(Vector((31.57,52.31,30.43))-c.location).to_track_quat('-Z','Y').to_euler()
c.data.type='ORTHO';c.data.ortho_scale=2.79;c.data.clip_end=4.1
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s451 |'):continue
 if not n.startswith('s395 |'):o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy();m.diffuse_color=(*(0.79*x+.045 for x in m.diffuse_color[:3]),1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1430;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
