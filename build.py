"""S285: two-faced stone doorway collar, preserving the kitchen route."""
import bpy,sys,bmesh,math,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
def sig(o):return (o.data.as_pointer() if o.data else None, tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_get())
old={o.name:sig(o) for o in s.objects}
assert len(old)==13138
west=s.objects['S89 | south rooms crosshall wall pier.001'];east=s.objects['S89 | south rooms crosshall wall end'];head=s.objects['S89 | south rooms crosshall wall lintel.001']
def bound(o):return [(min((o.matrix_world@Vector(v))[i] for v in o.bound_box),max((o.matrix_world@Vector(v))[i] for v in o.bound_box)) for i in range(3)]
def close(a,b):return abs(a-b)<.0001
assert close(bound(west)[0][1],24) and close(bound(east)[0][0],25.6) and close(bound(head)[2][0],31.45)
def hits(rays):
 dg=bpy.context.evaluated_depsgraph_get()
 vals=[]
 for o,d,dist in rays:
  h,p,n,i,ob,m=s.ray_cast(dg,Vector(o),Vector(d),distance=dist)
  vals.append((ob.name,tuple(round(v,5) for v in p)) if h else None)
 return vals
pass_rays=[((24.025+i*.05,y,29.09+j*.10),(0,d,0),1.05) for i in range(32) for j in range(24) for y,d in [(53.38,1),(54.33,-1)]]
floor_rays=[((24.03+i*.1,52.9+j*.105,29.65),(0,0,-1),.85) for i in range(16) for j in range(20)]
prev=hits(pass_rays+floor_rays)
assert not any(prev[:len(pass_rays)]),(len([x for x in prev[:len(pass_rays)] if x]),next((x for x in prev[:len(pass_rays)] if x),None))
assert all(x and abs(x[1][2]-29)<.025 for x in prev[len(pass_rays):])
c=bpy.data.collections.new('S285 | Tide-stone kitchen threshold');s.collection.children.link(c)
M=[]
for n,rgb,rough in [('warm limestone',(.63,.49,.31),.75),('pale dressed stone',(.80,.66,.45),.66),('quiet slate joints',(.165,.19,.17),.83),('sea-green enamel',(.055,.29,.235),.40),('brushed antique brass',(.52,.312,.095),.33)]:
 m=bpy.data.materials.new('S285 | '+n);m.diffuse_color=(*rgb,1);m.roughness=rough;m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=.72 if len(M)==4 else 0
 M.append(m)
def prism(name,pts,a,b,col):
 assert b>a and len(pts)>2
 k=len(pts)
 v=[(x,y,z) for y in (a,b) for x,z in pts];f=[tuple(reversed(range(k))),tuple(range(k,2*k))]
 f.extend((i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k))
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(M[col]);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);assert abs(bm.calc_volume())>1e-8;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('S285 | '+name,me);c.objects.link(o);return o
support=[]
for sd,prefix,face in [(-1,'Kitchen',53.7),(1,'Crosshall',54)]:
 def depth(lo,hi):return tuple(sorted((face+sd*lo,face+sd*hi)))
 def box(n,x1,x2,z1,z2,lo,hi,k):
  return prism(prefix+' '+n,[(x1,z1),(x2,z1),(x2,z2),(x1,z2)],*depth(lo,hi),k)
 for side,x in [('west',23.74),('east',25.61)]:
  box(side+' ground seat',x-.045,23.996,29,29.17,-.023,.148,0) if side=='west' else box(side+' ground seat',x-.007,x+.31,29,29.17,-.023,.148,0)
  # No trim projects over the clear 1.60 m opening.
  x1,x2=(23.73,23.994) if side=='west' else (25.606,25.87)
  box(side+' continuous slate bed',x1,x2,29.16,31.46,-.02,.097,2)
  for j in range(8):
   z=29.174+j*.271
   box(side+' dressed jamb '+str(j+1),x1+.007,x2-.007,z,z+.260,.093,.137+(j%2)*.008,1 if j%3==1 else 0)
   support.append((face,sd,(x1+x2)*.5,z+.13))
  box(side+' rounded-band visual capital',x1-.033 if side=='west' else x1,x2 if side=='west' else x2+.033,31.344,31.531,-.025,.162,1)
 # Flat passage remains; the shallow relief arch springs above the lintel.
 def P(t,rx,rz):return (24.8+rx*math.cos(t),31.462+rz*math.sin(t))
 def ring(n,t,l,rx,rz,ox,oz,lo,hi,col):
  a=[t+(l-t)*i/4 for i in range(5)]
  return prism(prefix+' '+n,[P(v,rx,rz) for v in a]+[P(v,ox,oz) for v in reversed(a)],*depth(lo,hi),col)
 ring('continuous slate arch bed',0,math.pi,.806,.230,1.085,.515,-.024,.095,2)
 for i in range(17):
  a,b=i*math.pi/17+.004,(i+1)*math.pi/17-.004
  ring('tapered voussoir '+str(i+1),a,b,.812,.244,1.072,.508,.087,.145,1 if i in (0,8,16) or i%3==1 else 0)
  t=(a+b)/2;x,z=P(t,.940,.360);support.append((face,sd,x,z))
 ring('glazed curved inner bead',.020,math.pi-.020,.788,.212,.825,.246,.091,.150,3)
 ring('brass fillet',.04,math.pi-.04,.817,.237,.836,.254,.150,.165,4)
 # Shield-like enamel in the relief tympanum is a wayfinding cue, not a locked gate.
 pts=[(24.8,31.495),(24.692,31.562),(24.692,31.626),(24.8,31.667),(24.908,31.626),(24.908,31.562)]
 prism(prefix+' brass tide mark surround',pts,*depth(-.015,.076),4)
 pts=[(24.8+(x-24.8)*.78,31.587+(z-31.587)*.78) for x,z in pts]
 prism(prefix+' enamel tide mark',pts,*depth(.07,.088),3)
bpy.context.view_layer.update()
assert all(sig(s.objects[n])==v for n,v in old.items())
assert hits(pass_rays+floor_rays)==prev
def tree(obs):
 v=[];f=[]
 for o in obs:
  off=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);f.extend(tuple(off+i for i in p.vertices) for p in o.data.polygons)
 return BVHTree.FromPolygons(v,f)
base=tree([west,east,head]);new=tree(c.objects)
for y,sd,x,z in support:
 org=Vector((x,y+.30*sd,z));d=Vector((0,-sd,0))
 a,*_=new.ray_cast(org,d,.30);b,*_=base.ray_cast(org,d,.32)
 assert a and b and abs(b.y-y)<.001,(x,z,a,b)
assert all(min(v.co.z for v in o.data.vertices)>=29 for o in c.objects)
qa=dict(stage='S285',prior_objects_unchanged=len(old),new_manifold_parts=len(c.objects),opening_width_m=1.60,opening_height_m=2.45,unchanged_opening_rays=len(pass_rays),unchanged_floor_rays=len(floor_rays),mount_support_rays=len(support))
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False)
print(qa)
