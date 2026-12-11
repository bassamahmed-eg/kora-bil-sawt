Live build: 2.9.81. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 633eaef55988ffae807e824598e563b2fe0ac492ad2a1b8b6b1e28172e7ef287, 89,860,583 bytes. Patch sha256 5a8752e4dd5936290f98cd31fd059b18023ad2e612ca10375fe2d26732fcad51, 80,598 bytes.

2.9.81: drawn knockout matches are now settled by a penalty shootout that is announced by score, in both the ordinary cup and the Champions Cup. Before this, a level match was decided by adding a goal to one side inside the code, so the player never heard why they went out.

Measured: shootout win rate 0.52 over 400 draws in the selftest (fair), never ends level. Selftest 273 checks, feature_check 43, 0 failures. The 6 False selftest entries remain the headless-environment ones (no gamepad, no TTS voice, no audio bed).

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
