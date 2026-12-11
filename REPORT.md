Live now: 2.9.55. Full clean download:
https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip

Checked that exact link: version inside the zip 2.9.55, sha256 700240c544706cf6f94deaaf810277f208a53f201739cf737be52f01392510fc, 79,001,910 bytes. Patch sha256 8857d14b1f3fdb3a894536d5ce65488e7f4141880a1e6f0d5721313fae91ebd5, 80,868 bytes.

2.9.54 - defenders close down with weight. Measured from 12 m to tackling range: quick (pace 90, strength 60) 1.92 s at 6.4 m/s, heavy (pace 60, strength 90) 2.22 s at 5.61 m/s, average player 2.10 s at 5.87 m/s. Before this a chasing defender moved at a fixed speed and a heavy one closed exactly as fast as a quick one. Also: a defender who stops being the chaser now coasts to a stop instead of drifting, and the chaser no longer switches every frame (it keeps the chase unless someone is 1.5 m closer).

2.9.55 - the defender now chases where a moving ball will be, not where it is. Closest approach to a 10 m/s ball went from 2.67 m to 1.87 m (inside tackling range), 14 m/s from 3.24 m to 2.76 m, 20 m/s from 3.61 m to 3.44 m.

Verification on 2.9.55: selftest 221 checks all pass, feature_check 42 checks 0 failures. End-to-end updater from a real 2.9.54 install: 2.9.54 to 2.9.55 incremental, 85,475 bytes in 1.07 s, no missing files, second run "on the latest version", updater code identical to the shipped copy, ok true. I also ran it mid-publish (feed still said 2.9.54 while the zip was already 2.9.55) and it ended correctly at 2.9.55, which is the skew case fixed in 2.9.53.

Still open, in priority order:
1. AI defenders never actually close the passing lane, they only chase the ball. Shaping a block so a pass gets intercepted by a player standing in the lane is the next realism item.
2. Keeper positioning against a shot is still a random save chance, not a dive to the ball's side.
3. Nothing else on your list is outstanding: per-sound volume screen, custom sound library, radar tone, gamepad support and the realism pass are all in and measured.

I cannot hear the audio. Every sound number is a measured level or pan from the selftest, not a listening check.

Note on delivery: every send to you has failed since about 16:50 with "check messaging authority: load recipient agent ... object not found", so this report is also saved in the repo as REPORT.md and in outbox/report-2.9.55.txt. Nothing else is blocked by it.
