"""S483 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S483 | '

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
R=((78.7,82.8),(28.02,38.73),(28.75,33.39))
old=[o for o in S.objects if not o.name.startswith(P)]
rafters=bvh([o for o in old if o.name.startswith('S180 | Visible shaped rafter')],R)
tiles=bvh([o for o in old if o.name.startswith('S180 | Continuous marine slate water plane')],R)
Y=(28.23,30.89,33.62,36.34,38.52)
Z={}
def top(x,y):
 h=rafters((x,y,31.64),(0,0,1),1.75)
 assert h,(x,y);return h[0][2]
sides=((79.28,80.37,79.80),(82.20,81.16,81.70))
def build():
 C=bpy.data.collections.new(P+'Covered court | braced roof bays');S.collection.children.link(C);M=[]
 for n,c,r,k in [('Oiled chestnut frame',(.265,.137,.061),.68,0),('Hand-scraped amber wood',(.398,.237,.115),.64,0),('End grain and cut chamfers',(.326,.177,.078),.73,0),('Dark patinated ferrules',(.117,.235,.210),.42,.45),('Hammered brass stud',(.491,.308,.138),.41,.57)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;s.inputs['Metallic'].default_value=k;M.append(m)
 def obj(n,V,F,K):
  n=P+n;me=bpy.data.meshes.new(n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p,i in zip(me.polygons,K):p.material_index=i
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  a=bpy.data.objects.new(n,me);C.objects.link(a)
 def beam(n,A,B,w,d,m):
  a,b=Vector(A),Vector(B);direction=(b-a).normalized();U=direction.cross(Vector((0,0,1))).normalized();D=direction.cross(U).normalized()
  r=.013
  shape=((-w+r,-d),(w-r,-d),(w,-d+r),(w,d-r),(w-r,d),(-w+r,d),(-w,d-r),(-w,-d+r))
  V=[tuple(p+U*x+D*z) for p in (a,b) for x,z in shape]
  F=[tuple(reversed(range(8))),tuple(range(8,16))]+[(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)]
  obj(n,V,F,[2 if m<3 else m]*2+[m if i%2==0 else (2 if m<3 else m) for i in range(8)])
 def peg(n,x,y,z):
  V=[(x+.024*cos(i*pi/8),y+.024*sin(i*pi/8),z+d) for d in (-.013,.009) for i in range(16)]
  F=[tuple(range(15,-1,-1)),tuple(range(16,32))]+[(i,(i+1)%16,(i+1)%16+16,i+16) for i in range(16)]
  obj(n,V,F,[4]*len(F))
 for j,(outer,inner,PX) in enumerate(sides):
  s='West' if not j else 'East'
  # Longitudinal binders sit tight under the five principal rafters.
  RZ=top(PX,Y[0])-.049
  beam(s+' tenoned longitudinal binder',(PX,28.142,RZ),(PX,38.611,RZ),.077,.060,0)
  for i in range(4):
   a,b=Y[i],Y[i+1];c=.5*(a+b)
   # Each pair alternates between the low and high part of the slope.
   for k,(x0,y0,x1,y1) in enumerate(((outer,a,inner,b),(inner,a,outer,b))):
    z0=top(x0,y0)-.059;z1=top(x1,y1)-.059
    beam(f'{s} bay {i+1} raking brace {k+1}',(x0,y0,z0),(x1,y1,z1),.061,.073 if k==0 else .056,1 if (i+k)%3 else 0)
    for o,(x,y,z) in enumerate(((x0,y0,z0),(x1,y1,z1))):
     pth=.065 if k==0 else .049
     peg(f'{s} bay {i+1} pegged lap {k}-{o}',x,y,z-pth)
   cz=RZ-.069
   beam(f'{s} bay {i+1} bridge ferrule across binder',(PX,c-.055,cz),(PX,c+.055,cz),.090,.032,3)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==58,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-9,o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 79.15<x<82.34 and 28.09<y<38.67 and 31.94<z<33.22,(o.name,tuple(v.co))
 h=bvh(obs,R);fix=clear=0
 for outer,inner,x in sides:
  for y in Y:
   for a in (outer,inner,x):
    z=top(a,y);g=h((a,y,31.65),(0,0,1),1.65)
    assert g and -.15<g[0][2]-z<-.020,(a,y,z,g);fix+=1
 for i in range(37):
  x=79.45+i*.073
  for j in range(70):
   y=27.75+j*.174
   assert not h((x,y,28.86),(0,0,1),3.02),(x,y);clear+=1
 for i in range(24):
  x=79.21+i*.131
  for j in range(36):
   y=28.18+j*.301
   a=h((x,y,33.39),(0,0,-1),1.7)
   if a:
    b=tiles((x,y,33.39),(0,0,-1),1.7)
    assert b and b[0][2]-a[0][2]>.04,(a,b)
 return dict(stage='S483',braced_roof_bays=4,diagonal_timber_members=16,closed_units=len(obs),old_rafter_bearing_probes=fix,clear_walkway_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S483 Covered court braced roof bays']='Tenoned binders and opposing braces give the four roof bays a visible frame within the old shaped rafters. Pavement, shelf bays, gutters and open side passages retained. This is represented joinery, not a structural simulation.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
