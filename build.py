import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]); qpath=Path(args[1]); S=bpy.context.scene
def sig():
 return {o.name:(o.data.name if o.data else None,tuple(round(v,8) for row in o.matrix_world for v in row),o.hide_render) for o in bpy.data.objects if not o.name.startswith('S271 |')}
old=sig()
def casts(points):
 deps=bpy.context.evaluated_depsgraph_get()
 return [tuple(round(v,5) for v in w) if hit else None for hit,w,*_ in (S.ray_cast(deps,Vector(pos),Vector(direction),distance=dist) for pos,direction,dist in points)]
walk=[((x,y,47.0),(0,0,-1),2.) for x in [45.1+i*.39 for i in range(10)] for y in [51.2+i*.47 for i in range(14)]]
walk += [((49.36,y,z),(1,0,0),2.4) for y in [55.9+i*.1 for i in range(12)] for z in (48.22,48.38,48.57,48.72,48.82)]
grid=[((x,y,48.65),(0,0,1),.57) for x in [45.1+i*.26 for i in range(16)] for y in [50.75+i*.31 for i in range(23)]]
before=casts(walk); prior_roof=casts(grid)
col=bpy.data.collections.new('S271 | Upper bath limestone ceiling');S.collection.children.link(col)
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
stone=[mat('S271 | Warm limestone %s'%i, c) for i,c in enumerate([(0.57,.48,.39),(.63,.54,.44),(.66,.57,.47),(.60,.51,.42)])]
trim=mat('S271 | Ivory dressed ribs',(.73,.65,.53))
shadow=mat('S271 | Raked stone joint',(.25,.19,.14))
x0,x1=44.84,49.46
def z(x):
 t=(x-x0)/(x1-x0);return 48.925+.169*math.sin(math.pi*t)**.82
def arched(name,a,b,y0,y1,dz,th,material,n):
 xs=[a+(b-a)*i/n for i in range(n+1)]
 verts=[(x,y,z(x)+dz+h) for x in xs for y,h in [(y0,0),(y1,0),(y1,th),(y0,th)]]
 faces=[(3,2,1,0)]+[(4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j) for i in range(n) for j in range(4)]+[(4*n+j for j in range(4))]
 faces=[tuple(f) for f in faces];mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 import bmesh
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new('S271 | '+name,mesh);col.objects.link(o);o.data.materials.append(material)
 return o
arched('Continuous backing to joints',x0,x1,50.52,57.98,.010,.092,shadow,48)
for i in range(12):
 a=x0+(x1-x0)*i/12;b=x0+(x1-x0)*(i+1)/12
 for j in range(6):
  y0=50.52+(57.98-50.52)*j/6;y1=50.52+(57.98-50.52)*(j+1)/6
  arched('Dressed ceiling stone %02d %02d'%(i,j),a+.006,b-.006,y0+.008,y1-.008,0,.105,stone[(i*7+j*3+(i*j)%3)%4],4)
for j,y in enumerate((51.32,54.21,57.12)):
 arched('Cross-rib crown %d'%j,x0,x1,y-.10,y+.10,-.064,.19,trim,48)
 arched('Cross-rib center bead %d'%j,x0,x1,y-.032,y+.032,-.088,.10,trim,48)
bpy.context.view_layer.update()
assert sig()==old
after=casts(walk);assert after==before,[(i,a,b) for i,(a,b) in enumerate(zip(before,after)) if a!=b][:5]
deps=bpy.context.evaluated_depsgraph_get();count=0; fixtures=0; k=0
for x in [45.1+i*.26 for i in range(16)]:
 for y in [50.75+i*.31 for i in range(23)]:
  hit,p,_,_,o,_=S.ray_cast(deps,Vector((x,y,48.65)),Vector((0,0,1)),distance=.57)
  assert hit and 48.65<p.z<49.13,(x,y,hit,o.name if o else None,list(p))
  if o.name.startswith('S271 |'):count+=1
  else:
   assert tuple(round(v,5) for v in p)==prior_roof[k],(o.name,p,prior_roof[k])
   fixtures+=1
  k+=1
assert count>=330
q={'retained_original_overhead_hits':fixtures,'prior_objects_unchanged':len(old),'floor_and_high_window_probes_unchanged':len(walk),'ceiling_hits':count,'closed_solids':len(col.objects),'room_span_m':[4.62,7.46],'spring_z':48.925,'crown_z':49.094,'min_rib_underside_z':48.837}
qpath.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
