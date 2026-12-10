"""S284: coastal woodland bracken skirts from the canopy down to the ground."""
import bpy,sys,math,json,random,bmesh,hashlib,struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
T=s.objects['V002 | western headland with solid rock shore'];down=Vector((0,0,-1))
def tree(obs):
 v=[];f=[]
 for o in obs:
  a=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);f.extend(tuple(a+i for i in p.vertices) for p in o.data.polygons)
 return BVHTree.FromPolygons(v,f)
land=tree([T])
def g(x,y):
 p,*_=land.ray_cast(Vector((x,y,80)),down,95);return p.z if p else None
def scene(x,y,z,d=60):
 h,p,n,i,o,m=s.ray_cast(dg,Vector((x,y,z)),down,distance=d);return (o.name,round(p.z,5)) if h else None
def signature(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_get())
old={o.name:signature(o) for o in s.objects}
th=hashlib.sha256()
for v in T.data.vertices:th.update(struct.pack('<3f',*v.co))
terrain=th.hexdigest()
route=tree([o for o in s.objects if o.name.startswith(('S199 | Windbreak to sea steps, continuous stone fines','S176 | Stair course'))])
rp=[]
for i in range(141):
 for j in range(142):
  x,y=-154+i*.22,-162+j*.25
  q,*_=route.ray_cast(Vector((x,y,35)),down,38)
  if q:rp.append((x,y))
assert len(rp)>900
guard=[(x,y) for x in (-123,-121,-119,-117) for y in range(-156,-128,2)]
before=[scene(x,y,45) for x,y in guard]
roots=[]
for o in s.objects:
 if o.name.startswith('S272 | Maritime pine') and o.name.endswith('wood'):
  v=sorted([o.matrix_world@p.co for p in o.data.vertices],key=lambda q:q.z)[:9]
  roots.append((sum(p.x for p in v)/len(v),sum(p.y for p in v)/len(v)))
assert len(roots)==22
c=bpy.data.collections.new('S284 | Bracken skirts at southern pine belt');s.collection.children.link(c)
r=random.Random(284571)
M=[]
for title,rgb in [('peat-dark rachis',(.23,.127,.050)),('damp lower fronds',(.153,.24,.067)),('olive foliage',(.255,.36,.109)),('new frond shoots',(.375,.462,.157)),('gilded sunward bracken',(.445,.297,.087)),('copper woodland fringe',(.46,.214,.071))]:
 m=bpy.data.materials.new('S284 | '+title);m.diffuse_color=(*rgb,1);m.roughness=.83;m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.83;M.append(m)
def add_prism(v,f,ids,p,ix):
 start=len(v)
 for dz in (-.009,.009):v.extend((q.x,q.y,q.z+dz) for q in p)
 k=len(p)
 f.extend((tuple(start+i for i in reversed(range(k))),tuple(start+k+i for i in range(k))))
 ids.extend((ix,ix))
 for i in range(k):
  j=(i+1)%k;f.append((start+i,start+j,start+j+k,start+i+k));ids.append(ix)
