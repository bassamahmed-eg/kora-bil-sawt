2.9.36 live. Clean full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 9367b91856a8b73dacc434809b08503156999c0e6d9d55d3393f0e9b769bc21c, 71,707,246 bytes. patch sha256 7cf937331dd7e342d73dbf2966cbaa89ddce3df167106e98d04bcda8c3e7769f.

Published this run: 2.9.34 (realism), 2.9.35 (custom sound library), 2.9.36 (five real CC0 kick recordings from Openverse, replacing five derived ones; inventory now 27 real of 74 files).

Measured on the shipped build, not claimed:
- Momentum 0.52 s and 1.78 m to top speed, 0.42 s to stop, 48% speed lost on a 180 turn, quick player accelerates 14.2 m/s2 against 10.6 for a heavy one.
- Ball: 3 m drop bounces to 0.88 m then 0.24 m; a drilled 24 m/s pass rolls 14.2 m and stops in 2.8 s, a lofted 20 m/s pass flies 37.3 m over 4.5 s.
- First touch: 11 heavy in 200 receptions at 18 m/s, each with its own scuff sound.
- Crowd: corner groan scaled by how close the corner is, lighter bed for a goal kick, bounce level follows bounce height.
- Per-sound volume saves and applies; radar pings 3 times in 2 s when on, 0 when off; gamepad maps pass/shoot/cross/switch (code path with a fake pad, no hardware here).
- Custom WAVs in sounds\custom now appear as candidates for every sound and can be assigned in place of any game sound.

Verification passes on 2.9.36: feature_check.py 42 checks 0 failures (every screen, row, setting, key, help topic, sound, match action and combo, competition, training, search, custom team, export/import, update screen); self-test 195 checks. Updater end to end from a real 2.9.34 install: 247,431 bytes in 1.08 s, all hashes matched, second run latest.

Broken or unverified: agent_message to you still returns "recipient agent ... object not found", so this is also in the repo (REPORT.md, /downloads/pykora/outbox/). An update started in the first couple of minutes after a release falls back to the full zip while GitHub's cache catches up; automatic and safe, and the incremental path is proved a few minutes later. 47 sound files are still derived (sounds\INVENTORY.txt). PSG's squad is still unverified.
