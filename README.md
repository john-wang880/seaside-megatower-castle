# S256 — West Headland runnels

Reworks a bare reach of the western coastal bluff into two distinct, gently curved erosion channels with low shoulders and exposed schist. Cut directly into the existing continuous solid terrain instead of laying separate rocks on top. Both fade out above the sea and into the upper slope. This is scenery, not a planned trail or a water-flow simulation.

Matched isolated coastal views show the same camera, palette and terrain before and after, with surrounding objects omitted from previews only. The complete Blender scene retains all non-terrain object transforms and assignments. No castle or offshore structures were modified.

From the verified S255 model, use Blender 5.2.3 in background mode with `-P build.py -- /absolute/output/directory`. The build asserts that measured gully depths exceed 1.15 m, that 148 control rays outside the work envelope are unchanged, and that every other terrain vertex and unaffected material assignment is untouched. See qa.json for the verified dimensions, altered vertices and sample counts. The two channel depths measured on a 1 m grid are 2.324 m and 2.137 m. Restore the canonical release using the repository manifest and restore.py.
