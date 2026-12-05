# S177 · A concealed kitchen partition

The existing family-room-to-kitchen walk-through becomes a closable opening. The panel runs 1.583 m into an actual blind pocket carved in the end of the original partition; it does not swing across either room or cover the nearby S169 serving arch. The oak door is opaque, fitted with framed green panels, recessed pulls, bronze detailing and concealed guides. With the leaf parked, the old floor and standing lane remain clear. This is a domestic sight and separation screen, not a rated fire or smoke assembly.

In Blender, choose the object “S177 | Sliding leaf control.” Under Object Properties → Custom Properties, edit Open (0 = shut, 1 = parked inside the wall). The native default is 1. The driver is a simple local arithmetic expression. The matched after image shows the closed position; the additional open preview proves the original walk-through stays available. Matched Workbench lighting and material previews are not edits to the native file.

The preceding exact native can reproduce geometry with `blender -b prior.blend --disable-autoexec --python-exit-code 1 --python build.py -- empty_build_dir`. Recover the exact distributed native and standalone ZIP using `python restore.py exact_prior.blend empty_output_dir`. Preview script arguments after `--` are output PNG and `open` or `closed`.
