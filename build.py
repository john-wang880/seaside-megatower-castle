"""S453 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S453 | '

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
from math import sin,cos,pi,tau,sqrt
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-73,-67),(-26,-19),(18,25))
old=[o for o in S.objects if not o.name.startswith(P)]
E=bvh([o for o in old if o.name.startswith(('S97 |','S98 |','S331 |','V002 | western headland','V008 | coastal rock'))],R)
def ground(x,y):
 q=E((x,y,22),(0,0,-1),3);assert q,(x,y);return q
xs=(-70.82,-69.02);ys=(-24.02,-21.15);yc=-22.585
def roof(y):return 23.49-.37*abs(y-yc)
def build():
 C=bpy.data.collections.new(P+'West contour stair | open-sided slate hood');S.collection.children.link(C)
 palette=(('Shellstone footing',(.521,.479,.405)),('Worn ashlar bevel',(.625,.554,.446)),('Smoked oak core',(.306,.182,.101)),('Warm oak easing',(.448,.290,.157)),('Deep teal-grey slate',(.200,.300,.309)),('Blue grey split slate',(.263,.370,.383)),('Weathered fern slate',(.303,.364,.346)),('Aged bronze balance strap',(.288,.376,.305)))
 M=[]
 for n,c in palette:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.79;M.append(m)
 def loop(a,b,c,d,e):return [(a+e,c),(b-e,c),(b,c+e),(b,d-e),(b-e,d),(a+e,d),(a,d-e),(a,c+e)]
 def solid(n,L,K):
  v=sum(L,[]);m=len(L[0]);F=[tuple(range(m))];a=[K[0]]
  for j in range(len(L)-1):
   for i in range(m):
    k=j*m+i;l=j*m+(i+1)%m
    F.append((k,l,l+m,k+m));a.append(K[min(j+1,len(K)-1)])
  F.append(tuple(range(len(v)-m,len(v))));a.append(K[-1])
  me=bpy.data.meshes.new(P+n);me.from_pydata(v,[],F);me.update()
  for q in M:me.materials.append(q)
  for p,k in zip(me.polygons,a):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 def block(n,x,X,y,Y,z,Z,k,e=.021):
  solid(n,[[(a,b,t) for a,b in loop(x,X,y,Y,e)] for t in (z,Z)],[k,k,k])
 def pole(n,x,y,g):
  zz=[(g-.090,.185),(g+.074,.185),(g+.095,.164),(g+.215,.149),(g+.241,.128)]
  solid(n+' pale bed',[[(*p,z) for p in loop(x-r,x+r,y-r,y+r,.032)] for z,r in zz],[0,0,1,0,1])
  zz=[(g+.218,.092),(g+.291,.109),(g+.377,.087),(22.14,.080),(22.65,.094),(22.724,.112),(22.815,.112)]
  solid(n+' carved oak post',[[(*p,z) for p in loop(x-r,x+r,y-r,y+r,.021)] for z,r in zz],[2,2,3,2,2,3,2])
 for j,x in enumerate(xs):
  for k,y in enumerate(ys):pole(f'{j+1}.{k+1}',x,y,ground(x,y)[0][2])
 for y in ys:
  block('Long oak eave beam',-71.245,-68.595,y-.087,y+.087,22.734,22.906,2)
  block('Long dressed fascia bead',-71.33,-68.52,y-.101,y+.101,22.847,22.884,3,.012)
 def yz(n,x,X,P0,k):
  solid(n,[[(a,y,z) for y,z in P0] for a in (x,X)],[k,k,k])
 for x in xs:
  block('Full collar tie',x-.078,x+.078,-24.19,-20.98,22.744,22.900,2)
  yz('Forked roof gable',x-.071,x+.071,[(-24.17,22.848),(yc,23.451),(-21.00,22.848),(-21.005,22.918),(yc,23.576),(-24.17,22.918)],2)
  for y in ys:
   sign=1 if y<yc else -1
   U=[(.02,22.18),(.18,22.36),(.37,22.54),(.57,22.675),(.77,22.758),(.77,22.837),(.54,22.784),(.33,22.665),(.14,22.52),(.02,22.39)]
   yz('Open curved corner knee',x-.058,x+.058,[(y+sign*u,z) for u,z in U],3)
 for sign in (-1,1):
  yl,yh=sorted((yc,yc+sign*1.83))
  def panel(n,a,b,c,d,k,z):
   L=loop(a,b,c,d,min(.017,(b-a)*.10,(d-c)*.10))
   solid(n,[[(x,y,roof(y)+h) for x,y in L] for h in z],[k,k,k])
  panel('Continuous oak weather deck',-71.345,-68.495,yl,yh,2,(-.025,.035))
  for j in range(6):
   d0=j*.292;d1=min(1.865,d0+.358)
   c,d=sorted((yc+sign*d0,yc+sign*d1))
   count=10 if j%2==0 else 11
   for k in range(count):
    a=-71.41+2.98*k/count;b=-71.41+2.98*(k+1)/count-.011
    panel(f'Laid slate {sign:+}.{j+1}.{k+1}',a,b,c,d,4+(k*7+j*3+(1 if sign>0 else 0))%3,(.023+.006*(6-j),.063+.006*(6-j)))
  panel('Bronze drip hem',-71.39,-68.45,min(yc+sign*1.79,yc+sign*1.88),max(yc+sign*1.79,yc+sign*1.88),7,(.015,.037))
 for j in range(10):
  a=-71.43+j*.303
  yz('Lapped ridge saddle',a,a+.294,[(yc-.120,23.522),(yc,23.633),(yc+.120,23.522),(yc+.109,23.488),(yc,23.594),(yc-.109,23.488)],5 if j%3==0 else 4)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==160,len(V)
 for o in V:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>7e-7,o.name;bm.free()
 T=bvh(V,R);bases=walk=cover=head=0
 for x in xs:
  for y in ys:
   g=ground(x,y)
   q=T((x,y,g[0][2]+.10),(0,0,-1),.30);assert q and 'pale bed' in q[1],q;bases+=1
 for y in (-23.12,-22.97,-22.82,-22.67,-22.52,-22.36,-22.21,-22.06):
  for z in (20.48,20.65,20.92,21.23,21.53,21.83,22.09,22.51):
   assert not T((-71.7,y,z),(1,0,0),3.67),(y,z);walk+=1
  for x in (-71.11,-70.75,-70.40,-70.02,-69.67,-69.30,-68.92,-68.63):
   q=T((x,y,24.6),(0,0,-1),2.0);assert q and ('slate' in q[1] or 'saddle' in q[1]),q;cover+=1
   q=T((x,y,22.25),(0,0,1),1.4);g=ground(x,y)
   assert q and q[0][2]-g[0][2]>2.40,(q,g);head+=1
 return dict(stage='S453',closed_parts=len(V),grounded_shoes=bases,walking_approaches_clear=walk,covered_samples=cover,head_clearance_gt_2_4m=head,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S453 west stair weather hood']='Freestanding two-frame oak hood gives overhead cover to the landing between the old approach and western contour walk, leaving stairs, cheek stones and both sides open.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
