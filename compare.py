import bpy,array,struct,sys,hashlib
from pathlib import Path
h=hashlib.sha256()
for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
 if o.name.startswith('S349 | '):continue
 h.update((o.name+'\x00'+o.type+'\x00'+(o.parent.name if o.parent else '')+'\x00').encode())
 h.update(struct.pack('16d',*(a for r in o.matrix_world for a in r)))
 h.update(bytes([o.hide_render,o.hide_viewport]))
 if o.type=='MESH':
  m=o.data;h.update((m.name+'\x00').encode())
  for mats in m.materials:h.update(((mats.name if mats else '')+'\x00').encode())
  for coll,attr,dim,code in ((m.vertices,'co',3,'f'),(m.loops,'vertex_index',1,'i'),(m.polygons,'loop_total',1,'i'),(m.polygons,'material_index',1,'i')):
   a=array.array(code,[0])*(len(coll)*dim);coll.foreach_get(attr,a);h.update(a)
Path(sys.argv[-1]).write_text(h.hexdigest()+'\n')





