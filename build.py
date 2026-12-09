import bpy,bmesh,math,json,sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);sc=bpy.context.scene
assert len(sc.objects)==12723
prefix='S267 | '
before={o.name:(o.data.name if o.data else None,tuple(round(v,8) for r in o.matrix_world for v in r)) for o in sc.objects}
def shot(y,z):
 hit,p,n,i,o,m=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((21.8,y,z)),Vector((1,0,0)),distance=.55)
 return o.name if hit else None
y0,y1=60.573,64.227; step=(y1-y0)/4
core=[(y0+(k+.5)*step+offset,30.914) for k in range(4) for offset in (-.18,-.09,0,.09,.18)]
solid=[(y0+(k+.5)*step,31.149) for k in range(4)]
through=[(y,z) for y in (59.14,59.33,59.54,59.72,59.92,60.1,64.67,64.91,65.16,65.39,65.59,65.74) for z in (29.2,29.48,29.78,30.0,30.35,30.62,30.9,31.15,31.28)]
trans=[shot(*p) for p in through]
assert all(shot(*p) is None for p in core+solid)
c=bpy.data.collections.new('S267 | Guest changing-gallery open transom');sc.collection.children.link(c)
def mat(n,rgb,metal=0):
 m=bpy.data.materials.new(prefix+n);m.diffuse_color=(*rgb,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=.52;return m
oak=mat('Dark fumed oak',(.247,.107,.047)); mould=mat('Oiled pale yew',(.435,.235,.116)); blue=mat('Deep jade glaze',(.045,.205,.215)); metal=mat('Warm chased brass',(.59,.33,.116),.67)
def prism(n,pts,x0,x1,m,w=.005):
 N=len(pts); verts=[(x,y,z) for x in (x0,x1) for y,z in pts];faces=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 me=bpy.data.meshes.new(prefix+n);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert bm.calc_volume()>0 and all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(prefix+n,me);c.objects.link(ob);ob.data.materials.append(m)
 if w:
  b=ob.modifiers.new('Fine dressed edge','BEVEL');b.width=w;b.segments=3
  ob.modifiers.new('Keep flat faces','WEIGHTED_NORMAL')
 return ob
def box(n,yl,yh,zl,zh,xl,xh,m,w=.005):return prism(n,[(yl,zl),(yh,zl),(yh,zh),(yl,zh)],xl,xh,m,w)
box('Full-span bedded sill frame',y0,y1,30.780,30.845,21.98,22.15,oak)
box('Full-span mortised upper frame',y0,y1,31.232,31.302,21.98,22.15,oak)
for k in range(5):
 y=y0+k*step
 box(f'Keyed transom upright {k}',max(y0,y-.026),min(y1,y+.026),30.82,31.25,21.985,22.148,oak)
 for side in (0,1):
  x=21.980 if not side else 22.146
  box(f'Keyed upright gilded line {k}-{side}',max(y0,y-.011),min(y1,y+.011),30.88,31.17,x,x+.006,metal,.002)
for k in range(4):
 y=y0+(k+.5)*step
 f=lambda t: .149*(1-abs(t)**1.54)
 v=[(y+.42*k/12,31.0+f(k/12)) for k in range(-12,13)]
 u=[(y+.42*k/12,31.054+f(k/12)) for k in range(-12,13)]
 prism(f'One-piece ogee rib {k}',v+u[::-1],22.004,22.128,mould,.004)
 for side in (0,1):
  x=21.991 if not side else 22.128
  box(f'Glazed spring block L{k}-{side}',y-.434,y-.371,30.963,31.061,x,x+.017,blue,.004)
  box(f'Glazed spring block R{k}-{side}',y+.371,y+.434,30.963,31.061,x,x+.017,blue,.004)
 box(f'Continuous crown key {k}',y-.026,y+.026,31.189,31.237,22.002,22.131,oak,.003)
 for side in (0,1):
  x=21.993 if not side else 22.127
  prism(f'Glazed crown diamond {k}-{side}',[(y-.047,31.19),(y,31.233),(y+.047,31.19),(y,31.154)],x,x+.014,blue,.003)
bpy.context.view_layer.update()
assert [shot(*p) for p in through]==trans
assert all(shot(*p) is None for p in core)
sol=[shot(y,31.171) for y,z in solid]
assert all(n and n.startswith(prefix) for n in sol),sol
assert all((sc.objects[n].data.name if sc.objects[n].data else None,tuple(round(v,8) for r in sc.objects[n].matrix_world for v in r))==q for n,q in before.items())
c['function']='Four open timber bays fit an existing high transom above the guest changing-side wainscot; no new door or blocked floor route.'
qa={'stage':'S267','original_objects_preserved':len(before),'new_closed_meshes':len(c.objects),'door_probes_unchanged':len(through),'open_transom_probes':len(core),'opaque_rib_probes':len(sol),'span_m':y1-y0,'opening_height_m':.52}
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
