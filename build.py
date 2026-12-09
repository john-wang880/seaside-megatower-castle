import bpy, bmesh, json, sys, math
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]); wd=out.parent
sc=bpy.context.scene
assert len(sc.objects)==12701 and not any(c.name.startswith('S265 ') for c in bpy.data.collections)
prefix='S265 | '
before={o.name:(o.type,tuple(round(k,8) for r in o.matrix_world for k in r),o.data.name if o.data else '') for o in sc.objects}
def ray(p,d,n):
 hit,co,_no,_idx,o,_m=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(p),Vector(d),distance=n)
 return (o.name,tuple(round(v,5) for v in co)) if hit else None
paths=[((32.03+i*.096,58.54+j*.15,z),(0,0,1),.13) for i in range(21) for j in range(10) for z in (40.12,40.75,41.5,42.03)]
paths+= [((32.02+i*.097,58.54+j*.15,40.22),(0,0,-1),.30) for i in range(21) for j in range(10)]
old=[ray(*q) for q in paths]
support=[ray((x,y,40.20),(0,0,-1),.3) for x in (32.16,33.84) for y in (60.12,60.29)]
assert all(v and abs(v[1][2]-40)<.02 for v in support),support
roots=[o for o in sc.objects if o.name.startswith('S90 | window 1 deep sill')];assert len(roots)==1
assert all(v is None for v in old[:840]),[(p,v) for p,v in zip(paths[:840],old[:840]) if v][:4]
col=bpy.data.collections.new('S265 | North reading gallery map ledge');sc.collection.children.link(col)
def mat(n,rgb,met=0):
 m=bpy.data.materials.new(prefix+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=.56
 return m
stone=mat('Warm veined limestone',(.48,.36,.245)); dark=mat('Oiled brown oak',(.23,.10,.042)); teal=mat('Deep glazed turquoise',(.036,.24,.25)); bronze=mat('Satin brass',(.60,.33,.102),.66); slab=mat('Golden oak broad leaves',(.40,.218,.105))
def prism(n,vertices,faces,m,b=.009):
 me=bpy.data.meshes.new(prefix+n);me.from_pydata(vertices,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0.;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(prefix+n,me);col.objects.link(o);me.materials.append(m)
 if b:
  f=o.modifiers.new('Dress edges','BEVEL');f.width=b;f.segments=3
  f=o.modifiers.new('Stone and joinery normals','WEIGHTED_NORMAL')
 return o
def horizontal(n,poly,z0,z1,m,b=.009):
 k=len(poly);return prism(n,[(x,y,z) for z in (z0,z1) for x,y in poly],[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,b)
def box(n,x0,x1,y0,y1,z0,z1,m,b=.009):
 return horizontal(n,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,m,b)
for k,x in enumerate((32.18,33.82)):
 box(f'Limestone foot {k}',x-.115,x+.115,60.077,60.267,39.996,40.084,stone,.014)
 yz=[(60.176,40.066),(60.232,40.066),(60.232,41.066),(60.051,41.066),(60.051,40.972),(60.108,40.880),(60.164,40.684)]
 prism(f'Curved-profile bearing pier {k}',[(xx,y,z) for xx in (x-.086,x+.086) for y,z in yz],[tuple(reversed(range(len(yz)))),tuple(range(len(yz),2*len(yz)))]+[(i,(i+1)%len(yz),(i+1)%len(yz)+len(yz),i+len(yz)) for i in range(len(yz))],stone,.014)
 box(f'Glazed capital face {k}',x-.09,x+.09,60.039,60.065,40.960,41.025,teal)
box('Oak chassis rail',32.09,33.91,60.057,60.232,41.012,41.062,dark,.008)
horizontal('Continuous chamfered map surface',[(32.025,60.009),(33.975,60.009),(34.015,60.057),(34.015,60.330),(31.985,60.330),(31.985,60.057)],41.058,41.114,slab,.008)
box('Brass front wearing edge',32.04,33.96,60.007,60.026,41.074,41.100,bronze,.003)
box('Shallow rear paper stop',32.04,33.96,60.312,60.326,41.113,41.139,dark,.004)
for i in range(7):
 x=32.10+i*.30
 box(f'Faience fascia field {i}',x,x+.22 if i<6 else x+.11,60.042,60.059,41.023,41.058,teal,.003)
for i in range(5):
 x=32.32+i*.34
 horizontal(f'Inlaid orientation lozenge {i}',[(x-.035,60.305),(x,60.283),(x+.035,60.305),(x,60.327)],41.1135,41.117,bronze,.001)
bpy.context.view_layer.update()
assert old==[ray(*q) for q in paths]
surface=[ray((32.09+i*.090,60.05+j*.044,41.128),(0,0,-1),.04) for i in range(21) for j in range(6)]
assert all(v and v[0]==prefix+'Continuous chamfered map surface' and abs(v[1][2]-41.114)<.004 for v in surface),[v for v in surface if not v or v[0]!=prefix+'Continuous chamfered map surface']
assert all(n in sc.objects and before[n]==(sc.objects[n].type,tuple(round(k,8) for r in sc.objects[n].matrix_world for k in r),sc.objects[n].data.name if sc.objects[n].data else '') for n in before)
col['function']='Fixed standing map and note ledge below the existing north reading gallery window; route remains entirely unaltered.'
qa={'stage':'S265','original_objects':len(before),'new_closed_meshes':len(col.objects),'unchanged_clearance_probes':len(paths),'surface_probes':len(surface),'bearing_base_probes':len(support),'width_m':2.03,'depth_m':.323,'work_height_m':1.114,'distance_partition_to_ledge_m':1.572,'notes':'Standing use; no navigation simulation or structural code compliance claim.'}
(wd/'qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa);bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
