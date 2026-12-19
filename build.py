"""S488: south bluff worn shell-grit tongues."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S488 | '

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
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-115,-91),(-167,-155),(3.,9.))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
B=bvh([o for o in old if o.name.startswith(('S414 |','S327 |','S452 |','S202 |','S379 |','S222 |','S388 |','S444 |'))],R)
def ground(x,y):
 h=G((x,y,8.95),(0,0,-1),5.92);assert h,(x,y);return h[0][2]
def mid(x):return -161.26+.12*sin((x+108)*.42)+.085*cos((x+108)*.94)
def point(k,t,u):
 x=-108.7+13.75*t+(k*.42)*(1-2*t)
 f=(sin(pi*t)**.70);a=.49+.085*sin(t*13+k)+.065*cos(t*24-k)
 y=mid(x)+(-1 if k==0 else 1)*(.397+a*(.08+.92*f)*u+.065*sin(9*t+k))
 z=ground(x,y)
 h=(.21+.067*sin(12*t+k)+.04*sin(34*t))*(sin(pi*u)**.84)*f-.023
 return x,y,z,h
def build():
 C=bpy.data.collections.new(P+'South bluff | shell-grit drifts');S.collection.children.link(C);M=[]
 for n,c in [('Shelly damp sand',(.531,.434,.297)),('Pale flake silt',(.624,.547,.400)),('Brown exposed crust',(.420,.340,.242)),('Mixed grain gray umber',(.478,.434,.331)),('Old charcoal shingle',(.278,.291,.267)),('Pale calcareous chips',(.667,.599,.446)),('Rose shell fragment',(.620,.459,.362)),('Ochre broken glaze-like natural shell',(.575,.418,.273))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.87;M.append(m)
 def mesh(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 N=180;Y=20
 for k in (0,1):
  V=[];F=[];K=[]
  for i in range(N+1):
   for j in range(Y+1):
    x,y,z,h=point(k,i/N,j/Y);V.append((x,y,z+h))
  L=len(V);V.extend((x,y,ground(x,y)-.19) for x,y,z in V.copy())
  for i in range(N):
   t=i/N
   for j in range(Y):
    a=i*(Y+1)+j;q=(a,a+Y+1,a+Y+2,a+1);F.extend([q,tuple(L+b for b in q[::-1])])
    w=j+4.5*sin(i*.049+k)+2.1*sin(i*.144+j*.18)
    K.extend([2 if w<4.5 else (1 if 8.0<w<13.7 else (3 if w>17 else 0)),2])
  for i in range(N):
   for j in (0,Y):
    a=i*(Y+1)+j;F.append((a,a+L,a+L+Y+1,a+Y+1));K.append(2)
  for i in (0,N):
   for j in range(Y):
    a=i*(Y+1)+j;F.append((a,a+1,a+1+L,a+L));K.append(2)
  mesh(f'Feather-edged shell-sand tongue {k+1}',V,F,K)
  rng=Random(48831+k);V=[];F=[];K=[]
  for q in range(184):
   t=rng.uniform(.035,.974);u=rng.uniform(.11,.9)
   x,y,z,h=point(k,t,u)
   w=rng.uniform(.019,.084);v=w*rng.uniform(.31,.64);th=rng.uniform(-.31,.35)
   p=len(V);mat=rng.choice((4,4,5,5,6,7));fac=rng.uniform(.66,1.45)
   for row,(rr,b) in enumerate(((.68,-.022),(1.0,.006),(.46,.022*fac))):
    for a in range(7):
     A=2*pi*a/7
     a1=w*(1+.11*cos(A*2+q))*cos(A)*rr;a2=v*sin(A)*rr
     X=x+a1*cos(th)-a2*sin(th);Y1=y+a1*sin(th)+a2*cos(th)
     V.append((X,Y1,ground(X,Y1)+h+b+.004*sin(A+row+q)))
   F.append(tuple(p+i for i in range(6,-1,-1)));K.append(2)
   for l in (0,7):
    for i in range(7):
     j=(i+1)%7;F.append((p+l+i,p+l+j,p+l+7+j,p+l+7+i));K.append(mat if l else (3 if mat==4 else 7))
   F.append(tuple(p+14+i for i in range(7)));K.append(mat)
  mesh(f'Rooted shell and flint scatter {k+1}',V,F,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==4
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert -108.76<x<-94.89 and -162.44<y<-160.03 and 3.5<z<6.2,(o.name,tuple(v.co))
 H=bvh(obs,R);T=bvh([o for o in obs if 'sand tongue' in o.name],R)
 a=b=c=0
 for k in (0,1):
  for i in range(2,126):
   t=i/128
   for u in (.13,.32,.5,.71,.91):
    x,y,z,h=point(k,t,u);hi=T((x,y,z+.61),(0,0,-1),.91);lo=T((x,y,z-.29),(0,0,1),.25)
    assert hi and lo and abs(hi[0][2]-z-h)<.045 and lo[0][2]<z-.12,(x,y,hi,lo);a+=1
    rr=B((x,y,8.97),(0,0,-1),5.92)
    assert not rr or rr[0][2]<z-.29,(x,y,rr);b+=1
 for i in range(131):
  x=-109+i*.11
  for j in (-.23,-.11,0,.11,.23):
   y=mid(x)+j;z=ground(x,y)
   assert not H((x,y,z+.66),(0,0,-1),.96),(x,y);c+=1
 return dict(stage='S488',shell_grit_tongues=2,grounded_chips=368,bearing_checks=a,old_bank_separation_checks=b,clear_swale_probes=c,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S488 South shore shell-grit tongues']='Two low wind-worn shell-sand ribbons in the open pocket between S414 shingle banks, with a retained exposed central swale and its existing fall. No new water or flow simulation.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
