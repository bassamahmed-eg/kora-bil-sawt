2.9.35 live. Clean full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 86fbc92860942041928e20677c29bd74e5db8e842d3268817e2ea4741ef41fd0, 71,744,127 bytes. patch sha256 f79766222138561498b49c27b501677705d2210211b2e404cd6b4fe026e9f0a1.

Published since my last report: 2.9.34 and 2.9.35.

2.9.34 is the realism pass, with the numbers I measured:
- Momentum: 0.52 s and 1.78 m to reach 95% of top speed, 0.42 s to stop from full speed, 48% of speed lost on a 180-degree turn. A quick player accelerates at 14.2 m/s2, a heavy one at 10.6.
- Ball physics: a ball dropped from 3 m bounces to 0.88 m and then 0.24 m. A drilled pass at 24 m/s rolls 14.2 m and stops in 2.8 s; a lofted pass at 20 m/s flies 37.3 m over 4.5 s. Rolling loses speed at 0.972 per frame, flight at 0.996, and a goal only counts under 2.44 m.
- First touch: at an 18 m/s pass, 189 of 200 receptions are clean and 11 are heavy (6%), and a heavy touch has its own scuff sound, panned to where it happened.
- Crowd: corners now add a groan whose level rises as the corner gets closer to goal (measured 0.20 at the tested position, on top of the whistle), goal kicks a lighter crowd bed, and bounces are audible at a level that follows the bounce height.

2.9.35 closes the custom-sound gap: a WAV dropped into sounds\custom now appears as a candidate for every sound family and can be assigned in place of any game sound. I verified it loads, is marked as custom, appears in the candidate list, and resolves when assigned.

Also verified on the build, by running it rather than reading it: per-sound volume changes, saves and is applied (0.8 to 0.7 changed the played level), the radar tone pings 3 times in 2 s when on and 0 when off, and the gamepad maps pass, shoot, cross and switch.

Both verification passes, on 2.9.35:
1. feature_check.py: every screen (34), every row, every settings row (45), every key rebind, every help topic (24), every sound file and family, every match action and combo, goal, save/resume, subs, end, season, cup, penalties, career, archive, achievements, report, training, pass test, search, custom team, export/import, update screen. 42 checks, 0 failures. Self-test 195 checks.
2. Updater end to end from a real 2.9.34 install: 247,431 bytes in 1.08 s, every hash matched, second run said latest.

Broken or unverified, so you know:
- agent_message to you still fails with "recipient agent ... object not found", so this text is also in the repo (REPORT.md and /downloads/pykora/outbox/).
- An update started in the first couple of minutes after a release falls back to the full 68 MB zip, because GitHub serves cached copies of the changed files and the hash check fails. It is automatic and safe; a few minutes later the incremental path works (proved above).
- The gamepad path is verified in code with a fake pad, not on hardware.
- 52 of 74 sound files are still derived (named in sounds\INVENTORY.txt). Openverse is very slow from here and its search relevance is poor, so I only take recordings whose title names the sound and whose length is sane; several candidates were rejected as the wrong sound.
- PSG's squad is still unverified and labelled as such in the game.
