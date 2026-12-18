"""S454 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S454 | '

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
from math import cos,sin,sqrt,tau
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-142,-130),(44.4,58.6),(30,43))
O=[o for o in S.objects if not o.name.startswith(P)]
T=bvh([o for o in O if o.name.startswith('V002 | western headland')],R)
E=bvh([o for o in O if not o.name.startswith('V002 | western headland')],R)
patch=[(-136.43,47.78,2.55,1.32,.29),(-138.07,52.31,2.45,1.22,-.33),(-133.54,55.73,1.65,1.25,.25)]
def ground(x,y):
 q=T((x,y,42),(0,0,-1),12);assert q,(x,y);return q[0][2]
def positions():
 A=[]
 for j,(cx,cy,a,b,th) in enumerate(patch):
  L=[];r=Random(45412+71*j)
  for i in range(700):
   if len(L)==(81,74,55)[j]:break
   a0=r.uniform(0,tau);rad=sqrt(r.random())*(.88+.12*sin(a0*3+j));u=rad*a*cos(a0);v=rad*b*sin(a0)
   x=cx+u*cos(th)-v*sin(th);y=cy+u*sin(th)+v*cos(th);g=ground(x,y)
   if any((x-x0)**2+(y-y0)**2<.021 for x0,y0,_ in L):continue
   clean=True
   for dx,dy in ((0,0),(-.16,0),(.16,0),(0,-.15),(0,.15)):
    q=E((x+dx,y+dy,42),(0,0,-1),12)
    if q and q[0][2]>ground(x+dx,y+dy)-.04:clean=False;break
   if clean:L.append((x,y,g))
  assert len(L)>=(66,57,46)[j],(j,len(L));A.append(L)
 return A
roots=positions()
def build():
 C=bpy.data.collections.new(P+'Northwest juniper margins | three yarrow drifts');S.collection.children.link(C)
 palette=(('Grey olive low leaf',(.285,.396,.226)),('Pale underside',(.419,.510,.306)),('Stem sage',(.326,.421,.253)),('Ivory faces',(.779,.728,.523)),('Young butter disc',(.697,.570,.310)),('Full pale disc',(.836,.791,.630)),('Dried ochre bud',(.547,.457,.283)),('Dark lower green',(.235,.329,.202)))
 M=[]
 for n,c in palette:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.81;M.append(m)
 def add(n,b):
  V,F,K=b
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for f,i in zip(me.polygons,K):f.material_index=i
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 def tube(Q,core,r,k,n=6,aspect=1):
  V,F,K=Q;i0=len(V)
  for v,w in zip(core,r):
   V.extend((v[0]+w*cos(tau*j/n),v[1]+w*aspect*sin(tau*j/n),v[2]) for j in range(n))
  F.append(tuple(i0+i for i in range(n)));K.append(k[0])
  for i in range(len(core)-1):
   for j in range(n):
    a=i0+n*i+j;b=i0+n*i+(j+1)%n;F.append((a,b,b+n,a+n));K.append(k[min(i,len(k)-1)])
  F.append(tuple(i0+n*(len(core)-1)+i for i in range(n)));K.append(k[-1])
 def blade(Q,p,a,l,w,rise,mat):
  V,F,K=Q;i=len(V);d=Vector((cos(a),sin(a),0));n=Vector((-sin(a),cos(a),0));Z=Vector((0,0,1))
  V.extend(tuple(v) for v in [p,p+d*l*.48+Z*rise*.72+n*w,p+d*l+Z*rise,p+d*l*.48+Z*rise*.72-n*w,p+d*l*.44+Z*(rise*.74+.013),p+d*l*.46+Z*(rise*.69-.009)])
  for k in range(4):
   h=(k+1)%4;F.extend(((i+k,i+h,i+4),(i+h,i+k,i+5)));K.extend((mat,1))
 for j,L in enumerate(roots):
  Q=([],[],[]);B=([],[],[]);r=Random(21755+259*j)
  for x,y,g in L:
   h=r.uniform(.24,.56)*(1-j*.095);a=r.uniform(0,tau);sc=r.uniform(.026,.089)
   x1=x+.093*h+sc*cos(a);y1=y+.063*h+sc*sin(a);z=g+h
   tube(Q,[(x,y,g-.041),(.57*x+.43*x1,.57*y+.43*y1,g+.57*h),(x1,y1,z)],[.012,.008,.0035],[7,2])
   for i in range(r.randint(4,7)):
    z0=g+.04+i*h*.052;t=(z0-g)/h
    v=Vector((x+(x1-x)*t,y+(y1-y)*t,z0));a0=a+i*2.399
    for s in (-1,1):blade(Q,v,a0+s*.41,r.uniform(.078,.178),r.uniform(.014,.022),r.uniform(.02,.068),(0,7)[i%2])
   if r.random()<.13:continue
   n=r.randint(5,8);radius=r.uniform(.044,.102)
   for d in range(n+1):
    an=a+d*2.399;rad=0 if d==0 else radius*(.87+.13*sin(d*2.7+j))
    u=x1+rad*cos(an);v=y1+rad*sin(an);zz=z+.020+(radius-rad)*.23+r.uniform(-.006,.004)
    tube(Q,[(x1,y1,z-.057),(x1+(u-x1)*.5,y1+(v-y1)*.5,z-.027),(u,v,zz)],[.0043,.0036,.0029],[2,2],5)
    rr=r.uniform(.020,.035)
    tube(B,[(u,v,zz-.012),(u,v,zz+.003),(u,v,zz+.013)],[rr*.47,rr,rr*.76],[6,3,5 if (d+j)%3 else 4],6)
  add(f'{j+1} rooted feathered greenery and branched stems',Q)
  add(f'{j+1} separate floret discs on compound heads',B)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==6
 for o in V:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-6,o.name;bm.free()
 F=bvh(V,R);hit=0;openmeadow=0
 for L in roots:
  for x,y,z in L:
   q=F((x,y,z-.049),(0,0,1),.033);assert q and 'rooted feathered' in q[1],(q,x,y,z);hit+=1
 for y in (49.76,50.04,54.18,54.38):
  for x in (-139.6,-139.1,-138.6,-138.1,-137.6,-137.1,-136.6,-136.1,-135.6):
   assert not F((x,y,42),(0,0,-1),12),(x,y);openmeadow+=1
 return dict(stage='S454',closed_assemblies=6,rooted_individuals=hit,individuals_by_drift=[len(x) for x in roots],old_surface_and_obstruction_probes=5*hit,open_grass_gap_samples=openmeadow,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S454 west yarrow drifts']='Small stepped drifts of yarrow follow the shelves to the west of the juniper swale. Bare grass stays visible through and between the drifts.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
