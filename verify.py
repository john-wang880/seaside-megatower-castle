"""S338 independent door-and-stair envelope tests."""
import sys,bpy,bmesh,json
from mathutils import Vector as V
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
mode,out=sys.argv[sys.argv.index('--')+1:]
def grid(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)]
def r(x,y,z,dd,dist):
 ok,p,_,_,o,_=s.ray_cast(d,V((x,y,z)),V(dd),distance=dist)
 return [o.name,*[round(v,5) for v in p]] if ok else None
unchanged=[]; opening=[];mount=[];decor=[]
for x in grid(37.25,43.72,29):
 for y in grid(58.123,59.51,17):
  f=r(x,y,47.94,(0,0,-1),2.4)
  assert f and 45.58<f[3]<45.82,(x,y,f)
  u=r(x,y,f[3]+.02,(0,0,1),2.61)
  if u:assert not u[0].startswith('S338 | '),(x,y,u)
  unchanged.append([f,u])
for y in grid(58.108,59.692,31):
 for z in grid(45.85,48.487,19):
  a=r(39.38,y,z,(1,0,0),.84)
  assert a is None,(y,z,a)
  opening.append(a)
for lo,hi in [(57.84,58.05),(59.75,59.96)]:
 for y in grid(lo,hi,7):
  for z in [46.1,46.46,46.74,47.1,47.64,48.14,48.41]:
   a=r(39.35,y,z,(1,0,0),1.5)
   assert a and (a[0].startswith('S91 | east wall') and abs(a[1]-39.92)<.004 if mode=='base' else a[0].startswith('S338 | ') and a[1]<39.91),(y,z,a)
   mount.append(a)
if mode=='new':
 objs=[o for o in s.objects if o.name.startswith('S338 | ')]
 for o in objs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-8,o.name;bm.free()
 for y,z in [(58.9,49.13),(58.75,49.027),(59.12,48.99),(58.54,49.06),(59.28,49.06)]:
  a=r(39.35,y,z,(1,0,0),.8)
  assert a and a[0].startswith('S338 | '),(y,z,a)
  decor.append(a)
else:objs=[]
json.dump(dict(opening=opening,unchanged=unchanged,mount=mount,decor=decor,new_objects=len(objs),total=len(s.objects)),open(out,'w'),sort_keys=True)
print(mode,'old floor and headroom pairs',len(unchanged),'full door clear',len(opening),'mount',len(mount),'new',len(objs))
