"""S258: localized hawthorn and gorse transition on the south shoulder."""
import bpy,bmesh,sys,math,json,random,hashlib
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
terrain=bpy.data.objects['V002 | western headland with solid rock shore']
rng=random.Random(258127)
def fingerprint():
 return hashlib.sha256(repr([(o.name,o.data.name if o.data else None,tuple(tuple(r) for r in o.matrix_world)) for o in scene.objects if not o.name.startswith('S258 | ')]).encode()).hexdigest()
baseline=fingerprint()
dg=bpy.context.evaluated_depsgraph_get()
def hit(x,y):
 a,p,*_=terrain.ray_cast(Vector((x,y,70)),Vector((0,0,-1)),depsgraph=dg)
 assert a
 return p.z
def cast(x,y):
 ok,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,70)),Vector((0,0,-1)),distance=90)
 return (o.name,round(p.z,4)) if ok else None
watch=[(x,-111.5+i*.42) for x in (-124.5,-123.9,-123.3,-122.7,-122.1) for i in range(43)]
watch += [(x,y) for x in range(-124,-109,2) for y in range(-134,-116,2)]
control=[cast(*p) for p in watch]
cols=[('aged red-brown bark',(.245,.171,.103)),('warm bare twig',(.36,.267,.165)),('shadow olive',(.13,.212,.08)),('hawthorn middle leaf',(.225,.35,.125)),('southlit fresh leaf',(.365,.47,.182)),('ivory flower clusters',(.70,.69,.45)),('deep gorse',(.128,.25,.125)),('gorse tip',(.49,.462,.14))]
def mat(n,c):
 m=bpy.data.materials.new('S258 | '+n);m.diffuse_color=(*c,1)
 m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*[(k/2.4)**1.25 for k in c],1);q.inputs['Roughness'].default_value=.82
 return m
mats=[mat(*v) for v in cols]
c=bpy.data.collections.new('S258 | South hollow hawthorn fingers');scene.collection.children.link(c)
class Builder:
 def __init__(self):self.v=[];self.f=[];self.i=[]
 def add(self,verts,faces,idx):
  off=len(self.v);self.v.extend(verts)
  self.f.extend(tuple(off+i for i in p) for p in faces);self.i.extend([idx]*len(faces))
 def wood(self,points,rads,idx=0):
  n=7;v=[];f=[]
  for i,(p,r) in enumerate(zip(points,rads)):
   u=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
   a=u.cross(Vector((0,1,0))).normalized();b=u.cross(a).normalized()
   v.extend(p+r*(a*math.cos(j*2*math.pi/n)+b*math.sin(j*2*math.pi/n))*(.84+.2*rng.random()) for j in range(n))
  f.append(tuple(reversed(range(n))))
  for k in range(len(points)-1):
   f.extend((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for j in range(n))
  f.append(tuple(range(len(v)-n,len(v))))
  self.add(v,f,idx)
 def crown(self,pos,radii,idx,level=2):
  b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=level,radius=1);b.verts.index_update()
  ang=rng.uniform(-math.pi,math.pi);cs=math.cos(ang);sn=math.sin(ang)
  v=[]
  for q in b.verts:
   w=q.co;ra=rng.uniform(.81,1.20)
   x=w.x*radii[0]*ra;y=w.y*radii[1]*ra
   v.append(pos+Vector((cs*x-sn*y,sn*x+cs*y,w.z*radii[2]*ra)))
  fs=[tuple(v.index for v in it.verts) for it in b.faces];b.free()
  self.add(v,fs,idx)
 def finish(self,label):
  m=bpy.data.meshes.new('S258 | '+label);m.from_pydata(self.v,[],self.f);m.update()
  for q in mats:m.materials.append(q)
  for f,i in zip(m.polygons,self.i):f.material_index=i;f.use_smooth=False
  bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold for e in bm.edges);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(m.name,m);c.objects.link(o);return o
