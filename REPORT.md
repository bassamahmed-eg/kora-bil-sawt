Live build: 2.9.87. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 2034a183441b4ef51329d998d835d2e93d3cfaa6495e7989916327f86e1c386e, 89,864,337 bytes.

Two of Bassam's three new specs are shipped.

2.9.86 half time. Play stops at the halfway point of every match length (20 = 10+10, 30 = 15+15, 90 = 45+45) with the whistle, then a spoken menu: start the second half, substitutions, change formation, settings, and back to the half-time menu. Substitutions and settings opened from there return to the half-time menu, not the main menu. A formation change moves the players for real: 5 of the first 5 players changed position in the test, and it applies from the second half. Selftest 279 checks, feature_check 43, 0 failures.

2.9.87 stadiums vary. Each match picks one of the three stadiums (big, small, open), announces it before kick-off, and the crowd bed level follows it. Measured over 24 matches: 13 open, 7 big, 4 small; bed levels 0.139 / 0.126 / 0.113. Settings has a new "changes every match" option, now the default, and picking one stadium still pins it. Selftest 280 checks, feature_check 43, 0 failures.

Not shipped yet: swapping ends at half time. Your team's attacking direction is hard-wired into the simulation in about a dozen places (shots, through balls, offside, keeper positioning, goal kicks, the zone names I speak, and the stereo panning). Swapping ends means making every one of those direction-aware, then re-measuring the keeper save table and the offside counts to prove nothing regressed. That is a job for its own run with those measurements, not something to slip in beside the other two, so I am doing it next and will not claim it until it is measured.

Delivery to you is still broken ("object not found" on every send). Reports are in REPORT.md and outbox/.
