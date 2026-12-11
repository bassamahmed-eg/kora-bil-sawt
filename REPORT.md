Live build: 2.10.0. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 48b31a619e0a1cbd7880bce5ef19b1f9c0ae21223c4b03a67b7c30d23f986744, 89,876,018 bytes.

Working through Bassam's report in his order.

1 (blocker, 2.9.99): the commentator. I could not reproduce his machine, so I made the path survive more failure modes and report the truth: SAPI is tried through comtypes, then through PowerShell with the same Windows voice, before the game says it is not working; COM is now initialised in the background render thread (that thread was new in 2.9.97 and COM needs initialising per thread); the test button now speaks the actual reason instead of a bare "not working". What I cannot do from here is prove it on Windows. If it still fails, the reason it prints and the line in start-log.txt will tell us exactly which step died, and I will fix that step.

5 (2.10.0): goal sound. My goal is now a real crowd roar, no horn and no flourish. A goal against is boos, whistles and a groan. Measured in the selftest: roar present for his goal, boo and whistle for theirs, no horn in either.

Still to do, in his order: stereo (2), captain setting moved to team selection (3), stepped movement with a real grass sound (4). Stereo first: I need to know what his mixer actually opened, because the game asks for 48 kHz stereo and if the device opens mono everything downstream is mono no matter what I do to the samples.

Selftest 287 checks, feature_check 43, 0 failures.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
