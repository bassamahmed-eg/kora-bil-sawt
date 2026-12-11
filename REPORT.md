Live now: 2.9.68. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 761dfef88eb58226d064a4fd54a5b2b2b1107c3900265f6616afa9da44ff40ea, 79,006,519 bytes. Patch sha256 2ebcf8a3c5dfd2467b4cd93abd4b51c503752c96c670dbd239815d89a0e428b4, 70,773 bytes.

Shortcuts, continued (his top priority):
- 2.9.67: every key rebindable including the four movement keys, keys stored as the key itself so F-keys, keypad and numbers all bind, and a swap instead of a reset when two actions want the same key.
- 2.9.68: a "reset all keys to defaults" row in «الأزرار», and a new check that presses each of the 20 action keys in a live match and confirms something actually happens - 20 of 20 respond, with the two by-design exceptions (sprint only matters while moving, switching needs the ball free) measured the right way.

The 20 keys that all respond: movement in four directions, pass, cross, shoot, sprint, dribble, keeper out, switch player, stop speech, statistics, help, speech amount, ball position, quick substitution, check for updates, my position, read shortcuts, replay last attack.

Selftest 261 checks, feature_check 43 checks, all pass.

Delivery to you is still broken ("object not found" on every send). This report is in REPORT.md and outbox/.
