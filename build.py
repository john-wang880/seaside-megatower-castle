import bpy, math,random,sys,json,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
out,qr=map(Path,sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene; dep=bpy.context.evaluated_depsgraph_get()
terra=bpy.data.objects['V002 | western headland with solid rock shore']
mesh=terra.data
bvh=BVHTree.FromPolygons([terra.matrix_world@v.co for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons])
def ground(x,y):
 p,*_=bvh.ray_cast(Vector((x,y,95)),Vector((0,0,-1)),110)
 assert p is not None
 return p.z
def scene_z(dep,x,y):
 h,p,_,_,o,_=s.ray_cast(dep,Vector((x,y,95)),Vector((0,0,-1)),distance=110)
 return (round(p.z,5),o.name) if h else None
def sig():
 return {o.name:(o.data.name if o.data else None,tuple(round(v,8) for row in o.matrix_world for v in row),o.hide_render) for o in bpy.data.objects if not o.name.startswith('S272 |')}
old=sig(); rs=random.Random(27233)
guards=[(-148+i*2.6,y) for y in (-163.,-130.) for i in range(24)]+[(x,-162+i*1.43) for x in (-148.,-89.) for i in range(24)]
# Keep the saddle between the two visibly separate groves unplanted.
guards += [(x,-157+i*1.45) for x in (-122.,-120.,-118.) for i in range(16)]
guard_prev=[scene_z(dep,x,y) for x,y in guards]
col=bpy.data.collections.new('S272 | Southern windshorn pine belt'); s.collection.children.link(col)
def mat(n,c):
 m=bpy.data.materials.new('S272 | '+n);m.diffuse_color=(*c,1);return m
bark=mat('Sun-dried bark',(.22,.146,.089))
pine=[mat(n,c) for n,c in [('Needle shadow',(.105,.179,.108)),('Sea pine',(.15,.252,.139)),('Sunlit tips',(.244,.326,.163)),('Old needles',(.195,.245,.124))]]
def obj(name,arr,mats):
 vs,fs,ids=arr
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 for m in mats:me.materials.append(m)
 for f,i in zip(me.polygons,ids):f.material_index=i
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('S272 | '+name,me);col.objects.link(o);return o
def rings(arr,cs,radii,n,kind=0):
 vs,fs,ids=arr;offs=len(vs)
 for k,(c,r) in enumerate(zip(cs,radii)):
  axis=(Vector(cs[min(k+1,len(cs)-1)])-Vector(cs[max(k-1,0)])).normalized()
  a=axis.cross(Vector((0,1,0))).normalized(); b=axis.cross(a)
  phase=.14*(k%2)
  for j in range(n):
   t=2*math.pi*j/n+phase;rr=r*(1+rs.uniform(-.19,.19)) if kind else r
   v=Vector(c)+rr*(math.cos(t)*a+math.sin(t)*b);vs.append(tuple(v))
 fs.append(tuple(offs+j for j in reversed(range(n))));ids.append(0)
 for k in range(len(cs)-1):
  for j in range(n):
   j1=(j+1)%n;fs.append((offs+k*n+j,offs+k*n+j1,offs+(k+1)*n+j1,offs+(k+1)*n+j))
   ids.append(rs.choices([0,1,2,3],[2,6,2,1])[0] if kind else 0)
 fs.append(tuple(offs+(len(cs)-1)*n+j for j in range(n)));ids.append(2 if kind else 0)
def object_bvh(objects):
 vs=[];fs=[]
 for o in objects:
  n=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices);fs.extend(tuple(n+i for i in f.vertices) for f in o.data.polygons)
 return BVHTree.FromPolygons(vs,fs)
route=object_bvh([o for o in bpy.data.objects if o.name.startswith(('S199 | Windbreak to sea steps, continuous stone fines','S176 | Stair course'))])
down=Vector((0,0,-1));route_points=[]
for i in range(145):
 for j in range(154):
  x,y=-154+i*.18,-165+j*.25
  p,_,_,_=route.ray_cast(Vector((x,y,30)),down,29)
  if p is not None:route_points.append(tuple(p))
