Live build: 2.9.75. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 83f191780f35ae24e0301409a4844f972e0e6903f5e7f50f62074aa0ea1f736d, 79,323,768 bytes.

2.9.75 is the current version and the working copy is byte-identical to it; selftest 270 checks pass, feature_check 43 pass.

What I did after that and did not ship: passing under pressure. Real football punishes a pass made with a defender on your shoulder, and the game currently has no such penalty - I measured the same pass error (0.15 m) with no defender, one at 2 m and one at 4 m. I wrote the penalty, then could not verify it: my measurement harness reported the nearest opponent as 14.7 m away while the defender I had placed was 2.1 m away, which means the harness is moving players in a way I do not understand yet. Rather than ship an unmeasured change to passing accuracy, I reverted it. The harness is the next thing to fix, then the pressure penalty goes in with numbers behind it.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
