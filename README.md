# S348 | Folded headland crown and lee shoal

The narrow gap between the S347 wave-cut ledges and the older S178 rock face now turns out to sea through four sculpted masses: a partly submerged toe, an inclined lower bed, a folded crown and a splitting cap. The roughly 10 m reach deliberately meets the existing strata at its ends rather than superimposing another cliff along the old talus. This is static coastal geology, not a route, water simulation, or change to the castle interior.

Checks: 4 closed positive-volume masses built from 25 cross-sections; terrain interlock at every section; 47 exposed crest probes of 50; 31 of 40 shoreline rays gain over 1.2 m relative to the underlying terrain. Twelve nearby old meshes were checked for geometric contact. Only ground, water, S347 ledge joins, and the intended small seam with S178 Bedding 3 segment 07 intersect. The existing terrain, other objects, and paths are unchanged. Matched previews use preview-only sea and terrain display swatches and the same camera for both versions.

```sh
blender -b S347.blend -t 4 --python-exit-code 3 --python build.py -- output
blender -b output/candidate.blend -t 4 --python-exit-code 3 --python preview.py -- after.png
python restore.py S347.blend restored
```
