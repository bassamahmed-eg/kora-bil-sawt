Live build: 2.9.80. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 ff51942f1a1b27b55911c8522197dd87eabdc7cdba24c45831d90fdb59b361d6, 89,859,742 bytes. Patch sha256 09792c0cc9cf4bac96094be81d4bd3c6b892c182353ac3ac163b0895741eb9e9, 79,766 bytes.

2.9.80: Champions-League-style cup, the last competition item on the backlog.
- 16 teams: your team plus the European clubs already in the game data (no invented clubs).
- Four groups of four, three group matches each, single round robin.
- Top two per group go through: quarter-final, semi-final, final, one leg each, level scores settled by a coin-decided winner.
- Saved with the season and the ordinary cup, so it survives a restart. Screens: your group table, your results, and the match line names the round and opponent.
- Menu entry is the last item on the main menu ("كأس الأبطال"); I appended it rather than inserting it so the existing menu positions Bassam has memorised do not shift.

Checks: selftest now 271, including a full Champions Cup run in the test (16 teams, 4 groups, 6 matches for a team that wins it, save and reload). feature_check 43, 0 failures. The 6 False selftest entries are still the headless-environment ones (no gamepad, no TTS voice, no audio bed).

One caveat: the group draw is random per new cup, so a fresh cup gives different groups each time; the game data has 8 European clubs plus league teams from England, Spain, Italy and Germany, so 16 distinct clubs is exactly what the data holds.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
