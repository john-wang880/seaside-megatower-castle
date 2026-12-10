import bpy,sys,json
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
j=json.load(open(a[0]));terrain=bpy.data.objects[j['bed']];iv=terrain.matrix_world.inverted()
objects=[o for o in bpy.data.objects if o.name.startswith('S278 |')]
assert len(bpy.data.objects)==13051 and len(objects)==3
assert sum(o['root_count'] for o in objects)==43
for r in j['roots']:
 x,y,z=r['x'],r['y'],r['z']
 h,p,_,_=terrain.ray_cast(iv@Vector((x,y,250)),iv.to_3x3()@Vector((0,0,-1)))
 assert h and abs((terrain.matrix_world@p).z-z)<.0002
 o=bpy.data.objects[f"S278 | Salt garden pocket {r['patch']}"]
 assert any(abs(v.co.x-x)<.065 and abs(v.co.y-y)<.065 and v.co.z<z-.035 for v in o.data.vertices)
print('REOPEN INDEPENDENT PASS 13051, 43 roots')
