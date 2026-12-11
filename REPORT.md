Live now: 2.9.73. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 345a9e8d94dff38ae9b55b6d5158205d2b9010b10b491aeccf771bc6ce0ebb20, 79,323,474 bytes.

2.9.73 - the updater now waits a few seconds for the file manifest when it lags behind the feed right after a publish, instead of falling back to downloading the whole 79 MB for three changed files. I hit exactly that in the verification pass: the feed said 2.9.72, the manifest still said 2.9.69, and the game downloaded the full zip instead of 300 KB.

Selftest 270 checks, feature_check 43, all pass.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