frond_probes=[]
def make(group,locations):
 v=[];f=[];ids=[]
 for x,y,z,h in locations:
  phase=r.uniform(0,math.tau);p0=Vector((x,y,z-.10))
  autumn=r.random()<.29
  for j in range(r.randint(5,7)):
   a=phase+j*1.059+r.uniform(-.19,.19);ww=Vector((math.cos(a),math.sin(a),0)); side=Vector((-ww.y,ww.x,0));sc=h*r.uniform(.70,1.12)
   def pp(t):return p0+ww*(sc*.79*t)+Vector((.12*t*t,0,sc*(.13+1.01*math.sin(t*1.69)-.16*t*t)))
   cs=[p0,pp(.24),pp(.50),pp(.75),pp(1.)]
   if j==0:frond_probes.append((z,(cs[1]+cs[2])*.5))
   for A,B in zip(cs,cs[1:]):
    w=side*.016
    add_prism(v,f,ids,[A-w,A+w,B+w*.55,B-w*.55],0)
   for l in range(1,8):
    t=.27+l*.085;p=pp(t);w=sc*(.212*(math.sin(math.pi*t)**.75)+.027)
    for sg in (-1,1):
     angle=side*sg
     mid=p+angle*(.45*w)+ww*(w*.16)+Vector((0,0,.025));tip=p+angle*w+ww*w*.44+Vector((0,0,-.029))
     idx=r.choices([1,2,3,4,5],[1,2,1,5,4] if autumn else [3,6,3,2,0])[0]
     add_prism(v,f,ids,[p-ww*w*.16,mid-ww*w*.20,tip,mid+ww*w*.155,p+ww*w*.10],idx)
 me=bpy.data.meshes.new('Bracken continuous visual pocket '+str(group));me.from_pydata(v,[],f)
 for m in M:me.materials.append(m)
 for face,i in zip(me.polygons,ids):face.material_index=i
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('S284 | Wind-bent bracken field '+str(group),me);c.objects.link(o);return o
done=[]; counts=[]
for j,(cx,cy,wx,wy,n) in enumerate(((-137.1,-146.8,8.2,10.8,48),(-105.0,-144.7,9.2,9.7,54))):
 sel=[]
 for k in range(7000):
  u,v=r.uniform(-1,1),r.uniform(-1,1)
  if u*u+v*v>1 or (v>.23 and u*u+v*v>.70 and r.random()<.76):continue
  x,y=cx+u*wx,cy+v*wy
  if -123.9<x<-115.7 or y<-157.5:continue
  near=min(math.hypot(x-a,y-b) for a,b in roots)
  if not .88<near<4.6 or any(math.hypot(x-a,y-b)<1.68 for a,b in rp):continue
  if any(math.hypot(x-a,y-b)<.95 for a,b,*_ in done):continue
  z=g(x,y)
  if z is None or z<2.7:continue
  if any((g(a,b) is None or abs(g(a,b)-z)>.52) for a,b in ((x+.53,y),(x-.53,y),(x,y+.53),(x,y-.53))):continue
  top=scene(x,y,z+1.07,1.5)
  if not top or top[0]!=T.name or abs(z-top[1])>.004:continue
  h=r.uniform(.55,.95)
  loc=(x,y,z,h);done.append(loc);sel.append(loc)
  if len(sel)==n:break
 assert len(sel)==n,(j,len(sel));counts.append(len(sel));make(j+1,sel)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
assert all(signature(s.objects[n])==o for n,o in old.items())
q=hashlib.sha256()
for v in T.data.vertices:q.update(struct.pack('<3f',*v.co))
assert q.hexdigest()==terrain
assert [scene(x,y,45) for x,y in guard]==before
bt=tree(c.objects); hits=0
for z,loc in frond_probes:
 p,*_=bt.ray_cast(Vector((loc.x,loc.y,z+2)),down,2)
 if p and p.z>z+.065:hits+=1
assert len(frond_probes)==len(done) and hits==len(done),(hits,len(done))
for x,y in rp:
 p,*_=bt.ray_cast(Vector((x,y,35)),down,38)
 assert p is None,(x,y,p)
qa={'stage':'S284','prior_objects_unchanged':len(old),'native_terrain_coords_sha256':terrain,'closed_patch_meshes':len(c.objects),'new_mesh_vertices':sum(len(o.data.vertices) for o in c.objects),'root_verified_clusters':len(done),'roots_with_detectable_fronds':hits,'clusters_per_skirt':counts,'clear_saddle_probes':len(guard),'clear_path_and_steps_probes':len(rp),'field_root_placements':[[round(q,4) for q in p] for p in done]}
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False)
print({k:v for k,v in qa.items() if k!='field_root_placements'})
