"""S256. Two tideward gullies cut into the existing western headland mesh."""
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
X0,X1=-280,-251
def profile(x,y,z):
 u=(x-X0)/(X1-X0)
 if not 0<u<1 or not -118<y<-75 or z<1.3:return 0,0
 env=smooth(u/.22)*smooth((1-u)/.24)*smooth((z-1.3)/3.3)
 y1=-109+7.3*u+1.15*math.sin(5*u);y2=-86-5.7*u+.68*math.sin(6*u)
 q=[abs(y-y1)/(3.75-1.0*u),abs(y-y2)/(3.30-.8*u)]
 a,b=[(1-k*k)**2 if k<1 else 0 for k in q]
 depth = env*(2.65*a+2.25*b)*(0.88+.12*math.cos(12*u))
 banks=env*max([max(0,1-abs(k-1.12)/.5)**2 for k in q])*.48
 return -depth+banks,depth
def ray(points):
 vals=[]
 for x,y in points:
  hit,p,*_=o.ray_cast(Vector((x,y,110)),Vector((0,0,-1)))
  vals.append(None if not hit else float(p.z))
 return vals
control=[(x,y) for x in (-286,-283,-249,-243) for y in range(-118,-74,2)]+[(x,y) for x in range(-279,-250,2) for y in (-124,-120,-71,-67)]
cross=[(x,y) for x in range(-277,-251) for y in range(-114,-79)]
b=ray(control); p=ray(cross)
changed=[]
for v in m.vertices:
 x,y,z=v.co
 d,_=profile(x,y,z)
 if abs(d)>1e-5:
  v.co.z+=d
  changed.append(v.index)
m.update();bpy.context.view_layer.update()
changes=set(changed)
attr=m.attributes.new('S256_runnel_exposure','FLOAT','POINT')
for i in changes:
 attr.data[i].value=smooth(profile(*raw[i])[1]/2.35)
copies={}
for face in m.polygons:
 if not any(i in changes and attr.data[i].value>.001 for i in face.vertices):continue
 src=mi[face.index]
 if src not in copies:
  mat=m.materials[src].copy();mat.name='S256 | Schist exposure over '+mat.name
  mat.use_nodes=True
  n=mat.node_tree.nodes;ln=mat.node_tree.links
  outnode=next(i for i in n if i.type=='OUTPUT_MATERIAL' and i.is_active_output)
  original=outnode.inputs['Surface'].links[0].from_socket
  shader=n.new('ShaderNodeBsdfPrincipled')
  shader.inputs['Base Color'].default_value=(.14,.17,.16,1)
  shader.inputs['Roughness'].default_value=.84
  mask=n.new('ShaderNodeAttribute');mask.attribute_name=attr.name
  mix=n.new('ShaderNodeMixShader')
  ln.new(mask.outputs['Fac'],mix.inputs[0]);ln.new(original,mix.inputs[1])
  ln.new(shader.outputs[0],mix.inputs[2]);ln.new(mix.outputs[0],outnode.inputs['Surface'])
  copies[src]=len(m.materials);m.materials.append(mat)
 face.material_index=copies[src]
m.update();bpy.context.view_layer.update()
a=ray(control); q=ray(cross)
drops=[i-j for i,j in zip(p,q) if i is not None and j is not None]
assert before_other==fprint() and len(changed)>=35 and max(drops)>=1.15
assert all((i is None and j is None) or (i is not None and j is not None and abs(i-j)<2e-4) for i,j in zip(a,b))
assert all(v.co==raw[v.index] for v in m.vertices if v.index not in changes)
assert all(v.co.x==raw[v.index].x and v.co.y==raw[v.index].y for v in m.vertices)
assert all(p.material_index==mi[p.index] for p in m.polygons if not any(i in changes for i in p.vertices))
stats=dict(stage='S256',changed_vertices=len(changed),surface_vertices=len(m.vertices),material_faces=sum(p.material_index!=mi[p.index] for p in m.polygons),outside_probes_unchanged=len(control),inside_probes=len(cross),deepest_cut_m=round(max(drops),3),largest_bank_m=round(-min(drops),3),max_change_per_gully_m=[round(max(i-j for (x,y),i,j in zip(cross,p,q) if i is not None and j is not None and f(y)),3) for f in (lambda y:y<-98,lambda y:y>=-98)],unchanged_nonterrain_objects=len(others),xy_bounds=[X0,X1,-118,-75],indices=changed)
assert min(stats['max_change_per_gully_m'])>1.15
m['S256_changed_vertices']=len(changed);m['S256_western_gullies']=True
(out/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print('S256 QA', {k:v for k,v in stats.items() if k!='indices'})
