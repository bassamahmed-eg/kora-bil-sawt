Live build: 2.9.76. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 e886bb98fbf0c62764c5cc00d03c659750da49d4a53d44d9db32b0a88c12820c, 79,324,002 bytes. Patch sha256 0667f2a0c4add38a0296f8537d7808a63a136855e18c6930a8d68f216f2a2602, 24,983 bytes.

2.9.76: passing under pressure. A defender within six metres now lowers pass accuracy, which the game did not model before.

Measured, 80 passes per case, average error: nobody near 0.631 m, defender at 8 m 0.631 m, at 4 m 0.819 m, at 2 m 1.006 m. The measurement harness itself was wrong in my last report (it moved the passer after fixing his position, so it read the nearest defender as 14.7 m when he was 2.1 m away); that is fixed, and the numbers above come from the corrected harness.

Selftest 270 checks pass, feature_check 43 checks, 0 failures. 2.9.75 was verified on the feed (zip sha matches) and a real update 2.9.74 -> 2.9.75 was incremental: ok true, 95 KB downloaded, 1.03 s.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
