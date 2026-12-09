"""S260. Graded marine terraces cut into the northwestern bluff."""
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

X0,X1=-279,-249
def profile(x,y,z):
 if not X0<x<X1 or not 12<y<69 or z<3.5:return 0,0
 u=(y-12)/57
 end=smooth(u/.17)*smooth((1-u)/.20)
 edge=smooth((x-X0)/6)*smooth((X1-x)/6)
 zs=[9.4+1.4*math.sin(4.2*u),15.9+1.6*math.sin(3.8*u+.3),22.6+1.8*math.sin(3.5*u+.4)]
 rez=[]
 for k,c in enumerate(zs):
  q=(z-c)/(2.7+.22*k)
  rez.append((1-q*q)**2 if abs(q)<1 else 0)
 depth=(2.40*rez[0]+2.95*rez[1]+2.62*rez[2])*end*edge
 return -depth,depth
def ray(points):
 out=[]
 for x,y in points:
  hit,p,*_=o.ray_cast(Vector((x,y,105)),Vector((0,0,-1)))
  out.append(None if not hit else p.z)
 return out
guard=[(x,y) for x in (-288,-284,-244,-240) for y in range(12,70,2)]+[(x,y) for x in range(-279,-249,2) for y in (3,6,74,78)]
inside=[(x,y) for x in range(-278,-249) for y in range(14,68)]
gb=ray(guard); pb=ray(inside)
changed=[]
for v in m.vertices:
 d,_=profile(*v.co)
 if abs(d)>1e-5:
  v.co.z+=d
  changed.append(v.index)
m.update(); bpy.context.view_layer.update()
changes=set(changed)
attr=m.attributes.new('S260_marine_terrace_exposure','FLOAT','POINT')
for i in changes:attr.data[i].value=smooth(profile(*raw[i])[1]/2.15)
copies={}
for face in m.polygons:
 if not any(i in changes and attr.data[i].value>.001 for i in face.vertices):continue
 src=mi[face.index]
 if src not in copies:
  mat=m.materials[src].copy();mat.name='S260 | Marine terrace over '+mat.name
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
assert fprint()==before_other and len(changed)>=60 and max(drops)>1.55
assert all((i is None and j is None) or (i is not None and j is not None and abs(i-j)<2e-4) for i,j in zip(ga,gb))
assert all(v.co==raw[v.index] for v in m.vertices if v.index not in changes)
assert all(v.co.x==raw[v.index].x and v.co.y==raw[v.index].y for v in m.vertices)
assert all(p.material_index==mi[p.index] for p in m.polygons if not any(i in changes for i in p.vertices))
stats=dict(stage='S260',changed_vertices=len(changed),surface_vertices=len(m.vertices),outside_probes_unchanged=len(guard),inside_probes=len(inside),deepest_cut_m=round(max(drops),3),unchanged_nonterrain_objects=len(others),bounds_xy=[-279,-249,12,69],cuts_by_height_m=[round(max((i-j for i,j in zip(pb,pa) if i is not None and j is not None and lo<i<hi),default=0),3) for lo,hi in ((7,12.6),(12.6,19),(19,26))], indices=changed)
assert min(stats['cuts_by_height_m'])>.8,stats
m['S260_changed_vertices']=len(changed)
(out/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print('S260 QA',{k:v for k,v in stats.items() if k!='indices'})

