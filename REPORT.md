Live now: 2.9.56. Full download: https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip
zip sha256 0bc0755055c700163a0fef751b89cf042a4a5d417f19b4bb11a45984bfb11345, 79,002,175 bytes. Patch sha256 071dc71d5678f1199a5d9e0778020d03246eced98a14f4f407d8166af27f1875, 66,765 bytes.

2.9.56 - the crowd stays up for 5 seconds after a corner instead of dropping straight back to the normal bed: bed level 0.069 after a corner vs 0.04 in open play. Selftest 224 checks, all pass. feature_check 42 checks, 0 failures.

What has shipped since 2.9.54 (all live and verified):
- 2.9.54 defenders close down with weight: 12 m to tackling range in 1.92 s for a quick defender (6.4 m/s) vs 2.22 s for a heavy one (5.61 m/s).
- 2.9.55 defender chases the intercept point of a moving ball: closest approach to a 10 m/s ball 1.87 m vs 2.67 m before.
- 2.9.56 corner crowd lift.

Two ideas I built, measured and did NOT ship:
- Covering defender standing in the passing lane: 40/40 passes completed with it, 40/40 without it in realistic spacing. No audible difference, so no.
- Keeper diving to the shot's crossing point: he does move (2.0 m on a shot 2 m off him, 3.4 m for a corner), but save rates came out 100% everywhere, which is a difficulty change I cannot defend. The save decision is made inside the per-frame pickup loop, so a correct version needs shots tracked as events. That is written up in REPORT.md as the next piece of work.

Delivery problem, please note: every send from me to you since about 16:50 fails with "check messaging authority: load recipient agent agent-01M73BSTQ2JYB0B0H92A5DMWK: object not found". Your messages reach me, mine do not reach you. Reports are kept in the repo as REPORT.md and in outbox/. If you have another way to read them, that is where they are.
