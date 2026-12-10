# S277 — Vented bypass screens for the household dry pantry

The existing arched pantry gets a recessed, two-track elm screen with slanted sage louvers and brass pulls. The front screen slides along its own line to reveal a wide bay while the rear screen stays parked. Neither wing projects into the passage or touches the existing shelves. The model is saved parked open; the front wing is a distinct parented object with stroke and closed/parked coordinates. The louvers are a visual and dust baffle, not an airtight seal or a ventilation simulation.

Build from S276 in Blender 5.2.3 with `blender --disable-autoexec -b S276.blend -t 4 --python-exit-code 1 -P build.py -- OUTPUT_DIR`. Preview with `preview.py -- OUTPUT_PNG`. Use an optional second argument `closed` to view the closed pose without saving it. The QA checks open access and closed protection at sampled rays and that the passage and floor probes are unchanged between poses.
