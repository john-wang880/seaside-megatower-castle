"""S535 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S535 | '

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
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
X=35.25; SCALE=.83
R=((X-1.05,X+1.05),(58.65,60.80),(39.73,43.22))
old=[o for o in S.objects if not o.name.startswith(P)]
E=bvh(old,R)
def build():
 C=bpy.data.collections.new(P+'Bedded shellstone settle at Atlas Hall lantern pier');S.collection.children.link(C)
 M=[]
 for label,col in [('shellstone ivory',(.72,.62,.465)),('weathered buff',(.56,.478,.355)),('edge and mortar',(.384,.379,.324)),('aged chestnut',(.295,.171,.106)),('polished chestnut',(.404,.238,.133)),('smoked verdigris linen',(.162,.366,.353)),('sunlit linen',(.242,.442,.395)),('pale seam thread',(.565,.563,.389)),('dull brass',(.57,.433,.247))]:
  m=bpy.data.materials.new(P+label);m.diffuse_color=(*col,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.79
  if label=='dull brass':bs.inputs['Metallic'].default_value=.38
  M.append(m)
 def piece(name,V,F,K):
  d=bpy.data.meshes.new(P+name);d.from_pydata([(X+SCALE*x,y,40+z) for x,y,z in V],[],F);d.update()
  for m in M:d.materials.append(m)
  for f,k in zip(d.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  o=bpy.data.objects.new(P+name,d);C.objects.link(o)
 def rings(name,rows):
  V=[];F=[];K=[];n=len(rows[0][0]); mats=[k for _,k in rows]
  for j,(r,k) in enumerate(rows):
   V.extend(r)
   if j:
    for a in range(n):
     b=(a+1)%n;F.append(((j-1)*n+a,(j-1)*n+b,j*n+b,j*n+a));K.append(k)
  F.extend((tuple(reversed(range(n))),tuple(range(len(V)-n,len(V)))));K.extend((mats[0],mats[-1]))
  piece(name,V,F,K)
 def box(name,x0,x1,y0,y1,z0,z1,b,m0,m1):
  b=min(b,(x1-x0)*.16,(y1-y0)*.16,(z1-z0)*.16)
  def rect(Z,d,c):
   a,b1,cc,dd=x0+d,x1-d,y0+d,y1-d
   return [(a+c,cc,Z),(b1-c,cc,Z),(b1,cc+c,Z),(b1,dd-c,Z),(b1-c,dd,Z),(a+c,dd,Z),(a,dd-c,Z),(a,cc+c,Z)]
  rings(name,[(rect(z0,b,b*.75),m0),(rect(z0+b,0,b),m0),(rect(z1-b,0,b),m0),(rect(z1,b,b*.75),m1)])
 for s in (-1,1):
  xa,xb=sorted((s*.625,s*.983))
  box(f'Footing {s}',xa-.015,xb+.015,59.731,60.419,-.024,.096,.019,1,0)
  box(f'Eased ashlar pier {s}',xa,xb,59.759,60.429,.078,.363,.017,0,1)
  box(f'Cap springer {s}',xa-.018,xb+.018,59.739,60.430,.341,.428,.013,1,0)
 # A slightly recessed continuous joint bed prevents visually floating segment joints.
 V=[];F=[]
 for j in range(19):
  a=pi*j/18
  V.extend([(.660*cos(a),59.792,.111+.207*sin(a)),(.759*cos(a),59.792,.111+.303*sin(a)),(.759*cos(a),60.249,.111+.303*sin(a)),(.660*cos(a),60.249,.111+.207*sin(a))])
  if j:
   for k in range(4):
    b=(k+1)%4;F.append(((j-1)*4+k,(j-1)*4+b,j*4+b,j*4+k))
 F.extend(((0,1,2,3),(72,73,74,75)))
 piece('Recessed radial mortar bed',V,F,[2]*len(F))
 # Low nine-block elliptical arch. Slight butt joints are distinct from the open arch below.
 for j in range(9):
  a0=pi*j/9+.006;a1=pi*(j+1)/9-.006
  poly=[]
  for u,r,h in [(a0,.652,.199),(a1,.652,.199),(a1,.764,.306),(a0,.764,.306)]:
   poly.append((r*cos(u),.111+h*sin(u)))
  V=[(u,v,w) for v in (59.767,60.253) for u,w in poly]
  F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
  piece(f'Cut arch voussoir {j+1:02d}',V,F,[0 if j%3 else 1,1,2,1,0,1])
 box('Recessed oak load header',-.918,.918,59.782,60.252,.389,.443,.016,3,3)
 def notched(Z,t):
  L=1.02-t;F=59.687+t;B=60.421-t;G=.320+t;D=60.253-t
  return [(-L+.019,F,Z),(L-.019,F,Z),(L,F+.019,Z),(L,B-.019,Z),(L-.019,B,Z),(G+.018,B,Z),(G,B-.018,Z),(G,D+.018,Z),(G-.018,D,Z),(-G+.018,D,Z),(-G,D+.018,Z),(-G,B-.018,Z),(-G-.018,B,Z),(-L+.019,B,Z),(-L,B-.019,Z),(-L,F+.019,Z)]
 rings('Solid chestnut seat with fitted pier notch',[(notched(.415,.012),3),(notched(.431,0),3),(notched(.477,0),3),(notched(.491,.012),4)])
 for s in (-1,1):
  a,b=sorted((s*.315,s*.991))
  box('Chestnut back rail ' + str(s),a,b,60.331,60.428,.476,.841,.015,3,4)
  Xc=s*.481; Y=60.001
  def layer(Z,rx,ry):
   rr=min(.069,ry*.53)
   return [(Xc+cx+rr*cos(az+j*pi/10),Y+cy+rr*sin(az+j*pi/10),Z) for cx,cy,az in [(rx-rr,ry-rr,0),(-rx+rr,ry-rr,pi/2),(-rx+rr,-ry+rr,pi),(rx-rr,-ry+rr,3*pi/2)] for j in range(6)]
  rings('Rounded flax seat pad '+str(s),[(layer(.487,.422,.203),5),(layer(.507,.452,.23),5),(layer(.515,.454,.235),7),(layer(.524,.454,.234),5),(layer(.555,.448,.22),5),(layer(.566,.422,.193),6),(layer(.572,.389,.170),6)])
  box('Bronze rail fix '+str(s),s*.815-.038,s*.815+.038,60.319,60.345,.643,.721,.012,8,8)
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name);assert len(obs)==24,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-6 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 assert max(v.co.z for o in obs for v in o.data.vertices)<40.85
 def tri_tree(objects):
  vv=[];ff=[]
  for o in objects:
   dd=o.data;dd.calc_loop_triangles();k=len(vv);vv.extend(o.matrix_world@v.co for v in dd.vertices)
   ff.extend(tuple(k+i for i in t.vertices) for t in dd.loop_triangles)
  return BVHTree.FromPolygons(vv,ff,all_triangles=True)
 L=tri_tree([o for o in old if o.name.startswith('S275 | Pier 3')])
 assert not L.overlap(tri_tree(obs)), 'Existing pier/lantern geometry must not meet the settle'
 N=bvh(obs,R)
 approach=foot=opening=top=wall=bay=0
 for i in range(35):
  x=X+SCALE*(-.95+i*.055)
  for y in (58.76,58.95,59.15,59.34,59.49,59.58):
   q=E((x,y,40.94),(0,0,-1),2.18);assert q and abs(q[0][2]-40)<.014,(x,y,q)
   assert not N((x,y,40.94),(0,0,-1),2.18);approach+=1
 for s in (-1,1):
  for u in (.68,.74,.80,.86,.92):
   x=X+SCALE*s*u
   for y in (59.82,59.93,60.04,60.16,60.28,60.36):
    f=E((x,y,40.95),(0,0,-1),1.03);assert f and abs(f[0][2]-40)<.012,(x,y,f)
    q=N((x,y,39.9),(0,0,1),.17);assert q and q[0][2]<40,(x,y,q);foot+=1
 for i in range(25):
  u=-.50+i/24
  assert not N((X+SCALE*u,59.66,40.158),(0,1,0),.53),(u,);opening+=1
 for s in (-1,1):
  for i in range(13):
   x=X+SCALE*(s*.481+(i-6)*.054)
   for y in (59.847,59.900,59.975,60.055,60.125,60.167):
    f=E((x,y,40.80),(0,0,-1),.9);assert f and abs(f[0][2]-40)<.015,(x,y,f)
    q=N((x,y,40.81),(0,0,-1),.40);assert q and 'flax' in q[1] and q[0][2]>=40.55,(x,y,q);top+=1
 for x in (X-.8*SCALE,X-.6*SCALE,X-.41*SCALE,X+.41*SCALE,X+.6*SCALE,X+.8*SCALE):
  for z in (40.58,40.66,40.72,40.79):
   e=E((x,60.23,z),(0,1,0),.27);q=N((x,60.23,z),(0,1,0),.27)
   assert e and q and abs(e[0][1]-60.42)<.015 and .06<e[0][1]-q[0][1]<.12,(x,z,e,q);wall+=1
 for X0 in (33,37.5):
  for i in range(25):
   x=X0-.91+i*.076
   for z in (40.22,40.49,40.85,41.075,41.5,42.17,42.90,43.16):
    assert not N((x,59.4,z),(0,1,0),1.4)
    bay+=1
 for i in range(17):
  x=X+(i-8)*.095
  for z in (40.97,41.05,41.30,41.68,42.06):
   assert not N((x,59.55,z),(0,1,0),1.1)
   bay+=1
 return dict(stage='S535',closed_mesh_parts=len(obs),existing_pier_mesh_overlap=0,approach_probes=approach,bedded_footing_probes=foot,open_under_arch_probes=opening,pad_clearance_probes=top,rail_wall_junction_probes=wall,untouched_window_light_probes=bay,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S535 Atlas Hall lantern pier settle']='Limestone ashlar and a low open arch carry a chestnut window seat, with dull bronze mounts and two sea-green flax pads. Older floor, hall circulation and the neighboring bays are retained.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
