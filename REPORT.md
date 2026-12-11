Live build: 2.9.97. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 fc458b77ecc4236c6cf8528c7ce8d1cc6dcf518a6a9c10362699229ac61c06d0, 89,874,158 bytes.

2.9.97: commentary audio now renders on a background thread. Before this, every new sentence was rendered on the game loop, which on a Windows machine means a PowerShell spawn per line and a visible stall each time. Now the line is prepared in the background and plays as soon as its audio exists. If rendering is unavailable on the machine, the line is spoken directly as before; if the audio takes longer than 1.6 s the line is dropped, because a late commentary line is worse than none.

Selftest 285 checks (including one that the worker thread exists and the pending queue clears), feature_check 43, 0 failures.

Honest limit: I cannot hear the timing. The mechanism is measured here (worker alive, fallback fires when rendering is unavailable, nothing blocks), but whether the lines land close enough to the action on his machine is something only he can judge.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
