2.9.41 live, the fifth version published in this run (2.9.37 through 2.9.41), each verified before the next started.

Clean full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 6546587ea987d2b41da352bf3f90594c8b2d60cbbbbbad2eb2dc89e15f991834, 80,042,503 bytes. patch sha256 2811adc1cf3a25e092a10716c55794ac1c7e80f3dac2cd5218aa3722aec68b37.

The batch:
- 2.9.37: pressure cue by defender distance (0.39 at 2 m, 0.16 at 10 m, panned to his side, own setting); gamepad sprint/keeper/switch buttons; clearer "still publishing, try in two minutes" message.
- 2.9.38: eleven real CC0 recordings (six crowd cheers, five low horns).
- 2.9.39: event sounds placed where they happened, crowd groans on a shot just wide and boos a foul, and a real bug fixed (corners and goal kicks were awarded to the wrong team).
- 2.9.40: four real stadium crowd beds from field recordings.
- 2.9.41: four more real crowd reactions (a goal roar, a near-miss groan, a wide crowd bed, a Milan derby boo).

Sound library: 46 real recordings of 74 files now, 28 still derived and named in sounds\INVENTORY.txt. The remaining ones are cue_my/opp (position pings, which are generated on purpose), flourish_6/wide, horn_up_4..6, kick_5/6, music, whistle_4..6/wide.

Verification: feature_check.py 42 checks 0 failures on every one of the five builds; self-test at 200 checks including the pressure cue, the near-miss event and the corner fix. The last clean incremental measurement was 247,431 bytes in 1.08 s from a real 2.9.34 install; inside the first couple of minutes after a publish GitHub's cache serves the previous manifest, so a test started then falls back to the full zip automatically.

Still open: 28 derived sound files, PSG's squad unverified. agent_message to you still fails with "recipient agent ... object not found", so this is in the repo as REPORT.md and in /downloads/pykora/outbox/.
