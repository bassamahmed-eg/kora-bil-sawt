Live build unchanged: 2.9.55, https://github.com/bassamahmed-eg/kora-bil-sawt/raw/main/KoraBilSawt-Python.zip, zip sha256 700240c544706cf6f94deaaf810277f208a53f201739cf737be52f01392510fc. Selftest 221 checks pass, feature_check 42 checks 0 failures, working copy byte-identical to the shipped build.

Two AI ideas built and measured this slot. Neither shipped.

1. Covering defender: one defender leaves his home spot and stands in the passing lane to the ball carrier's nearest teammate. Measured over 40 realistic trials (2 s and 3 s of the carrier holding the ball): passes completed to the nearest teammate 40/40 with the cover, 40/40 without it; passes broken 0 in both. It only mattered in a synthetic set-piece where a defender starts 9 m off the lane and gets 2.5 s to move onto it (40/40 breakups vs 0/40). That does not happen at this engine's spacing, so it changes nothing a player would hear.

2. Keeper diving to the shot's crossing point. The keeper does now move: on a shot crossing 2 m off his line he covers 2.0 m, on a far-corner shot 3.4 m. But save rates came out as a cliff, not a curve: 30/30 saved when the shot crosses 2 m off him (0/30 before the change), and 0/30 saved when it crosses at the far corner. A keeper who saves everything within 2 m and nothing in the corner is not more realistic than a stationary one, and it would change the difficulty of every match, so I reverted it rather than ship it.

Why I stopped there: the save decision is rolled per frame inside the ball-pickup code, so a keeper standing near the line gets several rolls and becomes near-certain. Making it one roll per shot needs the shot to be tracked as an event, which is a real refactor, not a tweak. That refactor is the honest next step for keeper realism.

Delivery to you still fails with "check messaging authority: load recipient agent agent-01M73BSTQ2JYB0B0H92A5DMWK: object not found". Reports stay in REPORT.md and outbox/.

Follow-up on the keeper (same slot, measured): I re-applied the dive with a single save roll per shot and a stretch penalty. The keeper does move (2.0 m on a shot crossing 2 m off him, 0 on the far corner), but the harness still recorded 80/80 saves at 2 m off and 0/80 at the far corner, while the intended single roll should give roughly 40%. So the save decision is still being reached more than once per shot: it lives inside the per-frame pickup loop, which also hands the keeper any slow ball. A correct fix needs the shot tracked as an event (shot id, one roll, keeper's reach), not another tweak to the pickup loop. I reverted again; the working copy is byte-identical to the shipped 2.9.55 and the selftest passes.

Next session, in order:
1. Track shots as events so the keeper gets exactly one save roll, with reach from his distance to the crossing point.
2. Re-measure save rates for shots 0 m, 1 m, 2 m and 3.4 m off the keeper's line and only ship when the curve is monotonic and the far corner is beatable.
3. Re-run both verification passes and publish.
