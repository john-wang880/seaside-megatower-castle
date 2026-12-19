"""S491: two raised ceramic rests along vaulted bath wall."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S491 | '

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
R=((30.04,31.76),(59.82,62.78),(29,31.22))
old=[o for o in S.objects if not o.name.startswith(P)]
wall=bvh([o for o in old if o.name.startswith('S100 | east wall staggered face course')],R)
Y=(60.818,61.413,61.797)
def build():
 C=bpy.data.collections.new(P+'Vaulted bath | fitted wash ledge');S.collection.children.link(C);M=[]
 for n,c,r,m in [('Pale wet-shell limestone',(.596,.542,.432),.67,0),('Ivory wear band',(.716,.651,.51),.57,0),('Blue gray joint recess',(.278,.383,.382),.82,0),('Deep green vitreous ceramic',(.177,.414,.352),.28,0),('Lighter rim glaze',(.36,.624,.514),.32,0),('Bronze pin ends',(.563,.366,.184),.48,.44),('Soapstone ivory tablet',(.711,.690,.564),.69,0)]:
  q=bpy.data.materials.new(P+n);q.diffuse_color=(*c,1);q.use_nodes=True;s=q.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;s.inputs['Metallic'].default_value=m;M.append(q)
 def mesh(n,V,F,K,sm=False):
  n=P+n;me=bpy.data.meshes.new(n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k;p.use_smooth=sm and len(p.vertices)==4
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free();o=bpy.data.objects.new(n,me);C.objects.link(o)
 def prism(n,A,lo,hi,j,k=None,axis='y'):
  L=len(A);V=[(u,v,d) if axis=='z' else ((u,d,v) if axis=='y' else (d,u,v)) for d in (lo,hi) for u,v in A];F=[tuple(range(L-1,-1,-1)),tuple(range(L,2*L))]+[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)]
  mesh(n,V,F,[j,j]+[j if k is None else k]*L)
 bays=((60.662,60.959),(61.274,61.954))
 def sight(A,y0,y1):
  return [(x,y0+(y1-y0)*t) for x,t in A]
 for i,(lo,hi) in enumerate(bays):
  A=[(31.684,0),(31.622,.01),(31.573,.04),(31.538,.10),(31.528,.20),(31.528,.80),(31.539,.90),(31.567,.97),(31.618,.996),(31.684,1),(31.696,.976),(31.696,.024)]
  prism(f'Dressed shellstone between piers {i}',sight(A,lo,hi),30.714,30.783,0,0,'z')
  B=[(31.538,.19),(31.553,.15),(31.568,.145),(31.564,.206),(31.564,.79),(31.579,.851),(31.560,.891),(31.541,.839)]
  prism(f'Ivory front wearing edge {i}',sight(B,lo,hi),30.774,30.791,1,0,'z')
 for i,y in enumerate(Y):
  a=[(31.695,30.766),(31.624,30.766),(31.565,30.754),(31.561,30.716),(31.589,30.693),(31.62,30.685),(31.65,30.658),(31.664,30.596),(31.691,30.582),(31.696,30.605)]
  prism(f'Seated carved corbel {i}',a,y-.045,y+.045,0,1)
  a=[(y-.018,30.711),(y,30.68),(y+.018,30.711),(y,30.737)]
  prism(f'Green corbel inlay {i}',a,31.556,31.567,3,4,'x')
  for z in (30.629,):
   a=[(y+.010*cos(j*pi/8),z+.010*sin(j*pi/8)) for j in range(16)]
   prism(f'Bronze set pin {i}',a,31.652,31.672,5,2,'x')
 for i,y in enumerate((60.816,61.611)):
  # A single watertight cup mesh with a visibly hollow interior.
  x=31.609;N=32;V=[];F=[];K=[]
  rows=[(.87,30.779),(.99,30.795),(1.02,30.818),(.93,30.83),(.77,30.828),(.69,30.806),(.61,30.799)]
  for a,(r,z) in enumerate(rows):
   for j in range(N):
    h=j*2*pi/N;q=1+.028*cos(8*h)
    V.append((x+.070*r*q*cos(h),y+(.111 if i==0 else .180)*r*q*sin(h),z+.0017*sin(2*h+i)))
  F.append(tuple(range(N-1,-1,-1)));K.append(3)
  for a in range(len(rows)-1):
   for k in range(N):
    p=a*N;n=(k+1)%N
    F.append((p+k,p+n,p+n+N,p+k+N));K.append(4 if a in (2,3) else 3)
  F.append(tuple((len(rows)-1)*N+j for j in range(N)));K.append(3)
  mesh(f'Shallow scalloped glazed rest {i}',V,F,K,True)
 p=[(31.609+.041*cos(j*pi/8),60.816+.055*sin(j*pi/8)) for j in range(16)]
 prism('Single pale soap tablet',p,30.798,30.835,6,1,'z')
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==16,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 31.524<x<31.702 and 60.658<y<61.958 and 30.577<z<30.84,(o.name,tuple(v.co))
  a=[v.co.y for v in o.data.vertices];assert max(a)<60.961 or min(a)>61.271,o.name
 H=bvh(obs,R);b=c=d=0
 for y in Y:
  for j in range(13):
   yy=y-.026+j*.0042
   for z in (30.611,30.634,30.652):
    w=wall((31.52,yy,z),(1,0,0),.2);h=H((31.52,yy,z),(1,0,0),.2)
    assert w and h and abs(w[0][0]-31.672)<.004 and h[0][0]<w[0][0],(yy,z,w,h);b+=1
 for i in range(47):
  y=59.88+.06*i
  for j in range(24):
   x=30.26+.053*j
   assert not H((x,y,29.3),(0,0,1),1.86),(x,y);c+=1
  for z in (29.3,29.5,29.7,29.9,30.1,30.25,30.38,30.5):
   assert not H((31.46,y,z),(1,0,0),.29),(y,z);d+=1
 return dict(stage='S491',closed_meshes=len(obs),fitted_shellstone_ledges=2,ceramic_rests=2,old_wall_bearings=b,clear_bath_path_rays=c,clear_waterline_and_glaze=d,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S491 Slate bath fitted wash ledge']='Two shallow stone ledges fit between existing piers above the emerald course, each with a hollow glazed rest. Existing water and hardware remain, as do the original walking and sight lines.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
