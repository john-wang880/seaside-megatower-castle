import bpy,math,json,bmesh
from mathutils import Vector
S=bpy.context.scene;G=bpy.context.evaluated_depsgraph_get()
q=[o for o in S.objects if o.name.startswith('S312 |')]
assert len(q)>=100
for o in q:
 b=bmesh.new();b.from_mesh(o.data)
 assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0
 b.free()
assert sum(o.name.startswith('S311 |') for o in S.objects)==32
assert any(o.name.startswith('S177 | Continuous solid timber door core') for o in S.objects)
runs=[((21.8,42.70),(21.8,45.00)),((22.35,46.10),(22.35,49.77)),((21.52,50.55),(18.28,50.55))]
rays=tiles=0
for a,b in runs:
 a,b=Vector(a),Vector(b);d=(b-a).normalized();n=Vector((-d.y,d.x)); count=math.ceil((b-a).length/.034)
 for i in range(count+1):
  p=a.lerp(b,i/count)
  o,h,_,_,obj,_=S.ray_cast(G,(*p,29.036),(0,0,-1),distance=.065)
  assert o;tiles+=obj.name.startswith('S312 |')
  for dx,dy in ((.29,.19),(-.29,.19),(.29,-.19),(-.29,-.19)):
   xy=p+dx*d+dy*n
   hit,z,_,_,obj,_=S.ray_cast(G,(*xy,29.037),(0,0,-1),distance=.060)
   assert hit and 28.998<z.z<29.013,(xy,z,obj)
   hit,*_=S.ray_cast(G,(*xy,29.039),(0,0,1),distance=1.16)
   assert not hit
   rays+=2
assert tiles>170
print(json.dumps({'closed_meshes':len(q),'aligned_cart_wheel_and_head_rays':rays,'center_tile_hits':tiles,'S311_receiving_seats_preserved':True}))
