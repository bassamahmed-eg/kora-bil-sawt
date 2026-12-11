Live now: 2.9.53. Full clean download:
https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip

I downloaded that exact link and checked it: version inside the zip 2.9.53, sha256 5819c7609bed313c01a6be8d1ddf974aeac6a1a0deb74252d9c380325a28b54a, 79,000,930 bytes. Patch: sha256 ddc7939018e92fd26f0f854b4ac66797436466d7aed968d0bd9ec4fe676fc99f, 73,612 bytes.

Shipped since the last report:
2.9.51 - crowd bed rises with danger. Measured in the selftest: 0.04 at midfield, 0.091 with the ball at a goal (crowd setting 80%).
2.9.52 - closing-down cue and radar tone measured. Nearest-opponent cue 0.272 at 5 m vs 0.102 at 12 m; radar tone pans +0.115 with the opponent on the right, -0.233 on the left, and is silent when the radar setting is off.
2.9.53 - updater survives the publish window.

Verification pass 1 (every function exercised): selftest 221 checks, all pass. feature_check 42 checks (every screen, row, setting, key, help page, sound, action, competition), 0 failures, run on 2.9.53.

Verification pass 2 (updater end to end, real bytes): started from a real 2.9.51 install taken out of the repo, ran the game's own UpdateJob against the live feed. Result: 2.9.51 to 2.9.53 incremental, 290,798 bytes downloaded in 1.13 s, no missing files, second run reports "on the latest version", updater code identical to the shipped copy. ok true.

Bug that pass found and that is now fixed: during the GitHub cache window the feed JSON still said the old version while the zip link already served the new file, and the updater rejected it with "size mismatch: got 79000345 expected 78999828". Bassam would have seen a failed update for 2-10 minutes after every publish. Now on a mismatch it re-reads the feed and, if the zip is newer than any feed copy, reads the version inside the zip and continues; it still refuses a feed that claims a version newer than the file (tested both ways in /downloads/pykora/skew_test.py).

Also updated BACKLOG.md (ticked items, each with the version it shipped in) and STATUS.md.

Still open: deeper realism on the AI side (defenders closing down with weight, measurable acceleration and separation), and anything else Bassam flags. I cannot hear the audio; every sound claim above is a measured level or pan, not a listening check.
