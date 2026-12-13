# S355 | West headland tidal basins

A 34.5 m stretch south of the existing wave-cut benches gains a single rough basalt platform with three natural low-tide basins. Dark wet rock forms the outer toe; the drier inland shelf has scattered ochre mineral seams and green sediment patches. The shelf meets the original cliff without carving away the parent terrain. Each of the three turquoise surfaces is clipped to a real depression in the shelf, not a painted patch on flat rock. The pools are static and do not simulate waves, tides, or swimming.

The rock is a single closed positive-volume mesh. Each water surface is a connected patch with a closed boundary. Cross sections check the rim above the local water level, actual depth at the center, and no collision with unrelated old meshes. The original headland and all other scene geometry/transforms/material assignments are retained. The comparison uses the same viewpoint and display swatches in both images; review settings are not saved to the scene.

Restore from the exact verified S354 with `python restore.py S354.blend restored`. Replay in Blender 5.2.3 with `blender -b S354.blend -t 4 --python-exit-code 3 --python build.py -- next.blend build`.
