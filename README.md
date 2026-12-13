# S349 | West saddle vaulted rest shelter

A short stair spur branches from the S341 woodland landing into a shaded rest bay. A teal metal vault on arched timber ribs spans the slate platform, with built-in seating along both sides and a low rear rail where the platform stands above the slope. The main bend remains open; this is an off-route stop, not a new route past the rear rail.

The six treads are 1.58 m wide with 0.42 m going and about 0.136 m per rise. The existing lane's original floor height and clear corridor were confirmed at 205 probe locations. The new spur and deck have 300 floor and headroom probes with at least 1.98 m of overhead clearance in the tested center corridor. All 73 new pieces are closed positive-volume meshes. This is geometric verification, not a control, accessibility assessment, or gameplay mechanic.

Restore with `python restore.py S348.blend restored`, using the exact verified S348 scene. Replay the geometry with Blender 5.2.3 via `blender -b S348.blend -t 4 --python-exit-code 3 --python build.py -- output`. The before and after render use the same camera and inspection swatches; none of the preview settings are saved to the native file.
