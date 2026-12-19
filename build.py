"""S487 guard cloak-bay open timber transom."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S487 | '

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
R=((6.83,8.30),(28.75,31.50),(29,32.20))
P='S487 | '
old=[o for o in S.objects if not o.name.startswith(P)]
header=bvh([o for o in old if o.name=='S305 | Continuous oak lintel'],R)
wall=bvh([o for o in old if o.name=='S31 | guard ready-room shell'],R)
Y=(29.04,30.16,31.27)
def build():
 C=bpy.data.collections.new(P+'Guard drying bay | open timber transom');S.collection.children.link(C);M=[]
 for n,c,r,k in [('Oiled dark oak',(.278,.152,.079),.69,0),('Carved honey oak',(.468,.285,.136),.73,0),('Deep edge shadow',(.216,.125,.068),.79,0),('Aged burnished bronze',(.464,.298,.137),.53,.62),('Salt-green enamel',(.212,.444,.377),.39,.05),('Ceramic ochre',(.612,.464,.249),.47,.02)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;s.inputs['Metallic'].default_value=k;M.append(m)
 def mesh(n,V,F,K):
  n=P+n;me=bpy.data.meshes.new(n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);C.objects.link(o)
 def extr(n,A,lo,hi,j,axis='y',k=None):
  L=len(A)
  V=[(u,d,v) if axis=='y' else (d,u,v) for d in (lo,hi) for u,v in A]
  F=[tuple(range(L-1,-1,-1)),tuple(range(L,2*L))]+[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)]
  mesh(n,V,F,[j,j]+[j if k is None else k]*L)
 def chev(n,x0,x1,z0,z1,y0,y1,j,r=.009,k=None):
  A=[(x0+r,z0),(x1-r,z0),(x1,z0+r),(x1,z1-r),(x1-r,z1),(x0+r,z1),(x0,z1-r),(x0,z0+r)]
  extr(n,A,y0,y1,j,k=k)
 chev('Continuous plinth seated on old lintel',7.002,7.499,31.416,31.493,29.008,31.302,0,.012,1)
 chev('Shaped bottom frame',7.401,7.522,31.46,31.547,29.008,31.302,0,.012,1)
 chev('Upper dark chamfer line',7.433,7.519,31.873,31.929,29.008,31.302,2,.009,0)
 chev('Long upper carved top rail',7.373,7.533,31.911,32.006,28.995,31.315,1,.013,0)
 chev('Upper wall ledger',6.982,7.086,31.891,31.986,29.008,31.302,0,.013,2)
 for j,y in enumerate(Y):
  A=[(6.984,31.927),(7.086,31.961),(7.437,31.985),(7.492,31.957),(7.494,31.889),(7.372,31.885),(7.213,31.818),(7.095,31.706),(7.051,31.548),(6.986,31.504)]
  extr(f'Seated swept roof bracket {j}',A,y-.042,y+.042,0,k=1)
  chev(f'Tenoned tall grille stile {j}',7.375,7.486,31.523,31.925,y-.039,y+.039,0,.012,1)
  chev(f'Facing stave and square shoulders {j}',7.481,7.527,31.524,31.930,y-.034,y+.034,1,.010,0)
  for k,z in enumerate((31.586,31.859)):
   A=[(y+.016*cos(i*pi/5),z+.016*sin(i*pi/5)) for i in range(10)]
   extr(f'Visible round bronze pin {j}-{k}',A,7.519,7.535,3,'x')
 for j in range(2):
  for k in range(4):
   z=31.560+k*.087
   A=[(7.351,z+.038),(7.363,z+.050),(7.482,z+.006),(7.482,z-.009),(7.469,z-.014),(7.351,z+.031)]
   extr(f'Open oak angled slat {j}-{k}',A,Y[j]+.033,Y[j+1]-.033,1 if k%2 else 0,k=1)
 # Repeated green lozenges and dark bronze stitch on the upper rail, not over the gap.
 for j in range(11):
  y=29.16+j*.2;z=31.956
  extr(f'Inset faience kite {j}',[(y-.039,z),(y,z-.024),(y+.039,z),(y,z+.024)],7.529,7.542,4,'x',3)
  extr(f'Light central stitch {j}',[(y-.013,z),(y,z-.010),(y+.013,z),(y,z+.010)],7.540,7.544,5,'x')
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==50,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 6.975<x<7.548 and 28.99<y<31.32 and 31.413<z<32.011,(o.name,tuple(v.co))
 h=bvh(obs,R);bear=clear=air=0
 for k in range(91):
  y=29.025+k*.025
  r=header((7.23,y,31.7),(0,0,-1),.45)
  n=h((7.23,y,31.7),(0,0,-1),.45)
  assert r and n and abs(r[0][2]-31.427)<.011 and n[0][2]>r[0][2]+.04,(y,r,n);bear+=1
  q=wall((7.3,y,31.967),(-1,0,0),.4)
  assert q and abs(q[0][0]-7)<.005,(y,q)
 for i in range(75):
  y=29.07+i*.03
  for j in range(35):
   z=29.05+j*.065
   assert not h((8.3,y,z),(-1,0,0),1.34),(y,z);clear+=1
 for y0,y1 in zip(Y,Y[1:]):
  for i in range(1,21):
   y=y0+.074+(y1-y0-.148)*i/21
   for k in range(3):
    z=31.560+k*.087+.064
    assert not h((7.9,y,z),(-1,0,0),.62),(y,z);air+=1
 return dict(stage='S487',open_transom_bays=2,closed_meshes=len(obs),old_header_seating_probes=bear,clear_reach_probes=clear,open_grille_probes=air,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S487 Guard drying-bay transom']='An open two-bay timber transom links the existing cloak-bay lintel to the ashlar head. Existing drying grate, wool, clearance and door stay unchanged. This is a static open grille, not a model of ventilation.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
