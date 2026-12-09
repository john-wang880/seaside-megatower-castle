"""S259: integrated stone wayfinding floor at the watch-room junction."""
import bpy,bmesh,sys,math,json,random,hashlib
from mathutils import Vector
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
F=bpy.data.objects['S91 | watch floor'];z0=45.8
prefix='S259 | '
def fp():
 return hashlib.sha256(repr([(o.name,o.data.name if o.data else None,tuple(tuple(r) for r in o.matrix_world)) for o in s.objects if not o.name.startswith(prefix)]).encode()).hexdigest()
before=fp()
dg=bpy.context.evaluated_depsgraph_get()
def cast(point,direction,limit=8):
 hit,p,_,_,o,_=s.ray_cast(dg,Vector(point),Vector(direction),distance=limit)
 return (o.name,round(p.z,5)) if hit else None
zone=[]
def grid(x0,x1,y0,y1,nx,ny):
 return [(x0+(x1-x0)*i/(nx-1),y0+(y1-y0)*j/(ny-1)) for i in range(nx) for j in range(ny)]
# Two routes meet without disturbing the door, landing or original furnishings.
X0,X1=33.83,39.905
Y0,Y1=58.04,58.92
B0,B1,YB=36.49,37.39,56.14
probe=grid(X0+.02,X1-.02,Y0+.02,Y1-.02,33,7)+grid(B0+.02,B1-.02,YB+.02,Y0-.02,7,14)
adj=grid(33.88,39.85,59.04,59.33,18,3)+grid(34.15,39.78,57.70,57.89,18,3)
adj=[(x,y) for x,y in adj if not B0-.03<x<B1+.03]
b=[cast((x,y,z0+.20),(0,0,-1)) for x,y in probe]
assert all(q and q[0]==F.name and abs(q[1]-z0)<.001 for q in b),[(p,q) for p,q in zip(probe,b) if not(q and q[0]==F.name and abs(q[1]-z0)<.001)][:10]
ba=[cast((x,y,z0+.20),(0,0,-1)) for x,y in adj]
hpass=[((33.835,y,z0+z),(1,0,0),5.95) for y in (58.12,58.31,58.49,58.66,58.85) for z in (.16,.45,1.0,1.55,2.06)]
hpass += [((x,58.8,z0+z),(0,-1,0),2.5) for x in (36.55,36.71,36.93,37.16,37.32) for z in (.16,.45,1.0,1.55,2.06)]
bp=[cast(p,v,l) for p,v,l in hpass]
c=bpy.data.collections.new(prefix+'Watch junction slate routes');s.collection.children.link(c)
rng=random.Random(259)
def mat(n,k):
 m=bpy.data.materials.new(prefix+n);m.diffuse_color=(*k,1);m.use_nodes=True
 q=m.node_tree.nodes.get('Principled BSDF')
 q.inputs['Base Color'].default_value=(*[(j/1.28)**1.65 for j in k],1);q.inputs['Roughness'].default_value=.84
 return m
mats=[mat('blue slate '+str(i+1),k) for i,k in enumerate([(.21,.33,.39),(.24,.38,.44),(.27,.41,.44),(.31,.42,.45),(.19,.29,.36)])]
iv=mat('weathered cream limestone edging',(.71,.61,.46))
mid=mat('jade slate handover badge',(.23,.43,.36))
def prism(name,pts,m,top=.005):
 n=len(pts); vv=[(x,y,z0+h) for h in (-.017,top) for x,y in pts]
 ff=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 me=bpy.data.meshes.new(prefix+name);me.from_pydata(vv,[],ff);me.update()
 b=bmesh.new();b.from_mesh(me);assert all(e.is_manifold for e in b.edges);bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);b.to_mesh(me);b.free()
 o=bpy.data.objects.new(me.name,me);c.objects.link(o);me.materials.append(m)
