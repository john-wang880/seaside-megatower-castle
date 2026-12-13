# S347 | North-east wave-cut headland

A 28 m reach of the north-east-facing shore of the western headland is reprofiled as four dipping slate ledges. The broad wet toe projects into the sea, while the three higher ledges have staggered joints, roughened edges and shallower projections back into the wooded bluff. The existing cliff mesh is retained; the new closed masses are keyed into its seaward face. This is static geology, not an access path or a water simulation.

The verified S346 native is the input. Build with Blender 5.2.3:
```sh
blender -b S346.blend -t 4 --python-exit-code 3 --python build.py -- output
blender -b output/candidate.blend -t 4 --python-exit-code 3 --python preview.py -- after.png
python restore.py S346.blend restored
```
The paired views use the same fixed camera and lighting. Geometry checks cover 28 closed positive-volume blocks, terrain penetration at all 28 midpoints, and 84 exposed ramp probes. All pre-existing objects must retain their geometry, transforms and material assignments. No terrain is removed and no woodland paths, steps, or residential rooms are rerouted.
