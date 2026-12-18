"""S460 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S460 | '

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
from math import sin,cos,tau,sqrt
from random import Random
from collections import Counter
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-64,-42),(95,124),(-1.5,7.2))
old=[o for o in S.objects if not o.name.startswith(P)]
host=[o for o in old if o.name.startswith(('S347 |','S348 |','S197 |','V002 |','V010 |','V008 |','Open sea |'))]
G=bvh(host,R)
def hit(B,x,y):return B((x,y,7.5),(0,0,-1),9)
# Five discontinuous crossings; short branch traces follow the same regional dip.
sites=((-50.55,98.10,2.7,.42),(-51.86,104.38,3.6,.53),(-54.00,110.32,3.32,.48),(-56.12,116.14,3.46,.46),(-58.46,121.32,3.28,.35))
scales=(.36,.45,.42,.45,.38)
def layouts():
 allruns=[]
 for i,(cx,cy,L,slope) in enumerate(sites):
  for j in (0,1,2):
   u=Random(71524+i*19+j);sections=[];runs=[]
   n=int(L*2/.092)
   for k in range(n+1):
    t=L*(2*k/n-1);x=cx+t
    y=cy+slope*t+.127*sin(2.3*t+i)+.052*sin(6.3*t+.4*i)
    if j==1:y+=.50+.12*t; y+=.095*sin(7*t+1)
    if j==2:y-=.46+.09*t; y+=.081*sin(4*t+.3*i)
    width=scales[i]*(.81+.22*cos(k*.43+i)+u.uniform(-.05,.08))
    if j:width*=.27 if j==1 else .36
    pts=[(x,y+(q)*width) for q in (-.5,-.27,-.07,.18,.5)]
    Q=[hit(G,x,y) for x,y in pts]
    if not all(q and q[1].startswith('S347 |') and .18<q[0][2]<6.6 for q in Q) or len(set(q[1] for q in Q))!=1 or max(q[0][2] for q in Q)-min(q[0][2] for q in Q)>.26:
     if len(sections)>3:runs.append(sections)
     sections=[];continue
    z=Q[2][0][2]
    if sections and (Q[2][1]!=sections[-1][1] or abs(z-sections[-1][0][2][2])>.14):
     if len(sections)>3:runs.append(sections)
     sections=[]
    sections.append(([(x,y,q[0][2]) for (x,y),q in zip(pts,Q)],Q[2][1]))
   if len(sections)>3:runs.append(sections)
   for k,rr in enumerate(runs):
    allruns.append((i,j,k,rr))
 return allruns
runs=layouts()
assert len(runs)>=20 and len({r[0] for r in runs})==5,(len(runs),Counter((i,j) for i,j,k,r in runs))
def build():
 C=bpy.data.collections.new(P+'North terrace | broken calcite and iron-stained cross-veins');S.collection.children.link(C)
 palette=(('Slate stained by age',(.296,.309,.273)),('Rust worn by spray',(.48,.365,.221)),('Ochre carbonate shoulder',(.66,.534,.335)),('Cream calcite vein',(.765,.717,.543)),('Pale milky calcite vein',(.88,.827,.658)),('Darker narrow weathered fissure',(.383,.311,.219)),('Grain in cream',(.705,.65,.474)))
 M=[]
 for n,c in palette:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.67;M.append(m)
 def add(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 N=10
 for i,j,k,r in runs:
  V=[];F=[];K=[]
  rand=Random(9031+i*115+j*13+k)
  for s,(ps,_) in enumerate(r):
   t=min(1,.29+min(s,len(r)-1-s)*.46)
   d=rand.uniform(.0,.010)
   delta=(.021,.045+d,.063+d,.052+d,.022) if not j else (.016,.032+d,.044+d,.030+d,.017)
   x0,y0,z0=ps[2]
   A=[]; B=[]
   for (x,y,z),h in zip(ps,delta):
    a=x0+t*(x-x0); c=y0+t*(y-y0); q=hit(G,a,c); assert q and q[1]==r[s][1],(a,c,q)
    g=q[0][2]; A.append((a,c,g+h)); B.append((a,c,g-.083))
   B.reverse()
   V.extend(A+B)
  F.append(tuple(range(N)));K.append(5)
  for s in range(len(r)-1):
   for l in range(N):
    a=s*N+l;b=s*N+(l+1)%N;F.append((a,b,b+N,a+N))
    K.append((1,3,4 if (s+i+k)%6 else 6,2,5,0,0,0,0,5)[l] if j==0 else (0,2,3 if (s+i)%5 else 6,1,5,0,0,0,0,5)[l])
  F.append(tuple(range((len(r)-1)*N,len(r)*N)));K.append(5)
  name=('Broad cross-vein' if j==0 else 'Split feeder' if j==1 else 'Fine ochre trace')
  add(f'Terrace {i+1} | {name} {k+1}',V,F,K)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==len(runs)
 lengths=Counter();n=0
 for o in V:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-6,o.name;b.free()
  lengths[o.name.split(' | ')[1]]+=1
  for v in o.data.vertices:
   x,y,z=v.co;q=hit(G,x,y)
   assert q and q[1].startswith('S347 |') and -.112<z-q[0][2]<.085,(o.name,tuple(v.co),q)
   n+=1
 T=bvh(V,R);openp=0;kept=0;relation=[]
 for y,x0 in zip((98,102,106,110,114,118,122),(-45,-45,-47,-48,-50,-51,-53)):
  for dy in (-.65,0,.65):
   for dx in (.1,.4,.75):
    x=x0+dx;q=hit(G,x,y+dy)
    if q and q[1].startswith('Open sea |'):
     assert not hit(T,x,y+dy),(x,y+dy);openp+=1
 for y,x0 in zip((98,102,106,110,114,118,122),(-54,-55,-56,-57,-59,-61,-62)):
  for dy in (-.35,0,.35):
   assert not hit(T,x0,y+dy),(x0,y);kept+=1
 assert openp>28 and kept==21,(openp,kept)
 L=[round(sum(rr[t][0][2][0]-rr[t-1][0][2][0] for t in range(1,len(rr))),4) for _,j,_,rr in runs if j==0];assert sum(L)>8,L
 return dict(stage='S460',shelf_crossings=5,closed_vein_fragments=len(V),traced_main_lines_m=round(sum(L),3),surface_contact_vertices=n,unchanged_open_water_probes=openp,uncovered_cliff_rim_probes=kept,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S460 North terrace calcite']='Five angular calcite crossings and iron-stained feeder seams follow selected faces of the existing S347 shore ledges. Water, original ledge shapes and upper rim remain unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
