Live now: 2.9.59. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 3e9f6085e2fd613ada695eea2d10ebe0459d15adfee52dafe17e434273c32285, 79,002,880 bytes. Patch sha256 453dbdd28a75a517976747463c7fec63825e0d4e134bc777a4163c562a9a4741, 74,890 bytes.

2.9.59 - if Bassam presses "check for updates" while a new version is still being published, the game now waits and re-reads the feed three times (10 s apart) before giving up, instead of refusing at once. That window is 2 to 10 minutes after every publish, and he is likely to hit it tonight.

Tonight's run of versions, all with measured numbers:
- 2.9.56 corner crowd lift, bed 0.069 vs 0.04.
- 2.9.57 crowd lifts when you shoot at goal, 0.087 vs 0.04.
- 2.9.58 crowd tightens in the last 10 minutes when the score is within a goal, 0.05 vs 0.04.
- 2.9.59 updater waits instead of refusing during the publish window.

Selftest now 230 checks, all pass. feature_check 42 checks, 0 failures. Both skew cases re-tested after the change: a feed older than the zip is accepted and installed (install went from 2.9.54 to 2.9.58 in the test), and a feed claiming a newer version than the file is still refused, leaving the install untouched.

I am letting the GitHub cache settle now so his update lands cleanly, then I will run the end-to-end updater pass on 2.9.59 and carry on with the keeper work.

Delivery to you is still broken ("object not found" on every send). This report is in REPORT.md and outbox/report-2.9.59.txt as well.
