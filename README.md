# S154 · Family parlor door

Verified interior checkpoint. A fitted oak door opens inward at the existing west crosshall entrance. There is no raised sill and the public lane stays unobstructed. The native model starts open; the named hinge Empty uses local Z rotation 0° closed, −90° open.

## Restoration
Start from the exact S153 native specified in MANIFEST.json. From this branch run `python join.py transport.zip`, extract it to `bundle`, then run `python bundle/restore.py EXACT_S153.blend recovered`. The scripts verify the archive and all relevant native hashes. Reopening in Blender 5.2.3 and repeating the included route and swing checks from the separately downloaded staging commit passed. The model, matched before/after previews, diagram, QA and build script are in the recovered folder.
