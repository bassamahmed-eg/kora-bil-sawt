Four versions published this run, each verified before starting the next: 2.9.37, 2.9.38, 2.9.39, 2.9.40. Live: 2.9.40.

Clean full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 46a4a0173eaea08c4a2fe72807ab2e3e369b19fb89d91ddff4488ba28946b058, 79,176,891 bytes. patch sha256 8eeb529c07ff8bfadfbead7eb23a36966664cfb5b18a428b31bc22d04c150bd1.

2.9.37: pressure cue by defender distance (0.39 at 2 m, 0.16 at 10 m, panned to his side, own on/off setting); gamepad sprint/keeper/switch buttons; a clearer "still publishing, try in two minutes" message instead of a download failure.
2.9.38: eleven real CC0 recordings (six crowd cheers for the end-of-match flourish, five low horns for conceding), sources and licences in sounds\CREDITS.txt.
2.9.39: every event sound now placed where it happened (whistle, corner, foul panned to the ball's side, not centred); the crowd groans hard on a shot that goes just wide and boos lightly on a foul; and a real bug fixed: corners and goal kicks were being awarded to the wrong team.
2.9.40: four real CC0 stadium crowd recordings from field recordings (a football stadium, a college game, a Norwegian match, Benfica), eight seconds each, replacing derived beds.

Sound library now 42 real recordings of 74 files, 32 still derived and named in sounds\INVENTORY.txt. The zip grew to 79 MB because the real crowd recordings are uncompressed 48 kHz stereo.

Verification: feature_check.py 42 checks 0 failures on every build (all screens, rows, settings rows, key rebinds, help topics, sound files, match actions and combos, competitions, training, search, custom team, export/import, update screen). Self-test is at 200 checks, now including the pressure cue rising with distance, the near-miss event, and the corner/goal-kick attribution.

Updater: the last clean incremental run I measured was 247,431 bytes in 1.08 s from a real 2.9.34 install. Right after each publish the GitHub cache serves the previous manifest, so a test started within a minute or two falls back to the full zip or waits; that is automatic and safe, and the incremental path works again once the cache turns.

Still open: 32 derived sound files (the crowd-bed queries work now, so the next batch can take more), PSG's squad unverified. agent_message to you still fails with "recipient agent ... object not found", so this is in the repo as REPORT.md and in /downloads/pykora/outbox/.
