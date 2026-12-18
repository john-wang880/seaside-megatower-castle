import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('East cleft matched documentation');c=bpy.data.objects.new('Temporary stonefall camera',C);S.collection.objects.link(c);S.camera=c
c.location=(107.15,18.8,15.4);c.rotation_euler=(Vector((102.5,24.52,1.84))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=13.8;C.clip_end=27
keep=('V008 | coastal rock blades','V010 | headland','S363 |','S449 |','S250 |','S468 |','Open sea |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S468 |'):continue
 if o.name.startswith('Open sea |'):t=(.098,.227,.248)
 elif 'retained water' in o.name:t=(.150,.306,.302)
 elif o.name.startswith('V008 |'):t=(.274,.294,.277)
 elif 'second bedding' in o.name:t=(.290,.302,.259)
 elif 'jointed' in o.name:t=(.221,.250,.246)
 else:t=(.245,.267,.254)
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy();m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
