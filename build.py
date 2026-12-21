"""S526 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S526 | '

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
from random import Random
R=((-149,-129),(52,66),(29,58))
LAYERS=[
 (-148,-142.2,55.03,.21,1.13,1.96,.9),
 (-147.45,-142.3,57.53,.12,.69,1.24,2.16),
 (-137.04,-131.62,59.59,.23,.53,1.78,1.02),
 (-147.15,-143.36,60.02,-.05,.51,1.19,2.9),
]
clear_curves=[
 (-141.85,-138.17,53.1,7.9,.33),
 (-147.6,-132.35,63.05,.19,.45),
]
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);verify='verify' in args
base=[o for o in S.objects if not o.name.startswith(P)]
T=bvh([o for o in base if o.name.startswith('V002 | western headland')],R)
E=bvh([o for o in base if not o.name.startswith(('V002 | western headland','Open sea |','Broken coastal surf'))],R)
def ground(x,y):
 s=T((x,y,R[2][1]-.2),(0,0,-1),R[2][1]-R[2][0]-.2)
 assert s,(x,y)
 return s[0][2]
pal=[('Bluish weathered cleavage',(.28,.321,.338)),('Darker blue cleavage',(.198,.244,.268)),('Pale mica seam',(.455,.458,.414)),('Lichen gray cap',(.351,.386,.336)),('Warm silt stain',(.386,.33,.273)),('Subsurface ash blue',(.192,.211,.221)),('Green-gray edge',(.272,.335,.306)),('Soft heather turf',(.309,.349,.254))]
# Each varying cross-section leaves the first two courses under the hill and the landward rear bed buried.
plist=[(-.76,-.24),(-.99,-.061),(-.90,.11),(-.79,.30),(-.655,.635),(-.571,.68),(-.525,.80),(-.31,.94),(-.03,.79),(.23,.56),(.53,.34),(.93,-.115),(.72,-.28)]
def shape(row,seed):
 x0,x1,y0,a,w,h,j=row; rng=Random(seed);rings=[]
 for i in range(max(11,round((x1-x0)*3))):
  N=max(11,round((x1-x0)*3));t=i/(N-1)
  x=x0+(x1-x0)*t
  y=y0+a*t+.21*sin(2*pi*t+j)+.11*sin(t*5*pi+j)
  # Feather into the older land at the butt ends; damp the random crest near bedding.
  swell=(.18+.82*sin(pi*t)**.59)*(1+.14*sin(3.3*pi*t+j)+.09*cos(i*1.62))
  ww=w*(.58+.42*sin(pi*t)**.55)*(1+.09*sin(t*5+j))
  slab=[]
  for k,(s,d) in enumerate(plist):
   Y=y+s*ww+(rng.random()-.5)*.14*(.22+swell)
   X=x+.12*sin(s*2.8+t*4.1+j)*(sin(pi*t)**.8)
   z=ground(X,Y)+(d*h*swell if d>0 else d*h)-.04
   slab.append((X,Y,z))
  rings.append(slab)
 return rings
def build():
 C=bpy.data.collections.new(P+'Exposed bands and storm-weathered joints');S.collection.children.link(C);M=[]
 for name,c in pal:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True
  s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.91;M.append(m)
 for i,row in enumerate(LAYERS):
  rings=shape(row,52691+i);w=len(plist);n=len(rings);V=sum(rings,[])
  F=[tuple(reversed(range(w)))];K=[1]
  for y in range(n-1):
   for k in range(w):
    a=y*w+k;b=y*w+(k+1)%w;u=(a,b,b+w,a+w)
    m=(5,1,4,0,2,0,3,0,3,6,7,5,5)[k]
    if k in (3,5,7,8,9) and (y*17+31*i+k)%11<3:m=(4 if k<7 else 6)
    F += [(u[0],u[1],u[2]),(u[0],u[2],u[3])] if k in (3,6,7,9,10) else [u]
    K += [m,m] if k in (3,6,7,9,10) else [m]
  F.append(tuple(range((n-1)*w,n*w)));K.append(1)
  name=P+f'Inclined slate stratum {i+1:02d}'
  m=bpy.data.meshes.new(name);m.from_pydata(V,[],F)
  for mat in M:m.materials.append(mat)
  for f,k in zip(m.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(name,m);C.objects.link(o)
def qa():
 obs=sorted([o for o in S.objects if o.name.startswith(P)],key=lambda o:o.name);assert len(obs)==len(LAYERS)
 embedded=face=free=lead=0;highest=0; clashes=[]
 for i,o in enumerate(obs):
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
  w=len(plist)
  for k,v in enumerate(o.data.vertices):
   x,y,z=v.co;g=ground(x,y);h=z-g
   if k%w in (0,11,12):
    assert h<-.1,(o.name,k,x,y,h)
    embedded+=1
   if h>.10:
    c=E((x,y,z+.20),(0,0,-1),h+.18)
    if c and c[0][2]>g+.055:clashes.append((i+1,round(x,2),round(y,2),round(h,2),c[1]))
    face+=1;highest=max(highest,h)
 assert not clashes,(len(clashes),clashes[::max(1,len(clashes)//15)][:18])
 H=bvh(obs,R)
 for x0,x1,y0,dy,z0 in clear_curves:
  for i in range(61):
   t=i/60;x=x0+t*(x1-x0)
   for j in range(7):
    y=y0+t*dy+(j-3)*z0/3
    assert not H((x,y,R[2][1]-.2),(0,0,-1),R[2][1]-R[2][0]-.2),(x,y)
    free+=1
 for x0,x1,y0,a,w,h,j in LAYERS:
  for k in range(2,19):
   t=k/20;x=x0+t*(x1-x0);y=y0+a*t+.21*sin(2*pi*t+j)+.11*sin(t*5*pi+j)
   s=H((x,y,R[2][1]-.2),(0,0,-1),R[2][1]-R[2][0]-.2)
   if s and s[0][2]>ground(x,y)+.16:lead+=1
 assert lead>len(LAYERS)*11 and embedded>150 and highest>.9,(lead,embedded,highest)
 return dict(stage='S526',closed_bedded_layers=len(obs),buried_boundary_vertices=embedded,prior_feature_clearance_samples=face,unblocked_corridor_probes=free,exposed_centerline_hits=lead,max_sample_relief=round(highest,4),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S526 Exposed cleavage slope']='Segmented blue slate exposures, mica seams and embedded shallow slopes. Static terrain, existing shore and paths unchanged.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
