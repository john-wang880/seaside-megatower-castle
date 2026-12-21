"""S521 east rain court north arch."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S521 | '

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
from math import sin,cos,pi
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((78.8,82.7),(37.85,40.15),(28.65,31.68));X=80.74;Z=30.425
old=[o for o in S.objects if not o.name.startswith(P)]
paving=bvh([o for o in old if o.name.startswith('S180 | Continuous ashlar court')],R)
piers=bvh([o for o in old if o.name.startswith('S180 | Pier 5-') and 'full carved' in o.name],R)
old_scene=bvh(old,R)
# A two-stage edge roll on the ashlar: the stone face, not an overlaid painted line.
profile=[(0,38.554),(1,38.554),(1,38.815),(.90,38.870),(.77,38.887),(.20,38.887),(.08,38.865),(0,38.812)]
pal=[
 ('Light shell-lime',(.620,.532,.394),.88),('Warm saltstone',(.546,.463,.342),.87),
 ('Pale cream freestone',(.680,.588,.432),.89),('Weathered ochre shell beds',(.585,.498,.347),.89),
 ('Blue-grey sandstone roll',(.285,.347,.374),.88),('Deep tide-blue edge',(.157,.260,.299),.85),
 ('Pale keystone face',(.763,.669,.476),.87)]
def build():
 C=bpy.data.collections.new(P+'East rain court | north shellstone arch');S.collection.children.link(C);M=[]
 for name,c,rough in pal:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;M.append(m)
 def sweep(name,rings,colors,ends):
  N=len(rings[0]);V=sum(rings,[]);L=len(rings);F=[tuple(reversed(range(N)))];K=[ends]
  for i in range(L-1):
   for j in range(N):
    a=i*N+j;b=i*N+(j+1)%N;F.append((a,b,b+N,a+N));K.append(colors[j])
  F.append(tuple(range((L-1)*N,L*N)));K.append(ends)
  m=bpy.data.meshes.new(P+name);m.from_pydata(V,[],F)
  for s in M:m.materials.append(s)
  for f,k in zip(m.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(P+name,m);C.objects.link(o)
 for i in range(17):
  a=i*pi/17+.0024;b=(i+1)*pi/17-.0024
  def ring(t):
   c,s=cos(t),sin(t);p=[]
   for u,y in profile:
    dx=1.448+.347*u;dz=.927+(.207 if i==8 else .193)*u
    p.append((X+dx*c,y+(.014 if i==8 else 0),Z+dz*s))
   return p
  k=[1,0,2,3,0,2,1,3,6,3,1,2,0,3,2,0,1][i]
  sweep('Dressed elliptic voussoir %02d'%(i+1),[ring(a+(b-a)*j/7) for j in range(8)],[k,k,k,4,k,4,5,2],k)
 for i,side in [(-1,'West'),(1,'East')]:
  jx=X+i*1.626
  for j,(z0,z1,w0,w1,ya,yb) in enumerate([(28.789,28.987,.468,.411,38.538,38.981),(28.985,29.236,.374,.368,38.551,38.895),
                      (29.240,29.575,.368,.364,38.553,38.878),(29.580,29.902,.365,.355,38.551,38.875),
                      (29.907,30.237,.356,.351,38.551,38.876),(30.241,30.430,.365,.375,38.552,38.882)]):
   def rr(z,w):
    a,b=jx-w/2,jx+w/2;t=.027
    return [(a+t,ya,z),(b-t,ya,z),(b,ya+t,z),(b,yb-t,z),(b-t,yb,z),(a+t,yb,z),(a,yb-t,z),(a,ya+t,z)]
   k=3 if j in (0,3) else (2 if j in (2,5) else 0)
   rings=[rr(z0,w0-.028),rr(z0+.015,w0),rr(z1-.015,w1),rr(z1,w1-.028)]
   sweep(side+' dressed return course %d'%(j+1),rings,[k,k,k,4 if j in (0,5) else k,k,k,k,k],k)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==29
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-8,o.name;bm.free()
  assert all(78.84<v.co.x<82.64 and 38.53<v.co.y<38.99 and 28.78<v.co.z<31.564 for v in o.data.vertices),o.name
 H=bvh(obs,R)
 floor=seat=passage=head=side=curve=0;hd=99
 for i in range(49):
  x=X-1.08+i*.045
  for j in range(24):
   y=38.147+j*.045
   q=paving((x,y,29.05),(0,0,-1),.24)
   assert q and 28.815<q[0][2]<28.851,(x,y,q)
   floor+=1
  for j in range(42):
   z=28.884+j*.0505
   p=(x,38.19,z)
   assert not H(p,(0,1,0),1.33),(p,H(p,(0,1,0),1.33))
   assert not old_scene(p,(0,1,0),1.33),(p,old_scene(p,(0,1,0),1.33))
   passage+=1
  for y in (38.59,38.64,38.69,38.74,38.79,38.84):
   q=H((x+.00079,y,29.04),(0,0,1),2.51)
   if q:
    hd=min(hd,q[0][2]-28.849)
    assert q[0][2]-28.849>2.17,(x,y,q)
    head+=1
 for i in (-1,1):
  jx=X+i*1.626
  for j in range(13):
   x=jx-.110+j*.018
   for y in (38.61,38.65,38.69,38.73,38.77,38.81,38.85):
    q=paving((x,y,29.00),(0,0,-1),.22)
    r=H((x,y,28.77),(0,0,1),.06)
    assert q and r and r[0][2]+.012<q[0][2],(x,y,q,r)
    seat+=1
 for i in (-1,1):
  for j in range(24):
   y=38.206+j*.047
   for z in (29.04,29.66,30.31,30.95,31.34):
    assert not H((X+i*2.0,y,z),(i,0,0),.27),(i,y,z)
    side+=1
 for j in range(27):
  y=38.88+j*.042
  xc=80.57+max(0,y-39.0)*1.37
  for i in range(11):
   x=xc-.252+i*.0504
   q=paving((x,y,29.052),(0,0,-1),.24)
   assert q and 28.819<q[0][2]<28.854,(x,y,q)
   r=old_scene((x,y,30.91),(0,0,-1),2.02)
   assert not r,(x,y,r)
   curve+=1
 assert 272<head<=294,head
 return dict(stage='S521',arch_voussoirs=17,jamb_courses=12,walkable_width_sampled=2.16,minimum_head_clearance_m=round(hd,4),continuous_paved_floor_samples=floor,curved_paving_continuation_samples=curve,clear_northbound_passage_rays=passage,arch_intrados_clearance_samples=head,bedded_jamb_samples=seat,retained_lateral_edge_samples=side,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S521 East rain court north arch']='A shellstone return arch over the existing paved north entrance. Static modeled passage; roof, rain drops and service routes retained.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