def rect(n,x0,x1,y0,y1,m,top=.005):
 t=min(.012,(x1-x0)*.22,(y1-y0)*.22)
 prism(n,[(x0+t,y0),(x1-t,y0),(x1,y0+t),(x1,y1-t),(x1-t,y1),(x0+t,y1),(x0,y1-t),(x0,y0+t)],m,top)
def tiles(nx,ny,x0,x1,y0,y1,name):
 gap=.003
 for j in range(ny):
  a=y0+(y1-y0)*j/ny;b=y0+(y1-y0)*(j+1)/ny
  for i in range(nx):
   x=x0+(x1-x0)*i/nx;y=x0+(x1-x0)*(i+1)/nx
   rect(f'{name} slate {j:02}-{i:02}',x+gap,y-gap,a+gap,b-gap,rng.choice(mats))
tiles(12,2,X0+.03,X1-.03,Y0+.043,Y1-.043,'Landing to relief bay')
tiles(2,5,B0+.045,B1-.045,YB+.039,Y0+.041,'Duty desk spur')
rect('north edge',X0,X1,Y1-.038,Y1,iv)
rect('south edge west',X0,B0,Y0,Y0+.038,iv)
rect('south edge east',B1,X1,Y0,Y0+.038,iv)
rect('west spur edge',B0,B0+.038,YB,Y0,iv)
rect('east spur edge',B1-.038,B1,YB,Y0,iv)
rect('spur terminus',B0+.039,B1-.039,YB,YB+.035,iv)
rect('stair end marker',X1-.026,X1,Y0+.04,Y1-.04,iv,top=.004)
rect('relief end marker',X0,X0+.026,Y0+.04,Y1-.04,iv,top=.004)
# Dark jade insert and four stone wedges at the turn.
cx,cy=(B0+B1)/2,58.49
prism('central junction lozenge',[(cx-.19,cy),(cx,cy-.188),(cx+.19,cy),(cx,cy+.188)],iv,.006)
prism('jade junction center',[(cx-.115,cy),(cx,cy-.116),(cx+.115,cy),(cx,cy+.116)],mid,.0068)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
a=[cast((x,y,z0+.20),(0,0,-1)) for x,y in probe]
ap=[cast(p,v,l) for p,v,l in hpass]
aa=[cast((x,y,z0+.20),(0,0,-1)) for x,y in adj]
assert ba==aa and ap==bp and fp()==before
touch=[r for r in a if r and r[0].startswith(prefix)]
print("Lane ray coverage",len(touch),len(a),[p for p,r in zip(probe,a) if r not in touch][:35],flush=True)
assert len(touch)>=280 and all(r in touch or r==(F.name,z0) for r in a)
# The regular grid deliberately lands on the center joints. Test the tile centers separately.
center=[(X0+.03+(X1-X0-.06)*(i+.5)/12,Y0+.043+(Y1-Y0-.086)*(j+.5)/2) for i in range(12) for j in range(2)]
center += [(B0+.045+(B1-B0-.09)*(i+.5)/2,YB+.039+(Y0+.041-YB-.039)*(j+.5)/5) for i in range(2) for j in range(5)]
center_hits=[cast((x,y,z0+.20),(0,0,-1)) for x,y in center]
assert all(r and r[0].startswith(prefix) for r in center_hits)
assert max(r[1]-z0 for r in touch)<.008
c['S259_floor_sample_count']=len(touch);c['S259_clearance_probes']=len(hpass)
q=dict(stage='S259',watch_room_z=z0,main_band_length_m=round(X1-X0,3),watch_spur_length_m=round(Y0-YB,3),walking_widths_m=[round(Y1-Y0,3),round(B1-B0,3)],matched_forward_clearance_probes=len(hpass),matched_adjacent_floor_probes=len(adj),band_hits=len(touch),band_probes=len(a),tile_center_probes=len(center_hits),minimum_base_floor_confirmed=len(b),maximum_rise_mm=round((max(r[1] for r in touch)-z0)*1000,2),manifold_pieces=len(c.objects))
(D/'qa.json').write_text(json.dumps(q,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'candidate.blend'),compress=True)
print('S259 QA',q)
