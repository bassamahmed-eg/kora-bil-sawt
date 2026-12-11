Live now: 2.9.60. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 9008f731ad392e5c74c19d116cbb8097a46751a36bc5a2684f9560565d84424a, 79,003,630 bytes. Patch sha256 e70828d49c79165e1d64ad9bdf973ab2847698214c8bc6ebfe1ee993df8f2330, 82,568 bytes.

Two things in this one.

1. A real bug found while measuring the keeper: every match was played with the same random seed (the match took a fixed seed 7 when the game created it), so two matches with the same teams and settings produced identical event sequences. Now each match gets fresh randomness. Selftest check: two consecutive matches draw 0.277 and 0.704, so they are not identical any more. This also means my earlier save-rate measurements were meaningless: every trial was the same trial. I re-measured with a fresh seed per trial.

2. Keeper: he now moves toward where the ball will cross his line, and the save is decided once per shot from his distance to the ball's line. Measured from a 16 m shot at 28 m/s, 80 shots each: straight at him 46 saves (57%), 1 m off 44 (55%), 2 m off 41 (51%), far corner 37 (46%). Before the change: 46, 11, 0, 0 - anything more than a metre off him was a certain goal.

Selftest now 233 checks, all pass. feature_check 42 checks, 0 failures, run three times in a row to make sure the new randomness does not make it flaky.

Delivery to you is still broken ("object not found" on every send). This report is in REPORT.md and outbox/report-2.9.60.txt as well.

Verification of 2.9.60 (same slot): full download link checked, version inside the zip 2.9.60 and sha256 matches the published one. End-to-end updater from a real 2.9.59 install: 2.9.59 to 2.9.60 incremental, 330,238 bytes in 0.4-1.2 s, no missing files, second run "on the latest version", updater code identical to the shipped copy. At the time of that run the feed JSON still said 2.9.59 while the zip and per-file manifest were already 2.9.60, and the update installed 2.9.60 correctly - the skew handling from 2.9.53 doing its job.
