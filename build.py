"""S266. Oblique bedrock ledges on the east headland's lower face."""
import bpy,sys,math,json,hashlib,struct
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]); out.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene
o=bpy.data.objects['V010 | headland with local stair-edge clearance']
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

def profile(x,y,z):
 if not 86.0<x<100.5 or not -26<y<11 or z<1.4 or z>22:return 0,0
 u=(y+26)/37
 side=smooth(u/.16)*smooth((1-u)/.16)
 edge=smooth((x-86)/2.7)*smooth((100.5-x)/2.7)*smooth((z-1.4)/3)*smooth((22-z)/3.8)
 xline=90.45+0.155*(y+12)+0.48*math.sin(5.0*u)
 t=x-xline
 # Removing the shallower rock beds accentuates two oblique, weathered
 # beds separated by a narrow recess. Their tips blend into the old cliff.
 retreat=-3.3*math.exp(-((t-.95)/1.04)**2)-2.25*math.exp(-((t-4.32)/.95)**2)
 bedding=2.35*math.exp(-((t+.46)/1.15)**2)+1.76*math.exp(-((t-2.77)/1.13)**2)
 d=side*edge*(retreat+bedding)
 return d,abs(d)
def ray(points):
 out=[]
 for x,y in points:
  hit,p,*_=o.ray_cast(Vector((x,y,105)),Vector((0,0,-1)))
  out.append(None if not hit else p.z)
 return out
guard=[(x,y) for x in (82,84,102,104) for y in range(-27,12)]+[(x,y) for x in range(85,102) for y in (-31,-29,13,16)]
inside=[(86+i*.4,-26+j*.4) for i in range(37) for j in range(94)]
gb=ray(guard); pb=ray(inside)
changed=[]
for v in m.vertices:
 d,_=profile(*v.co)
 if abs(d)>.002:
  v.co.z+=d
  changed.append(v.index)
m.update(); bpy.context.view_layer.update()
changes=set(changed)
attr=m.attributes.new('S266_east_fan_exposure','FLOAT','POINT')
for i in changes:attr.data[i].value=smooth(profile(*raw[i])[1]/1.9)
copies={}
for face in m.polygons:
 if not any(i in changes and attr.data[i].value>.001 for i in face.vertices):continue
 src=mi[face.index]
 if src not in copies:
  mat=m.materials[src].copy();mat.name='S266 | East fan over '+mat.name
  mat.use_nodes=True
  n=mat.node_tree.nodes;ln=mat.node_tree.links
  outnode=next(i for i in n if i.type=='OUTPUT_MATERIAL' and i.is_active_output)
  original=outnode.inputs['Surface'].links[0].from_socket
  shader=n.new('ShaderNodeBsdfPrincipled')
  shader.inputs['Base Color'].default_value=(.41,.31,.25,1)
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
assert fprint()==before_other and len(changed)>=60 and max(drops)>1.70 and min(drops)<-1.20
assert all((i is None and j is None) or (i is not None and j is not None and abs(i-j)<2e-4) for i,j in zip(ga,gb))
assert all(v.co==raw[v.index] for v in m.vertices if v.index not in changes)
assert all(v.co.x==raw[v.index].x and v.co.y==raw[v.index].y for v in m.vertices)
assert all(p.material_index==mi[p.index] for p in m.polygons if not any(i in changes for i in p.vertices))
stats=dict(stage='S266',changed_vertices=len(changed),surface_vertices=len(m.vertices),outside_probes_unchanged=len(guard),inside_probes=len(inside),deepest_cut_m=round(max(drops),3),highest_rib_m=round(-min(drops),3),unchanged_nonterrain_objects=len(others),bounds_xy=[86,100.5,-26,11],indices=changed)
m['S266_changed_vertices']=len(changed)
(out/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print('S266 QA',{k:v for k,v in stats.items() if k!='indices'})



