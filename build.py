"""S176: dry rock stair and overlook toward the southwest tidal shelf."""
import bpy, bmesh, math, json, sys, hashlib
from array import array
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
S=bpy.context.scene
def snapshot():
 caches={}; states={}
 for o in bpy.data.objects:
  d=None
  if o.type=='MESH':
   m=o.data
   if m.name not in caches:
    h=hashlib.sha256()
    for fields,param,typ,n in [(m.vertices,'co','f',3),(m.loops,'vertex_index','i',1),(m.polygons,'loop_total','i',1),(m.polygons,'material_index','i',1)]:
     vec=array(typ,[0])*(len(fields)*n);fields.foreach_get(param,vec);h.update(vec)
    h.update(repr([x.name if x else None for x in m.materials]).encode())
    caches[m.name]=h.hexdigest()
   d=caches[m.name]
  states[o.name]=[o.type,[list(r) for r in o.matrix_world],o.hide_viewport,o.hide_render,o.hide_get(),sorted(c.name for c in o.users_collection),d]
 return states

bpy.context.view_layer.update()
before=snapshot()
G=bpy.data.objects['V002 | western headland with solid rock shore']
D=bpy.context.evaluated_depsgraph_get()
bvh=BVHTree.FromObject(G,D)
gi=G.matrix_world.inverted()
assert all(abs(G.matrix_world[i][j]-(1 if i==j else 0))<1e-7 for i in range(4) for j in range(4))
origin=Vector((-142,-163.3))
f=Vector((9.1,5.4)).normalized()
r=Vector((-f.y,f.x))
def xy(t,w):return origin+t*f+w*r
def ground(t,w):
 p=xy(t,w); q,_,_,_=bvh.ray_cast(Vector((*p,30)),Vector((0,0,-1)),60)
 assert q is not None,(t,w)
 return q.z
def sample_ground(t0,t1,w0,w1):
 return [ground(t0+(t1-t0)*i/8,w0+(w1-w0)*j/10) for i in range(9) for j in range(11)]

C=bpy.data.collections.new('S176 | Southwest tidal overlook and dry slate stair')
S.collection.children.link(C)
def mat(name,col,rough):
 m=bpy.data.materials.new('S176 | '+name);m.diffuse_color=(*col,1);m.use_nodes=True
 nd=m.node_tree.nodes; lk=m.node_tree.links; p=nd.get('Principled BSDF');p.inputs['Roughness'].default_value=rough
 tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=4.0;tex.inputs['Detail'].default_value=3.0
 ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*(v*.65 for v in col),1);ramp.color_ramp.elements[1].color=(*(v*1.22 for v in col),1)
 bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.043
 lk.new(tex.outputs['Fac'],ramp.inputs['Fac']);lk.new(ramp.outputs['Color'],p.inputs['Base Color']);lk.new(tex.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],p.inputs['Normal'])
 return m
tread1=mat('Old blue grey slate, worn at tread',(.22,.26,.27),.83)
tread2=mat('Cool mottled slate',(.19,.225,.235),.83)
tread3=mat('Dry slate with pale bedding',(.25,.275,.275),.84)
base=mat('Rough weathered retaining stone',(.125,.147,.159),.87)
coping=mat('Light worn stone caps',(.275,.291,.28),.84)
allnew=[]
def box(name,t0,t1,w0,w1,z,bot,ma,ch=.04,gradient=None):
 ch=min(ch,(t1-t0)*.22,(w1-w0)*.22)
 u=[(t0+ch,w0),(t1-ch,w0),(t1,w0+ch),(t1,w1-ch),(t1-ch,w1),(t0+ch,w1),(t0,w1-ch),(t0,w0+ch)]
 assert z>bot+.05
 vs=[]
 for i in range(2):
  for t,w in u:
   zz=(bot if not i else z+(gradient(t,w) if gradient else 0))
   vs.append((*xy(t,w),zz))
 faces=[tuple(reversed(range(8))),tuple(range(8,16))]+[(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)]
 data=bpy.data.meshes.new('S176 | '+name);data.from_pydata(vs,[],faces);data.materials.append(ma)
 bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 bm.to_mesh(data);bm.free()
 ob=bpy.data.objects.new(data.name,data);C.objects.link(ob);allnew.append(ob.name)

W=1.10; T=10.55; N=23; step=T/N; dz=.175
# Exact stone caps follow the surveyed rise; the profile never goes down going uphill.
raw=[max(sample_ground(step*i,step*(i+1),-W,W))+.05 for i in range(N)]
raw[0]=max(raw[0],max(sample_ground(-2.8,0,-1.50,1.50))+.055)
heights=[max(raw[j]-dz*max(0,j-i) for j in range(N)) for i in range(N)]
assert all(-1e-6<=q-p<=dz+1e-6 for p,q in zip(heights,heights[1:]))
for i,z in enumerate(heights):
 a,b=step*i,step*(i+1)
 # Interlock each solid with the original slope; the embedded foundation stays below its lowest contact.
 for k,(lo,hi) in enumerate([(-W,-.18),(-.18,W)] if i%2==0 else [(-W,.22),(.22,W)]):
  inset=.006 if k else 0
  low=min(sample_ground(a,b,lo,hi))-.30
  box(f'Stair course {i+1:02d}, slab {k+1}',a,b,lo+inset,hi-inset,z,low,[tread1,tread2,tread3][(i*2+k)%3],.017)

