Live build: 2.9.78. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 fd89277d02978a45af72dba68629fcc5396b15cc785cb33c8c43b89adab1b98c, 88,262,325 bytes. Patch sha256 0866e631c69296e755a0719bae6f8e8e46533359d60f23fc61abeff5921bdebf, 6,323,352 bytes.

Two releases since the last report.

2.9.77: three real crowd recordings (goal roar, booing, groan) and a fix. The fix: a base sound dropped out of its own candidate list as soon as a variant existed, so crowd_groan.wav would have vanished from the picker once crowd_groan_2 arrived. The base is now first in every family and the default each type plays is unchanged.

2.9.78: seven more real crowd recordings. Candidates now: goal roar 6, booing 7, groan 3 (target was 6 per type; groan needs 3 more). All CC0 from Freesound, credited per file in sounds/CREDITS.txt, all 48 kHz stereo, levels matched to the existing crowd sounds by measurement (rms 3700-5000, peak under 31000).

Checks on 2.9.78: feature_check 43, 0 failures. selftest 270 entries, no exceptions; the False entries are headless-environment values (no gamepad, no TTS voice, no audio bed).

Not verified: I cannot hear any of it. Lengths, levels, channel count and the file's source page are checked; that a recording sounds like its title is not something I can confirm.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
