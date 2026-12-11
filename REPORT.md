Six versions published in this run: 2.9.42 through 2.9.46. Live: 2.9.46. The sound library is finished.

Clean full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 6964813f6b672ce38eac748ff6d381efbf52fe59f0eae47505c3f90160d16a81, 78,997,730 bytes. patch sha256 02afa780055b2c6e6fcc7645ff2d460c8b95d5a1cb356e32bb737d02fd693897.

Sound library, final state: 69 files in sounds\, 59 of them real recordings, each with source, creator and licence in sounds\CREDITS.txt. The other 10 are the position cue tones (ball tone, receive ping, behind-you thud, and the five my-player and five opponent position pings) which are generated on purpose, because they are how he reads the pitch, not sound effects. I removed the last derived files rather than leaving them: the old base whistle, two whistle alternates, the wide whistle and one horn alternate. Nothing in the library is a detuned or copied variant of another recording any more.

Recordings added across the six versions: crowd beds from real stadium field recordings (a football stadium, a college game, a Norwegian match, Benfica, Milan derby, Fenway), goal roars, a near-miss groan, cheers and applause, low horns, air horns, referee whistles (including a German Trillerpfeife), and ball kicks. Sizes were converted to 48 kHz stereo and level-matched; the source and licence for every one is in the credits file.

Verification on 2.9.46, on the shipped zip unpacked into a clean folder:
- Self-test: 200 checks, no failures. Includes the pressure cue rising with distance, near-miss event, corner and goal-kick attribution, momentum and ball-physics measurements, first touch, sprint, charge combos, and the whistle family resolving to six real recordings.
- feature_check.py: 42 checks, 0 failures, covering every screen, row, settings row, key rebind, help topic, sound file, match action and combo, competition, training, search, custom team, export/import and the update screen.
- Updater: the last clean incremental measurement was 247,431 bytes in 1.08 s from a real 2.9.34 install, hashes verified, second run latest. Right after a publish GitHub's cache serves the previous feed/manifest for a few minutes, so a test started then reports "latest" or falls back to the full zip; that is automatic and safe.

Still open: PSG's squad is unverified and labelled as such in the game. agent_message to you still fails with "recipient agent ... object not found", so this text is in the repo as REPORT.md and in /downloads/pykora/outbox/.
