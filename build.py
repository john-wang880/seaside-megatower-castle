"""S524 east cliff blackthorn shelter."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S524 | '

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
from math import cos,sin,pi,tau,hypot,sqrt
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((80.0,88.7),(49.3,70.3),(25,39.9))
old=[o for o in S.objects if not o.name.startswith(P)]
T=bvh([o for o in old if o.name.startswith('V010 | headland')],R)
E=bvh([o for o in old if not o.name.startswith(('V010 | headland','Open sea |','Broken coastal surf'))],R)
def ground(x,y):
 q=T((x,y,39.37),(0,0,-1),14.2);assert q,(x,y);return q[0][2]
def clearance(x,y,pad):
 for r,N in ((0,1),(.43*pad,9),(.81*pad,15),(pad,17)):
  for j in range(N):
   a=j*tau/N+.118;u=x+r*cos(a);v=y+r*sin(a)
   q=E((u,v,39.28),(0,0,-1),14.2)
   if q and q[0][2]>ground(u,v)+.064:return False
 return True
plan=[(83.38,53.93,2.04,.73),(84.04,56.30,2.79,.93),(83.05,58.32,1.85,.77),(84.31,60.27,3.01,1.11),
      (83.07,62.48,2.46,.94),(84.49,62.91,2.25,.76),(83.16,65.52,1.83,.76),(83.36,67.51,2.18,.80)]
sites=[]
for x,y,h,w in plan:
 for dx,dy in [(0,0),(-.32,.27),(.23,-.24),(.42,.36),(-.47,-.27),(-.58,.48),(.44,-.41),(-.66,-.41),(.29,.66),(-.5,-.71),(.64,.31),(-.24,.79)]:
  u=x+dx;v=y+dy
  if u-w*.99<81.86 or u+w*1.09>85.77:continue
  if not clearance(u,v,w*1.04):continue
  if not all(hypot(u-a,v-b)>.81*(w+s) for a,b,_,s in sites):continue
  sites.append((u,v,h,w));break
 else:raise ValueError(('No clear copse site',x,y))
def build():
 colors=[('Coarse wet bark',(.194,.159,.111)),('Warm copper bark ridges',(.282,.209,.145)),('Silver windward bark',(.395,.329,.229)),
         ('Blackthorn shaded foliage',(.117,.212,.150)),('Olive broad leaf',(.223,.333,.187)),('New leaves',(.344,.439,.231)),
         ('Golden olive',(.432,.447,.226)),('Cold pale blossom',(.753,.731,.554)),('Bud gold',(.641,.551,.326))]
 C=bpy.data.collections.new(P+'East cliff | staggered blackthorn at woodland edge');S.collection.children.link(C);M=[]
 for n,c in colors:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.87;M.append(m)
 def mesh(name,A):
  V,F,K=A;me=bpy.data.meshes.new(P+name);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  C.objects.link(bpy.data.objects.new(P+name,me))
 def limb(A,Q,rad,k,N=11):
  V,F,K=A;s=len(V);L=len(Q);az=Vector((.519,.833,.207))
  for j,q in enumerate(Q):
   u=(Q[min(j+1,L-1)]-Q[max(j-1,0)]).normalized();e=u.cross(az).normalized();f=u.cross(e)
   for i in range(N):
    a=tau*i/N;rr=rad[j]*(1+.12*sin(3*a+k*.42)+.10*cos(5*a-j*.71))
    V.append(tuple(q+rr*(cos(a)*e+sin(a)*f)))
  F.append(tuple(range(s,s+N)));K.append(0)
  for j in range(L-1):
   for i in range(N):
    a=s+j*N+i;b=s+j*N+(i+1)%N;F.append((a,b,b+N,a+N));K.append((0,1,1,2,0,1,0)[(i+j+k)%7])
  F.append(tuple(range(s+N*(L-1),s+N*L)));K.append(2)
 def foliage(A,P0,lx,ly,lz,t,k,rng,flowers=False):
  V,F,K=A;s=len(V);n=11 if not flowers else 7;m=5 if not flowers else 3
  U=Vector((cos(t),sin(t),0));D=Vector((-sin(t),cos(t),0));Z=Vector((0,0,1))
  V.append(tuple(P0-lz*.82*Z))
  for j in range(1,m):
   for i in range(n):
    a=tau*i/n;r=sin(pi*j/m)*(1+.11*sin(4*a+k*.3)+rng.uniform(-.11,.11))
    V.append(tuple(P0+lx*r*cos(a)*U+ly*r*sin(a)*D+lz*(-cos(pi*j/m)+.08*cos(3*a+k)+.14*r*cos(a))*Z))
  V.append(tuple(P0+lz*1.045*Z));q=len(V)-1
  for i in range(n):
   g=(i+1)%n;F.append((s,s+1+i,s+1+g));K.append(8 if flowers else 3)
   for j in range(m-2):
    x=s+1+j*n;F.extend(((x+i,x+g,x+g+n),(x+i,x+g+n,x+i+n)))
    k0=(7,8,7)[(i+j+k)%3] if flowers else ((3,4,4,5,4,3,5)[(i//2+j+k)%7] if j<2 else (4,5,5,6,4,5,5)[(i//2+j+k)%7])
    K.extend((k0,k0))
   x=s+1+(m-2)*n;F.append((x+i,x+g,q));K.append(7 if flowers else (5 if (i+k)%5 else 6))
 Z=Vector((0,0,1));V0=Vector((-.39,-.92,0));V1=Vector((.92,-.39,0))
 for i,(x,y,h,w) in enumerate(sites):
  rng=Random(524077+i*117)
  z=ground(x,y);o=Vector((x,y,z));wood=[[],[],[]];leaf=[[],[],[]];flowers=[[],[],[]]
  def base(t):
   return o+Z*t*h+V0*(.19*t*t*w)+V1*(.07*sin(4*t+i)*t*w)
  limb(wood,[o-Z*.29,base(.068),base(.25),base(.48),base(.74),base(.96)],[.145*w,.112*w,.084*w,.058*w,.035*w,.010*w],i)
  for ri in range(11):
   xx,yy,zz=wood[0][ri];wood[0][ri]=(xx,yy,min(zz,ground(xx,yy)-.213))
  for k in range(4):
   a=k*tau/4+i*.5;d=Vector((cos(a),sin(a),0));r=.40+.10*rng.random()
   q=o+d*r; q.z=ground(q.x,q.y)-.16
   p=o+d*(r*.53);p.z=ground(p.x,p.y)+.029
   limb(wood,[o-Z*.025,p,q],[.055*w,.041*w,.007*w],i+k,8)
  for j in range(9):
   t=.17+j*.072;a=j*2.399963+i*.94
   U=Vector((cos(a),sin(a),0));L=w*(.64+.25*sin(pi*t)+rng.uniform(-.14,.09))
   x0=base(t);q=x0+(U*.46+V0*.13)*L+Z*h*(.11+rng.uniform(-.04,.05))
   e=x0+(U*.67+V0*.16)*L+Z*h*(.23+rng.uniform(-.06,.06))
   limb(wood,[x0,q,e],[.061*w*(1-t),.024*w,.005*w],i+j,8)
   for k in range(3):
    a0=a+(k-1)*.96;u=Vector((cos(a0),sin(a0),0))
    c=q.lerp(e,.71)+(u*.21+V0*.13)*w+Z*h*(.025+.023*rng.random())
    limb(wood,[q,q.lerp(c,.54),c],[.015*w,.009*w,.003*w],i+j+k,7)
    for b in range(3):
     ang=a0+b*2.39996
     du=Vector((cos(ang),sin(ang),0))*w*(.081+.07*rng.random())
     v=c+du+Z*h*(.02+.06*rng.random())
     # A narrow seaward/landward profile keeps the original promenade lane open.
     v.x=min(x+w*.78,max(x-w*.70,v.x))
     foliage(leaf,v,w*rng.uniform(.19,.27),w*rng.uniform(.14,.22),h*rng.uniform(.072,.109),a0,j+k+b,rng)
     if ((i+j*3+k*5+b)%13 in (0,2,7)) and (i%3!=1):
      p=v+du*.55+Z*h*.099; p.x=min(x+w*.83,max(x-w*.76,p.x))
      foliage(flowers,p,.043*w,.037*w,.032*w,ang,j+k+b,rng,True)
  foliage(leaf,base(.95),w*.30,w*.20,h*.11,i*.55,i,rng)
  mesh(f'{i+1:02d} | flared blackthorn trunks and twig fans',wood)
  mesh(f'{i+1:02d} | olive foliage, wind-sheared shoulder',leaf)
  if flowers[0]:mesh(f'{i+1:02d} | subdued pale blossom specks',flowers)
def qa():
 ob=[o for o in S.objects if o.name.startswith(P)];assert len(ob)==21,len(ob)
 H=bvh(ob,R);roots=oldclear=crowns=side=prom=0
 for o in ob:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-7,o.name;bm.free()
  assert all(81.85<v.co.x<85.98 and 52.15<v.co.y<69.12 and 26.55<v.co.z<33.35 for v in o.data.vertices),(o.name,[(min(v.co[k] for v in o.data.vertices),max(v.co[k] for v in o.data.vertices)) for k in range(3)],sites)
 for i,(x,y,h,w) in enumerate(sites):
  z=ground(x,y);stem=next(o for o in ob if o.name.startswith(P+f'{i+1:02d} | flared'))
  leaves=next(o for o in ob if o.name.startswith(P+f'{i+1:02d} | olive'))
  for v in list(stem.data.vertices)[:11]:
   assert v.co.z<ground(v.co.x,v.co.y)-.15,(i,v.co)
   roots+=1
  top=max(v.co.z for v in leaves.data.vertices)
  assert .95*h<top-z<1.26*h,(i,top,z,h)
  crowns+=1
  for j in range(22):
   a=(j+.23)*tau/22
   for r in (.31*w,.62*w,.94*w):
    u=x+r*cos(a);v=y+r*sin(a)
    q=E((u,v,39.3),(0,0,-1),14.3)
    assert not q or q[0][2]<ground(u,v)+.070,(i,u,v,q)
    oldclear+=1
 for i in range(11):
  x=80.75+i*.101
  for j in range(82):
   y=51.35+j*.22
   assert not H((x,y,39.7),(0,0,-1),13),(x,y);side+=1
 for i in range(18):
  x=81.56+i*.21
  for j in range(18):
   y=48.92+j*.133
   assert not H((x,y,39.7),(0,0,-1),13),(x,y);prom+=1
 return dict(stage='S524',rooted_blackthorn_shrubs=len(sites),surveyed_xyz=[(round(x,4),round(y,4),round(ground(x,y),4)) for x,y,_,_ in sites],closed_batches=len(ob),buried_root_vertices=roots,old_canopy_and_undergrowth_clearance_probes=oldclear,retained_landward_passage_probes=side,untouched_promenade_probes=prom,shrub_crown_height_checks=crowns,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S524 East cliff blackthorn']='Eight staggered blackthorn shrubs connect the bare ledge above the sea promenade with the older north whitebeam. Low static geometry, no wind simulation.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
