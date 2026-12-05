# S176 · A dry approach to the southwest tidal overlook

An embedded, 2.2 m wide slate stair descends the existing southwest headland to a small, three-sided parapeted platform above the rock pools. The approach begins in the grassy upland and ends at a dry viewpoint, not at a crossing into the intertidal zone. Staggered slabs, retaining courses and broad coping are geometry, not texture. The S175 basins, open sea, existing objects and castle were not moved or recut.

The profile fits the existing V002 terrain. Terrain and new-walkway ray checks, closed solid checks and unchanged object fingerprints are in qa.json. This is model geometry, not a claim of civil-engineering code compliance or tidal access. The parallel matched-camera frames use Workbench material colors for readability and do not change the native model.

To reproduce from the exact prior native: `blender -b prior.blend --disable-autoexec --python-exit-code 1 --python build.py -- empty_build_dir`. Run preview.py separately on each saved file with the desired PNG path after `--`. To cold-recover the exact published Blender file and standalone ZIP from the transfer tree: `python restore.py exact_prior.blend empty_output_dir`; requires zstd and Python 3.11+.
