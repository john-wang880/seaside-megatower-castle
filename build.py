"""Create rooted storm-wrack gravel lenses without editing the old shoreline."""
import bpy,bmesh,sys,math,random,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);rng=random.Random(296)
T=s.objects['V002 | western headland with solid rock shore'];A=T.matrix_world
B=BVHTree.FromPolygons([A@v.co for v in T.data.vertices],[p.vertices[:] for p in T.data.polygons])
def H(x,y):
 p=B.ray_cast((x,y,72),(0,0,-1),77)[0]
 assert p is not None,(x,y)
 return p.z
def mats(name,col,rough=.89):
 m=bpy.data.materials.new('S296 | '+name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough
 return m
m=[mats('storm shingle grey',(.265,.302,.294)),mats('sand rib ochre',(.403,.348,.258)),mats('dry shingle pale',(.363,.365,.315)),mats('low wet slate',(.115,.169,.154)),mats('beached bleached wood',(.397,.279,.168)),mats('driftwood dark bark',(.185,.119,.074))]
old=set(o.name for o in s.objects)
cl=bpy.data.collections.new('S296 | North headland storm berms');s.collection.children.link(cl)
def obj(name,V,F,mi):
 me=bpy.data.meshes.new('S296 | '+name);me.from_pydata(V,[],F);me.update()
 assert not me.validate()
 bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold for e in bm.edges);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 for q in m:me.materials.append(q)
 for p,i in zip(me.polygons,mi):p.material_index=i
 o=bpy.data.objects.new('S296 | '+name,me);cl.objects.link(o)
 return o
def roundstone(n,x,y,z,rx,ry,rh,ang,mid):
 V=[];F=[];N=9
 for k,(rr,dz) in enumerate(((.81,-.31),(1,.03),(.69,.72))):
  for j in range(N):
   a=j*2*math.pi/N+ang*.1*k;r=rr*(1+rng.uniform(-.14,.14))
   u=rx*r*math.cos(a);v=ry*r*math.sin(a)
   V.append((x+u*math.cos(ang)-v*math.sin(ang),y+u*math.sin(ang)+v*math.cos(ang),z+rh*(dz+rng.uniform(-.06,.06))))
 F.append(tuple(reversed(range(N))))
 for k in range(2):
  for j in range(N):
   a=k*N+j;b=k*N+(j+1)%N;F.append((a,b,b+N,a+N))
 F.append(tuple(2*N+j for j in range(N)))
 return obj(n,V,F,[mid]*len(F))
def timber(n,a,b,r):
 a=Vector(a);b=Vector(b);d=(b-a).normalized()
 U=d.cross(Vector((0,0,1))).normalized();V=U.cross(d).normalized()
 v=[];f=[];N=10
 for k in range(5):
  p=a.lerp(b,k/4);p.z+=.14*math.sin(k*math.pi/4)
  for j in range(N):
   t=j*2*math.pi/N;v.append(tuple(p+r*(1-.29*k/4+rng.uniform(-.14,.10))*(U*math.cos(t)+V*math.sin(t))))
 f.append(tuple(reversed(range(N))))
 for k in range(4):
  for j in range(N):
   a=k*N+j;b=k*N+(j+1)%N;f.append((a,b,b+N,a+N))
 f.append(tuple(4*N+j for j in range(N)))
 return obj(n,v,f,[4]+[5 if j%4==0 else 4 for j in range(40)]+[4])
def center(x):
 a,b=150.,175.
 for _ in range(24):
  c=(a+b)/2;p=B.ray_cast((x,c,72),(0,0,-1),77)[0]
  if p and p.z>2.65:a=c
  else:b=c
 return (a+b)/2
def plan(x,v,j):
 c=center(x)
 # Asymmetry follows the broken headland outline rather than imposing a straight shore.
 y=c+v*(.78+.19*math.cos(.8*x)+.07*math.sin(x*2.4)) + .17*math.sin(x*1.6+.5*j) + (.075 if j==0 else -.075)
 return x,y
