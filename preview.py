import bpy,sys
from mathutils import Vector
s=bpy.context.scene;out=sys.argv[sys.argv.index('--')+1]
# Local cutaway excludes the shell and uses only visible bounded room objects.
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render:continue
 v=[o.matrix_world@Vector(p) for p in o.bound_box]
 if max(p.x for p in v)<16.5 or min(p.x for p in v)>23.5 or max(p.y for p in v)<42 or min(p.y for p in v)>49.6 or max(p.z for p in v)<28.99 or min(p.z for p in v)>32.1 or max(p.x for p in v)-min(p.x for p in v)>32:
  o.hide_render=True
c=bpy.data.cameras.new('Preview');o=bpy.data.objects.new('Preview',c);s.collection.objects.link(o);s.camera=o
o.location=(16.82,45.16,30.76);o.rotation_euler=(Vector((19.80,45.58,30.1))-o.location).to_track_quat('-Z','Y').to_euler()
c.lens=31;c.clip_start=.17;c.clip_end=20
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.studiolight_rotate_z=.4
s.display.shading.show_shadows=False;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.color_type='MATERIAL'
s.display.shading.background_type='WORLD';s.world.color=(.11,.124,.13)
s.render.resolution_x=1100;s.render.resolution_y=730;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=out
bpy.ops.render.render(write_still=True)
