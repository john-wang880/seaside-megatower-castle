"""S461 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S461 | '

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
from math import sin,cos,tau,pi
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((32.34,33.51),(55.29,57.15),(46.085,48.228))
old=[o for o in S.objects if not o.name.startswith(P)]

def cloth(u,v,cy,H,W,x0,j):
 # Full shoulder gathers, deep hanging pleats, a slightly sagged hem.
 f=.085 + (W-.085)*(.53*sin(pi*min(1,v/.82)*.5)+.47*(1-math.exp(-9*v)))
 y=cy+u*f + .036*sin(pi*v)*(-1 if j else 1)
 z=47.62-H*v-.075*abs(u)*(1-math.exp(-9*v))+.052*cos(7*u+j)*v**4+.042*u*v
 x=x0-.044*(1-math.exp(-v*10))-.012*u+.033*sin(3.4*pi*u+.5*v+j)*(v+.22)+.022*cos(4*pi*u-.6*v+j)
 return x,y,z

def build():
 C=bpy.data.collections.new(P+'North relief landing | rain cloaks over the existing drain grates');S.collection.children.link(C)
 M=[]
 for label,col,metal in [
  ('Indigo canvas',(.119,.216,.271),0),('Blue raised fold',(.154,.271,.324),0),('Deep blue facing',(.081,.164,.201),0),
  ('Red ochre worsted',(.431,.192,.152),0),('Faded rose fold',(.512,.246,.195),0),('Ochre lining',(.290,.118,.099),0),
  ('Grey ivory weft',(.666,.620,.457),0),('Amber diagonal thread',(.608,.424,.208),0),
  ('Faded blue thread',(.311,.46,.47),0),('Brushed bronze',(.44,.29,.132),.58),('Old leather strip',(.298,.166,.095),0)]:
  m=bpy.data.materials.new(P+label);m.diffuse_color=(*col,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*col,1);q.inputs['Metallic'].default_value=metal;q.inputs['Roughness'].default_value=.55 if metal else .9;M.append(m)
 def add(name,V,F,K):
  me=bpy.data.meshes.new(P+name);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k;f.use_smooth=len(me.polygons)>600
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+name,me);C.objects.link(o)
 def surfaces(name,FN,U,V,th,tex,inner,edge):
  L=len(U)*len(V);N=len(U);verts=[];faces=[];keys=[]
  for s in (-1,1):
   for v in V:
    for u in U:
     x,y,z=FN(u,v);verts.append((x+th*s,y,z))
  for a in range(len(V)-1):
   for b in range(len(U)-1):
    n=a*N+b
    for off in (0,L):
     faces.append(tuple(off+i for i in (n,n+1,n+N+1,n+N)))
     keys.append(inner if off else tex(b,a))
  loop=list(range(N))+[i*N+N-1 for i in range(1,len(V))]+[L-i for i in range(2,N+1)]+[i*N for i in range(len(V)-2,0,-1)]
  for i,j in zip(loop,loop[1:]+loop[:1]):faces.append((i,j,j+L,i+L));keys.append(edge)
  add(name,verts,faces,keys)
 def loop(name,x,y,z,wy,h,m):
  # True curved leather loop with a bore and ends seated into the coat.
  N=12;V=[];F=[];K=[]
  for i in range(24):
   a=tau*i/24
   for j in range(N):
    b=tau*j/N
    V.append((x+.018*cos(a)+.006*cos(a)*cos(b),y+wy*sin(b),z+h*sin(a)+.006*sin(a)*cos(b)))
  for i in range(24):
   for j in range(N):
    F.append((i*N+j,i*N+(j+1)%N,((i+1)%24)*N+(j+1)%N,((i+1)%24)*N+j));K.append(m)
  add(name,V,F,K)
 for i,(cy,H,W,x0) in enumerate(COATS):
  U=[-1+2*u/64 for u in range(65)];V=[v/104 for v in range(105)]
  def tx(u,v):
   key=3*i
   if u in (0,1,62,63):return 6 if i else 8
   if v in (94,95,100,101):return 6
   if 84<=v<=91:
    col=(u+(v-84 if u%10<5 else 91-v))%10
    if col in (1,2,5):return 7 if i else 8
    if v==84 or v==91:return 2+3*i
   if (u//4 + (1 if v>43 else 0))%6==1:return key+1
   return key
  surfaces('Storm indigo half-cloak with woven herringbone' if not i else 'Rose-brown wool cape with border',lambda u,v:cloth(u,v,cy,H,W,x0,i),U,V,.006,tx,3*i+2,6 if i else 8)
  loop(f'Leather hanger eye {i+1}',x0+.005,cy,47.653,.019,.043,10)
  # Continuous heavy collar facing and lighter pale pick stitches near the hem.
  def collar(u,v):
   x,y,z=cloth(u,.042+.088*v,cy,H,W,x0,i)
   return x-.008,y,z+.008*sin(tau*u)
  surfaces(f'Worn shoulder facing {i+1}',collar,[k/12 for k in range(-12,13)],[k/7 for k in range(8)],.004,lambda u,v:2+3*i if v<5 else 6,3*i+2,6 if i else 8)
COATS=((55.7475,1.095,.376,33.034),(56.740,1.015,.307,33.040))

def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==6
 for o in V:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>5e-7,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 32.89<x<33.16 and 55.30<y<57.12 and 46.38<z<47.728,(o.name,tuple(v.co))
 T=bvh(V,R)
 A=bvh([o for o in old if o.name.startswith('S144 | bronze hanging')],R)
 boot=bvh([o for o in old if o.name.startswith('S144 | two open elevated oak')],R)
 hook=0;front=0;dry=0;sil=[]
 for i,(cy,H,W,x0) in enumerate(COATS):
  for dy in (-.012,0,.012):
   a=A((32.8,cy+dy,47.684),(1,0,0),.30)
   n=T((32.8,cy+dy,47.684),(1,0,0),.30)
   assert a and n and 'eye' in n[1] and abs(a[0][0]-n[0][0])<.06,(a,n);hook+=1
  for delta in (-.14,-.08,0,.08,.14):
   for z in (46.33,46.39,47.09):
    assert not T((32.40,cy+delta,z),(1,0,0),.484),(i,delta,z);front+=1
   for x in (32.947,32.984,33.024,33.067,33.119,33.182,33.229,33.284,33.321,33.362):
    b=boot((x,cy+delta,46.366),(0,0,-1),.215)
    if b:
     assert not T((x,cy+delta,46.366),(0,0,-1),.215)
     dry+=1
  for z in (46.79,46.89,47.03,47.17,47.32,47.40):
   q=T((32.58,cy,z),(1,0,0),.58);assert q and ('cloak' in q[1] or 'cape' in q[1]),q;sil.append(q[0][0])
 for z in (46.48,46.59,46.8,47.06,47.34,47.59):
  assert not T((32.70,56.27,z),(1,0,0),.66),z
 assert dry>=30,dry
 return dict(stage='S461',closed_mounts_and_textiles=len(V),two_occupied_hanger_probes=hook,open_approach_probes=front,old_boot_grate_hits=dry,separated_cloak_front_rays=len(sil),gap_between_garments_probes=6,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S461 storm cloaks']='Two tailored lined cloth garments hang on the existing outer bronze fittings above S144 open boot grates; the middle fitting and approach are free.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
