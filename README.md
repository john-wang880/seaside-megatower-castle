# S260 — Three marine terraces on the west bluff

A 57 m north–south coastal section now has three low, broken stone ledges cut into the original land surface. Their tracks undulate and taper toward the surrounding slope. Rock exposure is blended through a per-vertex mask into copies of existing materials. This is geometry on the continuous native terrain, not decals or separate ledges. The prior storm bench and western drainage gullies are outside this section.

The existing mesh connectivity and XY vertex positions are unchanged. The modification is above the foreshore and does not add access routes, simulate waves, or alter the castle. QA compares 176 outside ray controls, 1,566 interior probes, and transforms and data bindings of the 12,602 other scene objects. See qa.json. The PNGs use the same isolated Workbench view and exposure palette; it is not a whole-island render.

Reproduce by opening the verified S259 Blender file with --disable-autoexec and using -P build.py -- ABS_OUTPUT_DIRECTORY. For the two views use -P preview.py -- ABS_PNG on S259 and the new output.
