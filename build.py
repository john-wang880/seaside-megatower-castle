"""S257: stone and blue-glazed shallow vault for the north approach corridor."""
import math,json,sys,bpy,bmesh,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
W,E=3.50,5.40
C=(W+E)/2
Y0,Y1=39.67,45.40
spring,rise=31.24,.255
cor=bpy.data.objects['V012 | north corridor ceiling lining']
assert abs(min((cor.matrix_world@Vector(x)).z for x in cor.bound_box)-31.55)<1e-4
old=tuple((o.name,tuple(tuple(r) for r in o.matrix_world),o.data.name if o.data else None) for o in sc.objects)
dg=bpy.context.evaluated_depsgraph_get()
def ray(o,d):
 hit,loc,normal,index,obj,matrix=sc.ray_cast(dg,Vector(o),Vector(d),distance=9)
 return (obj.name,round((loc-Vector(o)).length,5)) if hit else None
# Sample the actual pre-existing walk surface and unobstructed corridor volume.
floors=[(x,39.8+i*.14,30.1) for x in (3.66,3.94,4.45,4.96,5.16) for i in range(40)]
passage=[((x,39.58,z),(0,1,0)) for x in (3.72,4.08,4.45,4.82,5.02) for z in (29.26,29.86,30.35,30.78,31.08)]
head=[(x,40+i*.17,30.95) for x in (3.66,3.93,4.18,4.45,4.72,4.97,5.24) for i in range(31)]
bf=[ray(p,(0,0,-1)) for p in floors]
bp=[ray(p,d) for p,d in passage]
bh=[ray(p,(0,0,1)) for p in head]
assert all(q and q[1]>.94 for q in bf)
def mat(n,color,rough=.70):
 m=bpy.data.materials.new('S257 | '+n)
 m.diffuse_color=(*color,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough
 return m
mats=[mat('smoke-grey ashlar',(.31,.33,.34)),mat('pale limestone ribs',(.69,.59,.44)),mat('midnight blue glazed voussoirs',(.048,.138,.24),.28),mat('brass inlay',(.54,.30,.095),.32)]
mats[3].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.68
c=bpy.data.collections.new('S257 | Glazed north passage vault');sc.collection.children.link(c)
made=[]
def block(name,xlo,xhi,ylo,yhi,zlo,zhi):
 v=[(x,y,z) for z in (zlo,zhi) for y in (ylo,yhi) for x in (xlo,xhi)]
 return mesh(name,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
def mesh(name,v,f):
 me=bpy.data.meshes.new('S257 | '+name);me.from_pydata(v,[],f);me.update()
 b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
 assert all(e.is_manifold for e in b.edges);b.to_mesh(me);b.free()
 o=bpy.data.objects.new(me.name,me);c.objects.link(o);made.append(o)
 for m in mats:me.materials.append(m)
 return o
def arc(theta):
 return C-.964*math.cos(theta),spring+rise*math.sin(theta)
def shell(name,y0,y1,angles,drop,roof,finish):
 v=[]
 for y in (y0,y1):
  for t in angles:
   x,z=arc(t);v.extend([(x,y,z-drop),(x,y,roof)])
 f=[(0,1,1+2*len(angles),2*len(angles))]
 n=len(angles)*2
 for i in range(0,n-2,2):
  f.extend([(i,i+n,i+n+2,i+2),(i+1,i+3,i+n+3,i+n+1),(i,i+2,i+3,i+1),(i+n,i+n+1,i+n+3,i+n+2)])
 f.append((n-2,2*n-2,2*n-1,n-1))
 o=mesh(name,v,f)
 for p in o.data.polygons:p.material_index=finish
 return o
full=[math.pi*i/32 for i in range(33)]
for i,(a,b) in enumerate(zip((Y0,40.91,42.32,43.74),(40.91,42.32,43.74,Y1))):
 shell(f'closed barrel lining bay {i+1}',a,b,full,0,31.562,0)
for i,y in enumerate((39.79,41.12,42.59,44.07,45.27)):
 for j in range(11):
  a,b=j*math.pi/11,(j+1)*math.pi/11
  ts=[a+(b-a)*k/4 for k in range(5)]
  shell(f'rib {i+1:02d} dressed voussoir {j+1:02d}',y-.065,y+.065,ts,.055,31.56,2 if j in (1,3,7,9) else 1)
 if i in (0,4):
  shell(f'brass edge at terminal rib {i+1}',y-.088,y-.068,full,.045,31.55,3)
for xlo,xhi in ((3.483,3.569),(5.331,5.417)):
 o=block('wall-bedded springing course '+str(xlo),xlo,xhi,Y0,Y1,31.217,31.285)
 for p in o.data.polygons:p.material_index=1
bpy.context.view_layer.update()
af=[ray(p,(0,0,-1)) for p in floors]
ap=[ray(p,d) for p,d in passage]
ah=[ray(p,(0,0,1)) for p in head]
assert bf==af and bp==ap
roof=[r for r,b in zip(ah,bh) if r and r[0].startswith('S257 |')]
print('Other roof hits',[(p,a,b) for p,a,b in zip(head,ah,bh) if a not in roof][:15],len(roof),flush=True)
assert len(roof)>=205 and all(a==b for a,b in zip(ah,bh) if a not in roof)
clear=[r[1]+30.95-29 for r in roof]
assert min(clear)>2.24
assert tuple((bpy.data.objects[n].name,tuple(tuple(r) for r in bpy.data.objects[n].matrix_world),bpy.data.objects[n].data.name if bpy.data.objects[n].data else None) for n,_,_ in old)==old
c['S257_walk_probes']=len(bf)+len(bp);c['S257_min_sampled_headroom_m']=min(clear)
q=dict(stage='S257',closed_manifold_solids=len(made),floor_probes_unchanged=len(bf),forward_probes_unchanged=len(bp),ceiling_probes=len(ah),new_lining_hits=len(roof),min_sampled_headroom_m=round(min(clear),3),existing_objects_unchanged=len(old),lining_length_m=round(Y1-Y0,3),corridor_width_m=round(E-W,3))
(D/'qa.json').write_text(json.dumps(q,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'candidate.blend'),compress=True)
print('S257 QA',q)
