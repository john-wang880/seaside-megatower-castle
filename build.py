"""S513 stair mouth geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S513 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]); verify='verify' in sys.argv
old=[o for o in S.objects if not o.name.startswith(P)]
R=((40.21,42.35),(57.85,58.30),(39.73,42.96))
linings=[o for o in old if o.name.startswith(('S91 | flight 1 wall lining','S91 | flight 1 ceiling lining','S91 | lower landing ceiling','S91 | lower east landing wall'))]
existing=bvh(linings,R)
CX=41.3; SPR=42.12
def build():
 C=bpy.data.collections.new(P+'Lower tower turn | stair mouth arch'); S.collection.children.link(C)
 M=[]
 for n,c in [('Warm shellstone',(.56,.482,.364)),('Cut honey arris',(.70,.589,.421)),('Dusk blue slate',(.224,.343,.355)),('Deep setting joint',(.29,.264,.219)),('Sea-washed brass',(.57,.376,.195)),('Sea green glaze',(.275,.492,.457))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.45 if n.endswith('glaze') else .78
  if n.endswith('brass'):p.inputs['Metallic'].default_value=.57
  M.append(m)
 def prism(n,A,y0,y1,j,k=None):
  N=len(A);V=[(x,y,z) for y in (y0,y1) for x,z in A]
  F=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
  name=P+n;me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p in me.polygons:p.material_index=j if p.index<2 or k is None else k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);C.objects.link(o)
 def rect(n,a,b,c,d,f,g,j,r=.009,k=None):
  prism(n,[(a+r,c),(b-r,c),(b,c+r),(b,d-r),(b-r,d),(a+r,d),(a,d-r),(a,c+r)],f,g,j,k)
 # Re-entrant stone throat preserved; joints on the visible face continue the stair lining.
 for k,s in enumerate((-1,1)):
  rit=lambda a,b:sorted((CX+s*a,CX+s*b))
  a,b=rit(.805,.934)
  rect(f'Fitted continuous jamb bed {k}',a,b,40.005,42.156,58.080,58.153,3)
  for i,(z,t) in enumerate(zip((40.013,40.19,40.556,40.925,41.294,41.663,42.031),(40.182,40.548,40.917,41.286,41.655,42.023,42.12))):
   a,b=rit(.807+(i%3)*.003,.925)
   rect(f'Dressed jamb course {k}-{i}',a,b,z,t,58.085,58.188+(.006 if i in (0,6) else 0),0,.009,1)
  a,b=rit(.809,.840)
  rect(f'Glazed jamb arris {k}',a,b,40.197,42.112,58.171,58.198,2,.008)
  a,b=rit(.804,.944)
  rect(f'Springing ledge {k}',a,b,42.109,42.142,58.081,58.202,1,.007)
 def band(n,r0,h0,r1,h1,a,b,f,g,j,k=None):
  count=48 if b-a>2 else 5;angles=[a+(b-a)*i/count for i in range(count+1)]
  pts=[(CX+r1*cos(t),SPR+h1*sin(t)) for t in angles]+[(CX+r0*cos(t),SPR+h0*sin(t)) for t in reversed(angles)]
  prism(n,pts,f,g,j,k)
 band('Arch continuous bedding',.808,.485,.938,.761,0,pi,58.082,58.153,3)
 for i in range(13):
  a,b=i*pi/13+.006,(i+1)*pi/13-.006
  band(f'Tapered stair arch voussoir {i+1:02}',.814,.489,.932,.760,a,b,58.083,58.19+(.009 if i==6 else .002*(i%3)),0,1)
  band(f'Slate line on lintel {i+1:02}',.821,.509,.850,.548,a+.002,b-.002,58.175,58.207,2)
 rect('Keystone bed into ceiling',41.245,41.355,42.850,42.887,58.114,58.168,0,.008)
 # A single bronze compass head turns the eye toward the uphill flight.
 for i in range(3):
  x=CX+(.048*(i-1));z=42.746+(i==1)*.020
  prism(f'Cast brass keystone inset {i+1}',[(x,z-.040),(x+.019,z-.015),(x+.018,z+.025),(x,z+.042),(x-.018,z+.025),(x-.019,z-.015)],58.191,58.212,4,5)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)]; assert len(obs)==51,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 40.35<x<42.25 and 58.07<y<58.22 and 40<z<42.889, (o.name,tuple(v.co))
 h=bvh(obs,R);support=clear=0
 for z in (40.27,40.62,41.00,41.37,41.74,42.061):
  for side in (-1,1):
   x=CX+side*.917
   assert h((x,58.24,z),(0,-1,0),.2),(x,z)
   assert existing((x,58.255,z),(0,-1,0),.25),(x,z)
   support+=1
 assert h((CX,58.24,42.875),(0,-1,0),.2)
 assert existing((CX,58.235,42.89),(0,-1,0),.2)
 for i in range(53):
  for j in range(60):
   x=40.52+i*.030; z=40.025+j*.037
   assert not h((x,58.27,z),(0,-1,0),.50),(x,z)
   clear+=1
 for x in (40.51,42.09):
  for z in (41.10,41.14,41.175):
   assert not h((x,58.26,z),(0,-1,0),.45),(x,z)
 return dict(stage='S513',closed_meshes=len(obs),paired_dressed_jambs=2,stone_arch_segments=13,wall_and_ceiling_seat_checks=support+1,clear_stair_mouth_rays=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S513 Lower tower stair mouth']='Dressed shellstone stair portal with a dark slate ribbon and bronze keystone. Preserves the landing turn, railing approach and clear flight.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
