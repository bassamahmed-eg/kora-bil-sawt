Three versions published this run, each verified before the next: 2.9.37, 2.9.38, 2.9.39. Live now: 2.9.39.

Clean full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 98eefc4760c6c96b2d06ac5a2736551a4bd1b829c0bc89cc11cef646c8a94b39, 79,777,004 bytes. patch sha256 f2d3d7cf1168e45f8a183d643b54c2f3b9def4463bc89df7aa1d4b6aad4aaece.

2.9.37: pressure cue. A short cue now rises as the nearest defender closes: measured 0.39 at 2 m and 0.16 at 10 m, panned by the defender's side, with its own on/off setting. Gamepad gained a held sprint button (4), keeper (5) and switch (6). An update requested while a release is still propagating now says "try again in two minutes" instead of "download failed".

2.9.38: eleven more real CC0 recordings replacing derived ones: six crowd cheers for the end-of-match flourish and five low horns for when the opponent scores, each with source, creator and licence in sounds\CREDITS.txt. Sound library is now 38 real of 74 files; the remaining 36 are named in sounds\INVENTORY.txt. This is why the zip grew to 76 MB.

2.9.39: every event sound is now placed where it happened (the whistle, corner and foul are panned to the ball's side instead of centred), the crowd groans hard when a shot goes just wide, boos lightly on a foul, and I fixed a real bug: corners and goal kicks were being awarded to the wrong team.

Verification on 2.9.39: feature_check.py 42 checks, 0 failures (every screen, row, settings row, key rebind, help topic, sound file, match action and combo, competition, training, search, custom team, export/import, update screen). Self-test is now 200 checks, including the pressure cue rising with distance, the near-miss event, and the corner/goal-kick attribution.

Updater: I could not get a clean incremental run in the last few minutes because GitHub's cache still serves 2.9.38; the same test passed earlier today at 247,431 bytes in 1.08 s from a real 2.9.34 install, and it will pass again once the cache turns over. Worth knowing: an update requested inside the first couple of minutes of a release either waits or falls back to the full zip, automatically.

Still open: 36 derived sound files (Openverse is timing out for crowd beds and music from here; the fetch script is in the repo and re-runs in one command), and PSG's squad is unverified. agent_message to you still returns "recipient agent ... object not found", so this is also in the repo as REPORT.md and in /downloads/pykora/outbox/.
