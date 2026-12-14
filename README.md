# S364 | Sea arcade canopy-to-cistern weatherworks

The existing copper canopy now drains towards its neighboring stone cistern in the model. An open, slightly sloping copper trough follows the north eave for 8.06 m. Four straps support it at the arcade frames; the west-end swan neck turns over the cistern rather than projecting into the protected walking strip. The folded lips and sleeve details make the system readable at the scale of the whole arcade. The original parapet, threshold, roof, rain basin, overflow chute and lower stoup remain unchanged.

The native check verifies the roof contacts, open trough and hollow pipe meshes, falling centerline, outlet over the real cistern water, and clearance samples over the original floor. This is static architectural geometry, not a fluid simulation, drainage-capacity estimate, or installation design. The matched before and after renders use the same camera and temporary inspection colors; these colors are not applied to the existing native surfaces.

Restore from the verified S363 with `python restore.py S363.blend restored`. Replay with Blender 5.2.3 using `blender -b S363.blend -t 4 --python-exit-code 3 --python build.py -- next.blend build`.
