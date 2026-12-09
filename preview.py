"""Same-camera detail of kitchen counter, in its existing storage context."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene; args=sys.argv[sys.argv.index('--')+1:]
for o in s.objects:
 n=o.name
 keep=n.startswith(('S194 |','S141 |','S261 |','S89 | north wing continuous floor','S89 | kitchen and dining floor border','S89 | east domestic interior lining'))
 if not keep and o.type in ('MESH','SURFACE','CURVE','FONT','LIGHT','VOLUME'):
  o.hide_render=True
def target(o,x):
 o.rotation_euler=(Vector(x)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,at,to,w,size,col):
 l=bpy.data.lights.new(n,'AREA');l.energy=w;l.shape='DISK';l.size=size;l.color=col
 o=bpy.data.objects.new(n,l);s.collection.objects.link(o);o.location=at;target(o,to)
light('Soft west key',(27.5,46,34.1),(31,48,29.8),1100,4,(1,.85,.70))
light('Soft north fill',(29.5,52,32.3),(31,48,30.2),720,3.0,(.64,.80,1.0))
light('Face fill',(26.5,48.1,30.8),(31,48,29.9),220,3.1,(1,.95,.88))
cam=bpy.data.cameras.new('Preview');ob=bpy.data.objects.new('Preview',cam);s.collection.objects.link(ob)
ob.location=(25.0,46.0,33.0);target(ob,(30.95,48.04,30.02));cam.type='ORTHO';cam.ortho_scale=5.6;s.camera=ob
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=True
s.use_nodes=False;s.render.resolution_x=1064;s.render.resolution_y=710;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=args[0]
bpy.ops.render.render(write_still=True)
