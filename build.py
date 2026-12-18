"""S450 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S450 | '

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
from random import Random
from math import cos,sin,pi,tau
out=Path(sys.argv[sys.argv.index('--')+1]);verify=sys.argv[-1]=='verify'
R=((-175,-118),(-84,-46),(10,35))
E=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in E if o.name.startswith('V002 | western headland')],R)
O=bvh([o for o in E if not o.name.startswith(('V002 |','S104 | old meadow'))],R)
sites=[(-164.7,-67.9,6.4,1.9),(-160.5,-75.1,7.1,2.4),(-157.8,-65.5,4.2,1.52),(-153.4,-70.2,6.6,2.0),(-150.2,-65.0,4.5,1.61),(-137.7,-66.2,5.4,1.8),(-133.2,-61.7,6.8,2.21),(-129.4,-57.3,5.4,1.76),(-125.2,-59.2,3.35,1.34)]
def ground(x,y):
 p=G((x,y,33),(0,0,-1),23);assert p,(x,y);return p[0][2]
def build():
 C=bpy.data.collections.new(P+'Southwest woodland link | Scots pines framing the old open break');S.collection.children.link(C)
 colors=(('Dark lower bark',(.192,.137,.106)),('Warm ridged bark',(.316,.213,.132)),('Sunburnt russet upper bark',(.422,.254,.145)),('Deep pine shade',(.112,.214,.173)),('Cobalt green needle pad',(.167,.308,.254)),('Wind-facing needle tips',(.233,.385,.312)),('Sage outer new shoots',(.318,.420,.291)),('Damp inner green',(.127,.260,.202)))
 M=[]
 for n,c in colors:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.83;M.append(m)
 def save(name,A):
  V,F,K=A;me=bpy.data.meshes.new(P+name);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+name,me);C.objects.link(o)
 def stem(A,pts,rs,sides,i,upper=False):
  V,F,K=A;c=len(V);L=len(pts);N=sides
  for j,(q,r) in enumerate(zip(pts,rs)):
   t=(pts[min(j+1,L-1)]-pts[max(j-1,0)]).normalized();U=t.cross(Vector((.61,.78,.017))).normalized();W=t.cross(U)
   for k in range(N):
    a=tau*k/N;rr=r*(1+.15*sin(3*a+i+.3*j)+.08*cos(5*a-.4*j))
    V.append(tuple(q+rr*(cos(a)*U+sin(a)*W)))
  F.append(tuple(range(c,c+N)));K.append(0)
  for j in range(L-1):
   for k in range(N):
    a=c+j*N+k;b=c+j*N+(k+1)%N
    F.append((a,b,b+N,a+N));K.append(2 if (upper or j>=3) and (i+k+j)%5 in (0,2) else 0 if (i+k)%4==1 else 1)
  c+=N*(L-1);F.append(tuple(range(c,c+N)));K.append(2)
 def pad(A,p,L,W,H,angle,index,rng):
  V,F,K=A;c=len(V);N=13;rows=6;U=Vector((cos(angle),sin(angle),0));B=Vector((-sin(angle),cos(angle),0));Z=Vector((0,0,1))
  V.append(tuple(p-Z*H*.83-U*L*.08))
  for j in range(1,rows):
   t=pi*j/rows
   for k in range(N):
    a=tau*k/N;r=1+.085*sin(3*a+index)+.12*cos(5*a-j)+rng.uniform(-.07,.07)
    x=L*(r*sin(t)*cos(a)+.16*(j/rows-.35));y=W*r*sin(t)*sin(a);z=H*(-cos(t)+.085*cos(a*3+j)+.103*sin(a+index))
    V.append(tuple(p+x*U+y*B+z*Z))
  V.append(tuple(p+Z*H*1.14+U*L*.16))
  for k in range(N):
   q=(k+1)%N;F.append((c,c+1+k,c+1+q));K.append(3)
   for j in range(rows-2):
    a=c+1+j*N;F.extend(((a+k,a+q,a+q+N),(a+k,a+q+N,a+k+N)))
    M0=(3,7,4,7,4) if j<2 else (4,5,4,5,6,5)
    K.extend((M0[(k//2+j+index)%len(M0)],)*2)
   a=c+1+(rows-2)*N;F.append((a+k,a+q,len(V)-1));K.append(5 if (index+k)%4 else 6)
 for i,(x,y,h,w) in enumerate(sites):
  rng=Random(450078+i*31);g=ground(x,y);A=([],[],[]);B=([],[],[])
  wind=Vector((.84,.54,.0));side=Vector((-.54,.84,0));Z=Vector((0,0,1));o=Vector((x,y,g))
  def P0(t):
   return o+Z*h*t+wind*(h*(.055*t+.17*t*t))+side*(.16*sin(5.2*t+i)*sin(pi*t))
  r0=h*.037
  P1=[o-Z*.34]+[P0(t) for t in (.07,.22,.42,.62,.82,1.0)]
  stem(A,P1,[r0*t for t in (1.36,1.13,1.01,.70,.48,.27,.08)],12,i)
  for k in range(4):
   a=k*tau/4+i*.34;D=Vector((cos(a),sin(a),0));L=rng.uniform(.49,.94);q=o+D*L;q.z=ground(q.x,q.y)
   p=o+D*(L*.39);p.z=ground(p.x,p.y)+.07
   stem(A,[o+Z*.022,p,q-Z*.15],[r0*.55,r0*.25,r0*.055],8,k+i)
  def canopy(p,a,s,j):
   pad(B,p,s*.68,s*.44,s*.29,a,j,rng)
   for k in range(4):
    aa=a+k*2.399963+j*.21;D=Vector((cos(aa),sin(aa),0));zz=s*rng.uniform(.025,.19)
    p0=p+D*s*rng.uniform(.29,.53)+Z*zz
    pad(B,p0,s*rng.uniform(.32,.49),s*rng.uniform(.19,.31),s*rng.uniform(.15,.30),aa,j+k+1,rng)
  for j in range(9):
   t=.43+.051*j;angle=j*2.399963+i*.714;s=rng.uniform(.83,1.13)*w*(1-.50*(t-.43)/.41)
   if j<3:s*=.89
   D=Vector((cos(angle),sin(angle),0));Q=P0(t);q=Q+(D*.64+wind*.22)*s+Z*h*.078;e=q+(D*.40+wind*.17)*s+Z*h*.083
   stem(A,[Q,q,e],[r0*(.42-.024*j),r0*.17,r0*.033],8,j+i,True)
   for sign in (-1,1):
    v=Vector((-D.y*sign,D.x*sign,0));u=q.lerp(e,.57)+(v*.29+wind*.30)*s+Z*h*.089
    stem(A,[q,q.lerp(u,.56)+Z*h*.024,u],[r0*.14,r0*.088,r0*.019],7,j,True)
    canopy(u+Z*.028,angle+sign*.31,s*.58,j)
   canopy(e+Z*h*.025,angle,s*.69,j)
  canopy(P0(1.0),i*.53,w*.76,15)
  save(f'{i+1:02d} | swept upright and stepped russet limbs',A);save(f'{i+1:02d} | flat irregular wind-pruned needle crown',B)
def qa():
 V=sorted([o for o in S.objects if o.name.startswith(P)],key=lambda o:o.name);assert len(V)==2*len(sites)
 T=bvh(V,R);settled=height=clear=gap=0
 for o in V:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.11,o.name;bm.free()
 for i,(x,y,h,w) in enumerate(sites):
  z=ground(x,y);B,A=V[2*i:2*i+2]
  assert 'needle crown' in B.name and 'russet limbs' in A.name
  Z0=[v.co.z for v in A.data.vertices if math.hypot(v.co.x-x,v.co.y-y)<.43]
  assert Z0 and min(Z0)<z-.23 and max(Z0)>z+.13*h,(i,x,y);settled+=1
  q=max(v.co.z for v in B.data.vertices);assert .98*h<q-z<1.24*h,(i,q,z,h);height+=1
  for dx,dy in ((0,0),(-.26,0),(.26,0),(0,.29),(0,-.29)):
   p=O((x+dx,y+dy,z+4.0),(0,0,-1),4.15);assert not p or p[0][2]<z+.15,(i,p);clear+=1
 for x in (-146.12,-145.52,-144.74,-144.02,-143.28,-142.23,-141.61):
  for y in (-74.6,-72.6,-70.6,-68.6,-66.6,-64.6,-62.6,-60.6,-58.6):
   assert not T((x,y,34),(0,0,-1),24),(x,y);gap+=1
 return dict(stage='S450',closed_root_and_crown_groups=len(V),anchored_individual_pines=settled,valid_crown_height_profile_count=height,existing_surface_clearances=clear,unobstructed_open_break=gap,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
w=qa();assert w['old_mesh_digest']==d
if not verify:
 S['S450 southwest pine woodland link']='Nine salt-wind-shaped pines in two staggered groups joining the southwest rise visually while keeping a broad open meadow break. Existing trees, ground, paths and glades unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(w,indent=2)+'\n')
