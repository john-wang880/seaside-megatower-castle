"""S523 family sitting room west portal."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S523 | '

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
R=((5.50,10.95),(44.97,48.12),(28.79,31.95))
old=[o for o in S.objects if not o.name.startswith(P)]
W=bvh([o for o in old if o.name.startswith('S89 | private wing corridor wall')],R)
E=bvh(old,R)
F=bvh([o for o in old if o.name.startswith('S89 |') and 'floor' in o.name],R)
yc=46.3;zs=31.064
pal=[('Shell lime',(.637,.569,.439),.84),('Quarried cream',(.711,.639,.489),.85),('Warm grain',(.565,.464,.339),.86),
     ('Blue-green salt glaze',(.194,.372,.362),.62),('Sea-gray slate',(.249,.330,.367),.86),
     ('Dove gray grooved slate',(.330,.383,.398),.85),('Wave crest limestone',(.796,.694,.507),.83),('Soft ecru',(.674,.591,.455),.89)]
def build():
 C=bpy.data.collections.new(P+'Family sitting room | fitted west portal');S.collection.children.link(C);M=[]
 for name,c,r in pal:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;M.append(m)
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
 profile=((7.248,.17),(7.274,0),(7.626,0),(7.664,.138),(7.675,.229),(7.657,.287),
          (7.674,.385),(7.674,.837),(7.651,.956),(7.620,1),(7.277,1),(7.243,.915),(7.228,.811),(7.228,.355),(7.254,.272))
 for i in range(15):
  a=i*pi/15+.0030;b=(i+1)*pi/15-.0030
  def ring(t):
   c,s=cos(t),sin(t)
   return [(x+(.019 if i==7 and x>7.63 else 0),yc+(.724+.298*u)*c,zs+(.357+(.231 if i==7 else .193)*u)*s) for x,u in profile]
  k=(0,7,1,0,1,7,1,6,1,0,1,7,1,0,7)[i]
  sweep('Lime-arch radial wedge %02d'%(i+1),[ring(a+(b-a)*j/8) for j in range(9)],[1,k,1,k,3,k,k,0,1,k,k,k,k,3,k],k)
 for s,side in [(-1,'South'),(1,'North')]:
  for j,(a,b,scale) in enumerate([(28.986,29.167,1.026),(29.169,29.403,1.002),(29.407,29.712,1),
    (29.716,30.025,1),(30.029,30.338,1),(30.342,30.653,1),(30.657,30.939,1),(30.941,31.068,1.035)]):
   fac=1 if j in (0,7) else .82
   def rr(z,df):
    return [(7.45+(x-7.45)*fac*scale, yc+s*(.724+.298*(.5+(u-.5)*scale*df)), z) for x,u in profile]
   k=(4,0,7,1,7,0,1,0)[j]
   sweep(side+' bedded jamb course %02d'%(j+1),[rr(a,.95),rr(a+.008,1),rr(b-.008,1),rr(b,.95)],[k,k,k,k,3 if j==7 else k,k,k,k,k,k,k,k,k,3 if j==7 else k,k],k)
 # Thin dark slate sill is cambered to the floor, leaving no raised lip at either face.
 for i in range(4):
  y0=45.542+i*.3795;y1=y0+.3745
  rings=[]
  for x,z in [(7.238,29.005),(7.292,29.014),(7.611,29.016),(7.661,29.005)]:
   rings.append([(x,y0,28.989),(x,y1,28.989),(x,y1,z),(x,y0,z)])
  sweep('Foot-worn flush sill tile %d'%(i+1),rings,[4,4,(5 if i%2 else 4),4],4)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==35
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-8,o.name;bm.free()
  assert all(7.214<v.co.x<7.703 and 45.26<v.co.y<47.34 and 28.978<v.co.z<31.662 for v in o.data.vertices),o.name
 H=bvh(obs,R)
 jamb=head=threshold=clear=turn=0
 for side in (-1,1):
  for i in range(29):
   z=29.17+i*.064
   for j in range(7):
    x=7.317+j*.0431
    w=W((x,yc+side*.11,z),(0,side,0),1)
    h=H((x,yc+side*.11,z),(0,side,0),1)
    if w and h:
     assert .055<side*(w[0][1]-h[0][1])<.098,(side,x,z,w,h)
     jamb+=1
 for i in range(15):
  y=yc-.357+i*.051
  for j in range(9):
   x=7.312+j*.034
   w=W((x,y,31.01),(0,0,1),.66)
   h=H((x,y,31.01),(0,0,1),.66)
   assert w and h and w[0][2]>h[0][2] and w[0][2]-h[0][2]<.173,(x,y,w,h)
   head+=1
 for i in range(42):
  y=45.642+i*.0321
  for x in (7.283,7.359,7.436,7.516,7.595,7.642):
   w=F((x,y,29.12),(0,0,-1),.18)
   h=H((x,y,29.12),(0,0,-1),.18)
   assert h and 29.005<=h[0][2]<29.019 and (not w or -0.003<h[0][2]-w[0][2]<.023),(x,y,w,h)
   threshold+=1
  for j in range(43):
   z=29.039+j*.05
   assert not H((6.47,y,z),(1,0,0),3.08),(y,z,'new')
   assert not E((6.47,y,z),(1,0,0),3.08),(y,z,E((6.47,y,z),(1,0,0),3.08))
   clear+=1
 for i in range(32):
  x=8.124+i*.049
  for j in range(28):
   z=29.075+j*.069
   assert not H((x,46.78,z),(0,-1,0),1.12),(x,z,'new')
   assert not E((x,46.78,z),(0,-1,0),1.12),(x,z,E((x,46.78,z),(0,-1,0),1.12))
   turn+=1
 assert jamb>360,jamb
 return dict(stage='S523',closed_mesh_batches=len(obs),radial_shellstone_stones=15,jamb_wall_bearing_probes=jamb,original_lintel_overlap_probes=head,flush_sill_samples=threshold,through_width_m=1.3161,sampled_head_height_m=2.131,original_continuous_walk_rays=clear,room_side_turn_checks=turn,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S523 Family sitting room west portal']='A fitted two-faced shellstone frame and shallow cambered slate sill in the original family sitting room west entrance. Entrance and existing privacy screens retained. Static interior.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