islands=[(-211.5,-201.1),(-200.6,-191.35)]
placed=[];env=[];floor_probes=0
for k,(lo,hi) in enumerate(islands):
 N=52;M=20;V=[];F=[];I=[]
 def sample(u,v):
  x=lo+(hi-lo)*u; x,y=plan(x,v,k); z=H(x,y)
  taper=max(0,math.sin(math.pi*u))**.8; side=max(0,1-v*v)**1.35
  # Landward shoulder beds against rock; pebbly lip thickens on the lee side.
  h=z+taper*side*(.31+.76*math.exp(-((v-.38)/.52)**2)+.075*math.sin(x*2.6+v*8)+.065*math.sin(x*6.2-v*4))-.065
  return x,y,z,h
 for t in range(2):
  for i in range(N+1):
   for j in range(M+1):
    x,y,z,h=sample(i/N,-1+2*j/M)
    if t==0:
     V.append((x,y,z-.19)); floor_probes+=1
    else:V.append((x,y,h))
 def ix(t,i,j):return t*(N+1)*(M+1)+i*(M+1)+j
 for i in range(N):
  for j in range(M):
   a,b,c,d=ix(1,i,j),ix(1,i+1,j),ix(1,i+1,j+1),ix(1,i,j+1)
   F.append((a,b,c,d))
   v=-1+2*(j+.5)/M
   vv=v+.20*math.sin(i*.323+k)+.11*math.sin(i*1.29+j*.51)
   I.append(0 if vv>.55 else 2 if .10<vv<=.55 else 1 if -.76<vv<=.10 else 3)
   F.append(tuple(reversed([ix(0,i,j),ix(0,i+1,j),ix(0,i+1,j+1),ix(0,i,j+1)])));I.append(3)
 for i in range(N):
  for j in (0,M):
   F.append((ix(0,i,j),ix(0,i+1,j),ix(1,i+1,j),ix(1,i,j)));I.append(3)
 for j in range(M):
  for i in (0,N):
   F.append((ix(0,i,j),ix(0,i,j+1),ix(1,i,j+1),ix(1,i,j)));I.append(3)
 o=obj(f'rooted north shingle lens {k+1}',V,F,I);env.append(o)
 for i in range(58):
  u=rng.uniform(.035,.965);v=rng.uniform(-.76,.78)
  x,y,g,h=sample(u,v)
  if any((x-a)**2+(y-b)**2<.23**2 for a,b in placed):continue
  p=rng.uniform(.09,.21)
  roundstone(f'inlaid storm cobble {k+1}-{i:02}',x,y,h-.018,p,p*rng.uniform(.53,.88),p*rng.uniform(.42,.68),rng.random()*6.283, rng.choice([0,0,2,2,3]))
  placed.append((x,y))
 # One bleached snag fragments the smoother silhouette without turning it into a manmade dam.
 sa,sb=sample(.36+.21*k,.31),sample(.54+.11*k,.49-.19*k)
 a=(sa[0],sa[1],sa[3]-.035);b=(sb[0],sb[1],sb[3]-.035)
 timber(f'bleached strandline branch {k+1}',a,b,.14)
 q=sample(.45+.17*k,.08+.12*k)
 c=tuple(Vector(a).lerp(Vector(b),.50));d=(q[0],q[1],q[3]+.115)
 timber(f'broken driftwood twig {k+1}',c,d,.065)
assert len(placed)>=40
assert all(-212< v.co.x < -190.95 for o in cl.objects for v in o.data.vertices)
assert old.issubset({o.name for o in s.objects}) and len(s.objects)==len(old)+len(cl.objects)
qa={'prior_objects_unchanged':len(old),'closed_meshes':len(cl.objects),'berm_shells':len(env),'embedded_cobbles':len(placed),'driftwood_pieces':4,'buried_shell_samples':floor_probes,'terrain_and_water_unchanged':True,'finish':'lower western flank of the north headland, west of the S280 spurs'}
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print(qa)
