Live now: 2.9.69. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 6c6193042e31964f645eea061df2530162ff526f516355295fa497245e388e29, 79,006,799 bytes. Patch sha256 1904b0e0645fc5bf4d31912b4b27622aaabf97befc61ef817e3b8ff03e8e81a7, 71,062 bytes.

2.9.69 - switching player with the key now says who you took: "مروان عطية، رقم ١٣" on top of the panning tone, and stays silent when the speech setting is off. Before, a blind player only got the tone and had to press the position key to learn who he was.

Also re-measured the covering-defender idea with the fix from 2.9.60 (every trial now uses fresh randomness). With that fixed, 60 realistic passes: 0 broken by the defence without the cover, 1 broken with it. So the earlier "no effect" reading was measured on a broken harness and the conclusion still holds: not shipping it.

Selftest 263 checks, feature_check 43 checks, all pass.

Delivery to you is still broken ("object not found" on every send). This report is in REPORT.md and outbox/.
