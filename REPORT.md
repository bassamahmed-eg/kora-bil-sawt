Verified on the live build: 2.9.63 is on the feed and the download link matches it (zip sha256 915606fe25b043822396fe3df4e2f344a563de445acb067fe11da663f5c99a00, 79,004,650 bytes). End-to-end updater from a real 2.9.62 install: 2.9.62 to 2.9.63 incremental, 278,172 bytes in 1.04 s, no missing files, second run "on the latest version", updater code identical to the shipped copy, ok true.

Everything shipped tonight, in order, all live: 2.9.56 corner crowd lift, 2.9.57 crowd lifts when you shoot, 2.9.58 crowd tightens in the last ten minutes, 2.9.59 updater waits instead of refusing during the publish window, 2.9.60 fresh randomness every match plus a keeper who dives and saves by placement, 2.9.61 red card lifts the crowd, 2.9.62 a goal against sounds different from a goal for you and a throw-in gets a murmur, 2.9.63 the crowd follows the score.

The biggest of those is 2.9.60: every match used to be played with the same random seed, so two matches with the same teams produced identical events. That is fixed and there is a selftest check for it.

Selftest 246 checks, feature_check 42, all green on 2.9.63.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
