import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S544 | '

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
from math import sin,cos,pi,sqrt
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
OLD=[o for o in S.objects if not o.name.startswith(P)]
R=((23.13,25.7),(53.91,54.68),(29.54,31.47))
WALL=[o for o in OLD if o.name=='S89 | south rooms crosshall wall pier.001']
W=bvh(WALL,R)
E=bvh([o for o in OLD if o not in WALL],R)
CX=23.415;CY=54.315
C=None;M=[]
def mesh(n,V,F,K):
 d=bpy.data.meshes.new(P+n);d.from_pydata(V,[],F);d.update()
 for m in M:d.materials.append(m)
 for f,k in zip(d.polygons,K):f.material_index=k
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new(P+n,d);C.objects.link(o);return o
def loft(n,rows,k,wrap=False):
 N=len(rows[0]);L=len(rows)
 F=[];K=[]
 if not wrap:F.append(tuple(reversed(range(N))));K.append(k if isinstance(k,int) else k[0])
 for i in range(L if wrap else L-1):
  a=i*N;b=((i+1)%L)*N
  for j in range(N):
   j1=(j+1)%N;F.append((a+j,a+j1,b+j1,b+j));K.append(k if isinstance(k,int) else k[i%len(k)])
 if not wrap:F.append(tuple(range((L-1)*N,L*N)));K.append(k if isinstance(k,int) else k[-1])
 return mesh(n,[a for row in rows for a in row],F,K)
def box(n,a,b,c,d,e,f,k,h=.004):
 return loft(n,[[(a+r,c+r,z),(b-r,c+r,z),(b-r,d-r,z),(a+r,d-r,z)] for z,r in ((e,h),(e+h,0),(f-h,0),(f,h))],k)
def curve(n,path,thick,k,segs=12,w=1.0):
 rows=[]
 for j,p in enumerate(path):
  a=Vector(path[max(j-1,0)]);b=Vector(path[min(j+1,len(path)-1)])
  t=(b-a).normalized();u=t.cross(Vector((1,0,0))).normalized();v=u.cross(t).normalized();q=Vector(p)
  assert u.length>.8
  r=thick(j) if callable(thick) else thick
  rows.append([tuple(q+r*(u*cos(2*pi*i/segs)+v*w*sin(2*pi*i/segs))) for i in range(segs)])
 return loft(n,rows,k)
def spin(n,x,y,p,k,N=44,wrap=False):
 return loft(n,[[(x+r*cos(i*2*pi/N),y+r*sin(i*2*pi/N),z) for i in range(N)] for z,r in p],k,wrap)
def eye(n,x,y,z,r,t,k,axis='x'):
 V=[];F=[];m=32;nn=10
 for i in range(m):
  a=2*pi*i/m
  for j in range(nn):
   b=2*pi*j/nn;v=(r+t*cos(b))*cos(a);w=(r+t*cos(b))*sin(a)
   V.append((x+t*sin(b),y+v,z+w) if axis=='x' else (x+v,y+t*sin(b),z+w))
 for i in range(m):
  for j in range(nn):
   F.append((i*nn+j,((i+1)%m)*nn+j,((i+1)%m)*nn+(j+1)%nn,i*nn+(j+1)%nn))
 return mesh(n,V,F,[k]*len(F))
