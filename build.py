"""S458 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S458 | '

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
from random import Random
from functools import lru_cache
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-57,-49.5),(-61,-46),(10,21))
old=[o for o in S.objects if not o.name.startswith(P)]
road=bvh([o for o in old if o.name.startswith('S104 |')],R)
ground=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
Y0=-59.4; Y1=-48.2
def hit(f,x,y):return f((x,y,21),(0,0,-1),11)
@lru_cache(maxsize=10000)
def roadspan(y):
 a=[-56.8+.035*i for i in range(189) if hit(road,-56.8+.035*i,y)]
 assert a and a[-1]-a[0]>2.30,(y,a)
 return a[0],a[-1]
def point(y,d,h):
 x=roadspan(y)[1]+.62-d
 q=hit(ground,x,y);assert q,(x,y,d)
 return (x,y,q[0][2]+h)

def build():
 C=bpy.data.collections.new(P+'Lower approach | slate verge with flush drainage runs');S.collection.children.link(C)
 M=[]
 for label,col in [('Cool slate',(.260,.321,.340)),('Washed blue slate',(.335,.406,.423)),('Ochre shellstone',(.556,.507,.377)),('Grey sandstone',(.455,.442,.365)),('Dark scour groove',(.198,.242,.250)),('Pale edge dressing',(.647,.586,.448)),('Slate undercut',(.291,.302,.280)),('Stone aggregate',(.385,.408,.367))]:
  m=bpy.data.materials.new(P+label);m.diffuse_color=(*col,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*col,1);q.inputs['Roughness'].default_value=.82;M.append(m)
 def add(name,V,F,K):
  me=bpy.data.meshes.new(P+name);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(P+name,me);C.objects.link(ob)
 def sweep(name,ys,pr,K):
  N=len(pr);V=[point(y,d,h) for y in ys for d,h in pr];F=[tuple(range(N))];L=[6]
  for j in range(len(ys)-1):
   for i in range(N):
    a=j*N+i;b=j*N+(i+1)%N;F.append((a,a+N,b+N,b));L.append(K[i])
  F.append(tuple((len(ys)-1)*N+i for i in range(N)));L.append(6);add(name,V,F,L)
 r=Random(15873)
 openings=((-57.67,-57.19),(-54.53,-54.04),(-51.37,-50.85))
 # The exposed lower lip is interrupted at three low spills, not a continuous curb.
 limits=[Y0,*[a for p in openings for a in p],Y1]
 for j in range(0,7,2):
  a,b=limits[j:j+2];n=math.ceil((b-a)/.44)
  for i in range(n):
   ya=a+(b-a)*i/n+.012;yb=a+(b-a)*(i+1)/n-.012;ym=(ya+yb)/2;w=r.uniform(-.008,.008)
   sweep(f'Bevelled outer verge block {j//2+1:02d}-{i+1:02d}',[ya,ym,yb],[(.058,-.10),(.058,.053),(.094,.184+w),(.170,.184+w),(.192,.045),(.192,-.10)],[6,1,0 if i%3 else 1,1,6,6])
 for i in range(26):
  ya=Y0+(Y1-Y0)*i/26+.008;yb=Y0+(Y1-Y0)*(i+1)/26-.008;ym=(ya+yb)/2
  hi=.117+r.uniform(-.014,.014)
  sweep(f'Worn uphill shoulder set {i+1:02d}',[ya,ym,yb],[(.402,-.11),(.402,.022),(.445,hi),(.524,hi-.013),(.564,.011),(.564,-.11)],[6,3,2 if i%5 else 5,3,6,6])
 for i in range(22):
  ya=Y0+(Y1-Y0)*i/22+.003;yb=Y0+(Y1-Y0)*(i+1)/22-.003
  sweep(f'Open slate scoop floor {i+1:02d}',[ya,(ya+yb)/2,yb],[(.171,-.10),(.171,.026),(.245,.018),(.307,.012),(.370,.027),(.420,.053),(.420,-.10)],[6,4,0 if i%4==0 else 4,4,1,6,6])
 for i,(a,b) in enumerate(openings):
  for j in range(3):
   ya=a+(b-a)*j/3+.007;yb=a+(b-a)*(j+1)/3-.007
   sweep(f'Open lateral spill stone {i+1}-{j+1}',[ya,(ya+yb)/2,yb],[(-.23,-.12),(-.23,.010),(-.14,.043),(.055,.038),(.104,.026),(.175,.023),(.238,.020),(.238,-.12)],[6,0,1,1,1,5 if j==1 else 3,6,6])
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)>72 and len(V)<93
 cnt=0
 for o in V:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-6,o.name;b.free()
  for v in o.data.vertices:
   q=hit(ground,v.co.x,v.co.y);assert q and -.125<v.co.z-q[0][2]<.205,(o.name,tuple(v.co),q);cnt+=1
 T=bvh(V,R);approach=0;tracks=0;supported=0;mins=99
 for i in range(113):
  y=Y0+(Y1-Y0)*i/112;l,r=roadspan(y);mins=min(mins,r-l)
  for d in (.60,.79,1.03,1.30,1.64,1.99,2.03):
   assert not hit(T,r-d,y) and hit(road,r-d,y),(y,d);approach+=1
  b=hit(T,r+.62-.306,y)
  if b:
   assert 'scoop floor' in b[1],b;tracks+=1
  q=hit(T,r+.62-.48,y)
  if q:
   assert 'shoulder set' in q[1],q;supported+=1
 assert mins>2.30 and tracks>101 and supported>98
 spills=0
 for y in (-57.53,-57.39,-57.26,-54.41,-54.29,-54.13,-51.23,-51.10,-50.96):
  a=hit(T,roadspan(y)[1]+.62-.109,y)
  assert a and 'spill stone' in a[1],a;spills+=1
 return dict(stage='S458',closed_dressed_stones=len(V),ground_relative_vertices=cnt,clear_carriage_route_probes=approach,minimum_clear_width_m=round(mins,3),open_channel_samples=tracks,uphill_set_samples=supported,open_spill_samples=spills,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S458 lower slate rain verge']='Open slate scoop following the original lower road on its downhill shoulder, with three flush spill openings and retained carriage width.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
