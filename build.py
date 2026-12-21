import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S541 | '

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
old=[o for o in S.objects if not o.name.startswith(P)]
R=((124.10,125.81),(182.42,185.52),(.33,2.08))
E=bvh(old,R)
legacy=[o for o in old if o.name.startswith('S182 |')]
D=bvh([o for o in legacy if 'deck board' in o.name or 'broad tread' in o.name or 'approach board' in o.name],R)
X0=124.38;X1=125.54;Y0=183.110;Y1=183.487;Z=.46
C=None;MAT=[]
def put(n,V,F,k):
 d=bpy.data.meshes.new(P+n);d.from_pydata(V,[],F);d.materials.append(MAT[k]);d.update()
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new(P+n,d);C.objects.link(o);return o
def loft(n,rows,k):
 N=len(rows[0]);L=len(rows)
 F=[tuple(reversed(range(N)))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,i*N+j) for i in range(L-1) for j in range(N)]+[tuple(range((L-1)*N,L*N))]
 # Set each connecting face to a proper quad with matching side labels.
 F=[F[0]]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(L-1) for j in range(N)]+[F[-1]]
 return put(n,[a for row in rows for a in row],F,k)
def box(n,a,b,c,d,e,f,k,r=.002):
 pts=[(z,q) for z,q in ((e,r),(e+r,0),(f-r,0),(f,r))]
 return loft(n,[[(a+q,c+q,z),(b-q,c+q,z),(b-q,d-q,z),(a+q,d-q,z)] for z,q in pts],k)
def bead(n,x,y,z,r,h,k):
 N=12
 return loft(n,[[(x+g*cos(2*pi*j/N),y+g*sin(2*pi*j/N),z+a) for j in range(N)] for a,g in ((0,r*.83),(.25*h,r),(.72*h,r),(h,r*.74))],k)
def surf(ray,x,y,z=2.07):
 return ray((x,y,z),(0,0,-1),1.74)
def build():
 global C,MAT
 C=bpy.data.collections.new(P+'Beacon boarding steps | grit grate and bronze scuff marks');S.collection.children.link(C)
 for n,c,r in [('Tarred end grain',(.180,.136,.097),.84),('Beaten sea bronze',(.402,.292,.145),.52),('Verdigris darkened bronze',(.230,.313,.248),.58),('Work-hardened brass glints',(.577,.418,.192),.43),('Old slate grit enamel',(.235,.254,.252),.92),('Warm dark iron',(.214,.172,.133),.66)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
  MAT.append(m)
 # A pair of low entry ramps, shaped as tapers ending at deck level, frame a comb of replaceable bars.
 for s,y in ((1,Y0),(-1,Y1)):
  pts=[(y,Z-.003,.004),(y+s*.036,Z-.003,.019),(y+s*.058,Z-.003,.027)]
  loft(f'Sloped bronze entry apron {s:+d}',[[(X0+.02,y,z),(X1-.02,y,z),(X1,y,z+h*.55),(X1-.016,y,z+h),(X0+.016,y,z+h),(X0,y,z+h*.55)] for y,z,h in pts],1)
 for s,x in ((-1,X0+.015),(1,X1-.015)):
  box(f'Continuous bronze cheek {s:+d}',x-.015,x+.015,Y0+.029,Y1-.029,Z-.004,Z+.022,2,.003)
 for j in range(6):
  y=Y0+.057+j*.0523
  # The footing bears on the existing boards. A narrow bronze crest sits above the matte oak comb.
  box(f'Oak comb bedded spine {j+1}',X0+.021,X1-.021,y-.012,y+.014,Z-.005,Z+.021,0,.002)
  box(f'Bronze comb wear crest {j+1}',X0+.025,X1-.025,y-.0077,y+.0094,Z+.018,Z+.027,1 if j%3 else 2,.002)
  for i,x in enumerate((X0+.045,X1-.045)):
   bead(f'Peened comb stud {j+1}-{i+1}',x,y,Z+.025,.013,.009,3)
 # Eight shallow cues at the outer edges of existing steps, leaving their existing center clear.
 for j,(y,h) in enumerate(((183.982,.46),(184.344,.64),(184.705,.82),(185.072,1.0))):
  for s,x in ((-1,124.37),(1,125.545)):
   # Two tapering teeth pick up the last light without a painted band across the stair.
   for i in (0,1):
    u=x+.048*i
    loft(f'Bronze tread glint {j+1} {s:+d}/{i+1}',[[(u-.012,p,h+e),(u+.012,p,h+e),(u+.012,p,h+f),(u-.012,p,h+f)] for p,e,f in ((y-.022,-.006,.001),(y-.010,-.006,.012),(y+.027,-.006,.012),(y+.046,-.006,.001))],3 if i==0 else 2)
   for i in (0,1):
    bead(f'Tread glint rivet {j+1} {s:+d}/{i+1}',x+i*.048,y+.008,h+.009,.009,.009,5)
def B(ob):
 m=ob.matrix_world; d=ob.data; d.calc_loop_triangles()
 return BVHTree.FromPolygons([m@v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 N=[o for o in S.objects if o.name.startswith(P)]
 assert len(N)==60,len(N)
 for o in N:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-9 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 rails={k:B(o) for o in N if 'bedded spine' in (k:=o.name)}
 boards=[B(o) for o in legacy if 'deck board' in o.name]
 oldsteps=[B(o) for o in legacy if 'broad tread' in o.name or 'approach board' in o.name]
 ext=[B(o) for o in legacy if 'side handrail' in o.name or 'stanchion' in o.name or 'mooring bit' in o.name or 'Copper collar' in o.name]
 for o in N:
  b=B(o)
  assert not any(b.overlap(e) for e in ext),o.name
  if 'bedded spine' in o.name or 'bronze cheek' in o.name.lower() or 'entry apron' in o.name:
   assert any(b.overlap(a) for a in boards),('Unseated grate',o.name)
  if 'wear crest' in o.name:
   assert any(b.overlap(a) for a in rails.values()),('Unseated crest',o.name)
  if 'Bronze tread glint ' in o.name:
   assert any(b.overlap(a) for a in oldsteps),('Unseated marker',o.name)
 K=bvh(N,R);count=0;slot_count=0
 for j in range(6):
  y=Y0+.057+j*.0523
  for i in range(25):
   x=X0+.062+i*.043
   a=surf(K,x,y);b=surf(D,x,y)
   assert a and b and 'wear crest' in a[1] and 0<=a[0][2]-b[0][2]<.036,(a,b)
   assert not K((x,y,.496),(0,0,1),1.55),(x,y)
   count+=1
   if j<5:
    assert not surf(K,x,y+.025),(x,y)
    slot_count+=1
 clear=0
 for j in range(24):
  y=183.58+j*.078
  for i in range(8):
   x=124.59+i*.100
   assert not surf(K,x,y),(x,y)
   clear+=1
 # Center of each original approach flight remains free of new hardware.
 return dict(stage='S541',closed_trim_parts=len(N),bedded_spines=6,bedded_frame_pieces=4,bedded_wear_crests=6,bedded_tread_markers=16,boarding_grate_probes=count,uncovered_grit_slot_probes=slot_count,preserved_stair_center_probes=clear,legacy_mesh_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['legacy_mesh_digest']==h
if not verify:
 S['S541 Beacon landing weathered fittings']='Shallow bronze boot grate and edge tread cues on the original S182 boarding route. Existing structural deck, mooring bits and side rails retained.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
