"""S522 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S522 | '

def digest():
 h=hashlib.sha256()
 for o in sorted(S.objects,key=lambda p:p.name):
  if o.name.startswith(P):continue
  h.update((o.name+'\0'+o.type+'\0'+(o.data.name if o.data else '')+'\0').encode());h.update(struct.pack('<16d',*(a for r in o.matrix_world for a in r)));h.update(bytes([o.hide_render,o.hide_viewport,o.hide_get()]))
  if o.type!='MESH':continue
  for c,k,n,t in ((o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')):
   ar=array.array(t,[0])*(len(c)*n);c.foreach_get(k,ar);h.update(ar)
  for m in o.material_slots:h.update(((m.material.name if m.material else '')+'\0').encode())
 return h.hexdigest()
def bvh(objs,bounds):
 def out(B):return any(max(p[i] for p in B)<a or min(p[i] for p in B)>b for i,(a,b) in enumerate(bounds))
 v=[];f=[];n=[]
 dg=bpy.context.evaluated_depsgraph_get()
 for ob in objs:
  if ob.type!='MESH' or ob.hide_render:continue
  M=ob.matrix_world
  if out([M@Vector(p) for p in ob.bound_box]):continue
  # Respect legacy masks: raw meshes can contain whole redundant wall copies.
  mesh=ob.evaluated_get(dg).data if ob.modifiers else ob.data
  u=[M@p.co for p in mesh.vertices];k=len(v);v.extend(u)
  for poly in mesh.polygons:
   if not out([u[i] for i in poly.vertices]):
    f.append(tuple(k+i for i in poly.vertices));n.append(ob.name)
 T=BVHTree.FromPolygons(v,f)
 def hit(p,d,s):
  q,_,i,_=T.ray_cast(Vector(p),Vector(d),s)
  return (tuple(round(v,6) for v in q),n[i]) if q else None
 return hit
from math import sin,pi,ceil
import random
from statistics import median
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-144,-131.9),(58,68.55),(34,46.3))
old=[o for o in S.objects if not o.name.startswith(P)]
T=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
D=bvh([o for o in old if o.name.startswith(('S50 | two stage lower_','S50 | two stage upper_','S50 | two stage turn'))],R)
def ground(x,y):
 p=T((x,y,45),(0,0,-1),13);assert p,(x,y);return p[0][2]
def local(side,u,v):
 return (-141.5+v,u) if side=='West' else (u,67.0-v)
def object_box(o):
 B=[o.matrix_world@Vector(v) for v in o.bound_box]
 return [(min(p[i] for p in B),max(p[i] for p in B)) for i in range(3)]
A=[]
for side in ('West','North'):
 for i in range(12 if side=='West' else 11):
  o=bpy.data.objects[f'S50 | two stage {("lower" if side=="West" else "upper")}_{i:02d}'];B=object_box(o)
  a,b=B[1 if side=='West' else 0]
  A.append((side,i,max(58.2,a) if side=='West' else a,b,B[2][1],o.name))
A.append(('West',12,64.0,67.71,40.60,'S50 | two stage turn'))
A.append(('North',-1,-141.26,-138.5,40.60,'S50 | two stage turn'))
def top(side,u,target,oldname):
 v=.20
 xy=local(side,u,v)
 hit=D((*xy,34.3),(0,0,1),11)
 # Far north corner return extends short of the neighboring wood stand.
 if not hit and side=='West' and u>66.96:return target-.498
 assert hit and hit[1]==oldname,(side,u,target,oldname,hit)
 return min(target-.29,hit[0][2]+.051)
def layout():
 rr=[]
 for side,i,a,b,z,nm in A:
  u0=a+.006;u1=b-.006
  test=min((u0+u1)/2,66.88) if side=='West' else (u0+u1)/2
  zz=top(side,test,z,nm)
  w=.27+(.84 if (side=='West' and i==12) else .56)+.049*sin(i*.87)
  G=[ground(*local(side,u,v)) for j in range(6) for u in [u0+(u1-u0)*j/5] for v in (-w,-.38,.24)]
  if zz-max(G)<.10 and i<3 and side=='West':continue
  zb=min(G)-.26;assert zz-zb>.23,(side,i,zz,zb)
  rr.append((side,i,u0,u1,zz,zb,w,nm))
 return rr
PALS=[('Dark shale backing',(.204,.245,.243)),('Blue-grey seam',(.329,.386,.382)),('Tarnished slate',(.294,.321,.301)),
      ('Riven bluish ashlar',(.382,.432,.425)),('Warm grey watermark',(.409,.420,.365)),('Mossed base',(.254,.317,.219)),
      ('Split pale bearing course',(.466,.484,.413)),('Lichen fleck',(.549,.541,.411))]
def build(L):
 C=bpy.data.collections.new(P+'Northwest woodland stair | structural stone bedding');S.collection.children.link(C)
 M=[]
 for n,q in PALS:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*q,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*q,1);bs.inputs['Roughness'].default_value=.91
  M.append(m)
 rng=random.Random(522)
 def block(G,side,a,b,v0,v1,za,zb,k,texture=0,batter=0):
  V,F,J=G;off=len(V)
  t=min(.044,.23*(b-a),.22*(v1-v0),.23*(zb-za))
  def ring(z,i):
   A=a+t*i;B=b-t*i;U=v0+t*i+batter*(z-za)/(zb-za);W=v1-t*i
   return [(*local(side,u,v),z) for u,v in [(A+t,U),(B-t,U),(B,U+t),(B,W-t),(B-t,W),(A+t,W),(A,W-t),(A,U+t)]]
  for z,factor in [(za,.44),(za+t,0),(zb-t,0),(zb,.44)]:V.extend(ring(z,factor))
  F.append(tuple(off+i for i in reversed(range(8))));J.append(k)
  for h in range(3):
   for i in range(8):
    p=off+8*h+i;q=off+8*h+(i+1)%8
    F.append((p,q,q+8,p+8));J.append(7 if texture and h==1 and rng.random()<.037 else (6 if h==2 and texture and rng.random()<.15 else k))
  F.append(tuple(off+24+i for i in range(8)));J.append(k)
 def save(G,n):
  V,F,J=G;n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for s in M:m.materials.append(s)
  for f,k in zip(m.polygons,J):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(n,m);C.objects.link(o)
 for side,i,a,b,hi,low,w,n in L:
  G=[[],[],[]];h=hi-low
  block(G,side,a,b,-w+.18,.36,low,hi,0,batter=.165)
  N=max(2,ceil(h/.317));dh=h/N
  for j in range(N):
   z0=low+j*dh+.008;z1=low+(j+1)*dh-.008
   # Exposed ashlar batters back into the original riser toward the cap.
   face=-w+.29*j/(N-1)
   chunks=max(1,round((b-a)/.64))
   U=[a]+[a+(b-a)*q/chunks+rng.uniform(-.105,.105) for q in range(1,chunks)]+[b]
   for ii,(x,y) in enumerate(zip(U,U[1:])):
    x+=.005;y-=.005
    matte=6 if j==N-1 else rng.choice([1,2,3,4,5] if j<2 else [1,2,3,3,4])
    block(G,side,x,y,face-.016*sin(ii*1.8+j*2),min(.19,face+.44),z0,z1,matte,1)
  save(G,f'{side} stepped ashlar and dressed toe {i+1:02d}')
def qa(L):
 obs=[o for o in S.objects if o.name.startswith(P)]
 assert len(obs)==len(L) and 20<=len(obs)<=25,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-7,o.name;b.free()
  assert all(-142.74<v.co.x<-132.18 and 58.3<v.co.y<68.30 and 34.7<v.co.z<43.95 for v in o.data.vertices),o.name
 H=bvh(obs,R);feet=join=route=outside=0;heights=[]
 for side,i,a,b,hi,low,w,nm in L:
  for j in range(1,8):
   u=a+(b-a)*j/8
   for v in (-w+.235,-.29,.29):
    xy=local(side,u,v);g=ground(*xy)
    q=H((*xy,low-.059),(0,0,1),.12)
    assert q and q[0][2]<g-.088,(side,i,u,v,q,g,low);feet+=1
   if not (side=='West' and u>66.96):
    for v in (.13,.21,.29):
     xy=local(side,u,v)
     st=D((*xy,34.3),(0,0,1),11)
     hit=H((*xy,hi+.14),(0,0,-1),.22)
     assert st and hit and st[1]==nm and -.035<hit[0][2]-st[0][2]<.085,(side,i,u,v,st,hit,hi)
     join+=1
   for v in (.57,.76,1,1.22,1.44,1.66,1.88,2.10,2.32):
    xy=local(side,u,v)
    # At the L junction one arm may underlie the other; inspect that turn above the old deck.
    zlow=40.54 if side=="West" and u>66.59 else 34.5
    assert not H((*xy,45.5),(0,0,-1),45.5-zlow),(side,i,u,v)
    route+=1
   for v in (-w-.11,-w-.19):
    xy=local(side,u,v)
    assert not H((*xy,45.5),(0,0,-1),11.0),(side,i,u,v)
    outside+=1
   heights.append(hi-ground(*local(side,u,-w+.09)))
 turn=0
 for i in range(11):
  for j in range(11):
   x=-141.27+i*.253;y=64.23+j*.251
   assert not H((x,y,42.62),(0,0,-1),2.07),(x,y)
   turn+=1
 assert max(heights)>4.9,max(heights)
 return dict(stage='S522',closed_battered_ashlar_batches=len(obs),buried_spread_footing_samples=feet,original_riser_bearing_probes=join,unoccupied_walking_strip_probes=route,turn_clearance_samples=turn,external_margin_probes=outside,maximum_exposed_wall_m=round(max(heights),3),old_mesh_digest=digest())
L=layout();d=digest()
if not verify:build(L);bpy.context.view_layer.update()
q=qa(L);assert d==q['old_mesh_digest']
if not verify:
 S['S522 Northwest woodland stair bedding']='Riven ashlar foundations join the west and north faces of the existing S50 switchback to the headland. Original stairs and timber rails kept. Static model.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
