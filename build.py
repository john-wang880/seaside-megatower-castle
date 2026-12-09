"S270: two shallow northern upland peat swales."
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

def profile(x,y,z):
 if not -163<x<-132 or not 140<y<160 or not 29<z<49:return 0,0
 fade=smooth((x+163)/4.9)*smooth((-132-x)/4.1)*smooth((y-140)/3.8)*smooth((160-y)/4.2)*smooth((z-29)/4.0)
 a=(x+153.5)/6.4
 v=(y-147.5-.15*(x+153.5))/3.8
 b=(x+140.7)/5.1
 u=(y-152.4+.10*(x+140.7))/3.65
 west=math.exp(-(a*a+v*v))
 east=math.exp(-(b*b+u*u))
 spine=math.exp(-((x+147.25-.15*(y-149))/3.3)**2-((y-150)/5.5)**2)
 dd=fade*(-2.9*west-2.8*east+1.85*spine)
 return dd,max(0,-dd)
def ray(points):
 out=[]
 for x,y in points:
  hit,p,*_=o.ray_cast(Vector((x,y,105)),Vector((0,0,-1)))
  out.append(None if not hit else p.z)
 return out
guard=[(x,y) for x in (-171,-168,-127,-124) for y in range(138,162)]+[(x,y) for x in range(-163,-132) for y in (133,135,165,167)]
inside=[(-163+i*.5,140+j*.5) for i in range(63) for j in range(41)]
gb=ray(guard); pb=ray(inside)
changed=[]
for v in m.vertices:
 d,_=profile(*v.co)
 if abs(d)>.002:
  v.co.z+=d
  changed.append(v.index)
m.update(); bpy.context.view_layer.update()
changes=set(changed)
attr=m.attributes.new('S270_north_peat_swales','FLOAT','POINT')
for i in changes:attr.data[i].value=smooth(profile(*raw[i])[1]/1.45)
copies={}
for face in m.polygons:
 if not any(i in changes and attr.data[i].value>.001 for i in face.vertices):continue
 src=mi[face.index]
 if src not in copies:
  mat=m.materials[src].copy();mat.name='S270 | North peat over '+mat.name
  mat.use_nodes=True
  n=mat.node_tree.nodes;ln=mat.node_tree.links
  outnode=next(i for i in n if i.type=='OUTPUT_MATERIAL' and i.is_active_output)
  original=outnode.inputs['Surface'].links[0].from_socket
  shader=n.new('ShaderNodeBsdfPrincipled')
  shader.inputs['Base Color'].default_value=(.19,.24,.124,1)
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
print("LOCAL QA",len(changed),max(drops),min(drops),fprint()==before_other)
assert fprint()==before_other and len(changed)>=42 and max(drops)>2.05 and min(drops)<-.33
assert all((i is None and j is None) or (i is not None and j is not None and abs(i-j)<2e-4) for i,j in zip(ga,gb))
assert all(v.co==raw[v.index] for v in m.vertices if v.index not in changes)
assert all(v.co.x==raw[v.index].x and v.co.y==raw[v.index].y for v in m.vertices)
assert all(p.material_index==mi[p.index] for p in m.polygons if not any(i in changes for i in p.vertices))
stats=dict(stage='S270',changed_vertices=len(changed),surface_vertices=len(m.vertices),outside_probes_unchanged=len(guard),inside_probes=len(inside),deepest_cut_m=round(max(drops),3),highest_rib_m=round(-min(drops),3),unchanged_nonterrain_objects=len(others),bounds_xy=[-163,-132,140,160],indices=changed)
m['S270_changed_vertices']=len(changed)
assert all(29.<raw[i].z<49. for i in changed)
(out/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print('S270 QA',{k:v for k,v in stats.items() if k!='indices'})



