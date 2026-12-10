"""S286: sculpt the cleared western hillside into two shale-backed benches."""
import bpy,sys,json,math,hashlib,struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
name='V002 | western headland with solid rock shore';t=s.objects[name];world=t.matrix_world.copy();inv=world.inverted()
def sig(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_get())
old={o.name:sig(o) for o in s.objects if o!=t};assert len(old)==13225
me=t.data;V=[world@v.co for v in me.vertices];F=[tuple(f.vertices) for f in me.polygons];mat=[f.material_index for f in me.polygons]
oldb=BVHTree.FromPolygons(V,F);down=Vector((0,0,-1))
def H(b,x,y):
 p,*_=b.ray_cast(Vector((x,y,70)),down,65);return p.z if p else None
def clamp(a):return max(0,min(1,a))
def smooth(a):
 a=clamp(a);return a*a*(3-2*a)
other=[]
for o in s.objects:
 if o==t or o.type!='MESH' or o.hide_render:continue
 b=[o.matrix_world@Vector(p) for p in o.bound_box]
 if min(v.x for v in b)>-211 or max(v.x for v in b)<-257 or min(v.y for v in b)>66 or max(v.y for v in b)<5:continue
 if o.name.startswith('S88') and o.name.endswith('wood'):
  root=min([o.matrix_world@v.co for v in o.data.vertices],key=lambda v:v.z)
  other.append((root.x,root.y))
mask=set()
def distances(x,y):
 a=x+234.;b=y-.34*a
 return a,b
def envelope(x,y):
 a,b=distances(x,y)
 return smooth((a+21)/11)*smooth((19-a)/10)*smooth((b-8)/11)*smooth((59-b)/10)
def feature(x,y):
 a,b=distances(x,y)
 amp=envelope(x,y)
 if not amp:return 0.
 # Each steep uphill step flattens gradually into a grassy landing.
 p=0.
 for k,h,skew in [(24.,3.4,1.30),(44.,2.95,-1.4)]:
  q=b-k-skew*math.sin(a/8)
  p+=h*(smooth((q+4.7)/5.3)-smooth((q+1.8)/14.5))-.96*math.exp(-((q+5.3)/3.4)**2)
 root_guard=min([math.hypot(x-a0,y-b0) for a0,b0 in other]+[100])
 return p*amp*smooth((root_guard-3.5)/4.0)
dv={}
for i,p in enumerate(V):
 x,y,z=p
 if z<17 or not envelope(x,y):continue
 g=H(oldb,x,y)
 if g is None or abs(g-z)>.005:continue
 h=feature(x,y)
 if abs(h)>.012:dv[i]=h
assert len(dv)>=35, len(dv)
for i,h in dv.items():
 p=V[i];me.vertices[i].co=inv@Vector((p.x,p.y,p.z+h))
me.update();bpy.context.view_layer.update()
W=[world@v.co for v in me.vertices]
assert all((w-v).length<.00001 for i,(v,w) in enumerate(zip(V,W)) if i not in dv)
assert all(abs(w.x-v.x)<.00004 and abs(w.y-v.y)<.00004 for v,w in zip(V,W))
assert [tuple(f.vertices) for f in me.polygons]==F
new=BVHTree.FromPolygons(W,F)
fields=[]
for label,color in [('turf at the shale shoulder',(.283,.319,.178)),('warm weathered shale',(.322,.302,.263)),('fresh grey shale step',(.265,.276,.273)),('lichen-dark return',(.206,.227,.171))]:
 m=bpy.data.materials.new('S286 | '+label);m.use_nodes=True;m.diffuse_color=(*color,1);m.roughness=.94
 n=m.node_tree.nodes;pr=n.get('Principled BSDF');pr.inputs['Roughness'].default_value=.94
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=6.5
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.15;ramp.color_ramp.elements[0].color=tuple(a*.49 for a in color)+(1,)
 ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=tuple(a*1.3 for a in color)+(1,)
 link=m.node_tree.links;link.new(noise.outputs['Fac'],ramp.inputs[0]);link.new(ramp.outputs[0],pr.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.19
 link.new(noise.outputs['Fac'],bump.inputs['Height']);link.new(bump.outputs['Normal'],pr.inputs['Normal'])
 fields.append(len(me.materials));me.materials.append(m)
counts=[0]*4
for f in me.polygons:
 if not any(i in dv for i in f.vertices):continue
 vs=[W[i] for i in f.vertices];x,y,z=(sum(v[i] for v in vs)/len(vs) for i in range(3))
 a,b=distances(x,y)
 trench=min(abs(b-24-1.30*math.sin(a/8)),abs(b-44+1.4*math.sin(a/8)))
 env=envelope(x,y)
 if env<.22:continue
 tilt=abs((vs[1]-vs[0]).cross(vs[2]-vs[0]).normalized().z)
 k=(2 if tilt<.84 else 1) if trench<3.85 and env>.44 else (3 if trench<5.2 and env>.5 else 0)
 f.material_index=fields[k];counts[k]+=1
assert sum(counts)>45 and min(counts)>3,counts
me.update()
vbound=[];meshchanged=[]
for i in range(66):
 for j in range(75):
  x=-265+i*.9;y=1+j*.9
  a,b=H(oldb,x,y),H(new,x,y)
  if a is None or b is None:continue
  value=b-a
  if envelope(x,y)==0 and (x<-256 or x>-214 or y<2 or y>70):
   assert abs(value)<.034,(x,y,a,b)
   vbound.append(value)
  if abs(value)>.05:meshchanged.append((x,y,value))
assert len(vbound)>460 and len(meshchanged)>700,(len(vbound),len(meshchanged))
roots=0
for x,y in other:
 for ox,oy in ((0,0),(.5,0),(0,.5),(-.5,0),(0,-.5)):
  a,b=H(oldb,x+ox,y+oy),H(new,x+ox,y+oy)
  if a is None or b is None:continue
  assert abs(a-b)<.035,(x,y,a,b)
  roots+=1
# Route samples far east of the edited landform and above unchanged native height.
routes=0
for x in range(-140,-84,3):
 for y in range(31,78,3):
  a,b=H(oldb,x,y),H(new,x,y)
  if a is None or b is None:continue
  assert abs(a-b)<.002;routes+=1
assert all(sig(s.objects[n])==v for n,v in old.items())
save=dict(stage='S286',unchanged_nonterrain_objects=len(old),vertices_total=len(V),vertical_changes=len(dv),changed_ground_probes=len(meshchanged),unchanged_outside_probes=len(vbound),unchanged_woodland_probes=roots,unchanged_route_probes=routes,rock_and_turf_faces=counts,terrain_change_m=[round(min(dv.values()),4),round(max(dv.values()),4)],landform_probes=[[round(x,4),round(y,4),round(H(new,x,y),5)] for x,y,k in sorted(meshchanged,key=lambda q:abs(q[2]),reverse=True)[:28]])
(out/'qa.json').write_text(json.dumps(save,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False)
print({k:v for k,v in save.items() if k!='landform_probes'})
