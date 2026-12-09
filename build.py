"""S264. Scalloped west bight with flanking native rock ribs."""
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

X0,X1=-279,-241
def profile(x,y,z):
 if not X0<x<X1 or not -72<y<-4 or z<1.7:return 0,0
 u=(x-X0)/(X1-X0)
 aperture=smooth((y+72)/9)*smooth((-4-y)/9)
 edge=smooth(u/.18)*smooth((1-u)/.24)*smooth((z-1.7)/3)
 yc=-39+5*(u-.38)+1.8*math.sin(4*u)
 bowl=math.exp(-((y-yc)/(13-4*u))**2)*math.exp(-((u-.43)/.43)**2)
 shoulder0=math.exp(-((y-yc+16)/5.4)**2)*math.exp(-((u-.39)/.32)**2)
 shoulder1=math.exp(-((y-yc-15)/6.7)**2)*math.exp(-((u-.47)/.30)**2)
 delta=aperture*edge*(-5.0*bowl+2.35*shoulder0+2.65*shoulder1)
 return delta,abs(delta)
def ray(points):
 out=[]
 for x,y in points:
  hit,p,*_=o.ray_cast(Vector((x,y,105)),Vector((0,0,-1)))
  out.append(None if not hit else p.z)
 return out
guard=[(x,y) for x in (-287,-284,-235,-231) for y in range(-73,-3,2)]+[(x,y) for x in range(-278,-240,2) for y in (-80,-76,1,5)]
inside=[(x,y) for x in range(-278,-241) for y in range(-71,-4)]
gb=ray(guard); pb=ray(inside)
changed=[]
for v in m.vertices:
 d,_=profile(*v.co)
 if abs(d)>.002:
  v.co.z+=d
  changed.append(v.index)
m.update(); bpy.context.view_layer.update()
changes=set(changed)
attr=m.attributes.new('S264_west_bight_bedding','FLOAT','POINT')
for i in changes:attr.data[i].value=smooth(profile(*raw[i])[1]/2.15)
copies={}
for face in m.polygons:
 if not any(i in changes and attr.data[i].value>.001 for i in face.vertices):continue
 src=mi[face.index]
 if src not in copies:
  mat=m.materials[src].copy();mat.name='S264 | West bight over '+mat.name
  mat.use_nodes=True
  n=mat.node_tree.nodes;ln=mat.node_tree.links
  outnode=next(i for i in n if i.type=='OUTPUT_MATERIAL' and i.is_active_output)
  original=outnode.inputs['Surface'].links[0].from_socket
  shader=n.new('ShaderNodeBsdfPrincipled')
  shader.inputs['Base Color'].default_value=(.42,.35,.29,1)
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
assert fprint()==before_other and len(changed)>=90 and max(drops)>3.0 and min(drops)<-1.25
assert all((i is None and j is None) or (i is not None and j is not None and abs(i-j)<2e-4) for i,j in zip(ga,gb))
assert all(v.co==raw[v.index] for v in m.vertices if v.index not in changes)
assert all(v.co.x==raw[v.index].x and v.co.y==raw[v.index].y for v in m.vertices)
assert all(p.material_index==mi[p.index] for p in m.polygons if not any(i in changes for i in p.vertices))
stats=dict(stage='S264',changed_vertices=len(changed),surface_vertices=len(m.vertices),outside_probes_unchanged=len(guard),inside_probes=len(inside),deepest_cut_m=round(max(drops),3),highest_rib_m=round(-min(drops),3),unchanged_nonterrain_objects=len(others),bounds_xy=[-279,-241,-72,-4],indices=changed)
m['S264_changed_vertices']=len(changed)
(out/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print('S264 QA',{k:v for k,v in stats.items() if k!='indices'})


