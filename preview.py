import bpy,sys,re
from mathutils import Vector
s=bpy.context.scene
for o in s.objects:
 o.hide_render=not (o.name.startswith(('S269 |','S95 | service passage ','S95 | receiving portal ','S95 | entrance service passage floor')) or o.name.startswith('S215 | receiving groin vault and portal east portal ') or bool(re.match(r'S201 [|] (Set stone|Ground-bearing bedding row) 0[0-8]',o.name)))
 if o.name=='S95 | service passage ceiling':o.hide_render=True
camd=bpy.data.cameras.new('Jamb study'); cam=bpy.data.objects.new('Jamb study',camd);s.collection.objects.link(cam)
cam.location=(10.5,34.8,30.74);cam.rotation_euler=(Vector((7.23,36.24,30.25))-cam.location).to_track_quat('-Z','Y').to_euler();camd.type='ORTHO';camd.ortho_scale=3.75;camd.clip_end=22;s.camera=cam
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading;d.light='STUDIO';d.studiolight_rotate_z=.48;d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.show_object_outline=False;d.background_type='WORLD';s.world.color=(.12,.15,.17)
s.render.resolution_x=1050;s.render.resolution_y=970;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
