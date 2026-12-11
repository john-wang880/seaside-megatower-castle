import bpy,sys
from mathutils import Vector
s=bpy.context.scene
d=bpy.data.cameras.new('QA comparison')
o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(21.78,38.67,30.50);o.rotation_euler=(Vector((21.82,41.23,31.05))-o.location).to_track_quat('-Z','Y').to_euler()
d.lens=19;d.clip_start=.06;s.camera=o
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.background_type='WORLD';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_specular_highlight=True
s.render.resolution_percentage=100;s.render.resolution_x=990;s.render.resolution_y=645;s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
