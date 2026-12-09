import bpy,math,random,bmesh,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);sc=bpy.context.scene
assert len(sc.objects)==12772
prefix='S268 | '
before=hashlib.sha256(repr(sorted((o.name,o.data.name if o.data else None,tuple(tuple(r) for r in o.matrix_world)) for o in sc.objects)).encode()).hexdigest()
terrain=bpy.data.objects['V002 | western headland with solid rock shore']
def land(x,y):
 h,p,n,i=terrain.ray_cast(Vector((x,y,70)),Vector((0,0,-1)));assert h,(x,y);return p.z
def clear(samples):
 d=bpy.context.evaluated_depsgraph_get();ans=[]
 for x,y,z in samples:
  hit,p,n,i,o,m=sc.ray_cast(d,Vector((x,y,z+10)),Vector((0,0,-1)),distance=12)
  ans.append((o.name,round(p.z,5)) if hit else None)
 return ans
samples=[(x,y,land(x,y)) for x in range(-169,-162) for y in range(-97,-78,2)]
baseline=clear(samples)
assert not any(a and a[1]>v[2]+1.3 for a,v in zip(baseline,samples)),(baseline[:4],samples[:4])
col=bpy.data.collections.new('S268 | Western lee woodland horseshoe');sc.collection.children.link(col)
def mat(n,rgb):
 m=bpy.data.materials.new(prefix+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
 s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*rgb,1);s.inputs['Roughness'].default_value=.87
 return m
bark=mat('Salt-polished gray bark',(.187,.120,.075))
greens=[mat('Canopy '+n,c) for n,c in [('deep inner',(.102,.198,.124)),('green shadow',(.158,.285,.143)),('olive leaf',(.228,.357,.156)),('sunlit edge',(.321,.438,.186)),('young teal',(.151,.302,.226))]]
def new():
 return [[],[],[]]
def pipe(buf,points,radii,sides,idx,angle=0):
 v,f,mi=buf; k=len(v)
 for i,(p,r) in enumerate(zip(points,radii)):
  axis=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
  u=axis.cross(Vector((0,1,0))).normalized()
  if u.length<.1:u=axis.cross(Vector((1,0,0))).normalized()
  w=axis.cross(u)
  for j in range(sides):
   a=j*math.tau/sides+angle;v.append(tuple(p+r*(math.cos(a)*u+math.sin(a)*w)))
 for i in range(len(points)-1):
  for j in range(sides):
   a=k+i*sides+j;b=k+i*sides+(j+1)%sides
   f.append((a,b,b+sides,a+sides));mi.append(idx)
 f.extend([tuple(k+j for j in reversed(range(sides))),tuple(k+(len(points)-1)*sides+j for j in range(sides))]);mi.extend([idx,idx])
