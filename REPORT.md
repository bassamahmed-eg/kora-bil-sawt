Six versions published in this run: 2.9.42 through 2.9.47. Live: 2.9.47.

Clean full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 49617169b253c8cab2d99252146f4b64d2e55cdd8f7d627c7308d1785da7b12d, 78,997,999 bytes. patch sha256 e80ae083215f4914f48ad2181c9461c5f2063f8d0952cdc6e9b64a1adfe45e2e.

- 2.9.42 to 2.9.45: the rest of the real recordings. Stadium crowd beds from field recordings (a football stadium, a college game, a Norwegian match, Benfica, San Siro derby, Fenway), goal roars, near-miss groan, cheers, low horns, air horns, referee whistles (including a German Trillerpfeife), ball kicks, and the wide crowd variants.
- 2.9.46: the library is finished. I removed the last derived files rather than leaving them (the old base whistle, two whistle alternates, the wide whistle, one horn alternate), so every sound effect in the game is a real recording now. 69 files in sounds\, 59 real with source and licence in sounds\CREDITS.txt, and the remaining 10 are the position cue tones (ball tone, receive ping, behind-you thud, and the ten my-player/opponent pings) which are generated on purpose because they are how he reads the pitch, not effects.
- 2.9.47: PSG's squad is real now, 29 players with names, numbers and positions from the published squad table on Wikipedia, so the game no longer marks them unverified. Ratings are derived from the team rating, same as every other club, not official numbers.

Verification on 2.9.46/2.9.47, run on the shipped zip unpacked into a clean folder:
- Self-test: 200 checks, no failures (momentum, ball physics, first touch, pressure cue, charge combos, corner/goal-kick attribution, whistle family resolving to six real recordings).
- feature_check.py: 42 checks, 0 failures across every screen, row, settings row, key rebind, help topic, sound file, match action, competition, training, search, custom team, export/import and the update screen.
- Feed and zip agree: the feed's sha256 matches the zip I shipped.
- Updater: last clean incremental measurement 247,431 bytes in 1.08 s from a real 2.9.34 install, hashes verified, second run latest. Right after a publish GitHub's cache serves the previous feed or manifest for a few minutes, so a test started then says "latest" or falls back to the full zip; automatic and safe.

Nothing is left on the list except the cache-lag behaviour above. agent_message to you still fails with "recipient agent ... object not found", so this text is in the repo as REPORT.md and in /downloads/pykora/outbox/.
