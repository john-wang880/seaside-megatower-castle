"""S262. Twin converging storm gullies cut into the northern sea bluff."""
import bpy,sys,math,json,hashlib,struct
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]); out.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene
o=bpy.data.objects['V002 | western headland with solid rock shore']
assert o.visible_get() and not o.hide_render
m=o.data
assert m.users==1
raw=[v.co.copy() for v in m.vertices]
mi=[p.material_index for p in m.polygons]
others={p.name:(tuple(p.matrix_world[i][j] for i in range(4) for j in range(4)),p.data.name if p.data else None) for p in sc.objects if p!=o}
def fprint():
 return hashlib.sha256(repr(sorted((p.name,tuple(p.matrix_world[i][j] for i in range(4) for j in range(4)),p.data.name if p.data else None) for p in sc.objects if p!=o)).encode()).hexdigest()
before_other=fprint()
def smooth(t):
 t=max(0,min(1,t))
 return t*t*(3-2*t)

X0,X1=-273,-236
def profile(x,y,z):
 if not X0<x<X1 or not 77<y<134 or z<3.1:return 0,0
 u=(x-X0)/(X1-X0)
 edge=smooth(u/.22)*smooth((1-u)/.22)*smooth((z-3.1)/3.5)
 y1=88+24*u+2.2*math.sin(6.1*u)
 y2=y1+15.0*smooth((u-.30)/.49)
 def trough(yc,w):return math.exp(-((y-yc)/w)**2)
 main=trough(y1,4.0+2*u)
 fork=trough(y2,3.85)*smooth((u-.25)/.27)
 cuts=max(3.95*main,3.50*fork)
 aperture=smooth((y-77)/4)*smooth((134-y)/4)
 return -cuts*edge*aperture,cuts*edge*aperture
def ray(points):
 out=[]
 for x,y in points:
  hit,p,*_=o.ray_cast(Vector((x,y,105)),Vector((0,0,-1)))
  out.append(None if not hit else p.z)
 return out
guard=[(x,y) for x in (-286,-282,-228,-224) for y in range(78,134,2)]+[(x,y) for x in range(-272,-236,2) for y in (64,69,143,148)]
inside=[(x,y) for x in range(-272,-236) for y in range(78,134)]
gb=ray(guard); pb=ray(inside)
changed=[]
for v in m.vertices:
 d,_=profile(*v.co)
 if abs(d)>.002:
  v.co.z+=d
  changed.append(v.index)
m.update(); bpy.context.view_layer.update()
changes=set(changed)
attr=m.attributes.new('S262_storm_gully_rock','FLOAT','POINT')
for i in changes:attr.data[i].value=smooth(profile(*raw[i])[1]/2.15)
copies={}
for face in m.polygons:
 if not any(i in changes and attr.data[i].value>.001 for i in face.vertices):continue
 src=mi[face.index]
 if src not in copies:
  mat=m.materials[src].copy();mat.name='S262 | Storm gully over '+mat.name
  mat.use_nodes=True
  n=mat.node_tree.nodes;ln=mat.node_tree.links
  outnode=next(i for i in n if i.type=='OUTPUT_MATERIAL' and i.is_active_output)
  original=outnode.inputs['Surface'].links[0].from_socket
  shader=n.new('ShaderNodeBsdfPrincipled')
  shader.inputs['Base Color'].default_value=(.23,.27,.28,1)
  shader.inputs['Roughness'].default_value=.84
  mask=n.new('ShaderNodeAttribute');mask.attribute_name=attr.name
  mix=n.new('ShaderNodeMixShader')
  ln.new(mask.outputs['Fac'],mix.inputs[0]);ln.new(original,mix.inputs[1])
  ln.new(shader.outputs[0],mix.inputs[2]);ln.new(mix.outputs[0],outnode.inputs['Surface'])
  copies[src]=len(m.materials);m.materials.append(mat)
 face.material_index=copies[src]
m.update();bpy.context.view_layer.update()

ga=ray(guard); pa=ray(inside)
drops=[i-j for i,j in zip(pb,pa) if i is not None and j is not None]
assert fprint()==before_other and len(changed)>=60 and max(drops)>2.40
assert all((i is None and j is None) or (i is not None and j is not None and abs(i-j)<2e-4) for i,j in zip(ga,gb))
assert all(v.co==raw[v.index] for v in m.vertices if v.index not in changes)
assert all(v.co.x==raw[v.index].x and v.co.y==raw[v.index].y for v in m.vertices)
assert all(p.material_index==mi[p.index] for p in m.polygons if not any(i in changes for i in p.vertices))
stats=dict(stage='S262',changed_vertices=len(changed),surface_vertices=len(m.vertices),outside_probes_unchanged=len(guard),inside_probes=len(inside),deepest_cut_m=round(max(drops),3),unchanged_nonterrain_objects=len(others),bounds_xy=[-273,-236,77,134],cuts_by_height_m=[round(max((i-j for i,j in zip(pb,pa) if i is not None and j is not None and lo<i<hi),default=0),3) for lo,hi in ((5,14),(14,26),(26,36))], indices=changed)
assert min(stats['cuts_by_height_m'])>.8,stats
m['S262_changed_vertices']=len(changed)
(out/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print('S262 QA',{k:v for k,v in stats.items() if k!='indices'})


