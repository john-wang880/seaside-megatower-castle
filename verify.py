"""Independently verify native stance, wardobe access, and privacy/light distinction."""
import bpy,sys,json,bmesh
from mathutils import Vector as V
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
mode,out=sys.argv[sys.argv.index('--')+1:]
def ray(x,y,z,dr,dist):
 h,p,_,_,o,_=s.ray_cast(d,V((x,y,z)),V(dr),distance=dist)
 return (o.name,[round(v,5) for v in p]) if h else None
def grid(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)]
foot=[];route=[];stance=[];privacy=[];vents=[]
for c in (57.93,58.85,59.77,60.69):
 for x in grid(15.26,15.55,5):
  for y in grid(c-.069,c+.069,5):
   h=ray(x,y,29.182,(0,0,-1),.4)
   assert h and ((abs(h[1][2]-29.008)<.027 and not h[0].startswith('S340')) if mode=='base' else h[0].startswith(('S340 | Bedded','S340 | Raked'))),(x,y,h)
   foot.append(h)
for x in grid(15.76,16.92,12):
 for y in grid(58.01,60.82,19):
  h=ray(x,y,31.17,(0,0,-1),2.7)
  assert h and abs(h[1][2]-29.008)<.028,(x,y,h)
  u=ray(x,y,h[1][2]+.03,(0,0,1),2.10)
  assert u is None,(x,y,u)
  stance.append(h)
for x in grid(14.20,16.90,22):
 for y in grid(61.18,62.04,9):
  h=ray(x,y,31.12,(0,0,-1),2.6)
  u=ray(x,y,29.038,(0,0,1),2.08)
  if h:assert not h[0].startswith('S340 | '),(x,y,h)
  if u:assert not u[0].startswith('S340 | '),(x,y,u)
  route.append([h,u])
for c in (57.93,58.85,59.77):
 for y in grid(c+.115,c+.795,8):
  for z in grid(29.63,30.719,9):
   h=ray(14.82,y,z,(1,0,0),.96)
   assert (h is None) if mode=='base' else (h and h[0].startswith(('S340 | Closed', 'S340 | Mid-panel','S340 | Mortised','S340 | Flat bronze'))),(y,z,h)
   privacy.append(h)
 for k in range(4):
  y=c+.027+.106+(.5+k)*.163
  for z in (30.81,30.91,30.97):
   h=ray(14.82,y,z,(1,0,0),.96)
   assert h is None,(y,z,h);vents.append(h)
ob=[o for o in s.objects if o.name.startswith('S340 | ')]
for o in ob:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-8,o.name;bm.free()
json.dump(dict(foot=foot,route=route,stance=stance,privacy=privacy,vents=vents,old_objects=len(s.objects)-len(ob),new=len(ob),total=len(s.objects)),open(out,'w'),sort_keys=True)
print(mode,len(foot),len(route),len(stance),len(privacy),len(vents),len(ob))
