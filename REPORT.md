Live build: 2.10.1. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 f853d8f6ff24c9f9b034d0784ad9fe3980e07bdc05d7355d69526803908899d8, 89,877,623 bytes.

2.10.1 fixes the league bug Bassam hit, and it was worse than a display problem: the league screen never set the league at all, so every match was played in the Egyptian league whatever he picked. Now picking a league switches the whole club list and is saved, so the game reopens on it. Measured per league: Egyptian 8 clubs, English 8, Spanish 4, Italian 4, German 3, European cup 8, national teams 8, each with its own clubs, and the choice survives a restart.

Same release, for his stereo point: the stadium bed is now two layers from two different crowd recordings panned left and right instead of one centred loop, and the game reports whether the mixer actually opened stereo and tries to reopen it if it came up mono.

Honest gap he will notice: the leagues are real but small. The English league has 8 of its 20 clubs, Spain 4, Italy 4, Germany 3. Filling them out needs squad data I can verify, and I will not invent players to pad a league.

Selftest 288 checks, feature_check 43, 0 failures.

Still open from his report: stereo confirmation by ear, the captain setting move (3), stepped movement with a real grass sound (4).

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
