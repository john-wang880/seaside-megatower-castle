# S380 | Sailcloth repair station beside the receiving-room loom

The eastern wall of the receiving room now carries a floor-seated, wall-braced tension frame. It has a roughly 0.84 m by 0.83 m working panel, laced on four edges with a visible sewn canvas patch. A shallow stopped ledge keeps the cords and needles under the frame; the operator stands on its west side, separate from the established receiving-room route, the stores doorway approach and the S65 loom bench. The existing loom, arcades, aisle and walls have not been moved. The frame and its contents are static Blender meshes, not animated equipment.

Geometry checks cover the plinth contacts, four real wall anchors, clearance and comparison with the previous model. Restore from S379 with `python restore.py S379.blend restored`. Rebuild with `blender -b S379.blend -t 4 --python-exit-code 3 --python build.py -- next.blend build`.
