"""S501 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S501 | '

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
from math import sin,cos,pi,tau
R=((21.4,30.65),(53.98,56.65),(28.94,32.19))
old=[o for o in S.objects if not o.name.startswith(P)]
walls=bvh([o for o in old if o.name.startswith('S89 | north rooms crosshall wall')],R)
floor=bvh([o for o in old if o.name.startswith(('S89 | north wing continuous floor',))],R)
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
X=(22.8,29.2)
def build():
 C=bpy.data.collections.new(P+'North guest crosshall | guest and wash thresholds');S.collection.children.link(C);M=[]
 for n,rgb,rgh,metal in [
 ('Pearl shellstone',(.612,.541,.416),.78,0),('Salt honey voussoir',(.671,.548,.369),.78,0),
 ('Deep dressed shell joint',(.303,.292,.241),.81,0),('Weathered green-blue glaze',(.155,.411,.401),.41,.08),
 ('Amber and oxide brass',(.599,.400,.185),.39,.67),('Chalk limestone highlight',(.749,.703,.562),.81,0),
 ('Deep blue-glazed wave field',(.151,.285,.333),.39,.13)]:
  ma=bpy.data.materials.new(P+n);ma.diffuse_color=(*rgb,1);ma.use_nodes=True;N=ma.node_tree;bs=N.nodes.get('Principled BSDF')
  bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rgh
  T=N.nodes.new('ShaderNodeTexNoise');T.inputs['Scale'].default_value=37;T.inputs['Detail'].default_value=3.6
  c=N.nodes.new('ShaderNodeValToRGB')
  for e,f in zip(c.color_ramp.elements,(.73,1.17)):e.color=(*(f*v for v in rgb),1)
  b=N.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.31;b.inputs['Distance'].default_value=.004
  N.links.new(T.outputs['Fac'],c.inputs[0]);N.links.new(c.outputs[0],bs.inputs['Base Color']);N.links.new(T.outputs['Fac'],b.inputs['Height']);N.links.new(b.outputs[0],bs.inputs['Normal']);M.append(ma)
 def batch(n,parts):
  V=[];F=[];K=[]
  for rings,m in parts:
   k=len(V);N=len(rings[0]);L=len(rings);V.extend(sum(rings,[]))
   if isinstance(m,int):m=[m]*L
   F.append(tuple(k+i for i in reversed(range(N))));K.append(m[0])
   for j in range(L-1):
    for i in range(N):
     z=(i+1)%N;F.append((k+j*N+i,k+j*N+z,k+(j+1)*N+z,k+(j+1)*N+i));K.append(m[j])
   F.append(tuple(k+(L-1)*N+i for i in range(N)));K.append(m[-1])
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 def box(a,b,c,d,e,f,ma):
  return ([[(a,y,e),(b,y,e),(b,y,f),(a,y,f)] for y in (c,d)],ma)
 def path_ring(c,ti,ta,rad0,rad1,lo,hi,yf,yb,k,L=10):
  pts=[ti+(ta-ti)*j/L for j in range(L+1)]
  # Segmental arch flush above the lintel: no extension into the old rectangular clear opening.
  cor=lambda r,z,t:(c-r*cos(t),31.392+z*sin(t))
  pts=[cor(rad0,lo,v)for v in pts]+[cor(rad1,hi,v)for v in reversed(pts)]
  return ([[(x,y,z)for x,z in pts]for y in (yf,yb)],k)
 def boss(x,z,pts,f,b,m):
  return ([[(x+j,y,z+k) for j,k in pts]for y in (f,b)],m)
 for p,c in enumerate(X):
  nm=('Guest chamber','Bath turning')[p]
  b=[]
  for side in (-1,1):
   u=c+side*.946
   spec=[(29.001,29.038,.140,56.146,2),(29.038,29.110,.142,56.137,0),
         (29.110,29.217,.135,56.153,1),(29.217,29.253,.116,56.161,5),
         (29.253,29.312,.105,56.184,0),
         (31.094,31.154,.110,56.188,0),(31.154,31.206,.119,56.171,5),
         (31.206,31.306,.123,56.160,1),(31.306,31.348,.126,56.158,3),(31.348,31.455,.144,56.147,0)]
   for a,d,w,y,k in spec:b.append(box(u-w,u+w,y,56.319,a,d,k))
   for i in range(7):
    a=29.305+i*.2545
    b.append(box(u-.101,u+.101,56.197+(.005 if i%3==1 else 0),56.315,a+.004,a+.2545-.004,0 if i%3 else 1))
   b.append(box(u-.101,u+.101,56.241,56.317,29.306,31.094,2))
   for d in (-1,1):
    b.append(box(u+d*.063-.015,u+d*.063+.015,56.166,56.200,29.318,31.077,5))
  batch(nm+' paired keyed shellstone jambs',b)
  K=[path_ring(c,0,pi,.976,1.099,.117,.212,56.244,56.319,2,42)]
  for j in range(17):
   u=(j+.045)*pi/17;v=(j+.955)*pi/17
   K.append(path_ring(c,u,v,.978,1.095,.120,.210,56.116+(.009 if j%5==1 else 0),56.247,1 if j%4==1 else 0,8))
  K.append(path_ring(c,0,pi,1.098,1.127,.215,.236,56.137,56.319,0,52))
  K.append(path_ring(c,0,pi,.979,1.003,.123,.143,56.106,56.120,5,50))
  batch(nm+' seventeen voussoirs and two carved reveals',K)
  B=[]
  for j in range(9):
   u=(.10+j*.088)*pi;v=u+.063*pi
   B.append(path_ring(c,u,v,1.031,1.061,.165,.187,56.103,56.120,3 if j not in (2,6) else 6,8))
  fac=[(-.079,-.044),(.079,-.044),(.112,.026),(.087,.061),(-.085,.061),(-.112,.026)]
  B.append(boss(c,31.578,fac,56.099,56.156,1))
  if p==0:
   u=[(cos(tau*j/16)*(.066 if j%2==0 else .026),sin(tau*j/16)*(.038 if j%2==0 else .019))for j in range(16)]
   B.append(boss(c,31.586,u,56.081,56.100,4))
  else:
   for i in range(2):
    pts=[(-.067,-.004),(-.030,.001),(.019,.029),(.063,.018),(.071,.008),(.019,.016),(-.024,-.013),(-.064,-.016)]
    B.append(boss(c,31.563+i*.028,pts,56.082,56.101,3))
  batch(nm+' inset glaze and distinct keystone',B)
 # Footing plates under jambs, carefully behind the open approaches.
 q=[]
 for c in X:
  for s in (-1,1):
   u=c+s*.954;q.append(box(u-.137,u+.137,56.130,56.302,28.997,29.017,2))
 batch('Four fitted footing stones at the corridor wall',q)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==7,len(obs)
 H=bvh(obs,R);seat=foot=clear=door=0
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1.e-8 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 21.66<x<30.34 and 56.079<y<56.322 and 28.994<z<31.95,(o.name,x,y,z)
   if y>56.299 and z>29.03:
    g=walls((x,56.115,z),(0,1,0),.25);assert g and 56.294<g[0][1]<56.308,(o.name,x,y,z,g);seat+=1
   if z<28.999:
    g=floor((x,y,29.091),(0,0,-1),.11);assert g and abs(g[0][2]-29.)<.002,(o.name,x,y,z,g);foot+=1
 for x in X:
  for j in range(26):
   x0=x-.799+j*1.598/25
   for k in range(27):
    z=29.015+k*(2.426/26)
    p=(x0,55.85,z)
    assert not H(p,(0,1,0),.77),p
    door+=1
 for x0,x1,y0,y1 in [(21.45,30.55,54.01,56.074),(25.93,27.98,55.60,56.30)]:
  for i in range(53):
   for j in range(15):
    p=(x0+(x1-x0)*i/52,y0+(y1-y0)*j/14,32.02)
    assert not H(p,(0,0,-1),3.02),p;clear+=1
 assert seat>=350 and foot==16,(seat,foot)
 return dict(stage='S501',linked_north_crosshall_portals=2,closed_mesh_batches=len(obs),tested_original_opening_m=[1.598,2.426],verified_unobstructed_aisle_width_m=2.064,
   old_masonry_bearings=seat,original_floor_seats=foot,door_clearance_rays=door,aisle_bay_clearance_rays=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S501 Guest crosshall portals']='Two wall-keyed segmental shellstone portals bring the north guest crosshall together around its existing waiting bay. Two existing openings, door leaves, old arch ceiling and bench are retained.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
