import bpy,sys
from mathutils import Vector
p=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
for o in bpy.data.objects:
 o.hide_render=not o.name.startswith(('S92 |','S271 |'))
 if 'excavated ' in o.name:o.hide_render=True
# Viewing from the south-west aisle toward the tall east window.
c=bpy.data.cameras.new('Preview'); o=bpy.data.objects.new('Preview',c); s.collection.objects.link(o)
o.location=(46.95,53.82,46.91);o.rotation_euler=(Vector((47.39,56.10,48.60))-o.location).to_track_quat('-Z','Y').to_euler();c.lens=17;c.clip_start=.08;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.studiolight_rotate_z=.4
s.display.shading.show_shadows=False;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.color_type='MATERIAL'
s.display.shading.background_type='WORLD';s.world.color=(.13,.12,.12)
s.render.resolution_x=1100;s.render.resolution_y=700;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=p
bpy.ops.render.render(write_still=True)
