"""S485 lower tower landing ceiling."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S485 | '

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
R=((40.0,42.2),(58.10,59.62),(40.0,42.96))
P='S485 | '
old=[o for o in S.objects if not o.name.startswith(P)]
ceiling=bvh([o for o in old if o.name=='S91 | lower landing ceiling'],R)
def build():
 C=bpy.data.collections.new(P+'Lower tower turning bay | sea-glass coffers');S.collection.children.link(C);M=[]
 for n,c,r in [('Warm shellstone',(.53,.464,.346),.82),('Cut buff margins',(.69,.608,.46),.76),('Dusk blue limestone',(.272,.412,.431),.83),('Deep joint',(.157,.197,.199),.82),('Pale sea glaze',(.37,.65,.61),.38),('Ochre ceramic',(.71,.493,.252),.58)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;M.append(m)
 def prism(n,A,zb,zt,j,k=None):
  n=P+n;L=len(A);V=[(x,y,z) for z in (zb,zt) for x,y in A];F=[tuple(reversed(range(L))),tuple(range(L,2*L))]+[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)]
  me=bpy.data.meshes.new(n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p in me.polygons:p.material_index=j if p.index<2 or k is None else k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(n,me);C.objects.link(ob)
 def rect(n,x,y,w,h,z,t,j,c=.018,k=None):
  A=[(x-w+c,y-h),(x+w-c,y-h),(x+w,y-h+c),(x+w,y+h-c),(x+w-c,y+h),(x-w+c,y+h),(x-w,y+h-c),(x-w,y-h+c)]
  prism(n,A,z,t,j,k)
 # Bonding bed is inside the original ceiling at its top. Visible below only between the frames.
 rect('Continuous dark bedding',41.122,58.87,.986,.645,42.861,42.90,3)
 for s,y in enumerate((58.255,59.485)):
  rect(f'Long bedding course {s}',41.122,y,.982,.064,42.77,42.89,0)
  rect(f'Long carved lip {s}',41.122,y,.961,.033,42.743,42.777,1,.017,0)
 for i,x in enumerate((40.194,40.813,41.431,42.049)):
  rect(f'Transverse stone frame {i}',x,58.87,.063,.556,42.756,42.891,0)
  rect(f'Transverse soffit bead {i}',x,58.87,.027,.552,42.727,42.766,1,.012,0)
 for i,x in enumerate((40.503,41.122,41.740)):
  for j,y in enumerate((58.57,59.17)):
   rect(f'Shallow dressed coffer surround {i}-{j}',x,y,.239,.256,42.813,42.889,0,.055,1)
   rect(f'Seated sodalite stone field {i}-{j}',x,y,.200,.215,42.802,42.824,2,.055)
   A=[(x+.113*cos(t*pi/4+pi/4),y+.113*sin(t*pi/4+pi/4)) for t in range(8)]
   prism(f'Octagonal faience tablet {i}-{j}',A,42.79,42.81,4,5)
   if i==1:
    for n in range(4):
     a=n*pi/2;u,v=cos(a),sin(a)
     prism(f'Compass petal {j}-{n}',[(x+u*r-v*t,y+v*r+u*t) for r,t in ((.017,0),(.045,-.016),(.09,0),(.045,.016))],42.780,42.794,5)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==39,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-9,o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 40.12<x<42.12 and 58.17<y<59.56 and 42.72<z<42.901,(o.name,tuple(v.co))
 h=bvh(obs,R);fix=clear=0;below=100
 for i in range(33):
  x=40.16+i*.059
  for j in range(21):
   y=58.25+j*.061
   assert not h((x,y,40.01),(0,0,1),2.71),(x,y);clear+=1
   k=h((x,y,42.70),(0,0,1),.22)
   if k:
    b=ceiling((x,y,42.69),(0,0,1),.24);assert b and round(b[0][2],2)==42.88,(x,y,b);fix+=1;below=min(below,k[0][2])
 assert fix>580
 for y in (58.32,58.46,58.63,58.81,59.0,59.18,59.35,59.50):
  assert not h((39.60,y,42.71),(1,0,0),.50)
 return dict(stage='S485',coffers=6,closed_meshes=len(obs),ceiling_backing_checks=fix,clearance_checks=clear,lowest_sampled_soffit_z=below,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S485 Lower tower landing ceiling']='Six stone coffers with sea-glazed inserts at the landing turn. Original arch, treads, rails and two north blind bays retain their geometry. The shallow panel does not enter the doorway or flight.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
