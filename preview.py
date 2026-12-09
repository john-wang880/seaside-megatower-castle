import bpy,sys
from mathutils import Vector
s=bpy.context.scene;terrain=bpy.data.objects['V002 | western headland with solid rock shore']
for o in s.objects:
 o.hide_render=o!=terrain and not o.name.startswith(('S129 |','S268 |','S258 |','S216 |','S104 |'))
for i,m in enumerate(terrain.data.materials):
 if m and not m.name.startswith('S264 |'):
  rgb=[(.39,.46,.26),(.40,.44,.29),(.33,.39,.27),(.41,.46,.28),(.39,.45,.33)]
  m.diffuse_color=(*rgb[i%len(rgb)],1)
camera=bpy.data.cameras.new('Woodland study');o=bpy.data.objects.new('Woodland study',camera);s.collection.objects.link(o);o.location=(-217,-131,51)
o.rotation_euler=(Vector((-165,-84,18))-o.location).to_track_quat('-Z','Y').to_euler();camera.type='ORTHO';camera.ortho_scale=73;camera.clip_end=240;s.camera=o
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading;d.light='STUDIO';d.studiolight_rotate_z=.39;d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.show_object_outline=False;d.background_type='WORLD';s.world.color=(.13,.18,.20)
s.render.resolution_x=1152;s.render.resolution_y=740;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
