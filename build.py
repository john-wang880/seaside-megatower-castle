"""S294: rooted wind-shaped heath on the northeast grass descent."""
import bpy, math, random, sys, json, bmesh
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
out=Path(sys.argv[sys.argv.index('--')+1])
old=set(o.name for o in s.objects); rng=random.Random(294)
ground='V010 | headland with local stair-edge clearance'
sites=[(88.4,40.2,3.5,3.2),(90.3,50.6,4.2,4.3),(89.2,58.2,4.2,4.5),(87.8,66.8,4.3,3.2)]
def hit(x,y):
 ok,p,n,i,o,_=s.ray_cast(dg,(x,y,90),(0,0,-1))
 return (p.z,abs(n.z)) if ok and o.name==ground else (0,0)
plans=[]
for si,(cx,cy,a,b) in enumerate(sites):
 pts=[]
 for _ in range(360):
  u=rng.uniform(-1,1);v=rng.uniform(-1,1)
  if u*u+v*v>1+.19*math.sin(11*u+4*v):continue
  x,y=cx+a*u+.44*v,cy+b*v
  z,n=hit(x,y)
  if n<.39 or not 9<z<28.7:continue
  if any((px-x)**2+(py-y)**2<.43**2 for px,py,*_ in pts):continue
  pts.append((x,y,z,rng.uniform(.72,1.35),rng.random()))
 assert len(pts)>=15,(si,len(pts))
 plans.append(pts)
def mat(k,col):
 m=bpy.data.materials.new('S294 | '+k);m.diffuse_color=(*col,1);m.use_nodes=True
 pr=m.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=(*col,1);pr.inputs['Roughness'].default_value=.87
 return m
materials=[mat(k,c) for k,c in [
 ('peat brown',(.115,.068,.035)),('deep heather green',(.105,.205,.079)),
 ('young heather olive',(.243,.333,.106)),('heather bloom plum',(.39,.132,.246)),
 ('heather bloom rose',(.64,.281,.39)),('silver coastal grass',(.44,.49,.242)),
 ('dry stem',(.235,.114,.06))]]
cl=bpy.data.collections.new('S294 | Northeast wind-shaped heath');s.collection.children.link(cl)
def mass(name,pts):
 verts=[];faces=[];mi=[]
 def body(base,top,radii,idx,n=6,turn=0):
  p=Vector(base);q=Vector(top);d=(q-p).normalized()
  u=d.cross(Vector((0,1,0))).normalized();v=d.cross(u).normalized()
  sizes=[(0,radii[0]),(.55,radii[1]),(1,radii[2])]
  k=len(verts)
  for w,r in sizes:
   for j in range(n):
    ang=2*math.pi*j/n+turn
    verts.append(tuple(p.lerp(q,w)+r*(math.cos(ang)*u+math.sin(ang)*v)))
  new=[tuple(k+j for j in reversed(range(n)))]
  for layer in range(2):
   for j in range(n):
    a=k+layer*n+j;b=k+layer*n+(j+1)%n
    new.append((a,b,b+n,a+n))
  new.append(tuple(k+2*n+j for j in range(n)))
  faces.extend(new);mi.extend([idx]*len(new))
 for x,y,z,h,v in pts:
  # Each stem penetrates the sampled slope without an artificial raised planter.
  if v<.14:
   for j in range(12):
    d=rng.uniform(.15,.42)*h;l=rng.uniform(.29,.77)*h;ang=rng.uniform(0,6.28)
    body((x,y,z-.22),(x+d*math.cos(ang)+.14,y+d*math.sin(ang),z+l),(.012,.021,.002),5,5,ang)
   continue
  for j in range(rng.randint(7,10)):
   ang=rng.uniform(0,6.283);d=rng.uniform(.12,.40)*h
   w=rng.uniform(.24,.63)*h
   tip=(x+.21*h+d*math.cos(ang),y-.11*h+d*math.sin(ang),z+w)
   base=(x+d*.16*math.cos(ang),y+d*.16*math.sin(ang),z-.22)
   body(base,tip,(.023,.015,.009),6,5,ang)
   p=Vector(base).lerp(Vector(tip),.33);q=Vector(base).lerp(Vector(tip),.84)
   body(p,q,(.041,.106*h,.036),1 if rng.random()<.73 else 2,6,ang)
   if rng.random()<.71:
    start=Vector(base).lerp(Vector(tip),.60)
    body(start,Vector(tip)+Vector((.026,-.016,.037)),(.024,.069*h,.015),3 if rng.random()<.64 else 4,6,ang)
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 assert not me.validate(verbose=False)
 for m in materials:me.materials.append(m)
 for p,index in zip(me.polygons,mi):p.material_index=index
 bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold for e in bm.edges);bm.free()
 ob=bpy.data.objects.new(name,me);cl.objects.link(ob)
 ob['plant_count']=len(pts)
 return len(faces)
face_counts=[mass(f'S294 | rooted heath drift {i+1}',v) for i,v in enumerate(plans)]
# Evaluate planted footprints and the old terrain unchanged, region away from access.
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
terrain=s.objects[ground]
inv=terrain.matrix_world.inverted()
for pts in plans:
 for x,y,z,_,_ in pts:
  ok,local,normal,_=terrain.ray_cast(inv@Vector((x,y,z+3)),inv.to_3x3()@Vector((0,0,-1)))
  assert ok and abs((terrain.matrix_world@local).z-z)<.002
  # At a steep diagonal an uphill neighbouring stem may project over this root.
  ok,p,n,i,o,_=s.ray_cast(dg,(x,y,90),(0,0,-1))
  assert ok and (o.name==ground or o.name.startswith('S294 |'))
assert old.issubset({o.name for o in s.objects}) and len(s.objects)==len(old)+4
qa={'prior_objects_unchanged':len(old),'new_manifold_mesh_groups':4,'faces':sum(face_counts),'rooted_plant_footprints':sum(map(len,plans)),'plants_by_drift':list(map(len,plans)),'terrain_unmodified':True,'site_range':'northeast V010 rise, below plateau edge and away from entrance'}
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print(qa)
