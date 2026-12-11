Live now: 2.9.75. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 83f191780f35ae24e0301409a4844f972e0e6903f5e7f50f62074aa0ea1f736d, 79,323,768 bytes. Patch sha256 cb879251857f1e91c0b5a5a683885511b23cf24e9afae26bdbcdedb14a70cd7d, 87,975 bytes.

2.9.75 - the keeper now judges a shot from the wing by where it will cross his line, not by the angle of its path. Wing shots used to beat him almost every time: 8 saves from 60. Now 29 from 80, which puts them in the same range as shots through the middle instead of being a guaranteed goal.

Full keeper picture after the change, 80 shots each at 28 m/s: straight from 20 m through the middle 41 saves, straight at the corner 32, from the left wing 29, from the right wing 29, from 12 m 41.

Verified on the previous build: the incremental update from a real 2.9.73 install to 2.9.74 cost 62,912 bytes in 1.1 s, ok true, second run "on the latest version" - so the updater fix works once the GitHub cache settles.

Selftest 270 checks, feature_check 43, all pass.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
