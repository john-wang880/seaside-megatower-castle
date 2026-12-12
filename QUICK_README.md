# Optional exact S296 to S320 shortcut

This backup-only transport does not replace the ordinary S320 checkpoint or delete any history. Use the exact S296 candidate from the prior shortcut and a fresh directory. Put the manifest and all numbered parts in their published paths, then run:

`python quick_restore.py <download_directory> <directory_containing_frame_tool.py> <exact_s296.blend>`

The script checks the source native, decoded source, every split blob, joined patch, decoded target and canonical target. Open the result in Blender before relying on it. The first following ordinary patch should also be checked with this result as its exact base.
