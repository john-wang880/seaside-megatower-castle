import bpy, bmesh, math, os, sys, json
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
scene=bpy.context.scene
terrain=next(o for o in bpy.data.objects if 'western headland with solid rock shore' in o.name)
def ground(x,y):
    h,p,*_=terrain.ray_cast(Vector((x,y,150)),Vector((0,0,-1)))
    return p.z if h else None
specs=[
    [(33,-290,-272,0.65),(35,-296,-266,1.1),(39,-297,-260,1.5),(43,-291,-257,1.25),(46,-280,-263,.75)],
    [(44,-285,-264,1.0),(47,-289,-261,1.6),(51,-292,-256,2.0),(56,-288,-252,1.7),(59,-278,-256,1.0)],
    [(57,-281,-262,.8),(60,-286,-257,1.3),(65,-288,-253,1.8),(69,-285,-250,1.6),(72,-275,-253,.8)]
]
pal=[(.21,.23,.235,1),(.32,.31,.28,1),(.145,.165,.16,1),(.24,.255,.225,1)]
mats=[]
for j,col in enumerate(pal):
    m=bpy.data.materials.new('S274 | '+['split basalt','weathered bench cap','wet base','mineral seam'][j]);m.diffuse_color=col;m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=.89;mats.append(m)
c=bpy.data.collections.new('S274 | West tidal rock benches');scene.collection.children.link(c)
qa={'parent':'S273','objects_before':len(bpy.data.objects),'benches':[]}
for j,rows in enumerate(specs):
    v=[]; f=[]; matslots=[]; exposed=buried=0
    def face(indices,k): f.append(indices);matslots.append(k)
    cols=7
    for i,(y,front,back,z0) in enumerate(rows):
        for k,t in enumerate([0,.15,.33,.52,.69,.85,1]):
            x=front+(back-front)*t
            yy=y+.42*math.sin(i*3+k*1.5+j)*(0 if k==0 else 1)
            z=z0+(1.85 if j==2 else 0)+(4.7+j*.65)*(t**1.45)+.27*math.sin(i*2.5+k*2.4)
            g=ground(x,yy)
            if k==cols-1:
                assert g is not None
                z=min(z,g-1.25)
            if g is not None and z<g-.3: buried+=1
            if z>max(g or 0,0)+.45: exposed+=1
            v.append((x,yy,z))
    L=len(v);v += [(x,y,-2.6-.2*j) for x,y,z in v]
    for i in range(len(rows)-1):
        for k in range(cols-1):
            a=i*cols+k;b=a+1;d=a+cols;e=d+1
            face((a,b,e),1 if (i+k+j)%5!=0 else 3);face((a,e,d),1 if (i+2*k+j)%6 else 0)
            face((a+L,d+L,e+L,b+L),2)
    outline=list(range(cols))+[i*cols+cols-1 for i in range(1,len(rows))]+[L-cols+k for k in range(cols-2,-1,-1)]+[i*cols for i in range(len(rows)-2,0,-1)]
    for a,b in zip(outline,outline[1:]+outline[:1]):
        face((a,a+L,b+L,b),0 if (a+j)%4 else 2)
    mesh=bpy.data.meshes.new(f'S274 bench solid {j+1}');mesh.from_pydata(v,[],f);mesh.update()
    ob=bpy.data.objects.new(f'S274 | {["outer wave-cut shelf","middle basalt bench","upper fractured spur"][j]}',mesh);c.objects.link(ob)
    for m in mats:mesh.materials.append(m)
    for p,k in zip(mesh.polygons,matslots):p.material_index=k
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>0 and exposed>=8 and buried>=5, (j,vol,exposed,buried)
    bm.to_mesh(mesh);bm.free()
    qa['benches'].append({'name':ob.name,'exposed_upper_grid_points':exposed,'buried_upper_grid_points':buried,'volume_m3':round(vol,3),'vertices':len(mesh.vertices)})
qa['objects_after']=len(bpy.data.objects);assert qa['objects_after']==qa['objects_before']+3
with open(os.path.join(out,'qa.json'),'w') as f:json.dump(qa,f,indent=2)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'candidate.blend'))
