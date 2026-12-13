# S345 — Northwest woodland succession belts

This stage gives the open shoulder near the high woodland trail a two-sided forest edge. Staggered saplings and established pines fill the bare gaps below the existing upper tree line; the strips do not close off the slate walk. Every trunk root is planted into the evaluated headland surface. Irregular, progressively narrower foliage layers follow the slope instead of forming a uniform hedge.

Eighteen new trees form the two canopy belts. The change is additive. The original S53/S104/S146 trail geometry and all other existing scene objects are retained. The build checks the old low walking envelope at sampled positions before and after planting. These tests describe the modeled scene, not a guarantee of an accessible route or a gameplay interaction. The matched previews use a close high-angle inspection view; unrelated high roofs are culled in that view only.

## Restore

Obtain the exact S344 native scene from its verified backup, then run `python restore.py S344.blend restored` from this branch. It checks the compressed native file and rebuilds the standalone ZIP byte for byte. The standalone ZIP contains the editable scene, build and preview scripts, verification data, and both comparison images. To replay the geometry rather than restore exact bytes, open S344 in Blender 5.2.3 and run `build.py` with an output path after `--`.
