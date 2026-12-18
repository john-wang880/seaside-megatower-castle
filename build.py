"""S463 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S463 | '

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
from math import pi,sin,cos,copysign
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
C=None;M=[]
def material(n,rgb,rough=.88):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
 if rough>.6:
  p.inputs['Sheen Weight'].default_value=.31
  no=m.node_tree.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=170;no.inputs['Detail'].default_value=2
  bp=m.node_tree.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.13;bp.inputs['Distance'].default_value=.008
  m.node_tree.links.new(no.outputs['Fac'],bp.inputs['Height']);m.node_tree.links.new(bp.outputs['Normal'],p.inputs['Normal'])
 return m
def mesh(n,V,F,K,smooth=False):
 m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
 for mat in M:m.materials.append(mat)
 for p,k in zip(m.polygons,K):p.material_index=k;p.use_smooth=smooth and len(p.vertices)==4
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o);return o
def profile(x,y,rx,ry,a,p=.43):
 c,s=cos(a),sin(a);return x+rx*copysign(abs(c)**p,c),y+ry*copysign(abs(s)**p,s)
def rings(n,V,K,smooth=True):
 N=len(V[0]);L=len(V);F=[tuple(range(N-1,-1,-1))];J=[K[0]]
 for i in range(L-1):
  for j in range(N):a=i*N+j;b=i*N+(j+1)%N;F.append((a,b,b+N,a+N));J.append(K[i])
 F.append(tuple(range((L-1)*N,L*N)));J.append(K[-1])
 return mesh(n,[v for R in V for v in R],F,J,smooth)
def braid(n,center,rx,ry,z,rad,k):
 N=128;Q=8;V=[];F=[]
 for i in range(N):
  a=i*2*pi/N;x,y=profile(*center,rx,ry,a);u,v=profile(*center,rx,ry,a+0.001);w,j=profile(*center,rx,ry,a-0.001)
  norm=Vector((v-j,w-u,0)).normalized()
  for b in range(Q):
   q=b*2*pi/Q;V.append((x+rad*cos(q)*norm.x,y+rad*cos(q)*norm.y,z+rad*sin(q)))
 for i in range(N):
  for j in range(Q):
   a=i*Q+j;b=i*Q+(j+1)%Q;c=(i+1)%N*Q+(j+1)%Q;d=(i+1)%N*Q+j;F.append((a,b,c,d))
 return mesh(n,V,F,[k]*len(F),True)
def tile(n,cx,cy,l,w,a,z,k):
 P0=[(l/2,0),(0,w/2),(-l/2,0),(0,-w/2)]
 P1=[(cx+x*cos(a)-y*sin(a),cy+x*sin(a)+y*cos(a)) for x,y in P0]
 return rings(n,[[(x,y,z+h) for x,y in P1] for h in (0,.0018)],[k,k],False)
B=[('reading',18.24,45.3,47.7,.271,1),('window',43.60,14.8,17.8,.314,0)]
Z=29.52
def dimensions(which,c,d,rx,swap):
 q=(d-c)/4
 for i,s in enumerate((-1,1)):
  a=(c+d)/2+s*q
  yield i,(d-c)/4-.036,((which,a) if swap else (a,which))
def build():
 global C,M
 C=bpy.data.collections.new(P+'S89 family room | fitted winter seat covers');S.collection.children.link(C)
 M=[material('Madder-dyed broadcloth',(.27,.085,.069)),material('Juniper-blue wool',(.062,.235,.229)),material('Warm flax facing',(.58,.373,.201)),material('Braided dark hems',(.095,.050,.035)),material('Old-gold linen stitch',(.73,.501,.254)),material('Pale oatmeal stitch',(.69,.567,.404))]
 for name,c,d,e,rx,swap in B:
  for i,ry,(x,y) in dimensions(c,d,e,rx,swap):
   A,B0=(rx,ry) if swap else (ry,rx)
   n=name+' cover '+str(i+1)+' '
   wool=1 if swap else 0
   levels=[(.86,-.001),(.945,.006),(.991,.021),(1,.036),(.992,.060),(.956,.082),(.880,.094),(.74,.097)]
   L=[[(u,v,Z+h) for u,v in (profile(x,y,A*f,B0*f,2*pi*j/96) for j in range(96))] for f,h in levels]
   rings(n+'fitted wool pad',L,[wool]*8)
   braid(n+'lower flax welt',(x,y),A*.993,B0*.993,Z+.024,.0044,2)
   braid(n+'dark piping at turnover',(x,y),A*.983,B0*.983,Z+.070,.0045,3)
   for sign in (-1,1):
    for j in range(7):
     l=(j-3)*.024;w=sign*rx*.49
     u,v=(x+w,y+l) if swap else (x+l,y+w)
     tile(n+'border cross stitch '+str(sign)+' '+str(j),u,v,.012,.007,pi/2 if swap else 0,Z+.0965,5)
   for j in range(-3,4):
    u,v=(x,y+j*.077) if swap else (x+j*.091,y)
    tile(n+'woven tally lozenge '+str(j),u,v,.046 if swap else .07,.07 if swap else .046,0,Z+.0965,4 if j%2 else 5)
def qa():
 old=[o for o in S.objects if not o.name.startswith(P)]
 obj=[o for o in S.objects if o.name.startswith(P)]
 assert len(obj)==96,len(obj)
 for o in obj:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-10,o.name;b.free()
  name=o.name.split(' | ')[1].split()[0];n,c,d,e,rx,swap=next(v for v in B if v[0]==name)
  for v in o.data.vertices:
   x,y,z=v.co;u,a=(x,y) if swap else (y,x)
   assert abs(u-c)<rx+.008 and d<a<e and Z-.002<=z<Z+.101,o.name
 R=((14.7,18.7),(43.1,47.85),(29.41,30.30));F=bvh(old,R);N=bvh(obj,R);bearing=walk=0
 for name,c,d,e,rx,swap in B:
  for i,ry,(x,y) in dimensions(c,d,e,rx,swap):
   for j in range(-3,4):
    for k in range(-3,4):
     u,v=(x+j*rx/4,y+k*ry/4) if swap else (x+k*ry/4,y+j*rx/4)
     q=F((u,v,30.25),(0,0,-1),.84)
     t=N((u,v,30.25),(0,0,-1),.84)
     assert q and q[1].startswith('S89 | '+('reading seat' if swap else 'window side settee')) and abs(q[0][2]-Z)<.001 and t and t[0][2]>Z+.075,(q,t)
     bearing+=1
 for i in range(25):
  y=44.09+i*.048
  for j in range(21):
   x=14.78+j*.147
   assert not N((x,y,30.25),(0,0,-1),1);walk+=1
 for i in range(27):
  y=45.23+i*.098
  for x in (17.36,17.53,17.72,17.83):
   assert not N((x,y,30.25),(0,0,-1),1);walk+=1
 return dict(stage='S463',upholstered_original_benches=2,removable_covers=4,closed_mesh_components=len(obj),bearing_probes=bearing,unchanged_access_and_table_clearance_probes=walk,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S463 Family reading upholstery']='Removable dyed wool sitting pads with cord piping and woven lozenges are borne by the S89 window and reading seats. Original seating, table access and overhead light remain.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
