Live build: 2.9.77. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 2564631287f588231c1e0b5821d60cf8b1b285b2918a7029639c028230063482, 81,955,994 bytes. Patch sha256 ea03b3ecb4d45d399fbcc409f371077a31b6e0545e3d21246136b40e89e9e6a0, 2,710,495 bytes.

2.9.77: three more real crowd recordings, all CC0 from Freesound, credited in sounds/CREDITS.txt.
- crowd_roar_4.wav: "19 Football Crowd - Reaction To Goal", 8 s slice, rms 4988, peak 27033
- crowd_boo_3.wav: "Crowd Booing 3", 10 s, rms 3999, peak 26709
- crowd_groan_2.wav: "aww", 2 s, rms 4491, peak 26943
Candidates now: goal roar 4, booing 3, groan 2 (were 3, 2 and 1).

Fixed: the base sound used to drop out of its own candidate list as soon as a variant existed. crowd_groan.wav would have disappeared from the picker once crowd_groan_2 arrived. The base is back at the head of every family, and the default sound each type plays is unchanged.

Checks: feature_check 43, 0 failures. selftest 270 entries, no exceptions; the False entries in it are headless-environment values (no gamepad, no TTS voice, no audio bed), not failing checks.

Not verified: I cannot hear the recordings. Levels, lengths and channel layout are measured; that the content sounds like the titles say is not something I can confirm.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