assert len(route_points)>2100
roots=[]; detail=[]
for group,(cx,cy,rx,ry,count) in enumerate(((-136,-149,8.7,8.6,10),(-105,-145.8,10.4,9.2,12))):
 pts=[]
 for _ in range(1500):
  u,v=rs.uniform(-1,1),rs.uniform(-1,1)
  if u*u+v*v>1:continue
  x,y=cx+u*rx,cy+v*ry
  if any((x-a)**2+(y-b)**2<2.65**2 for a,b,_ in route_points):continue
  if any(math.hypot(x-a,y-b)<2.22 for a,b,*_ in roots):continue
  z=ground(x,y)
  checks=[(x,y),(x+1.05,y),(x-1.05,y),(x,y+1.05),(x,y-1.05)]
  if z<2.8 or max(abs(ground(a,b)-z) for a,b in checks)>1.12:continue
  if any((w:=scene_z(dep,a,b)) is None or abs(w[0]-ground(a,b))>.115 for a,b in checks):continue
  h=rs.uniform(2.0,4.45); lean=rs.uniform(.34,.67)
  roots.append((x,y,z,h));pts.append((x,y))
  i=len(roots); wood=([],[],[]); leaves=([],[],[])
  radi=rs.uniform(.094,.15)
  rings(wood,[(x,y,z-.28),(x+.07,y+.02,z+h*.28),(x+lean*.56,y+.13,z+h*.65),(x+lean,y+.25,z+h*1.03)], [radi,radi*.83,radi*.52,.024],9)
  for j in range(12):
   t=2.399963*j+rs.uniform(-.18,.18); rel=.25+.055*j
   offset=h*(.35-.19*rel)*(1+.14*math.cos(t));bx=x+lean*rel;by=y+.2*rel;bz=z+rel*h
   ex=bx+offset*math.cos(t)+.18;ey=by+offset*math.sin(t);ez=bz+.105*h+rs.uniform(-.08,.07)
   rings(wood,[(bx,by,bz),((bx+ex)/2,(by+ey)/2,(bz+ez)/2-.06),(ex,ey,ez)],[radi*.45,radi*.31,.017],6)
   for k in range(2):
    fx=ex+rs.uniform(-.21,.31);fy=ey+rs.uniform(-.24,.24);fz=ez+.025+rs.uniform(-.10,.18)
    w=h*rs.uniform(.10,.145)*(1.07-.24*rel); hz=h*rs.uniform(.145,.205)
    rings(leaves,[(fx-.07,fy,fz-hz*.28),(fx,fy,fz),(fx+.13,fy+.03,fz+hz*.38),(fx+.23,fy+.06,fz+hz)], [w*.36,w,w*.61,.018],9,1)
  rings(leaves,[(x+lean*.7,y+.18,z+h*.79),(x+lean,y+.25,z+h*.93),(x+lean+.10,y+.28,z+h*1.12)],[h*.135,h*.096,.017],10,1)
  obj(f'Maritime pine {i:02d} wood',wood,[bark]);obj(f'Maritime pine {i:02d} needle fans',leaves,pine)
  if len(pts)==count:break
 assert len(pts)==count,(group,len(pts))
bpy.context.view_layer.update()
assert sig()==old
dep=bpy.context.evaluated_depsgraph_get()
assert [scene_z(dep,x,y) for x,y in guards]==guard_prev
for i,(x,y,z,h) in enumerate(roots,1):
 hit=scene_z(dep,x+.1,y+.1)
 assert hit is not None and hit[0]>z+.3 and hit[1].startswith('S272 |'),(x,y,z,hit)
 wood=bpy.data.objects[f'S272 | Maritime pine {i:02d} wood']
 assert min(v.co.z for v in wood.data.vertices)<z-.24
 detail.append([round(v,5) for v in (x,y,z,h)])
new=object_bvh(col.objects)
for x,y,z in route_points:
 p,_,_,_=new.ray_cast(Vector((x,y,30)),down,29)
 assert p is None,(x,y,z,p)
q={'clear_existing_path_and_steps_probes':len(route_points),'roots':detail,'trees':len(roots),'closed_meshes':len(col.objects),'new_vertices':sum(len(o.data.vertices) for o in col.objects),'unchanged_prior_objects':len(old),'unaltered_perimeter_and_saddle_probes':len(guards),'terrain_name':terra.name}
qr.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
