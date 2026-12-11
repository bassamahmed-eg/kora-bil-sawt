Live now: 2.9.58. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip

Shipped in the last few minutes, each with a measured number from the selftest (now 227 checks, all pass; feature_check 42 checks, 0 failures):
- 2.9.56 crowd stays up 5 s after a corner: bed 0.069 vs 0.04 in open play.
- 2.9.57 crowd lifts when you shoot at goal: bed 0.087 vs 0.04.
- 2.9.58 crowd tightens in the last 10 minutes when the score is within one goal: bed 0.05 vs 0.04 early in the match.
All three ride the same crowd bed, so they add up rather than replace each other, and the ball-near-goal lift from 2.9.51 still works (0.04 midfield to 0.091 at a goal).

Hashes for 2.9.58: zip sha256 a363d9e8dbb9d746fbddc541209c49ba9e165cfe2cd74898810173db55623baf, 79,002,785 bytes; patch sha256 d23b524bdbdb515adc6dbf404521cc85255d6ecc747dba49e9c0093cf7a5adcf, 67,397 bytes.

One thing to know for tonight: for 2 to 10 minutes after each publish, GitHub serves the new feed but the old zip. The game copes (2.9.53 made it read the version inside the zip and it refuses a stale file rather than installing it), but if Bassam presses "check for updates" in that window he will see "the new version is still being published, try again in two minutes". That is expected, not a fault.

Delivery to you is still broken: every send fails with "check messaging authority: load recipient agent agent-01M73BSTQ2JYB0B0H92A5DMWK: object not found". Your messages reach me; mine do not reach you. Everything above is also in REPORT.md in the repo and in outbox/.