sites=[(-138.3,-107.6,3.4),(-136.0,-102.3,4.3),(-132.8,-110.9,3.7),(-131.2,-104.8,4.8),(-128.4,-100.0,3.9),(-127.6,-109.2,3.1),(-118.0,-108.5,3.6),(-114.5,-103.8,4.7),(-111.0,-110.1,3.5),(-108.3,-105.7,4.4),(-104.5,-109.8,3.8),(-100.3,-104.7,4.1),(-98.9,-100.3,3.5)]
root=[]
for i,(x,y,h) in enumerate(sites):
 z=hit(x,y); seen=cast(x,y);assert seen[0]==terrain.name or abs(seen[1]-z)<.12,(x,y,seen,z)
 p=Vector((x,y,z-.31));root.append((x,y,round(z,3),h))
 b=Builder();l=Builder()
 lean=Vector((.96,.40,0))
 elbow=p+Vector((.25,-.15,h*.36))
 head=p+lean*(h*.24)+Vector((0,0,h*.77))
 b.wood([p,p+Vector((.02,.04,.46)),elbow,head],[.08*h,.05*h,.032*h,.014*h])
 axis=rng.random()*6.28
 for k in range(5):
  a=axis+math.tau*k/5+rng.uniform(-.28,.28)
  r=Vector((math.cos(a),math.sin(a),0))
  tail=elbow+r*h*.20+lean*.28+Vector((0,0,h*.26))
  tip=tail+r*h*rng.uniform(.10,.20)+lean*.30+Vector((0,0,h*rng.uniform(.09,.26)))
  b.wood([elbow,tail,tip],[.037*h,.024*h,.0085*h],k%2)
  for j in range(4):
   ang=a+j*1.45
   off=Vector((math.cos(ang),math.sin(ang),0))*h*rng.uniform(.06,.19)
   u=tip+off+Vector((0,0,h*rng.uniform(-.06,.10)))
   b.wood([tail.lerp(tip,.63),u],[.009*h,.0028*h],1)
   r0=h*rng.uniform(.115,.182)
   l.crown(u,(r0*1.28,r0,r0*rng.uniform(.73,1.2)),rng.choices([2,3,4],[2,5,2])[0])
   if rng.random()<.6:
    s=r0*rng.uniform(.24,.40)
    l.crown(u+Vector((-.10,rng.uniform(-.2,.2),r0*.70)),(s*1.3,s*.85,s*.60),5,1)
 l.crown(head+lean*.1,(.21*h,.18*h,.15*h),3)
 b.finish(f'Hawthorn {i+1:02d} roots and bent forks');l.finish(f'Hawthorn {i+1:02d} leaf and blossom fans')
shrubs=[(-140.6,-109.9),(-139.7,-105.1),(-135.8,-111.6),(-132.4,-106.8),(-134.8,-100.1),(-129.8,-107.6),(-127.3,-103.2),(-128.0,-97.8),(-117.4,-106.0),(-115.8,-112.7),(-109.0,-111.9),(-108.0,-102.7),(-105.8,-104.2),(-104.0,-111.4),(-102.6,-101.1),(-96.6,-102.4),(-98.0,-107.9)]
for i,(x,y) in enumerate(shrubs):
 z=hit(x,y);p=Vector((x,y,z))
 b=Builder()
 for j in range(7):
  a=rng.random()*math.tau;d=rng.uniform(.10,.54);u=p+Vector((math.cos(a)*d, math.sin(a)*d,rng.uniform(.17,.46)))
  b.wood([p+Vector((0,0,-.20)),u],[.026,.009])
  r=rng.uniform(.25,.47)
  b.crown(u,(r*1.3,r,r*.78),6,2)
  if j%2==0:b.crown(u+Vector((.09,0,r*.61)),(r*.59,r*.50,r*.31),7,1)
 b.finish(f'Gorse toe {i+1:02d}')
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
assert [cast(*p) for p in watch]==control
assert fingerprint()==baseline
assert all(hit(x,y)>7 for x,y,_ in sites)
assert sum(o.name.startswith('S258 | Hawthorn') for o in c.objects)==2*len(sites)
assert min(x for o in c.objects for x,y,z in o.bound_box if x>-125)<-103
assert all(not (-124.65<x<-121.93) for o in c.objects for x,y,z in o.bound_box),[(o.name,[(round(x,2),round(y,2)) for x,y,z in o.bound_box if -124.65<x<-121.93]) for o in c.objects if any(-124.65<x<-121.93 for x,y,z in o.bound_box)]
c['S258_hawthorn_count']=len(sites);c['S258_clear_control_rays']=len(watch)
stats=dict(stage='S258',hawthorn=len(sites),gorse=len(shrubs),root_details=root,root_embed_m=[.31,.20],untouched_terrain_and_passage_rays=len(watch),closed_meshes=len(c.objects),mesh_vertices=sum(len(o.data.vertices) for o in c.objects),open_strip_x_m=[-124.65,-121.93])
(out/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print('S258 QA',stats)
