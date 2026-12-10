# S274 — West tidal rock benches

Three stepped slabs now extend the western cliff into the tide. The broad, slanted tops and broken side faces give this reach a wave-cut profile, distinguishable from the smooth beach and existing landscaped paths. Each solid shelf terminates inside the existing ledge and reaches below the water surface. This is static terrain; no water simulation or new traversal route is claimed.

Build from the verified S273 .blend with Blender 5.2.3:
`blender --disable-autoexec -b S273.blend -t 4 --python-exit-code 1 -P build.py -- EXISTING_OUTPUT_DIRECTORY`

Use preview.py twice with unchanged camera settings, passing the output PNG after `--`. The QA records buried and exposed top samples and closed mesh volume. Existing objects are not edited.