def cloud(buf,center,sx,sy,sz,angle,R):
 v,f,mi=buf; n=12;k=len(v); rings=7
 ca,sa=math.cos(angle),math.sin(angle)
 for j in range(rings):
  z=-.91+j*1.82/(rings-1); w=math.sqrt(1-z*z)*(1+.12*math.cos(5*j))
  for i in range(n):
   a=math.tau*i/n+j*.14; r=w*(1+.14*math.cos(a*4+j*.65)+R.uniform(-.085,.085))
   u,vv=sx*r*math.cos(a),sy*r*math.sin(a)
   v.append(tuple(center+Vector((ca*u-sa*vv,sa*u+ca*vv,z*sz*(1+R.uniform(-.1,.1))))))
 for j in range(rings-1):
  for i in range(n):
   a=k+j*n+i;b=k+j*n+(i+1)%n
   f.append((a,b,b+n,a+n));mi.append(max(0,min(4,j//2+R.choice([-1,0,0,0,1]))))
 f.extend([tuple(k+i for i in reversed(range(n))),tuple(k+(rings-1)*n+i for i in range(n))]);mi.extend([0,3])
def obj(n,b,mats):
 v,f,mi=b;me=bpy.data.meshes.new(prefix+n);me.from_pydata(v,[],f);me.update()
 for m in mats:me.materials.append(m)
 for p,i in zip(me.polygons,mi):p.material_index=i;p.use_smooth=True
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0
 bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(prefix+n,me);col.objects.link(o);return o
p=[(-186,-88,4.8),(-182.4,-94.4,4.3),(-180.8,-83.4,6.5),(-178.8,-89.2,5.7),(-176.1,-97.2,3.3),(-176.,-80.8,5.7),(-173.3,-85.3,4.3),(-179.1,-98.2,2.4),(-185.8,-95.7,2.3),(-175.9,-92.0,2.2),(-173.4,-90.1,2.1),(-187.0,-83.6,2.6),(-158.6,-95.2,3.7),(-155.5,-90.6,5.7),(-152.0,-96.3,3.4),(-150.2,-85.4,6.3),(-156.2,-83.4,4.8),(-146.6,-91.5,5.5),(-144.0,-98.1,2.7),(-153.7,-80.8,3.6),(-146.2,-85.8,2.6),(-159.5,-87.0,2.3),(-148.9,-95.5,2.25),(-145.0,-83.1,2.3)]
metrics=[]
for k,(x,y,h) in enumerate(p):
 R=random.Random(2680+k); z=land(x,y)
 assert z>11 and z<18,(x,y,z)
 root=Vector((x,y,z-.29));drift=Vector((R.uniform(.62,1.15),R.uniform(-.42,.32),0))
 t=[root+Vector((0,0,h*i))+drift*(i*i) for i in (0,.29,.58,.82,1)]
 wood=new();leaves=new();r=.044*h
 pipe(wood,t,[r*1.25,r*.88,r*.66,r*.41,.023],9,0,R.random())
 for j in range(8):
  a=j*2.399+R.uniform(-.22,.22); u=Vector((math.cos(a),math.sin(a),0)); b=.43+j*.059 +R.uniform(-.035,.035)
  base=root+Vector((0,0,h*b))+drift*(b*b);end=base+u*h*R.uniform(.14,.34)*(1-j*.033)+drift*.56+Vector((0,0,h*R.uniform(.12,.24)))
  mid=base+(end-base)*.61+Vector((0,0,.055*h))
  pipe(wood,[base,mid,end],[r*R.uniform(.32,.48),r*.16,.011],7,0,a)
  for side in [-1,1]:
   fork=(mid+end)*.5+Vector((-u.y,u.x,.36))*h*.105*side +Vector((.06*h,0,.095*h))
   pipe(wood,[mid,(mid+fork)*.5,fork],[r*.14,r*.07,.008],6,0,a)
   cloud(leaves,fork,h*R.uniform(.15,.216),h*R.uniform(.102,.16),h*R.uniform(.085,.136),a,R)
  cloud(leaves,end,h*.21,h*.146,h*.135,a,R)
 cloud(leaves,t[-1]+Vector((.1,0,.15)),h*.19,h*.152,h*.162,0,R)
 b1=obj(f'{k+1:02} grown branch frame',wood,[bark]);b2=obj(f'{k+1:02} compound foliage',leaves,greens)
 b1['root_xyz']=(x,y,z);metrics.append([x,y,z,h,len(b1.data.vertices)+len(b2.data.vertices)])
bpy.context.view_layer.update()
assert clear(samples)==baseline
aft=hashlib.sha256(repr(sorted((o.name,o.data.name if o.data else None,tuple(tuple(r) for r in o.matrix_world)) for o in sc.objects if not o.name.startswith(prefix))).encode()).hexdigest()
assert aft==before and len(col.objects)==48
qa={'stage':'S268','rooted_trees_and_young':len(metrics),'closed_mesh_objects':len(col.objects),'vertices':sum(k[-1] for k in metrics),'original_objects_unchanged':12772,'untouched_gap_samples':len(samples),'roots':metrics}
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n');print({k:v for k,v in qa.items() if k!='roots'})
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
