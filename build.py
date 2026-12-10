"""S282: carve a crescent-shaped coastal blowout with a seaward deposition berm."""
import bpy,math,sys,json,hashlib,struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,qa=map(Path,sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
o=s.objects['V002 | western headland with solid rock shore']
assert not o.hide_render and o.type=='MESH'
m=o.data;assert m.users==1
M=o.matrix_world;inv=M.inverted()
def old_state(ob):
 h=hashlib.sha256()
 h.update(repr((ob.type,ob.data.name if ob.data else '',tuple(tuple(row) for row in ob.matrix_world),ob.hide_render,ob.hide_viewport,ob.hide_get())).encode())
 if ob.type=='MESH':
  for v in ob.data.vertices:h.update(struct.pack('<3f',*v.co))
  for p in ob.data.polygons:h.update(struct.pack('<I',p.material_index))
 return h.hexdigest()
original={q.name:old_state(q) for q in s.objects if q!=o}
faces=[tuple(p.vertices) for p in m.polygons]
base=[M@v.co for v in m.vertices]
def bvh(v):return BVHTree.FromPolygons(v,faces,all_triangles=False)
before=bvh(base)
def sample(tree,x,y):
 p,n,i,d=tree.ray_cast(Vector((x,y,90)),Vector((0,0,-1)))
 return p.z if p is not None else None
def wave(x,y):
 u=(x+97.0)/21.0
 v=(y+164.7-2.1*u*u+1.0*u)/8.1
 if abs(u)>=1 or abs(v)>=1 or y>=-158.3 or (y<-165.7 and (x<-106.5 or x>-89.5)):return (0.,0.)
 f=(1-u*u)**2 * (1-v*v)**2
 d=f*(-2.7*math.exp(-((v-.33)/.26)**2)+2.55*math.exp(-((v+.42)/.30)**2))
 return d,f*math.exp(-((v-.28)/.52)**2)
changes=[];matfaces=0
for i,p in enumerate(base):
 dz,w=wave(p.x,p.y)
 if abs(dz)>.004 and p.z>1.70:
  assert abs(dz)<=2.71
  m.vertices[i].co=inv@Vector((p.x,p.y,p.z+dz));changes.append((i,dz))
assert len(changes)>30 and min(d for _,d in changes)<-1.65 and max(d for _,d in changes)>1.55
def mat(name,color):
 n=bpy.data.materials.new(name);n.diffuse_color=(*color,1.);n.roughness=.91;n.use_nodes=True;bs=n.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1.);bs.inputs['Roughness'].default_value=.91
 m.materials.append(n);return len(m.materials)-1
sand=mat('S282 | rain-darkened ochre dune sand',(.38,.32,.23))
lip=mat('S282 | exposed wind-polished sand lip',(.43,.36,.255))
for q in m.polygons:
 p=M@q.center
 d,w=wave(p.x,p.y)
 if p.z>1.85 and w>.22:
  q.material_index=lip if w>.55 else sand;q.use_smooth=True;matfaces+=1
m.update()
after=bvh([M@v.co for v in m.vertices])
assert all(old_state(q)==original[q.name] for q in s.objects if q!=o)
assert faces==[tuple(p.vertices) for p in m.polygons]
extent=(-122,-72,-176,-154)
inter=[];ring=0
for x in range(-130,-63):
 for y in range(-181,-140):
  a,b=sample(before,x,y),sample(after,x,y)
  if a is None or b is None: assert a==b;continue
  if x<extent[0] or x>extent[1] or y<extent[2] or y>extent[3]+3:
   assert abs(a-b)<1e-5,(x,y,a,b);ring+=1
  else:inter.append(b-a)
guard=0
for q in s.objects:
 if not q.name.startswith('S272 | Maritime pine') or not q.name.endswith('wood'):continue
 points=sorted([q.matrix_world@v.co for v in q.data.vertices],key=lambda v:v.z)[:10]
 for p in points:
  a=sample(before,p.x,p.y);b=sample(after,p.x,p.y)
  assert a is not None and abs(a-b)<1e-5,(q.name,p,a,b)
  guard+=1
assert guard>=220
assert min(inter)<-1.6 and max(inter)>1.5 and ring>300 and matfaces>10
q={'stage':'S282','target':o.name,'previous_objects_unchanged':len(original),'terrain_vertices':len(base),'changed_vertices':len(changes),'material_faces':matfaces,'vertical_change_m':[min(d for _,d in changes),max(d for _,d in changes)],'interior_probes':len(inter),'unchanged_pine_root_probes':guard,'perimeter_unchanged':ring,'slope_probes_range_m':[min(inter),max(inter)],'scope':'south-facing dune apron below S135; no shoreline, path, water simulation or structure changes'}
qa.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print(q)
