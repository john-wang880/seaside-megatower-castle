import bpy,json,sys,random,math
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]; dest=Path(args[0]); cx,cy=map(float,args[1:3]);S=bpy.context.scene
terrain=next(o for o in S.objects if o.type=='MESH' and 'western headland with solid rock shore' in o.name.lower()); inv=terrain.matrix_world.inverted()
dg=bpy.context.evaluated_depsgraph_get();Z=Vector((0,0,-1))
def bed(x,y):
 yes,p,n,_=terrain.ray_cast(inv@Vector((x,y,250)),inv.to_3x3()@Z)
 if not yes:return None,None
 return (terrain.matrix_world@p).z, (terrain.matrix_world.to_3x3()@n).normalized().z
def scene(x,y):
 yes,p,_,_,o,_=S.ray_cast(dg,Vector((x,y,250)),Z,distance=270)
 return (p.z,o.name) if yes else (None,None)
old=set(bpy.data.objects.keys());rand=random.Random(278)
# Fixed patch locations and independent exclusion probes on the surrounding rock.
anchors=[(-7,-2,2.0,14),(0,2.2,2.1,17),(7,-1.4,1.8,12)]
probes=[(cx+dx,cy+dy,scene(cx+dx,cy+dy)) for dy in (-6,-5,5,6) for dx in range(-10,11)]
c=bpy.data.collections.new('S278 | Southwest headland salt garden');S.collection.children.link(c)
palette=[('ocean-bent stem',(.16,.22,.11)),('samphire deep olive',(.23,.33,.13)),('samphire lime tip',(.43,.55,.21)),('thrift grey-green blade',(.30,.39,.27)),('thrift rose florets',(.76,.29,.43)),('thrift shell-pink florets',(.98,.56,.63)),('thrift ivory centers',(.95,.78,.50))]
mats=[]
for name,col in palette:
 m=bpy.data.materials.new('S278 | '+name); m.diffuse_color=(*col,1);mats.append(m)
roots=[]
def appendmesh(v,f,m,verts,faces,matidx):
 i=len(v);v.extend(verts);f.extend(tuple(i+k for k in q) for q in faces);m.extend([matidx]*len(faces))
def segment(buf,start,end,w1,w2,mi,sides=5):
 axis=(end-start).normalized();u=axis.cross(Vector((1,.3,0))).normalized();vv=axis.cross(u).normalized()
 angles=[i*2*math.pi/sides for i in range(sides)]
 vs=[p+r*(math.cos(a)*u+math.sin(a)*vv) for p,r in [(start,w1),(end,w2)] for a in angles]
 fs=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
 fs.extend((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides))
 appendmesh(*buf,vs,fs,mi)
def blade(buf,base,a,length,rise,wi,mi):
 u=Vector((math.cos(a),math.sin(a),0));v=Vector((-u.y,u.x,0));z=Vector((0,0,rise));mid=base+u*length*.55+z*.72
 appendmesh(*buf,[base,mid+v*wi,mid+Vector((0,0,wi*.44)),mid-v*wi,base+u*length+z],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],mi)
for patch,(dx,dy,radius,count) in enumerate(anchors,1):
 accepted=[];buf=([],[],[])
 for i in range(500):
  if len(accepted)==count:break
  a=rand.random()*math.tau; rad=radius*math.sqrt(rand.random()); x=cx+dx+rad*math.cos(a);y=cy+dy+.67*rad*math.sin(a)
  if any(math.hypot(xx-x,yy-y)<.27 for xx,yy in accepted):continue
  z,n=bed(x,y); top,hit=scene(x,y)
  if z is None or n<.67 or top is None or hit!=terrain.name or abs(z-top)>.003:continue
  accepted.append((x,y));thrift=(len(accepted)+patch)%3!=0
  u=Vector((x,y,z-.075));ground=Vector((x,y,z))
  if thrift:
   for j in range(12):
    blade(buf,ground,rand.random()*math.tau,rand.uniform(.11,.28),rand.uniform(.08,.22),rand.uniform(.012,.026),3)
   for j in range(rand.choice((2,3,4))):
    h=rand.uniform(.28,.64);off=Vector((rand.uniform(-.13,.14),rand.uniform(-.15,.12),h));top=ground+off+Vector((.11,0,0));middle=u+(top-u)*.51-Vector((.045,0,0))
    segment(buf,u,middle,.017,.012,0);segment(buf,middle,top,.012,.009,0)
    for k in range(7):
     a=k*math.tau/7
     q=top+Vector((math.cos(a)*.065,math.sin(a)*.065,rand.uniform(-.013,.021)))
     segment(buf,top-Vector((0,0,.025)),q,.020,.043,4+(k+j)%2)
     segment(buf,q,q+Vector((0,0,.039)),.043,.014,4+(k+j)%2)
    segment(buf,top,top+Vector((0,0,.049)),.037,.024,6)
  else:
   for j in range(7):
    a=j*math.tau/7;v=Vector((math.cos(a),math.sin(a),0))
    h=rand.uniform(.16,.39);end=ground+v*.17+Vector((.065,0,h));mid=u+(end-u)*.56
    segment(buf,u,mid,.038,.037,1);segment(buf,mid,end,.042,.026,2)
    for k in (1,2,3):
     b=u+(end-u)*(.18+.18*k);q=b+v*(.075+.014*k)+Vector((0,0,.09))
     segment(buf,b,q,.032,.016,1+(k%2))
  roots.append({'x':x,'y':y,'z':z,'base_z':u.z,'patch':patch,'species':'thrift' if thrift else 'samphire'})
 assert len(accepted)==count,(patch,len(accepted),count)
 verts,faces,mi=buf; mesh=bpy.data.meshes.new(f'S278 coastal planting mesh {patch}');mesh.from_pydata(verts,[],faces);mesh.update()
 for m in mats:mesh.materials.append(m)
 for f,k in zip(mesh.polygons,mi):f.material_index=k
 obj=bpy.data.objects.new(f'S278 | Salt garden pocket {patch}',mesh);c.objects.link(obj);obj['root_count']=count
 assert not mesh.validate(verbose=True)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
assert len(set(bpy.data.objects.keys())-old)==3 and old<=set(bpy.data.objects.keys())
for x,y,b in probes:
 a=scene(x,y);assert a[1]==b[1] and (a[0]==b[0] or (a[0] is not None and abs(a[0]-b[0])<1e-4)),(x,y,b,a)
for q in roots:
 z,_=bed(q['x'],q['y']);assert .073<z-q['base_z']<.077
json.dump({'stage':'S278','existing_objects_preserved':len(old),'new_pockets':3,'probe_count':len(probes),'roots':roots,'matched_camera_xy':[cx,cy],'bed':terrain.name},open(dest/'qa.json','w'),indent=2)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'candidate.blend'),compress=True)
print('S278_QA',len(old),len(roots),len(probes))
