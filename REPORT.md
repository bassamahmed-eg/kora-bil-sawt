Live now: 2.9.54. Full clean download:
https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip

Checked that exact link: version inside the zip 2.9.54, sha256 ac233bd99a05c9c5a8e08120713ecd41e44b33f7b01d5e79ee7034cf1cf71f56, 79,001,657 bytes. Patch sha256 014aa8722bf3e838f60ed0a6360b9c06e441b5d5b6f8c42123b5de16dc17f753, 80,605 bytes.

2.9.54 - defenders close down with weight. Before this, the chasing defender moved at a fixed speed and a heavy defender closed exactly as fast as a quick one. Now closing has real acceleration from pace and strength, and a player who stops being the chaser coasts to a stop instead of drifting. Measured from 12 m to tackling range: quick (pace 90, strength 60) 1.92 s at 6.4 m/s, heavy (pace 60, strength 90) 2.22 s at 5.61 m/s, average player 2.10 s at 5.87 m/s. Also fixed chaser thrashing: the nearest defender used to switch every frame, now the one who starts the chase keeps it unless someone is 1.5 m closer.

Verification on this build: selftest 221 checks all pass, feature_check 42 checks 0 failures. End-to-end updater from a real 2.9.52 install: 2.9.52 to 2.9.54 incremental, 346,542 bytes in 1.33 s, no missing files, second run "on the latest version", updater code identical to the shipped copy, ok true.

Real gap still open (not shipped): the chasing defender runs at the ball's current position, not at where a moving ball will be, so a fast pass can beat the closing defender in a way that looks like a slow reaction rather than a decision. That is the next realism item.

Earlier in this run, still live: 2.9.51 crowd bed rises with danger (0.04 midfield to 0.091 at a goal), 2.9.52 closing-down cue and radar tone measured (0.272 at 5 m vs 0.173 at 9 m; radar pans +0.118 right, -0.088 left, silent when off), 2.9.53 updater survives the publish window (feed/zip skew fixed, both directions tested).

I cannot hear the audio. Every sound number above is a measured level or pan from the selftest, not a listening check.