land=heights[0]-.008
box('Stone retaining body under viewing platform',-2.8,.008,-1.50,1.50,land-.085,min(sample_ground(-2.8,0,-1.50,1.50))-.58,base,.13)
for i,(a,b) in enumerate([(-2.83,-1.93),(-1.92,-.97),(-.96,.015)]):
 for j,(lo,hi) in enumerate([(-1.53,-.52),(-.51,.62),(.63,1.53)]):
  box(f'Viewing deck paving {i+1}–{j+1}',a,b,lo,hi,land,land-.18,[tread1,tread2,tread3][(j+i*2)%3],.035)
# Stone parapet encloses the three exposed ends but leaves a 2.2 m approach.
for a,b,lo,hi,name in [(-2.84,-2.44,-1.53,1.53,'Seaward end'),(-2.51,-.12,-1.53,-1.18,'West return'),(-2.51,-.12,1.18,1.53,'East return')]:
 for k in range(3):
  z=land+(k+1)*.274
  box(f'{name} parapet course {k+1}',a+.015*k,b-.015*k,lo+.012*k,hi-.012*k,z,z-.285,base if k%2 else tread2,.05)
 box(f'{name} broad rain-shedding coping',a-.035,b+.035,lo-.038,hi+.038,land+1.00,land+.805,coping,.064)
# Raised edge markers continue up the steeper lower flight, staggered with the tread joints.
for side in (-1,1):
 for i in range(0,11,2):
  a=step*i-.012; b=step*(i+2)-.014
  mid=(1.21 if side>0 else -1.21)
  zz=heights[i+1]+.24
  box(f'Lower flight retaining curb {side:+d} / {i+1:02d}',a,b,mid-.125,mid+.125,zz,min(sample_ground(a,b,mid-.125,mid+.125))-.32,tread2,.034)
# A gently sloping transition rather than a disconnected upper riser.
a=T-.006;b=T+1.14
edge0=ground(b,-W)+.045;edge1=ground(b,W)+.045
up=(edge0+edge1)/2
assert max(abs(z-heights[-1]) for z in (edge0,edge1))<=.19,(edge0,edge1,heights[-1])
box('Meadow entry transition slab',a,b,-W,W,heights[-1],min(sample_ground(a,b,-W,W))-.24,tread1,.031,
 lambda t,w:(edge0+(edge1-edge0)*(w+W)/(2*W)-heights[-1])*(t-a)/(b-a))
bpy.context.view_layer.update()
D=bpy.context.evaluated_depsgraph_get()
# New-object ray QA does not depend on unrelated invisible proxy geometry.
objects=[(bpy.data.objects[n],BVHTree.FromObject(bpy.data.objects[n],D)) for n in allnew]
def top(t,w):
 p=Vector((*xy(t,w),20))
 hits=[(h.z,o.name) for o,tr in objects if (h:=tr.ray_cast(p,Vector((0,0,-1)),25)[0]) is not None]
 return max(hits,default=(-100,''))
walk=0
for i,z in enumerate(heights):
 for u in (.1,.37,.63,.9):
  for w in (-.89,-.64,-.37,-.05,.08,.38,.64,.89):
   t=step*(i+u); h,n=top(t,w)
   assert 'Stair course' in n and abs(h-z)<.0002 and h>=ground(t,w)-.001,(i,t,w,h,n,ground(t,w))
   walk+=1
for t in (-2.35,-2.10,-1.81,-1.46,-1.06,-.75,-.4,-.12):
 for w in (-1,-.70,-.34,-.05,.25,.50,.8,1):
  h,n=top(t,w)
  assert 'Viewing deck' in n and abs(h-land)<.0002 and h>=ground(t,w)-.001,(t,w,h,n,ground(t,w))
  walk+=1
for t,w in [(-2.68,0),(-2.68,.8),(-2.68,-.8),(-2,1.37),(-1.6,-1.37),(-.6,1.37),(-.6,-1.37)]:
 h,n=top(t,w);assert 'coping' in n and h-land>.98,(t,w,h,n)
for w in (-.9,-.52,0,.52,.90):
 h,n=top(b-.05,w);g=ground(b+.04,w)
 assert abs(h-g)<.14,(w,h,g)
new=snapshot()
assert all(new.get(k)==v for k,v in before.items())
audit={'stage':'S176','objects_existing_unchanged':len(before),'new_closed_objects':len(allnew),'tread_and_deck_checks':walk,'parapet_checks':7,'meadow_transition_checks':5,'width_m':2.2,'flight_length_m':T,'horizontal_tread_m':step,'height_at_ends':[round(land,3),round(up,3)],'highest_riser_m':round(max(q-p for p,q in zip(heights,heights[1:])),4),'same_state_fingerprint':hashlib.sha256(json.dumps(new,sort_keys=True).encode()).hexdigest()}
(out/'qa.json').write_text(json.dumps(audit,indent=2)+'\n')
print(audit,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
