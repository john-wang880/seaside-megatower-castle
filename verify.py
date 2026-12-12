"""Independently reopen the confirmed scene and check top exposure and anchor points."""
import bpy,bmesh,json,sys
from mathutils import Vector as V
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
inp,out=sys.argv[sys.argv.index('--')+1:]
a=json.load(open(inp));prefix='S337 | '
def ray(x,y,z=43):
 h,p,_,_,o,_=s.ray_cast(d,V((x,y,z)),V((0,0,-1)),distance=65)
 return (o.name,round(p.z,5)) if h else (None,None)
def sample_count(n):return len([o for o in s.objects if o.name.startswith(n)])
anchored=0;visible=[];before=[]
for n in a['probes']:
 o=s.objects[n['name']]
 assert o.type=='MESH' and len(o.data.vertices)==73
 bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.001
 bm.free()
 assert len(n['foot'])==12
 for k,(x,y,g,z) in enumerate(n['foot']):
  v=o.matrix_world@o.data.vertices[k].co
  assert abs(v.x-x)<.00002 and abs(v.y-y)<.00002 and abs(v.z-z)<.00002
  assert .29<=g-v.z<=.70
  anchored+=1
 h=[]
 for x,y,g in n['samples']:
  hit,z=ray(x,y)
  h.append(round(z-g,4) if hit and hit.startswith(prefix) else None)
 visible.append((n['name'],h))
for x,y,o,z in a['guard_band']:
 obs=ray(x,y,51)
 assert obs==(o,z),(x,y,obs,o,z)
 before.append(obs)
vb=[(n,sum(q is not None and q>.20 for q in h)) for n,h in visible]
ribs=[h for n,h in vb if 'Bedrock rib' in n]; assert len(ribs)==9 and min(ribs)>=3,ribs
overview=dict(total_scene_objects=len(s.objects),new_meshes=sample_count(prefix),seated_lower_ring_vertices=anchored,preserved_upper_approach_samples=len(before),major_bedrock_ribs=len(ribs),major_rib_minimum_visible_samples=min(ribs),talus_meshes=sample_count(prefix+'Lower fracture talus'),maximum_sampled_raise_m=max(q for _,h in visible for q in h if q is not None),top_exposure=visible)
assert overview['new_meshes']==a['added_meshes']
json.dump(overview,open(out,'w'),indent=2,sort_keys=True)
print({k:v for k,v in overview.items() if k!='top_exposure'})
