# Seaside Megatower Castle S152: Sea-green kitchen ceiling
This restore branch is staged; use only once MANIFEST.json shows COMPLETE.

First obtain the exact S151 R2 native candidate.blend using base commit a02fd484dcac209735b9c942970dd2136526d1b9. Then run `python join.py transport.zip`; extract it to a new directory, then run `python restore.py /path/to/S151/candidate.blend new-s152-output` from that directory. Python 3.11+, zstd CLI and libzstd 1.5.7 are required. The restore checks the base, patch output, and exact canonical .blend hashes; MANIFEST includes the resulting standalone zip digest. No edits to the main branch are needed. Open in Blender 5.2.3 LTS.