def build():
 global C,M
 C=bpy.data.collections.new(P+'Kitchen crossing | shell bronze service bell');S.collection.children.link(C)
 for n,c,r,mx in [('Shore iron forged dark',(.129,.151,.148),.67,.33),('Iron rubbed gray edge',(.238,.258,.225),.55,.48),('Warm bell bronze',(.538,.339,.142),.49,.58),('Verdigris in grooves',(.214,.366,.302),.68,.29),('Bright bronze lip',(.662,.464,.247),.47,.63),('Oiled black bronze bell interior',(.268,.200,.124),.72,.43),('Indigo flax cord',(.178,.270,.348),.94,0),('Pale hand-twisted flax',(.620,.545,.381),.89,0),('Russet binding',(.418,.217,.135),.85,0),('Old pale oak pull',(.497,.340,.195),.81,0)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=mx;M.append(m)
 # Iron backplate is flared to two bearing pads. Rounded crown sits below the lantern spring line.
 rows=[]
 for z,w in ((30.768,.045),(30.797,.083),(30.844,.092),(30.985,.076),(31.071,.094),(31.136,.091),(31.174,.051)):
  rows.append([(CX-w+.008,53.987,z),(CX+w-.008,53.987,z),(CX+w,53.996,z),(CX+w-.012,54.027,z),(CX-w+.012,54.027,z),(CX-w,53.996,z)])
 loft('Bedded forged wall plate with lobed crown',rows,0)
 for i,(u,z) in enumerate(((-.058,30.841),(.058,30.841),(-.059,31.089),(.059,31.089))):
  x=CX+u;curve(f'Peened bronze wall rivet {i+1}',[(x,53.995,z),(x,54.023,z),(x,54.031,z),(x,54.039,z)],lambda j:(.016,.016,.015,.009)[j],4)
 curve('Swan-neck forged bearing',[(CX,54.006,31.065),(CX,54.068,31.105),(CX,54.128,31.145),(CX,54.197,31.157),(CX,54.254,31.145),(CX,54.295,31.109),(CX,54.316,31.061),(CX,54.316,31.032)],lambda j:(.035,.035,.034,.033,.031,.028,.026,.021)[j],0,16,1.04)
 curve('Forged lower wall stay',[(CX,54.007,30.828),(CX,54.043,30.832),(CX,54.088,30.856),(CX,54.134,30.904),(CX,54.176,30.966),(CX,54.202,31.050),(CX,54.214,31.117),(CX,54.221,31.147)],lambda j:(.027,.025,.021,.018,.017,.016,.017,.018)[j],1,14)
 eye('Forged bearing eye',CX,CY,31.015,.029,.011,1,'x')
 eye('Bronze crossover bell loop',CX,CY,30.976,.026,.010,4,'y')
 spin('Shaped bronze bell crown stud',CX,CY,[(30.914,.029),(30.921,.032),(30.944,.025),(30.961,.012)],2,32)
 prof=[(30.667,.140),(30.671,.147),(30.684,.147),(30.691,.138),(30.712,.119),(30.747,.103),(30.794,.080),(30.851,.064),(30.890,.049),(30.911,.033),(30.922,.024),(30.922,.011),(30.898,.014),(30.879,.030),(30.843,.045),(30.789,.060),(30.739,.076),(30.707,.094),(30.677,.125),(30.667,.127)]
 spin('Open-mouth bronze bell and inner bore',CX,CY,prof,[4,4,2,3,2,2,2,2,2,4,2,5,5,5,5,5,5,5,5,4],56,True)
 for j,(za,r) in enumerate(((30.706,.122),(30.724,.114),(30.867,.060))):
  spin(f'Cast accent band {j+1}',CX,CY,[(za-.004,r-.002),(za-.003,r+.004),(za+.002,r+.005),(za+.006,r-.002),(za+.006,r-.005),(za-.004,r-.005)],3 if j==1 else 4,48,True)
 # Shrunk overlapping copper scallops read as chasing on the shoulder, not a label.
 for j in range(12):
  t=2*pi*j/12+.05
  p=[]
  for i in range(13):
   u=i/12;z=30.713+.012*sin(pi*u);a=t+(u-.5)*.237;r=.1195-.47*(z-30.713)
   p.append((CX+r*cos(a),CY+r*sin(a),z))
  if abs(sin(t))<.28:
   for i in range(len(p)):
    x,y,z=p[i];p[i]=(x+.001*i,y+.0002*i,z+.0007*i)
  curve(f'Hand chased shoulder shell arc {j+1:02d}',p,.0037,4,8)
 spin('Internal clapper shaft',CX,CY,[(30.696,.010),(30.715,.013),(30.890,.009),(30.918,.009)],5,24)
 spin('Cast clapper bulb and cord groove',CX,CY,[(30.655,.015),(30.662,.025),(30.686,.029),(30.707,.025),(30.714,.013)],4,32)
 for j in range(3):
  data=[]
  for i in range(131):
   u=i/130;v=2*pi*(j/3+12*u)
   data.append((CX+.012*sin(2.9*u)+.0043*cos(v),CY+.026*sin(pi*u*.87)+.0043*sin(v),30.661-.493*u))
  curve(f'Twisted flax call cord fillet {j+1}',data,.0041,6 if j!=1 else 7,8)
 xx=CX+.012*sin(2.9);yy=CY+.026*sin(pi*.87)
 spin('Turned oak call pendant',xx,yy,[(30.003,.025),(30.012,.034),(30.025,.038),(30.098,.030),(30.135,.026),(30.168,.016),(30.181,.019)],9,32)
 for j,z in enumerate((30.024,30.049,30.147,30.155)):
  r=(.038,.038,.027,.022)[j]
  spin(f'Varnished grip accent {j+1}',xx,yy,[(z-.003,r-.004),(z-.001,r+.002),(z+.003,r+.002),(z+.004,r-.005),(z-.003,r-.007)],8 if j%2 else 4,32,True)
def tri(o):
 d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if o.modifiers else o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 ns=[o for o in S.objects if o.name.startswith(P)]
 assert len(ns)==36,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-9 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 find=lambda n:next(o for o in ns if n in o.name)
 plate=tri(find('wall plate'));wall=tri(WALL[0])
 assert plate.overlap(wall)
 for n in ('Swan-neck','lower wall stay','wall rivet 1','wall rivet 2','wall rivet 3','wall rivet 4'):
  assert tri(find(n)).overlap(plate),n
 assert tri(find('Swan-neck')).overlap(tri(find('Forged bearing eye')))
 assert tri(find('crossover bell loop')).overlap(tri(find('crown stud')))
 assert tri(find('crown stud')).overlap(tri(find('inner bore')))
 assert tri(find('clapper bulb')).overlap(tri(find('clapper shaft')))
 for o in ns:
  if 'call cord fillet' in o.name:assert tri(o).overlap(tri(find('call pendant'))) and tri(o).overlap(tri(find('clapper bulb'))),o.name
 N=bvh(ns,R);old=0;walk=0;ap=0
 for i in range(15):
  x=23.249+i*.024
  for j in range(29):
   z=29.98+j*.043
   assert not E((x,54.665,z),(0,-1,0),.659),(x,z)
   old+=1
 for i in range(33):
  x=24.127+i*.040
  for j in range(21):
   z=29.06+j*.100
   assert not N((x,54.64,z),(0,-1,0),.719),(x,z)
   walk+=1
 shell=bvh([find('inner bore')],R)
 for i in range(16):
  a=2*pi*i/16
  for r in (.026,.052,.083):
   x=CX+r*cos(a);y=CY+r*sin(a);p=shell((x,y,30.635),(0,0,1),.302)
   assert p and p[0][2]>30.716,(i,r,p)
   ap+=1
 return dict(stage='S544',closed_parts=len(ns),direct_masonry_seat=True,bracket_fastener_contacts=6,bell_and_hanger_contacts=3,scrolled_bell_mouth_rays=ap,legacy_exclusion_probes=old,unchanged_door_passage_samples=walk,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S544 Kitchen crossing service bell']='A shell-bronze call bell and flax pull outside the kitchen arch. Static fixture with wall bracket and a formed hollow bell body.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
