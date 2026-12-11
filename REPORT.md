Live build: 2.9.85. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 cf558ad8d4058ebca9cd006ca1a3f2368ebef7eca38debc720c0adb621e20fe4, 89,862,215 bytes.

2.9.85: after you advance a round in the cup or the Champions Cup, the game names the next round and opponent out loud ("next up: quarter-final against Paris Saint-Germain"). Before, it only said you had gone through, which left you with nothing to prepare for.

Selftest 276 checks (one asserts the sentence names the right opponent), feature_check 43, 0 failures.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.

Update-window check just now, worth knowing: updating a real 2.9.79 install while the feed still said 2.9.80 produced "incremental failed, falling back to full zip: size mismatch" and then "zip is newer than feed: 2.9.85", and it installed correctly. That is the skew handling doing its job, not a fault: the zip had already turned to 2.9.85 while the cached feed JSON still pointed at 2.9.80's patch. The cost during that window is a full download; once the feed turns, the update is incremental again. I will confirm the incremental path on 2.9.85 after the feed catches up.
