import bpy,bmesh,math,sys,json,os
from mathutils import Vector
s=bpy.context.scene;out=sys.argv[sys.argv.index('--')+1];N=len(bpy.data.objects)
piers=[26.89,30.75,35.25,39.26]
ports=[28.5,33.,37.5]
views=[(x+dx,59.4,z,0,1,0,2.9) for x in ports for dx in (-.72,-.36,0,.36,.72) for z in (41.38,41.58,41.78,42.0,42.25,42.49,42.68)]
walk=[(x,yy,41.15,1,0,0,12.2) for x in (26.6,27.2) for yy in (58.74,59.01,59.27,59.53,59.78,60.02)]+[(x,yy,40.9,0,0,-1,1.9) for x in (27.1,28.6,30.6,32.1,33.6,35.1,36.6,38.1,39.5) for yy in (58.74,59.01,59.27,59.53,59.78,60.02)]
anchors=[(x+dx,59.4,z,0,1,0,1.75) for x in piers for dx in (-.15,0,.15) for z in (41.06,41.55,42.25,42.84)]
def probe(seq):
 d=bpy.context.evaluated_depsgraph_get()
 R=[]
 for x,y,z,u,v,w,L in seq:
  hit,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector((u,v,w)),distance=L)
  R.append((o.name,*(round(k,4) for k in p)) if hit else None)
 return R
a=probe(anchors);assert all(h and h[0].startswith('S90 | north window pier') and abs(h[2]-60.42)<.02 for h in a),[h for h in a if not h or not h[0].startswith('S90 | north window pier')]
v0=probe(views);w0=probe(walk);assert sum(v is None for v in v0)>70
c=bpy.data.collections.new('S275 | Sea gallery lantern piers');s.collection.children.link(c)
def material(n,col,metal=0,emit=0):
 m=bpy.data.materials.new('S275 | '+n);m.diffuse_color=(*col,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.57;p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emit;return m
stone=material('smoky blue limestone',(.18,.30,.33));edge=material('dressed pale moulding',(.41,.44,.39));bronze=material('aged tidal brass',(.55,.293,.112),.58);glass=material('honey alabaster diffuser',(1.,.64,.25),0,1.35)
new=[]
def solid(n,rings,mat):
 k=len(rings[0]);v=[p for r in rings for p in r];f=[tuple(reversed(range(k))),tuple((len(rings)-1)*k+i for i in range(k))]
 for j in range(len(rings)-1):
  a=j*k
  for i in range(k):b=a+(i+1)%k;f.append((a+i,b,b+k,a+i+k))
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new('S275 | '+n,d);c.objects.link(o);d.materials.append(mat);new.append(o);return o
def mould(n,x,layers,mat):
 rr=[]
 for z,w,deep in layers:
  Y=60.425; y=Y-deep; h=w/2; k=min(.028,h/4)
  rr.append([(x-h,Y,z),(x+h,Y,z),(x+h,y+k,z),(x+h-k,y,z),(x-h+k,y,z),(x-h,y+k,z)])
 return solid(n,rr,mat)
def shield(n,x,y,z,w,h,mat):
 p=[(-w*.5,0),(-w*.37,-h*.33),(0,-h*.5),(w*.37,-h*.33),(w*.5,0),(w*.37,h*.33),(0,h*.5),(-w*.37,h*.33)]
 return solid(n,[[(x+dx,yy,z+dz) for dx,dz in p] for yy in (y,y+.018)],mat)
for j,x in enumerate(piers,1):
 k=f'Pier {j} '
 mould(k+'plinth and toe',x,[(40.18,.43,.114),(40.23,.47,.149),(40.34,.45,.15),(40.4,.36,.098),(40.51,.325,.079)],edge)
 mould(k+'tapered refacing',x,[(40.48,.315,.10),(40.62,.31,.103),(41.61,.267,.11),(42.72,.238,.093),(42.93,.282,.102)],stone)
 for i,dx in enumerate((-.075,0,.075)):
  mould(k+f'dressed vertical flute {i}',x+dx,[(40.56,.032,.104),(40.64,.037,.113),(42.73,.028,.104),(42.84,.022,.1)],edge)
 mould(k+'twin capital',x,[(42.84,.274,.101),(42.95,.33,.117),(43.04,.393,.14),(43.12,.435,.155),(43.166,.401,.114),(43.24,.35,.09)],edge)
 mould(k+'bronze collar',x,[(43.062,.397,.146),(43.087,.403,.150)],bronze)
 if j in (2,3):
  shield(k+'lantern metal surround',x,60.267,42.12,.24,.61,bronze)
  shield(k+'alabaster lantern',x,60.245,42.12,.187,.475,glass)
  shield(k+'tracer diamond',x,60.219,42.12,.071,.205,bronze)
  light=bpy.data.lights.new('S275 | warm pier lantern '+str(j),'POINT');light.energy=28;light.color=(1,.63,.29);light.shadow_soft_size=.15
  ob=bpy.data.objects.new(light.name, light);c.objects.link(ob);ob.location=(x,60.08,42.12)
bpy.context.view_layer.update()
v1,w1=probe(views),probe(walk);assert v0==v1 and w0==w1
print('PORT AND ROUTE PROBES',len(v1),len(w1))
qa={'parent':'S274','old_objects':N,'new_geometry':len(new),'new_point_lights':2,'stone_mount':len(a),'view_rays_unchanged':len(v1),'open_view_rays':sum(v is None for v in v1),'circulation_probes_unchanged':len(w1),'min_mesh_y':min((o.matrix_world@Vector(p)).y for o in new for p in o.bound_box)}
with open(os.path.join(out,'qa.json'),'w') as f:json.dump(qa,f,indent=2)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'candidate.blend'))
